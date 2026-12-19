"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply
from model_tools import tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """The agent's state through the graph."""
    session: ClientSession
    asker_id: str
    conversation: list[types.Content]
    reply: str
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]
    pending_calls: list


async def model_step(state: State) -> State:
    """Call the model with the conversation and tools, update counters and steps."""
    tools = await list_tools(state["session"])
    result = await call_model(state["conversation"], tools)
    
    # Update counters
    state["ai_calls"] += 1
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    
    # Add step
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Append model's reply to conversation
    state["conversation"].append(result["content"])
    
    # Store pending tool calls and reply text
    state["pending_calls"] = result["tool_calls"]
    state["reply"] = result["text"]
    
    return state


async def tool_step(state: State) -> State:
    """Call each pending tool, update steps and results, add tool reply to conversation."""
    calls_and_results = []
    
    for call in state["pending_calls"]:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
        except Exception as e:
            result = e
        seconds = round(time.time() - start, 2)
        
        # Add step
        state["steps"].append(make_tool_step(call.name, result, seconds))
        
        # Store result
        state["tool_results"].append({"name": call.name, "data": result})
        
        # Collect for tool reply message
        calls_and_results.append((call, result))
    
    # Build tool reply message and add to conversation
    state["conversation"].append(tool_reply(calls_and_results))
    
    # Clear pending calls
    state["pending_calls"] = []
    
    return state


def route_after_model(state: State) -> str:
    """Route to tools if the model asked for them and we haven't hit the limit, else end."""
    if state["pending_calls"] and state["ai_calls"] < MAX_AI_CALLS:
        return "tools"
    return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Build the graph
    graph = StateGraph(State)
    
    # Add nodes
    graph.add_node("model", model_step)
    graph.add_node("tools", tool_step)
    
    # Set entry point
    graph.set_entry_point("model")
    
    # Add conditional edge from model
    graph.add_conditional_edges("model", route_after_model, {"tools": "tools", END: END})
    
    # Add edge from tools back to model
    graph.add_edge("tools", "model")
    
    # Compile
    app = graph.compile()
    
    # Initial state
    initial_state = State(
        session=session,
        asker_id=asker_id,
        conversation=[types.Content(role="user", parts=[types.Part(text=text)])],
        reply="",
        steps=[],
        ai_calls=0,
        input_tokens=0,
        output_tokens=0,
        total_tokens=0,
        tool_results=[],
        pending_calls=[]
    )
    
    # Invoke the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }

# Code generation plan: Module 3b

## Step 1: Implement guard.refusal_for()
- [x] Import `re` for regex pattern matching
- [x] Define the staff ID pattern: `r'\b[Ee]\d{3}\b'` (matches E012, e012, etc.)
- [x] Use `re.findall()` to extract all staff IDs from the text
- [x] Convert the asker_id to uppercase for comparison
- [x] Loop through found IDs: if any doesn't match the asker's ID (case-insensitive), return a refusal dict
- [x] Return `None` if no non-matching IDs found

## Step 2: Import dependencies in agent.py
- [x] Import from `langgraph.graph`: `StateGraph`, `END`
- [x] Import `TypedDict` from `typing`
- [x] Import from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Import `types` from `google.genai` for Content objects
- [x] Import `time` for timing tool calls

## Step 3: Define State TypedDict
- [x] Create `State` class inheriting from `TypedDict`
- [x] Add fields: `conversation` (list), `reply` (str), `steps` (list), `ai_calls` (int)
- [x] Add token fields: `input_tokens` (int), `output_tokens` (int), `total_tokens` (int)
- [x] Add: `tool_results` (list), `pending_calls` (list)

## Step 4: Implement model_step()
- [x] Define async function `model_step(state: State) -> State`
- [x] Get tools with `await list_tools(session)` - wait, session needs to be passed through state
- [x] Add `session` and `asker_id` to State TypedDict
- [x] Call `await call_model(state["conversation"], tools)`
- [x] Increment `state["ai_calls"]`
- [x] Add input/output/total tokens to state counters
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] Append result["content"] to `state["conversation"]`
- [x] Store `result["tool_calls"]` in `state["pending_calls"]`
- [x] Store `result["text"]` in `state["reply"]`
- [x] Return updated state

## Step 5: Implement tool_step()
- [x] Define async function `tool_step(state: State) -> State`
- [x] Loop through `state["pending_calls"]`
- [x] For each tool call, time the execution and call `await call_tool(state["session"], call.name, call.args, state["asker_id"])`
- [x] Catch exceptions and store them as results (per Q6 answer)
- [x] Append `tool_step(call.name, result, seconds)` to `state["steps"]`
- [x] Append `{"name": call.name, "data": result}` to `state["tool_results"]`
- [x] Build the tool reply message with `tool_reply(calls_and_results)`
- [x] Append it to `state["conversation"]`
- [x] Clear `state["pending_calls"]`
- [x] Return updated state

## Step 6: Implement routing function
- [x] Define function `route_after_model(state: State) -> str`
- [x] If `state["pending_calls"]` is not empty AND `state["ai_calls"] < MAX_AI_CALLS`, return "tools"
- [x] Otherwise return END

## Step 7: Build and compile the graph
- [x] Create `graph = StateGraph(State)`
- [x] Add nodes: `graph.add_node("model", model_step)` and `graph.add_node("tools", tool_step)`
- [x] Set entry point: `graph.set_entry_point("model")`
- [x] Add conditional edge: `graph.add_conditional_edges("model", route_after_model, {"tools": "tools", END: END})`
- [x] Add edge from tools back to model: `graph.add_edge("tools", "model")`
- [x] Compile: `app = graph.compile()`

## Step 8: Invoke the graph and return result
- [x] Get tools list: `tools = await list_tools(session)`
- [x] Build initial state with the user's message in conversation, all counters at 0
- [x] Add session and asker_id to initial state
- [x] Invoke: `final_state = await app.ainvoke(initial_state)`
- [x] Return dict with: `reply`, `steps`, `ai_calls`, token counts, `tool_results`

## Step 9: Run tests
- [x] Run `uv run pytest tests/test_module3b.py` and verify all pass
- [x] Run the three manual checks with `ask.py`
- [x] Run `uv run check.py` and verify all pass

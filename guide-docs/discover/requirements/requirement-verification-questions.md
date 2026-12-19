# Requirements verification questions: Module 3b

## Q1: Staff ID format and case sensitivity
The guard must refuse messages naming another employee's staff ID. Staff IDs in employees.csv follow the pattern E012, E017, etc.

Should the guard:
- **A) Match only the exact format (capital E followed by digits): E012 ✓, e012 ✗** 
- B) Match case-insensitively (both E012 and e012): E012 ✓, e012 ✓ **(Recommended)**
- C) Match partial patterns like "employee 012" or "staff 12"
- D) Other (please describe)

**Why B is recommended:** The test file explicitly checks both "E012's claims" and "e012's claims", so case-insensitive matching is required.

[Answer]:B


## Q2: Multiple staff IDs in one message
If a message mentions multiple staff IDs, some belonging to the asker and some not:

"What about E012's claims and my own E017 claims?"

Should the guard:
- A) Refuse if ANY staff ID doesn't belong to the asker **(Recommended)**
- B) Allow it if at least one ID belongs to the asker
- C) Allow it only if ALL IDs belong to the asker
- D) Other (please describe)

**Why A is recommended:** The simplest rule that protects privacy: any mention of another employee's ID triggers a refusal.

[Answer]:A


## Q3: LangGraph state structure
The agent must track AI calls, tool results, tokens, steps and the final reply.

Should the state TypedDict include:
- A) Only what the return dict needs: reply, steps, counters, tool_results **(Recommended)**
- B) Also the conversation history (list of Content objects)
- C) Also intermediate flags like "should_continue"
- D) Other (please describe)

**Why A is recommended:** Keep state minimal. The conversation is local to the function; flags can be computed in the routing edge.

[Answer]:A


## Q4: Routing edge logic
After an AI call, the edge decides whether to call tools, end the conversation, or stop at the limit.

The edge should route to END when:
- A) The model returned text (no tool calls) OR the AI call limit is reached **(Recommended)**
- B) The model returned text only (stop at limit separately)
- C) No tool calls remain AND limit reached
- D) Other (please describe)

**Why A is recommended:** Clean single decision: continue only if tools were requested AND the limit hasn't been hit.

[Answer]:A


## Q5: Steps order and tracking
The return dict must include steps in the order they happened. Each AI call and each tool call gets one step.

Should steps be:
- A) Appended to state["steps"] inside each node, in the order nodes run **(Recommended)**
- B) Built at the end from stored AI and tool results
- C) Tracked separately as ai_steps and tool_steps, then merged
- D) Other (please describe)

**Why A is recommended:** Nodes run in order; appending as you go naturally preserves sequence.

[Answer]:A


## Q6: Tool call error handling
If a tool call fails (for example the MCP server times out or the tool raises an error), should the agent:

- A) Pass the error back to the model as a function response, let it retry or answer anyway **(Recommended)**
- B) Stop immediately and return an error message
- C) Skip the failed tool and continue with others
- D) Other (please describe)

**Why A is recommended:** The model can see the error and either retry with different arguments or tell the user it couldn't complete the request. `model_tools.tool_step()` already formats errors for display.

[Answer]:A


---

## Assumptions

1. **Staff ID pattern**: The only format in employees.csv is a capital E followed by exactly three digits (E012, E017, etc.). The guard will match this pattern case-insensitively because the tests require it.

2. **Refusal wording**: The guard returns plain English suitable for an employee to read, not technical jargon. For example: "I can only show you your own expense claims, not another employee's."

3. **LangGraph version**: `langgraph==1.2.16` is pinned in pyproject.toml and will not be changed. All code will use the API available in that version.

4. **No conversation memory**: This module builds a single-turn agent. Conversation history (message.get("history")) exists in the system but is not used by the agent in this module. The full build may add it later.

5. **Tool selection is the model's job**: The agent doesn't filter or rewrite tool calls. If the model asks for a tool, the agent calls it. The system instruction in `model_tools.py` guides the model's choices.

6. **Token counting**: Summing `usage_metadata` from each AI call gives the total. The tests check this explicitly.

7. **MAX_AI_CALLS enforcement**: The check happens in the routing edge. If `ai_calls >= MAX_AI_CALLS`, route to END even if the model asked for more tools.

8. **State updates in edges are ignored**: This is a LangGraph rule. All state changes (appending steps, incrementing counters, storing replies) happen inside node functions, never in the routing function.

# Execution plan: Module 3b

## Files to change

### 1. guard.py
Fill `refusal_for(text, asker_id)`:
- Use a regex to find all staff IDs in the text (case-insensitive pattern `[Ee]\d{3}`)
- Compare each found ID to the asker's ID (case-insensitive comparison)
- If any found ID doesn't match the asker's, return `{"title": "...", "reason": "..."}`
- Otherwise return `None`

### 2. agent.py
Fill `answer(session, text, asker_id)`:
- Import LangGraph: `StateGraph`, `END`, `TypedDict`
- Import helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- Define a `State` TypedDict with: `conversation` (list of Content), `reply` (str), `steps` (list), `ai_calls` (int), `input_tokens`, `output_tokens`, `total_tokens`, `tool_results` (list), `pending_calls` (list of tool calls)
- Write `model_step(state)`: call `call_model()`, update counters and steps, store pending tool calls if any, extract reply text
- Write `tool_step(state)`: call each pending tool with `call_tool()`, append tool steps, store results, build tool_reply message and append to conversation
- Write `route_after_model(state)`: return "tools" if pending_calls exist and ai_calls < MAX_AI_CALLS, else END
- Build the graph: add nodes, add edges (model → route → tools or END, tools → model)
- Compile and invoke with initial state
- Return the dict with reply, steps, counters, and tool_results

## Tests to write
No new tests needed. The locked tests in `tests/test_module3b.py` cover all requirements.

## What will NOT be done
- Conversation memory across messages (the full build adds this later)
- Questions back to the user for clarification
- A YAML allow-list of approved questions
- Changes to any given files (handler.py, model_tools.py, mcp_runtime.py)
- Changes to the locked test file

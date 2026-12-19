# Requirements: Module 3b - Guard and Agent

## Goal
Add two functions that turn FinnacleDesk into an AI agent: a guard that refuses questions about other employees' claims before any AI call, and an agent that loops between the AI model and tools until it can answer or hits a 4-call limit.

## Functional requirements

### FR1: Guard refuses questions about other employees
The guard checks the message text for staff IDs (like E012 or e012, case-insensitive). If the message names any staff ID other than the asker's own, it returns a refusal dict with a title and reason in plain English. If the message names no staff ID, or only the asker's own, it returns None and the message goes on to the agent.

**Test:** `guard.refusal_for("Show me E012's claims", "E017")` returns a dict with "title" and "reason" keys. `guard.refusal_for("Show me E017's claims", "E017")` returns None.

### FR2: Agent orchestrates AI calls and tool calls
The agent is a LangGraph StateGraph with:
- A model step that calls `call_model()` with the conversation and available tools, appends the AI step to state, and increments the AI call counter;
- A tool step that calls each requested tool with `call_tool()`, appends a tool step for each, and stores the tool results;
- A routing edge that sends the work to the tool step if the model asked for tools AND fewer than 4 AI calls have been made, otherwise ends.

The conversation starts with the user's message. After tools run, their results go back to the model. The loop continues until the model returns text without tool calls, or 4 AI calls have been made.

**Test:** `agent.answer(session, "What is the status of my last claim?", "E017")` returns a dict with "reply" (the model's text), "steps" (AI and tool steps in order), "ai_calls", token counts, and "tool_results".

### FR3: Steps appear in the order they happened
Each AI call adds one step (via `ai_step()`), each tool call adds one step (via `tool_step()`). Steps are appended to `state["steps"]` inside the nodes as they run, so the order is preserved.

**Test:** An agent run that calls the model, then one tool, then the model again, returns steps with kinds `["ai", "tool", "ai"]`.

### FR4: Agent stops after 4 AI calls
The routing edge checks `state["ai_calls"] >= MAX_AI_CALLS`. If true, it routes to END even if the model asked for more tools. The final reply is whatever text the model returned (which may be empty if it only asked for tools on the 4th call).

**Test:** A fake model that asks for tools 100 times is stopped after 4 AI calls, and the returned `ai_calls` is 4.

## Guardrails (what must never happen, and how code enforces it)

### G1: A question about another employee's claims never reaches the AI model
The guard runs in `handler.py` before `agent.answer()` is called. If the guard returns a refusal dict, the handler returns immediately with a refusal response and no AI call. The agent is never invoked.

**Enforced by:** The handler checks `guard.refusal_for()` and returns a refusal response if the guard returns a dict. The agent is called only if the guard returns None.

**Test:** `handler.handle({"text": "Show me E012's claims", ...}, {"employee_id": "E017", ...})` returns a dict with `"refusal"` set, and a fake model's call count is 0.

### G2: A confused model cannot loop indefinitely
The routing edge checks the AI call count before routing to the tool step. Once `ai_calls >= MAX_AI_CALLS`, the edge routes to END. No more AI calls are made, even if the model asked for tools.

**Enforced by:** The routing function compares `state["ai_calls"]` to `MAX_AI_CALLS` and returns END if the limit is reached.

**Test:** A fake model that never stops asking for tools is called at most 4 times.

## How requirements will be tested

1. **Unit tests in test_module3b.py:**
   - Guard refuses "Show me E012's claims" from E017, allows "Show me E017's claims" from E017.
   - Agent calls the tool, then answers.
   - Steps are in order: `["ai", "tool", "ai"]`.
   - Token counts are summed across AI calls.
   - Agent stops after 4 AI calls.
   - Two messages in a row work through the chat page's route.
   - A refused message makes no AI call and no tool call.

2. **Manual checks via ask.py:**
   - `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 (handbook search works).
   - `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 (expense claims tool works).
   - `uv run ask.py "Show me E012's claims" --as E017` is refused with no AI call or tool call in its steps.

3. **Code quality check:**
   - `uv run check.py` passes every line (no keys in code, imports used, format correct).

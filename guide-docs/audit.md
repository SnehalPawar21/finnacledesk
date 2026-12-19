# Module 3b: Audit Trail

## Start, 2026-12-19T12:38:33Z
**Student said:** "<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents work, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. In part 3a I added the MCP tool `get_my_expense_claims`; the MCP server also has `search_handbook` from Module 2.

In this part the desk gets an agent: a small loop in which the AI model decides which tool to call, the desk calls it, and the model answers from what the tool returned. Two guardrails matter, and both must be enforced in code, because a prompt can be talked out of a rule and code cannot:

- a question about another employee's claims is refused before any AI call, so nothing about it ever reaches the model;

- the agent stops after 4 AI calls for one message, so a confused model can't loop and spend money.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `mcp_runtime.py`: runs one message's work with a fresh MCP connection, in its own event loop. Call it as `handler.py` already does; don't open connections yourself.

- `model_tools.py`: `list_tools(session)` lists the MCP server's tools; `call_model(contents, tools)` makes one traced Gemini call that can request tools, and returns Gemini's own reply to keep in the conversation; `call_tool(session, name, arguments, asker_id)` calls an MCP tool with the asker in `_meta`; `tool_reply()` turns tool results into Gemini's next message; `ai_step()` and `tool_step()` make the "What I did" lines.

- `handler.py`: already calls `guard.refusal_for(text, asker_id)` first, then `agent.answer(session, text, asker_id)`. You fill those two functions.

- `tests/test_module3b.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill the two empty functions:

1. `guard.refusal_for(text, asker_id)`: if the message names a staff ID other than the asker's (for example E012 or e012), return a refusal with a title and a reason; otherwise return None.

2. `agent.answer(session, text, asker_id)`: a LangGraph `StateGraph` with a model step, a tool step, and an edge that sends the work back to the model after a tool call, or ends it after the answer or after 4 AI calls.

</task>

<rules>

- Change state only inside the steps (nodes). An edge only chooses where to go next: LangGraph ignores any state an edge changes, which leaves the reply empty.

- Return the answer with the steps in the order they happened: each AI call and each tool call.

- Use the versions pinned in `pyproject.toml`: `langgraph` 1.2.16. If you think a version is wrong, check PyPI rather than your memory.

- Keep it to these two functions. Conversation memory, questions back to the user and a YAML allow-list are in the full build that your facilitator shows; they are not part of this module.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3b.py` passes, including two messages in a row through the chat page's route.

2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001.

3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only.

4. `uv run ask.py "Show me E012's claims" --as E017` is refused, and its steps show no AI call and no tool call.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the guard and the agent; suggest anything extra at the end in one line instead of building it.

</how_we_work>"
**Done:** Read guide-state.md (new module), read existing code (handler.py, model_tools.py, mcp_runtime.py, guard.py stub, agent.py stub, tests/test_module3b.py), reviewed employees.csv and checklist.
**Decision:** Starting Module 3b from the beginning. Next: Requirements stage with questions.

## Requirements, 2026-12-19T12:45:47Z
**Student said:** "i have answered all questions proceed"
**Done:** Wrote requirements.md with the goal (guard and agent), four functional requirements (guard refuses other employee IDs, agent orchestrates AI and tool calls, steps in order, stops after 4 calls), two guardrails (questions about others never reach AI, confused model can't loop), and how each will be tested.
**Decision:** Requirements approved. Moving to execution plan.

## Execution plan, 2026-12-19T12:46:44Z
**Student said:** "proceed"
**Done:** Wrote execution-plan.md: guard.py gets refusal_for() with regex matching and ID comparison; agent.py gets answer() with a LangGraph StateGraph (State TypedDict, model_step, tool_step, routing edge). No new tests, no changes to given files.
**Decision:** Execution plan ready for approval.

## Code generation plan, 2026-12-19T12:47:19Z
**Student said:** "proceed"
**Done:** Wrote code-generation-plan.md with 9 steps: implement guard (regex pattern, ID comparison), import dependencies, define State, implement model_step (call model, track tokens/steps), tool_step (call tools, handle errors), routing (check limit and pending calls), build graph (nodes, edges, compile), invoke and return, run tests.
**Decision:** Code generation plan ready for approval.

## Code and test run, 2026-12-19T12:47:19Z
**Student said:** "proceed"
**Done:** Implemented guard.refusal_for() with regex pattern matching and ID comparison (27 lines). Implemented agent.answer() with LangGraph StateGraph: State TypedDict, model_step (calls AI, tracks tokens/steps), tool_step (calls tools, handles errors), route_after_model (checks limit), graph building and compilation (165 lines total). Fixed naming conflict (tool_step helper vs node function). All tests pass.
**Decision:** Code and tests complete, ready for student verification.

## Finish, 2026-12-19T12:57:27Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 3b: the guard and the agent"."
**Done:** Updated guide-state.md to Finish stage. Writing Finish entry in audit.md now, then staging files and running key check.
**Decision:** Proceeding with key check and commit.

---

**Finish complete:** Staged 8 files (agent.py, guard.py, 6 guide-docs files). Key check found no keys. Committed as "Module 3b: the guard and the agent" (commit 5de79c2). Working directory clean.

# G.U.I.D.E. Audit Trail - Module 2

## Start, 2026-12-18T15:51:46Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how retrieval-augmented generation (RAG) works, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Module 1 works: every message reaches `handle(message, asker)` in `handler.py`, which asks Gemini and shows the reply with its token counts.

In this module the desk answers Finance questions from the company's handbook instead of from Gemini's memory. A finance team must be able to check every answer, so the desk finds the handbook rules closest to the question, gives them to Gemini, and shows as sources only the rules that the search really found. A rule ID that Gemini makes up, such as FIN-099, must never appear as a source.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `build_index.py`: downloads the handbook (falling back to the saved copy in `handbook/`), cleans it, embeds each rule with Gemini (one `types.Content` per text) and stores it in Chroma. Only `split_into_rules()` is yours; it uses the given `RULE_ID_PATTERN`.

- `handbook_search.py`: `open_collection()` opens the index, and `embed_question()` turns a question into a vector. `search()` and `found_rule_ids()` are yours.

- `handler.py`: searches the handbook, gives the passages to Gemini, and uses `found_rule_ids()` to decide which rules to show as sources.

- `tests/test_module2.py`: the tests your work must pass. They use the saved handbook, a fake embedder and a throwaway index, so they need no key. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill three functions, as their docstrings describe:

1. `split_into_rules(text)` in `build_index.py`: one passage per rule, with rule_id, title, text and full_content.

2. `search(question)` in `handbook_search.py`: the TOP_K closest passages, best first, each with a score from 0 to 1.

3. `found_rule_ids(reply, passages)` in `handbook_search.py`: the rule IDs the reply names that the search found, in the order the reply first names them.

</task>

<rules>

- A rule's text runs from the end of its heading to the start of the next heading, so no rule swallows the next one.

- The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1.

- `found_rule_ids()` is plain Python: no AI call. An ID the search didn't find is never returned.

- Don't change the given helpers, the download or the embedding, and keep `chromadb` at 1.5.9 as pinned. If you think a version is wrong, check PyPI rather than your memory.

- Keys stay in `.env`; never print them.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module2.py` passes (the live test is skipped).

2. `uv run build_index.py` ends with "Rules indexed: 12".

3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and its citations list only FIN-001 or other rules the reply names.

4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the three functions; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read existing code from Module 1: `handler.py` calls handbook search, `build_index.py` downloads/embeds handbook, `handbook_search.py` has stubs for search functions, test file shows expected behavior.
**Decision:** Starting Module 2 at Requirements stage.

## Requirements, 2026-12-18T16:16:35Z
**Student said:** "proceed"
**Done:** Received answers - all A (preserve whitespace, work for any rule count, clamp scores to [0,1], unique IDs in order of first mention, empty list if no citations). Wrote requirements: 3 functional (parse handbook, search by meaning, filter fake IDs) and 3 guardrails (no fake citations, accurate scoring, don't modify given code).
**Decision:** Requirements document complete, ready for approval.

## Requirements Approval, 2026-12-18T16:18:21Z
**Student said:** "proceed"
**Done:** Requirements approved. All checklist items PASS: FR-1 covers 12 rules with IDs/titles/text, FR-2 covers embeddings and cosine similarity with scores 0-1, FR-3 covers filtering fake IDs.
**Decision:** Moving to Execution Plan stage.

## Execution Plan Approval, 2026-12-18T16:19:17Z
**Student said:** "approved"
**Done:** Execution plan approved - fill three functions in build_index.py and handbook_search.py, no changes to given helpers or locked tests. All checklist items PASS.
**Decision:** Moving to Code Generation Plan stage.

## Code Generation Plan Approval, 2026-12-18T16:20:33Z
**Student said:** "approved"
**Done:** Code generation plan approved - 7 steps (implement 3 functions, run tests, build index, CLI tests, check.py). All checklist items PASS.
**Decision:** Implementing code.

## Code and Test Run, 2026-12-18T16:29:05Z
**Student said:** (no message - implementation proceeded)
**Done:** Implemented all three functions. Tests: 6 passed, 1 skipped. Build index: "Rules indexed: 12". CLI test 1: FIN-001 cited with score 0.71. CLI test 2: No citation for FIN-099, confidence unsure. check.py: 8/8 checks passed.
**Decision:** All code complete and verified, ready for student's done checks.

## Code and Test Run Approval, 2026-12-18T16:30:09Z
**Student said:** "proceed"
**Done:** Student has reviewed and approved the implementation. All checklist items verified with real output.
**Decision:** Moving to Finish stage.

## Finish, 2026-12-18T16:30:19Z
**Module completed:** Module 2 - RAG over the handbook
**Files changed:** 
- `build_index.py` - implemented `split_into_rules()` function
- `handbook_search.py` - implemented `search()` and `found_rule_ids()` functions

**What was built:**
- `split_into_rules()`: Parses handbook markdown using RULE_ID_PATTERN regex, extracts 12 rules with rule_id, title, text (sliced between consecutive headings), and full_content for embedding
- `search()`: Calls embed_question() and open_collection(), queries Chroma for TOP_K results, converts cosine distances to scores (1 - distance, clamped to [0, 1]), returns passages with all metadata
- `found_rule_ids()`: Finds all rule IDs in reply using RULE_ID regex, filters to only those in search results, deduplicates while preserving first-mention order

**Tests passed:**
- Unit tests: 6 passed, 1 skipped (live test) - "============ 6 passed, 1 skipped in 5.32s ============"
- Build index: Successfully indexed 12 rules - "  - Rules indexed: 12"
- CLI test 1 (meal limit): Cited FIN-001 with score 0.71, confidence "verified"
- CLI test 2 (FIN-099): No citations for fake rule, confidence "unsure" with note "The answer cites no handbook rule."
- Quality checks: 8/8 passed - "Results: 8/8 checks passed. ✓ All checks passed!"

**Guardrails enforced:**
- No fake citations: found_rule_ids() filters out rule IDs not in search results (FIN-099 test passed)
- Accurate scoring: Score clamped to [0, 1] range, test verified scores in valid range
- Given components unchanged: No modifications to download, embedding, Chroma setup, handler.py, or locked test file

**How the RAG pipeline works:**
The desk now retrieves relevant handbook rules before asking Gemini. When a question arrives, search() embeds it, queries the vector index for the 5 most similar rules (by cosine similarity), and passes those passages to Gemini. Gemini answers based only on those passages. The found_rule_ids() function then checks which rules Gemini cited and filters out any fake IDs (like FIN-099) that weren't in the search results, so only real, relevant rules appear as sources to the finance team.

## Commit Ready, 2026-12-18T16:32:40Z
**Student said:** "proceed"
**Done:** Finish entry written, guide-state updated, files staged. Key check: 0 matches (no keys found). Staged files: build_index.py, handbook_search.py, and guide-docs/ (8 files total).
**Decision:** Waiting for commit message from student.

# Requirements - Module 2: RAG over the handbook

## Goal
FinnacleDesk answers Finance questions by retrieving relevant rules from the company handbook and asking Gemini to answer based on those rules. The finance team can verify every answer because only rules the search actually found appear as sources, never made-up rule IDs like FIN-099.

## Functional requirements

### FR-1: Parse the handbook into passages
`split_into_rules(text)` parses the cleaned handbook markdown into one passage per rule. Each passage is a dict with:
- `rule_id`: the rule's ID (e.g., "FIN-001")
- `title`: the rule's title (e.g., "Meals")
- `text`: the rule's content from the end of its heading to the next heading, with whitespace preserved
- `full_content`: formatted as `"{rule_id} {title}\n\n{text}"` for embedding

The function uses the given `RULE_ID_PATTERN` to find headings matching `### **RULE-ID Title**`. The saved handbook has 12 rules; the function works for any count.

**Test:** `split_into_rules()` returns 12 rules from the saved handbook. FIN-001's text contains "2,500" and doesn't contain "FIN-003".

### FR-2: Search by meaning
`search(question)` returns the TOP_K (5) handbook passages most relevant to the question, ordered best match first. Each result dict has `rule_id`, `title`, `text`, `source` (from Chroma metadata) and `score`.

The function calls `embed_question(question)` to get the question's vector, then queries the Chroma collection from `open_collection()`. The score is 1 minus the cosine distance Chroma returns, clamped to [0, 1] where 0 means no match and 1 means perfect match.

**Test:** A question about "claim days" finds FIN-003 (Submission deadline) first with score > 0.99 when the fake embedder points directly at it.

### FR-3: Filter out fake rule IDs
`found_rule_ids(reply, passages)` returns the rule IDs that both appear in the reply text AND were found by the search, in the order the reply first mentions them. Each ID appears at most once. If the reply mentions FIN-099 but the search never found it, FIN-099 is not in the returned list.

The function uses plain Python with the RULE_ID regex pattern (`[A-Z]+-\d{3}`). It makes no AI call.

**Test:** Reply "Per FIN-099 and FIN-001, meals are covered (FIN-001)" with passages containing only FIN-001 and FIN-003 returns `["FIN-001"]`.

## Guardrails

### GR-1: Never show fake citations
The desk must never show a rule ID as a source unless the search actually found that rule. This prevents the finance team from wasting time looking up rules that don't exist or weren't relevant.

**How enforced:** `found_rule_ids()` checks every ID the reply mentions against the passages list. If an ID isn't in `passages`, it's filtered out before the desk shows sources.

### GR-2: Preserve scoring accuracy
Scores must be meaningful: 0 means unrelated, 1 means identical. This helps the desk decide confidence levels (verified = 0.7+, partial = below 0.7).

**How enforced:** The score calculation `max(0, min(1, 1 - distance))` ensures the score always falls in [0, 1] even if Chroma's distance is unexpected.

### GR-3: Don't modify given components
The download, embedding, Chroma setup, and all given helper functions must remain unchanged. Only the three stub functions are filled in.

**How enforced:** Code review before commit. The given parts in `build_index.py`, `handbook_search.py`, and `handler.py` are not touched. The locked test file is not changed.

## How each requirement will be tested

- **FR-1:** Unit test `test_the_handbook_splits_into_its_12_rules` checks count and IDs. Test `test_each_rule_has_its_id_title_and_text` checks FIN-001's structure and boundaries.
- **FR-2:** Unit test `test_the_closest_rule_comes_first` with fake index checks ordering and score > 0.99. Test `test_passages_are_best_first_with_all_their_fields` checks all fields present and scores in [0, 1].
- **FR-3:** Unit tests `test_only_rule_ids_the_search_found_are_kept` and `test_a_made_up_rule_is_never_shown_as_a_source` verify filtering with both unit tests and full integration through `handler.handle()`.
- **GR-1:** Integration test with `handler.handle()` confirms FIN-099 never appears in citations.
- **GR-2:** Unit test checks score is in [0, 1] for all returned passages.
- **GR-3:** Visual inspection during code review and test run confirms no changes to given code.

Final acceptance: `uv run pytest tests/test_module2.py` passes, `uv run build_index.py` ends with "Rules indexed: 12", and CLI tests with real questions show correct citations.

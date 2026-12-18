# Execution Plan - Module 2: RAG over the handbook

## Files to change

### 1. `build_index.py`
**Function to fill:** `split_into_rules(text)`

**What it does:** Parse the cleaned handbook markdown using the given `RULE_ID_PATTERN` regex to find all headings. For each rule, extract its ID (group 1), title (group 2), and text (from end of heading to next heading or end of handbook). Return a list of dicts with `rule_id`, `title`, `text`, and `full_content`.

**Why this file:** The handbook indexing pipeline calls this function to split the downloaded handbook before embedding. The rest of `build_index.py` stays unchanged.

### 2. `handbook_search.py`
**Functions to fill:** `search(question)` and `found_rule_ids(reply, passages)`

**What they do:**
- `search()`: Call `embed_question()` to vectorize the question, call `open_collection()` to get the Chroma collection, query it for TOP_K results, and return passages with scores (1 - distance, clamped to [0, 1]).
- `found_rule_ids()`: Find all rule IDs in the reply using the RULE_ID regex, keep only those that appear in passages (checking `passage["rule_id"]`), and return them in order of first appearance with no duplicates.

**Why this file:** These functions implement the RAG retrieval and citation filtering that `handler.py` already calls.

## Tests

### Unit tests (no changes)
`tests/test_module2.py` is locked. All existing tests must pass:
- `test_the_handbook_splits_into_its_12_rules`: checks rule count and IDs
- `test_each_rule_has_its_id_title_and_text`: checks FIN-001 structure
- `test_the_closest_rule_comes_first`: checks search ordering with fake index
- `test_passages_are_best_first_with_all_their_fields`: checks all fields and score range
- `test_only_rule_ids_the_search_found_are_kept`: checks filtering logic
- `test_a_made_up_rule_is_never_shown_as_a_source`: integration test with handler
- `test_live_the_meal_question_finds_fin_001`: live test (skipped unless RUN_LIVE=1)

### Integration tests (manual)
After unit tests pass:
1. Build the index: `uv run build_index.py` should end with "Rules indexed: 12"
2. Test real citation: `uv run ask.py "What is my meal limit?" --as E012` should cite FIN-001
3. Test fake ID filtering: `uv run ask.py "What does rule FIN-099 say?" --as E012` should show no citation for FIN-099
4. Run quality checks: `uv run check.py` must pass all lines

## What we will NOT do

- **No changes to given helpers:** `open_collection()`, `embed_question()`, the download logic, the embedding loop, or Chroma setup remain unchanged
- **No changes to handler.py:** The integration with RAG is already complete
- **No changes to locked test file:** `tests/test_module2.py` is not modified
- **No new dependencies:** Use only what's already in `pyproject.toml`
- **No .env changes:** Keys stay as they are

## Order of work

1. Implement `split_into_rules()` in `build_index.py`
2. Implement `search()` in `handbook_search.py`
3. Implement `found_rule_ids()` in `handbook_search.py`
4. Run unit tests to verify all three functions
5. Build index and test with real questions
6. Run `check.py` for final validation

This is one unit of work: three tightly coupled functions that together implement the RAG pipeline.

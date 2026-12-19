# Code Generation Plan - Module 2: RAG over the handbook

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings with their positions
- [x] For each match, extract `rule_id` (group 1) and `title` (group 2)
- [x] Calculate text boundaries: start = end of current heading line, end = start of next heading (or end of text for last rule)
- [x] Extract the text slice and strip leading/trailing whitespace
- [x] Build `full_content = f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with keys: `rule_id`, `title`, `text`, `full_content`

**Why this approach:** `finditer()` gives us both the matched groups and their positions in the text. We can then slice between consecutive matches to get each rule's content. Stripping whitespace ensures clean text boundaries without swallowing the content.

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the question vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query the collection: `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract results: for each result, get metadata and distance
- [x] Calculate score: `max(0.0, min(1.0, 1 - distance))` for each passage
- [x] Build result dicts with `rule_id`, `title`, `text`, `source` (from metadata) and `score`
- [x] Return the list (already ordered best-first by Chroma)

**Why this approach:** Chroma's `query()` returns results ordered by similarity. Converting distance to score (1 - distance) makes it intuitive: higher is better. Clamping to [0, 1] protects against unexpected distance values.

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Build a set of passage rule IDs: `passage_ids = {p["rule_id"] for p in passages}`
- [x] Find all rule IDs in reply: `RULE_ID.findall(reply)`
- [x] Filter to keep only IDs in `passage_ids`
- [x] Remove duplicates while preserving order: use a set to track seen IDs, build list in order
- [x] Return the filtered, deduplicated list

**Why this approach:** A set lookup is fast for checking if each mentioned ID was actually found. Deduplication with order preservation is a classic Python pattern: iterate once, skip IDs we've seen before, keeping first occurrence.

## Step 4: Run unit tests
- [x] Execute `uv run pytest tests/test_module2.py`
- [x] Verify all tests pass (live test skipped)
- [x] Check test output for the summary line showing passed count

## Step 5: Build the index with real data
- [x] Execute `uv run build_index.py`
- [x] Verify it completes without errors
- [x] Confirm the final line says "Rules indexed: 12"

## Step 6: Test with real questions via CLI
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Check that FIN-001 appears in citations
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify that FIN-099 does NOT appear in citations

## Step 7: Final quality checks
- [x] Execute `uv run check.py`
- [x] Verify every check passes
- [x] Review output for any warnings or issues

## Technical notes

**Regex pattern usage:** The given `RULE_ID_PATTERN` is `re.compile(r'### \*\*([A-Z]+-\d{3}) (.+?)\*\*', re.MULTILINE)`. Group 1 captures the ID, group 2 captures the title. The `RULE_ID` pattern in handbook_search.py is `re.compile(r"\b[A-Z]+-\d{3}\b")` for finding IDs in text.

**Chroma query structure:** Returns a dict with keys `ids`, `distances`, `metadatas`, `documents`. Each is a list of lists (one inner list per query). Since we query with one embedding, we access index [0] of each.

**Score calculation example:** If Chroma returns distance 0.15, score = 1 - 0.15 = 0.85 (85% similarity). If distance is somehow 1.5, score = max(0, min(1, 1 - 1.5)) = max(0, -0.5) = 0.

**Deduplication pattern:**
```python
seen = set()
result = []
for item in items:
    if item not in seen:
        seen.add(item)
        result.append(item)
return result
```

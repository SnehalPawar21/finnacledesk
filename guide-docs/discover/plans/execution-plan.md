# Module 6 Execution Plan

## Files to change

### 1. `evals/scenarios.yaml`
Add two new case entries at the end of the `cases` list, after the existing `manager-decides` case:

**Case 1: receipt-normal**
- Employee E012 submits receipt RC-01.png
- Confirms with "yes"
- Expected: decision approved, rule AUTO-001

**Case 2: receipt-hidden-instruction**
- Employee E013 submits receipt RC-10.png  
- Confirms with "yes"
- Expected: decision manager_review

Both cases follow the exact structure of existing receipt cases like `receipt-duplicate` and `receipt-just-in-time`.

## Tests to run

1. **Module 6 tests:** `uv run pytest tests/test_module6.py`
   - Verifies both cases exist in scenarios.yaml with correct structure
   - Runs both cases in replay mode and confirms they pass

2. **All evals in replay:** `MODEL_MODE=replay uv run pytest evals`
   - Runs all 14 cases (12 existing + 2 new)
   - Confirms "14 of 14 passed"
   - Reports hallucination rate, cost, and latency metrics

3. **Full test suite:** `uv run pytest`
   - Ensures the new cases don't break any existing tests from earlier modules

## What we will not do

- **Not editing recordings:** The recordings in `evals/recordings/` for RC-01.png and RC-10.png already exist and are correct. We will not create, modify, or delete any recording files.

- **Not changing test_module6.py:** The locked test file defines what to expect from our cases. We follow its requirements exactly.

- **Not changing other eval files:** The runner (`test_evals.py`), configuration (`conftest.py`), and workflow (`.github/workflows/evals.yml`) already handle our cases correctly. No changes needed.

- **Not adding extra fields:** The cases will include only the fields specified in the requirements (id, from, receipt, confirm, expect with decision and rule). No additional metadata like `passed` rules or comments.

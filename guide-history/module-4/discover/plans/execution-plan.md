# Execution Plan: Module 4 — Claim Decision in Code

## Files to Change

### 1. `claim_rules.py`
Replace the `raise NotImplementedError` in `decide_claim()` with the implementation of the three business rules.

**Changes:**
- Build a set of (normalized_vendor, date) tuples from `earlier_claims` for efficient duplicate detection
- Check FIN-001: compare claim amount against meal limit for the employee's grade
- Check FIN-003: parse expense_date, compute age in days, compare to max_age_days
- Check FIN-008: check if (normalized vendor, expense date) is in the duplicate set
- Build the checks list with all three checks (rule_id, name, checked description, passed boolean)
- Determine decision and decided_by based on which rules passed or failed
- Return the result dict with decision, decided_by, and checks

This is the only file that changes.

## Tests to Write

No new tests are needed. The locked test file `tests/test_module4.py` has 11 tests that fully cover the requirements:

- Meal limit: at limit, over limit, by grade, no known grade (4 tests)
- Deadline: 30 days passes, 31 days fails (2 tests)
- Duplicate: same vendor and date, same vendor different date (2 tests)
- Decision priority: all pass, duplicate wins over deadline (2 tests)
- Check structure: each check has the required fields (1 test)

Additional verification will use the full flow: file receipt RC-14.png as E012 and confirm automatic approval.

## What Will Not Be Done

This module only implements `decide_claim()`. It does not:

- Change the AUTO-001 guardrails in `claim_decision.py` (already working)
- Add logging or audit trail within decide_claim (keep it pure)
- Add validation for malformed input (the function expects valid input from the claim flow)
- Change the receipt reading, confirm/cancel flow, or database layer (already working from earlier modules)
- Add new tests (the locked tests are sufficient)

## Implementation Order

1. Read the locked test file one more time to confirm the expected behavior
2. Implement the vendor normalization helper (lowercase, collapse spaces, strip)
3. Build the duplicate detection set from earlier_claims
4. Implement FIN-001 check (meal limit)
5. Implement FIN-003 check (deadline)
6. Implement FIN-008 check (duplicate)
7. Implement decision logic (determine decision and decided_by)
8. Build and return the result dict
9. Run `uv run pytest tests/test_module4.py` to verify
10. Run `uv run pytest` to confirm earlier tests still pass
11. Test the full flow with RC-14.png
12. Run `uv run check.py` to verify code quality

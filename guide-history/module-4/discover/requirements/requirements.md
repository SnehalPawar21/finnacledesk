# Requirements: Module 4 — Claim Decision in Code

## Goal

Implement `decide_claim()` in `claim_rules.py` to automatically decide expense claims using three business rules: meal limit by grade, 30-day deadline, and duplicate detection. The function must remain pure (no AI calls, no file access, no database, no system clock) so it's easy to test and impossible to manipulate through prompt injection.

## Functional Requirements

### FR-1: Meal Limit Rule (FIN-001)
Check the claim amount against the meal limit for the employee's grade. The limits are: grade 1 = ₹1,500, grade 2 = ₹2,000, grade 3 = ₹2,500.

- A claim at or under the limit passes FIN-001
- A claim over the limit fails FIN-001 and triggers manager review
- An empty grade or a grade with no defined limit fails FIN-001 and triggers manager review (we never approve what we can't verify)

**Test:** Compare the claim amount as a number against the limit from `rules["meal_limit"][grade]`. Record what was compared in the check.

### FR-2: Deadline Rule (FIN-003)
Check that the expense is not too old. Claims must be filed within 30 calendar days of the expense date.

- An expense 30 days old or less passes FIN-003
- An expense 31 days old or more fails FIN-003 and is refused with decided_by "FIN-003"

**Test:** Parse `claim["expense_date"]` as a date using `datetime.date.fromisoformat()`, compute `(today - expense_date).days`, and compare to `rules["max_age_days"]`.

### FR-3: Duplicate Rule (FIN-008)
Check that this claim is not a duplicate of an earlier claim already filed by the same employee. A duplicate is defined as the same vendor and the same expense date. Vendor matching ignores case and extra spaces.

- Build a set of (normalized_vendor, expense_date) tuples from `earlier_claims` once at the start
- Normalize each vendor by converting to lowercase, collapsing multiple spaces to one, and stripping leading/trailing spaces
- Check if (normalized vendor, expense date) is in the set: if yes, refuse with decided_by "FIN-008"

**Test:** For a claim with vendor "Cafe  Aroma " and date "2026-12-07", normalize to "cafe aroma". If an earlier claim has vendor "CAFE AROMA" and the same date, it's a duplicate. Same vendor on a different date is not a duplicate.

### FR-4: Decision Logic
Evaluate all three rules in order (FIN-001, FIN-003, FIN-008) and return all three checks, even when one fails. The decision is determined by which rules pass or fail:

- **Refused** if FIN-008 fails (duplicate takes priority)
- **Refused** if FIN-003 fails and FIN-008 passed (too old)
- **Manager review** if FIN-001 fails and both FIN-003 and FIN-008 passed (over limit or unknown grade)
- **Approved** only if all three rules pass, with decided_by "AUTO-001"

The result always includes all three checks, each with `rule_id`, `name`, `checked` (a readable sentence describing what was compared), and `passed` (boolean).

## Guardrails

### GR-1: Pure Function — No External Dependencies
`decide_claim()` must not call any AI model, read any file, access any database, or check the system clock. Everything it needs arrives as arguments. This makes the function:

- Easy to test with predictable inputs and outputs
- Impossible to manipulate through prompt injection (no AI call to fool)
- Fast and deterministic (the same inputs always give the same result)

**Enforcement:** The function signature accepts `claim`, `rules`, `earlier_claims`, and `today` as arguments. The implementation uses only these arguments and built-in Python operations (no imports except `datetime.date` for type hints, already in the file).

### GR-2: Conservative Approval — Manager Review for Ambiguity
Anything not clearly acceptable must go to manager review, never to automatic approval. This applies to:

- Claims over the meal limit for the employee's grade
- Employees with an empty grade or a grade not in the rules
- Claims that pass all three rules but have other issues (handled by `claim_decision.py`, not by `decide_claim()`)

**Enforcement:** The decision logic returns "manager_review" when FIN-001 fails (over limit or no limit found) and returns "approved" only when all three rules pass.

### GR-3: Refusals Stand — No Override
When FIN-003 or FIN-008 fails, the claim is refused outright. A refused claim does not go to manager review; it is simply denied.

**Enforcement:** The decision logic returns "refused" when FIN-008 fails (duplicate) or FIN-003 fails (too old), with the appropriate rule ID in `decided_by`.

### GR-4: Efficient Duplicate Detection
Duplicate detection must check each claim in constant time, not linear time, so the function performs well even with many earlier claims.

**Enforcement:** Build a set of (normalized_vendor, date) tuples once from `earlier_claims` at the start. Each duplicate check is then a single set membership test, O(1) instead of O(n).

## How Each Requirement Will Be Tested

- **FR-1:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

- **FR-2:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

- **FR-3:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`

- **FR-4:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_a_duplicate_wins_over_the_deadline`, `test_each_check_says_what_was_compared`

- **GR-1:** No test can verify this directly, but the function signature and implementation are reviewed. The function uses only its arguments.

- **GR-2, GR-3:** Covered by the decision logic tests above.

- **GR-4:** No performance test in the locked test file, but the implementation is reviewed. Building the set once is straightforward and clearly efficient.

Additional verification through the full flow: file RC-14.png as E012 (grade 3, within all limits) and confirm it's approved automatically.

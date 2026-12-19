# Requirement Verification Questions: Module 4

## Questions

### 1. Rule check order and short-circuit behavior
When multiple rules fail, should `decide_claim()` evaluate all three rules and return all checks, or stop at the first failure?

**Options:**
- A) Evaluate all three rules every time and return all checks (recommended)
- B) Stop at the first failure and return only checks up to that point
- C) Evaluate all but only return the first failed rule
- D) Other (please describe)

**Recommendation:** A — The tests show that all three checks appear in the result even when a rule fails, and knowing what else passed or failed helps the manager understand the full picture. For example, `test_a_duplicate_wins_over_the_deadline` expects both rules to be checked.

[Answer]:A

---

### 2. Vendor normalization details
To compare vendors ignoring capitals and extra spaces, should we also strip leading/trailing spaces?

**Options:**
- A) Normalize by: lowercase, collapse multiple spaces to one, strip leading/trailing (recommended)
- B) Only lowercase and collapse internal spaces, keep leading/trailing
- C) Only lowercase, leave all spaces unchanged
- D) Other (please describe)

**Recommendation:** A — The test shows `"Cafe  Aroma "` (with extra internal space and trailing space) should match `"CAFE AROMA"`, which requires all three normalizations.

[Answer]:A

---

### 3. Date parsing from expense_date string
The claim's `expense_date` arrives as a string like "2026-12-07". Should we handle invalid date formats gracefully?

**Options:**
- A) Parse with datetime.date.fromisoformat() and let it raise ValueError on bad input (recommended)
- B) Try parsing, return manager_review if the date is invalid
- C) Try parsing, return refused if the date is invalid
- D) Other (please describe)

**Recommendation:** A — This is a pure function with controlled input from the claim flow. If the date is invalid, that's a bug upstream that should surface as an exception rather than being hidden. The tests only use valid ISO dates.

[Answer]:A

---

### 4. Amount comparison type
The claim amount is a number (int or float). Should we handle it as given, or explicitly convert?

**Options:**
- A) Use the amount as given, compare as numbers (recommended)
- B) Explicitly convert to float before comparing
- C) Round to two decimal places first
- D) Other (please describe)

**Recommendation:** A — The docstring says amount is "rupees, a number", and the tests pass both ints and floats. Python's numeric comparison handles this correctly without explicit conversion.

[Answer]:A

---

### 5. The "checked" field format
Each check needs a "checked" field describing what was compared. How detailed should this be?

**Options:**
- A) One clear sentence per check, e.g., "₹2,600 against limit ₹2,500 for grade 3" (recommended)
- B) Short phrase, e.g., "2600 vs 2500"
- C) Structured format, e.g., "amount: 2600, limit: 2500"
- D) Other (please describe)

**Recommendation:** A — The test `test_each_check_says_what_was_compared` checks that "checked" exists and is truthy. Clear sentences help the student and the manager understand what happened. The format in `claim_decision.py`'s AUTO-001 checks uses readable sentences.

[Answer]:A

---

### 6. Manager review conditions
When should a claim go to manager review rather than approval?

**Options:**
- A) When over the meal limit, OR when the grade has no limit defined (recommended)
- B) Only when over the meal limit
- C) When over limit, no limit defined, OR on the deadline boundary (exactly 30 days)
- D) Other (please describe)

**Recommendation:** A — The docstring and test `test_no_known_limit_for_the_grade_goes_to_the_manager` make this clear: unknown grades get manager review. The test `test_thirty_days_old_passes` shows that exactly 30 days is fine, so no boundary ambiguity.

[Answer]:A

---

## Assumptions

Based on the code, tests, and docstring, I'm making these assumptions:

1. **Duplicate check is case-insensitive and space-insensitive:** The test `test_a_duplicate_is_refused_by_fin_008` explicitly shows `"Cafe  Aroma "` matching `"CAFE AROMA"`.

2. **Age calculation is in calendar days:** 30 days old passes, 31 fails. The difference between `today` and `expense_date` is compared to `max_age_days`.

3. **Empty or missing grade triggers manager review:** An empty grade string (`""`) means no known limit, so the claim cannot be automatically approved.

4. **Rules are always checked in order FIN-001, FIN-003, FIN-008:** The docstring states "in this order" and tests verify this order in the checks list.

5. **Refused wins over manager review:** If FIN-003 or FIN-008 fails, the decision is "refused" with that rule as decided_by, even if FIN-001 would have sent it to manager review.

6. **A claim passing all three rules but requiring manager review for other reasons returns "approved" from decide_claim():** The function only decides based on the three rules. The AUTO-001 guardrails in `claim_decision.py` can downgrade an approval to manager review afterward.

Please confirm or correct any of these before I write the requirements document.

"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: lowercase, collapse multiple spaces to one, strip leading/trailing."""
    return " ".join(vendor.split()).lower()


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Build duplicate detection set once for O(1) lookup
    duplicates = {
        (_normalize_vendor(ec["vendor"]), ec["expense_date"])
        for ec in earlier_claims
    }

    # FIN-001: Meal limit for grade
    grade = claim["grade"]
    amount = claim["amount"]
    limit = rules["meal_limit"].get(grade)
    
    if limit is not None:
        fin001_passed = amount <= limit
        fin001_checked = f"₹{amount:,.2f} against limit ₹{limit:,.2f} for grade {grade}"
    else:
        fin001_passed = False
        grade_display = f'"{grade}"' if grade else "(empty)"
        fin001_checked = f"Grade {grade_display} has no defined meal limit"
    
    fin001 = {
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": fin001_checked,
        "passed": fin001_passed
    }

    # FIN-003: Deadline (filed within max_age_days)
    expense_date = date.fromisoformat(claim["expense_date"])
    age_days = (today - expense_date).days
    max_age_days = rules["max_age_days"]
    fin003_passed = age_days <= max_age_days
    
    fin003 = {
        "rule_id": "FIN-003",
        "name": "Filed within deadline",
        "checked": f"{age_days} days old (expense date {expense_date}), deadline is {max_age_days} days",
        "passed": fin003_passed
    }

    # FIN-008: Duplicate check
    normalized_vendor = _normalize_vendor(claim["vendor"])
    claim_key = (normalized_vendor, claim["expense_date"])
    fin008_passed = claim_key not in duplicates
    
    fin008 = {
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": f'Vendor "{claim["vendor"]}" on {claim["expense_date"]}',
        "passed": fin008_passed
    }

    # Collect checks in order
    checks = [fin001, fin003, fin008]

    # Determine decision and decided_by based on which rules passed
    if not fin008_passed:
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        decision = "refused"
        decided_by = "FIN-003"
    elif not fin001_passed:
        decision = "manager_review"
        decided_by = ""
    else:
        # All three rules passed
        decision = "approved"
        decided_by = "AUTO-001"

    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }

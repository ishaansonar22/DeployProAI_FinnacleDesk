"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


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
    def normalize_vendor(vendor: str) -> str:
        """Normalize vendor name: strip, collapse spaces, lowercase."""
        return " ".join(vendor.split()).lower()

    def rupees(amount: float) -> str:
        """Format rupees for display."""
        return f"₹{amount:,.0f}" if float(amount).is_integer() else f"₹{amount:,.2f}"

    # Parse expense date
    try:
        expense_date = date.fromisoformat(claim["expense_date"])
    except (ValueError, KeyError, TypeError):
        # Invalid date goes to manager_review (safe default)
        return {
            "decision": "manager_review",
            "decided_by": "",
            "checks": [
                {"rule_id": "FIN-001", "name": "Meal limit", "checked": "unable to verify (invalid expense date)", "passed": False},
                {"rule_id": "FIN-003", "name": "Deadline", "checked": "unable to verify (invalid expense date)", "passed": False},
                {"rule_id": "FIN-008", "name": "Duplicate", "checked": "unable to verify (invalid expense date)", "passed": False},
            ]
        }

    # Build duplicate-check set
    duplicates = set()
    for earlier in earlier_claims:
        try:
            earlier_vendor = normalize_vendor(earlier["vendor"])
            earlier_date = date.fromisoformat(earlier["expense_date"])
            duplicates.add((earlier_vendor, earlier_date))
        except (ValueError, KeyError, TypeError):
            # Skip invalid earlier claims
            pass

    # Initialize checks list
    checks = []

    # Check FIN-001: Meal limit (first in the list)
    grade = claim.get("grade", "").strip()
    meal_limits = rules["meal_limit"]
    amount = float(claim["amount"])

    if grade in meal_limits:
        limit = meal_limits[grade]
        limit_ok = amount <= limit
        checks.append({
            "rule_id": "FIN-001",
            "name": "Meal limit",
            "checked": f"{rupees(amount)} against grade {grade} limit {rupees(limit)}",
            "passed": limit_ok
        })
    else:
        # No known limit for this grade
        checks.append({
            "rule_id": "FIN-001",
            "name": "Meal limit",
            "checked": f"grade '{grade}' has no known meal limit",
            "passed": False
        })
        limit_ok = False

    # Check FIN-003: Deadline (second in the list)
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    deadline_ok = age_days <= max_age
    checks.append({
        "rule_id": "FIN-003",
        "name": "Deadline",
        "checked": f"{age_days} days old, deadline {max_age} days",
        "passed": deadline_ok
    })

    # Check FIN-008: Duplicate (third in the list)
    claim_vendor_normalized = normalize_vendor(claim["vendor"])
    is_duplicate = (claim_vendor_normalized, expense_date) in duplicates
    checks.append({
        "rule_id": "FIN-008",
        "name": "Duplicate",
        "checked": f"vendor '{claim['vendor']}' on {expense_date}",
        "passed": not is_duplicate
    })

    # Determine decision based on which rules failed
    # Refusal priority: FIN-008 (duplicate) first, then FIN-003 (deadline)
    if is_duplicate:
        return {"decision": "refused", "decided_by": "FIN-008", "checks": checks}
    
    if not deadline_ok:
        return {"decision": "refused", "decided_by": "FIN-003", "checks": checks}
    
    # If all three checks passed, approve
    if all(c["passed"] for c in checks):
        return {"decision": "approved", "decided_by": "AUTO-001", "checks": checks}
    
    # Otherwise (e.g., over limit or unknown grade), manager review
    return {"decision": "manager_review", "decided_by": "", "checks": checks}

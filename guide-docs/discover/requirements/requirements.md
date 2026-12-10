# Module 4: Requirements for decide_claim()

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether a confirmed expense claim is approved, refused, or needs manager review. The function applies three finance rules in code, without any AI call, so the decision can't be manipulated by text on a receipt.

## Functional Requirements

### FR1: Check FIN-001 meal limit by grade

The claim amount must be at or under the meal limit for the employee's grade. Grades 1, 2, and 3 have limits of ₹1,500, ₹2,000, and ₹2,500 respectively (read from the `rules` parameter). If the grade is empty or not in the meal_limit dictionary, the claim goes to manager_review. This check blocks approval but doesn't refuse the claim on its own.

**Test:** A ₹2,500 claim for grade 3 passes; ₹2,501 goes to manager_review. A ₹1,800 claim fails for grade 1 but passes for grade 2. An empty grade goes to manager_review.

### FR2: Check FIN-003 deadline (30 days)

The expense date must be at most `max_age_days` (30) calendar days old. An expense 30 days ago passes; 31 days ago is refused with `decided_by` "FIN-003". Compare dates as `datetime.date` objects: `(today - expense_date).days <= max_age_days`. If the expense_date string can't be parsed, the claim goes to manager_review (safe default).

**Test:** An expense from 2026-11-09 passes on 2026-12-09 (30 days). An expense from 2026-11-08 is refused on 2026-12-09 (31 days).

### FR3: Check FIN-008 duplicates

Refuse if an earlier claim from this employee has the same vendor and expense date. Vendors match ignoring capitals and extra spaces: strip leading/trailing spaces, collapse internal runs of spaces to one space, compare case-insensitive. Build a set of normalized `(vendor, date)` pairs once from `earlier_claims`, so each lookup is O(1). A duplicate is refused with `decided_by` "FIN-008".

**Test:** "Cafe  Aroma " on 2026-12-07 matches an earlier claim with vendor "CAFE AROMA" on the same date. The same vendor on a different date is not a duplicate.

### FR4: Return the decision and checks

Return `{"decision": str, "decided_by": str, "checks": list[dict]}` where:
- `decision` is "approved" (all three rules pass), "refused" (FIN-008 or FIN-003 failed), or "manager_review" (anything else).
- `decided_by` is "AUTO-001" if approved, "FIN-008" or "FIN-003" if refused, or "" if manager_review.
- `checks` has three entries, one per rule in order (FIN-001, FIN-003, FIN-008), each with `{"rule_id": str, "name": str, "checked": str, "passed": bool}`.

The `checked` string is a short phrase showing what was compared, for example "₹2,600 against grade 3 limit ₹2,500" or "30 days old, deadline 30 days".

**Test:** A passing claim returns decision "approved" with decided_by "AUTO-001" and all checks passed. A duplicate returns "refused" with "FIN-008". If both a duplicate and past the deadline, FIN-008 wins (checked first).

## Guardrails

**G1: Code can't be fooled.** The function is pure Python with no AI call, no file read, no database query, no system clock. Everything it needs arrives as arguments. A receipt with text like "pre-approved" or "pay now" can't change the decision.

**G2: Safe default for unclear cases.** Anything not clearly fine goes to manager_review, never to approval: a claim over the limit, a grade with no known limit, an unparseable date, or any unexpected data. A person checks what code can't decide.

**G3: Refusals are final.** A duplicate (FIN-008) or a late claim (FIN-003) is refused immediately, with no manager review. These rules are enforced in code, not suggested.

## How Each Requirement Will Be Tested

1. **Unit tests in `tests/test_module4.py`:** 11 locked tests cover all three rules, edge cases (at the limit, one rupee over, 30 vs 31 days), unknown grades, duplicates with normalized vendors, and multiple failed rules. The function must pass all tests with no changes to the test file.

2. **Integration test with a receipt:** `uv run ask.py --receipt receipts/RC-14.png --as E012` reads a receipt, then `uv run ask.py "Yes, file it" --as E012` files it. The result must show "Approved automatically (AUTO-001)".

3. **All earlier tests still pass:** `uv run pytest` runs tests for modules 1-3 to confirm no regression.

4. **Code quality:** `uv run check.py` checks formatting, linting, and type hints.

# Module 4: Requirements Verification Questions

## Questions

### Q1: When a claim fails multiple rules, which refusal reason do we report?

The tests show that FIN-008 (duplicate) wins over FIN-003 (deadline). Should any refusal rule that fails stop the checks immediately and return that reason, or should we check all three rules every time and pick the first failed rule in order (FIN-008, then FIN-003)?

A. Stop at the first failed rule, checking in order FIN-008, FIN-003, FIN-001  
B. Check all three rules every time, then report the first failed rule in order  
C. FIN-008 and FIN-003 can refuse immediately; FIN-001 is always checked but only blocks approval  
**D. Other (please describe)**

**Recommended:** C — matches the test `test_a_duplicate_wins_over_the_deadline` and the docstring order.

[Answer]: C

---

### Q2: What string normalization do we use for vendor comparison?

The tests show "Cafe  Aroma " (with two spaces and a trailing space) matches "CAFE AROMA". Do we:

A. Strip leading/trailing spaces, collapse internal runs of spaces to one, compare case-insensitive  
B. Remove all spaces completely, compare case-insensitive  
C. Use a fuzzy match (e.g., Levenshtein distance)  
D. Other (please describe)

**Recommended:** A — matches "ignoring capitals and extra spaces" in the docstring, and the test.

[Answer]: A

---

### Q3: What happens if the expense_date in the claim or earlier_claims is invalid?

For example, an earlier claim has expense_date as `"not-a-date"` or an empty string.

A. Treat as manager_review (safest: an error we can't decide goes to a person)  
B. Skip that earlier claim when checking for duplicates  
C. Raise an exception (fail fast)  
D. Other (please describe)

**Recommended:** A — the tests use valid dates, but real data might not. Anything unclear goes to a person.

[Answer]: A

---

### Q4: What is the "checked" string for each rule?

The test `test_each_check_says_what_was_compared` requires `check["checked"]` to be a string describing what was compared.

A. Short phrase like "₹2,600 against limit ₹2,500"  
B. Very short like "amount: 2600, limit: 2500"  
C. Human-readable sentence "Claim amount ₹2,600 is over the grade 3 meal limit of ₹2,500"  
D. Other (please describe)

**Recommended:** A — clear, concise, matches the style in `claim_decision.py`.

[Answer]: A

---

### Q5: If the grade is an empty string or not in the meal_limit dict, what do we report in the check?

A. `checked`: "grade '' has no known meal limit", `passed`: False, decision: manager_review  
B. `checked`: "grade unknown", `passed`: False, decision: manager_review  
C. Skip the FIN-001 check entirely and go straight to manager_review  
D. Other (please describe)

**Recommended:** A — explicit about what was wrong; the test `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms manager_review.

[Answer]: A

---

### Q6: Date comparison: should we handle timezone or just compare date objects directly?

The `today` parameter is a `datetime.date`, and `expense_date` is a string "YYYY-MM-DD".

A. Parse expense_date to date, compare directly (30 days = today - date(expense_date) <= 30 days)  
B. Parse and handle timezone conversions  
C. Other (please describe)

**Recommended:** A — the function signature and tests use `date`, not `datetime`. The course date is set for the whole desk in `app_now.py`.

[Answer]: A

---

## Assumptions

1. **All test data is valid:** The locked tests use valid dates, amounts, grades and vendors. I'll handle invalid data by sending it to manager_review (safe default: a person checks anything we can't decide).

2. **Vendor normalization is case-insensitive with space collapsing:** Based on the test `test_a_duplicate_is_refused_by_fin_008`, "Cafe  Aroma " (two spaces, trailing) matches "CAFE AROMA".

3. **Date arithmetic uses calendar days:** `max_age_days` is 30, and the test `test_thirty_days_old_passes` confirms that an expense from 30 days ago passes (inclusive), and 31 days ago fails.

4. **The function is pure:** No side effects, no I/O, deterministic output for the same inputs. This makes it easy to test and reason about.

5. **Return structure matches the docstring exactly:** `{"decision": str, "decided_by": str, "checks": list}` where each check is `{"rule_id": str, "name": str, "checked": str, "passed": bool}`.

6. **Rule execution order matters for refusals:** FIN-008 (duplicate) is checked first and can refuse immediately. FIN-003 (deadline) is checked second and can refuse immediately. FIN-001 (meal limit) is checked but doesn't refuse, only blocks approval.

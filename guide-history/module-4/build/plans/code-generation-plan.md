# Module 4: Code Generation Plan

## Steps to implement decide_claim()

- [ ] **Step 1:** Add helper function to normalize vendor names (strip, collapse spaces, lowercase)
  
- [ ] **Step 2:** Parse the expense_date string to a datetime.date object, with try/except for invalid dates

- [ ] **Step 3:** Build the duplicate-check set: normalize each vendor from earlier_claims, pair with its date

- [ ] **Step 4:** Initialize the checks list (will hold three check dictionaries)

- [ ] **Step 5:** Check FIN-008 (duplicate): normalize the claim's vendor, check if (vendor, date) is in the set, record the check

- [ ] **Step 6:** If FIN-008 failed (duplicate found), return immediately with decision "refused", decided_by "FIN-008"

- [ ] **Step 7:** Check FIN-003 (deadline): calculate age in days, compare to max_age_days, record the check

- [ ] **Step 8:** If FIN-003 failed (too old), return immediately with decision "refused", decided_by "FIN-003"

- [ ] **Step 9:** Check FIN-001 (meal limit): look up the grade's limit, compare amount, record the check

- [ ] **Step 10:** Determine final decision: if all three checks passed, return "approved" with "AUTO-001"; otherwise return "manager_review" with ""

- [ ] **Step 11:** Return the result dictionary with decision, decided_by, and checks

## Notes

- Each check dictionary has four keys: `rule_id`, `name`, `checked`, `passed`
- The `checked` string uses rupee symbol (₹) for amounts and describes what was compared
- Invalid data (unparseable date, missing grade) causes manager_review via failed checks or try/except
- The duplicate set is built once at the start for O(1) lookups

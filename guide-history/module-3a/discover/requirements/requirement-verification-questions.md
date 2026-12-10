# Module 3a: Requirement verification questions

## Question 1: Error response format when asker is missing
When a call arrives with no `asker_id` in the request's `_meta`, how should the tool respond?

**A.** Raise a Python exception that the MCP server will catch and return as an error  
**B.** Return an empty list (since no asker means no claims to return)  
**C.** Return a JSON error object like `{"error": "No asker provided"}`  
**D.** Log a warning and return all claims  

**Recommended:** A — the tests expect `result.isError` to be true, and FastMCP converts raised exceptions to error responses. This keeps error handling simple.

[Answer]: C

---

## Question 2: Sorting order for "newest first"
The requirement says claims come back "newest first". Which date field should determine the order?

**A.** `expense_date` — when the employee spent the money  
**B.** `submitted_on` — when the claim was submitted to the desk  
**C.** Either works, as long as it's consistent  
**D.** Other (please describe)  

**Recommended:** B — `submitted_on` reflects when the claim entered the system, which is usually what "newest claim" means in a desk context. The test data for E012 has expense_date 2026-12-02 and 2026-11-20, but submitted_on 2026-12-02 and 2026-11-21, and the test expects EXP-0031 before EXP-0027.

[Answer]: A

---

## Question 3: Return format for the claims
The tool returns JSON. What structure should the JSON have?

**A.** A single object with `claims` array: `{"claims": [...]}`  
**B.** A plain array of claim objects: `[{...}, {...}]`  
**C.** A single object with `claims` and `count`: `{"claims": [...], "count": 2}`  
**D.** Other (please describe)  

**Recommended:** B — the test calls `claims_for("E017")` and expects a list it can index directly (`claims[0]`), not a dictionary with a claims key.

[Answer]: B

---

## Question 4: Fields to include in each claim
The CSV has 9 fields. Should all of them go into the JSON response?

**A.** Yes, all 9 fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`  
**B.** Only the fields an employee would need: drop `decided_by` since it's internal  
**C.** Only the fields the test checks: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `submitted_on`  
**D.** Other (please describe)  

**Recommended:** A — the test checks for all 8 fields it lists (`test_each_claim_has_the_described_fields`), and those 8 fields match the CSV minus `decided_by`. But including all fields is simpler and future-proof. I'll go with the test's expectation: all fields except `decided_by` is not in the test's list, so include the 8 the test expects.

[Answer]: A

---

## Question 5: Handling unknown employee IDs
If the asker's ID is not in `employees.csv`, should the tool:

**A.** Return an empty list (no claims for unknown employees)  
**B.** Raise an error "Unknown employee"  
**C.** Other (please describe)  

**Recommended:** A — the test `test_an_unknown_employee_gets_no_claims` expects an empty list for E999.

[Answer]: A

---

## Question 6: CSV file location
The data files are at `data/expense_claims.csv` and `data/employees.csv`. Should the tool:

**A.** Read from these paths relative to the project root  
**B.** Accept a configurable path from an environment variable  
**C.** Other (please describe)  

**Recommended:** A — the files are given and fixed, and the tests expect them at those paths. No configuration is needed for this module.

[Answer]: A

---

## Assumptions

I am assuming:

1. **CSV structure is stable:** The CSV files have headers and the fields match what I saw (9 columns for claims, 8 for employees).

2. **No validation of employee existence:** The tool doesn't need to check if the asker exists in `employees.csv`; it just filters claims by `employee_id`.

3. **Standard CSV parsing:** Python's `csv` module is sufficient; no special encoding or escaping is needed.

4. **Error messages in English:** Error messages (like "No asker provided") should be in English, as the tests check for the word "asker" in lowercase.

5. **FastMCP exception handling:** When a tool function raises an exception, FastMCP catches it and returns an error result with `isError=True` and the exception message in the content.

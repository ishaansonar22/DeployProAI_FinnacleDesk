# Module 3a: Code generation plan

## Steps

- [x] **Step 1:** Read `finnacle_mcp_server/server.py` to understand the existing pattern (the `search_handbook` tool and helper functions).

- [x] **Step 2:** Add a Pydantic input model `GetMyExpenseClaimsInput` as an empty class (no fields) to enforce that the tool takes no parameters.

- [x] **Step 3:** Write the `@mcp.tool()` decorated function `get_my_expense_claims` with a `ctx: Context` parameter but no other inputs.

- [x] **Step 4:** Write the tool's docstring for the AI model: describe what it returns (a JSON array of the asker's expense claims), list each field (`claim_id`, `employee_id`, `expense_date` as YYYY-MM-DD, `vendor`, `category`, `amount` in rupees, `status`, `decided_by`, `submitted_on` as YYYY-MM-DD), state it's sorted by expense_date newest first, and state it takes no input.

- [x] **Step 5:** Inside the tool function, read the asker from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`. If it's None, raise a ValueError with a message containing the word "asker".

- [x] **Step 6:** Read `data/expense_claims.csv` using Python's csv.DictReader. Build a list of claims where `employee_id` matches the asker's ID.

- [x] **Step 7:** Sort the filtered claims by `expense_date` in descending order (newest first). Handle the date as a string since the CSV format YYYY-MM-DD sorts correctly as text.

- [x] **Step 8:** Return the sorted claims as JSON using `json.dumps(..., ensure_ascii=False)`, matching the pattern from `search_handbook`.

- [x] **Step 9:** Add a log statement to standard error at the start of the function: `logger.info("get_my_expense_claims called by %s", asker_id)`, similar to the `search_handbook` pattern.

- [x] **Step 10:** Run `uv run pytest tests/test_module3a.py` to verify all 7 tests pass.

- [ ] **Step 11:** Run `uv run tools_check.py --as E017` and verify it lists only EXP-0033.

- [ ] **Step 12:** Run `uv run tools_check.py --as E012` and verify it lists only E012's claims (EXP-0031 and EXP-0027).

- [ ] **Step 13:** Run `uv run check.py` and verify every line passes.

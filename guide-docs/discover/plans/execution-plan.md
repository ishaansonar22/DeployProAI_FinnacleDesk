# Module 3a: Execution plan

## Files to change

**1. `finnacle_mcp_server/server.py`** (add ~40 lines)
- Add a Pydantic input model `GetMyExpenseClaimsInput` with no fields
- Add the `@mcp.tool()` function `get_my_expense_claims` with the Context parameter
- Inside the tool: read asker from `ctx.request_context.meta`, read and filter the CSV, sort by expense_date descending, return JSON

This is the only file that changes.

## Tests to run

The module has locked tests in `tests/test_module3a.py` that I will run without changing:

1. `uv run pytest tests/test_module3a.py` — all 7 tests must pass
2. `uv run tools_check.py --as E017` — verify the tool lists only EXP-0033
3. `uv run tools_check.py --as E012` — verify the tool lists only E012's claims
4. `uv run check.py` — verify no protocol violations or style issues

## What I will not do

- I will not change `mcp_runtime.py`, `handler.py`, or any other existing application code. The desk does not call this tool yet; that comes in module 3b.
- I will not change the locked test file `tests/test_module3a.py`.
- I will not modify the data files `data/expense_claims.csv` or `data/employees.csv`.
- I will not add configuration for the CSV file path; it stays hardcoded to `data/expense_claims.csv`.
- I will not validate that the asker exists in `employees.csv`; unknown employees simply get an empty list.

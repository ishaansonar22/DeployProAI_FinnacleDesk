# Module 3a: Requirements

## Goal
Add a tool `get_my_expense_claims` to the MCP server that returns an employee's own expense claims as JSON. The tool enforces data privacy: employees see only their own claims, never anyone else's, because the tool reads who is asking from the system (the request's `_meta`), not from the AI model's arguments.

## Functional requirements

**FR1: Return only the asker's claims**  
The tool filters `data/expense_claims.csv` by `employee_id` matching the asker's ID from `ctx.request_context.meta.asker_id`. Each claim includes all 9 CSV fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`.

**FR2: Sort by expense date, newest first**  
Claims are ordered by `expense_date` descending (most recent expense first), returned as a JSON array.

**FR3: No model-controlled inputs**  
The tool accepts no parameters. A Pydantic input model with no fields enforces this, so the AI model has no way to request another employee's data.

**FR4: Asker identification is mandatory**  
If `asker_id` is missing from the request's `_meta`, the tool raises a clear exception (which FastMCP converts to an error result).

**FR5: Unknown employees get empty results**  
If the asker's ID does not match any `employee_id` in the claims CSV, the tool returns an empty list (not an error).

## Guardrails (what must never happen)

**GR1: Cross-employee data leakage**  
The tool must never return claims where `employee_id` does not match the asker. This is enforced by reading the asker from `ctx.request_context.meta` (set by `mcp_runtime.py`, never by the model) and filtering before sorting.

**GR2: Breaking the MCP protocol**  
The server communicates over standard output. Any direct print() breaks the connection. All logging goes to standard error only (using Python's `logging` module).

**GR3: Input manipulation**  
The tool must have no parameters that could name an employee. The Pydantic input schema's `properties` must be empty, checked by the test.

## How each requirement will be tested

- **FR1 & GR1:** `test_an_employee_sees_only_their_own_claims` calls the tool as E017 and verifies only claim EXP-0033 returns. `test_claims_come_newest_first` calls as E012 and checks that all returned claims have `employee_id=E012`.

- **FR2:** `test_claims_come_newest_first` verifies E012's claims come back as `["EXP-0031", "EXP-0027"]` (expense_date 2026-12-02 before 2026-11-20).

- **FR3 & GR3:** `test_the_tool_takes_no_inputs` reads the tool's `inputSchema` and asserts `properties` is empty or missing.

- **FR4:** `test_a_call_with_no_asker_is_refused` calls the tool with no `asker_id` in `_meta` and checks `result.isError=True` and the error message contains "asker".

- **FR5:** `test_an_unknown_employee_gets_no_claims` calls the tool as E999 (not in the data) and expects an empty list `[]`.

- **FR1 (fields):** `test_each_claim_has_the_described_fields` checks that a claim includes all 8 required fields and that `expense_date` is formatted as YYYY-MM-DD.

- **All:** `uv run tools_check.py --as E017` and `--as E012` manually verify the tool's output from the command line.

- **GR2:** `uv run check.py` will catch any print() statements or other protocol violations.

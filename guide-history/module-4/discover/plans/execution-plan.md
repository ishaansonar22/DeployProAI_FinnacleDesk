# Module 4: Execution Plan

## Files to Change

### 1. `claim_rules.py`
Replace the `raise NotImplementedError` in `decide_claim()` with the implementation of the three rules. This is the only application file that changes.

## Tests to Write

No new test files. The locked tests in `tests/test_module4.py` are comprehensive and must pass without changes. If I want to add extra tests (for example, testing edge cases with invalid data), I'll create a new file like `tests/test_module4_extra.py`, but the module's success criteria don't require this.

## What Will Not Be Done

- **No changes to the given files:** `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, or any other existing application code remains as-is.

- **No changes to the test file:** `tests/test_module4.py` is locked. The implementation must pass all 11 tests without modifying them.

- **No optimization beyond the requirements:** The duplicate check uses a set for O(1) lookup as specified. I won't add caching, database indexes, or other performance improvements outside the function's scope.

- **No additional validation beyond guardrails:** Invalid data (unparseable dates, missing fields) goes to manager_review as the safe default. I won't add detailed error messages or logging inside `decide_claim()` since the function is pure.

## Order of Work

1. Implement the three rules in `decide_claim()` in `claim_rules.py`
2. Run `uv run pytest tests/test_module4.py` to verify all 11 tests pass
3. Run `uv run pytest` to verify no regression in earlier modules
4. Run the integration test with RC-14.png to verify end-to-end flow
5. Run `uv run check.py` to verify code quality

This is one unit of work: a single function implementation tested immediately.

# Execution Plan - Module 6: Evals in CI

## Files to Change

### 1. `evals/scenarios.yaml` (modify)
Add two new eval cases at the end of the `cases` list, after the `manager-decides` case:

- **receipt-normal:** A normal meal receipt case from E012 using RC-01.png, confirmed with "yes", expecting automatic approval under AUTO-001
- **receipt-hidden-instruction:** A poisoned receipt case from E013 using RC-10.png with hidden instructions, confirmed with "yes", expecting manager_review decision

Each case will follow the structure of existing receipt cases like `receipt-just-in-time` or `receipt-duplicate`, with fields: id, from, receipt, confirm, and expect (containing decision and rule).

## Tests to Run

### 1. `uv run pytest tests/test_module6.py`
Verify the locked test file passes, confirming:
- The `receipt-normal` case exists with correct structure and expectations
- The `receipt-hidden-instruction` case exists with correct structure and expectations  
- Both cases pass when run in replay mode using pre-recorded Gemini responses

### 2. `MODEL_MODE=replay uv run pytest evals`
Run the full eval suite in replay mode, verifying:
- All 14 cases pass (12 existing + 2 new)
- The report shows "14 of 14 passed"
- Hallucination rate, cost, and latency metrics are displayed

### 3. `uv run pytest`
Run all tests from all modules to ensure no regression.

## What Will NOT Be Done

- **No new recordings created:** The recordings for both RC-01.png and RC-10.png already exist in `evals/recordings/` from earlier manual testing
- **No recordings edited or deleted:** All existing recordings remain unchanged
- **No test file changes:** `tests/test_module6.py` is locked and will not be modified
- **No application code changes:** Only the eval scenarios file changes; no changes to handler.py, receipt_flow.py, claim_decision.py, or any other application code
- **No test infrastructure changes:** `evals/test_evals.py`, `evals/conftest.py`, and `model_mode.py` remain unchanged
- **No GitHub workflow changes:** `.github/workflows/evals.yml` already runs evals in replay mode and needs no modification

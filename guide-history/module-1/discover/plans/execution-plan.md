# Execution Plan - Module 1: Gemini Call Implementation

## Overview
This module has one deliverable: fill the body of `call_gemini()` function in `gemini_client.py`. All other files remain unchanged.

## Files to Change

### 1. `gemini_client.py` - Add Gemini API call with retry logic
**Current state:** The function body raises `NotImplementedError`.

**Changes:**
- Implement the function body to:
  1. Track start time for duration measurement
  2. Create a nested function that makes the actual Gemini API call
  3. Wrap that nested function with tenacity's `@retry` decorator for automatic retries
  4. Call the nested function and handle the response
  5. Extract text and token counts from the response
  6. Calculate duration
  7. Return the dict with `reply`, `usage_metadata`, and `duration`

**Why a nested function:** Tenacity's `@retry` decorator needs to wrap a function. We'll define the actual API call inside a nested function, decorate it, then call it. This keeps the duration measurement and return dict construction in the outer function.

**Retry configuration:** Use tenacity's `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)` to retry up to 3 times total, waiting 1 second, then 2 seconds (exponential backoff: 1×2^0=1s, 1×2^1=2s).

**Error handling:** If all 3 attempts fail, tenacity will raise the last exception. Catch it and raise `GeminiAPIError` with a descriptive message.

**What stays:** The imports, `MODEL_NAME`, `GeminiAPIError` class, logger setup, and the `@traceable` decorator line above the function.

## Tests to Write
No new test files needed. The existing `tests/test_module1.py` has 7 tests that cover all requirements:
- Sending correct parameters to Gemini
- Extracting real token counts
- Returning the response text
- Measuring duration
- Retrying on failure
- Giving up after 3 attempts
- Live API test (runs only when `RUN_LIVE=1`)

## Tests to Run
1. **Unit tests:** `uv run pytest tests/test_module1.py` - all tests pass (live test skipped)
2. **CLI integration:** `uv run ask.py "What is FinnacleDesk?" --as E012` - returns reply with token counts
3. **Full system check:** `uv run check.py` - all checks PASS
4. **Chat page route:** `POST /api/chat` via TestClient - returns reply, steps, usage

## What This Plan Does Not Include
- No changes to `handler.py`, `main.py`, `ask.py`, `check.py`, or any files in `ui/`
- No changes to the locked test file `tests/test_module1.py`
- No new test files (can be added later if desired, but not required)
- No logging changes (the existing setup is sufficient)
- No `.env` file changes (keys already exist)
- No new dependencies (tenacity, genai, langsmith already in `pyproject.toml`)

## Work Units

### Unit 1: Implement `call_gemini()` function body
**Scope:** Write the complete function implementation in `gemini_client.py`

**Steps:**
1. Add duration tracking with `time.time()` before and after the call
2. Define nested function `_make_call()` that creates the genai.Client and calls `generate_content()`
3. Apply tenacity retry decorator to the nested function with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
4. Call the nested function in a try/except block
5. On success, extract `response.text` and `response.usage_metadata` token counts
6. On failure after all retries, catch the exception and raise `GeminiAPIError` with a short message
7. Return dict with `reply`, `usage_metadata` (with renamed keys), and `duration`

**Verification:** Run all 4 tests listed above and confirm all pass.

## Estimated Effort
**One work unit** - approximately 20-30 lines of code in a single function. Testing includes running the unit tests, the CLI tool, and the full system check.

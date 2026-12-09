# Requirements - Module 1: Gemini Call Implementation

## Goal
Implement the `call_gemini(message_text, system_instruction)` function in `gemini_client.py` to send user questions to Google's Gemini API and return the response with accurate token usage data. The function must handle transient failures with automatic retries and report the real token counts that Gemini charges, so FinnacleDesk can track AI costs and show users how much each answer consumed.

## Functional Requirements

### FR1: Call Gemini with message and system instruction
The function must create a Gemini client using the API key from the environment variable `GEMINI_API_KEY`, then call `generate_content()` with:
- The model name from `MODEL_NAME` constant
- The user's message text as the content
- The system instruction wrapped in `types.GenerateContentConfig(system_instruction=...)`

**Test:** Test `test_it_sends_the_question_and_the_instruction` verifies the correct model, message text, and system instruction are sent.

### FR2: Return response text and real token counts
The function must extract from the Gemini response:
- The reply text (from `response.text`, empty string if none)
- Three token counts from `response.usage_metadata`: `prompt_token_count` (input), `candidates_token_count` (output), and `total_token_count` (total)

The returned dict must have keys `reply`, `usage_metadata` (with `input_tokens`, `output_tokens`, `total_tokens`), and `duration`.

**Test:** Test `test_it_returns_the_real_token_counts` checks that token counts come from the response, not invented values. Test `test_it_returns_the_answer` checks the reply text is returned.

### FR3: Retry failed calls with exponential backoff
If the Gemini call raises any exception, the function must automatically retry. It makes **at most 3 attempts in all**, with exponential backoff: waiting 1 second before the second attempt, and 2 seconds before the third. This handles transient failures like rate limits, network issues, or service overloads.

If all 3 attempts fail, raise `GeminiAPIError` with a short error message.

**Test:** Test `test_a_failure_is_retried` verifies a single failure is retried and succeeds. Test `test_it_gives_up_after_three_attempts` confirms exactly 3 attempts are made before raising `GeminiAPIError`.

### FR4: Measure total duration including retries
The function must track the wall-clock time from when it's called until it returns, including all retry attempts and exponential backoff waits. This shows the real time the user waited for an answer.

**Test:** Test `test_it_reports_how_long_the_call_took` verifies the returned duration is a non-negative number.

## Guardrails

### G1: Never expose the API key
The API key is read from the environment (`.env` file via `load_dotenv()`). The function must never print, log, or write the key to any file. The existing logging setup in `gemini_client.py` already filters HTTP libraries to WARNING level to prevent key leakage in request logs.

**Enforcement:** The key is retrieved with `os.getenv("GEMINI_API_KEY")` and passed directly to the client constructor. It never appears in logs or error messages.

**Test:** Manual verification at Finish stage runs `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` to ensure no keys are staged.

### G2: Preserve LangSmith tracing
The `@traceable` decorator above `call_gemini()` must remain unchanged. It sends token counts and cost to LangSmith for observability. The decorator reads token usage from the `usage_metadata` dict in the return value.

**Enforcement:** Only the function body is modified. The decorator line and its parameters stay as given.

**Test:** Visual inspection of `gemini_client.py` and test `test_live_gemini_answers` (when run with `RUN_LIVE=1`) traces a real call to LangSmith.

### G3: Don't modify given files
Only `gemini_client.py` changes (specifically the body of `call_gemini()`). The locked test file `tests/test_module1.py` and all other given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`) remain unchanged.

**Enforcement:** Follow execution plan scope strictly.

**Test:** Checklist verification at Code and test run stage confirms only `gemini_client.py` was edited.

## How Requirements Will Be Tested

1. **Unit tests** (`uv run pytest tests/test_module1.py`): 7 tests use a fake Gemini client to verify retry logic, token extraction, parameter passing, and error handling. No API key needed.

2. **CLI integration test** (`uv run ask.py "What is FinnacleDesk?" --as E012`): Sends a real question through the full stack (ask.py → handler.py → call_gemini → Gemini API) and verifies a reply with token counts > 0 is returned.

3. **Full system check** (`uv run check.py`): Validates the entire FinnacleDesk setup, including that `call_gemini()` works with the real Gemini API.

4. **Key safety check** (at Finish stage): Grep staged files for API key patterns to ensure no keys are committed.

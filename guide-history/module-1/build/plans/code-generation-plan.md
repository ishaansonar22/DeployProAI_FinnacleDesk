# Code Generation Plan - Module 1: Gemini Call Implementation

## Overview
Implement the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py`. The function will make an API call to Gemini with automatic retry logic and return the response with accurate token counts.

## Implementation Steps

### Step 1: Set up duration tracking
- [x] Add `start_time = time.time()` at the beginning of the function to track when the call starts
- [x] This will be used at the end to calculate the total duration including any retries and waits

**Why:** We need to measure the wall-clock time from when the function is called until it returns, so users know how long they waited.

---

### Step 2: Define the nested function that makes the actual API call
- [x] Define a nested function `_make_call()` inside `call_gemini()`
- [x] Inside `_make_call()`:
  - Create the Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
  - Create the config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
  - Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
  - Return the response object

**Why:** Tenacity's `@retry` decorator needs to wrap a function that can be called multiple times. The nested function encapsulates the API call that might fail and need retrying.

---

### Step 3: Apply the retry decorator to the nested function
- [x] Import `retry` from tenacity at the top of the file (already imported)
- [x] Add the `@retry` decorator above the nested function definition
- [x] Configure retry with:
  - `stop=stop_after_attempt(3)` - maximum 3 attempts total
  - `wait=wait_exponential(multiplier=1, min=1, max=4)` - wait 1s before 2nd attempt, 2s before 3rd
  - `reraise=True` - re-raise the last exception if all attempts fail

**Why:** This handles transient failures (rate limits, network issues, temporary overload) automatically. The exponential backoff gives the service time to recover between attempts.

---

### Step 4: Call the nested function and handle success
- [x] Wrap the call to `_make_call()` in a try/except block
- [x] In the try block: `response = _make_call()`
- [x] After getting the response, extract the reply text: `reply = response.text if hasattr(response, 'text') else ""`
- [x] Extract token counts from `response.usage_metadata`:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`

**Why:** The response object has the reply text and usage data we need. We handle the case where response.text might not exist (use empty string). The token count field names from Gemini need to be mapped to the names LangSmith expects.

---

### Step 5: Calculate duration and return success response
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Build and return the success dict:
  ```python
  return {
      "reply": reply,
      "usage_metadata": {
          "input_tokens": input_tokens,
          "output_tokens": output_tokens,
          "total_tokens": total_tokens
      },
      "duration": duration
  }
  ```

**Why:** The returned dict must have these exact keys and structure for the handler and LangSmith tracer to read the data correctly.

---

### Step 6: Handle failure after all retries
- [x] Add an `except Exception as e:` block to catch any exception after all retries are exhausted
- [x] Tenacity with `reraise=True` will raise the last exception (not RetryError), so catch it directly
- [x] Inside the except block, raise `GeminiAPIError` with a descriptive message like `f"Gemini API failed after 3 attempts: {str(e)}"`

**Why:** After 3 failed attempts, tenacity re-raises the last exception it caught. We catch that and convert it to `GeminiAPIError` so the handler shows the user a friendly message instead of a raw API error.

---

## Verification After Implementation

After writing the code, run these checks in order:

1. **Unit tests:** `uv run pytest tests/test_module1.py`
   - All 7 tests should pass (the live test is skipped unless RUN_LIVE=1)
   
2. **CLI integration test:** `uv run ask.py "What is FinnacleDesk?" --as E012`
   - Should print JSON with a reply and usage showing token counts > 0
   
3. **Full system check:** `uv run check.py`
   - All 7 checks should show PASS

4. **Chat page route test:** Via the check.py tests (included in step 3)

## Notes

- **No logging added:** The function doesn't log retry attempts. The existing logger in the handler is sufficient, and the `@traceable` decorator handles tracing.

- **No validation of inputs:** The handler already validates empty messages, and the system_instruction always comes from the handler's constant.

- **Empty responses are OK:** If Gemini returns empty text but valid token counts, we return it as-is. The handler can decide what to show the user.

- **All exceptions are retried:** Any exception from the API call (network errors, rate limits, timeouts) will be retried automatically.

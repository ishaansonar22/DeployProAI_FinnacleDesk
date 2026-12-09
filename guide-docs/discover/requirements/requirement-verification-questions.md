# Requirements Verification Questions - Module 1

## Question 1: Retry behavior on empty responses
If Gemini returns a successful response but with no text (empty string), should this be:
- **A) Treated as a success and returned as-is** (recommended - the response succeeded, token counts are valid)
- B) Retried like a failure
- C) Treated as an error and raise GeminiAPIError
- D) Other (please describe)

**Recommendation:** Option A. If Gemini responds with empty text but valid token counts, the API call succeeded. The handler can decide how to present this to the user.

**[Answer]:** Return the empty string as it is.

---

## Question 2: What exceptions to retry
The retry logic should catch and retry which exceptions?
- **A) All exceptions (Exception)** (recommended - broadest safety net for transient failures)
- B) Only specific Gemini/network exceptions (like RuntimeError, ConnectionError)
- C) Let caller specify
- D) Other (please describe)

**Recommendation:** Option A. We want to retry any failure that might be transient (network issues, rate limits, timeouts). After 3 attempts, we raise GeminiAPIError with a clear message.

**[Answer]:** Any error from the call. Make at most 3 attempts in all, waiting 1 second and then 2 seconds between them.

---

## Question 3: Duration measurement across retries
When a call requires retries, should the returned duration include:
- **A) Total time including all retry attempts and waits** (recommended - shows real wall-clock time the user waited)
- B) Only the successful call's duration
- C) Other (please describe)

**Recommendation:** Option A. The duration should reflect the actual time the function took, including any retries and exponential backoff waits, so the usage metrics show the true user experience.

**[Answer]:** Yes: the total time, including the retries and waits, as the docstring says.

---

## Question 4: Logging during retries
Should the function log when it retries a failed call?
- A) Yes, log each retry attempt at INFO level
- **B) No, stay silent - tenacity will handle logging if configured** (recommended - keeps logs clean)
- C) Log only the final failure
- D) Other (please describe)

**Recommendation:** Option B. The existing logging setup already captures important events in the handler. Retry noise would clutter the logs, and tenacity has its own logging if needed.

**[Answer]:** No extra logging. The @traceable line already traces each call, and nothing logs the key or the settings.

---

## Assumptions

1. **Tenacity is already installed** - `pyproject.toml` lists it as a dependency, so I'll use it for retry logic.

2. **The response structure is known** - Based on test code, the response has `.text` for the reply and `.usage_metadata` with `prompt_token_count`, `candidates_token_count`, and `total_token_count`.

3. **API key validation is external** - The function assumes `GEMINI_API_KEY` exists in `.env`. If it's missing, the genai.Client call will fail (and be retried, then raise GeminiAPIError).

4. **System instruction is always a string** - The caller (handler.py) always passes a string for `system_instruction`. No need to validate or handle None.

5. **The @traceable decorator needs the dict keys as specified** - LangSmith expects the returned dict to have `usage_metadata` with `input_tokens`, `output_tokens`, `total_tokens` (not the original Gemini field names).

6. **Empty message text is allowed** - The handler validates this, so `call_gemini()` doesn't need to check for empty strings.

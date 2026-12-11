# Execution Plan - Module 5

## Files to change

### `links.py` (modify)
Fill in the four empty functions:

### New test file (optional)
If I want to add extra tests beyond the locked tests in `tests/test_module5.py`, I can create a new test file like `tests/test_module5_extra.py`. The locked tests cannot be changed.

1. **`sign(payload, key)`** - Compute HMAC-SHA256 signature
   - Encode the payload string as UTF-8 bytes
   - Use Python's `hmac` module with `hashlib.sha256`
   - Return the digest as 64 lowercase hexadecimal characters

2. **`make_token(claim_id, decision, expires_at, key)`** - Build a signed token
   - Join claim_id, decision, and expires_at with dots
   - Call `sign()` on that joined string
   - Return the full token with the signature appended as the fourth part

3. **`check_token(token, key, now)`** - Validate a token and refuse changed or expired links
   - Parse the token into four parts by splitting on dots
   - Validate the form: claim_id matches `EXP-\d+`, decision is "approve" or "reject", expiry is 1-12 digits, signature is exactly 64 hex characters
   - If form is invalid, refuse the link by returning `("invalid", "", "")`
   - Recalculate the signature for the first three parts and compare with the token's signature using `hmac.compare_digest()`
   - If signatures don't match (a changed link), refuse it by returning `("invalid", "", "")`
   - If `now >= expires_at` (an expired link), refuse it by returning `("expired", claim_id, decision)`
   - Otherwise return `("ok", claim_id, decision)`

4. **`record_decision(conn, claim_id, new_status)`** - Record the first click; a second click changes nothing
   - Execute one UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
   - Check the row count: if 1, return `True` (first click); if 0, return `False` (second click changes nothing—the claim was already decided)
   - Don't commit—the caller manages the transaction

## Tests to run

1. **`uv run pytest tests/test_module5.py`** - The locked tests for this module
2. **`uv run pytest`** - All tests including earlier modules
3. **`uv run check.py`** - Code quality checks
4. **`uv run approvals.py list`** - Show waiting claims with links
5. **`uv run approvals.py decide "<link>"`** - Test deciding a claim

## What we will not do

- We will not modify any given files (`approvals.py`, `approval_pages.py`)
- We will not modify the locked test file `tests/test_module5.py`
- We will not change the token format or signature algorithm
- We will not add transaction management to `record_decision()` (the caller handles it)
- We will not add logging or key printing to `links.py`
- We will not add new features beyond the four required functions

## Implementation order

1. Implement `sign()` - the foundation for the other functions
2. Implement `make_token()` - builds on `sign()`
3. Implement `check_token()` - the most complex, with form validation, signature verification, and expiry checking
4. Implement `record_decision()` - the database operation
5. Run all tests and verify success criteria

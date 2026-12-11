# Code Generation Plan - Module 5

## Step 1: Implement sign()
- [x] Import `hmac` and `hashlib` modules at the top of links.py
- [x] Encode the payload string as UTF-8 bytes: `payload.encode('utf-8')`
- [x] Create HMAC using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Get the digest as hexadecimal: `.hexdigest()`
- [x] Return the 64-character lowercase hex string

## Step 2: Implement make_token()
- [x] Join claim_id, decision, and expires_at (converted to string) with dots
- [x] Call `sign()` with the joined string and the key
- [x] Append the signature as the fourth part: `f"{claim_id}.{decision}.{expires_at}.{signature}"`
- [x] Return the complete token

## Step 3: Implement check_token() - Part A: Parse and validate form
- [x] Import `re` module at the top for regex pattern matching
- [x] Split the token on dots: `token.split(".")`
- [x] Check that we have exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Extract claim_id, decision, expiry_str, signature from the parts
- [x] Validate claim_id matches pattern `EXP-\d+` using regex
- [x] Validate decision is exactly "approve" or "reject"
- [x] Validate expiry_str is 1-12 digits using regex `^\d{1,12}$`
- [x] Validate signature is exactly 64 hexadecimal characters using regex `^[0-9a-f]{64}$`
- [x] If any validation fails, return `("invalid", "", "")`

## Step 4: Implement check_token() - Part B: Verify signature
- [x] Reconstruct the payload from the first three parts: `f"{claim_id}.{decision}.{expiry_str}"`
- [x] Call `sign()` to recalculate the expected signature
- [x] Compare using `hmac.compare_digest(signature, expected_signature)` (constant-time comparison)
- [x] If signatures don't match (changed link refused), return `("invalid", "", "")`

## Step 5: Implement check_token() - Part C: Check expiry
- [x] Convert expiry_str to integer: `expires_at = int(expiry_str)`
- [x] Check if `now >= expires_at` (expired link refused)
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

## Step 6: Implement record_decision()
- [x] Execute the guarded UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters: `(new_status, claim_id)`
- [x] Get the row count from cursor.rowcount
- [x] If rowcount == 1, return `True` (first click)
- [x] If rowcount == 0, return `False` (second click changes nothing)
- [x] Do not commit (caller manages transaction)

## Step 7: Run tests and verify
- [ ] Run `uv run pytest tests/test_module5.py` and verify all tests pass
- [ ] Run `uv run pytest` and verify all earlier tests still pass
- [ ] Run `uv run check.py` and verify all checks pass
- [ ] Run `uv run approvals.py list` and verify waiting claim with links appears
- [ ] Run `uv run approvals.py decide "<approve_link>"` and verify "Decision recorded: approved"
- [ ] Run the same decide command again and verify "Decision already recorded"

---

## Implementation Complete - Code Review

All four functions have been implemented in `links.py`:

1. **sign()** - Uses hmac.new() with hashlib.sha256, encodes payload as UTF-8, returns hexdigest()
2. **make_token()** - Joins three parts with dots, signs them, appends signature
3. **check_token()** - Validates form with regex, verifies signature with hmac.compare_digest(), checks expiry with >= boundary
4. **record_decision()** - Single guarded UPDATE with WHERE status = 'manager_review', returns rowcount == 1

**Manual verification needed:**
Please run the following commands and verify the outputs match the success criteria:

1. `uv run pytest tests/test_module5.py` - Should show all tests passed
2. `uv run pytest` - Should show all tests including earlier modules passed  
3. `uv run check.py` - Should show all PASS
4. `uv run approvals.py list` - Should show waiting claim(s) with Approve and Reject links
5. `uv run approvals.py decide "<approve_link>"` - Should print "Decision recorded: approved"
6. Same command again - Should print "Decision already recorded"

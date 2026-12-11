# Requirements - Module 5: Signed Links and First Click Wins

## Goal

Implement four functions in `links.py` that make manager approval links secure and ensure each claim is decided exactly once. A manager receives Approve and Reject links for claims that failed automatic checks. Each link contains a signed token proving it came from the desk, and the system records only the first decision even if links are clicked multiple times or simultaneously.

## Functional Requirements

### FR1: Sign tokens with HMAC-SHA256
The `sign(payload, key)` function creates a signature by hashing the payload (a UTF-8-encoded string) with the secret key using HMAC-SHA256. It returns the signature as 64 lowercase hexadecimal characters.

**Test:** The test `test_the_signature_is_hmac_sha256_in_hex` verifies that signing "EXP-0035.approve.1800172800" with a 32-byte key produces the expected 64-character hex string, that different payloads and keys produce different signatures, and that all characters are valid hex (0-9, a-f).

### FR2: Make tokens in the specified format
The `make_token(claim_id, decision, expires_at, key)` function builds a token with four parts separated by dots: `claim_id.decision.expires_at.signature`. The signature is the HMAC-SHA256 of the first three parts joined by dots.

**Test:** The test `test_a_good_link_works` checks that a token starts with the correct prefix, has exactly three dots (four parts), and that checking it returns `("ok", claim_id, decision)`.

### FR3: Validate token form and signature
The `check_token(token, key, now)` function validates that:
- The token has exactly four dot-separated parts
- The claim ID matches the pattern `EXP-\d+` (like EXP-0035)
- The decision is "approve" or "reject"
- The expiry is 1-12 digits
- The signature is exactly 64 hexadecimal characters

If any of these form checks fail, return `("invalid", "", "")` immediately—don't even try to verify the signature. If the form is valid, recalculate the signature and compare it with the token's signature using `hmac.compare_digest()` (never `==`) for constant-time comparison. If the signatures don't match, return `("invalid", "", "")`.

**Test:** The tests `test_a_changed_letter_is_refused`, `test_a_link_signed_with_another_key_is_refused`, and `test_a_badly_formed_token_is_refused` verify that any altered token, wrong key, or malformed input is rejected and returns empty strings for claim_id and decision.

### FR4: Reject expired tokens
If the token form and signature are both valid, `check_token()` checks whether the current time is at or after the expiry timestamp. If `now >= expires_at`, return `("expired", claim_id, decision)`—note that for expired tokens, we return the claim_id and decision we read from the token, unlike invalid tokens where we return empty strings. Otherwise return `("ok", claim_id, decision)`.

**Test:** The test `test_an_expired_link_is_refused` confirms that a token with expiry in the past returns "expired", and critically, that a token where `now` equals `expires_at` also returns "expired" (the boundary condition).

### FR5: Record the first decision only
The `record_decision(conn, claim_id, new_status)` function updates the claim's status only if it's still waiting. It executes one UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The WHERE clause's status check ensures only waiting claims are changed. The row count (0 or 1) tells whether this was the first click. Return `True` if one row was updated (first click), `False` if zero rows were updated (already decided). Never commit; the caller manages the transaction.

**Test:** The tests `test_the_first_click_records_the_decision`, `test_a_second_click_changes_nothing`, and `test_a_claim_that_is_not_waiting_is_never_changed` verify that the first click sets the status and returns True, the second click changes nothing and returns False, and a claim with status other than "manager_review" is never touched.

## Guardrails

**G1: Links cannot be forged or altered**  
Every token includes an HMAC-SHA256 signature made with a secret key (32 random bytes in `data/approval.key`) that only the desk holds. Changing even one character in the claim ID, decision, or expiry breaks the signature. The signature is compared with `hmac.compare_digest()` instead of `==` so the comparison takes constant time, preventing timing attacks where an attacker learns how many characters matched.

**Code enforcement:** `check_token()` recalculates the signature and uses `hmac.compare_digest()` to compare it with the token's signature. Any mismatch returns "invalid".

**G2: Only the first decision counts**  
If a manager clicks Approve twice, or clicks Approve and then Reject (even if both requests arrive at the same instant), only the first decision is recorded. The database stays consistent even under concurrent access.

**Code enforcement:** `record_decision()` uses one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`. Two simultaneous clicks both run their UPDATEs inside separate transactions, but only one will find `status = 'manager_review'` still true; the other finds the row already changed and updates zero rows. No separate read-then-write, so there's no race condition.

**G3: The secret key never leaks**  
The signing key in `data/approval.key` is never printed, logged, committed to version control, or included in any output.

**Code enforcement:** The key is managed by `approvals.py` (already given and working). `links.py` receives the key as a parameter and uses it only for signing and verification. `.gitignore` excludes `data/approval.key`. The module's finish checklist includes verifying the key isn't staged.

## Success Criteria

The module is complete when:
1. All tests in `tests/test_module5.py` pass
2. All earlier tests still pass
3. `uv run approvals.py list` shows a waiting claim with working links
4. Clicking an Approve link records the decision; clicking again reports it's already recorded
5. `uv run check.py` passes

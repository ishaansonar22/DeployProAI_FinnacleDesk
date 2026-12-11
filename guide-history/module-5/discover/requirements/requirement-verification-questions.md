# Requirement Verification Questions - Module 5

## Question 1: Token validation detail
When `check_token()` finds an invalid token (wrong form, mismatched signature, etc.), what should it return for the claim_id and decision fields?

A. Return the claim_id and decision from the token (even though it's invalid), so the caller can log what was attempted  
B. Return empty strings for both claim_id and decision **(Recommended)**  
C. Return "INVALID" for both fields  
D. Other (please describe)

**Why B:** The docstring says "For 'invalid', return '' for claim_id and decision." This prevents invalid data from being used accidentally by the caller.

[Answer]: B

---

## Question 2: Token form validation strictness
How strict should the validation of token form be? The docstring specifies claim IDs look like EXP-0035, decisions are "approve" or "reject", expiry is digits, signature is 64 hex.

A. Accept any claim ID pattern (letters and numbers with hyphens), since the database lookup will validate it  
B. Strictly validate that claim IDs match the exact pattern EXP-\d+ **(Recommended)**  
C. Only check the number of parts (four), and let the signature validation catch problems  
D. Other (please describe)

**Why B:** The docstring explicitly says "claim IDs look like EXP-0035" and test_a_badly_formed_token_is_refused tests "EXP-0035.pay..." which should be refused because "pay" isn't a valid decision. Strict validation prevents subtle bugs.

[Answer]: B

---

## Question 3: Expiry boundary condition
When should a token be considered expired? If expiry is 1800172800 and now is also 1800172800, is it expired?

A. Expired only when now > expiry (not at the boundary)  
B. Expired when now >= expiry (at or after) **(Recommended)**  
C. Add a grace period of a few seconds  
D. Other (please describe)

**Why B:** The docstring says "now is at or after the expiry", and the test test_an_expired_link_is_refused explicitly checks that a token with expiry equal to now should be expired: `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`.

[Answer]: B

---

## Question 4: Database update transaction handling
The rule says `record_decision()` doesn't commit. Should it start a transaction?

A. Start a transaction with BEGIN IMMEDIATE and let the caller commit or rollback  
B. Don't start a transaction; run the UPDATE and let the caller manage the transaction **(Recommended)**  
C. Use SAVEPOINT for nested transaction control  
D. Other (please describe)

**Why B:** The docstring says "approvals.py runs this inside its own transaction" and the rule says "record_decision() doesn't commit; approvals.py runs it inside its own transaction." Looking at approvals.py's decide() function, it manages BEGIN IMMEDIATE and COMMIT/ROLLBACK itself, so record_decision() should just execute the UPDATE.

[Answer]: B

---

## Assumptions

1. **HMAC encoding:** The payload for HMAC signing is encoded as UTF-8 bytes before hashing (Python's hmac module requires bytes).

2. **Signature case:** The signature is returned in lowercase hexadecimal (the test expects lowercase: "c4cc7040...").

3. **Token parsing:** A token must have exactly 4 parts separated by dots; any other count is invalid.

4. **Return type for record_decision:** The function returns a boolean (True if this click was first, False otherwise), based on whether the UPDATE affected exactly 1 row.

5. **Column names:** The claims table has columns `status` and `decided_by`, and when recording a decision, `decided_by` is set to 'manager' (as seen in approvals.py's decide() function).

# Requirements Verification Questions - Module 5

## Questions

### 1. Token format validation strictness
When validating a token's form in `check_token()`, should the claim ID pattern strictly match `EXP-` followed by exactly digits (like `EXP-0035`), or should it accept any variation like `EXP-` with letters or no leading zeros?

**Options:**
- A. Strict: claim ID must match the pattern `EXP-\d+` (EXP- followed by one or more digits)
- B. Flexible: accept any claim ID format as long as it doesn't contain dots
- C. Very strict: claim ID must be exactly `EXP-` followed by exactly 4 digits
- D. Other (please describe)

**Recommended:** A - The test file and approvals.py use the pattern `EXP-\d+`, and approvals.py has `TOKEN_PATTERN` that enforces this.

[Answer]:A

---

### 2. Signature comparison timing attack protection
The requirement says to use `hmac.compare_digest` for signature comparison. Should this be used only for the final signature check, or also when comparing the decision strings ("approve" vs "reject")?

**Options:**
- A. Only for the HMAC signature itself (the 64 hex characters)
- B. For both the signature and the decision string
- C. For signature, decision, and all token parts
- D. Other (please describe)

**Recommended:** A - Timing attacks matter for cryptographic secrets (the signature), not for public strings like "approve" or "reject". The docstring specifically mentions comparing signatures with `hmac.compare_digest`.

[Answer]:A

---

### 3. Token expiry boundary behavior
When checking if a token has expired, the requirement says "at or after the expiry". Should `now == expires_at` be treated as expired or still valid?

**Options:**
- A. Expired: when `now >= expires_at`, the token is expired
- B. Valid: when `now > expires_at`, the token is expired; exactly at expiry is still valid
- C. Other (please describe)

**Recommended:** A - The phrase "at or after" means expired includes the exact moment of expiry. The test `test_an_expired_link_is_refused` confirms this: `check_token(make_token(..., NOW, KEY), KEY, NOW)[0] == "expired"` expects NOW to be expired.

[Answer]:A

---

### 4. Invalid token return values
When `check_token()` returns "invalid", should it return empty strings for both claim_id and decision, or only for one of them?

**Options:**
- A. Return `("invalid", "", "")` - both empty strings
- B. Return `("invalid", claim_id, decision)` - actual values if they were extractable
- C. Other (please describe)

**Recommended:** A - The docstring says "For 'invalid', return '' for claim_id and decision", and the test `test_a_badly_formed_token_is_refused` expects `("invalid", "", "")`.

[Answer]:A

---

### 5. Database transaction handling in record_decision()
The requirement says `record_decision()` doesn't commit because approvals.py manages the transaction. Should the function do anything special if the UPDATE affects 0 rows (second click scenario)?

**Options:**
- A. Just return False, let the caller handle rollback
- B. Explicitly rollback before returning False
- C. Raise an exception if 0 rows affected
- D. Other (please describe)

**Recommended:** A - The function's job is to execute the UPDATE and report success (True) or failure (False) via the row count. The caller (approvals.py's `decide()` function) handles the rollback explicitly when record_decision returns False.

[Answer]:A

---

## Assumptions

Based on reading the given files, I'm making these assumptions:

1. **Token structure is fixed**: The token format is exactly `claim_id.decision.expires_at.signature` with three dots separating four parts, where:
   - claim_id matches `EXP-\d+`
   - decision is exactly "approve" or "reject"
   - expires_at is 1-12 digits (Unix timestamp)
   - signature is exactly 64 lowercase hexadecimal characters

2. **Signature payload**: The HMAC signature is computed over the first three parts joined by dots, like `"EXP-0035.approve.1795755245"`, encoded as UTF-8 bytes.

3. **Expiry check comes after signature check**: Even if a token is expired, we still validate its signature first, because approvals.py needs the claim_id and decision from an expired token (it returns them, unlike for invalid tokens).

4. **Record decision updates two columns**: The UPDATE statement should set both `status` to the new_status and `decided_by` to `'manager'`, matching what the tests expect.

5. **No logging or error messages**: The four functions in links.py are pure logic with no logging, printing, or error messages—they just return values or True/False.

Please confirm these assumptions or let me know what needs adjustment.

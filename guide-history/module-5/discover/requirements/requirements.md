# Requirements - Module 5: Signed Links and First Click Wins

## Goal

Enable the manager to approve or reject expense claims through secure, time-limited links. The links must be tamper-proof (any change to the link breaks it), and only the first decision counts (clicking twice or clicking both Approve and Reject doesn't change the outcome after the first click).

## Functional Requirements

### FR1: Generate cryptographic signatures
**What:** The `sign()` function creates an HMAC-SHA256 signature of a payload string using a secret key.

**How:** Use Python's `hmac` module with `hashlib.sha256`. The payload is encoded as UTF-8 bytes. The signature is returned as 64 lowercase hexadecimal characters.

**Test:** Given payload `"EXP-0035.approve.1800172800"` and a 32-byte key of repeated `k`, the signature is `c4cc7040613084bd8ff103de8d4a19e38484fc1427fd9ca78c7308e21764bf9c`. Different payloads or keys produce different signatures.

### FR2: Create signed tokens
**What:** The `make_token()` function builds a complete token from a claim ID, decision, expiry timestamp, and secret key.

**How:** Join the three parts (claim_id, decision, expires_at) with dots, sign that string using `sign()`, then append the signature as the fourth part: `claim_id.decision.expires_at.signature`.

**Test:** `make_token("EXP-0035", "approve", LATER, KEY)` returns a string starting with `"EXP-0035.approve."` containing exactly three dots. When checked, it returns `("ok", "EXP-0035", "approve")`.

### FR3: Validate token format and signature
**What:** The `check_token()` function validates a token's structure, verifies its signature, and checks if it has expired.

**How:** 
1. Split the token by dots; expect exactly 4 parts
2. Validate each part's format:
   - claim_id matches `EXP-\d+` (EXP- followed by digits)
   - decision is exactly "approve" or "reject"
   - expires_at is 1-12 digits
   - signature is exactly 64 lowercase hex characters
3. Recompute the signature of the first three parts and compare with `hmac.compare_digest` (never `==`)
4. Check if the current time is at or after the expiry timestamp

**Returns:** A tuple `(outcome, claim_id, decision)` where outcome is:
- `"invalid"` if format is wrong or signature doesn't match (return empty strings for claim_id and decision)
- `"expired"` if signature is valid but current time >= expiry (return the actual claim_id and decision)
- `"ok"` if signature is valid and not expired (return the actual claim_id and decision)

**Test:** Changing any character in a valid token makes it invalid. A token signed with a different key is invalid. A token where `now >= expires_at` returns "expired". Malformed tokens (missing parts, wrong patterns) return "invalid".

### FR4: Record the first decision only
**What:** The `record_decision()` function updates the claim's status to the manager's decision, but only if the claim is still waiting for review.

**How:** Execute a single guarded UPDATE statement:
```sql
UPDATE claims 
SET status = ?, decided_by = 'manager' 
WHERE claim_id = ? AND status = 'manager_review'
```

The row count tells whether this was the first click (1 row) or not (0 rows). No separate read-then-write; two simultaneous clicks both execute the UPDATE, but only one changes a row.

**Returns:** `True` if this click recorded the decision (rowcount = 1), `False` if the decision was already recorded or the claim wasn't waiting (rowcount = 0).

**Test:** First call returns `True` and sets status to "approved" with decided_by "manager". Second call returns `False` and changes nothing. A claim not in "manager_review" status is never changed.

## Guardrails

### G1: Signature comparison is timing-safe
**What must never happen:** An attacker learns how much of a forged signature is correct by measuring how long the comparison takes.

**How enforced:** Use `hmac.compare_digest()` to compare signatures, never `==`. This function takes constant time regardless of where the difference is.

**Test:** Code review in `check_token()` confirms `hmac.compare_digest` is used for the signature comparison.

### G2: Race conditions don't allow double decisions
**What must never happen:** Two clicks at the exact same moment both record their decisions, allowing both Approve and Reject to succeed.

**How enforced:** Use one atomic guarded UPDATE with `status = 'manager_review'` in the WHERE clause. The database's ACID guarantees ensure only one UPDATE changes a row, even with simultaneous execution.

**Test:** The test `test_a_second_click_changes_nothing` calls `record_decision()` twice. The second call returns `False` and the status remains what the first call set.

### G3: No transaction control in record_decision
**What must never happen:** `record_decision()` commits the transaction, conflicting with the caller's transaction management.

**How enforced:** `record_decision()` executes only the UPDATE statement and returns. No COMMIT, no ROLLBACK. The caller (`approvals.py`) manages the transaction boundaries.

**Test:** Code review confirms no `conn.commit()` or `conn.rollback()` calls in `record_decision()`.

### G4: The secret key never leaks
**What must never happen:** The signing key appears in logs, print statements, committed code, or staged files.

**How enforced:** 
- `links.py` only receives the key as a parameter and uses it for signing; it never prints or logs it
- `data/approval.key` is in `.gitignore`
- Pre-commit check searches staged files for key patterns

**Test:** The finish checklist includes running `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` which finds nothing, and `git check-ignore data/approval.key` confirms it's ignored.

## Testing Summary

Each requirement is verified by:
- **FR1 (sign):** `test_the_signature_is_hmac_sha256_in_hex` checks known output and that different inputs produce different signatures
- **FR2 (make_token):** `test_a_good_link_works` verifies token format and successful validation
- **FR3 (check_token):** Multiple tests verify invalid tokens (changed characters, wrong key, bad format), expired tokens, and valid tokens
- **FR4 (record_decision):** Three tests verify first click records, second click does nothing, and non-waiting claims aren't changed
- **Integration:** `uv run approvals.py list` and `uv run approvals.py decide` test the full workflow through the terminal

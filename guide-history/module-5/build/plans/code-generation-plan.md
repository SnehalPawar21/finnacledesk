# Code Generation Plan - Module 5

## Steps

### 1. Import required modules
- [x] Add `import hmac` at the top of links.py
- [x] Add `import hashlib` at the top of links.py
- [x] Add `import re` at the top of links.py for regex pattern matching

### 2. Implement sign() function
- [x] Remove the `raise NotImplementedError` line
- [x] Encode the payload string as UTF-8 bytes: `payload.encode('utf-8')`
- [x] Create HMAC object: `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the hexdigest: `h.hexdigest()`

### 3. Implement make_token() function
- [x] Remove the `raise NotImplementedError` line
- [x] Build the payload from the first three parts: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign()` with the payload and key
- [x] Return the complete token: `f"{payload}.{signature}"`

### 4. Implement check_token() function - Structure validation
- [x] Remove the `raise NotImplementedError` line
- [x] Split the token by dots: `parts = token.split(".")`
- [x] Check if there are exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Extract the four parts: `claim_id, decision, expires_at_str, signature = parts`

### 5. Implement check_token() function - Format validation
- [x] Validate claim_id matches pattern `EXP-\d+` using regex
- [x] Validate decision is exactly "approve" or "reject"
- [x] Validate expires_at is 1-12 digits using regex `^\d{1,12}$`
- [x] Validate signature is exactly 64 lowercase hex characters using regex `^[0-9a-f]{64}$`
- [x] If any validation fails, return `("invalid", "", "")`

### 6. Implement check_token() function - Signature verification
- [x] Rebuild the payload from the first three parts: `f"{claim_id}.{decision}.{expires_at_str}"`
- [x] Compute the expected signature using `sign(payload, key)`
- [x] Compare with `hmac.compare_digest(signature, expected_signature)`
- [x] If signatures don't match, return `("invalid", "", "")`

### 7. Implement check_token() function - Expiry check
- [x] Convert expires_at_str to integer: `expires_at = int(expires_at_str)`
- [x] Check if `now >= expires_at`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise, return `("ok", claim_id, decision)`

### 8. Implement record_decision() function
- [x] Remove the `raise NotImplementedError` line
- [x] Execute the guarded UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters: `(new_status, claim_id)`
- [x] Get the cursor from execute: `cursor = conn.execute(...)`
- [x] Check row count: `return cursor.rowcount == 1`

### 9. Run tests and verify
- [x] Run `uv run python -m pytest tests/test_module5.py` - all 9 tests must pass
- [x] Run `uv run python -m pytest` - all tests including earlier modules must pass
- [x] Run `uv run check.py` - all checks must pass

### 10. Run integration tests
- [x] Run `uv run approvals.py list` - verify it shows a waiting claim with links
- [x] Copy one Approve link from the output
- [x] Run `uv run approvals.py decide "<approve_link>"` - verify it prints "Decision recorded: approved"
- [x] Run the same decide command again - verify it prints "Decision already recorded"

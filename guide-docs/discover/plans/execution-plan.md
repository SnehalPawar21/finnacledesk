# Execution Plan - Module 5

## Files to Change

### 1. `links.py` (modify)
Add implementations for the four functions that are currently stubs:
- `sign()`: HMAC-SHA256 signature generation
- `make_token()`: Build token from parts and signature
- `check_token()`: Validate token format, verify signature, check expiry
- `record_decision()`: Execute guarded UPDATE to record first decision only

**Order of implementation:**
1. `sign()` first - it's used by `make_token()`
2. `make_token()` second - it uses `sign()`
3. `check_token()` third - it validates what `make_token()` creates
4. `record_decision()` last - independent of the other three

## Tests to Run

### Unit tests
- `uv run python -m pytest tests/test_module5.py` - the 9 locked tests for this module
- `uv run python -m pytest` - all tests including earlier modules

### Integration tests
- `uv run approvals.py list` - should show waiting claim RC-10 with Approve and Reject links
- `uv run approvals.py decide "<approve_link>"` - should print "Decision recorded: approved"
- `uv run approvals.py decide "<approve_link>"` (again) - should print "Decision already recorded"

### Code quality
- `uv run check.py` - all checks must pass

## What This Plan Will NOT Do

- Will not change any given files: `approvals.py`, `approval_pages.py`, `tests/test_module5.py`
- Will not add new tests (the locked tests are sufficient; any extra tests would go in a new file)
- Will not add logging, error messages, or comments beyond what's needed for clarity
- Will not modify the database schema or add new tables
- Will not change how `approvals.py` manages transactions
- Will not add input validation beyond what the requirements specify (the docstrings define the contracts)

## Implementation Notes

**For `sign()`:**
- Import `hmac` and `hashlib`
- Encode the payload string as UTF-8 bytes
- Use `hmac.new(key, payload_bytes, hashlib.sha256)`
- Return the hexdigest (automatically lowercase)

**For `make_token()`:**
- Join the first three parts with dots: `f"{claim_id}.{decision}.{expires_at}"`
- Call `sign()` on that string
- Append the signature as the fourth part

**For `check_token()`:**
- Split by dots, expect exactly 4 parts
- Use regex to validate claim_id pattern `EXP-\d+`
- Check decision is "approve" or "reject"
- Check expires_at is 1-12 digits
- Check signature is exactly 64 hex characters
- Recompute signature and compare with `hmac.compare_digest()`
- Check expiry with `now >= int(expires_at)`
- Return appropriate tuple based on validation results

**For `record_decision()`:**
- Execute: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- Get row count from cursor: `cursor.rowcount`
- Return `True` if rowcount == 1, else `False`
- Do not commit or rollback

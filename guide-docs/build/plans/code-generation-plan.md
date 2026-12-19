# Code generation plan for Module 3a

## Steps

- [x] Import the `csv` module at the top of `finnacle_mcp_server/server.py` (after the existing imports)
- [x] Import `Path` from `pathlib` for file path handling
- [x] Add the `GetMyExpenseClaimsInput` Pydantic model with no fields (empty class body, just `pass`)
- [x] Add the `get_my_expense_claims` function with `@mcp.tool()` decorator
- [x] Write the docstring describing the tool: what it returns (JSON list of claims), each field (claim_id, employee_id, expense_date in YYYY-MM-DD, vendor, category, amount in rupees, status, decided_by, submitted_on in YYYY-MM-DD), and that it takes no input
- [x] Add the function signature: `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Read the asker with `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
- [x] If `asker_id` is `None`, raise `ValueError("Cannot determine who is asking")`
- [x] Log the call with `logger.info("get_my_expense_claims called by %s", asker_id)`
- [x] Build the CSV file path: `claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open and read the CSV with `csv.DictReader`
- [x] Filter claims where `row["employee_id"] == asker_id`
- [x] Sort the filtered claims by `expense_date`, descending (newest first)
- [x] Return the sorted claims as JSON: `return json.dumps(claims, ensure_ascii=False)`
- [x] Run `uv run pytest tests/test_module3a.py` and verify all tests pass
- [x] Run `uv run tools_check.py --as E017` and verify it lists only EXP-0033
- [x] Run `uv run tools_check.py --as E012` and verify it lists EXP-0031 and EXP-0027 in that order
- [x] Run `uv run check.py` and verify every line passes

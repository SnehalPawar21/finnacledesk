# Execution plan for Module 3a

## Files to change

**1. `finnacle_mcp_server/server.py`**  
Add the `get_my_expense_claims` tool after the existing `search_handbook` tool. The new tool will:
- Use the `@mcp.tool()` decorator (like `search_handbook`)
- Accept a `Context` parameter to read the asker from `ctx.request_context.meta`
- Read `data/expense_claims.csv` using Python's `csv` module
- Filter claims where `employee_id` matches the asker
- Sort by `expense_date`, newest first
- Return the filtered and sorted claims as a JSON string

## Tests to write

No new tests. The locked test file `tests/test_module3a.py` already covers all requirements.

## What I will not do

- **Not changing any given files:** `mcp_runtime.py`, `tests/test_module3a.py`, the data CSVs, or any other existing code.
- **Not adding error handling for missing CSV files:** The module assumes `data/expense_claims.csv` exists and is readable.
- **Not validating CSV data quality:** The tool assumes the CSV has the expected columns and valid dates.
- **Not adding a separate function to read claims:** The logic stays inside the tool function, following the pattern of `search_handbook`.
- **Not creating a claims cache:** Each call reads the CSV fresh, which is fine for a small dataset.

## Order of work

1. Add an empty Pydantic model `GetMyExpenseClaimsInput` with no fields (for input validation)
2. Add the `get_my_expense_claims` function with the `@mcp.tool()` decorator
3. Write the tool's docstring describing what it returns, each field, and that it takes no input
4. Read the asker from `ctx.request_context.meta.asker_id`, raising an error if missing
5. Read and parse `data/expense_claims.csv`
6. Filter claims for the asker's `employee_id`
7. Sort by `expense_date`, newest first
8. Return as JSON
9. Run all tests to verify

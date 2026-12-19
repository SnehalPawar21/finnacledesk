# Requirement verification questions for Module 3a

## Question 1: Date sorting
When returning claims "newest first," should the tool sort by `expense_date` (when the expense happened) or `submitted_on` (when the employee submitted the claim)?

A. Sort by `expense_date` (when the expense happened)  
B. Sort by `submitted_on` (when the claim was submitted)  
C. Sort by `claim_id` (since they appear sequential)  
D. Other (please describe)

**Recommended:** A. Sort by `expense_date` — this is what an employee would expect when they ask "what are my recent expenses?"

[Answer]:A

## Question 2: Error message when no asker
When a call has no asker_id in the request's _meta, what should the error message say?

A. "Missing asker_id in request metadata"  
B. "Cannot determine who is asking"  
C. "Unauthorized: no employee context"  
D. Other (please describe)

**Recommended:** B. "Cannot determine who is asking" — it's clear and doesn't expose internal field names.

[Answer]:B

## Question 3: Return format for empty results
When an employee has no claims (or the employee_id is unknown), what should the tool return?

A. An empty JSON array `[]`  
B. A JSON object with a message: `{"claims": [], "message": "No claims found"}`  
C. Raise an error  
D. Other (please describe)

**Recommended:** A. An empty JSON array `[]` — consistent with the normal return format and simpler for the AI model to handle.

[Answer]:A

## Question 4: Field selection
The CSV has these fields: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on. Should the tool return all of them?

A. Return all fields from the CSV  
B. Exclude `decided_by` (internal field)  
C. Exclude both `decided_by` and `employee_id` (since the employee knows who they are)  
D. Other (please describe)

**Recommended:** A. Return all fields — the AI model might need any of them to answer questions like "who approved my claim?" (decided_by) or to verify the employee_id.

[Answer]:A

---

## Assumptions

1. **CSV format is stable:** The expense_claims.csv file has the exact columns shown in the data file, and they won't change during this module.

2. **Employee IDs are case-sensitive:** "E017" and "e017" are different employees (following Python string comparison).

3. **The tool name is exactly `get_my_expense_claims`** as stated in the task and used in the test file.

4. **JSON encoding:** The tool returns a JSON string (not a Python list), since that's the pattern `search_handbook` follows: `return json.dumps(...)`.

5. **Logging goes to standard error:** Following the MCP server pattern where `logger.info()` goes to stderr, not stdout.

6. **The CSV file path is `data/expense_claims.csv`** relative to the project root, since that's where the file exists.

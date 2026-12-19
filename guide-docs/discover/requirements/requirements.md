# Requirements for Module 3a: the claims tool

## Goal
Add a tool to the MCP server that returns an employee's own expense claims, ensuring employees can never see other employees' claims, no matter how the AI model writes the tool's arguments.

## Functional requirements

**R1: Private data access**  
The tool returns only the expense claims of the employee who is asking. The asker is identified by `asker_id` in the request's `_meta` (set by the desk, never by the AI model). If the asker_id is unknown or the employee has no claims, the tool returns an empty JSON array.

**R2: No model-controlled inputs**  
The tool accepts no input parameters at all. This prevents the AI model from naming an employee, which would break the security boundary.

**R3: Newest first**  
Claims are sorted by `expense_date` (the date the expense happened), newest first. This matches what an employee expects when asking "what are my recent expenses?"

**R4: Complete claim data**  
Each claim includes all fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, and `submitted_on`. Dates are in YYYY-MM-DD format, amounts are in rupees.

**R5: Clear tool description**  
The tool's docstring (which the AI model reads) describes what the tool returns, each field and its format, and that it takes no input.

## Guardrails

**G1: Asker verification**  
If the request has no `asker_id` in its `_meta`, the tool raises an error: "Cannot determine who is asking." This prevents any call that bypasses the desk's authentication.

**G2: Input validation**  
A Pydantic model with no fields validates the (empty) input. This enforces that the tool truly accepts no parameters.

**G3: Output isolation**  
The tool logs to standard error only (using `logger.info()`), never to standard output, because the MCP server uses stdout for the protocol.

## How requirements will be tested

- **R1, R3, R4:** `pytest tests/test_module3a.py` checks that E017 sees only EXP-0033, E012 sees only EXP-0031 and EXP-0027 in that order, and each claim has the described fields with dates in YYYY-MM-DD format.

- **R2:** The test `test_the_tool_takes_no_inputs` reads the tool's input schema and confirms it has no properties.

- **R5:** The test `test_each_claim_has_the_described_fields` checks the fields match the description.

- **G1:** The test `test_a_call_with_no_asker_is_refused` calls the tool with no asker_id and confirms it fails with an error mentioning "asker."

- **G2:** Covered by R2's test.

- **G3:** Manual verification: the tool runs without breaking the MCP connection.

The module also runs `uv run tools_check.py --as E017` and `--as E012` to verify the tool works as the desk will call it, and `uv run check.py` to verify code quality.

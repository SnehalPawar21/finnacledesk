# Requirements Verification Questions - Module 1

## Question 1: Retry behavior on partial failures
If Gemini returns a response but with no text (empty string), should this count as a successful call or trigger a retry?

**A.** Treat it as success and return the empty string  
**B.** Retry it like any other failure  
**C.** Raise GeminiAPIError immediately without retry  
**D.** Other (please describe)

**Recommended:** A - The response itself is valid; Gemini sometimes returns short or empty answers for certain queries.

**Why:** The docstring says to return `""` if there is no text, implying empty text is a valid outcome.

[Answer]:A

---

## Question 2: What exceptions trigger a retry?
Which errors from Gemini should we retry?

**A.** Only network errors (connection timeout, 503 service unavailable)  
**B.** All exceptions except our own GeminiAPIError  
**C.** Any exception from the generate_content call  
**D.** Other (please describe)

**Recommended:** C - Retry any exception, since the tests show a generic RuntimeError("503...") being retried.

**Why:** The locked test uses `RuntimeError` for a 503, so we can't assume a specific exception type. Retrying broadly handles temporary issues.

[Answer]: C

---

## Question 3: Duration measurement with retries
When calculating the `duration` field, should it include the wait time between retry attempts?

**A.** Yes, measure total wall-clock time from first attempt to final result  
**B.** No, measure only the time spent in actual API calls  
**C.** Other (please describe)

**Recommended:** A - Total time matters for showing the employee how long they waited.

**Why:** From a user's perspective, the total wait (including retry delays) is what they experience.

[Answer]:A

---

## Question 4: Error message in GeminiAPIError
What should the error message say when all 3 attempts fail?

**A.** Include the last exception's message: "Failed after 3 attempts: [original error]"  
**B.** Generic message: "Gemini API unavailable after retries"  
**C.** Just count the attempts: "Failed after 3 attempts"  
**D.** Other (please describe)

**Recommended:** A - Helps with debugging if something is wrong beyond temporary overload.

**Why:** The original error (like "503" or "authentication failed") tells us whether it's a transient issue or a configuration problem.

[Answer]:A

---

## Assumptions
1. The `GEMINI_API_KEY` environment variable is set in `.env` and is valid.
2. The response from `generate_content()` always has a `usage_metadata` attribute with the three token count fields.
3. The response has a `.text` attribute containing the reply (or empty string if none).
4. The existing `@traceable` decorator will correctly receive the returned dict and extract the usage_metadata for LangSmith.
5. We'll apply the retry decorator to an inner function that makes the actual API call, so we can measure total duration including retries.

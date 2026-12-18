# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini()` to send each employee's question to Google's Gemini AI model and return the answer with accurate token counts. The function must handle temporary failures by retrying, and must report the real token usage so LangSmith can calculate the cost of each conversation.

## Functional Requirements

### FR1: Send question to Gemini and return the answer
The function accepts a message text and system instruction, calls Gemini's API using the specified client and configuration, and returns the AI's reply as a string. If Gemini returns no text, return an empty string `""`.

**Test:** `test_it_returns_the_answer` verifies the reply text is returned. `uv run ask.py` with a real key shows an actual answer.

### FR2: Return accurate token counts from the response
Read the three token counts (`prompt_token_count`, `candidates_token_count`, `total_token_count`) from the response's `usage_metadata` and return them as `input_tokens`, `output_tokens`, and `total_tokens`. Never estimate or calculate these values: LangSmith uses them to calculate cost.

**Test:** `test_it_returns_the_real_token_counts` checks the counts match what the fake Gemini returns. `uv run ask.py` with a real key shows non-zero token counts.

### FR3: Retry failed calls up to 3 attempts
If the API call raises any exception, retry it. Make at most 3 attempts in all. Wait 1 second before the second attempt and 2 seconds before the third. If all 3 attempts fail, raise `GeminiAPIError` with a message that includes the original error.

**Test:** `test_a_failure_is_retried` verifies a single failure is retried and succeeds. `test_it_gives_up_after_three_attempts` confirms exactly 3 attempts are made before giving up.

### FR4: Report call duration including retries
Measure the total wall-clock time from the start of the first attempt to receiving the final result (including any retry waits), and return it as `duration` in seconds.

**Test:** `test_it_reports_how_long_the_call_took` checks that duration is a number >= 0. Manual testing shows realistic timing.

### FR5: Use the specified API call structure
Call Gemini using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and `client.models.generate_content()` with `model=MODEL_NAME`, `contents=message_text`, and `config=types.GenerateContentConfig(system_instruction=system_instruction)`.

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the model name, message, and system instruction are passed correctly.

## Guardrails

### G1: API key security
The API key is read only from the `GEMINI_API_KEY` environment variable (loaded from `.env` by the existing `load_dotenv()` call). The key must never be printed to logs, the console, or written to any file.

**Enforcement:** The code uses only `os.getenv("GEMINI_API_KEY")` and passes it directly to the client. No logging or output of the key value. At Finish stage, we grep staged files for key patterns and verify nothing is found.

### G2: Preserve LangSmith tracing
The existing `@traceable` decorator above `call_gemini()` must remain unchanged. It depends on the returned dict containing a `usage_metadata` key with the token counts, so LangSmith can calculate cost.

**Enforcement:** The function returns a dict with the exact structure the decorator expects: `{"reply": str, "usage_metadata": {...}, "duration": float}`. The decorator and its metadata parameters are not modified.

### G3: Use specified library versions
The versions in `pyproject.toml` (pytest==9.2.0 and unpinned versions for runtime dependencies) must remain as given. If a version seems incorrect, verify against PyPI before changing it.

**Enforcement:** No changes to `pyproject.toml`. Check PyPI if unsure about a library's API.

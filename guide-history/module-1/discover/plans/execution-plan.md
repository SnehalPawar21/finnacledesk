# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py`
**What changes:** Fill in the body of `call_gemini(message_text, system_instruction)`.

**Why:** This is the only file that needs implementation. The function stub, imports, decorator, and error class are already in place.

**Changes:**
- Create a retry-decorated helper function that makes the actual `generate_content()` call
- Wrap the helper in timing code to measure total duration
- Extract token counts from `response.usage_metadata`
- Extract reply text from `response.text`
- Return the dict with `reply`, `usage_metadata`, and `duration`
- If all retries fail, raise `GeminiAPIError` with the last error message

## Tests to Write

No new test files. The locked tests in `tests/test_module1.py` cover all requirements:
- Answer text returned
- Token counts read from response
- Question and instruction sent correctly
- Duration reported
- Single failure retried
- Three attempts before giving up

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module1.py` - all tests pass (live test skipped without RUN_LIVE=1)
2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` - prints reply with real token counts
3. **Setup check:** `uv run check.py` - all checks pass

## What We Will Not Do

- **No changes to other files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, and `tests/test_module1.py` stay as they are
- **No new retry logic elsewhere:** Only `call_gemini()` handles retries; `handler.py` already catches `GeminiAPIError`
- **No logging of API keys:** The key is used only in the client initialization
- **No conversation history:** Module 1 sends only the current message; history comes in a later module
- **No image support:** Module 1 handles text only; `handler.py` already rejects images

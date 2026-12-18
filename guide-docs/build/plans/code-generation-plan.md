# Code Generation Plan - Module 1

## File: `gemini_client.py`

### Step 1: Create the retry-decorated helper function
- [x] Define an inner function `_make_call()` inside `call_gemini()`
- [x] Apply the `@retry` decorator from tenacity with:
  - `stop=stop_after_attempt(3)` (maximum 3 attempts total)
  - `wait=wait_exponential(multiplier=1, min=1, max=4)` (wait 1s, then 2s, then 4s)
  - `reraise=True` (so the last exception propagates)
- [x] Inside `_make_call()`, create the Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call `client.models.generate_content()` with:
  - `model=MODEL_NAME`
  - `contents=message_text`
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Return the response object

### Step 2: Measure total duration and handle retries
- [x] Record the start time with `time.time()`
- [x] Wrap `_make_call()` in a try-except block
- [x] In the try block, call `response = _make_call()`
- [x] In the except block, catch any exception, calculate duration, and raise `GeminiAPIError` with message: `f"Failed after 3 attempts: {str(e)}"`
- [x] After successful call, calculate duration: `duration = time.time() - start_time`

### Step 3: Extract reply text and token counts
- [x] Get reply text: `reply = response.text if hasattr(response, 'text') and response.text else ""`
- [x] Extract token counts from `response.usage_metadata`:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`

### Step 4: Return the structured result
- [x] Return a dict with three keys:
  - `"reply": reply`
  - `"usage_metadata": {"input_tokens": input_tokens, "output_tokens": output_tokens, "total_tokens": total_tokens}`
  - `"duration": duration`

### Step 5: Remove the NotImplementedError
- [x] Delete the existing `raise NotImplementedError("Module 1: fill in call_gemini()")` line

## Verification After Implementation
- [x] Run `uv run pytest tests/test_module1.py` - all tests pass
- [x] Run `uv run ask.py "What is FinnacleDesk?" --as E012` - prints reply with token counts
- [x] Run `uv run check.py` - all checks pass

# Requirements verification questions - Module 2

Please answer each question below. Mark your chosen option and fill in `[Answer]:` on the line below each question.

---

## Question 1: Rule text boundaries
When extracting a rule's text (from the end of its heading to the next heading), should we:

**A. Include all content including blank lines between rules** _(recommended)_  
The rule's text is everything from the end of its heading line to the character right before the next heading's `###`, preserving spacing and blank lines. This keeps the original formatting.

**B. Strip leading and trailing whitespace only**  
Take everything between headings and strip whitespace from start and end, but keep internal spacing.

**C. Normalize all whitespace**  
Collapse multiple blank lines into one and strip edges.

**D. Other (please describe)**

**Why A is recommended:** Tests expect the text to contain specific strings like "2,500", and preserving original formatting ensures we don't accidentally break anything.

[Answer]:A

---

## Question 2: What if the handbook has fewer or more than 12 rules?
The test expects exactly 12 rules from the saved handbook. If in the future the handbook changes:

**A. The function should work correctly regardless of rule count** _(recommended)_  
`split_into_rules()` returns however many rules match the pattern. The test is checking the current handbook's structure, but the code should be general.

**B. The function should validate and reject if not exactly 12 rules**  
Raise an error if rule count doesn't match expected.

**C. Other (please describe)**

**Why A is recommended:** The function should be reusable if the handbook grows. The test locks in current state; the function should be flexible.

[Answer]:
A
---

## Question 3: Chroma query result handling
When Chroma returns search results, the distances might be negative (for cosine similarity sometimes normalized differently) or missing:

**A. Clamp the score to [0, 1] range after computing 1 - distance** _(recommended)_  
Score = max(0, min(1, 1 - distance)). This handles any unexpected distance values safely.

**B. Trust Chroma's cosine distance is always in [0, 2] range**  
Assume distance is always between 0 and 2, so 1 - distance always gives [−1, 1], which we then clamp.

**C. Use the distance as-is without transformation**  
Return Chroma's distance directly as the score.

**D. Other (please describe)**

**Why A is recommended:** Defensive programming ensures scores are always meaningful percentages (0 = no match, 1 = perfect match) even if Chroma's internals change.

[Answer]:A

---

## Question 4: Rule ID extraction order in found_rule_ids()
When the reply mentions the same rule ID multiple times:

**A. Each rule ID appears only once, at its first mention** _(recommended)_  
"Per FIN-001 and FIN-003, meals (FIN-001) are covered" → ["FIN-001", "FIN-003"]. This matches the test's expected behavior.

**B. Keep duplicates in order of mention**  
["FIN-001", "FIN-003", "FIN-001"]

**C. Return unique IDs in alphabetical order**  
["FIN-001", "FIN-003"] sorted

**D. Other (please describe)**

**Why A is recommended:** The test explicitly checks this behavior: "FIN-099 and FIN-001, meals are covered (FIN-001)" should return only ["FIN-001"], appearing once.

[Answer]:A

---

## Question 5: What if the reply mentions no rule IDs?
When Gemini's reply doesn't cite any rule IDs:

**A. Return an empty list** _(recommended)_  
No citations means no sources to show.

**B. Return all searched passage IDs**  
Assume all passages were relevant even if not explicitly cited.

**C. Other (please describe)**

**Why A is recommended:** The requirement says "shows as sources only the rules that the search really found" AND that the reply names. If the reply names none, show none.

[Answer]:A

---

## Assumptions

Based on the given code and tests, I'm assuming:

1. **The handbook format is stable**: Rules always start with `### **RULE-ID Title**` matching `RULE_ID_PATTERN`.

2. **Rule IDs are unique**: Each rule ID appears exactly once as a heading in the handbook.

3. **Chroma collection is already configured correctly**: The given `open_collection()` returns a collection using cosine distance metric.

4. **Embedding dimension matches**: The embeddings from `embed_question()` have the same dimension as the stored passage embeddings (Gemini's gemini-embedding-2 model).

5. **TOP_K won't exceed total rules**: The handbook has 12 rules, TOP_K is 5, so we'll always get results.

6. **Thread safety is not required**: The desk handles one message at a time; no concurrent searches.

Please review these assumptions. If any seem wrong, let me know in your answer.


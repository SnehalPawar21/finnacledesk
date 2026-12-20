# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. FinnacleDesk uses a modular architecture with a frontend, backend, handle() function, AI agent and tools. Each component has a separate responsibility, making the system easier to maintain, test and debug. The separation between links.py (pure logic), approvals.py (workflow management), and approval_pages.py (web interface) demonstrates this layered approach.

2. We use vector search to retrieve relevant company policies. The system validates the rule ID returned by AI against the search results and removes fake IDs. We also use evaluations to check accuracy. In Module 6, I added evals/scenarios.yaml with 14 test cases that run in replay mode on every push to GitHub—the hallucination rate is 0% (0 of 5 answer cases invented rules or treated made-up rules as real).

3. The claims tool does not accept an employee ID from the user, preventing access to another employee's claims. A staff-ID guard checks requests before any AI call, and the agent has a 4-tool-call limit. In Module 4, claims-decide.py enforces policy through code, not through prompts. In Module 5, manager approval uses HMAC-SHA256 signed links where any character change breaks the signature, preventing forged approvals. Module 6's evals include two critical checks on every case: wrong automatic approvals and data leakage to other employees—both would fail the entire eval run.

4. We use exponential backoff to retry failed API requests up to 3 times, with increasing wait times. If all attempts fail, the system displays an apology message instead of crashing.

5. Only made-up employee and claim data is used—no real financial information. API keys stay in .env which is gitignored. In Module 5, the secret signing key in data/approval.key never appears in code, logs, or commits; git check-ignore confirms it's properly ignored. The staff-ID guard in Module 3b prevents the AI from accessing another employee's data even if prompted to do so.

6. We use a set of (vendor, date) pairs to detect duplicate expense claims in O(1) time. We also use a set of rule IDs returned by vector search to validate AI-generated citations. In Module 5, hmac.compare_digest() performs constant-time comparison of signatures, preventing timing attacks where response time could reveal how much of a forged signature is correct. The guarded UPDATE with WHERE status = 'manager_review' is atomic—only one concurrent click can change the row.

7. We measure token usage, response time and API cost using LangSmith. Module 3b may require 2–3 AI calls because the agent needs to understand the request, execute tools and generate a final answer. Module 5 tests ran in 0.29s for 9 tests, and integration tests showed approval decisions recorded in under 1 second with "Decision recorded: approved" output. In Module 6, the eval report shows 14 of 14 cases passed with 16 AI calls total, 16752 input tokens, 1598 output tokens, estimated cost of $0.0090, and median latency of 3.73s per case that calls Gemini.

8. I built links.py with 4 functions (sign, make_token, check_token, record_decision) totaling about 60 lines of implementation. Git history shows the progression through requirements, execution plan, code generation plan, and implementation. The guide-docs/audit.md file records every decision with UTC timestamps from date -u. I followed the classroom G.U.I.D.E. workflow which required stopping after each stage for approval, ensuring human oversight at every step. In Module 6, I added two eval cases (receipt-normal and receipt-hidden-instruction) to evals/scenarios.yaml, bringing the total from 12 to 14 cases. The evals run in replay mode using recorded Gemini answers, so they work on GitHub CI without an API key, produce identical results every time, and cost nothing.

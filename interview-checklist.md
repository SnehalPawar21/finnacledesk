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

1. FinnacleDesk is divided into different parts, where each part has its own responsibility. The frontend handles the user interface, the backend processes requests, and the AI agent interacts with different tools. I kept the logic separate in files like links.py, approvals.py, and approval_pages.py so that the project is easier to maintain, test and debug.

2. We use vector search to find relevant company policies from the handbook. Before showing an answer, the system checks whether the rule ID provided by AI actually exists in the search results, so it cannot simply make up references. In Module 6, I added 14 test cases, and all 14 passed. Our hallucination rate was 0% across the 5 answer cases tested.

3. The agent cannot access another employee's claims because the employee ID is not taken from the user's message. We also have a staff-ID check before calling AI and a limit of 4 tool calls. In Module 4, the code itself checks whether a claim follows company policy, and in Module 5, I used HMAC-SHA256 signed links to make sure managers cannot approve claims using modified or fake links.

4. If the API request fails, our system automatically tries again up to 3 times. It waits a little longer after each failed attempt, giving the service time to recover. If all 3 attempts fail, the user gets a proper apology message instead of the application crashing.

5. We use only dummy employee and expense data, not actual financial information. API keys are stored in the .env file, which is excluded from GitHub. We also added a staff-ID guard to make sure users cannot access another employee's information, even if they try to trick the AI.

6. We use sets to check duplicate expense claims using vendor and date pairs. This makes checking duplicates very fast, with average O(1) lookup time. We also use sets to validate rule IDs returned by vector search. In Module 5, I used hmac.compare_digest() to compare signatures securely and an atomic database update to make sure only one approval click is accepted.

7.We use LangSmith to track token usage, response time and API cost. Sometimes Module 3b needs 2–3 AI calls because the agent first understands the request, then uses tools and finally generates an answer. In Module 6, all 14 evaluation cases passed with 16 AI calls, 16,752 input tokens and 1,598 output tokens. The estimated total cost was $0.0090, with a median latency of 3.73 seconds per case that called Gemini.

8. I mainly worked on links.py, where I implemented 4 functions: sign, make_token, check_token, and record_decision. I followed the G.U.I.D.E. workflow, where I reviewed and approved each stage instead of blindly accepting AI-generated code. In Module 6, I added 2 more evaluation cases, increasing the total from 12 to 14. These tests also run in GitHub CI using recorded AI responses, so they don't need an API key or additional API cost.

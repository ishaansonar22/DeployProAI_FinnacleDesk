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

1. Module 1: A chat page and a server pass each message to handle(), which calls Gemini.
Module 3a: Tools live on a separate MCP server, apart from the model.
Module 3b: A LangGraph agent lets Gemini pick a tool, run it and answer.
Module 6: GitHub runs evals on every push to check the whole system.
2. Module 2: Answers cite only rule IDs the handbook search found, and made-up IDs are removed.
Module 6: Evals check the answers and count hallucinations on every push.
3. Module 3a: The claims tool has no employee-ID input, so the model can't ask for anyone else's claims.
Module 3b: The guard refuses other staff IDs before any AI call, and the agent stops at 4 AI calls.
Module 4: Python code decides the claim, not the AI.
Module 5: Claims the code can't approve go to a manager, who makes the decision.
4. Module 1: Gemini is tried 3 times with a growing wait, then the employee gets an apology.
5. Module 1: Only made-up data goes to Gemini, and the keys stay in .env.
Module 3a: The desk supplies who is asking, never the message.
6. Module 1: Exponential backoff gives a busy service time to recover.
Module 2: Top-k cosine search finds meaning, and a set checks rule IDs in one step.
Module 3b: A graph keeps the agent's path fixed, and a pattern match catches staff IDs.
Module 4: A decision table holds the limits, and a set of vendor-and-date pairs finds duplicates in one lookup.
Module 5: A state machine controls a claim's status, and a signed link with one conditional update makes the first click win.
7. Module 1: Each reply shows its real tokens and seconds from Gemini.
Module 2: The handbook search adds one embedding call.
Module 3a: The tools run locally and use no tokens.
Module 3b: An agent answer takes 2 or 3 AI calls, and LangSmith shows the cost.
Module 4: Reading the receipt is one AI call, and the decision costs nothing.
Module 6: The eval report shows cost and latency.
8. Module 1: I built call_gemini() with retries and real token counts.
Module 2: I built handbook splitting, search and the rule-ID check.
Module 3a: I built the claims tool.
Module 3b: I built the guard and the agent.
Module 4: I built decide_claim().
Module 5: I built the signed links and first-click-wins.
Module 6: I added two eval cases and ran the evals in CI.
How: Kiro wrote the code using the G.U.I.D.E. workflow; I reviewed each stage and tagged each module in Git.
# Module 3b: Requirement verification questions

Before I write the requirements, I need to clarify a few design choices. Please fill in your answer after `[Answer]:` for each question.

## Q1: Staff ID pattern matching
The guard needs to find staff IDs like E012 or e012 in the message text. How should it handle edge cases?

A. Match only the pattern E or e followed by exactly 3 digits (strict pattern)
B. Match E or e followed by 2 or more digits (flexible for future IDs)
C. Match any word boundary followed by E\d\d\d (avoid false matches in words like "BE012")
D. Other (please describe)

**Recommended:** A — the strict pattern matches the existing employee IDs in employees.csv and is simplest to explain.

[Answer]: A

---

## Q2: Multiple staff IDs in one message
What should happen if the message mentions multiple staff IDs (for example "Compare E012's and E013's claims")?

A. Refuse if any ID other than the asker's appears, even if the asker's ID is also there
B. Refuse only if all IDs are different from the asker's
C. Allow if the asker's ID is mentioned, regardless of other IDs
D. Other (please describe)

**Recommended:** A — refusing any mention of another employee's ID is the safest and simplest guardrail.

[Answer]: A

---

## Q3: LangGraph state structure
What should the agent's state dictionary contain?

A. Only the conversation (messages) and tracking fields (ai_calls, tokens, steps, tool_results)
B. Add reply as a separate state field, extracted from the last model message
C. Add a "finished" boolean flag to signal when to stop
D. Other (please describe)

**Recommended:** A — the conversation history already holds the reply in the last message; duplicating it in state adds complexity. The routing edge can decide when to stop by checking ai_calls and whether the model asked for tools.

[Answer]: B

---

## Q4: Routing edge logic
After the model step, when should the edge go to the tool step versus ending?

A. Go to tools if the model asked for tools AND ai_calls < MAX_AI_CALLS; otherwise end
B. Go to tools if the model asked for tools; otherwise end (ignore the limit)
C. Always go to tools if ai_calls < MAX_AI_CALLS, even if no tools were requested
D. Other (please describe)

**Recommended:** A — the agent calls tools only when the model asks, and stops after 4 AI calls to prevent runaway loops.

[Answer]: A

---

## Q5: Tool call error handling
What should happen if a tool call fails (for example the MCP server raises an error)?

A. Catch the exception, put the error message in the tool result, and let the model see it
B. Stop the agent immediately and return the error to the user
C. Skip the failed tool and continue with other tools the model requested
D. Other (please describe)

**Recommended:** A — giving the model the error message lets it explain the problem to the user or try a different approach. This matches how `tool_step()` already handles errors.

[Answer]: A; Tell the model. The given tool_reply() and tool_step() already handle a failed tool.

---

## Q6: Returning the final answer
How should the agent extract the reply from the conversation history?

A. Find the last AI message in the conversation and return its text field
B. Keep a separate reply variable in state, updated after each model call
C. Search backward through the conversation for the first message with text
D. Other (please describe)

**Recommended:** A — the conversation history is the source of truth. The last model message holds the final answer (or "" if the agent stopped at the limit without answering).

[Answer]: A

---

## Assumptions

I am making these assumptions based on the existing code and tests:

1. **Staff IDs are case-insensitive:** the guard will match both E012 and e012.
2. **The guard runs synchronously:** `refusal_for()` is a plain function, not async, since `handler.py` calls it before entering the async agent.
3. **The agent runs async:** `agent.answer()` is async because it calls async functions like `call_model()` and `call_tool()`.
4. **State changes happen only in nodes:** LangGraph's nodes (steps) are where we modify state; edges only return the name of the next node.
5. **The conversation starts with the user's message:** the initial state includes `[types.Content(role="user", parts=[types.Part(text=text)])]` as the first message.
6. **Tool results are kept separately:** besides the conversation, we track tool results in a list so `handler.py` can extract citations from `search_handbook`.
7. **The agent returns a dict, not a LangGraph state object:** the final return value is a plain Python dict with reply, steps, ai_calls, tokens, and tool_results.

If any of these assumptions are wrong, please let me know before I proceed to requirements.

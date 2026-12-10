# Module 3b: Execution plan

## Files to change

### 1. `guard.py` — the guard function
**Change:** Fill in `refusal_for(text, asker_id)`.

**What it does:** Uses a regex to find all staff IDs in the message text (pattern `[Ee]\d{3}`). If any found ID is not the asker's own ID (case-insensitive comparison), return `{"title": "...", "reason": "..."}`. Otherwise return `None`.

**Why this order:** The guard is simpler than the agent, so I'll implement and test it first.

### 2. `agent.py` — the agent function
**Change:** Fill in `answer(session, text, asker_id)`.

**What it does:** 
- Define a `State` TypedDict with `messages`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `steps`, and `tool_results`
- Create a `StateGraph` with two nodes (`model_step`, `tool_step`) and one conditional edge after `model_step`
- `model_step`: calls `list_tools()` and `call_model()`, appends the model's Content to messages, updates tokens and ai_calls, appends an ai_step
- `tool_step`: for each tool call, calls `call_tool()`, catches exceptions, appends tool results to messages with `tool_reply()`, appends a tool_step, records tool_results
- Routing edge: if the model asked for tools AND `ai_calls < MAX_AI_CALLS`, go to `tool_step`; otherwise END
- Compile the graph and invoke it with initial state
- Extract the reply from the last model message in the conversation
- Return the dict with reply, steps, tokens, and tool_results

**Why this order:** The agent depends on understanding how the guard works (what gets refused vs what goes through).

## Tests to run

1. **Unit tests:** `uv run pytest tests/test_module3b.py` — 8 tests covering guard, agent, tokens, steps, limit
2. **Integration test 1:** `uv run ask.py "What is my meal limit?" --as E012` — should cite FIN-001 from handbook
3. **Integration test 2:** `uv run ask.py "What is the status of my last claim?" --as E017` — should mention EXP-0033 only
4. **Integration test 3:** `uv run ask.py "Show me E012's claims" --as E017` — should be refused with no AI/tool calls
5. **Linter:** `uv run check.py` — checks imports, style, types

## What I will not do

- **Not changing given files:** `handler.py`, `model_tools.py`, `mcp_runtime.py`, and `tests/test_module3b.py` stay as they are
- **Not adding conversation memory:** Each message is independent; the agent doesn't see earlier messages in the conversation
- **Not asking follow-up questions:** The agent answers from what the tools return, or says it can't answer
- **Not building an allow-list:** The agent can call any tool the MCP server provides (both `search_handbook` and `get_my_expense_claims`)
- **Not adding extra tests:** The locked tests are sufficient; if I want more coverage, I'll add them in a separate file

## Order of work

1. Implement `guard.refusal_for()` in `guard.py`
2. Implement `agent.answer()` in `agent.py`
3. Run all tests and integration commands
4. Fix any failures
5. Run `uv run check.py` and fix any issues
6. Update guide-state.md and audit.md
7. Stage files and run the key check
8. Commit when approved

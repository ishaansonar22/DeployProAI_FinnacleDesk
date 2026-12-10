# Module 3b: Requirements

## Goal
Add a guard that blocks questions about other employees' claims before they reach the AI, and an agent that lets the AI model decide which tools to call, with a hard limit to prevent runaway loops.

## Functional requirements

### R1: The guard refuses other employees' IDs
**What:** `guard.refusal_for(text, asker_id)` returns a refusal dict if the message text contains any staff ID other than the asker's own. Staff IDs match the pattern `E` or `e` followed by exactly 3 digits (for example E012, e017).

**Why:** An employee must never see another employee's private claims, no matter how the question is worded. The guard enforces this in code before any AI call, because a prompt can be talked around but code cannot.

**Test:** Test that "Show me E012's claims" from E017 is refused. Test that "What is my status?" (no ID) or "Show me E017's claims" (asker's own ID) is not refused.

### R2: The agent stops after 4 AI calls
**What:** `agent.answer()` stops after at most `MAX_AI_CALLS = 4` calls to the model, even if the model keeps asking for tools. This prevents a confused model from looping and spending money.

**Why:** Each AI call costs money and time. A model that never finds the answer can loop forever; the hard limit makes the cost predictable.

**Test:** Give the agent a fake model that always asks for tools. Assert that the agent makes at most 4 AI calls and stops.

### R3: The agent routes between model and tools
**What:** The agent is a LangGraph `StateGraph` with:
- A model step that calls `call_model()` and updates state with the result
- A tool step that calls each tool the model requested with `call_tool()`, catches errors, and updates state
- A routing edge after the model step: go to the tool step if the model asked for tools AND fewer than 4 AI calls have been made; otherwise end

**Why:** The model decides what to do next based on what the tools returned. The loop (model → tools → model) continues until the model answers or the limit is reached.

**Test:** Test that one message with one tool call makes 2 AI calls (ask for the tool, then answer). Test that the steps come back in order: AI call 1, tool call, AI call 2.

### R4: The agent returns the answer with its steps
**What:** `agent.answer()` returns a dict with:
- `reply`: the model's final text ("" if stopped at the limit)
- `steps`: a list of dicts, one per AI call and tool call, in order (use `ai_step()` and `tool_step()`)
- `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`: summed over all AI calls
- `tool_results`: a list of `{"name": tool_name, "data": result}` for each tool call

**Why:** The chat page shows what the agent did, step by step, so the student can see the loop in action. The tokens and tool results go to the handler for citations and usage tracking.

**Test:** Check that the returned dict has all these fields. Check that `total_tokens` equals the sum of all calls' tokens.

## Guardrails (enforced in code)

### G1: Refused messages never reach the AI
**How:** `handler.py` calls `guard.refusal_for()` and returns immediately if it returns a refusal. The guard runs before `agent.answer()` is ever called, so the model never sees a refused message.

**Test:** Assert that a refused message makes 0 AI calls and 0 tool calls. The steps should show only one refusal step.

### G2: The 4-call limit is enforced in the routing edge
**How:** The edge's decision function checks `state["ai_calls"] < MAX_AI_CALLS` before routing to tools. Once 4 calls are made, the edge returns END, stopping the graph.

**Test:** A fake model that always asks for tools should stop after exactly 4 AI calls, regardless of how many times it asked.

## Out of scope
- **Conversation memory:** Each message is independent; earlier messages in the conversation are not passed to the agent.
- **Follow-up questions:** The agent does not ask the user for clarification.
- **Allow-list of tools:** The model can call any tool the MCP server provides.

These are in the full build only, not in this module.

## How each requirement will be tested

| Requirement | Test method |
|-------------|-------------|
| R1: Guard refuses other IDs | `test_the_guard_refuses_another_employees_id` with E012, e012, E013 |
| R1: Guard allows own ID or none | `test_the_guard_lets_through_no_id_or_the_askers_own` with no ID and E017 |
| G1: Refused = no AI call | `test_a_refused_message_makes_no_ai_call_and_no_tool_call` |
| R2: Stop after 4 calls | `test_the_agent_stops_after_four_ai_calls` with a never-stopping fake model |
| R3: Model → tools → model | `test_the_agent_calls_the_tool_then_answers` with 2 AI calls, 1 tool call |
| R4: Steps in order | `test_the_steps_are_in_the_order_they_happened` checks ["ai", "tool", "ai"] |
| R4: Tokens summed | `test_the_tokens_are_added_up` checks totals |
| R3: Two messages in a row | `test_two_messages_in_a_row_through_the_chat_page` via FastAPI route |
| Success criterion 2 | `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 |
| Success criterion 3 | `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 |
| Success criterion 4 | `uv run ask.py "Show me E012's claims" --as E017` refused, no AI/tool |

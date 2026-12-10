# Module 3b: Code generation plan

## guard.py

- [x] Import `re` for regex pattern matching
- [x] Define the staff ID regex pattern: `[Ee]\d{3}` (E or e followed by exactly 3 digits)
- [x] In `refusal_for()`, use `re.findall()` to find all staff IDs in the message text
- [x] Compare each found ID to the asker's ID (case-insensitive with `.upper()`)
- [x] If any found ID doesn't match the asker's ID, return `{"title": "Access denied", "reason": "You can only view your own expense claims."}`
- [x] If no other employee's ID is found, return `None`

## agent.py

- [x] Import required types: `TypedDict` from typing, `StateGraph`, `END` from langgraph.graph
- [x] Import `types` from google.genai for Content and Part
- [x] Import the helpers from model_tools: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Import `time` for timing tool calls
- [x] Define `State` as a TypedDict with: `messages` (list of Content), `ai_calls` (int), `input_tokens`, `output_tokens`, `total_tokens` (all int), `steps` (list of dict), `tool_results` (list of dict)
- [x] Define `run_model(state: State) -> State` that:
  - [x] Gets tools with `await list_tools(session)` (session from closure)
  - [x] Calls `await call_model(state["messages"], tools)`
  - [x] Appends the model's `content` to `messages`
  - [x] Increments `ai_calls` by 1
  - [x] Adds the usage tokens to `input_tokens`, `output_tokens`, `total_tokens`
  - [x] Appends `ai_step(state["ai_calls"] + 1, result)` to `steps`
  - [x] Returns the updated state dict
- [x] Define `run_tools(state: State) -> State` that:
  - [x] Gets the last message from `state["messages"]` (the model's message with tool calls)
  - [x] For each `tool_call` in that message's parts:
    - [x] Records the start time
    - [x] Tries to call `await call_tool(session, tool_call.name, dict(tool_call.args), asker_id)`
    - [x] Catches any exception and stores it as the result
    - [x] Calculates seconds elapsed
    - [x] Appends `{"name": tool_call.name, "data": result}` to `tool_results` (if not an exception)
    - [x] Appends `tool_step(tool_call.name, result, seconds)` to `steps` (calling the imported helper)
    - [x] Collects `(tool_call, result)` for tool_reply
  - [x] Appends `tool_reply(calls_and_results)` to `messages` (calling the imported helper)
  - [x] Returns the updated state dict
- [x] Define the routing function `should_continue(state: State) -> str` that:
  - [x] Gets the last message from `state["messages"]`
  - [x] Checks if any part has a `function_call`
  - [x] Returns `"tools"` if there are tool calls AND `state["ai_calls"] < MAX_AI_CALLS`
  - [x] Otherwise returns `END`
- [x] In `answer()`:
  - [x] Create the initial state with the user's message: `messages=[types.Content(role="user", parts=[types.Part(text=text)])]`, all counters at 0, empty lists for steps and tool_results
  - [x] Create a `StateGraph(State)`
  - [x] Add node `"model"` with `run_model`
  - [x] Add node `"tools"` with `run_tools`
  - [x] Set entry point to `"model"`
  - [x] Add conditional edge from `"model"` using `should_continue`
  - [x] Add edge from `"tools"` back to `"model"`
  - [x] Compile the graph
  - [x] Invoke the graph with the initial state
  - [x] Extract reply: find the last message where `role == "model"`, get its text (or "" if none)
  - [x] Return dict with `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`

## Verification steps

- [x] Run `uv run pytest tests/test_module3b.py` and confirm all 8 tests pass
- [ ] Run `uv run ask.py "What is my meal limit?" --as E012` and confirm it cites FIN-001
- [ ] Run `uv run ask.py "What is the status of my last claim?" --as E017` and confirm it mentions EXP-0033 only
- [ ] Run `uv run ask.py "Show me E012's claims" --as E017` and confirm it's refused with no AI/tool calls in steps
- [ ] Run `uv run check.py` and confirm all checks pass

## Code implementation completed

All code has been implemented and basic verification passed:
- guard.py: refusal_for() correctly identifies and refuses messages with other employee IDs
- agent.py: LangGraph StateGraph with run_model and run_tools nodes, routing edge, 4-call limit

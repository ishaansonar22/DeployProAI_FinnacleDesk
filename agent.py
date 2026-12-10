"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """The agent's state: conversation history, tracking counters, and results."""
    messages: list[types.Content]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    steps: list[dict]
    tool_results: list[dict]


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get the available tools once at the start
    tools = await list_tools(session)
    
    async def run_model(state: State) -> State:
        """Call the model and update state with the result."""
        result = await call_model(state["messages"], tools)
        
        # Append the model's content to the conversation
        state["messages"].append(result["content"])
        
        # Update counters
        state["ai_calls"] += 1
        state["input_tokens"] += result["usage_metadata"]["input_tokens"]
        state["output_tokens"] += result["usage_metadata"]["output_tokens"]
        state["total_tokens"] += result["usage_metadata"]["total_tokens"]
        
        # Add the AI step
        state["steps"].append(ai_step(state["ai_calls"], result))
        
        return state
    
    async def run_tools(state: State) -> State:
        """Call the tools the model requested and update state with results."""
        # Get the last message (the model's message with tool calls)
        last_message = state["messages"][-1]
        
        # Collect tool calls and their results
        calls_and_results = []
        
        for part in last_message.parts:
            if part.function_call:
                tool_call = part.function_call
                start = time.time()
                
                # Try to call the tool, catching any errors
                try:
                    result = await call_tool(session, tool_call.name, dict(tool_call.args), asker_id)
                    # Store the tool result for handler.py to extract citations
                    if not isinstance(result, Exception):
                        state["tool_results"].append({"name": tool_call.name, "data": result})
                except Exception as e:
                    result = e
                
                seconds = time.time() - start
                
                # Add the tool step (using the imported helper)
                state["steps"].append(tool_step(tool_call.name, result, seconds))
                
                # Collect for tool_reply
                calls_and_results.append((tool_call, result))
        
        # Append the tool results to the conversation (using the imported helper)
        state["messages"].append(tool_reply(calls_and_results))
        
        return state
    
    def should_continue(state: State) -> str:
        """Decide whether to call tools or end: the routing edge's decision function."""
        # Get the last message
        last_message = state["messages"][-1]
        
        # Check if the model asked for any tools
        has_tool_calls = any(part.function_call for part in last_message.parts)
        
        # Go to tools if the model asked AND we haven't hit the limit
        if has_tool_calls and state["ai_calls"] < MAX_AI_CALLS:
            return "tools"
        else:
            return END
    
    # Build the graph
    workflow = StateGraph(State)
    
    # Add nodes
    workflow.add_node("model", run_model)
    workflow.add_node("tools", run_tools)
    
    # Set entry point
    workflow.set_entry_point("model")
    
    # Add edges
    workflow.add_conditional_edges("model", should_continue)
    workflow.add_edge("tools", "model")
    
    # Compile and run
    app = workflow.compile()
    
    # Initial state
    initial_state: State = {
        "messages": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "steps": [],
        "tool_results": [],
    }
    
    # Invoke the graph
    final_state = await app.ainvoke(initial_state)
    
    # Extract the reply from the last model message
    reply = ""
    for message in reversed(final_state["messages"]):
        if message.role == "model":
            reply = "".join(part.text for part in message.parts if part.text and not part.thought).strip()
            break
    
    # Return the result
    return {
        "reply": reply,
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }

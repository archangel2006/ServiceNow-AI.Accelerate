# Session 4.3 — Full tool invoke cycle with Claude

One-line description of this exercise.

## Objective
Demonstrate a complete tool-calling loop where Claude decides when to call tools and the code executes those tools.

## Concepts

### Tool invocation loop
- Definition: Repeatedly send model messages until it finishes without a tool request.
- Purpose: Let the model decide when to use tools and provide tool results back to it.
- Why it is used here: `full_invoke_cycle.py` shows the full request/response/load cycle.
- Common use cases: agent frameworks, multi-step tool use, and model-driven workflows.

### Tool result serialization
- Definition: Converting Python function results into structured JSON for the model.
- Purpose: Keep tool outputs machine-readable for the next model turn.
- Why it is used here: The response loop appends JSON tool results back to Claude.
- Common use cases: function calling, tool orchestration, and agent state tracking.

## Workflow
1. Import tool metadata and function registry.
2. Send a user question to Claude.
3. If the model requests a tool, execute the matching Python function.
4. Return the tool result to the model as JSON.
5. Repeat until Claude completes the answer.
6. Save the final output to `output.txt`.

## Files
- `full_invoke_cycle.py`: Implements the complete model-tool interaction loop.
- `output.txt`: Saved responses from the full invoke cycle.

## Setup
- Required libraries: `anthropic`.
- Required module path: access to `02_load_data_define_tools` for tool definitions.
- Required API: Anthropic Claude credentials.

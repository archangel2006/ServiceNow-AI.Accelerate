# Session 4.4 — Custom tool integration

One-line description of this exercise.

## Objective
Demonstrate adding a custom function to the tool registry and using it in a Claude tool-calling workflow.

## Concepts

### Custom tool definition
- Definition: Extending the model’s toolset with a new Python function.
- Purpose: Enable model-driven actions beyond built-in tools.
- Why it is used here: `custom_tool.py` adds a `cancel_leave_request` tool for leave management.
- Common use cases: custom actions, task automation, and application-specific APIs.

### Tool schema extension
- Definition: Adding a JSON schema entry for a new tool.
- Purpose: Let the model know how to call the new function.
- Why it is used here: The script appends the cancel tool schema to the existing tool list.
- Common use cases: dynamic tool registration, agent extensibility, and function calling.

## Workflow
1. Import shared tool metadata and function registry.
2. Define a custom cancellation function.
3. Add the tool schema and register the new function.
4. Run the invoke loop with Claude.
5. Save the answer to `output.txt`.

## Files
- `custom_tool.py`: Adds and tests the `cancel_leave_request` tool in Claude’s invocation flow.
- `output.txt`: Saved model response for the custom tool query.

## Setup
- Required libraries: `anthropic`.
- Required module path: access to `02_load_data_define_tools` for shared data.
- Required API: Anthropic Claude credentials.

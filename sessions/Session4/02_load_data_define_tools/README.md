# Session 4.2 — Tool definitions and data loading

One-line description of this exercise.

## Objective
Demonstrate loading structured JSON data and defining tool schemas for use by a Claude function-calling workflow.

## Concepts

### Tool schema
- Definition: A JSON schema that describes how a model can call a function.
- Purpose: Expose structured tool inputs to the language model.
- Why it is used here: `define_tools.py` defines PTO balance and leave request tools for Claude.
- Common use cases: function calling, agents, and model-driven action execution.

### JSON data loading
- Definition: Reading structured data from JSON files into Python objects.
- Purpose: Provide static employee, balance, and request data for tool execution.
- Why it is used here: `load_data.py` loads the data used by tool functions.
- Common use cases: test data, mock APIs, and offline tool backends.

## Workflow
1. Load `employees.json`, `balances.json`, and `requests.json`.
2. Parse JSON into dictionaries and lists.
3. Define tool schemas for `get_pto_balance` and `list_leave_requests`.
4. Map tool names to Python functions.
5. Export the tool registry for downstream use.

## Files
- `define_tools.py`: Defines tool metadata and registers tool functions.
- `load_data.py`: Loads employee, balance, and leave request data from JSON.
- `employees.json`: Employee records used by tool functions.
- `balances.json`: Leave balances keyed by employee and leave type.
- `requests.json`: Leave request records used for filtering.

## Setup
- Required libraries: `python-dotenv` if environment config is used.
- Required files: `employees.json`, `balances.json`, `requests.json`.
- Required data: local JSON files in the same folder.

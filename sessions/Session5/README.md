# Session 5 — Agentic workflow and tool use

One-line description of this exercise.

## Objective
Demonstrate a simple agent-style workflow where a model reasons about a task, chooses relevant tools, and produces a final answer.

## Concepts

### Agentic workflow
- Definition: A loop where the model plans, acts, and observes results before responding.
- Purpose: Break complex tasks into smaller steps and use tools when needed.
- Why it is used here: The example simulates a ReAct-style flow with tool selection and result handling.
- Common use cases: assistants, task automation, and multi-step reasoning.

### Tool use
- Definition: Giving the model access to callable functions or APIs.
- Purpose: Let the model retrieve data or perform actions instead of relying only on its internal knowledge.
- Why it is used here: The script defines simple tools such as weather lookup and calculation.
- Common use cases: calculators, search, APIs, and workflow automation.

## Workflow
1. Define the task and available tools.
2. Build a prompt that instructs the agent to reason and call tools when needed.
3. Execute the workflow and collect tool results.
4. Produce a final answer and save it to an output file.

## Files
- `agentic_workflow.py`: A starter script for a simple tool-using agent workflow.
- `output.txt`: Saved output from the example run.

## Setup
- Required libraries: `anthropic` and `python-dotenv` if you want real model calls.
- Required API: Anthropic API key if you enable live model execution.
- Optional: Set `ANTHROPIC_API_KEY` in your environment.

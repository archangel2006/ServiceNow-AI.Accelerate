# Session 2 — Basic Claude prompt testing

One-line description of this exercise.

## Objective
Show how to use Anthropic Claude for simple user prompts and inspect generated responses.

## Concepts

### Anthropic Claude
- Definition: A conversational model API from Anthropic.
- Purpose: Generate natural language responses from a text prompt.
- Why it is used here: `clause_test.py` uses Claude to answer a short explanation prompt.
- Common use cases: chatbots, explanation generation, and prompt experimentation.

### Prompt design
- Definition: Crafting the input text sent to a language model.
- Purpose: Control the model’s style and response content.
- Why it is used here: The file demonstrates a simple instructional prompt for Claude.
- Common use cases: conversational tasks, task instructions, and model behavior tuning.

## Workflow
1. Load environment variables.
2. Initialize the Anthropic client.
3. Create a prompt message.
4. Send the prompt to the Claude model.
5. Print the resulting response.

## Files
- `clause_test.py`: Anthropic prompt example that sends a user query to Claude.
- `Session_2 Workbook AI_Landscape.html`: Workbook content and exercise notes.

## Setup
- Required libraries: `anthropic`, `python-dotenv`.
- Required API: Anthropic Claude credentials.
- Required configuration: `.env` with Anthropic API key values.

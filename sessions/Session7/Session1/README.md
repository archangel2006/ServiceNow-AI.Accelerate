# Session 1 — Agent setup with Azure OpenAI and Anthropic

One-line description of this exercise.

## Objective
Demonstrate how to initialize language model clients, load environment credentials, and execute simple chat completions with Azure OpenAI and Anthropic.

## Concepts

### Azure OpenAI client
- Definition: A Python client for sending requests to Azure-hosted OpenAI models.
- Purpose: Authenticate and route chat completion requests through Azure endpoints.
- Why it is used here: `hello_agent.py` shows how to configure the client from `.env` values.
- Common use cases: model inference, chat-based agents, and API-backed prompt execution.

### Anthropic client
- Definition: A Python client for Anthropic Claude model APIs.
- Purpose: Submit prompts and receive generated responses from Claude.
- Why it is used here: `system_persona.py` uses Anthropic to test a persona-style user prompt.
- Common use cases: conversational agents, summarization, and question answering.

### Environment configuration
- Definition: Using `.env` and `dotenv` to load API keys and endpoints.
- Purpose: Keep secrets separate from code and reuse settings across scripts.
- Why it is used here: Both example scripts read API credentials from environment variables.
- Common use cases: local development, secure API access, and configuration management.

## Workflow
1. Load environment variables from `.env`.
2. Initialize the chosen model client (`AzureOpenAI` or `Anthropic`).
3. Build a chat request with system/user prompts.
4. Send the request to the model.
5. Print the generated response.

## Files
- `hello_agent.py`: Azure OpenAI example that sends a chat completion request.
- `system_persona.py`: Anthropic example that sends a persona-style user prompt.
- `Session 1 Workbook_Setup.html`: Workbook content for setup and exercise reference.

## Setup
- Required libraries: `openai` Azure OpenAI package, `anthropic`, `python-dotenv`.
- Required APIs: Azure OpenAI credentials and Anthropic API key.
- Required configuration: `.env` with `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_API_VERSION`, `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_CHAT_DEPLOYMENT`, and Anthropic environment variables if used.

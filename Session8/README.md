# Session 8 — Tools, APIs, and MCP

This session introduces simple tool calling, API-style integrations, and Model Context Protocol (MCP) for connecting tools to an agent workflow.

## Objective
Show how to expose small functions as tools, call them from a model workflow, and use MCP to connect a client to a tool server.

## Concepts

### Tool calling
- Definition: Letting a model decide when to invoke a function instead of answering directly.
- Purpose: Extend the model with deterministic capabilities like date calculations or weather lookup.
- Why it is used here: The examples show how a tool can be bound to the model and then called when needed.
- Common use cases: calculators, APIs, databases, and business logic helpers.

### HTTP-based tools
- Definition: Calling an external HTTP endpoint from a tool function.
- Purpose: Allow the model to access live or remote data through a simple wrapper.
- Why it is used here: The weather example calls a public endpoint and returns the result as a tool output.
- Common use cases: weather, stock data, and lightweight web APIs.

### MCP
- Definition: A standard way to expose tools from a separate process or service to an agent client.
- Purpose: Make tools reusable and discoverable by multiple clients.
- Why it is used here: The client connects to a server that exposes a weather tool over MCP.
- Common use cases: multi-agent systems, shared tool registries, and structured tool hosting.

## Workflow
1. Create a simple tool function for a specific task.
2. Bind that tool to a model and run a sample prompt.
3. Try the same pattern through an HTTP-based tool.
4. Run the MCP client/server example to see tool discovery and tool execution.
5. Save the results to output files in the Session8 folder.

## Files
- `Part1_Tools/tool.py`: A simple date-calculation tool example.
- `Part1_Tools/weather_http.py`: A weather tool example that calls an external HTTP endpoint.
- `Part1_Tools/setup.py`: Shared setup for the model used in the tool examples.
- `Part1_Tools/output_tool.txt`: Saved output from the tool example.
- `Part1_Tools/output_http.txt`: Saved output from the weather tool example.
- `Part2_MCP/mcp_tool.py`: The MCP server that exposes the weather tool.
- `Part2_MCP/mcp_client.py`: The MCP client that connects to the server and calls the tool.
- `Part2_MCP/output_mcp_client.txt`: Saved output from the MCP client example.
- `Part2_MCP/output_mcp_tool.txt`: Saved output from the MCP server example.

## Setup
- Required libraries: `langchain-core`, `langchain-anthropic`, `httpx`, and `mcp`.
- Required API: Anthropic API key must be set in your environment before running the model-based examples.

## How to run
From the project root:

```powershell
cd c:\Users\DELL\Desktop\ai-accelerate
.\venv\Scripts\Activate.ps1

python Session8/Part1_Tools/tool.py
python Session8/Part1_Tools/weather_http.py
python Session8/Part2_MCP/mcp_client.py
```

Note:
- `mcp_client.py` will launch `mcp_tool.py` automatically.
- You do not need to run the server file separately.

## Where you can experiment
- Use `Part1_Tools` if you want to change tool descriptions, tool logic, or test new tool ideas.
- Use `Part2_MCP` if you want to change the MCP server/client behavior, tool names, or how the client discovers tools.
- You can also create new files like `tool2.py` or `custom_tool.py` inside those folders and run them independently.

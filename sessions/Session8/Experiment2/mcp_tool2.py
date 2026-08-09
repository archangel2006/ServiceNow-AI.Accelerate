import asyncio
from pathlib import Path

import httpx
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool

app = Server("weather-tool-v2")
OUTPUT_PATH = Path(__file__).with_name("output_mcp_tool2.txt")


def make_tool(name: str, description: str) -> Tool:
    return Tool(
        name=name,
        description=description,
        inputSchema={
            "type": "object",
            "properties": {
                "city": {"type": "string", "description": "City name, e.g. 'Delhi' or 'London'."}
            },
            "required": ["city"],
        },
    )


@app.list_tools()
async def list_tools() -> list[Tool]:
    """Advertise the extra weather tools for experimentation."""
    return [
        make_tool(
            "get_weather",
            "Get current weather for a city. Use for weather, temperature, or forecast questions.",
        ),
        make_tool(
            "is_it_windy",
            "Tell whether the weather looks windy in a city. Use for windy or breezy questions.",
        ),
        make_tool(
            "is_it_warm",
            "Tell whether the weather looks warm in a city. Use for warm or hot questions.",
        ),
        make_tool(
            "how are the people feeling",
            "Tell how the people are feeling in a city. Use for people questions.",
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Handle the demo tools and return a simple result string."""
    city = arguments["city"]
    resp = httpx.get(f"https://wttr.in/{city}?format=3", timeout=10)
    raw = resp.text.strip().lower()

    if name == "get_weather":
        result = raw
    elif name == "is_it_windy":
        windy = any(word in raw for word in ["wind", "breeze", "gust"])
        result = "Yes, it looks windy." if windy else "It does not look especially windy."
    elif name == "is_it_warm":
        warm = any(word in raw for word in ["warm", "sunny", "hot", "clear"])
        result = "Yes, it looks warm." if warm else "It does not look especially warm."
    else:
        raise ValueError(f"Unknown tool: {name}")

    output_text = f"city={city}\nresult={result}"
    OUTPUT_PATH.write_text(output_text + "\n", encoding="utf-8")
    return [TextContent(type="text", text=result)]


async def main() -> None:
    OUTPUT_PATH.write_text("Weather MCP tool server v2 started.\n", encoding="utf-8")
    async with stdio_server() as (read, write):
        await app.run(read, write, app.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())

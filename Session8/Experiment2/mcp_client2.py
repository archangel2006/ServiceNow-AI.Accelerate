import asyncio
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main() -> None:
    output_path = Path(__file__).with_name("output_mcp_client2.txt")
    server_script = Path(__file__).with_name("mcp_tool2.py")

    output_lines = []
    params = StdioServerParameters(
        command=sys.executable,
        args=[str(server_script)],
    )

    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            output_lines.append("Available tools:")
            for tool in tools.tools:
                output_lines.append(f"  - {tool.name}: {tool.description[:80]}...")

            for tool_name in ["get_weather", "is_it_windy", "is_it_warm", "how are the people feeling"]:
                result = await session.call_tool(tool_name, {"city": "London"})
                output_lines.append(f"\n[{tool_name}]")
                for block in result.content:
                    output_lines.append(f"  {block.text}")

    output_text = "\n".join(output_lines)
    print(output_text)
    output_path.write_text(output_text + "\n", encoding="utf-8")
    print(f"Saved output to {output_path}")


if __name__ == "__main__":
    asyncio.run(main())

import sys
from pathlib import Path

import httpx
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool

SESSION8_DIR = Path(__file__).resolve().parent
if str(SESSION8_DIR) not in sys.path:
    sys.path.insert(0, str(SESSION8_DIR))

from Session8.Tool2.setup import model


@tool
def get_weather(city: str) -> str:
    """Get current weather for a city.

    Use this when the user asks about weather, temperature, or forecast
    for a specific location.

    Args:
        city: City name, e.g. "San Diego", "Delhi", "London".
    """
    try:
        response = httpx.get(f"https://wttr.in/{city}?format=3", timeout=10)
        response.raise_for_status()
        return response.text.strip()
    except httpx.HTTPError as e:
        return f"Error: could not reach weather service ({e})."


def main() -> None:
    model_with_tools = model.bind_tools([get_weather])

    response = model_with_tools.invoke([
        HumanMessage(content="What's the weather in San Diego right now?")
    ])

    output_lines = []
    if response.tool_calls:
        for call in response.tool_calls:
            result = get_weather.invoke(call["args"])
            output_lines.append(f"→ {call['name']}({call['args']})")
            output_lines.append(f"→ result: {result}")
    else:
        output_lines.append(str(response.content))

    output_text = "\n".join(output_lines)
    print(output_text)

    output_path = Path(__file__).with_name("output_http.txt")
    output_path.write_text(output_text + "\n", encoding="utf-8")
    print(f"Saved output to {output_path}")


if __name__ == "__main__":
    main()
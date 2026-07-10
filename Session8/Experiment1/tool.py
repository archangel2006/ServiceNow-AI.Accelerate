import sys
from datetime import date
from pathlib import Path

from langchain_core.messages import HumanMessage
from langchain_core.tools import tool

SESSION8_DIR = Path(__file__).resolve().parent
if str(SESSION8_DIR) not in sys.path:
    sys.path.insert(0, str(SESSION8_DIR))

from Session8.Tool2.setup import model


@tool
def days_between(start_date: str, end_date: str) -> str:
    """Calculate the number of days between two dates.

    Use this when the user asks how many days are between two dates —
    for example, planning leave, counting days until a deadline, or
    checking the length of a date range.

    Args:
        start_date: The earlier date in YYYY-MM-DD format, e.g. "2026-07-09".
        end_date:   The later date in YYYY-MM-DD format, e.g. "2026-07-25".
    """
    try:
        start = date.fromisoformat(start_date)
        end = date.fromisoformat(end_date)
        return f"{(end - start).days} days between {start_date} and {end_date}."
    except ValueError as e:
        return f"Error: could not parse dates ({e}). Use YYYY-MM-DD format."


def main() -> None:
    model_with_tools = model.bind_tools([days_between])

    response = model_with_tools.invoke([
        HumanMessage(content="How many days between 2026-07-09 and 2026-07-25?")
    ])

    output_lines = []
    if response.tool_calls:
        for call in response.tool_calls:
            result = days_between.invoke(call["args"])
            output_lines.append(f"→ {call['name']}({call['args']})")
            output_lines.append(f"→ result: {result}")
    else:
        output_lines.append(str(response.content))

    output_text = "\n".join(output_lines)
    print(output_text)

    output_path = Path(__file__).with_name("output_tool.txt")
    output_path.write_text(output_text + "\n", encoding="utf-8")
    print(f"Saved output to {output_path}")


if __name__ == "__main__":
    main()
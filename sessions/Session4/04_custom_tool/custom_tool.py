import anthropic
import json
import sys
from pathlib import Path

# Access previous session files
sys.path.append(
    str(Path(__file__).parent.parent / "02_load_data_define_tools")
)

from load_data import REQUESTS
from define_tools import tools, TOOL_FUNCTIONS


anthropic_client = anthropic.Anthropic()


# --- Custom Tool ---
def cancel_leave_request(request_id):
    """
    Cancel an existing leave request.
    """

    for req in REQUESTS:
        if req["request_id"] == request_id:

            req["status"] = "cancelled"

            return {
                "success": True,
                "request_id": request_id,
                "new_status": "cancelled"
            }

    return {
        "success": False,
        "error": f"Request {request_id} not found"
    }


# --- Tool Schema ---
cancel_tool_schema = {
    "name": "cancel_leave_request",
    "description": (
        "Cancel an employee leave request. "
        "Use this when the user asks to cancel, withdraw, "
        "remove, or revoke an existing leave request."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "request_id": {
                "type": "string",
                "description": "Leave request ID such as REQ-1002"
            }
        },
        "required": ["request_id"]
    }
}


# Register tool
tools.append(cancel_tool_schema)

TOOL_FUNCTIONS["cancel_leave_request"] = cancel_leave_request


# --- Full Invoke Loop ---
def ask(question):

    messages = [
        {
            "role": "user",
            "content": question
        }
    ]

    while True:

        response = anthropic_client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=1024,
            tools=tools,
            messages=messages,
        )

        if response.stop_reason != "tool_use":
            return response.content[0].text

        messages.append(
            {
                "role": "assistant",
                "content": response.content
            }
        )

        tool_results = []

        for block in response.content:

            if block.type != "tool_use":
                continue

            fn = TOOL_FUNCTIONS[block.name]

            result = fn(**block.input)

            tool_results.append(
                {
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": json.dumps(result)
                }
            )

        messages.append(
            {
                "role": "user",
                "content": tool_results
            }
        )


# --- Test ---
question = "Please cancel leave request REQ-1002"

answer = ask(question)

print(answer)


# --- Save Output ---
output_file = Path(__file__).parent / "output.txt"

with open(output_file, "w", encoding="utf-8") as f:

    f.write("=" * 50 + "\n")
    f.write("CUSTOM TOOL TEST\n")
    f.write("=" * 50 + "\n\n")

    f.write("Question:\n")
    f.write(question)
    f.write("\n\n")

    f.write("Answer:\n")
    f.write(answer)

print(f"\nResults saved to {output_file}")
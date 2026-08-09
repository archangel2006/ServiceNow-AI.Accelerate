import anthropic
import json
import sys
from pathlib import Path

# Add previous folder to Python path
sys.path.append(str(Path(__file__).parent.parent / "02_load_data_define_tools"))

from define_tools import tools, TOOL_FUNCTIONS

anthropic_client = anthropic.Anthropic()

def ask(question):
    """Multi-step invoke loop — keeps going until the model stops calling tools."""
    messages = [{"role": "user", "content": question}]

    while True:
        response = anthropic_client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=1024,
            tools=tools,
            messages=messages,
        )

        if response.stop_reason != "tool_use":
            # Model produced its final text answer
            return response.content[0].text

        # 1. Append the assistant's tool_use turn
        messages.append({"role": "assistant", "content": response.content})

        # 2. Run every tool_use block and append the results together
        tool_results = []
        for block in response.content:
            if block.type != "tool_use":
                continue
            fn = TOOL_FUNCTIONS[block.name]
            result = fn(**block.input)
            tool_results.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": json.dumps(result),   # JSON so the model sees structured fields
            })
        messages.append({"role": "user", "content": tool_results})


# --- Try it ---
q1 = "How much annual leave does E001 have left?"
q2 = "What's Ravi Kumar's leave situation? His ID is E002."
q3 = "Does E002 have any pending leave requests?"

ans1 = ask(q1)
ans2 = ask(q2)
ans3 = ask(q3)

print(ans1)
print(ans2)
print(ans3)



# SAVE OUTPUT

output_file = Path(__file__).parent / "output.txt"

with open(output_file, "w", encoding="utf-8") as f:

    f.write("=" * 50 + "\n")
    f.write("FULL INVOKE CYCLE TEST\n")
    f.write("=" * 50 + "\n\n")

    f.write(f"Question 1:\n{q1}\n\n")
    f.write(f"Answer:\n{ans1}\n\n")

    f.write("-" * 50 + "\n\n")

    f.write(f"Question 2:\n{q2}\n\n")
    f.write(f"Answer:\n{ans2}\n\n")

    f.write("-" * 50 + "\n\n")

    f.write(f"Question 3:\n{q3}\n\n")
    f.write(f"Answer:\n{ans3}\n\n")

print(f"Results saved to {output_file}")
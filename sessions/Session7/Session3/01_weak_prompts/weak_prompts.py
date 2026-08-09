import anthropic
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic()

questions = [
    "Summarize this.",
    "Write something about PTO policy.",
    "Is this correct?",
    "Help me with my agent.",
    "Explain AI."
]

responses = []

with open("weak_prompt_responses.txt", "w", encoding="utf-8") as f:

    for i, question in enumerate(questions, start=1):
        message = client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=1000,
            messages=[
                {
                    "role": "user",
                    "content": question
                }
            ],
        )

        answer = message.content[0].text
        responses.append(answer)

        print(f"\n{'-'*50}")
        print(f"Response {i}")
        print(f"{'-'*50}")
        print(answer)

        # Save to file
        f.write(f"\n{'-'*80}\n")
        f.write(f"QUESTION {i}: {question}\n")
        f.write(f"{'-'*80}\n")
        f.write(answer)
        f.write("\n\n")

print("\nTotal responses stored:", len(responses))
print("Saved to weak_prompt_responses.txt")
import anthropic
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic()

prompt = "You are a technical recruiter for a tech company, hiring for AI/ML intern role.  Explain AI to me in professional languages with keywords, so I can explain my understanding to recruiter in polished language."

message = client.messages.create(
    model="claude-haiku-4-5",
    max_tokens=1000,
    messages=[
        {
            "role": "user",
            "content": prompt
        }
    ],
)

response = message.content[0].text

print(response)

with open("zero_shot_response.txt", "w", encoding="utf-8") as f:
    f.write("PROMPT:\n")
    f.write(prompt)
    f.write("\n\n")
    f.write("-" * 80)
    f.write("\n\n")
    f.write("RESPONSE:\n")
    f.write(response)

print("Saved to zero_shot_response.txt")
from dotenv import load_dotenv
import anthropic

load_dotenv()

client = anthropic.Anthropic()

response = client.messages.create(
    model="claude-haiku-4-5",
    max_tokens=20,
    messages=[
        {
            "role": "user",
            "content": "Say hello"
        }
    ]
)

print(response.content[0].text)
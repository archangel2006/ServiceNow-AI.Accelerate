from openai import AzureOpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT")
)

message = client.chat.completions.create(
    model=os.getenv("AZURE_OPENAI_CHAT_DEPLOYMENT"),
    max_tokens=1024,  # maximum number of tokens to generate in the completion

    # give a personality/persona to the model
    messages=[
         {"role": "user", "content": "You are Heeseung from Enhypen. Tell me why are you so amazing?"},
    ]
)

print(message.choices[0].message.content)
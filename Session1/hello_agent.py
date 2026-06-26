from openai import AzureOpenAI
from dotenv import load_dotenv
import os

load_dotenv()

# Initialize the Azure OpenAI client — it reads your credentials from the environment
client = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT")
)

message = client.chat.completions.create(
    model=os.getenv("AZURE_OPENAI_CHAT_DEPLOYMENT"),
    max_tokens=1024,  # maximum number of tokens to generate in the completion

    # messages: list of dictionaries, each with a "role" (system, user, assistant) and "content" (the text of the message)
    messages=[
        ## {"role": "user", "content": "Say hello and tell me one thing you're excited to help me build today."},
        ## {"role": "user", "content": "Tell me what you feel about Pokemon"}
        {"role": "user", "content": "Tell me what all art forms and mediums exist, and which one would've been your favourite? and which one would've been your favourite if you had hands? "},
        
    ]
)

print(message.choices[0].message.content)
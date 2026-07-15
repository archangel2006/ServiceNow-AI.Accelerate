from anthropic import Anthropic
from app.config import settings

# llm: single shared client for all structured LLM calls in the agent -------
client = Anthropic(api_key=settings.anthropic_api_key)
MODEL = "claude-sonnet-4-6"


# llm: helper that forces a tool call and returns its parsed input ----------
def call_structured(system: str, user_message: str, tool_schema: dict) -> dict:
    response = client.messages.create(
        model=MODEL,
        max_tokens=300,
        system=system,
        tools=[tool_schema],
        tool_choice={"type": "tool", "name": tool_schema["name"]},
        messages=[{"role": "user", "content": user_message}],
    )
    tool_call = next(b for b in response.content if b.type == "tool_use")
    return tool_call.input
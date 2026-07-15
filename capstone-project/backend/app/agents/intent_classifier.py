from app.agents.llm_client import call_structured

INTENT_SCHEMA = {
    "name": "classify_intent",
    "description": "Classify what the user is trying to accomplish with their investment research request",
    "input_schema": {
        "type": "object",
        "properties": {
            "intent": {
                "type": "string",
                "enum": [
                    "company_deep_dive",
                    "compare_companies",
                    "metric_lookup",
                    "summarize_document",
                    "general_question",
                ],
            }
        },
        "required": ["intent"],
    },
}

# intent: LLM classifies intent via forced tool call, not keyword matching --
def classify_intent(message: str) -> str:
    result = call_structured(
        system="You classify investment research requests into a fixed set of intents.",
        user_message=message,
        tool_schema=INTENT_SCHEMA,
    )
    return result["intent"]
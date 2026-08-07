"""
Node 2: Classifies the user's request into one of the intents allowed
for their role.

The LLM chooses the intent, but role_router.py controls which intents
are available.
"""

from app.agents.llm_client import call_structured
from app.agents.role_router import (
    get_allowed_intents,
    INTENT_DESCRIPTIONS,
)
from app.agents.state import AgentState


def classify_intent(state: AgentState) -> AgentState:
    allowed = get_allowed_intents(state["role"])

    intent_help = "\n".join(
        f"{intent}: {INTENT_DESCRIPTIONS[intent]}"
        for intent in allowed
    )

    schema = {
        "name": "classify_intent",
        "description": "Classify what the user is trying to accomplish",
        "input_schema": {
            "type": "object",
            "properties": {
                "intent": {
                    "type": "string",
                    "enum": allowed,
                }
            },
            "required": ["intent"],
        },
    }

    result = call_structured(
        system=(
            "You classify investment research requests.\n"
            f"The user's role is '{state['role']}'.\n"
            f"Available intents:\n{intent_help}\n"
            "Choose exactly one."
        ),
        user_message=state["message"],
        tool_schema=schema,
    )

    state["intent"] = result["intent"]

    state["trace_steps"] = state.get("trace_steps", []) + [
        f"Classified intent: {result['intent']}"
    ]

    return state
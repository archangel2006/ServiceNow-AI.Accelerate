"""
Node 1: Determines valid intents based on the user's role.

No LLM call — role comes from the authenticated frontend session.
"""

ANALYST_INTENTS = [
    "analyze_company",
    "compare_companies",
    "metric_lookup",
    "generate_memo",
    "out_of_scope",
]


MANAGER_INTENTS = [
    "review_pending_memo",
    "ask_followup",
    "approve_reject",
    "out_of_scope",
]


INTENT_DESCRIPTIONS = {
    "analyze_company": "Analyze company performance, risks, strategy, and outlook",
    "compare_companies": "Compare multiple companies using financial metrics",
    "metric_lookup": "Retrieve specific financial metrics or ratios",
    "generate_memo": "Create an investment memo or investment case",
    "review_pending_memo": "Review an analyst-submitted investment memo",
    "ask_followup": "Ask questions about an existing memo or analysis",
    "approve_reject": "Approve or reject an investment decision",
    "out_of_scope": "Request is unrelated to supported investment research workflows",
}



def get_allowed_intents(role: str) -> list[str]:
    if role == "analyst":
        return ANALYST_INTENTS

    if role == "manager":
        return MANAGER_INTENTS

    raise ValueError(f"Unknown role: {role}")


def role_router_node(state: dict) -> dict:
    state["trace_steps"] = state.get("trace_steps", []) + [
        f"Routing as {state['role']}"
    ]
    return state
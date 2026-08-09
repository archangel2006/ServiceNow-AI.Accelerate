"""
Node 3: Extracts companies from the user message and resolves them
into canonical ticker symbols.
"""

from app.agents.llm_client import call_structured
from app.agents.state import AgentState
from app.core.ticker_resolver import resolve_ticker, resolve_tickers


ENTITY_SCHEMA = {
    "name": "extract_entities",
    "description": "Extract company names or stock tickers mentioned in the request",
    "input_schema": {
        "type": "object",
        "properties": {
            "companies": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Company names or tickers mentioned by the user",
            }
        },
        "required": ["companies"],
    },
}


def extract_entities(message: str) -> tuple[list[str], list[str], list[str]]:

    result = call_structured(
        system=(
            "Extract ALL companies, stock tickers, and organizations mentioned "
            "in this investment research request. "
            "If multiple companies are compared, return every company mentioned. "
            "Do not select only the main company. "
            "Return company names or tickers exactly as written by the user."
        ),
        user_message=message,
        tool_schema=ENTITY_SCHEMA,
    )

    companies = result.get("companies", [])
    tickers, unavailable = resolve_tickers(companies)

    return companies, tickers, unavailable


def extract_entities_node(state: AgentState) -> AgentState:
    companies, tickers, unavailable = extract_entities(state["message"])
    
    state["tickers"] = tickers
    state["unavailable_companies"] = unavailable

    state["company_entities"] = [   
        {"name": company, "ticker": resolve_ticker(company)}
        for company in companies
    ]

    state["trace_steps"] = state.get("trace_steps", []) + [
        f"Resolved tickers: {', '.join(tickers) if tickers else 'none'}",
        f"Unavailable companies: {', '.join(unavailable) if unavailable else 'none'}"
    ]

    return state
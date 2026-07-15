from app.agents.llm_client import call_structured

ENTITY_SCHEMA = {
    "name": "extract_entities",
    "description": "Extract stock tickers for the companies mentioned or implied in the request",
    "input_schema": {
        "type": "object",
        "properties": {
            "tickers": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Uppercase stock tickers, e.g. NVDA, AMD, TSLA",
            }
        },
        "required": ["tickers"],
    },
}

# entities: LLM pulls tickers/companies out of free text --------------------
# without this, the orchestrator has no idea what the user actually asked about
def extract_tickers(message: str, default: list[str] | None = None) -> list[str]:
    result = call_structured(
        system="You extract stock tickers from investment research requests. If a company is named but not a ticker, resolve it to its ticker.",
        user_message=message,
        tool_schema=ENTITY_SCHEMA,
    )
    tickers = result.get("tickers", [])
    return tickers if tickers else (default or [])
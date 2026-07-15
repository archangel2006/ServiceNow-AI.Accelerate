from app.agents.llm_client import call_structured

MEMO_SCHEMA = {
    "name": "draft_memo_content",
    "description": "Synthesize gathered research into an investment memo",
    "input_schema": {
        "type": "object",
        "properties": {
            "thesis": {"type": "string", "description": "e.g. 'Long-Term Buy', 'Hold', 'Avoid'"},
            "confidence": {"type": "number", "description": "0-100"},
            "summary": {"type": "string"},
            "risks": {"type": "array", "items": {"type": "string"}},
        },
        "required": ["thesis", "confidence", "summary", "risks"],
    },
}

# synth: turns raw tool outputs (docs, market data, ratios, comparison) ------
# into the actual memo content — this step didn't exist before
def synthesize_memo(ticker: str, docs: list, market: dict, ratios: dict, comparison: dict) -> dict:
    context = (
        f"Ticker: {ticker}\n"
        f"Retrieved filings/transcripts: {docs}\n"
        f"Market data: {market}\n"
        f"Ratios: {ratios}\n"
        f"Peer comparison: {comparison}\n"
    )
    return call_structured(
        system="You are an investment analyst. Write a grounded, evidence-based memo from the research provided. Do not invent facts not present in the context.",
        user_message=context,
        tool_schema=MEMO_SCHEMA,
    )
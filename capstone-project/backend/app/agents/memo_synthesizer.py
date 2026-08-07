"""
The actual memo-generation prompt. Assembles RAG grounding + live market data +
ratios + session chat history into the strict schema the frontend MemoCard expects.
"""
from app.agents.llm_client import call_structured

MEMO_SCHEMA = {
    "name": "draft_investment_memo",
    "description": "Produce a structured investment memo from the provided evidence",
    "input_schema": {
        "type": "object",
        "properties": {
            "thesis": {"type": "string", "description": "e.g. 'Long-Term Buy', 'Hold', 'Avoid'"},
            "confidence": {"type": "integer", "description": "0-100"},
            "summary": {"type": "string", "description": "2-4 sentence executive summary"},
            "financials": {
                "type": "array",
                "items": {"type": "object", "properties": {
                    "label": {"type": "string"}, "value": {"type": "string"}}, "required": ["label", "value"]},
            },
            "risks": {"type": "array", "items": {"type": "string"}},
            "citations": {"type": "array", "items": {"type": "string"}},
        },
        "required": ["thesis", "confidence", "summary", "financials", "risks", "citations"],
    },
}


def synthesize_memo(ticker: str, company: str, grounding: list[dict], market_data: dict,
                     ratios: dict, chat_history: list[dict]) -> dict:
    grounding_text = "\n\n".join(f"[{g['citation']}]\n{g['text']}" for g in grounding)
    history_text = "\n".join(f"{m['role']}: {m['text']}" for m in chat_history) if chat_history else "(none)"

    user_message = f"""Company: {company} ({ticker})

RETRIEVED FILING EXCERPTS:
{grounding_text}

LIVE MARKET DATA:
{market_data}

CALCULATED RATIOS:
{ratios}

CONVERSATION HISTORY (reflect any specific angle the analyst has been probing):
{history_text}

Draft the investment memo now. Every claim in the summary and risks must be
traceable to the excerpts or data above — do not introduce unsourced facts.
Citations must reference the bracketed source labels shown above."""

    return call_structured(
        system="You are an equity research assistant drafting a grounded investment "
               "memo for an investment committee. Never state a fact that isn't "
               "supported by the provided filing excerpts or market data.",
        user_message=user_message,
        tool_schema=MEMO_SCHEMA,
    )
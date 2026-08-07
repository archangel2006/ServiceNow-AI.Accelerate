"""
Tool: generate_investment_memo(), check_memo()
Synthesis tool — combines rag_tool + market_tool + ratios_tool + chat history,
then persists via case_tool.
"""
import uuid
from app.agents.memo_synthesizer import synthesize_memo
from app.agents.llm_client import call_structured
from app.agents.tools.rag_tool import search_docs
from app.agents.tools.market_tool import fetch_market_data
from app.agents.tools.ratios_tool import calculate_financial_ratios
from app.agents.tools.case_tool import create_case

SUFFICIENCY_SCHEMA = {
    "name": "grade_sufficiency",
    "description": "Decide if an existing memo already contains enough information to answer a follow-up question",
    "input_schema": {
        "type": "object",
        "properties": {"sufficient": {"type": "boolean"}, "reason": {"type": "string"}},
        "required": ["sufficient", "reason"],
    },
}


def generate_investment_memo(ticker: str, company: str, chat_history: list[dict], author: str) -> dict:
    grounding = search_docs(f"{company} business overview risks strategy outlook", company=ticker, k=6)
    market = fetch_market_data([ticker])[ticker.upper()]
    ratios = calculate_financial_ratios(ticker)

    content = synthesize_memo(ticker, company, grounding, market, ratios, chat_history)

    case = {
        "id": str(uuid.uuid4()), "ticker": ticker, "company": company,
        "thesis": content["thesis"], "confidence": content["confidence"],
        "summary": content["summary"], "financials": content["financials"],
        "risks": content["risks"], "citations": content["citations"],
        "status": "Draft", "author": author, "decision": None,
    }
    return create_case(case)


def check_memo(memo_summary: str, question: str) -> bool:
    """Memory-check-before-tool-call: does the memo already answer this follow-up?"""
    context = f"Memo summary: {memo_summary}\n\nFollow-up question: {question}"
    result = call_structured(
        system="You decide whether an existing investment memo already contains enough "
               "information to answer a follow-up question, without pulling new market "
               "data or filings.",
        user_message=context,
        tool_schema=SUFFICIENCY_SCHEMA,
    )
    return result["sufficient"]
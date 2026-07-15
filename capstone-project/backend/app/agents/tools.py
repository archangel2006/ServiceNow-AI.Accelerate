import yfinance as yf
import uuid
from app.agents.tools.market_tool import fetch_market_data
from app.agents.tools.ratios_tool import calculate_financial_ratios
from app.rag.vector_store import get_vector_store
from app.db.crud import create_memo
from app.models.db_models import Memo

import uuid
from app.db.crud import create_memo
from app.models.db_models import Memo
from app.agents.llm_client import call_structured
from app.agents.memo_synthesizer import synthesize_memo



# tool: fetch live market data for one or more tickers ---------------------
def fetch_market_data(tickers: list[str]) -> dict:
    result = {}
    for t in tickers:
        info = yf.Ticker(t).fast_info
        result[t] = {
            "price": info.get("lastPrice"),
            "market_cap": info.get("marketCap"),
            "volume": info.get("lastVolume"),
        }
    return result


# tool: calculate core valuation and profitability ratios ------------------
def calculate_financial_ratios(ticker: str) -> dict:
    info = yf.Ticker(ticker).info
    return {
        "pe_ratio": info.get("trailingPE"),
        "eps": info.get("trailingEps"),
        "roe": info.get("returnOnEquity"),
        "debt_to_equity": info.get("debtToEquity"),
        "revenue_growth": info.get("revenueGrowth"),
        "gross_margin": info.get("grossMargins"),
    }


# tool: compare multiple companies on the same set of metrics --------------
def compare_companies(tickers: list[str]) -> dict:
    market = fetch_market_data(tickers)
    ratios = {t: calculate_financial_ratios(t) for t in tickers}
    return {
        "tickers": tickers,
        "market": market,
        "ratios": ratios,
    }


# tool: retrieve grounding passages from filings / transcripts -------------
def search_docs(query: str, k: int = 4) -> list[dict]:
    store = get_vector_store()
    results = store.similarity_search_with_score(query, k=k)
    return [
        {"text": doc.page_content, "source": doc.metadata.get("source"), "score": score}
        for doc, score in results
    ]


SUFFICIENCY_SCHEMA = {
    "name": "grade_sufficiency",
    "description": "Decide if an existing memo already contains enough information to answer a follow-up question",
    "input_schema": {
        "type": "object",
        "properties": {
            "sufficient": {"type": "boolean"},
            "reason": {"type": "string"},
        },
        "required": ["sufficient", "reason"],
    },
}


# tool: persist a synthesized memo (content comes from memo_synthesizer) ----
def draft_memo(db, ticker: str, company: str, content: dict, author_id: str) -> Memo:
    memo = Memo(
        id=str(uuid.uuid4()),
        ticker=ticker,
        company=company,
        thesis=content["thesis"],
        confidence=content["confidence"],
        summary=content["summary"],
        status="Draft",
        author_id=author_id,
    )
    return create_memo(db, memo)


# tool: LLM judges sufficiency instead of a keyword-overlap heuristic -------
def check_memo(memo: Memo, question: str) -> bool:
    context = f"Memo summary: {memo.summary}\n\nFollow-up question: {question}"
    result = call_structured(
        system="You decide whether an existing investment memo already contains enough information to answer a follow-up question, without pulling new market data or filings.",
        user_message=context,
        tool_schema=SUFFICIENCY_SCHEMA,
    )
    return result["sufficient"]
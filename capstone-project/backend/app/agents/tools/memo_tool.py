import uuid
from app.db.crud import create_memo
from app.models.db_models import Memo
from app.agents.llm_client import call_structured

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

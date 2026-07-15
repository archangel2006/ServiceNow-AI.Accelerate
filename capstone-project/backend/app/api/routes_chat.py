from fastapi import APIRouter, Depends
from app.models.schemas import ChatRequest, ChatResponse
from app.agents.orchestrator import run_agent, run_memo_aware_agent
from app.dependencies import get_current_user, get_db
from app.db.crud import log_message

router = APIRouter()

# route: analyst research chat, or manager general research (full agent) -----
@router.post("/research", response_model=ChatResponse)
def chat_research(payload: ChatRequest, user=Depends(get_current_user)):
    state = run_agent(payload.message)
    return ChatResponse(trace=state["trace"], answer=str(state["result"]), memo_id=state.get("memo_id"))


# route: manager follow-up on a specific memo (memo-aware, tool-gated) --------
@router.post("/memo/{memo_id}/ask", response_model=ChatResponse)
def chat_on_memo(memo_id: str, payload: ChatRequest, user=Depends(get_current_user), db=Depends(get_db)):
    memo = db.query.__self__  # fetch memo by id in real implementation
    state = run_memo_aware_agent(memo, payload.message)
    return ChatResponse(trace=state["trace"], answer=str(state["result"]), memo_id=memo_id)
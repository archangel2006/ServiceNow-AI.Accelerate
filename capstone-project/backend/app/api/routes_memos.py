from fastapi import APIRouter, Depends
from app.models.schemas import DecisionRequest
from app.dependencies import get_current_user, require_role, get_db
from app.db.crud import get_review_queue
from app.services.memo_service import decide_memo

router = APIRouter()

# route: manager's review queue (pending + decided memos) ---------------------
@router.get("/queue")
def review_queue(user=Depends(require_role("manager")), db=Depends(get_db)):
    return get_review_queue(db)


# route: manager records approve / reject / request-revision ------------------
@router.post("/{memo_id}/decision")
def submit_decision(memo_id: str, payload: DecisionRequest, user=Depends(require_role("manager")), db=Depends(get_db)):
    return decide_memo(db, memo_id, user["role"], payload.decision)
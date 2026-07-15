from sqlalchemy.orm import Session
from app.db.crud import update_memo_decision
from app.core.rbac import can

# service: analyst submits a drafted memo for manager review -----------------
def submit_memo(db: Session, memo_id: str, role: str):
    if not can(role, "submit_memo"):
        raise PermissionError("Only analysts can submit memos for review")
    memo = db.query.__self__  # placeholder for actual query in real impl
    # memo.status = "Pending Review"; db.commit()


# service: manager records a decision on a memo -------------------------------
def decide_memo(db: Session, memo_id: str, role: str, decision: str):
    if not can(role, "approve_memo") and not can(role, "reject_memo"):
        raise PermissionError("Only managers can decide on memos")
    return update_memo_decision(db, memo_id, decision)
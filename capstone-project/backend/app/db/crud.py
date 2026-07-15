from sqlalchemy.orm import Session
from app.models.db_models import Memo, ChatMessage

# crud: fetch every memo assigned to the manager's review queue -----------
def get_review_queue(db: Session):
    return db.query(Memo).filter(Memo.status.in_(["Pending Review", "Decided"])).all()


# crud: persist a newly drafted memo ---------------------------------------
def create_memo(db: Session, memo: Memo):
    db.add(memo)
    db.commit()
    db.refresh(memo)
    return memo


# crud: update a memo's status once a manager decides ----------------------
def update_memo_decision(db: Session, memo_id: str, decision: str):
    memo = db.query(Memo).filter(Memo.id == memo_id).first()
    memo.status = "Decided"
    memo.decision = decision
    db.commit()
    return memo


# crud: log one turn of a chat exchange -------------------------------------
def log_message(db: Session, msg: ChatMessage):
    db.add(msg)
    db.commit()
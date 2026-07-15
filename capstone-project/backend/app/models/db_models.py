from sqlalchemy import Column, String, Float, Text, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base
import datetime

Base = declarative_base()

# db_model: application user (analyst or manager) -------------------------
class User(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True)
    name = Column(String)
    email = Column(String, unique=True)
    hashed_password = Column(String)
    role = Column(String)  # "analyst" | "manager"


# db_model: an investment memo produced by the agent ----------------------
class Memo(Base):
    __tablename__ = "memos"
    id = Column(String, primary_key=True)
    ticker = Column(String)
    company = Column(String)
    thesis = Column(String)
    confidence = Column(Float)
    summary = Column(Text)
    status = Column(String, default="Draft")  # Draft | Pending Review | Decided
    decision = Column(String, nullable=True)   # Approved | Rejected | Revisions Requested
    author_id = Column(String, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


# db_model: chat message log, tied to a memo or a free research session ---
class ChatMessage(Base):
    __tablename__ = "chat_messages"
    id = Column(String, primary_key=True)
    session_id = Column(String)
    memo_id = Column(String, ForeignKey("memos.id"), nullable=True)
    role = Column(String)  # "user" | "agent"
    content = Column(Text)
    tool_trace = Column(Text, nullable=True)  # JSON-encoded list of tool calls
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
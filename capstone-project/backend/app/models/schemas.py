from pydantic import BaseModel
from typing import Optional, List

# schema: request body for a chat / research question ---------------------
class ChatRequest(BaseModel):
    session_id: str
    message: str
    memo_id: Optional[str] = None  # set when following up on an existing memo


# schema: a single step in the agent's tool-call trace ---------------------
class TraceStep(BaseModel):
    tool: str
    input: dict
    output: Optional[dict] = None


# schema: full agent response returned to the frontend ---------------------
class ChatResponse(BaseModel):
    trace: List[TraceStep]
    answer: str
    memo_id: Optional[str] = None
    citations: List[str] = []


# schema: manager decision payload -----------------------------------------
class DecisionRequest(BaseModel):
    decision: str  # Approved | Rejected | Revisions Requested
    note: Optional[str] = None
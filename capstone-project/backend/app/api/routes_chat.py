from fastapi import APIRouter

from app.models.schemas import ChatRequest, ChatResponse
from app.agents.graph import app_graph

router = APIRouter()


@router.post("/research", response_model=ChatResponse)
def chat_research(payload: ChatRequest):
    state = {
        "role": "analyst",
        "message": payload.message,
        "session_history": [],
        "case_id": payload.session_id,
        "author": "frontend",
    }

    result = app_graph.invoke(state)

    final_output = result.get("final_output", {})
    final_data = final_output.get("data", {})

    trace = []  
    for step in result.get("trace_steps", []):
        if isinstance(step, str):
            trace.append({
                "tool": "pipeline",
                "input": {},
                "output": {"message": step},
            })
        else:
            trace.append(step)

    return ChatResponse(
        trace=result.get("trace", []),
        answer=final_data.get("body", ""),
        citations=final_data.get("citations", []),
        memo_id=result.get("case_id"),
    )

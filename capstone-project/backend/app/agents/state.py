"""
Shared state passed between LangGraph nodes.

Nodes read required fields and write their own outputs.
LangGraph manages state flow between nodes.
"""

from typing import Optional, TypedDict


class AgentState(TypedDict):
    # Input
    role: str
    message: str
    session_history: list[dict]
    case_id: Optional[str]
    author: Optional[str]

    # Intent + entities
    intent: Optional[str]
    tickers: list[str]
    unavailable_companies: list[str]

    # Memory
    memory_hit: bool
    memory_answer: Optional[str]

    # Tool execution
    tool_results: dict

    # Final response
    final_output: Optional[dict]
    trace_steps: list[str]
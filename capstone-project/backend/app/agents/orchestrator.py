from langgraph.graph import StateGraph, END
from typing import TypedDict, Optional
from app.agents.intent_classifier import classify_intent
from app.agents.entity_extractor import extract_tickers
from app.agents.memo_synthesizer import synthesize_memo

from app.agents.tools.market_tool import fetch_market_data
from app.agents.tools.ratios_tool import calculate_financial_ratios
from app.agents.tools.comparison_tool import compare_companies
from app.agents.tools.rag_tool import search_docs
from app.agents.tools.memo_tool import check_memo

class AgentState(TypedDict):
    message: str
    intent: Optional[str]
    tickers: list
    trace: list
    result: Optional[dict]
    memo_content: Optional[dict]


# node: classify intent -------------------------------------------------------
def node_classify(state: AgentState) -> AgentState:
    intent = classify_intent(state["message"])
    state["intent"] = intent
    state["trace"].append({"tool": "classify_intent", "output": intent})
    return state


# node: extract which companies the user is actually asking about -------------
# this was missing before — the agent was blind to the actual request
def node_extract_entities(state: AgentState) -> AgentState:
    tickers = extract_tickers(state["message"], default=["NVDA"])
    state["tickers"] = tickers
    state["trace"].append({"tool": "extract_tickers", "output": tickers})
    return state


# node: route to the right tool chain based on intent + extracted tickers -----
def node_route(state: AgentState) -> AgentState:
    intent = state["intent"]
    tickers = state["tickers"]

    if intent == "compare_companies":
        data = compare_companies(tickers)
        state["trace"].append({"tool": "compare_companies", "input": tickers, "output": data})
        state["result"] = data

    elif intent == "metric_lookup":
        data = calculate_financial_ratios(tickers[0])
        state["trace"].append({"tool": "calculate_financial_ratios", "input": tickers[0], "output": data})
        state["result"] = data

    elif intent == "summarize_document":
        docs = search_docs(state["message"])
        state["trace"].append({"tool": "search_docs", "output": docs})
        state["result"] = {"docs": docs}

    elif intent == "company_deep_dive":
        ticker = tickers[0]
        docs = search_docs(state["message"])
        market = fetch_market_data([ticker])
        ratios = calculate_financial_ratios(ticker)
        comparison = compare_companies(tickers if len(tickers) > 1 else [ticker, "AMD", "INTC"])
        state["trace"].extend([
            {"tool": "search_docs", "output": docs},
            {"tool": "fetch_market_data", "output": market},
            {"tool": "calculate_financial_ratios", "output": ratios},
            {"tool": "compare_companies", "output": comparison},
        ])
        # synthesis: this is the step that actually writes the memo content ----
        memo_content = synthesize_memo(ticker, docs, market, ratios, comparison)
        state["trace"].append({"tool": "synthesize_memo", "output": memo_content})
        state["memo_content"] = memo_content
        state["result"] = {"docs": docs, "market": market, "ratios": ratios, "comparison": comparison}

    return state


def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node("classify", node_classify)
    graph.add_node("extract_entities", node_extract_entities)
    graph.add_node("route", node_route)
    graph.set_entry_point("classify")
    graph.add_edge("classify", "extract_entities")
    graph.add_edge("extract_entities", "route")
    graph.add_edge("route", END)
    return graph.compile()


agent_graph = build_graph()


def run_agent(message: str) -> AgentState:
    initial: AgentState = {"message": message, "intent": None, "tickers": [], "trace": [], "result": None, "memo_content": None}
    return agent_graph.invoke(initial)


# manager follow-up: LLM-graded sufficiency, not keyword overlap --------------
def run_memo_aware_agent(memo, message: str) -> AgentState:
    trace = [{"tool": "check_memo", "input": {"ticker": memo.ticker}}]
    if check_memo(memo, message):
        trace.append({"tool": "decision", "output": "context sufficient, answering directly"})
        return {"message": message, "intent": "memo_answer", "tickers": [memo.ticker], "trace": trace, "result": {"answer_from_memo": True}, "memo_content": None}

    trace.append({"tool": "decision", "output": "context insufficient, calling additional tools"})
    deeper = run_agent(message)
    deeper["trace"] = trace + deeper["trace"]
    return deeper
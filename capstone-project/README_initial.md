# Investment Committee Copilot — Capstone Project

Strong, backend-first agentic research assistant for company-level investment analysis.

This repository implements an agentic AI pipeline that grounds language-model analysis in retrieved evidence and factual market data to produce structured investment research outputs (comparisons, metric lookups, and investment memos). The README strictly summarizes the code in the `backend/` service and documents the agent workflow, research tool layer, RAG layer, memory, guardrails, example queries, and deployment notes.

**About**:
- **Problem & Motivation:** Investment research requires combining quantitative market data, extracted evidence from documents, and human-quality analytical synthesis. This project demonstrates a safe, tool-backed agent architecture that separates deterministic data retrieval/execution from LLM-based analysis so factual values are never hallucinated and memos remain grounded.

**Key Features** (one-line explanations):
- **Company analysis:** Deep-dive company research grounded in RAG + market data.
- **Company comparison:** Structured peer comparisons using market and ratio tools.
- **Metric lookup:** Single-metric retrieval (P/E, ROE, revenue growth) with formatted output.
- **Reference resolution:** Conversational reference resolution using recent session history.
- **Investment memo generation:** Generates canonical memos combining factual tools + LLM analytical fields.
- **Conversational context:** Session-aware interactions (chat memory used to resolve references and follow-ups).
- **RAG research:** FAISS-backed retrieval of filings and documents for grounding LLM output.
- **Tool-based research:** Deterministic tool planner + executor ensures authoritative data sources provide facts.
- **Structured responses:** Responses returned as typed schemas (memo, comparison, metric, text).
- **Agent capability handling:** Explicit `agent_capability` and friendly casual conversation handling.
- **Scoped guardrails:** Out-of-scope routing, unsupported-company handling, sufficiency checks for follow-ups.
- **Gradual conversation handling:** Supports multi-intent requests and incremental planning/execution.

**System architecture (textual, backend-focused)**
- API layer: `backend/app/main.py` + `backend/app/api/routes_chat.py` — FastAPI endpoint `/chat/research`.
- Orchestrator (LangGraph-style): `backend/app/agents/graph.py` — wires nodes into a pipeline (role routing → intent classification → entity extraction → routing checks → planner → executor → synthesizers).
- Routing & role control: `backend/app/agents/role_router.py` — maps `analyst` / `manager` to allowed intents.
- Intent classifier: `backend/app/agents/intent_classifier.py` — calls the structured LLM to return one or more intents.
- Entity resolver: `backend/app/agents/entity_extractor.py` + `backend/app/core/ticker_resolver.py` — extracts company mentions and resolves tickers, using recent `session_history` to resolve pronouns/refs.
- Planner: `backend/app/agents/planner.py` — deterministic conversion of intents+entities → tool plan (no LLM).
- Executor: `backend/app/agents/executor.py` — dispatches planned operations to application tools and collects `tool_results` + `trace`.
- Synthesizers: `backend/app/agents/response_synthesizer.py` + `backend/app/agents/memo_synthesizer.py` — LLM used only for analytical/synthesis fields; factual fields come from tools.
- Tools / Research layer: `backend/app/agents/tools/` (see below).
- RAG & vector store: `backend/app/rag/retriever.py` + FAISS index + HuggingFace embeddings (embedding model used: `all-MiniLM-L6-v2`).
- Persistence & memory: `backend/app/agents/tools/case_tool.py` (JSON-backed `investment_cases.json`) and `backend/app/memory/chat_memory.py` for session history.

Agentic workflow (LangGraph / node sequence):
1. Role routing (`role_router_node`) — determine allowed intents by role (`analyst` vs `manager`).
2. Intent classification (`classify_intent`) — structured LLM returns ordered intents (multi-intent supported).
3. Entity extraction & reference resolution (`extract_entities_node`) — resolves company names/tickers using session history.
4. Routing checks — `route_after_intent`, `route_after_entities` handle capability, out-of-scope, and unsupported-company cases.
5. Tool planning (`build_tool_plan`) — deterministic planner converts intents → ordered tool operations.
6. Tool execution (`execute_tool_plan`) — executes operations (RAG retrieval, market fetch, ratios, comparison, memo generation) and builds `trace` + `tool_results`.
7. Response synthesis (`response_synthesizer_node` / `memo_synthesizer`) — LLM synthesizes concise answers or analytical memo fields; memo assembly is performed in `memo_tool.py` combining LLM outputs + factual tool outputs.
8. Persist & return — memos persisted via `case_tool.create_case`, chat turns appended to session memory.

Research tool layer (separates retrieval/metrics from generation):
- `rag_tool.search_docs()` — FAISS-backed retrieval (wrapper for `backend/app/rag/retriever.py`). Returns grounding documents with citations.
- `market_tool.fetch_market_data()` — returns mock or live market data (mock JSON in `mock_data/market_data.json`; can switch to yfinance or API keys via config).
- `ratios_tool.calculate_financial_ratios()` — calculates/returns ratios (P/E, ROE, revenue growth) from mock or live sources.
- `comparison_tool.compare_companies()` — builds a comparison table combining market + ratio outputs.
- `memo_tool.generate_investment_memo()` — orchestrates RAG + market + ratios + comparison + LLM synthesis and persists the canonical memo.
- `case_tool` — persistence for memos (`investment_cases.json`) and utilities to list/load/update.

RAG & data sources
- Vector store: FAISS index created from `backend/app/rag/ingest.py` (documents live under `backend/app/rag/documents/` in this repo). Embeddings use `all-MiniLM-L6-v2`.
- Mock data: `mock_data/market_data.json` and `mock_data/investment_cases.json` provide local stand-ins for market/DB state; configuration uses `backend/app/config.py` to set `documents_path` and `vector_store_path`.
- External APIs (pluggable): Finnhub, FMP, `yfinance` are supported in tool toggles — set API keys in `.env` and flip `USE_MOCK = False` in the tool modules to fetch live data.

Memory & context
- Session chat memory: `backend/app/memory/chat_memory.py` (append + retrieve session-level conversation history used to resolve references).
- Case storage: `mock_data/investment_cases.json` (persisted via `case_tool.create_case`).
- Memo sufficiency checks: `memo_tool.check_memo()` uses LLM to determine whether a follow-up can be answered from an existing memo without new external calls.

Guardrails & Responsible AI
- Deterministic planner + executor separation prevents the LLM from fabricating facts: factual outputs come from tools only.
- LLM is limited to analytical roles: `memo_synthesizer` and `response_synthesizer` are asked to produce only analysis and short answers; memo factual fields are assembled by the backend.
- Explicit out-of-scope / unsupported-company routing nodes ensure the agent refuses or safely degrades for unsupported tasks or missing coverage.
- `role_router` enforces intent sets per user role to reduce accidental privilege escalation (analyst vs manager).

Personas (examples)
- Analyst: day-to-day user who asks for company analysis, comparisons, and requests memos. Uses `role=analyst` and has access to `analyze_company`, `generate_memo`, `compare_companies`, `metric_lookup`.
- Manager: reviewer who views pending memos, approves/rejects, or asks follow-ups. Uses `role=manager` and has `review_pending_memo`, `approve_reject`, `ask_followup` intents.

Frontend (notes)
- The system exposes a single research API at `/chat/research` (see `backend/app/api/routes_chat.py`). The frontend can render structured responses including `response_type: memo|comparison|metric|text`, render `MemoData`, and show `trace` steps for provenance.

Project structure (backend-relevant summary)
```
backend/
├─ app/
│  ├─ main.py                       # FastAPI entry
│  ├─ config.py                     # Settings / env mapping
│  ├─ api/routes_chat.py            # Chat research endpoint
│  ├─ agents/                       # LangGraph nodes, planner, executor, tools
│  ├─ rag/                          # RAG ingestion + retriever (FAISS)
│  ├─ memory/                        # chat memory
+│  ├─ models/schemas.py             # request/response & memo schemas
│  └─ agents/tools/                 # market, ratios, comparison, memo, case tools
├─ mock_data/                        # local market data & cases
├─ requirements.txt
└─ Dockerfile
```

Setup & run

Backend
1. Create and activate a Python virtual environment and install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
```

2. Create the environment file from the example template:

```powershell
cd backend
Copy-Item .env.example .env
```

3. Edit `.env` and fill in any optional values you want to use. The current project runs with the built-in mock data by default, so no API keys are required for local setup.

4. Run the API from the project root:

```powershell
cd backend
uvicorn app.main:app --reload --port 8000
```

5. Optional: if you want to use live market data instead of the current mock data, set `USE_MOCK = False` in `backend/app/agents/tools/market_tool.py` and `backend/app/agents/tools/ratios_tool.py`, then add any required API keys such as `FINNHUB_API_KEY` or `FMP_API_KEY` in `.env`.

Frontend
1. Install frontend dependencies:

```powershell
cd frontend
npm install
```

2. Start the Next.js app:

```powershell
npm run dev
```

3. Open the local frontend in your browser at `http://localhost:3000`.

Examples (user queries → expected behaviors)
- Comparison & memo: "Compare NVIDIA and AMD and draft an investment memo for NVIDIA." → intents: `compare_companies`, `generate_memo` → planner creates compare + memo operations → executor fetches tools → memo assembled and persisted.
- Metric lookup: "What's NVDA's P/E?" → `metric_lookup` → executor returns `metric` typed response with formatted value.
- Contextual follow-up: After a previous conversation about Apple: "Now make a memo for the second one." → `entity_extractor` resolves reference → memo generated for the intended company.
- Mixed availability: Request includes one supported and one unsupported company → route returns a friendly mixed-company prompt.
- Out-of-scope: Non-investment question → routed to `out_of_scope` node with safe refusal.

Mermaid agentic diagram (simplified)

```mermaid
flowchart TD
  A[Client → /chat/research] --> B[Role Router]
  B --> C[Intent Classifier]
  C --> D[Entity Extractor]
  D --> E{Routing Checks}
  E -- supported --> F[Planner]
  F --> G[Executor]
  G --> H[Response Synthesizer]
  H --> I[Persist / return]
  G -->|RAG| RAG[FAISS Retriever]
  G -->|Market| MKT[Market Tool]
  G -->|Ratios| RAT[Ratio Tool]
  G -->|Compare| CMP[Comparison Tool]
  G -->|Memo| MEM[memo_tool + memo_synthesizer]
```

Tech stack
| Layer | Technologies |
|---|---|
|Language|Python 3.11+|
|Web|FastAPI + Uvicorn|
|Orchestration|LangGraph (node graph pattern)|
|RAG|FAISS + HuggingFace embeddings (`all-MiniLM-L6-v2`)|
|LLM|Anthropic / structured LLM calls (via `app.agents.llm_client`) |
|Data|Local JSON mocks (mock_data) with optional `yfinance` / external APIs|

Limitations & future scope
- Current limitations: small FAISS index with synthetic documents; market data is mocked by default; no authentication or robust DB (uses JSON file persistence for memos).
- Future work: integrate authenticated storage or DB, add CI/CD and tests for the orchestration graph, replace mocks with live API keys (Finnhub / FMP), expand company coverage and ingestion pipeline, add audit logs and human approval workflows for decisions.


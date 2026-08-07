# Investment Committee Copilot — 3-Day Build Checklist

Frontend (Next.js) already exists. This plan builds the backend and wires it in.
Order matters: RAG and mock data first (Day 1), agent brain second (Day 2),
integration + human-in-the-loop + polish last (Day 3).

---

## DAY 1 — Data Layer: RAG, Embeddings, Mock APIs

**Goal by end of day:** you can run a script that takes a raw question, retrieves
the right chunks from FAISS, and prints them with citations. No agent, no LLM
reasoning yet — just prove retrieval works.

### 1. Environment & scaffolding
- [ ] Create `backend/` FastAPI project skeleton (`app/main.py`, `app/core/config.py`)
- [ ] Set up virtualenv, install: `fastapi`, `uvicorn`, `langgraph`, `langchain`,
      `faiss-cpu`, `anthropic`, `pypdf`, `python-dotenv`
- [ ] Add `.env` for `ANTHROPIC_API_KEY` (never commit this)
- [ ] Confirm `uvicorn app.main:app --reload` boots with a health-check route

### 2. Document ingestion
- [ ] Drop the 9 synthetic PDFs into `rag/documents/companies/{NVDA,MSFT,AAPL}/`
- [ ] Write `ingestion/extract_text.py` — pulls raw text per PDF (pypdf or pdfplumber)
- [ ] Write `ingestion/chunk_by_heading.py` — splits on `##`-style section headers,
      attaches metadata: `{company, doc_type, section, filing_date}`
- [ ] Sanity check: print chunk count + section names per document (expect
      ~6-9 chunks per 10-K, ~4-5 per 10-Q, ~2-3 per earnings call)

### 3. Embeddings + FAISS index
- [ ] Choose embedding model (OpenAI `text-embedding-3-small` or a local
      sentence-transformers model — pick one, document the choice)
- [ ] Write `ingestion/build_index.py` — embeds all chunks, builds FAISS index,
      saves index + a parallel metadata store (chunk_id → text + metadata)
- [ ] Run it once, confirm `faiss_index/` and `chunk_metadata.json` are created
- [ ] Write `tools/rag_tool.py` — `retrieve(query, company=None, top_k=4)` →
      returns chunks + metadata, cosine-similarity search against the index

### 4. Mock live market data tool
- [ ] Write `mock_data/market_data.json` — NVDA/MSFT/AAPL price, market cap,
      P/E, 52-week high/low, dividend yield, volume (schema-matched to yfinance)
- [ ] Write `tools/market_data.py` — `fetch_market_data(ticker)` function,
      `USE_MOCK=True` flag, same return shape whether mocked or real later
- [ ] **Tool checklist item:** `fetch_market_data()` ✅ working standalone

### 5. Mock investment case store
- [ ] Write `mock_data/investment_cases.json` — 2-3 seed cases (mirrors your
      `QUEUE_SEED` from the frontend: id, ticker, status, thesis, author, etc.)
- [ ] Write `tools/case_store.py` — `load_investment_case(case_id)`,
      `save_investment_case(case)`, `update_case_status(case_id, status)`
- [ ] **Tool checklist item:** `load_investment_case()` ✅ working standalone

### End-of-day-1 test
- [ ] Run a manual script: `retrieve("What did NVIDIA say about China export risk?", company="NVDA")`
      → confirm it returns the Risk Factors chunk, not a random one
- [ ] Run `fetch_market_data("MSFT")` → confirm correct mock shape returned

---

## DAY 2 — The Agent Brain: LangGraph, Intent Classification, Tools, Reasoning

**Goal by end of day:** a LangGraph graph that takes `{role, message, session_history}`
and produces a grounded, cited response — testable via a script or `/docs` in
FastAPI, still no frontend wiring yet.

### 6. LangGraph orchestrator skeleton
- [ ] Define `AgentState` (TypedDict): `role`, `message`, `history`, `intent`,
      `tool_results`, `final_output`
- [ ] Build the graph shell: `START → role_router → intent_classifier → tool_executor → reasoning → END`
- [ ] Confirm the graph compiles and runs with a dummy passthrough at each node

### 7. Role routing
- [ ] Node: `role_router` — reads `role` from state, branches to Analyst or
      Manager intent set (mirrors your `ROLE` diamond)
- [ ] **Checklist item:** Analyst branch ✅ / Manager branch ✅

### 8. Intent classification (per persona)
- [ ] Analyst intents: `analyze_company`, `compare_competitors`, `generate_memo`
- [ ] Manager intents: `review_pending_memo`, `ask_followup`, `approve_reject`
- [ ] Implement as a single Claude API call with a structured-JSON system prompt
      (return `{"intent": "...", "entities": {"ticker": "...", "tickers": [...]}}`)
- [ ] **Checklist item:** Intent classifier ✅ — test with 5-6 sample questions
      per intent, confirm correct routing

### 9. Tools — build and test each independently
- [ ] `rag_tool.retrieve()` — already built Day 1, wire into graph node
- [ ] `tools/financial_ratios.py` → `calculate_financial_ratios(ticker)` —
      derives P/E, margin, growth% from mock market data + RAG financial tables
- [ ] `tools/compare_companies.py` → `compare_companies(tickers: list)` —
      calls `fetch_market_data` + `calculate_financial_ratios` for each ticker,
      returns comparison table rows (matches your `ComparisonOutput` component shape)
- [ ] `tools/case_store.py` `load_investment_case()` — already built Day 1, wire in
- [ ] **Checklist item, one per tool:**
  - [ ] `fetch_market_data()` wired into graph ✅
  - [ ] `calculate_financial_ratios()` ✅
  - [ ] `compare_companies()` ✅
  - [ ] `load_investment_case()` ✅
  - [ ] `retrieve()` (RAG) ✅

### 10. Memory-check-before-tool-call pattern
- [ ] Node: `check_memory` — before calling any tool, ask Claude (cheap, fast
      call) "is this already answered by `session_history`?" → if yes, skip
      tool calls and answer directly (mirrors your `MEMO_FOLLOWUPS.inMemory` logic)
- [ ] **Checklist item:** memory-check node ✅ — test with a followup question
      that *is* in history and one that *isn't*, confirm correct skip/no-skip

### 11. LLM reasoning + synthesis node
- [ ] Node: `reasoning` — takes all tool outputs + RAG chunks + history, single
      Claude API call, produces grounded prose with inline citation references
- [ ] Enforce citation discipline in the system prompt: every claim must map
      to a specific retrieved chunk or tool result — no unsourced numbers

### 12. Memo generation (the big one)
- [ ] `tools/generate_memo.py` → `generate_investment_memo(ticker, session_history)`
- [ ] Prompt assembles: RAG chunks (10-K/10-Q/earnings call for that ticker),
      live market data, calculated ratios, comparison data if relevant, **and
      the full chat history so far** (so refinements the analyst asked mid-session
      are reflected in the memo, not just the original question)
- [ ] System prompt forces output into strict JSON matching your `MemoCard`
      schema: `thesis`, `confidence`, `summary`, `financials[]`, `comparison[]`,
      `risks[]`, `citations[]`
- [ ] **Checklist item:** `generate_investment_memo()` ✅ — test end-to-end,
      confirm valid JSON parses cleanly into the exact shape your frontend expects

### 13. Agent evaluation harness
- [ ] `eval/intent_accuracy.py` — 15-20 hand-labeled test questions → % correctly routed
- [ ] `eval/tool_selection.py` — confirm correct tool(s) called per test question
      (e.g. "currently" → market_data tool; "will it grow" → RAG only)
- [ ] `eval/faithfulness.py` — spot-check that every citation in a generated
      memo traces to a real retrieved chunk (no hallucinated citations)
- [ ] **Checklist item:** eval harness ✅ — produces a simple accuracy report
      you can screenshot for your presentation

### End-of-day-2 test
- [ ] Run all 4 demo questions from earlier through the graph directly
      (bypassing frontend) and confirm sensible, cited, correctly-routed output

---

## DAY 3 — Integration: FastAPI Endpoints, Auth, Frontend Wiring, Human-in-the-Loop, Polish

**Goal by end of day:** the real Next.js frontend from your existing code talks
to the real backend, end to end, replacing every `buildResponse()`/`askInto()`
mock function with real API calls.

### 14. FastAPI endpoints
- [ ] `POST /chat` — body: `{role, message, session_id}` → runs the LangGraph
      graph → returns `{trace_steps, output}` (matches your `TraceList` +
      output renderer shape)
- [ ] `POST /memo/submit` — analyst submits a memo → updates case status to
      "Pending Review", persists via `case_store`
- [ ] `POST /memo/decision` — manager approves/rejects/requests revision →
      updates case status accordingly
- [ ] `GET /cases` — returns the review queue (replaces `QUEUE_SEED`)
- [ ] `GET /cases/{id}` — returns one case + its thread history

### 15. Auth + role-based access
- [ ] Simple session-based or JWT auth (doesn't need to be production-grade —
      a mock login picking "Analyst" or "Manager" is fine for a capstone demo)
- [ ] Middleware: `AUTH` node checks role before hitting `GRAPH`, matches your diagram
- [ ] **Checklist item:** role gate ✅ — confirm a Manager-only endpoint rejects
      an Analyst-role request (and vice versa)

### 16. State-changing action approval flow
- [ ] Node: `STATE` diamond — read-only actions (`analyze_company`, `compare`)
      go straight to `RESPONSE`; state-changing actions (`submit`, `approve`,
      `reject`, `request_revision`) route through the human-in-the-loop check
- [ ] Wire the Approve / Reject / Request Revision buttons in your existing
      `ManagerWorkspace` component to call `POST /memo/decision`
- [ ] Wire "Request revision" → case status updates → resurfaces in
      `AnalystWorkspace` for resubmission (matches your `REVISION → ANALYST2 → RESUBMIT` loop)
- [ ] **Checklist item:** full approve/reject/revision loop ✅ tested end-to-end

### 17. Frontend integration — replace every mock function
- [ ] Replace `buildResponse()` → real `fetch('/chat', ...)` call
- [ ] Replace `askInto()` / `stepTraceGeneric()` → stream or poll real trace
      steps from the backend instead of the fixed `setTimeout` simulation
- [ ] Replace `QUEUE_SEED` → `GET /cases` on load
- [ ] Replace `MEMO_FOLLOWUPS` hardcoded object → real memory-check node output
- [ ] Replace `submitMemo()` local state update → `POST /memo/submit`
- [ ] Confirm citation pills in `MemoCard` render real chunk metadata, not
      the old hardcoded citation strings

### 18. Memory / session history threading
- [ ] Confirm chat history is persisted per session (in-memory dict is fine
      for a demo; Redis/DB only if you have time to spare)
- [ ] Confirm memo generation genuinely pulls from that history — test by
      asking a followup that changes memo emphasis, then generating the memo,
      and checking the emphasis actually shifted

### 19. End-to-end demo rehearsal (the 4 canonical questions)
- [ ] *"How is NVIDIA doing and will it grow in the next few years?"* → pure RAG
- [ ] *"What was NVIDIA's revenue last year?"* → pure RAG, single fact
- [ ] *"How are Microsoft and Apple doing currently?"* → pure live-API (mocked)
- [ ] *"Is it a good time to invest in Microsoft?"* → hybrid RAG+API → memo →
      submit for manager review → approve/reject in Manager view
- [ ] Time the full walkthrough once, trim anything that drags

### 20. Final polish
- [ ] Error states: empty retrieval, tool failure, malformed LLM JSON — don't
      let any of these crash the UI, show a graceful fallback message
- [ ] README with architecture diagram + "how to run" for graders
- [ ] Screenshot or short clip of the agent evaluation report from Day 2 to
      include in your presentation deck

---

## Tool inventory (for quick reference)

| Tool | Built | Wired into LangGraph | Tested |
|---|---|---|---|
| `retrieve()` (RAG) | ☐ | ☐ | ☐ |
| `fetch_market_data()` | ☐ | ☐ | ☐ |
| `calculate_financial_ratios()` | ☐ | ☐ | ☐ |
| `compare_companies()` | ☐ | ☐ | ☐ |
| `load_investment_case()` | ☐ | ☐ | ☐ |
| `generate_investment_memo()` | ☐ | ☐ | ☐ |
| `check_memory()` (pre-tool-call gate) | ☐ | ☐ | ☐ |

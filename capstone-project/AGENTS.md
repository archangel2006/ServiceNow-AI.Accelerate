# AGENT.md — Investment Committee Copilot

This file is written for a coding agent (or a new engineer) picking up this
repo cold. Read this fully before touching code. It explains what exists,
what's real vs. simulated, how the pieces are supposed to connect, and the
conventions already in use so new code stays consistent.

---

## 1. What this project is

An agentic due-diligence assistant for investment teams. An analyst asks a
question ("Should we invest in NVIDIA for the next 5 years?"), an agent plans
and runs a sequence of tools (document retrieval, market data, ratio
calculation, comparison) and drafts a cited investment memo. A manager
reviews that memo, can ask follow-up questions (which check the memo first
before calling more tools), and approves / rejects / requests revisions.
Nothing is auto-approved — every state-changing action requires a human.

Two personas, enforced by role, not by prompting:
- **Investment Analyst** — research, compare, draft memo, submit for review.
- **Investment Manager** — review, ask follow-ups, approve / reject / request
  revision. Cannot edit memo content directly.

---

## 2. Current state of the repo — read this before assuming anything works

This repo currently has **two disconnected pieces**:

1. **A frontend prototype** (single `.jsx` file, `investment_copilot_prototype.jsx`)
   that is 100% simulated — no network calls, no backend, no auth. It uses
   local React state and hardcoded canned responses to demonstrate the UX
   and the *shape* of the agent trace. This was built first, to validate the
   product/UX direction before any backend existed.
2. **A backend structure** (`backend/app/...`, FastAPI + LangGraph) that
   implements the real agent logic — LLM-based intent classification, entity
   extraction, tool calling, RAG, memo synthesis, RBAC — but is **not wired
   to a real frontend yet**, and has some unfinished plumbing (see §7).

**They do not talk to each other yet.** The prototype does not call the
backend. Connecting them (rebuilding the prototype's screens as a real
Next.js app that calls the FastAPI routes) is the next major piece of work,
not something already done.

---

## 3. Frontend prototype — screen by screen

File: `investment_copilot_prototype.jsx` (single-file React component,
Tailwind utility classes, `lucide-react` icons, no external state
management — everything is `useState`/`useEffect` local to each screen).

This file is a **UX prototype only**. Treat every "agent response" in it as
a scripted fixture, not a real model output. When rebuilding this in Next.js
against the real backend, the component structure and screen flow below is
still the intended target — just replace the dummy data functions with real
`fetch()` calls to the FastAPI routes in §5.

### Screen flow (top to bottom in the component tree)

1. **`LandingPage`** — marketing-style intro screen. Explains the product in
   three feature cards (grounded research, agentic tool use, human in the
   loop). One CTA: "Enter the platform" → goes to persona select. No logic.

2. **`PersonaSelect`** — the two-persona chooser (Analyst / Manager cards).
   Purely navigational; sets `view` state in the root `App` component.

3. **`AnalystWorkspace`** — the analyst's chat-based research screen.
   - Left sidebar: "New research" button, a static list of past research
     threads (`RECENT_THREADS`, all fake/read-only), and the analyst's
     identity card at the bottom.
   - Main panel (`ChatPanel`): message thread + a persistent row of fixed
     starter questions above the input (`ANALYST_CHIPS`) + free-text input.
   - When the analyst asks a question, `askInto()` fakes an agent run: it
     picks a canned response from `buildResponse(key, text)` keyed by which
     starter question was clicked (or a generic fallback for free text),
     then animates through a fake multi-step "tool trace" (`TraceList`)
     before revealing the final output card (memo / comparison table /
     metric / text).
   - Output types are `memo`, `comparison`, `metric`, `text` — each has its
     own renderer (`MemoCard`, `ComparisonOutput`, `MetricOutput`,
     `TextOutput`).
   - Every agent message can carry `followUps` — contextual next-step
     buttons rendered directly under that answer (`ActionButtons`), e.g.
     "Compare NVIDIA and AMD" (chains into another research question) or
     "Submit for manager review" (an `action`, not a `key` — see the
     distinction in §4).
   - **RBAC note baked into the UI**: analysts can only `submit` a memo or
     ask more research questions. They cannot request "edits" — that
     capability was deliberately removed from the analyst flow; editing a
     drafted memo is a manager-only action (via "Request revision").

4. **`ManagerWorkspace`** — the manager's review screen.
   - Left sidebar: "New research" (drops into a general chat mode, same
     engine as the analyst, so a manager can research from scratch too),
     and the review queue (`queue` state, seeded from `QUEUE_SEED`,
     lifted to the root `App` so a submitted analyst memo actually appears
     here).
   - When a memo is selected: a **sticky header** (separate from the chat
     scroll area) shows the memo's identity + **Approve / Request revision
     / Reject** buttons. This is deliberately not inline in the chat, so
     the decision action is always visible and distinct from research chat.
   - Below the header: the read-only `MemoCard` plus a row of "deep dive"
     action buttons (`MEMO_DEEP_DIVE`, per ticker) that let the manager pull
     the same tools the analyst used (re-run comparison, check sector
     valuation, pull earnings call).
   - Manager follow-ups (chips or free text) go through `askMemoAware()`,
     which **simulates a memo-first check**: the fake trace always starts
     with `check_memo("TICKER")`, then either says
     `"context sufficient, answering directly"` (for the fixed
     `MEMO_QUICK_QUESTIONS`, answered straight from a canned string) or
     `"context insufficient, calling additional tools"` followed by the
     full tool trace from `buildResponse()`. **This is the piece that maps
     directly to the real backend's `check_memo()` LLM sufficiency check in
     `app/agents/tools/memo_tool.py` — see §5.**

5. Shared primitives worth knowing before editing:
   - `pushAgentMessage()` / `stepTraceGeneric()` — the fake "streaming tool
     trace" animation engine. Replace this with real streaming (or just
     polling) from the backend when wiring up.
   - `ChipRow` — the fixed, always-visible starter questions above the
     input (neutral styling, no accent color — these are just suggestions).
   - `ActionButtons` — contextual buttons attached under an answer. Items
     with an `action` field (e.g. `submit`, `summarize_submit`) are styled
     as the accent color (real state-changing action); items with only a
     `key` field (chains into another research question) are styled neutral
     — **this distinction (real action vs. more research) should be
     preserved when wiring to the real backend**, i.e. only `action` items
     should hit endpoints that mutate memo state.

### Color/theme conventions (for anyone touching styling)
- Dark navy (`INK` family) is used only for the sidebar and the ticker
  strip — everything else is a warm light theme (`BG`, `CARD`, `BORDER`).
- Buttons/chips use `rounded-lg` (rectangular with soft corners), not
  `rounded-full` — that was an explicit design correction, don't revert it.
- Small tag-style badges (citations, confidence, status in prominent spots)
  keep `rounded-full` since they read fine as tags at small size.
- Sidebar list items use a small colored dot + plain text for status,
  **not** the boxed `StatusBadge` — boxed badges in a narrow sidebar were
  reported as visually noisy/distracting.
- Hover states are done via a global `<style>` block (`GlobalStyle`) using
  CSS custom properties (`--accent`, `--accent-tint`) set per-button via
  inline `style`, because Tailwind's arbitrary-value hover classes aren't
  available in this environment (no build step / JIT compiler).

---

## 4. Data model conventions used throughout (frontend + backend should agree)

- **Memo** — `{ id, ticker, company, thesis, confidence, summary,
  financials[], comparison[], risks[], citations[], status, decision,
  author, question }`. `status` is `"Pending Review"` or `"Decided"`;
  `decision` (only meaningful when `status === "Decided"`) is one of
  `"Approved" | "Rejected" | "Revisions Requested"`.
- **Agent trace step** — a short string in the frontend prototype
  (`'fetch_market_data("NVDA")'` style, meant to *look like* a real function
  call). In the backend this is a structured `{tool, input, output}` object
  (see `TraceStep` in `app/models/schemas.py`). When wiring up, convert the
  backend's structured trace into the same short display strings the
  frontend already renders, or update `TraceList` to render structured
  steps directly (preferred — don't re-flatten to strings if you don't have
  to).
- **Follow-up / action items** — always `{ label, key? , action? }`. `key`
  → re-runs the general research agent with that as the new question.
  `action` → a specific mutating operation (`submit`, `summarize_submit`,
  and on the backend eventually `approve` / `reject` / `request_revision`).
  Never give an item both.

---
## Agent Evaluation

The backend includes an evaluation pipeline that is used during development
(not exposed to end users).

Planned development-time evaluation metrics:

- Faithfulness
  Is the final answer supported by retrieved evidence?

- Tool Selection Accuracy
  Did the orchestrator invoke the correct tools for the detected intent?

- Intent Classification Accuracy
  Was the user's request classified into the correct intent?

These evaluations are performed on a predefined golden dataset using
LLM-as-a-judge.

## Source Priority

When conflicting information exists, the agent follows the priority below:

1. SEC Filings (10-K / 10-Q / 8-K)
2. SEC Company Facts API
3. Company Investor Relations
4. Earnings Call Transcripts
5. Live Market Data

Higher-priority sources override lower-priority sources.

If conflicts remain unresolved, the investment memo explicitly highlights
the disagreement instead of selecting one source silently.
---

## 5. Backend — what's real, structured by file

Backend lives in `backend/app/`. FastAPI + LangGraph + SQLite (SQLAlchemy).
**SQLite only for now** — Postgres migration is a one-line env change later
(swap `DATABASE_URL`, drop the `check_same_thread` connect arg), not a
priority right now.

Every tool/agent function in this codebase is preceded by a one-line comment
in the form:
```python
# tool: <what this does in a few words> ---------------------------
def some_function(...):
```
**Keep using this convention for any new tool, node, or service function.**
It's how a human or agent skimming the file finds the agent-relevant
functions instantly (vs. plumbing/helper code).

### Real (LLM-backed) logic — not hardcoded
- `app/agents/llm_client.py` — shared Anthropic client + `call_structured()`
  helper, which forces a tool call so every structured LLM decision returns
  parsed JSON, not text to regex out. **Use `call_structured()` for any new
  LLM decision point — do not write new `if/else` keyword matching for
  anything an LLM should be deciding.**
- `app/agents/intent_classifier.py` — LLM classifies intent via forced tool
  call (`classify_intent` tool schema with an enum). This used to be
  keyword `if/else` — that was flagged as wrong and fixed. Don't regress it.
- `app/agents/entity_extractor.py` — LLM extracts which tickers/companies
  the user is actually asking about. Without this the orchestrator has no
  idea what to fetch — this was missing in the first draft and caused the
  bug where every query silently compared NVDA/AMD/INTC regardless of what
  was asked. **Always resolve entities from the message; never hardcode a
  ticker list in a tool-routing node.**
- `app/agents/memo_synthesizer.py` — LLM turns gathered tool outputs (docs,
  market data, ratios, comparison) into actual memo content (thesis,
  confidence, summary, risks) via forced tool call. This is the step that
  makes `draft_memo` meaningful — memo content should never be passed in
  from nowhere.
- `app/agents/tools/memo_tool.py::check_memo()` — LLM grades whether an
  existing memo already answers a manager's follow-up question. This is the
  **real** version of the frontend's simulated `check_memo("TICKER")` /
  "context sufficient" trace step. Also was keyword-overlap before, fixed
  to a real LLM sufficiency judgment.

### Deterministic tools (correctly not LLM calls — these are just APIs/math)
- `app/agents/tools/market_tool.py::fetch_market_data()` — yfinance lookup.
- `app/agents/tools/ratios_tool.py::calculate_financial_ratios()` — yfinance
  derived ratios.
- `app/agents/tools/comparison_tool.py::compare_companies()` — composes the
  above two across a ticker list.
- `app/agents/tools/rag_tool.py::search_docs()` — FAISS similarity search
  over ingested filings/transcripts (`app/rag/vector_store.py`,
  `app/rag/ingest.py`).

These should stay deterministic. Do not "upgrade" these to LLM calls —
market data and ratio math should not be hallucination surfaces.

### Orchestration
- `app/agents/orchestrator.py` — LangGraph `StateGraph` wiring:
  `classify → extract_entities → route → END`. `node_route()` dispatches to
  the right tool chain based on `intent`, using the *extracted* tickers
  (not hardcoded). For `company_deep_dive` intent it also calls
  `synthesize_memo()` at the end.
- Two entrypoints: `run_agent(message)` (fresh research — analyst or
  manager general chat) and `run_memo_aware_agent(memo, message)` (manager
  follow-up on a specific memo — does the `check_memo` gate first).

### RBAC — enforced in code, not in prompts
- `app/core/rbac.py` — a plain permission-set dict (`PERMISSIONS`) and a
  `can(role, action)` check. **Always gate mutating actions through this,
  never rely on the LLM to "know" it shouldn't let an analyst approve a
  memo.** The frontend prototype's UI-level restriction (analyst can't see
  an edit/approve button) is a UX nicety, not a security boundary — the
  real boundary must be this file + the `require_role()` dependency in
  `app/dependencies.py`.

### API routes (what the real Next.js frontend should call)
- `POST /auth/login` → `{ access_token, role }`
- `POST /chat/research` → analyst research chat, or manager's "New
  research" general chat. Body: `ChatRequest`. Returns `ChatResponse`
  (`trace`, `answer`, `memo_id?`, `citations`).
- `POST /chat/memo/{memo_id}/ask` → manager follow-up on a specific memo
  (the memo-aware, tool-gated path).
- `GET /memos/queue` → manager's review queue (manager role only).
- `POST /memos/{memo_id}/decision` → Approve / Reject / Request revision
  (manager role only). Body: `DecisionRequest`.

### Known unfinished plumbing — do this before anything else works end-to-end
- `app/api/routes_auth.py::login()` — role is hardcoded
  (`role = "analyst"`) instead of looked up from the `User` table. Needs a
  real DB lookup + `verify_password()`.
- `app/api/routes_chat.py::chat_on_memo()` and
  `app/services/memo_service.py::submit_memo()` /`decide_memo()` — contain
  `db.query.__self__` placeholders where a real
  `db.query(Memo).filter(Memo.id == memo_id).first()` needs to go in.
  These are just unwired CRUD calls, not architecture problems — straight-
  forward to finish.
- No `POST /memos` route yet to actually persist a memo once
  `synthesize_memo()` + `draft_memo()` run inside `company_deep_dive` — the
  orchestrator currently returns memo content in the trace/result but the
  route layer doesn't call `draft_memo()` to save it. Needs wiring.
- No Alembic migrations — schema changes currently require deleting
  `copilot.db` and re-running `init_db()`. Fine for now, flag before this
  ships anywhere real.

---

## Current Development Scope

The immediate goal is to build a working MVP.

Priority order:

1. Finish backend agent pipeline
2. Add chat memory
3. Add evaluation pipeline
4. Connect frontend prototype
5. Add authentication
6. Replace SQLite if needed

MCP integration, production authentication,
deployment hardening and monitoring are
future work unless explicitly requested.

---

## 6. What a coding agent should do before writing new code here

1. Decide whether you're working on the **prototype** (still fine to fake
   data, just keep the screen structure and conventions in §3) or the
   **real integration** (Next.js frontend calling the FastAPI backend) —
   don't mix fake and real data paths in the same component.
2. If adding a new LLM decision point on the backend: use
   `call_structured()` with a forced tool schema. Do not write `if/else`
   or regex-based classification for anything semantic.
3. If adding a new tool: prefix it with the `# tool: ...` comment
   convention, and put it in `app/agents/tools/`. Register it in
   `orchestrator.py`'s routing, not inline in a route handler.
4. If touching RBAC-sensitive actions: gate through `app/core/rbac.py`,
   never infer permission from which UI screen the request "probably" came
   from.
5. Keep the analyst/manager capability split intact: analysts research,
   draft, submit; managers review, ask follow-ups, decide. Don't add a way
   for an analyst to approve/reject, or a manager to directly edit memo
   content (their edit path is "Request revision" → sends it back to the
   analyst, it doesn't mutate content directly).
6. SQLite only, no Postgres/Alembic work unless explicitly asked.


## Backend Implementation Status

Current implementation is approximately 55–60%.

Implemented:
- FastAPI skeleton
- LangGraph orchestration
- Intent classification
- Entity extraction
- Memo synthesis
- Database models
- RAG ingestion
- Vector store

Partially implemented:
- CRUD
- Memo workflow
- API routes

Not implemented:
- Agent evaluation
- Chat memory
- MCP integration
- Tool modularization
- Persistent storage
- Frontend integration  
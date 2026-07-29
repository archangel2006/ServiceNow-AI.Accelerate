# Investment Committee Copilot — Backend MVP Implementation Roadmap

> Based on: backend audit (this conversation), AGENTS.md, ARCHITECTURE.md  
> Target: Working analyst → manager → decision flow in approximately 1–2 days  
> No code generated. No architecture changes. Roadmap only.

---

## Scope Boundary

### Modules to implement for MVP
| File | Why |
|------|-----|
| `app/agents/orchestrator.py` | Fix broken import paths (critical blocker) |
| `app/tools/tools.py` | Fix internal broken imports (critical blocker) |
| `app/api/routes_chat.py` | Replace `db.query.__self__` placeholder |
| `app/api/routes_auth.py` | Replace hardcoded `role = "analyst"` with real DB lookup |
| `app/services/memo_service.py` | Replace `db.query.__self__` with real query |

### Estimated Implementation Phases
| Phase | What It Fixes | Time |
|-------|-------------|------|
| **0** | Environment setup, venv, pip install, .env, all library smoke tests, Anthropic key check | 30-45 min |
| **1** | Broken imports — `orchestrator.py` + `tools.py` (critical blocker, app won't start) | 30 min |
| **2** | Call `init_db()` on startup so tables are created | 15 min |
| **3** | Replace hardcoded `role = "analyst"` with real DB lookup + verify_password | 1 hr |
| **4** | Wire `draft_memo()` so memos are actually persisted and `memo_id` is real | 1-2 hr |
| **5** | Fix `submit_memo()` placeholder → status "Pending Review"; manager approve/reject | 1 hr |
| **6** | RAG: add FAISS error guard (or ingest sample PDFs) so `search_docs` doesn't crash | 1-2 hr |
| **7** | Fix `chat/memo/{id}/ask` — replace `db.query.__self__` with real query | 30 min |
| **8** | Full end-to-end smoke test sequence | 30 min |
| **Total** | | **~7.5–9.5 hours (~1.5 working days)** |

### Modules to implement (post-import fix, already written)
These are already coded in `tools.py` and just need correct wiring:
- `fetch_market_data`, `calculate_financial_ratios`, `compare_companies`, `search_docs`, `check_memo`, `draft_memo`

### Modules intentionally untouched for MVP
| Module | Reason |
|--------|--------|
| `app/mcp/client.py`, `app/mcp/server.py` | Post-MVP feature |
| `app/evaluation/eval_pipeline.py`, `judge.py`, `prompts.py` | Post-MVP |
| `app/memory/chat_memory.py` | Post-MVP (Phase 2 per AGENTS.md) |
| `app/services/storage_service.py` | Not required for SQLite MVP |
| `app/rag/retriever.py` | `vector_store.py` already handles retrieval |
| `app/agents/state.py` | `AgentState` is defined inline in orchestrator |
| `app/tools/case_tool.py`, `comparision_tool.py`, `market_tools.py`, `memo_tool.py`, `rag_tool.py`, `ratios_tool.py` | All tools consolidated in `tools.py`; these are empty stubs |
| `app/core/security.hash_password` | Not called anywhere; skip for MVP |

---

## Phase 0 — Environment Setup and Dependency Verification

**Objective**
Establish a clean, working Python environment with all dependencies installed and verified before any source code is touched. Every library the backend depends on has at least one import-level failure mode that is easier to catch here than mid-implementation.

**Files to change**
- None. This phase is environment-only — no source files are modified.
- Create `.env` from `.env.example` and fill in real values.

**Dependencies**
- Python 3.11+ (Dockerfile specifies `python:3.11-slim`)
- A valid Anthropic API key (required for intent classification, entity extraction, memo synthesis, and `check_memo`)
- Internet access for yfinance live market data and HuggingFace model download

---

### Step 0.1 — Create and Activate a Virtual Environment

```bash
cd c:\Users\DELL\Desktop\ai-accelerate\capstone-project\backend

# Create virtual environment
python -m venv venv

# Activate (Windows PowerShell)
.\venv\Scripts\Activate.ps1

# Confirm Python version
python --version
# Expected: Python 3.11.x
```

**Common failure points**
- `python` not found: use `python3` or confirm Python 3.11 is on PATH
- PowerShell execution policy blocks activation: run `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` first

---

### Step 0.2 — Install All Dependencies

```bash
pip install -r requirements.txt
```

**Full dependency list being installed (from `requirements.txt` in the audit):**
| Package | Version | Purpose |
|---------|---------|---------|
| `fastapi` | 0.115.0 | Web framework |
| `uvicorn[standard]` | 0.30.6 | ASGI server |
| `langchain` | 0.3.0 | LangChain base |
| `langgraph` | 0.2.20 | State graph orchestration |
| `langchain-anthropic` | 0.2.0 | LangChain Anthropic adapter |
| `faiss-cpu` | 1.8.0 | Vector similarity search |
| `sentence-transformers` | 3.0.1 | HuggingFace embedding model |
| `sqlalchemy` | 2.0.34 | ORM / SQLite |
| `pydantic` | 2.9.0 | Data validation |
| `pydantic-settings` | 2.5.0 | `.env` config loading |
| `python-jose[cryptography]` | 3.3.0 | JWT encode/decode |
| `passlib[bcrypt]` | 1.7.4 | Password hashing |
| `yfinance` | 0.2.43 | Live market data |
| `pdfplumber` | 0.11.4 | PDF text extraction |
| `python-dotenv` | 1.0.1 | `.env` loader |
| `anthropic` | 0.34.2 | Anthropic SDK |

**Expected output if passing**
```
Successfully installed fastapi-0.115.0 uvicorn-0.30.6 ...
```
No `ERROR` lines. No build failures.

**Common failure points**
- `faiss-cpu` install fails on Windows: requires Visual C++ Build Tools. Install from https://visualstudio.microsoft.com/visual-cpp-build-tools/
- `sentence-transformers` requires `torch` as a transitive dependency — this download can be large (~500MB). Allow time for it.
- `passlib` bcrypt backend: if `bcrypt` isn't compiled, install `bcrypt` separately: `pip install bcrypt`
- On ARM/M1 Macs (not applicable here since OS is Windows, but noting for reference): use `faiss-cpu` wheel from conda-forge

---

### Step 0.3 — Create `.env` from Template

```bash
# Windows PowerShell
Copy-Item .env.example .env
```

Then open `.env` and fill in:

```ini
DATABASE_URL=sqlite:///./copilot.db
JWT_SECRET=any-long-random-string-here
ANTHROPIC_API_KEY=sk-ant-...        # Required — fill in real key
ALPHA_VANTAGE_API_KEY=              # Leave blank for MVP (not used)
FINNHUB_API_KEY=                    # Leave blank for MVP (not used)
FMP_API_KEY=                        # Leave blank for MVP (not used)
VECTOR_STORE_PATH=./data/faiss_index
CORS_ORIGINS=http://localhost:3000
```

**Notes:**
- `ANTHROPIC_API_KEY` is the only mandatory external API key for MVP. Without it, every LLM call will raise an `AuthenticationError` at runtime.
- `ALPHA_VANTAGE_API_KEY`, `FINNHUB_API_KEY`, `FMP_API_KEY` appear in `config.py` but are not used anywhere in the current codebase — leave blank.
- `VECTOR_STORE_PATH` must match where `ingest.py` saves the FAISS index. The directory `./data/` does not exist yet — create it: `mkdir -p data`.

```bash
# Create data directory for FAISS index (Phase 6 will need it)
mkdir data
```

**Common failure points**
- `.env` not found: `pydantic-settings` will use defaults (empty API key) — app will start but LLM calls will fail with 401
- `JWT_SECRET` left as `change-me`: app will work locally but the default is insecure

---

### Step 0.4 — Verify Individual Dependency Imports

Run each check independently. If any fail, fix before moving to Phase 1.

```bash
# FastAPI + Pydantic
python -c "import fastapi, pydantic; print('FastAPI:', fastapi.__version__, '| Pydantic:', pydantic.__version__)"
# Expected: FastAPI: 0.115.0 | Pydantic: 2.9.0

# LangGraph + LangChain
python -c "import langgraph, langchain; print('LangGraph:', langgraph.__version__, '| LangChain:', langchain.__version__)"
# Expected: LangGraph: 0.2.20 | LangChain: 0.3.0

# Anthropic SDK
python -c "import anthropic; print('Anthropic:', anthropic.__version__)"
# Expected: Anthropic: 0.34.2

# SQLAlchemy
python -c "import sqlalchemy; print('SQLAlchemy:', sqlalchemy.__version__)"
# Expected: SQLAlchemy: 2.0.34

# FAISS
python -c "import faiss; print('FAISS index types available:', faiss.IndexFlatL2)"
# Expected: FAISS index types available: <class 'faiss.swigfaiss.IndexFlatL2'>

# HuggingFace sentence-transformers (triggers model download on first run)
python -c "from sentence_transformers import SentenceTransformer; print('sentence-transformers OK')"
# Expected: sentence-transformers OK
# Note: First run downloads ~90MB model. Allow 1-2 minutes.

# yfinance
python -c "import yfinance as yf; t = yf.Ticker('AAPL'); print('yfinance OK, name:', t.fast_info.get('exchange', 'connected'))"
# Expected: yfinance OK, name: NMS (or similar exchange code)

# JWT + passlib
python -c "from jose import jwt; from passlib.context import CryptContext; print('JWT + passlib OK')"
# Expected: JWT + passlib OK

# pdfplumber
python -c "import pdfplumber; print('pdfplumber OK')"
# Expected: pdfplumber OK

# pydantic-settings + dotenv
python -c "from app.config import settings; print('Config loaded. DB URL:', settings.database_url)"
# Expected: Config loaded. DB URL: sqlite:///./copilot.db
```

**Common failure points**
- Any `ModuleNotFoundError`: re-run `pip install -r requirements.txt` and confirm the venv is activated
- `faiss` import error on Windows: missing C++ runtime — install VS Build Tools
- `from app.config import settings` fails with `ModuleNotFoundError: No module named 'app'`: run from the `backend/` directory, or set `PYTHONPATH=.`

```bash
# If 'app' module not found, set PYTHONPATH
$env:PYTHONPATH = "."   # PowerShell
# Then re-run the config import test
```

---

### Step 0.5 — Verify Anthropic API Key Works

```bash
python -c "
from anthropic import Anthropic
from app.config import settings
client = Anthropic(api_key=settings.anthropic_api_key)
resp = client.messages.create(
    model='claude-sonnet-4-6',
    max_tokens=10,
    messages=[{'role':'user','content':'Say OK'}]
)
print('Anthropic API OK:', resp.content[0].text)
"
# Expected: Anthropic API OK: OK
```

**Common failure points**
- `AuthenticationError`: API key is wrong or missing in `.env`
- `RateLimitError`: quota exceeded on the API key
- `ConnectionError`: no internet access — check proxy / firewall

> **Do not proceed to Phase 1 until this test passes.** Every agent phase from Phase 1 onward depends on Anthropic API connectivity.

---

### Step 0.6 — Confirm the App Module is Importable (Pre-Import Check)

This test will fail (broken imports) but should fail at a specific, predictable line — confirming Phase 1's exact scope.

```bash
python -c "from app.main import app" 2>&1
# Expected failure (before Phase 1):
# ModuleNotFoundError: No module named 'app.agents.tools'
# (or similar import error from orchestrator.py)
```

**This error is expected at this stage.** Record the exact error message before moving on. Phase 1 fixes it.

---

**Completion criteria for Phase 0**
- [ ] `pip install -r requirements.txt` completes with no errors
- [ ] `.env` created with a valid `ANTHROPIC_API_KEY`
- [ ] `data/` directory created for FAISS index
- [ ] All Step 0.4 import checks pass
- [ ] Anthropic API test (Step 0.5) returns `OK`
- [ ] Import error from Step 0.6 is confirmed and matches `app.agents.tools` — not some other unexpected error

**Time estimate:** 30–45 minutes (longer if FAISS or `sentence-transformers` build/download is slow)

---

## Phase 1 — Fix Broken Imports (Critical Blocker)

**Objective**  
The application cannot start. `orchestrator.py` imports five tool functions from `app.agents.tools.*`, a package that does not exist. All those functions are already implemented in `app/tools/tools.py`. This phase simply corrects the import paths so the app can boot.

**Root cause summary (from audit)**  
- `orchestrator.py` lines 6–10: imports `fetch_market_data`, `calculate_financial_ratios`, `compare_companies`, `search_docs`, `check_memo` from `app.agents.tools.*`  
- `app/tools/tools.py` lines 3–5: imports those same names back from `app.agents.tools.*` (circular/broken self-reference)  
- No `app/agents/tools/` directory exists

**Files to change**
- `app/agents/orchestrator.py` — fix five `from app.agents.tools.*` → `from app.tools.tools import ...`
- `app/tools/tools.py` — remove the broken top-3-line imports (`from app.agents.tools.*`) and the duplicate `import uuid` / `from app.db.crud import create_memo` / `from app.models.db_models import Memo` block

**Dependencies**  
None — this is the foundation for every subsequent phase.

**Completion criteria**  
`uvicorn app.main:app --reload` starts without import errors.

**Verification tests**
```bash
# Start the server
cd backend
uvicorn app.main:app --reload --port 8000

# Health check
curl http://localhost:8000/health
# Expected: {"status":"ok"}

# Check OpenAPI schema loads (confirms all routers imported cleanly)
curl http://localhost:8000/docs
# Expected: 200 HTML page
```

**Expected output if passing**  
Server boots, no `ModuleNotFoundError`. `/health` returns `{"status":"ok"}`.

**Common failure points before moving on**
- If you see `ModuleNotFoundError: No module named 'app.agents.tools'` — import fix in orchestrator not saved
- If you see `ImportError` on `tools.py` — the internal self-referencing imports not cleaned up yet
- Run `python -c "from app.agents.orchestrator import run_agent"` from the `backend/` directory to isolate import chain before starting uvicorn

---

## Phase 2 — Initialize Database on Startup

**Objective**  
The SQLite database and tables must be created before any API calls are made. `session.py` has `init_db()` defined but it is never called. Without this, every DB operation will fail with "no such table."

**Files to change**
- `app/main.py` — call `init_db()` in a startup event or directly at module load (before router registration)

**Dependencies**  
Phase 1 complete (app must be importable).

**Completion criteria**  
`copilot.db` file exists after first server start; contains `users`, `memos`, `chat_messages` tables.

**Verification tests**
```bash
# After starting uvicorn, check the database was created
python -c "
import sqlite3
conn = sqlite3.connect('backend/copilot.db')
tables = conn.execute(\"SELECT name FROM sqlite_master WHERE type='table'\").fetchall()
print(tables)
conn.close()
"
# Expected: [('users',), ('memos',), ('chat_messages',)]
```

**Expected output if passing**  
All three tables present.

**Common failure points before moving on**
- If tables are missing: confirm `init_db()` is called before or at app startup, not in a deferred location
- If SQLAlchemy errors on `declarative_base` — check `db_models.py` import in `session.py`

---

## Phase 3 — Fix Authentication: Real DB Lookup

**Objective**  
`routes_auth.py` currently hardcodes `role = "analyst"` for every login. This means a manager can never authenticate. Replace with a real `User` table lookup and `verify_password` check.

**Files to change**
- `app/api/routes_auth.py` — add `db = Depends(get_db)`, query `User` by email, call `verify_password`, return the actual role from the DB record; raise 401 if not found or password wrong

**Dependencies**  
Phase 2 complete (tables must exist).

**Note on seeding**  
For MVP testing there are no users in the DB yet. A seed script or a one-time `POST /auth/register` (or a manual DB insert) is required to create at least one analyst and one manager user with hashed passwords. `security.hash_password` is already implemented for this purpose.

**Completion criteria**  
- `POST /auth/login` with correct credentials returns a token carrying the real role
- `POST /auth/login` with wrong credentials returns 401
- Manager user returns `role: manager` in token

**Verification tests**
```bash
# Seed a test user first (manual SQLite insert or seed script):
# INSERT INTO users VALUES ('u1','Priya Shah','analyst@test.com','<hashed_pw>','analyst');
# INSERT INTO users VALUES ('u2','David Ortega','manager@test.com','<hashed_pw>','manager');

# Login as analyst
curl -X POST "http://localhost:8000/auth/login?email=analyst@test.com&password=testpass"
# Expected: {"access_token":"<jwt>","role":"analyst"}

# Login as manager
curl -X POST "http://localhost:8000/auth/login?email=manager@test.com&password=testpass"
# Expected: {"access_token":"<jwt>","role":"manager"}

# Invalid credentials
curl -X POST "http://localhost:8000/auth/login?email=analyst@test.com&password=wrong"
# Expected: 401 Unauthorized
```

**Expected output if passing**  
Two valid JWTs, one per role.

**Common failure points before moving on**
- If 500 error: check `get_db` dependency is injected correctly in the login route
- If role still returns "analyst" for manager: the hardcoded line was not removed
- Decode the JWT at jwt.io to confirm `role` field matches DB record

---

## Phase 4 — Fix Memo Pipeline: Wire Persistence

**Objective**  
After the orchestrator synthesizes a memo (`state["memo_content"]`), the result is returned in-memory but never saved to the database. `routes_chat.py` returns `state.get("memo_id")` which is always `None`. This phase wires `draft_memo()` (already implemented in `tools.py`) into the `company_deep_dive` branch so the memo is persisted and the returned `memo_id` is real.

**Files to change**
- `app/agents/orchestrator.py` — after `synthesize_memo()` call in `node_route`, also call `draft_memo()` (pass `db` session). This requires either passing `db` into `run_agent()` or delegating persistence to the route layer after the graph completes
- `app/api/routes_chat.py` — replace `memo = db.query.__self__` with a real `db.query(Memo).filter(Memo.id == memo_id).first()`; after `run_agent`, call `draft_memo()` if `state["memo_content"]` is present and return the persisted `memo_id`

> **Design note:** The cleanest MVP approach is to do persistence in the route handler after `run_agent()` returns (not inside the graph node), so the graph stays stateless and the DB session isn't threaded through LangGraph state.

**Dependencies**  
Phase 2 (tables exist), Phase 3 (user auth token with real `user_id` available).

**Completion criteria**  
- A `POST /chat/research` with a "company deep dive" question creates a row in the `memos` table
- The response `memo_id` matches the DB row
- `GET /memos/queue` returns the persisted memo

**Verification tests**
```bash
# Get analyst token
TOKEN=$(curl -s -X POST "http://localhost:8000/auth/login?email=analyst@test.com&password=testpass" | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

# Submit a research question
curl -X POST http://localhost:8000/chat/research \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"session_id":"s1","message":"Should we invest in NVIDIA for the next 5 years?"}'
# Expected: {"trace":[...],"answer":"...","memo_id":"<uuid>","citations":[]}

# Confirm memo in DB
python3 -c "
import sqlite3
conn = sqlite3.connect('backend/copilot.db')
memos = conn.execute('SELECT id, ticker, status FROM memos').fetchall()
print(memos)
conn.close()
"
# Expected: [('<uuid>', 'NVDA', 'Draft')]
```

**Expected output if passing**  
`memo_id` is a real UUID; memo row exists in DB with status "Draft".

**Common failure points before moving on**
- If `memo_id` is `None`: `draft_memo()` not being called in the route
- If DB insert fails: check `author_id` FK — the user must exist in the `users` table first (Phase 3 seed)
- If orchestrator errors during `company_deep_dive`: confirm the LLM calls succeed (Anthropic API key in `.env`)

---

## Phase 5 — Fix Memo Submission and Manager Decision Workflow

**Objective**  
Complete the analyst submit → manager decide flow. Two specific placeholders remain:  
1. `memo_service.submit_memo()` contains `db.query.__self__` — never actually sets the memo status to "Pending Review"  
2. `routes_memos.py` calls `decide_memo()` which calls `update_memo_decision()` — this chain is implemented and should work, but the `require_role("manager")` gate needs a valid manager JWT

**Files to change**
- `app/services/memo_service.py` — replace `db.query.__self__` with `db.query(Memo).filter(Memo.id == memo_id).first()`; set `memo.status = "Pending Review"` and `db.commit()`
- `app/api/routes_memos.py` — wire submission: add a `POST /memos/{memo_id}/submit` endpoint (or wire submit through the existing chat route's `action` field)

**Dependencies**  
Phase 4 (memo must exist in DB before it can be submitted).

**Completion criteria**  
- Analyst can submit a memo → status changes to "Pending Review"
- `GET /memos/queue` (manager only) returns the memo
- Manager can POST approve/reject/revision → status changes to "Decided"

**Verification tests**
```bash
MEMO_ID="<uuid from phase 4>"

# Analyst submits memo
curl -X POST "http://localhost:8000/memos/$MEMO_ID/submit" \
  -H "Authorization: Bearer $ANALYST_TOKEN"
# Expected: 200, memo status → "Pending Review"

# Get manager token
MGR_TOKEN=$(curl -s -X POST "http://localhost:8000/auth/login?email=manager@test.com&password=testpass" | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

# Manager views queue
curl http://localhost:8000/memos/queue \
  -H "Authorization: Bearer $MGR_TOKEN"
# Expected: list with one memo, status "Pending Review"

# Manager approves
curl -X POST "http://localhost:8000/memos/$MEMO_ID/decision" \
  -H "Authorization: Bearer $MGR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"decision":"Approved"}'
# Expected: 200

# Confirm final status in DB
python3 -c "
import sqlite3
conn = sqlite3.connect('backend/copilot.db')
row = conn.execute('SELECT status, decision FROM memos WHERE id=?', ('$MEMO_ID',)).fetchone()
print(row)
conn.close()
"
# Expected: ('Decided', 'Approved')
```

**Expected output if passing**  
Status transitions work correctly: Draft → Pending Review → Decided/Approved.

**Common failure points before moving on**
- If analyst gets 403 on submit: confirm `can(role, "submit_memo")` returns True for "analyst" (it does per `rbac.py`)
- If manager gets 403 on queue or decision: JWT role field is not "manager" — re-check Phase 3
- If `update_memo_decision` throws on None: memo ID doesn't match DB row — confirm UUID from Phase 4

---

## Phase 6 — RAG: Add Sample Documents or Bypass

**Objective**  
The `rag/documents/` folder is empty. The `search_docs()` tool calls `get_vector_store()`, which tries to load a FAISS index from `./data/faiss_index`. If no index exists, the `company_deep_dive` intent will fail.

**Two options for MVP:**

**Option A (Recommended for fastest MVP):**  
Add at least one real PDF (e.g., NVIDIA 10-K excerpt) to `rag/documents/`, run `ingest.py` once to build the FAISS index, then all RAG calls work with real grounding.

**Option B (For smoke testing only):**  
Wrap `get_vector_store()` in a try/except so that if the index doesn't exist, `search_docs()` returns an empty list rather than crashing. This allows all other intents to work while RAG returns no documents.

**Files to change**
- `app/rag/vector_store.py` — add error handling if FAISS index path doesn't exist (Option B)
- Or: run `ingest.py` manually with sample PDFs (Option A)

**Dependencies**  
Phase 1 (app must import cleanly for ingest.py to run).

**Completion criteria**  
- `search_docs("NVIDIA AI strategy")` returns a list (empty or populated, not an exception)
- `company_deep_dive` intent completes without crashing

**Verification tests**
```bash
# Test the RAG call directly
python3 -c "
from app.tools.tools import search_docs
results = search_docs('NVIDIA revenue growth')
print(type(results), len(results))
"
# Expected: <class 'list'> 0 (or more if PDFs were ingested)

# Full deep-dive API call should now complete
curl -X POST http://localhost:8000/chat/research \
  -H "Authorization: Bearer $ANALYST_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"session_id":"s2","message":"Should we invest in NVIDIA for the next 5 years?"}'
# Expected: 200 with trace, answer, and memo_id
```

**Expected output if passing**  
No FAISS crash; `search_docs` returns list; full research response succeeds.

**Common failure points before moving on**
- FAISS `RuntimeError: could not load index` — add the try/except guard or run ingest first
- `HuggingFaceEmbeddings` slow first load (downloads model) — expected, not an error
- If Option A: confirm `vector_store_path` in `.env` matches where `ingest.py` saves the index

---

## Phase 7 — Memo-Aware Manager Follow-Up (Complete the Second Chat Route)

**Objective**  
`POST /chat/memo/{memo_id}/ask` contains `memo = db.query.__self__` — the memo is never actually fetched. This blocks the manager's contextual follow-up flow. Replace with a real DB query and confirm `run_memo_aware_agent(memo, message)` completes.

**Files to change**
- `app/api/routes_chat.py` — replace `memo = db.query.__self__` with `db.query(Memo).filter(Memo.id == memo_id).first()`; raise 404 if not found

**Dependencies**  
Phases 4 and 5 complete (memo must exist and be accessible).

**Completion criteria**  
Manager can ask a follow-up on an existing memo and gets a graded response back (either "context sufficient" or additional tool trace).

**Verification tests**
```bash
# Manager follow-up question on an existing approved/pending memo
curl -X POST "http://localhost:8000/chat/memo/$MEMO_ID/ask" \
  -H "Authorization: Bearer $MGR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"session_id":"s3","message":"What is the customer concentration risk here?"}'
# Expected: {"trace":[{"tool":"check_memo",...}],"answer":"...","memo_id":"<uuid>"}
```

**Expected output if passing**  
`trace` includes `check_memo` step; answer reflects memo content; no 500 error.

**Common failure points before moving on**
- If 404: memo_id doesn't match a DB row — verify with sqlite query
- If `AttributeError: 'NoneType' object has no attribute 'summary'` — memo not found, check query

---

## Phase 8 — Full End-to-End Smoke Test

**Objective**  
Run the complete analyst → manager → decision cycle in one test sequence without touching any source files.

**Dependencies**  
All Phases 1–7 complete.

**Completion criteria**  
All steps below return expected responses with no 5xx errors.

**Full sequence**
```bash
# Step 1: Analyst logs in
ANALYST_TOKEN=...

# Step 2: Analyst runs research
RES=$(curl -s -X POST http://localhost:8000/chat/research \
  -H "Authorization: Bearer $ANALYST_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"session_id":"e2e-1","message":"Should we invest in NVIDIA for the next 5 years?"}')
echo $RES | python3 -c "import sys,json; d=json.load(sys.stdin); print('memo_id:', d.get('memo_id'), 'trace_steps:', len(d.get('trace',[])))"
# Expected: memo_id: <uuid>, trace_steps: 6+

# Step 3: Analyst submits memo
MEMO_ID=<uuid from above>
curl -X POST "http://localhost:8000/memos/$MEMO_ID/submit" \
  -H "Authorization: Bearer $ANALYST_TOKEN"
# Expected: 200

# Step 4: Manager logs in
MGR_TOKEN=...

# Step 5: Manager views queue
curl http://localhost:8000/memos/queue \
  -H "Authorization: Bearer $MGR_TOKEN"
# Expected: list with memo status "Pending Review"

# Step 6: Manager asks follow-up
curl -X POST "http://localhost:8000/chat/memo/$MEMO_ID/ask" \
  -H "Authorization: Bearer $MGR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"session_id":"e2e-2","message":"What are the biggest risks?"}'
# Expected: 200 with trace + answer

# Step 7: Manager approves
curl -X POST "http://localhost:8000/memos/$MEMO_ID/decision" \
  -H "Authorization: Bearer $MGR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"decision":"Approved"}'
# Expected: 200

# Step 8: Confirm final DB state
python3 -c "
import sqlite3; conn = sqlite3.connect('backend/copilot.db')
print(conn.execute('SELECT ticker, status, decision FROM memos').fetchall())
conn.close()
"
# Expected: [('NVDA', 'Decided', 'Approved')]
```

---

## Placeholder Module Status Table

| Module | MVP Status | Implement When |
|--------|-----------|----------------|
| `app/mcp/client.py` | Intentionally empty | Post-MVP |
| `app/mcp/server.py` | Intentionally empty | Post-MVP |
| `app/evaluation/eval_pipeline.py` | Intentionally empty | Phase 3 of AGENTS.md priority |
| `app/evaluation/judge.py` | Intentionally empty | Phase 3 |
| `app/evaluation/prompts.py` | Intentionally empty | Phase 3 |
| `app/memory/chat_memory.py` | Intentionally empty | Phase 2 of AGENTS.md priority |
| `app/services/storage_service.py` | Intentionally empty | Post-MVP |
| `app/rag/retriever.py` | Intentionally empty | `vector_store.py` covers it |
| `app/agents/state.py` | Intentionally empty | Inline state in orchestrator |
| `app/tools/case_tool.py` | Intentionally empty | Post-MVP |
| `app/tools/comparision_tool.py` | Intentionally empty | All tools in `tools.py` |
| `app/tools/market_tools.py` | Intentionally empty | All tools in `tools.py` |
| `app/tools/memo_tool.py` | Intentionally empty | All tools in `tools.py` |
| `app/tools/rag_tool.py` | Intentionally empty | All tools in `tools.py` |
| `app/tools/ratios_tool.py` | Intentionally empty | All tools in `tools.py` |

---

## Day-by-Day Estimate

| Phase | Estimated Time | Risk |
|-------|---------------|------|
| Phase 1: Fix imports | 30 min | Low — mechanical find/replace |
| Phase 2: Init DB | 15 min | Low |
| Phase 3: Auth fix + seed | 1 hour | Medium — requires seed data |
| Phase 4: Memo persistence | 1–2 hours | Medium — route/graph boundary |
| Phase 5: Submit/decide | 1 hour | Low — logic already written |
| Phase 6: RAG bypass/ingest | 1–2 hours | Medium — model download |
| Phase 7: Manager follow-up | 30 min | Low |
| Phase 8: End-to-end test | 30 min | Low if phases clean |
| **Total** | **~7–9 hours** | **~1.5 working days** |

---

## Final End-to-End Integration Checklist: Backend → API → Frontend

> These are the pre-conditions the frontend team (or Phase 4 of AGENTS.md priority) needs to verify before connecting the Next.js frontend to the FastAPI backend.

### Backend Must Be Passing
- [ ] `GET /health` returns `{"status":"ok"}`
- [ ] `POST /auth/login` returns `{"access_token":"...","role":"analyst"}` for analyst user
- [ ] `POST /auth/login` returns `{"access_token":"...","role":"manager"}` for manager user
- [ ] `POST /auth/login` with bad credentials returns 401
- [ ] `POST /chat/research` with analyst JWT returns `trace`, `answer`, non-null `memo_id`
- [ ] `POST /memos/{id}/submit` with analyst JWT changes memo status to "Pending Review"
- [ ] `GET /memos/queue` with manager JWT returns list of memos
- [ ] `POST /chat/memo/{id}/ask` with manager JWT returns trace + answer
- [ ] `POST /memos/{id}/decision` with manager JWT and `{"decision":"Approved"}` updates status
- [ ] All of the above return 401 with no token, 403 with wrong role

### API Contract Must Match Frontend Expectations
- [ ] `ChatResponse` schema: `trace` is `List[TraceStep]`, `answer` is `str`, `memo_id` is `str|null`
- [ ] `TraceStep` schema: `tool: str`, `input: dict`, `output: dict|null`
- [ ] CORS origin `http://localhost:3000` is in `settings.cors_origins`

### Frontend Connection Steps (sequence, not code)
1. Replace prototype's `buildResponse()` / `askInto()` with real `fetch()` calls to `POST /chat/research`
2. Map `state.trace` from the API response to the frontend's `TraceList` renderer
3. Replace `submitMemo()` frontend function with `POST /memos/{id}/submit` call
4. Replace `queue` state seed (`QUEUE_SEED`) with a `GET /memos/queue` call on manager workspace mount
5. Replace `handleDecision()` with `POST /memos/{id}/decision` call
6. Add `Authorization: Bearer <token>` header from local auth state to all requests
7. Store and refresh JWT on login; redirect to persona select on 401

### Known Frontend Risk
The frontend `ChatResponse` consumer expects `trace` as a list of short display strings. The backend `ChatResponse.trace` is `List[TraceStep]` (structured objects with `tool`, `input`, `output` fields). The frontend `TraceList` component will need to be updated to render structured steps, or the route must flatten the trace to strings before returning. Per AGENTS.md §3: "preferred — don't re-flatten to strings if you don't have to."

# ARCHITECTURE.md — Investment Committee Copilot

This document describes the current backend architecture, implementation
status, module responsibilities, known gaps, and the target MVP.

Unlike AGENTS.md (which describes the product and intended behavior),
this file documents the actual implementation state of the repository.

---

# 1. High-Level Architecture

Frontend (Prototype)
        │
        ▼
FastAPI Backend
        │
        ▼
Authentication + RBAC
        │
        ▼
LangGraph Orchestrator
        │
 ┌──────┼──────────────┐
 │      │              │
 ▼      ▼              ▼
Intent Entity      Tool Routing
LLM    Extraction
        │
        ▼
Tools
├── Market Data
├── Financial Ratios
├── Company Comparison
└── RAG Retrieval
        │
        ▼
Memo Synthesizer
        │
        ▼
Investment Memo
        │
        ▼
Human Review Workflow
        │
        ▼
Approved / Rejected / Revision Requested

---

# 2. Current Implementation Status

## Backend

| Component | Status |
|-----------|--------|
| FastAPI Application | ✅ Implemented |
| API Routing | ✅ Implemented |
| LangGraph Orchestrator | ✅ Implemented |
| Intent Classification | ✅ Implemented |
| Entity Extraction | ✅ Implemented |
| Memo Synthesizer | ✅ Implemented |
| SQLAlchemy Models | ✅ Implemented |
| RBAC | ✅ Implemented |
| JWT Utilities | ✅ Implemented |
| SQLite | ✅ Implemented |
| RAG Ingestion | ✅ Implemented |
| Vector Store | ✅ Implemented |
| Tool Functions | ✅ Implemented |
| CRUD Layer | Partial |
| Memo Workflow | Partial |
| Authentication | Partial |
| Frontend Integration | Not Started |
| Agent Evaluation | Folder Exists |
| Chat Memory | Folder Exists |
| MCP Integration | Placeholder |
| Persistent Storage Service | Placeholder |

---

# 3. Repository Structure

app/

agents/
- intent_classifier.py
- entity_extractor.py
- memo_synthesizer.py
- orchestrator.py
- llm_client.py

api/
- routes_auth.py
- routes_chat.py
- routes_memos.py

core/
- security.py
- rbac.py

db/
- session.py
- crud.py

evaluation/
- evaluation pipeline (placeholder)

memory/
- short-term conversation memory (placeholder)

mcp/
- future MCP integration

models/
- SQLAlchemy models
- Pydantic schemas

rag/
- document ingestion
- vector store
- retriever

services/
- memo service
- storage service

tools/
- market data
- ratios
- comparison
- memo
- RAG

---

# 4. Current Request Flow

User Request

↓

FastAPI Route

↓

Authentication

↓

Role Validation

↓

LangGraph

↓

Intent Classification

↓

Entity Extraction

↓

Tool Selection

↓

Tool Execution

↓

Memo Synthesis

↓

API Response

Manager-only actions continue through:

↓

Review Queue

↓

Approve / Reject / Revision

---

# 5. Current Known Issues

## Broken Imports

The LangGraph orchestrator currently references tool modules that do not
exist in the expected locations. Tool implementations are present but are
not wired correctly.

---

## Placeholder Database Logic

Several CRUD operations still contain placeholder implementations and
must be connected to SQLAlchemy queries.

---

## Empty Modules

The following modules currently exist as placeholders:

- Evaluation
- Memory
- MCP
- Storage Service
- Retriever
- Agent State

---

## Frontend

The existing frontend is a React prototype.

It demonstrates the intended UX but does not communicate with the FastAPI
backend.

---

# 6. Evaluation Strategy

The developer evaluation pipeline will be implemented after the core MVP.

Initial evaluation metrics:

- Intent Classification Accuracy
- Tool Selection Accuracy
- Faithfulness (Grounded Responses)

These metrics are intended for development and testing only and are not
exposed to end users.

---

# 7. Memory

The first MVP will use short-term conversation memory only.

Memory will be scoped to the active research session and will maintain:

- conversation history
- previous tool outputs
- retrieved evidence
- generated memo context

Long-term user memory is outside the MVP scope.

---

# 8. Source Priority

When conflicting information exists, sources are prioritized in the
following order:

1. SEC Filings (10-K / 10-Q / 8-K)
2. SEC Company Facts API
3. Company Investor Relations
4. Earnings Call Transcripts
5. Live Market Data

If conflicting evidence cannot be resolved, the generated memo should
explicitly surface the discrepancy rather than choosing one source
without explanation.

---

# 9. Target MVP

The first working MVP should support the complete analyst workflow.

Research Question

↓

Intent Classification

↓

Entity Extraction

↓

Tool Selection

↓

RAG Retrieval

↓

Financial Analysis

↓

Investment Memo Generation

↓

Save Memo

↓

Manager Review

↓

Approve / Reject / Request Revision

Once this flow is stable and tested, additional capabilities such as
memory, evaluation dashboards, MCP integration, and advanced data sources
can be added incrementally.


```
---
config:
  layout: elk
---
flowchart TD

%%================ USERS =================

A["Investment Analyst"]
M["Investment Manager"]

A --> UI
M --> UI

%%================ FRONTEND =================

UI["Investment Committee Copilot<br/>Chat • Investment Workspace • Review Queue"]

UI --> API

%%================ BACKEND =================

API["FastAPI Backend"]

API --> AUTH["Authentication + Role-Based Access"]

AUTH --> GRAPH["LangGraph Orchestrator"]

%%================ PERSONA INTENTS =================

GRAPH --> ROLE{"User Role"}

ROLE -->|Analyst| ANALYST["Intent Classification<br/><br/>• Analyze Company<br/>• Compare Competitors<br/>• Generate Investment Memo"]
ROLE -->|Manager| MANAGER["Intent Classification<br/><br/>• Review Pending Memo<br/>• Ask Follow-up Questions<br/>• Approve / Reject Recommendation"]

%%================ TOOLS =================

ANALYST --> RAG
ANALYST --> TOOL_API
ANALYST --> TOOL_RATIO
ANALYST --> TOOL_COMPARE

MANAGER --> TOOL_CASE
MANAGER --> RAG

RAG["RAG Knowledge Base"]

RAG --> KB["10-K Reports<br/>Annual Reports<br/>SEC Filings<br/>Earnings Calls"]

TOOL_API["Tool<br/>fetch_market_data()"]

TOOL_RATIO["Tool<br/>calculate_financial_ratios()"]

TOOL_COMPARE["Tool<br/>compare_companies()"]

TOOL_CASE["Tool<br/>load_investment_case()"]

TOOL_API --> MARKET

MARKET["Yahoo Finance API"]

%%================ MERGE =================

KB --> THINK
MARKET --> THINK
TOOL_RATIO --> THINK
TOOL_COMPARE --> THINK
TOOL_CASE --> THINK

%%================ AGENT =================

THINK["LLM Reasoning<br/><br/>Synthesize Evidence<br/>Assess Risks<br/>Generate Insights<br/>Draft Investment Memo"]

THINK --> CASE["Investment Case<br/><br/>Status:<br/>Draft → Under Review"]

%%================ AGENT EVALUATION =================

CASE --> EVAL["Agent Evaluation<br/><br/>• Intent Classification Accuracy<br/>• Tool Selection Accuracy<br/>• Faithfulness (Grounding)"]

%%================ APPROVAL =================

EVAL --> STATE{"State-Changing Action?"}

STATE -->|Read-only| RESPONSE

STATE -->|Submit Memo| MANAGER2
STATE -->|Approve Recommendation| MANAGER2
STATE -->|Request Revision| MANAGER2

MANAGER2["Investment Manager"]

MANAGER2 -->|Approve| APPROVED["Case Status<br/>Approved"]

MANAGER2 -->|Reject| REJECTED["Case Status<br/>Rejected"]

MANAGER2 -->|Request Revision| REVISION["Case Status<br/>Revision Requested"]

REVISION --> ANALYST2["Investment Analyst"]

ANALYST2 --> RESUBMIT["Resubmit Investment Memo"]

RESUBMIT --> MANAGER2

APPROVED --> RESPONSE
REJECTED --> RESPONSE

%%================ OUTPUT =================

RESPONSE["Final Response<br/><br/>• Executive Summary<br/>• Financial Metrics<br/>• Competitor Analysis<br/>• Risk Assessment<br/>• Evidence & Citations<br/>• AI Recommendation"]

%%================ COLORS =================

classDef persona fill:#E3F2FD,stroke:#1565C0,stroke-width:2,color:#000
classDef frontend fill:#FFF8E1,stroke:#F9A825,stroke-width:2,color:#000
classDef backend fill:#E8F5E9,stroke:#2E7D32,stroke-width:2,color:#000
classDef rag fill:#EDE7F6,stroke:#6A1B9A,stroke-width:2,color:#000
classDef tool fill:#F3E5F5,stroke:#8E24AA,stroke-width:2,color:#000
classDef api fill:#E0F7FA,stroke:#00838F,stroke-width:2,color:#000
classDef llm fill:#FFF3E0,stroke:#EF6C00,stroke-width:2,color:#000
classDef approval fill:#FFEBEE,stroke:#C62828,stroke-width:2,color:#000

class A,M persona
class UI frontend
class API,AUTH,GRAPH,ROLE,ANALYST,MANAGER backend
class RAG,KB rag
class TOOL_API,TOOL_RATIO,TOOL_COMPARE,TOOL_CASE tool
class MARKET api
class THINK,CASE,EVAL,RESPONSE llm
class STATE,APPROVED,REJECTED,REVISION approval
class A,M,ANALYST2,MANAGER2 persona

```
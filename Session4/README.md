```# Session 4 — RAG and tool-driven Claude workflows

One-line description of this exercise.

## Objective
Summarize the Session 4 exercises covering local vector stores, tool schemas, and Claude tool invocation.

## Concepts

### Retrieval-augmented generation (RAG)
- Definition: Combining document retrieval with language model generation.
- Purpose: Ground generated answers in relevant text chunks.
- Why it is used here: Session 4 uses a local vector store and retrieval tool for policy questions.
- Common use cases: document QA, policy lookup, and knowledge-grounded responses.

### Tool calling
- Definition: Exposing Python functions to a model using structured tool schemas.
- Purpose: Enable Claude to perform actions by calling external code.
- Why it is used here: The folder includes workflows where Claude chooses tools, receives results, and continues.
- Common use cases: agent orchestration, function execution, and multi-step reasoning.

### Vector database
- Definition: A datastore for embedding vectors optimized for nearest-neighbor search.
- Purpose: Find semantically similar text quickly.
- Why it is used here: `01_local_vectorDB` stores PTO policy chunks for semantic retrieval.
- Common use cases: semantic search, RAG retrieval, and document indexing.

## Workflow
1. Build a vector store from policy text and retrieve similar chunks.
2. Load structured employee and leave data from JSON.
3. Define tool schemas for leave balance, leave requests, and custom actions.
4. Run a full invoke loop where Claude may call tools.
5. Save outputs for evaluation.

## Files
- `01_local_vectorDB/README.md`: Notes for local vector store and retrieval.
- `01_local_vectorDB/local_vectorDB.py`: Builds embeddings and queries a local ChromaDB collection.
- `02_load_data_define_tools/README.md`: Notes for JSON data loading and tool schema definition.
- `02_load_data_define_tools/load_data.py`: Loads employee, balance, and leave request data.
- `02_load_data_define_tools/define_tools.py`: Defines tool metadata and function mapping.
- `02_load_data_define_tools/*.json`: Static datasets for the tool examples.
- `03_full_invoke_cycle/README.md`: Notes for the full model/tool invoke loop.
- `03_full_invoke_cycle/full_invoke_cycle.py`: Runs Claude with tool-calling and tool result loops.
- `04_custom_tool/README.md`: Notes for adding a custom tool.
- `04_custom_tool/custom_tool.py`: Extends the tool registry with a cancel leave request tool.
- `05_rag_as_tool/README.md`: Notes for treating retrieval as a tool.
- `05_rag_as_tool/rag_tool.py`: Implements retrieval and tool schemas for RAG.

## Setup
- Required libraries: `chromadb`, `anthropic`, `sentence-transformers`, `python-dotenv`.
- Required model: `all-MiniLM-L6-v2` for embeddings.
- Required files: `employees.json`, `balances.json`, `requests.json`.
- Required API: Anthropic Claude credentials.
```
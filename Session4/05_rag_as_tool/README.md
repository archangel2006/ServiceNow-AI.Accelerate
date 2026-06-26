# Session 4.5 — RAG as a tool

One-line description of this exercise.

## Objective
Demonstrate turning retrieval-augmented generation into a callable tool for a Claude agent.

## Concepts

### Retrieval-augmented generation (RAG)
- Definition: Combining retrieval of relevant documents with model generation.
- Purpose: Provide grounded answers using external text chunks.
- Why it is used here: `rag_tool.py` exposes policy search as a tool for Claude.
- Common use cases: document QA, policy lookup, and knowledge-grounded agents.

### Search policy tool
- Definition: A function that queries the vector store for relevant chunks.
- Purpose: Give the model access to semantically relevant context.
- Why it is used here: `search_policy` returns matching chunks for PTO policy questions.
- Common use cases: context retrieval, citation support, and dynamic knowledge access.

## Workflow
1. Initialize ChromaDB and Anthropic clients.
2. Build embeddings for policy chunks and store them in a local vector collection.
3. Load static employee and leave data.
4. Define tool schemas including `search_policy`.
5. Use the model to call tools backed by retrieval and data lookups.

## Files
- `rag_tool.py`: Implements tool schemas and retrieval functions for a Claude agent.
- `output.txt`: Output file showing the result of invoking the tool flow.

## Setup
- Required libraries: `chromadb`, `anthropic`, `sentence-transformers`, `python-dotenv`.
- Required model: `all-MiniLM-L6-v2` for embeddings.
- Required API: Anthropic Claude credentials.
- Required data: `employees.json`, `balances.json`, `requests.json` from the shared folder.

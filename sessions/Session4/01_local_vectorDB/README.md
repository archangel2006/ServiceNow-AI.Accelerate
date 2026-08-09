# Session 4.1 — Local vector database and retrieval

One-line description of this exercise.

## Objective
Demonstrate building a local vector database, chunking text, generating embeddings, and retrieving relevant document sections.

## Concepts

### Vector database
- Definition: A database optimized for storing and querying vector embeddings.
- Purpose: Retrieve semantically similar text based on embedding similarity.
- Why it is used here: `local_vectorDB.py` stores policy chunks and searches them by semantic query.
- Common use cases: semantic search, RAG, and document retrieval.

### Embeddings
- Definition: Numeric vector representations of text.
- Why embeddings are required: They let the model compare meaning rather than exact words.
- Example: `SentenceTransformerEmbeddingFunction` creates vectors for policy sections.

### Chunking
- Definition: Splitting long text into smaller pieces.
- Why chunking improves retrieval: Smaller chunks yield more precise matches and avoid truncation.
- Example: The PTO policy is split by blank lines into reusable sections.

## Workflow
1. Initialize ChromaDB client and Anthropic client.
2. Define a sentence-transformer embedding function.
3. Split the policy text into chunks.
4. Upsert chunks into the vector collection.
5. Query the collection for relevant chunks.
6. Save retrieved results to `output1.txt`.

## Files
- `local_vectorDB.py`: Builds a local Chroma vector store and runs a retrieval query.
- `rag_test.py`: Placeholder or test file for validating RAG behavior.
- `output1.txt` / `output2.txt`: Saved retrieval outputs.

## Setup
- Required libraries: `chromadb`, `anthropic`, `sentence-transformers` runtime support, `python-dotenv`.
- Required models: `all-MiniLM-L6-v2` for embeddings.
- Required APIs: Anthropic API key if generating responses from Claude.

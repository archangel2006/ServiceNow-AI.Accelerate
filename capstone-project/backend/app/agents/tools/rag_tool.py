from app.rag.vector_store import get_vector_store

# tool: retrieve grounding passages from filings / transcripts -------------
def search_docs(query: str, k: int = 4) -> list[dict]:
    store = get_vector_store()
    results = store.similarity_search_with_score(query, k=k)
    return [
        {"text": doc.page_content, "source": doc.metadata.get("source"), "score": score}
        for doc, score in results
    ]

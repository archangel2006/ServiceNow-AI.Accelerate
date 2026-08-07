# app/rag/retriever.py

from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from app.config import settings

_store = None


def _get_store():
    global _store

    if _store is None:
        print("Loading FAISS index from:", settings.vector_store_path)

        embeddings = HuggingFaceEmbeddings(
            model_name="all-MiniLM-L6-v2"
        )

        _store = FAISS.load_local(
            settings.vector_store_path,
            embeddings,
            allow_dangerous_deserialization=True
        )

        print("FAISS loaded successfully")

    return _store


def retrieve(
    query: str,
    company: str | None = None,
    doc_type: str | None = None,
    top_k: int = 4
) -> list[dict]:

    print("\nQUERY:", query)
    print("COMPANY FILTER:", company)
    print("DOC TYPE FILTER:", doc_type)

    store = _get_store()

    fetch_k = top_k * 10 if (company or doc_type) else top_k
    fetch_k = min(fetch_k, 100)

    print("Fetching:", fetch_k, "documents")

    results = store.similarity_search_with_score(query, k=fetch_k)

    print("FAISS returned:", len(results))

    filtered = []

    for doc, score in results:
        print(
            "FOUND:",
            doc.metadata.get("company"),
            "|",
            doc.metadata.get("doc_type"),
            "| score:",
            score
        )

        meta = doc.metadata

        if company and meta.get("company", "").upper() != company.upper():
            print("  ❌ removed by company filter")
            continue

        if doc_type and doc_type.lower() not in meta.get("doc_type", "").lower():
            print("  ❌ removed by doc_type filter")
            continue

        print("  ✅ kept")

        filtered.append({
            "text": doc.page_content,
            "metadata": meta,
            "score": float(score)
        })

        if len(filtered) >= top_k:
            break

    print("FINAL RESULTS:", len(filtered))

    return filtered


def format_citation(metadata: dict) -> str:
    return f"{metadata.get('company')} {metadata.get('doc_type')}, {metadata.get('section')}"
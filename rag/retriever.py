"""Query the Chroma collection for relevant chunks."""

import chromadb

_COLLECTION = None


def _get_collection():
    global _COLLECTION
    if _COLLECTION is None:
        client = chromadb.PersistentClient(path="./chroma_db")
        _COLLECTION = client.get_or_create_collection(name="survey_knowledge")
    return _COLLECTION


def retrieve(query: str, k: int = 4) -> list[dict]:
    """Return up to k relevant chunks for a query."""
    col = _get_collection()
    if col.count() == 0:
        return [{"source": "system",
                 "text": "Knowledge base empty. Run `python -m rag.ingest`."}]

    res = col.query(query_texts=[query], n_results=k)
    docs = res.get("documents", [[]])[0]
    metas = res.get("metadatas", [[]])[0]
    return [
        {"source": (m or {}).get("source", "unknown"), "text": d}
        for d, m in zip(docs, metas)
    ]
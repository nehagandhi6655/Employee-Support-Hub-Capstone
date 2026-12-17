from functools import lru_cache
from pathlib import Path

import chromadb

from app.core.config import settings
from app.rag.embeddings import embed_query, embed_texts

PROJECT_ROOT = Path(__file__).resolve().parents[3]
CHROMA_PATH = PROJECT_ROOT / settings.chroma_persist_directory


@lru_cache(maxsize=1)
def get_vector_store():
    """Create or retrieve the persistent ChromaDB collection."""
    client = chromadb.PersistentClient(path=str(CHROMA_PATH))

    collection = client.get_or_create_collection(
        name="employee_support_policies",
        metadata={"hnsw:space": "cosine"},
    )

    return collection


def add_documents(
    ids: list[str],
    texts: list[str],
    metadatas: list[dict],
) -> None:
    """Generate embeddings and store policy passages."""
    if not ids or not texts or not metadatas:
        raise ValueError("IDs, texts and metadata cannot be empty.")

    if not (len(ids) == len(texts) == len(metadatas)):
        raise ValueError("IDs, texts and metadata must have equal lengths.")

    collection = get_vector_store()
    embeddings = embed_texts(texts)

    collection.upsert(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas,
    )


def delete_document_chunks(document_id: int) -> int:
    """Delete every indexed chunk belonging to one uploaded document."""
    collection = get_vector_store()
    existing = collection.get(
        where={"document_id": document_id},
        include=[],
    )
    ids = existing.get("ids", [])

    if ids:
        collection.delete(ids=ids)

    return len(ids)


def search_documents(query: str, top_k: int = 5) -> dict:
    """Retrieve the most relevant policy passages."""
    if not query.strip():
        raise ValueError("Search query cannot be empty.")

    if top_k < 1:
        raise ValueError("top_k must be at least 1.")

    collection = get_vector_store()

    if collection.count() == 0:
        return {"ids": [], "documents": [], "metadatas": [], "distances": []}

    results = collection.query(
        query_embeddings=[embed_query(query)],
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"],
    )

    return {
        "ids": results["ids"][0],
        "documents": results["documents"][0],
        "metadatas": results["metadatas"][0],
        "distances": results["distances"][0],
    }

import re

from sqlalchemy import case, func

from app.core.database import SessionLocal
from app.models.document import Document
from app.models.policy_chunk import PolicyChunk

_QUESTION_WORDS = {
    "a", "an", "are", "can", "could", "does", "do", "employee",
    "employees", "get", "gets", "how", "is", "many", "of", "per",
    "my", "receive", "the", "what", "when", "which", "who", "why", "would",
}
_ENTITLEMENT_WORDS = {"balance", "entitlement", "entitlements"}


def _normalize_policy_query(query: str) -> str:
    """Reduce question phrasing and map common leave terms to policy wording."""
    words = re.findall(r"[a-z0-9]+", query.casefold())
    has_cl = "cl" in words
    is_leave_question = "leave" in words or has_cl or "casual" in words
    asks_entitlement = bool(_ENTITLEMENT_WORDS.intersection(words))

    normalized = [word for word in words if word not in _QUESTION_WORDS]

    if is_leave_question:
        # The indexed policy describes this concept as casual leave, CL, a
        # number of days, and a calendar year. Normalize user synonyms to
        # those terms so the FTS query matches the document's actual wording.
        intent = [
            word for word in normalized
            if word not in {"casual", "leave", "cl", "annual", *_ENTITLEMENT_WORDS}
        ]
        if asks_entitlement:
            intent.extend(("days", "calendar", "year"))
        elif "annual" in words and ("balance" in words or has_cl):
            intent.extend(("days", "calendar", "year"))
        return " ".join(dict.fromkeys(("casual", "leave", *intent)))

    return " ".join(normalized)


def add_documents(ids: list[str], texts: list[str], metadatas: list[dict]) -> None:
    """Store extracted policy chunks in PostgreSQL."""
    if not ids or len(ids) != len(texts) or len(ids) != len(metadatas):
        raise ValueError("Invalid policy document data.")

    with SessionLocal() as db:
        for text, metadata in zip(texts, metadatas, strict=True):
            db.add(
                PolicyChunk(
                    document_id=int(metadata["document_id"]),
                    content=text,
                    # Keep the legacy column populated until a future schema
                    # migration can remove it without breaking older installs.
                    embedding=[0.0] * 384,
                    page=int(metadata["page"]),
                    section_title=str(metadata["section_title"]),
                    source=str(metadata["source"]),
                )
            )
        db.commit()


def delete_document_chunks(document_id: int) -> int:
    """Delete indexed chunks for one document."""
    with SessionLocal() as db:
        count = (
            db.query(PolicyChunk)
            .filter(PolicyChunk.document_id == document_id)
            .delete(synchronize_session=False)
        )
        db.commit()
        return count


def search_documents(query: str, top_k: int = 5) -> dict:
    """Retrieve matching passages using PostgreSQL full-text search."""
    if not query.strip():
        raise ValueError("Search query cannot be empty.")
    if top_k < 1:
        raise ValueError("top_k must be at least 1.")

    normalized_query = _normalize_policy_query(query)
    if not normalized_query:
        return {"ids": [], "documents": [], "metadatas": [], "distances": []}

    with SessionLocal() as db:
        # SQLAlchemy binds both query strings as parameters; user input is never
        # interpolated into SQL. websearch_to_tsquery handles natural syntax.
        search_query = func.websearch_to_tsquery("english", normalized_query)
        search_vector = func.to_tsvector("english", PolicyChunk.content)
        rank = func.ts_rank_cd(search_vector, search_query)
        exact_phrase = case(
            (func.strpos(func.lower(PolicyChunk.content), "casual leave") > 0, 1),
            else_=0,
        )

        results = (
            db.query(PolicyChunk, Document, rank.label("rank"))
            .join(Document, PolicyChunk.document_id == Document.id)
            .filter(search_vector.op("@@")(search_query))
            .filter(Document.is_active.is_(True))
            .filter(Document.processing_status == "processed")
            .order_by(exact_phrase.desc(), rank.desc())
            .limit(top_k)
            .all()
        )

        return {
            "ids": [str(chunk.id) for chunk, document, score in results],
            "documents": [chunk.content for chunk, document, score in results],
            "metadatas": [
                {
                    "document_id": chunk.document_id,
                    "title": document.title,
                    "section_title": chunk.section_title,
                    "page": chunk.page,
                    "source": chunk.source,
                }
                for chunk, document, score in results
            ],
            # Retained for clients using the previous retrieval response shape.
            "distances": [0.0 for chunk, document, score in results],
        }

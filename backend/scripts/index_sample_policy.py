import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.rag.document_processor import process_pdf
from app.rag.vector_store import add_documents, get_vector_store

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PDF_PATH = PROJECT_ROOT / "data" / "sample_policies" / "sample_leave_policy.pdf"


def main():
    print("Indexing section-based policy documents...")

    collection = get_vector_store()

    old_ids = collection.get(
        where={"source": "sample_leave_policy.pdf"},
        include=[],
    )["ids"]

    if old_ids:
        collection.delete(ids=old_ids)
        print("Old records removed:", len(old_ids))

    chunks = process_pdf(PDF_PATH)

    ids = []
    texts = []
    metadatas = []

    for item in chunks:
        ids.append(
            f"leave_policy_section_{item['section']}_chunk_{item['chunk']}"
        )

        texts.append(item["text"])

        metadatas.append({
            "title": item["title"],
            "page": item["page"],
            "section": item["section"],
            "section_title": item["section_title"],
            "chunk": item["chunk"],
            "source": PDF_PATH.name,
        })

    add_documents(ids, texts, metadatas)

    print("\nIndexing completed!")
    print("New chunks:", len(chunks))
    print("Total ChromaDB records:", collection.count())

    print("\nIndexed sections:")
    for item in chunks:
        print(
            f"Section {item['section']}: "
            f"{item['section_title']} | Page {item['page']}"
        )


if __name__ == "__main__":
    main()

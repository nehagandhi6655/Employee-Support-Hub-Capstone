import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.database import SessionLocal
from app.models.document import Document
from app.rag.document_processor import process_pdf
from app.rag.vector_store import add_documents, delete_document_chunks

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PDF_PATH = PROJECT_ROOT / "data" / "sample_policies" / "sample_leave_policy.pdf"


def main() -> None:
    with SessionLocal() as db:
        document = (
            db.query(Document)
            .filter(Document.original_filename == PDF_PATH.name)
            .order_by(Document.id.desc())
            .first()
        )
        if document is None:
            raise SystemExit("Upload the sample PDF through the admin document API first.")
        document_id = document.id

    chunks = process_pdf(PDF_PATH)
    if not chunks:
        raise SystemExit("No usable text was extracted from the sample PDF.")

    delete_document_chunks(document_id)
    add_documents(
        ids=[f"document_{document_id}_chunk_{index}" for index in range(len(chunks))],
        texts=[item["text"] for item in chunks],
        metadatas=[
            {
                "document_id": document_id,
                "page": item["page"],
                "section_title": item["section_title"],
                "source": PDF_PATH.name,
            }
            for item in chunks
        ],
    )
    with SessionLocal() as db:
        document = db.get(Document, document_id)
        document.processing_status = "processed"
        db.commit()
    print(f"Indexed {len(chunks)} chunks for document {document_id}.")


if __name__ == "__main__":
    main()

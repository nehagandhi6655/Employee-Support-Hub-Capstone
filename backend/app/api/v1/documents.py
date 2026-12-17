import logging
from pathlib import Path
from uuid import uuid4

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile,
    status,
)
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_admin
from app.models.document import Document
from app.models.user import User
from app.rag.document_processor import process_pdf
from app.rag.vector_store import add_documents, delete_document_chunks

router = APIRouter(tags=["Document Management"])
logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[4]
UPLOAD_DIRECTORY = PROJECT_ROOT / "data" / "uploads"

MAX_FILE_SIZE = 10 * 1024 * 1024
CHUNK_SIZE = 1024 * 1024


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_document(
    title: str = Form(..., min_length=2, max_length=200),
    file: UploadFile = File(...),
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is required.",
        )

    if Path(file.filename).suffix.lower() != ".pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported.",
        )

    if file.content_type not in ("application/pdf", "application/octet-stream"):
        raise HTTPException(
            status_code=400,
            detail="Invalid file content type.",
        )

    UPLOAD_DIRECTORY.mkdir(parents=True, exist_ok=True)

    stored_filename = f"{uuid4().hex}.pdf"
    destination = UPLOAD_DIRECTORY / stored_filename

    total_size = 0

    try:
        with destination.open("wb") as output_file:
            while True:
                chunk = await file.read(CHUNK_SIZE)

                if not chunk:
                    break

                total_size += len(chunk)

                if total_size > MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail="File exceeds the 10 MB upload limit.",
                    )

                output_file.write(chunk)

        if total_size == 0:
            raise HTTPException(
                status_code=400,
                detail="Uploaded PDF is empty.",
            )

        with destination.open("rb") as uploaded_pdf:
            if uploaded_pdf.read(5) != b"%PDF-":
                raise HTTPException(
                    status_code=400,
                    detail="The uploaded file is not a valid PDF.",
                )

        from pypdf import PdfReader

        reader = PdfReader(str(destination))

        if reader.is_encrypted:
            raise HTTPException(
                status_code=400,
                detail="Password-protected PDFs are not supported.",
            )

        if len(reader.pages) == 0:
            raise HTTPException(
                status_code=400,
                detail="PDF contains no pages.",
            )

        document = Document(
            title=title,
            original_filename=Path(file.filename).name,
            stored_filename=stored_filename,
            file_path=str(destination),
            content_type="application/pdf",
            file_size=total_size,
            uploaded_by=current_user.id,
            processing_status="pending",
            is_active=True,
        )

        db.add(document)
        db.commit()
        db.refresh(document)

        try:
            chunks = process_pdf(destination)

            if not chunks:
                raise ValueError("No usable text was extracted from the PDF.")

            delete_document_chunks(document.id)

            ids = [
                f"document_{document.id}_chunk_{chunk['chunk']}_{index}"
                for index, chunk in enumerate(chunks, start=1)
            ]
            texts = [chunk["text"] for chunk in chunks]
            metadatas = [
                {
                    "document_id": document.id,
                    "document_title": title,
                    "title": title,
                    "page": chunk["page"],
                    "section": chunk["section"],
                    "section_title": chunk["section_title"],
                    "chunk": chunk["chunk"],
                    "source": document.original_filename,
                }
                for chunk in chunks
            ]

            add_documents(ids, texts, metadatas)

            document.processing_status = "processed"
            db.commit()
            db.refresh(document)

        except Exception as indexing_error:
            document.processing_status = "failed"
            try:
                delete_document_chunks(document.id)
            except Exception:
                logger.exception(
                    "Failed to remove partial index for document %s",
                    document.id,
                )
            finally:
                db.commit()
                db.refresh(document)

            logger.warning(
                "Document indexing failed for document %s",
                document.id,
                exc_info=indexing_error,
            )

        return {
            "message": "Document uploaded successfully.",
            "document": {
                "id": document.id,
                "title": document.title,
                "filename": document.original_filename,
                "file_size": document.file_size,
                "processing_status": document.processing_status,
                "uploaded_by": document.uploaded_by,
                "created_at": document.created_at,
            },
        }

    except HTTPException:
        destination.unlink(missing_ok=True)
        raise

    except Exception as upload_error:
        logger.exception("Document upload failed: %s", type(upload_error).__name__)
        destination.unlink(missing_ok=True)
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Document upload failed.",
        )

    finally:
        await file.close()


@router.get("/")
def list_documents(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    documents = (
        db.query(Document)
        .filter(Document.is_active.is_(True))
        .order_by(Document.created_at.desc())
        .all()
    )

    return [
        {
            "id": document.id,
            "title": document.title,
            "filename": document.original_filename,
            "file_size": document.file_size,
            "processing_status": document.processing_status,
            "created_at": document.created_at,
        }
        for document in documents
    ]

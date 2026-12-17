import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import app.models
from app.core.database import Base, get_db
from app.main import app
from app.models.document import Document
from app.models.user import User
from app.services.auth_service import create_access_token, hash_password

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)
Base.metadata.create_all(bind=engine)


def override_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_db
client = TestClient(app)

SAMPLE_PDF = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "sample_policies"
    / "sample_leave_policy.pdf"
)


@pytest.fixture(autouse=True)
def reset_database():
    with TestingSessionLocal() as db:
        db.query(Document).delete()
        db.query(User).delete()
        db.commit()

        admin = User(
            full_name="Test Administrator",
            email="admin@example.com",
            hashed_password=hash_password("Administrator@2026"),
            role="admin",
            is_active=True,
        )
        employee = User(
            full_name="Test Employee",
            email="employee@example.com",
            hashed_password=hash_password("Employee@2026"),
            role="employee",
            is_active=True,
        )
        db.add_all([admin, employee])
        db.commit()

    yield


def headers_for(email: str) -> dict[str, str]:
    with TestingSessionLocal() as db:
        user = db.query(User).filter(User.email == email).one()
        token = create_access_token(user.id, user.role)
    return {"Authorization": f"Bearer {token}"}


def mock_successful_indexing(monkeypatch):
    indexed_ids: list[str] = []
    deleted_ids: list[int] = []

    monkeypatch.setattr(
        "app.api.v1.documents.process_pdf",
        lambda destination: [
            {
                "text": "Employees receive 12 casual leave days.",
                "page": 1,
                "section": 1,
                "section_title": "Leave types and balance",
                "chunk": 1,
            }
        ],
    )
    monkeypatch.setattr(
        "app.api.v1.documents.delete_document_chunks",
        lambda document_id: deleted_ids.append(document_id) or 0,
    )

    def fake_add_documents(ids, texts, metadatas):
        indexed_ids.extend(ids)

    monkeypatch.setattr(
        "app.api.v1.documents.add_documents",
        fake_add_documents,
    )
    return indexed_ids, deleted_ids


def test_admin_can_upload_valid_pdf(monkeypatch):
    indexed_ids, _ = mock_successful_indexing(monkeypatch)

    response = client.post(
        "/api/v1/documents/upload",
        headers=headers_for("admin@example.com"),
        data={"title": "Employee Leave Policy"},
        files={
            "file": (
                "leave-policy.pdf",
                SAMPLE_PDF.read_bytes(),
                "application/pdf",
            )
        },
    )

    assert response.status_code == 201
    payload = response.json()["document"]
    assert payload["processing_status"] == "processed"
    assert payload["filename"] == "leave-policy.pdf"
    assert payload["file_size"] > 0
    assert indexed_ids

    with TestingSessionLocal() as db:
        record = db.query(Document).filter(Document.id == payload["id"]).one()
        assert record.processing_status == "processed"
        assert record.is_active is True


def test_duplicate_upload_has_unique_database_and_vector_ids(monkeypatch):
    indexed_ids, _ = mock_successful_indexing(monkeypatch)

    for title in ("Duplicate Policy One", "Duplicate Policy Two"):
        response = client.post(
            "/api/v1/documents/upload",
            headers=headers_for("admin@example.com"),
            data={"title": title},
            files={
                "file": (
                    "leave-policy.pdf",
                    SAMPLE_PDF.read_bytes(),
                    "application/pdf",
                )
            },
        )
        assert response.status_code == 201

    with TestingSessionLocal() as db:
        records = db.query(Document).order_by(Document.id).all()

    assert len(records) == 2
    assert len({record.stored_filename for record in records}) == 2
    assert len(indexed_ids) == 2
    assert len(set(indexed_ids)) == 2
    assert all("document_" in vector_id for vector_id in indexed_ids)


def test_failed_indexing_sets_failed_status_and_cleans_partials(monkeypatch):
    deleted: list[int] = []

    monkeypatch.setattr(
        "app.api.v1.documents.process_pdf",
        lambda destination: [
            {
                "text": "Partial text",
                "page": 1,
                "section": 1,
                "section_title": "Partial",
                "chunk": 1,
            }
        ],
    )
    monkeypatch.setattr(
        "app.api.v1.documents.delete_document_chunks",
        lambda document_id: deleted.append(document_id) or 1,
    )

    def fail_add_documents(ids, texts, metadatas):
        raise RuntimeError("embedding unavailable")

    monkeypatch.setattr(
        "app.api.v1.documents.add_documents",
        fail_add_documents,
    )

    response = client.post(
        "/api/v1/documents/upload",
        headers=headers_for("admin@example.com"),
        data={"title": "Test Failed Policy"},
        files={
            "file": (
                "failed-policy.pdf",
                SAMPLE_PDF.read_bytes(),
                "application/pdf",
            )
        },
    )

    assert response.status_code == 201
    assert response.json()["document"]["processing_status"] == "failed"
    assert len(deleted) == 2

    with TestingSessionLocal() as db:
        record = db.query(Document).one()
        assert record.processing_status == "failed"


def test_unauthenticated_upload_returns_401():
    response = client.post(
        "/api/v1/documents/upload",
        data={"title": "Unauthorized Policy"},
        files={
            "file": (
                "policy.pdf",
                SAMPLE_PDF.read_bytes(),
                "application/pdf",
            )
        },
    )
    assert response.status_code == 401


def test_employee_upload_returns_403():
    response = client.post(
        "/api/v1/documents/upload",
        headers=headers_for("employee@example.com"),
        data={"title": "Restricted Policy"},
        files={
            "file": (
                "policy.pdf",
                SAMPLE_PDF.read_bytes(),
                "application/pdf",
            )
        },
    )
    assert response.status_code == 403


def test_employee_document_listing_returns_403():
    response = client.get(
        "/api/v1/documents/",
        headers=headers_for("employee@example.com"),
    )
    assert response.status_code == 403


def test_admin_document_listing_excludes_inactive_documents():
    with TestingSessionLocal() as db:
        admin = db.query(User).filter(User.email == "admin@example.com").one()
        db.add_all([
            Document(
                title="Active Policy",
                original_filename="active.pdf",
                stored_filename="active-unique.pdf",
                file_path="/tmp/active.pdf",
                content_type="application/pdf",
                file_size=100,
                uploaded_by=admin.id,
                processing_status="processed",
                is_active=True,
            ),
            Document(
                title="Inactive Policy",
                original_filename="inactive.pdf",
                stored_filename="inactive-unique.pdf",
                file_path="/tmp/inactive.pdf",
                content_type="application/pdf",
                file_size=100,
                uploaded_by=admin.id,
                processing_status="processed",
                is_active=False,
            ),
        ])
        db.commit()

    response = client.get(
        "/api/v1/documents/",
        headers=headers_for("admin@example.com"),
    )

    assert response.status_code == 200
    payload = response.json()
    assert len(payload) == 1
    assert payload[0]["title"] == "Active Policy"
    assert set(payload[0]) == {
        "id",
        "title",
        "filename",
        "file_size",
        "processing_status",
        "created_at",
    }


def test_rejects_invalid_extension():
    response = client.post(
        "/api/v1/documents/upload",
        headers=headers_for("admin@example.com"),
        data={"title": "Wrong Extension"},
        files={"file": ("policy.txt", b"%PDF-", "text/plain")},
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Only PDF files are supported."


def test_rejects_invalid_pdf_signature():
    response = client.post(
        "/api/v1/documents/upload",
        headers=headers_for("admin@example.com"),
        data={"title": "Invalid PDF"},
        files={"file": ("policy.pdf", b"not-a-pdf", "application/pdf")},
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "The uploaded file is not a valid PDF."


def test_rejects_empty_pdf():
    response = client.post(
        "/api/v1/documents/upload",
        headers=headers_for("admin@example.com"),
        data={"title": "Empty Policy"},
        files={"file": ("empty.pdf", b"", "application/pdf")},
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Uploaded PDF is empty."


def test_rejects_oversized_pdf():
    response = client.post(
        "/api/v1/documents/upload",
        headers=headers_for("admin@example.com"),
        data={"title": "Oversized Policy"},
        files={
            "file": (
                "oversized.pdf",
                b"%PDF-" + (b"0" * (10 * 1024 * 1024)),
                "application/pdf",
            )
        },
    )
    assert response.status_code == 413
    assert "10 MB" in response.json()["detail"]


def test_rejects_password_protected_pdf(monkeypatch):
    class EncryptedReader:
        is_encrypted = True
        pages = ()

    monkeypatch.setattr("pypdf.PdfReader", lambda path: EncryptedReader())

    response = client.post(
        "/api/v1/documents/upload",
        headers=headers_for("admin@example.com"),
        data={"title": "Encrypted Policy"},
        files={
            "file": (
                "encrypted.pdf",
                SAMPLE_PDF.read_bytes(),
                "application/pdf",
            )
        },
    )
    assert response.status_code == 400
    assert "Password-protected" in response.json()["detail"]

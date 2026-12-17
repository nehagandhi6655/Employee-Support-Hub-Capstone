import sys
from collections.abc import Generator
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.api.v1 import ai as ai_api
from app.core.database import Base, get_db
from app.models.ai_request_log import AIRequestLog
from app.models.user import User
from app.monitoring.router import router as monitoring_router
from app.services.auth_service import create_access_token, hash_password


@pytest.fixture
def api_client() -> Generator[tuple[TestClient, sessionmaker[Session]], None, None]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    testing_sessions = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )
    Base.metadata.create_all(bind=engine)
    test_app = FastAPI()
    test_app.include_router(ai_api.router, prefix="/api/v1/ai")
    test_app.include_router(monitoring_router, prefix="/api/v1")

    def override_db():
        db = testing_sessions()
        try:
            yield db
        finally:
            db.close()

    test_app.dependency_overrides[get_db] = override_db
    with testing_sessions() as db:
        db.add_all([
            User(
                id=1,
                full_name="Monitoring Admin",
                email="monitor-admin@example.com",
                hashed_password=hash_password("NotUsed@2026"),
                role="admin",
                is_active=True,
            ),
            User(
                id=2,
                full_name="Monitoring Employee",
                email="monitor-employee@example.com",
                hashed_password=hash_password("NotUsed@2026"),
                role="employee",
                is_active=True,
            ),
        ])
        db.commit()

    with TestClient(test_app) as client:
        yield client, testing_sessions

    engine.dispose()


def auth_header(user_id: int, role: str) -> dict[str, str]:
    token = create_access_token(user_id=user_id, role=role)
    return {"Authorization": f"Bearer {token}"}


def test_monitoring_aggregates_real_fields_and_preserves_unknown_usage(api_client):
    client, testing_sessions = api_client
    with testing_sessions() as db:
        db.add_all([
            AIRequestLog(
                user_id=1,
                model_name="test-model",
                request_type="policy_question",
                prompt_tokens=50,
                completion_tokens=12,
                latency_ms=700,
                retrieval_duration_ms=40,
                estimated_cost=None,
                success=True,
            ),
            AIRequestLog(
                user_id=2,
                model_name="test-model",
                request_type="policy_question",
                prompt_tokens=None,
                completion_tokens=None,
                latency_ms=1100,
                retrieval_duration_ms=75,
                estimated_cost=None,
                success=False,
                error_message="AI retrieval or generation failed.",
            ),
        ])
        db.commit()

    response = client.get(
        "/api/v1/monitoring/ai",
        headers=auth_header(1, "admin"),
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["total_requests"] == 2
    assert payload["successful_requests"] == 1
    assert payload["failed_requests"] == 1
    assert payload["average_latency_ms"] == 900
    assert payload["average_retrieval_duration_ms"] == 58
    assert payload["input_tokens"] == 50
    assert payload["output_tokens"] == 12
    assert payload["token_usage_requests"] == 1
    assert payload["estimated_cost"] is None
    assert payload["cost_requests"] == 0
    assert payload["recent_requests"][0]["prompt_tokens"] is None
    assert "question" not in payload["recent_requests"][0]


def test_employee_and_anonymous_users_cannot_read_monitoring(api_client):
    client, _ = api_client
    assert client.get("/api/v1/monitoring/ai").status_code == 401
    response = client.get(
        "/api/v1/monitoring/ai",
        headers=auth_header(2, "employee"),
    )
    assert response.status_code == 403


def test_ai_success_is_logged_without_question_content(monkeypatch, api_client):
    client, testing_sessions = api_client
    monkeypatch.setattr(
        ai_api,
        "answer_question",
        lambda question: {
            "answer": "The answer is supported.",
            "sources": [],
            "supported": True,
            "_metrics": {
                "model_name": "measured-model",
                "retrieval_duration_ms": 25,
                "prompt_tokens": 80,
                "completion_tokens": 14,
            },
        },
    )
    response = client.post(
        "/api/v1/ai/ask",
        headers=auth_header(1, "admin"),
        json={"question": "private example question"},
    )
    assert response.status_code == 200
    assert response.json()["answer"] == "The answer is supported."

    with testing_sessions() as db:
        log_entry = db.query(AIRequestLog).one()
        assert log_entry.user_id == 1
        assert log_entry.model_name == "measured-model"
        assert log_entry.retrieval_duration_ms == 25
        assert log_entry.prompt_tokens == 80
        assert log_entry.completion_tokens == 14
        assert log_entry.estimated_cost is None
        assert log_entry.success is True
        assert log_entry.error_message is None


def test_ai_failure_is_logged_without_provider_error_details(monkeypatch, api_client):
    client, testing_sessions = api_client

    def fail_answer(question):
        raise ValueError("No API key was provided.")

    monkeypatch.setattr(ai_api, "answer_question", fail_answer)
    response = client.post(
        "/api/v1/ai/ask",
        headers=auth_header(1, "admin"),
        json={"question": "a valid employee question"},
    )
    assert response.status_code == 503
    assert "sensitive provider detail" not in response.text

    with testing_sessions() as db:
        log_entry = db.query(AIRequestLog).one()
        assert log_entry.success is False
        assert log_entry.prompt_tokens is None
        assert log_entry.completion_tokens is None
        assert log_entry.error_message == "AI retrieval or generation failed."
        assert log_entry.retrieval_duration_ms is None


def test_ai_rejects_whitespace_question_as_bad_request(api_client):
        client, _ = api_client
        response = client.post(
            "/api/v1/ai/ask",
            headers=auth_header(1, "admin"),
            json={"question": "   "},
        )

        assert response.status_code == 400
        assert response.json()["detail"] == "Question cannot be empty."

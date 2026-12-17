import sys
from collections.abc import Generator
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.api.v1.auth import router as auth_router
from app.api.v1.tickets import router as tickets_router
from app.core.database import Base, get_db
from app.models.ticket import Ticket
from app.models.ticket_history import TicketHistory
from app.models.user import User
from app.services.auth_service import hash_password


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
    test_app.include_router(auth_router, prefix="/api/v1")
    test_app.include_router(tickets_router, prefix="/api/v1")

    def override_db():
        db = testing_sessions()
        try:
            yield db
        finally:
            db.close()

    test_app.dependency_overrides[get_db] = override_db
    with testing_sessions() as db:
        db.add(
            User(
                id=1,
                full_name="Test Administrator",
                email="ticket-admin@example.com",
                hashed_password=hash_password("test-admin-password"),
                role="admin",
                is_active=True,
            )
        )
        db.commit()

    with TestClient(test_app) as client:
        yield client, testing_sessions

    engine.dispose()


def register_and_login(
    client: TestClient,
    full_name: str,
    email: str,
) -> tuple[dict, dict[str, str]]:
    registration = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": full_name,
            "email": email,
            "password": "test-employee-password",
        },
    )
    assert registration.status_code == 201

    login = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": "test-employee-password",
        },
    )
    assert login.status_code == 200
    assert login.json()["token_type"] == "bearer"

    token = login.json()["access_token"]
    return registration.json(), {"Authorization": f"Bearer {token}"}


def login_admin(client: TestClient) -> dict[str, str]:
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "ticket-admin@example.com",
            "password": "test-admin-password",
        },
    )
    assert response.status_code == 200
    return {
        "Authorization": f"Bearer {response.json()['access_token']}",
    }


def create_ticket(client: TestClient, headers: dict[str, str], title: str):
    return client.post(
        "/api/v1/tickets",
        headers=headers,
        json={
            "title": title,
            "description": "A sufficiently detailed test support request.",
            "category": "Technical Support",
            "priority": "medium",
        },
    )


def test_registration_login_and_profile_use_jwt_authentication(api_client):
    client, _ = api_client
    registration, employee_headers = register_and_login(
        client,
        "Test Employee",
        "ticket-employee@example.com",
    )

    profile = client.get("/api/v1/auth/me", headers=employee_headers)

    assert profile.status_code == 200
    assert profile.json()["id"] == registration["id"]
    assert profile.json()["role"] == "employee"
    assert client.get("/api/v1/auth/me").status_code == 401


def test_employee_ticket_access_is_limited_to_their_own_tickets(api_client):
    client, _ = api_client
    first_employee, first_headers = register_and_login(
        client,
        "First Employee",
        "first-employee@example.com",
    )
    _, second_headers = register_and_login(
        client,
        "Second Employee",
        "second-employee@example.com",
    )

    first_ticket = create_ticket(client, first_headers, "First employee request")
    second_ticket = create_ticket(client, second_headers, "Second employee request")

    assert first_ticket.status_code == 201
    assert second_ticket.status_code == 201
    first_ticket_id = first_ticket.json()["id"]
    second_ticket_id = second_ticket.json()["id"]

    own_tickets = client.get(
        "/api/v1/tickets/my-tickets",
        headers=first_headers,
    )
    assert own_tickets.status_code == 200
    assert [ticket["id"] for ticket in own_tickets.json()] == [first_ticket_id]
    assert own_tickets.json()[0]["created_by"] == first_employee["id"]
    assert client.get("/api/v1/tickets/my-tickets").status_code == 401
    assert client.get("/api/v1/tickets").status_code == 401
    assert client.get(
        "/api/v1/tickets",
        headers=first_headers,
    ).status_code == 403
    assert client.get(
        f"/api/v1/tickets/{second_ticket_id}",
        headers=first_headers,
    ).status_code == 403


def test_admin_lists_and_updates_tickets_and_records_history(api_client):
    client, testing_sessions = api_client
    _, employee_headers = register_and_login(
        client,
        "Ticket Creator",
        "ticket-creator@example.com",
    )
    admin_headers = login_admin(client)
    created = create_ticket(client, employee_headers, "Admin workflow request")
    assert created.status_code == 201
    ticket_id = created.json()["id"]

    assert client.get("/api/v1/tickets", headers=employee_headers).status_code == 403
    assert client.patch(
        f"/api/v1/tickets/{ticket_id}",
        headers=employee_headers,
        json={"status": "resolved"},
    ).status_code == 403

    listed = client.get("/api/v1/tickets", headers=admin_headers)
    assert listed.status_code == 200
    assert [ticket["id"] for ticket in listed.json()] == [ticket_id]

    updated = client.patch(
        f"/api/v1/tickets/{ticket_id}",
        headers=admin_headers,
        json={"status": "resolved"},
    )
    assert updated.status_code == 200
    assert updated.json()["status"] == "resolved"

    with testing_sessions() as db:
        ticket = db.get(Ticket, ticket_id)
        history = db.scalar(
            select(TicketHistory).where(
                TicketHistory.ticket_id == ticket_id,
                TicketHistory.action == "status updated",
            )
        )

    assert ticket is not None
    assert ticket.status == "resolved"
    assert history is not None
    assert history.old_value == "open"
    assert history.new_value == "resolved"

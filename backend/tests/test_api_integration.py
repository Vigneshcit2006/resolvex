"""Full end-to-end integration test through the FastAPI HTTP layer.

Reproduces the canonical hackathon demo scenario:
"My VPN isn't working and I can't access payroll."
-> VPN becomes active automatically.
-> Payroll access requires human approval.
-> After approval, payroll access becomes true and verification succeeds.
-> Final status: resolved.
"""
from __future__ import annotations

import os

os.environ["DATABASE_URL"] = "sqlite:///./test_integration.db"
os.environ["DEMO_MODE"] = "true"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
import app.database as database_module
from app.main import app
from app import database as db_pkg


@pytest.fixture()
def client():
    test_engine = create_engine("sqlite:///./test_integration.db", connect_args={"check_same_thread": False})
    TestSession = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

    database_module.engine = test_engine
    database_module.SessionLocal = TestSession
    import app.api.chat as chat_module
    import app.api.approvals as approvals_module
    import app.api.tickets as tickets_module
    import app.api.employees as employees_module
    import app.api.requests as requests_module

    def override_get_db():
        db = TestSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[db_pkg.get_db] = override_get_db

    Base.metadata.create_all(bind=test_engine)

    from datetime import datetime, timedelta, timezone
    from app.models import ApplicationAccess, Employee, Policy, VpnStatus

    now = datetime.now(timezone.utc)
    session = TestSession()
    session.add(Employee(employee_id="EMP001", name="Arun Kumar", email="arun.kumar@company.com",
                          department="Finance", role="Financial Analyst", manager="Priya Sharma", status="active"))
    session.add(VpnStatus(employee_id="EMP001", status="expired", enabled=False,
                           last_checked=now - timedelta(days=5), expires_at=now - timedelta(days=2)))
    session.add(ApplicationAccess(employee_id="EMP001", application="payroll", access=False, role="none", last_updated=now))
    session.add(Policy(title="Finance Department Payroll Access Policy",
                        content="Finance analysts require payroll access. Privileged access changes require administrator approval.",
                        category="access", updated_at=now))
    session.add(Policy(title="VPN Access and Renewal Policy",
                        content="Expired VPN credentials may be reset automatically by IT support.",
                        category="it", updated_at=now))
    session.commit()
    session.close()

    with TestClient(app) as c:
        yield c

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()
    try:
        os.remove("./test_integration.db")
    except OSError:
        pass


def test_full_demo_scenario(client: TestClient):
    response = client.post("/api/chat", json={"employee_id": "EMP001", "message": "My VPN isn't working and I can't access payroll."})
    assert response.status_code == 200
    data = response.json()

    assert data["status"] == "pending_approval"
    vpn_result = next(r for r in data["results"] if r["issue"] == "vpn")
    assert vpn_result["status"] == "resolved"
    assert vpn_result["verified"] is True

    payroll_result = next(r for r in data["results"] if r["issue"] == "payroll")
    assert payroll_result["status"] == "pending_approval"

    assert len(data["approvals"]) == 1
    approval = data["approvals"][0]
    assert approval["risk_level"] == "HIGH"
    assert approval["status"] == "pending"

    approve_response = client.post(f"/api/approvals/{approval['id']}/approve")
    assert approve_response.status_code == 200
    assert approve_response.json()["status"] == "approved"

    request_state = client.get(f"/api/requests/{data['request_id']}")
    assert request_state.status_code == 200
    state = request_state.json()
    payroll_final = next(r for r in state["results"] if r["issue"] == "payroll")
    assert payroll_final["status"] == "resolved"
    assert payroll_final["verified"] is True
    assert state["status"] == "resolved"


def test_health_endpoint(client: TestClient):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_invalid_employee_returns_friendly_error(client: TestClient):
    response = client.post("/api/chat", json={"employee_id": "NOPE", "message": "help"})
    assert response.status_code == 200
    assert response.json()["status"] == "escalated"


def test_reject_approval_creates_ticket(client: TestClient):
    response = client.post("/api/chat", json={"employee_id": "EMP001", "message": "I can't access payroll."})
    data = response.json()
    approval_id = data["approvals"][0]["id"]

    reject_response = client.post(f"/api/approvals/{approval_id}/reject")
    assert reject_response.status_code == 200
    assert reject_response.json()["status"] == "rejected"

    tickets = client.get("/api/tickets").json()
    assert any("rejected" in t["title"].lower() for t in tickets)

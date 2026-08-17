"""Shared pytest fixtures: an isolated in-memory SQLite DB per test, seeded with fixtures."""
from __future__ import annotations

import os

os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["DEMO_MODE"] = "true"

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.models import ApplicationAccess, Employee, Policy, VpnStatus
from datetime import datetime, timedelta, timezone

NOW = datetime.now(timezone.utc)

_engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False}, poolclass=StaticPool)
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=_engine)


@pytest.fixture()
def db_session():
    Base.metadata.create_all(bind=_engine)
    session = TestSessionLocal()

    session.add_all([
        Employee(employee_id="EMP001", name="Arun Kumar", email="arun.kumar@company.com",
                  department="Finance", role="Financial Analyst", manager="Priya Sharma", status="active"),
        Employee(employee_id="EMP002", name="Sara Chen", email="sara.chen@company.com",
                  department="Engineering", role="Software Engineer", manager="David Lee", status="active"),
    ])
    session.add_all([
        VpnStatus(employee_id="EMP001", status="expired", enabled=False,
                  last_checked=NOW - timedelta(days=5), expires_at=NOW - timedelta(days=2)),
        VpnStatus(employee_id="EMP002", status="active", enabled=True,
                  last_checked=NOW - timedelta(hours=2), expires_at=NOW + timedelta(days=60)),
    ])
    session.add_all([
        ApplicationAccess(employee_id="EMP001", application="payroll", access=False, role="none", last_updated=NOW),
    ])
    session.add_all([
        Policy(
            title="Finance Department Payroll Access Policy",
            content="Finance analysts require payroll access. Privileged access changes require administrator approval.",
            category="access", updated_at=NOW,
        ),
        Policy(
            title="VPN Access and Renewal Policy",
            content="Expired VPN credentials may be reset automatically by IT support without further approval.",
            category="it", updated_at=NOW,
        ),
        Policy(
            title="Administrator and Privileged Access Policy",
            content="Administrator privileges are CRITICAL risk and must never be granted automatically.",
            category="security", updated_at=NOW,
        ),
    ])
    session.commit()

    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=_engine)

"""Seed the SQLite database with realistic demo data for ResolveX.

Run with: python seed.py
Safe to re-run -- it clears and re-creates all tables each time.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from app.database import Base, SessionLocal, engine
from app.models import ApplicationAccess, Employee, Policy, VpnStatus

NOW = datetime.now(timezone.utc)


def seed() -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        employees = [
            Employee(employee_id="EMP001", name="Arun Kumar", email="arun.kumar@company.com",
                      department="Finance", role="Financial Analyst", manager="Priya Sharma", status="active"),
            Employee(employee_id="EMP002", name="Sara Chen", email="sara.chen@company.com",
                      department="Engineering", role="Software Engineer", manager="David Lee", status="active"),
            Employee(employee_id="EMP003", name="Mohammed Ali", email="mohammed.ali@company.com",
                      department="Sales", role="Account Executive", manager="Lisa Wong", status="active"),
            Employee(employee_id="EMP004", name="Priya Sharma", email="priya.sharma@company.com",
                      department="Finance", role="Finance Manager", manager="CFO Office", status="active"),
            Employee(employee_id="EMP005", name="Jordan Blake", email="jordan.blake@company.com",
                      department="IT", role="IT Support Specialist", manager="CTO Office", status="active"),
        ]
        db.add_all(employees)
        db.flush()

        vpn_records = [
            VpnStatus(employee_id="EMP001", status="expired", enabled=False,
                      last_checked=NOW - timedelta(days=5), expires_at=NOW - timedelta(days=2)),
            VpnStatus(employee_id="EMP002", status="active", enabled=True,
                      last_checked=NOW - timedelta(hours=2), expires_at=NOW + timedelta(days=60)),
            VpnStatus(employee_id="EMP003", status="active", enabled=True,
                      last_checked=NOW - timedelta(hours=6), expires_at=NOW + timedelta(days=30)),
            VpnStatus(employee_id="EMP004", status="active", enabled=True,
                      last_checked=NOW - timedelta(hours=1), expires_at=NOW + timedelta(days=90)),
            VpnStatus(employee_id="EMP005", status="disabled", enabled=False,
                      last_checked=NOW - timedelta(days=10), expires_at=NOW - timedelta(days=10)),
        ]
        db.add_all(vpn_records)

        access_records = [
            ApplicationAccess(employee_id="EMP001", application="payroll", access=False, role="none", last_updated=NOW),
            ApplicationAccess(employee_id="EMP001", application="expense_system", access=True, role="standard", last_updated=NOW),
            ApplicationAccess(employee_id="EMP002", application="payroll", access=False, role="none", last_updated=NOW),
            ApplicationAccess(employee_id="EMP002", application="hr_system", access=True, role="standard", last_updated=NOW),
            ApplicationAccess(employee_id="EMP003", application="payroll", access=True, role="standard", last_updated=NOW),
            ApplicationAccess(employee_id="EMP004", application="payroll", access=True, role="manager", last_updated=NOW),
            ApplicationAccess(employee_id="EMP004", application="admin_console", access=False, role="none", last_updated=NOW),
            ApplicationAccess(employee_id="EMP005", application="admin_console", access=False, role="none", last_updated=NOW),
        ]
        db.add_all(access_records)

        policies = [
            Policy(
                title="Finance Department Payroll Access Policy",
                content=(
                    "Finance analysts and finance managers require payroll access to perform their duties. "
                    "Standard payroll access may be granted after verifying department and role, but the grant "
                    "itself is a privileged-access change and requires administrator approval before it is applied."
                ),
                category="access",
                updated_at=NOW,
            ),
            Policy(
                title="VPN Access and Renewal Policy",
                content=(
                    "All employees are issued VPN credentials that must be renewed every 90 days. If a VPN "
                    "credential has expired, IT support may reset and reissue it automatically without further "
                    "approval, since this is a routine, reversible, low-risk operation."
                ),
                category="it",
                updated_at=NOW,
            ),
            Policy(
                title="Administrator and Privileged Access Policy",
                content=(
                    "Administrator, domain admin, and root-level privileges are classified as CRITICAL risk. "
                    "These privileges must never be granted automatically under any circumstance. Every request "
                    "requires explicit written approval from an IT security administrator, logged in the audit trail."
                ),
                category="security",
                updated_at=NOW,
            ),
            Policy(
                title="HR System Access Policy",
                content=(
                    "Employees may request access to the HR self-service portal for leave requests and timesheets. "
                    "This access is standard and low risk for all active employees."
                ),
                category="access",
                updated_at=NOW,
            ),
            Policy(
                title="Ticket Escalation Policy",
                content=(
                    "If an automated resolution attempt fails verification twice, or requires action outside the "
                    "scope of the automated agents, a support ticket must be created and routed to the relevant "
                    "human team (IT, Security, or HR) with full context of what was attempted."
                ),
                category="process",
                updated_at=NOW,
            ),
        ]
        db.add_all(policies)

        db.commit()
        print("Seed complete:")
        print(f"  employees: {len(employees)}")
        print(f"  vpn_status: {len(vpn_records)}")
        print(f"  application_access: {len(access_records)}")
        print(f"  policies: {len(policies)}")
    finally:
        db.close()


if __name__ == "__main__":
    seed()

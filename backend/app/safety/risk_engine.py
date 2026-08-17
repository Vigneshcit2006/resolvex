"""Explicit risk classification and human-approval policy.

This is the single source of truth for what an agent is allowed to do
autonomously versus what must go through a human approval gate.
"""
from enum import Enum


class RiskLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


# Action name -> risk level. Action names are the MCP tool names agents invoke.
_ACTION_RISK: dict[str, RiskLevel] = {
    # LOW: automatic, read-only or non-destructive
    "check_employee": RiskLevel.LOW,
    "check_vpn": RiskLevel.LOW,
    "check_application_access": RiskLevel.LOW,
    "search_policy": RiskLevel.LOW,
    "create_ticket": RiskLevel.LOW,
    "get_ticket": RiskLevel.LOW,
    "get_approval_request": RiskLevel.LOW,
    "verify_vpn": RiskLevel.LOW,
    "verify_application_access": RiskLevel.LOW,
    # MEDIUM: automatic, but logged and reversible
    "reset_vpn": RiskLevel.MEDIUM,
    "update_ticket": RiskLevel.MEDIUM,
    # HIGH: requires human approval
    "grant_application_access": RiskLevel.HIGH,
    "change_permissions": RiskLevel.HIGH,
    # CRITICAL: requires human approval, never auto-executed under any condition
    "delete_account": RiskLevel.CRITICAL,
    "grant_administrator_access": RiskLevel.CRITICAL,
    "disable_security_controls": RiskLevel.CRITICAL,
}

_AUTO_APPROVE = {RiskLevel.LOW, RiskLevel.MEDIUM}
_NEVER_AUTO = {RiskLevel.HIGH, RiskLevel.CRITICAL}


def get_risk_level(action: str) -> RiskLevel:
    return _ACTION_RISK.get(action, RiskLevel.HIGH)  # unknown actions default to requiring approval


def requires_approval(action: str) -> bool:
    return get_risk_level(action) in _NEVER_AUTO


def is_auto_executable(action: str) -> bool:
    return get_risk_level(action) in _AUTO_APPROVE

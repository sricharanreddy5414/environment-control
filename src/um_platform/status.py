"""Promotion rules and approval gates for the three environments.

These rules describe the operating model. They do not record a real deployment.
"""

from __future__ import annotations

ENV_ORDER = ("dev", "staging", "prod")

APPROVAL_GATES = (
    {
        "change": "Pull request validation",
        "scope": "all environments",
        "mechanism": "terraform-validation.yml on pull_request and push",
        "automatic": True,
        "can_apply": False,
    },
    {
        "change": "Development plan or apply",
        "scope": "dev",
        "mechanism": "workflow_dispatch only, GitHub environment development",
        "automatic": False,
        "can_apply": True,
    },
    {
        "change": "Staging apply",
        "scope": "staging",
        "mechanism": "workflow_dispatch plus GitHub environment staging",
        "automatic": False,
        "can_apply": True,
    },
    {
        "change": "Production apply",
        "scope": "prod",
        "mechanism": "workflow_dispatch, confirmation phrase deploy-production, and GitHub environment production",
        "automatic": False,
        "can_apply": True,
    },
    {
        "change": "Bootstrap the state bucket",
        "scope": "management account",
        "mechanism": "manual terraform plan after confirm_bootstrap=true",
        "automatic": False,
        "can_apply": False,
    },
    {
        "change": "Create AWS Organizations accounts",
        "scope": "management account",
        "mechanism": "manual plan after create_organization=true and real account emails",
        "automatic": False,
        "can_apply": False,
    },
    {
        "change": "Enable a NAT Gateway",
        "scope": "any environment",
        "mechanism": "code change, OPA NatApproval tag, and removal of the IAM deny",
        "automatic": False,
        "can_apply": False,
    },
)


def promotion_blockers(target: str, evidence: dict[str, bool]) -> list[str]:
    """Return the unmet gates for a promotion into target."""
    if target not in ENV_ORDER:
        raise ValueError("target must be dev, staging, or prod")
    required = ["tests_pass", "opa_pass", "change_ticket"]
    if target == "staging":
        required.append("reviewer_approval")
    if target == "prod":
        required.extend(["reviewer_approval", "manual_approval", "confirmation_phrase"])
    return [name for name in required if not evidence.get(name)]


def promotion_allowed(target: str, evidence: dict[str, bool]) -> bool:
    return promotion_blockers(target, evidence) == []


def fleet_summary(environments: dict[str, dict]) -> dict[str, int]:
    health = [item.get("health", "unknown") for item in environments.values()]
    return {
        "total": len(environments),
        "healthy": health.count("healthy"),
        "attention": health.count("attention"),
        "blocked": health.count("blocked"),
    }

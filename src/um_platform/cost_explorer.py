"""Optional AWS Cost Explorer client.

Live calls are disabled unless UM_COST_EXPLORER=live. GetCostAndUsage is a
paid API (about one US cent per request). This module never reads credentials
from the repository and never logs them.

Credentials, when an operator has approved a live query, are read from
UM_CE_ACCESS_KEY_ID, UM_CE_SECRET_ACCESS_KEY, and optional UM_CE_SESSION_TOKEN.
Those names are not the reserved AWS_ prefix, so they can be supplied to a
hosted app without colliding with the platform environment.
"""

from __future__ import annotations

import os
import re

ALLOWED_ENVIRONMENTS = ("dev", "staging", "prod")
LIVE_FLAG = "UM_COST_EXPLORER"
ACCESS_KEY_ENV = "UM_CE_ACCESS_KEY_ID"
SECRET_KEY_ENV = "UM_CE_SECRET_ACCESS_KEY"
SESSION_TOKEN_ENV = "UM_CE_SESSION_TOKEN"


class CostExplorerDisabled(RuntimeError):
    """Live mode was not explicitly enabled."""


class CostExplorerUnavailable(RuntimeError):
    """Live mode was requested but the call could not be made."""


def live_mode_enabled() -> bool:
    return os.environ.get(LIVE_FLAG, "").strip().lower() == "live"


def public_error(exc: BaseException) -> str:
    text = str(exc)
    text = re.sub(r"(?i)(UM_CE_(ACCESS_KEY_ID|SECRET_ACCESS_KEY|SESSION_TOKEN))\S*", "[redacted]", text)
    text = re.sub(r"(?i)(AKIA[0-9A-Z]{16})", "[redacted]", text)
    text = re.sub(r"(?i)(aws_secret_access_key|secret_access_key)['\"=: ]+\S+", "[redacted]", text)
    return text[:300]


def parse_cost_and_usage(payload: dict) -> dict[str, dict]:
    """Normalize a GetCostAndUsage response grouped by Environment tag and service."""
    totals: dict[str, dict[str, float]] = {env: {} for env in ALLOWED_ENVIRONMENTS}
    for period in payload.get("ResultsByTime", []):
        for group in period.get("Groups", []):
            keys = group.get("Keys", [])
            if len(keys) != 2:
                continue
            environment = str(keys[0]).split("$", 1)[-1]
            service = str(keys[1])
            if environment not in ALLOWED_ENVIRONMENTS:
                continue
            amount = float(group["Metrics"]["UnblendedCost"]["Amount"])
            totals[environment][service] = round(totals[environment].get(service, 0.0) + amount, 2)
    return {
        env: {"services": services, "total": round(sum(services.values()), 2)}
        for env, services in totals.items()
    }


def _default_client():
    import boto3

    access = os.environ.get(ACCESS_KEY_ENV)
    secret = os.environ.get(SECRET_KEY_ENV)
    token = os.environ.get(SESSION_TOKEN_ENV)
    if not access or not secret:
        raise CostExplorerUnavailable(
            "Live mode requires UM_CE_ACCESS_KEY_ID and UM_CE_SECRET_ACCESS_KEY."
        )
    session = boto3.Session(
        aws_access_key_id=access,
        aws_secret_access_key=secret,
        aws_session_token=token or None,
        region_name="us-east-1",
    )
    return session.client("ce", region_name="us-east-1")


def cost_explorer_request() -> dict:
    """The only request this client is allowed to send. Filters are fixed."""
    return {
        "TimePeriod": {"Start": "MONTH_START", "End": "TOMORROW"},
        "Granularity": "MONTHLY",
        "Metrics": ["UnblendedCost"],
        "Filter": {"Tags": {"Key": "Environment", "Values": list(ALLOWED_ENVIRONMENTS)}},
        "GroupBy": [
            {"Type": "TAG", "Key": "Environment"},
            {"Type": "DIMENSION", "Key": "SERVICE"},
        ],
    }


def fetch_month_to_date(client_factory=None) -> dict[str, dict]:
    if not live_mode_enabled():
        raise CostExplorerDisabled("Set UM_COST_EXPLORER=live only after approving the paid API call.")
    from datetime import date, timedelta

    factory = client_factory or _default_client
    client = factory()
    today = date.today()
    start = today.replace(day=1)
    end = today + timedelta(days=1)
    request = cost_explorer_request()
    request["TimePeriod"] = {"Start": start.isoformat(), "End": end.isoformat()}
    payload = client.get_cost_and_usage(**request)
    return parse_cost_and_usage(payload)

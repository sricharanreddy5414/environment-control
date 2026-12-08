"""Cost calculations for the simulated footprint and for parsed Cost Explorer rows.

NAT pricing below is a planning estimate, not a quote from a live AWS bill.
Nothing in this module calls AWS.
"""

from __future__ import annotations

import calendar
from datetime import date

NAT_HOURLY_USD = 0.045
BUDGETS = {"dev": 25.0, "staging": 75.0, "prod": 200.0}
RUN_RATE = {
    "dev": {"S3": 0.40, "CloudWatch": 1.10, "KMS": 0.00, "SNS": 0.00, "VPC": 0.00},
    "staging": {"S3": 0.70, "CloudWatch": 2.10, "KMS": 0.00, "SNS": 0.00, "VPC": 0.00},
    "prod": {"S3": 1.40, "CloudWatch": 3.50, "KMS": 1.00, "SNS": 0.00, "VPC": 0.00},
}
HISTORY_FACTORS = {
    "2026-07": 0.72,
    "2026-08": 0.80,
    "2026-09": 0.88,
    "2026-10": 0.93,
    "2026-11": 1.00,
}
AS_OF = date(2026, 12, 8)


def nat_monthly_estimate(hours: int = 730, gateways: int = 1) -> float:
    """Planning estimate for NAT Gateway hourly charges, excluding data processing."""
    if hours < 0 or gateways < 0:
        raise ValueError("hours and gateways must be zero or positive")
    return round(NAT_HOURLY_USD * hours * gateways, 2)


def month_to_date_factor(as_of: date = AS_OF) -> float:
    days_in_month = calendar.monthrange(as_of.year, as_of.month)[1]
    return as_of.day / days_in_month


def scale_services(services: dict[str, float], factor: float) -> dict[str, float]:
    return {name: round(amount * factor, 2) for name, amount in services.items()}


def service_total(services: dict[str, float]) -> float:
    return round(sum(services.values()), 2)


def budget_variance(actual: float, budget: float) -> dict[str, float | str]:
    if budget <= 0:
        raise ValueError("budget must be positive")
    percent = actual / budget * 100
    if percent >= 100:
        status = "over"
    elif percent >= 80:
        status = "forecast-risk"
    else:
        status = "under"
    return {
        "actual": round(actual, 2),
        "budget": round(budget, 2),
        "percent_used": round(percent, 2),
        "remaining": round(budget - actual, 2),
        "status": status,
    }


def environment_share(totals: dict[str, float]) -> dict[str, float]:
    grand = sum(totals.values())
    if grand == 0:
        return {name: 0.0 for name in totals}
    shares = {name: round(amount / grand * 100, 2) for name, amount in totals.items()}
    return shares


def simulated_history(as_of: date = AS_OF) -> list[dict]:
    """Full prior months plus a partial current month, all marked simulated."""
    rows: list[dict] = []
    for month, factor in HISTORY_FACTORS.items():
        by_env = {}
        for env, services in RUN_RATE.items():
            scaled = scale_services(services, factor)
            by_env[env] = service_total(scaled)
        rows.append({"month": month, "partial": False, "environments": by_env, "total": service_total(by_env)})
    factor = month_to_date_factor(as_of)
    current = {}
    for env, services in RUN_RATE.items():
        current[env] = service_total(scale_services(services, factor))
    rows.append({
        "month": as_of.strftime("%Y-%m"),
        "partial": True,
        "environments": current,
        "total": service_total(current),
    })
    return rows


def simulated_month_to_date(as_of: date = AS_OF) -> dict[str, dict]:
    factor = month_to_date_factor(as_of)
    report = {}
    for env, services in RUN_RATE.items():
        scaled = scale_services(services, factor)
        report[env] = {"services": scaled, "total": service_total(scaled)}
    return report

from datetime import date

import pytest

from um_platform.cost import (
    BUDGETS,
    budget_variance,
    environment_share,
    month_to_date_factor,
    nat_monthly_estimate,
    service_total,
    simulated_history,
    simulated_month_to_date,
)


def test_nat_estimate_is_the_planning_figure():
    assert nat_monthly_estimate() == 32.85


def test_nat_estimate_rejects_negative_inputs():
    with pytest.raises(ValueError):
        nat_monthly_estimate(hours=-1)


def test_december_is_a_partial_month_below_november():
    history = simulated_history()
    november = next(row for row in history if row["month"] == "2026-11")
    december = next(row for row in history if row["month"] == "2026-12")
    assert december["partial"] is True
    assert december["total"] < november["total"]
    assert month_to_date_factor(date(2026, 12, 8)) == pytest.approx(8 / 31)


def test_month_to_date_totals_match_services_and_budgets():
    report = simulated_month_to_date()
    assert service_total(report["prod"]["services"]) == report["prod"]["total"]
    assert report["prod"]["total"] > report["staging"]["total"] > report["dev"]["total"]
    for env, payload in report.items():
        variance = budget_variance(payload["total"], BUDGETS[env])
        assert variance["status"] == "under"
        assert variance["percent_used"] < 80


def test_budget_variance_thresholds():
    assert budget_variance(80, 100)["status"] == "forecast-risk"
    assert budget_variance(100, 100)["status"] == "over"
    with pytest.raises(ValueError):
        budget_variance(1, 0)


def test_environment_share_sums_to_about_100():
    shares = environment_share({"dev": 1.0, "staging": 2.0, "prod": 7.0})
    assert sum(shares.values()) == pytest.approx(100.0)
    assert environment_share({"dev": 0.0})["dev"] == 0.0

import pytest

from um_platform.sample_data import ENVIRONMENTS
from um_platform.status import fleet_summary, promotion_allowed, promotion_blockers


def test_dev_promotion_needs_only_the_base_gates():
    assert promotion_allowed("dev", {"tests_pass": True, "opa_pass": True, "change_ticket": True})
    assert "reviewer_approval" not in promotion_blockers("dev", {})


def test_staging_and_prod_block_without_approval():
    evidence = {"tests_pass": True, "opa_pass": True, "change_ticket": True}
    assert promotion_blockers("staging", evidence) == ["reviewer_approval"]
    prod = promotion_blockers("prod", evidence)
    assert "manual_approval" in prod
    assert "confirmation_phrase" in prod
    assert promotion_allowed("prod", evidence) is False


def test_unknown_target_is_rejected():
    with pytest.raises(ValueError):
        promotion_blockers("qa", {})


def test_fleet_summary_counts_sample_health():
    summary = fleet_summary(ENVIRONMENTS)
    assert summary["total"] == 3
    assert summary["healthy"] == 2
    assert summary["attention"] == 1

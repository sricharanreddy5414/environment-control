from pathlib import Path

from um_platform.design_review import review_passed, review_repository
from um_platform.sample_data import ENVIRONMENTS

ROOT = Path(__file__).resolve().parents[1]


def test_repository_design_review_passes():
    checks = review_repository(ROOT)
    assert checks
    assert review_passed(checks)


def test_sample_environments_match_terraform_tfvars():
    for key, env in ENVIRONMENTS.items():
        text = (ROOT / f"terraform/environments/{key}/terraform.tfvars").read_text(encoding="utf-8")
        backend = (ROOT / f"terraform/environments/{key}/backend.tf").read_text(encoding="utf-8")
        assert f'vpc_cidr                    = "{env["vpc_cidr"]}"' in text or env["vpc_cidr"] in text
        assert env["state_key"] in backend
        assert "enable_nat_gateway" in text and "false" in text
        assert env["encryption"] in text
        assert str(int(env["budget_usd"])) in text

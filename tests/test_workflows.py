from pathlib import Path

import yaml

from um_platform.workflow_review import review

ROOT = Path(__file__).resolve().parents[1]


def test_workflow_files_parse_and_match_the_approval_model():
    problems = review(ROOT)
    assert problems == []
    for name in ("deploy-dev.yml", "deploy-staging.yml", "deploy-prod.yml", "terraform-validation.yml"):
        document = yaml.safe_load((ROOT / ".github/workflows" / name).read_text(encoding="utf-8"))
        assert isinstance(document, dict)
        assert document.get("name")


def test_production_apply_is_manual():
    text = (ROOT / ".github/workflows/deploy-prod.yml").read_text(encoding="utf-8")
    document = yaml.safe_load(text)
    triggers = document["on"]
    assert list(triggers) == ["workflow_dispatch"]
    assert "push" not in triggers
    assert document["jobs"]["apply"]["needs"] == "approve"
    assert document["jobs"]["apply"]["environment"] == "production"
    assert "deploy-production" in text
    assert "terraform apply" not in (ROOT / ".github/workflows/terraform-validation.yml").read_text(encoding="utf-8")

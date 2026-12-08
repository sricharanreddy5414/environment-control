import json
from pathlib import Path

import pytest

from um_platform.design_review import review_passed, review_repository
from um_platform.safe_files import (
    DOCUMENTATION_ALLOWLIST,
    TERRAFORM_REVIEW_ALLOWLIST,
    read_text,
    review_documentation,
    verification_summary,
)

ROOT = Path(__file__).resolve().parents[1]


def test_documentation_review_passes_and_hides_contents():
    checks = review_documentation(ROOT)
    assert [row["name"] for row in checks] == sorted(DOCUMENTATION_ALLOWLIST)
    assert review_passed(checks)
    for row in checks:
        assert row["detail"] == "allowlisted documentation"
        assert "BEGIN " not in str(row["detail"])


def test_repository_review_still_passes_through_the_allowlist():
    checks = review_repository(ROOT)
    assert review_passed(checks)


def test_reader_rejects_escape_and_sensitive_names(tmp_path: Path):
    root = tmp_path / "project"
    root.mkdir()
    (root / "README.md").write_text("Public project note.\n", encoding="utf-8")
    outside = tmp_path / "outside.env"
    outside.write_text("TOKEN=local\n", encoding="utf-8")
    allow = frozenset({"README.md", "../outside.env", "/etc/passwd", "secrets.pem", "id_rsa", ".env", "terraform.tfstate"})

    for relative in (
        "../outside.env",
        "..\\outside.env",
        "/etc/passwd",
        "README.md/../../outside.env",
        "secrets.pem",
        "id_rsa",
        ".env",
        "terraform.tfstate",
        "nested/../../outside.env",
        "",
    ):
        with pytest.raises(PermissionError) as caught:
            read_text(root, relative, allow)
        assert str(caught.value) == "path rejected"
        assert "outside" not in str(caught.value)
        assert "passwd" not in str(caught.value)

    assert read_text(root, "README.md", DOCUMENTATION_ALLOWLIST) == "Public project note.\n"


def test_environment_files_are_blocked_unless_they_are_the_known_review_paths(tmp_path: Path):
    root = tmp_path / "project"
    target = root / "terraform" / "environments" / "dev"
    target.mkdir(parents=True)
    text = 'enable_nat_gateway = false\n'
    (target / "terraform.tfvars").write_text(text, encoding="utf-8")
    with pytest.raises(PermissionError):
        read_text(root, "terraform/environments/dev/terraform.tfvars", DOCUMENTATION_ALLOWLIST)
    assert read_text(root, "terraform/environments/dev/terraform.tfvars", TERRAFORM_REVIEW_ALLOWLIST) == text
    extra = root / "custom.tfvars"
    extra.write_text(text, encoding="utf-8")
    with pytest.raises(PermissionError):
        read_text(root, "custom.tfvars", frozenset({"custom.tfvars"}))


def test_symlink_and_state_file_are_rejected(tmp_path: Path):
    root = tmp_path / "project"
    root.mkdir()
    outside = tmp_path / "private.key"
    outside.write_text("not for the dashboard\n", encoding="utf-8")
    link = root / "README.md"
    link.symlink_to(outside)
    with pytest.raises(PermissionError):
        read_text(root, "README.md", DOCUMENTATION_ALLOWLIST)

    state = root / "prod.tfstate"
    state.write_text("{}\n", encoding="utf-8")
    with pytest.raises(PermissionError):
        read_text(root, "prod.tfstate", frozenset({"prod.tfstate"}))


def test_secret_pattern_is_not_echoed(tmp_path: Path):
    root = tmp_path / "project"
    root.mkdir()
    for name in DOCUMENTATION_ALLOWLIST:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("safe\n", encoding="utf-8")
    key = "AKIA" + "IOSFODNN7EXAMPLE"
    (root / "README.md").write_text(f"leaked {key}\n", encoding="utf-8")
    checks = review_documentation(root)
    readme = next(row for row in checks if row["name"] == "README.md")
    assert readme["passed"] is False
    assert readme["detail"] == "secret-like pattern"
    assert key not in str(checks)


def test_verification_summary_drops_unexpected_fields(tmp_path: Path):
    artifact = tmp_path / "artifacts"
    artifact.mkdir()
    key = "AKIA" + "IOSFODNN7EXAMPLE"
    payload = {
        "generated_at": "2026-12-08T12:10:35+00:00",
        "opa_exit_code": 0,
        "design_review_passed": True,
        "note": f"secret {key}",
        "opa": [{"file": str(tmp_path / "secret")}],
    }
    (artifact / "last-verification.json").write_text(json.dumps(payload), encoding="utf-8")
    summary = verification_summary(tmp_path)
    assert summary is not None
    assert set(summary) == {"generated_at", "opa_exit_code", "design_review_passed", "note"}
    assert key not in str(summary)
    assert "secret" not in str(summary["note"])
    assert "not the expected sentence" in str(summary["note"])

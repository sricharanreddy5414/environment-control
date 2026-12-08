"""Read project files only from an explicit allowlist.

Callers cannot supply a path that escapes the project, follows a symlink,
or opens credentials, environment files, Terraform state, or private keys.
The recovery page uses the documentation allowlist and does not receive
file contents.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from um_platform.secret_scan import RULES

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DOCUMENTATION_ALLOWLIST = frozenset(
    {
        "README.md",
        "ARCHITECTURE.md",
        "SECURITY.md",
        "COST_GOVERNANCE.md",
        "COST_ESTIMATION.md",
        "DEPLOYMENT_GUIDE.md",
        "RECOVERY_GUIDE.md",
        "RECOVERY_PLAN.md",
        "CHANGE_MANAGEMENT.md",
        "DEMO_GUIDE.md",
    }
)

TERRAFORM_REVIEW_ALLOWLIST = frozenset(
    {
        "terraform/environments/dev/backend.tf",
        "terraform/environments/staging/backend.tf",
        "terraform/environments/prod/backend.tf",
        "terraform/environments/dev/terraform.tfvars",
        "terraform/environments/staging/terraform.tfvars",
        "terraform/environments/prod/terraform.tfvars",
        "terraform/modules/s3/main.tf",
        "terraform/modules/iam/policies.tf",
        "terraform/environments/dev/variables.tf",
        "terraform/bootstrap/variables.tf",
        "terraform/accounts/organization/variables.tf",
    }
)

VERIFICATION_ALLOWLIST = frozenset({"artifacts/last-verification.json"})

EXPECTED_NOTE = "Local verification only. No AWS API was called and no resource was created."
MAX_BYTES = 500_000
LOCAL_PATH = re.compile(r"(?i)(?:/home/|/users/|/agent/|/opt/|/var/|/tmp/|[a-z]:\\users\\)")
STAMP = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})")


def read_text(root: Path, relative: str, allowlist: frozenset[str]) -> str:
    """Return UTF-8 text for one allowlisted relative path, or raise PermissionError."""
    path = _confine(root, relative, allowlist)
    if path.stat().st_size > MAX_BYTES:
        raise PermissionError("path rejected")
    return path.read_text(encoding="utf-8")


def review_documentation(root: Path | None = None) -> list[dict[str, str | bool]]:
    """Check the documentation allowlist. Details never include file contents."""
    base = root or PROJECT_ROOT
    checks: list[dict[str, str | bool]] = []
    for relative in sorted(DOCUMENTATION_ALLOWLIST):
        try:
            text = read_text(base, relative, DOCUMENTATION_ALLOWLIST)
        except FileNotFoundError:
            checks.append({"name": relative, "passed": False, "detail": "missing"})
            continue
        except (PermissionError, OSError, UnicodeError):
            checks.append({"name": relative, "passed": False, "detail": "rejected"})
            continue
        problems: list[str] = []
        if _secret_like(text):
            problems.append("secret-like pattern")
        if LOCAL_PATH.search(text):
            problems.append("local path")
        checks.append(
            {
                "name": relative,
                "passed": not problems,
                "detail": "allowlisted documentation" if not problems else ", ".join(problems),
            }
        )
    return checks


def verification_summary(root: Path | None = None) -> dict[str, str | int | bool] | None:
    """Return the four public fields of the local verification record."""
    try:
        text = read_text(root or PROJECT_ROOT, "artifacts/last-verification.json", VERIFICATION_ALLOWLIST)
        document = json.loads(text)
    except (OSError, UnicodeError, json.JSONDecodeError, PermissionError, FileNotFoundError):
        return None
    if not isinstance(document, dict):
        return None
    code = document.get("opa_exit_code")
    passed = document.get("design_review_passed")
    if isinstance(code, bool) or not isinstance(code, int) or not isinstance(passed, bool):
        return None
    stamp = document.get("generated_at")
    if not isinstance(stamp, str) or STAMP.fullmatch(stamp) is None:
        stamp = "unavailable"
    note = document.get("note")
    if note != EXPECTED_NOTE:
        note = "Local verification only. The stored note was not the expected sentence, so it was not displayed."
    return {
        "generated_at": stamp,
        "opa_exit_code": code,
        "design_review_passed": passed,
        "note": note,
    }


def _confine(root: Path, relative: str, allowlist: frozenset[str]) -> Path:
    if not isinstance(relative, str) or not relative or "\x00" in relative or "\\" in relative:
        raise PermissionError("path rejected")
    if relative.startswith("/") or relative not in allowlist:
        raise PermissionError("path rejected")
    parts = Path(relative).parts
    if not parts or ".." in parts or any(part in {"", ".", ".."} for part in parts):
        raise PermissionError("path rejected")
    if _sensitive(relative):
        raise PermissionError("path rejected")
    base = Path(root).resolve()
    if not base.is_dir():
        raise PermissionError("path rejected")
    current = base
    for part in parts:
        current = current / part
        if current.is_symlink():
            raise PermissionError("path rejected")
    if not current.is_file():
        raise FileNotFoundError("missing")
    resolved = current.resolve()
    try:
        resolved.relative_to(base)
    except ValueError:
        raise PermissionError("path rejected") from None
    return resolved


def _sensitive(relative: str) -> bool:
    name = Path(relative).name.lower()
    if name.startswith(".env") or name in {
        "credentials",
        "credentials.json",
        "id_rsa",
        "id_ed25519",
        "secrets.toml",
    }:
        return True
    blocked_suffixes = (".pem", ".key", ".p12", ".tfstate", ".tfstate.backup", ".tfvars", ".auto.tfvars")
    if name.endswith(blocked_suffixes) and relative not in TERRAFORM_REVIEW_ALLOWLIST:
        return True
    return False


def _secret_like(text: str) -> bool:
    return any(pattern.search(text) for _, pattern in RULES)

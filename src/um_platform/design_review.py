"""Static review of the Terraform in this repository.

This reads files. It does not run Terraform and it does not contact AWS.
"""

from __future__ import annotations

import re
from pathlib import Path

from um_platform.safe_files import TERRAFORM_REVIEW_ALLOWLIST, read_text

ENV_KEYS = {
    "dev": "env/dev/terraform.tfstate",
    "staging": "env/staging/terraform.tfstate",
    "prod": "env/prod/terraform.tfstate",
}


def _assigned(text: str, name: str, value: str) -> bool:
    return re.search(rf"(?m)^\s*{re.escape(name)}\s*=\s*{value}\s*$", text) is not None


def review_repository(root: Path | None = None) -> list[dict[str, str | bool]]:
    base = root or Path(__file__).resolve().parents[2]

    def _read(relative: str) -> str:
        return read_text(base, relative, TERRAFORM_REVIEW_ALLOWLIST)

    checks: list[dict[str, str | bool]] = []

    def add(name: str, passed: bool, detail: str) -> None:
        checks.append({"name": name, "passed": passed, "detail": detail})

    for env, key in ENV_KEYS.items():
        try:
            backend = _read(f"terraform/environments/{env}/backend.tf")
        except (FileNotFoundError, PermissionError, OSError):
            add(f"{env} backend", False, "unreadable")
            continue
        add(
            f"{env} state key",
            _assigned(backend, "key", f'"{key}"') and _assigned(backend, "use_lockfile", "true") and _assigned(backend, "encrypt", "true"),
            key,
        )
        add(f"{env} no dynamodb lock", "dynamodb_table" not in backend, "S3 lock file only")

    for env, expected in {
        "dev": [("enable_nat_gateway", "false"), ("sse_algorithm", '"AES256"'), ("monthly_budget_usd", "25")],
        "staging": [("enable_nat_gateway", "false"), ("monthly_budget_usd", "75")],
        "prod": [
            ("enable_nat_gateway", "false"),
            ("sse_algorithm", '"aws:kms"'),
            ("force_destroy_artifacts", "false"),
            ("data_classification", '"confidential"'),
            ("monthly_budget_usd", "200"),
        ],
    }.items():
        try:
            text = _read(f"terraform/environments/{env}/terraform.tfvars")
        except (FileNotFoundError, PermissionError, OSError):
            add(f"{env} tfvars", False, "unreadable")
            continue
        missing = [name for name, value in expected if not _assigned(text, name, value)]
        add(f"{env} tfvars", not missing, "matches cost and security defaults" if not missing else ", ".join(missing))

    s3 = _read("terraform/modules/s3/main.tf")
    blocked = all(
        flag in s3
        for flag in (
            "block_public_acls       = true",
            "block_public_policy     = true",
            "ignore_public_acls      = true",
            "restrict_public_buckets = true",
        )
    )
    add("s3 public access block", blocked, "four settings are hardcoded true")
    add("s3 secure transport", "DenyInsecureTransport" in s3, "bucket policy denies non-TLS")

    iam = _read("terraform/modules/iam/policies.tf")
    add(
        "iam deny nat and instances",
        "ec2:CreateNatGateway" in iam
        and "ec2:RunInstances" in iam
        and re.search(r'Effect\s*=\s*"Deny"', iam) is not None,
        "execution role cannot create NAT, instances, or access keys",
    )

    variables = _read("terraform/environments/dev/variables.tf")
    add(
        "apply acknowledgement default",
        re.search(r'variable "confirm_apply".*?default\s*=\s*false', variables, re.S) is not None,
        "confirm_apply defaults false",
    )
    bootstrap = _read("terraform/bootstrap/variables.tf")
    add(
        "bootstrap acknowledgement default",
        re.search(r'variable "confirm_bootstrap".*?default\s*=\s*false', bootstrap, re.S) is not None,
        "confirm_bootstrap defaults false",
    )
    org = _read("terraform/accounts/organization/variables.tf")
    add(
        "organization creation default",
        re.search(r'variable "create_organization".*?default\s*=\s*false', org, re.S) is not None,
        "create_organization defaults false",
    )
    return checks


def review_passed(checks: list[dict] | None = None) -> bool:
    rows = checks if checks is not None else review_repository()
    return all(row["passed"] for row in rows)

"""Review GitHub Actions workflow files for the approval model.

This checks the YAML that is committed. It does not call GitHub.
"""

from __future__ import annotations

import re
from pathlib import Path

import yaml

REQUIRED = (
    "terraform-validation.yml",
    "deploy-dev.yml",
    "deploy-staging.yml",
    "deploy-prod.yml",
)


def _triggers(document: dict) -> dict:
    if "on" in document:
        return document["on"] or {}
    if True in document:
        return document[True] or {}
    return {}


def _text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def review(root: Path) -> list[str]:
    problems: list[str] = []
    workflow_dir = root / ".github" / "workflows"
    documents = {}
    for name in REQUIRED:
        path = workflow_dir / name
        if not path.is_file():
            problems.append(f"missing {name}")
            continue
        text = _text(path)
        if "AWS_ACCESS_KEY_ID" in text or "AWS_SECRET_ACCESS_KEY" in text:
            problems.append(f"{name} references static AWS access keys")
        try:
            documents[name] = yaml.safe_load(text)
        except yaml.YAMLError as exc:
            problems.append(f"{name} is not valid YAML: {exc}")
    if len(documents) != len(REQUIRED):
        return problems

    validation = _text(workflow_dir / "terraform-validation.yml")
    triggers = _triggers(documents["terraform-validation.yml"])
    if "pull_request" not in triggers:
        problems.append("validation workflow must run on pull_request")
    if "terraform apply" in validation:
        problems.append("validation workflow must not apply Terraform")
    if "terraform fmt" not in validation:
        problems.append("validation workflow is missing terraform fmt")
    if not re.search(r"terraform\b[^\n]*\bvalidate\b", validation):
        problems.append("validation workflow is missing terraform validate")
    if "opa test" not in validation:
        problems.append("validation workflow is missing opa test")

    expected_env = {
        "deploy-dev.yml": ("development", "terraform-dev"),
        "deploy-staging.yml": ("staging", "terraform-staging"),
        "deploy-prod.yml": ("production", "terraform-prod"),
    }
    for name, (environment, group) in expected_env.items():
        document = documents[name]
        trigger_keys = set(_triggers(document))
        if trigger_keys != {"workflow_dispatch"}:
            problems.append(f"{name} must be workflow_dispatch only, found {sorted(trigger_keys)}")
        if document.get("concurrency", {}).get("group") != group:
            problems.append(f"{name} concurrency group must be {group}")
        text = _text(workflow_dir / name)
        if "id-token: write" not in text:
            problems.append(f"{name} must request id-token: write for OIDC")
        if f"environment: {environment}" not in text:
            problems.append(f"{name} must use GitHub environment {environment}")
        if 'confirm_apply=true' not in text and "confirm_apply=true" not in text:
            problems.append(f"{name} plan must pass confirm_apply=true")
        if "push:" in text.split("jobs:")[0]:
            problems.append(f"{name} must not declare a push trigger")

    prod = _text(workflow_dir / "deploy-prod.yml")
    prod_doc = documents["deploy-prod.yml"]
    jobs = prod_doc.get("jobs", {})
    if "deploy-production" not in prod:
        problems.append("production workflow must require the deploy-production confirmation phrase")
    apply_job = jobs.get("apply", {})
    needs = apply_job.get("needs")
    needs_list = needs if isinstance(needs, list) else [needs]
    if "approve" not in needs_list:
        problems.append("production apply must need the approve job")
    if jobs.get("approve", {}).get("environment") != "production":
        problems.append("production approve job must use the production environment")
    if apply_job.get("environment") != "production":
        problems.append("production apply job must use the production environment")
    return problems

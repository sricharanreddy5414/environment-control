"""Run OPA against a Terraform plan JSON document."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class PolicyGateError(RuntimeError):
    pass


def evaluate(plan_path: Path, policy_dir: Path | None = None, opa_bin: str = "opa") -> list[str]:
    """Return denial messages. An empty list means the plan passed."""
    opa = shutil.which(opa_bin)
    if opa is None:
        raise PolicyGateError("opa is not on PATH")
    policies = policy_dir or ROOT / "policies"
    completed = subprocess.run(
        [
            opa,
            "eval",
            "--format",
            "json",
            "--data",
            str(policies),
            "--input",
            str(plan_path),
            "data.terraform.main.deny",
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    if completed.returncode != 0:
        detail = (completed.stderr or completed.stdout).strip()
        raise PolicyGateError(detail or "opa eval failed")
    payload = json.loads(completed.stdout)
    expressions = payload.get("result", [{}])[0].get("expressions", [])
    if not expressions:
        return []
    value = expressions[0].get("value", [])
    if isinstance(value, list):
        return [str(item) for item in value]
    return [str(value)]

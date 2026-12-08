#!/usr/bin/env python3
"""Record the OPA result and the static design review for the dashboard."""

from __future__ import annotations

import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from um_platform.design_review import review_repository

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    completed = subprocess.run(
        ["opa", "test", "policies", "--format", "json"],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    try:
        opa_payload = json.loads(completed.stdout or "{}")
    except json.JSONDecodeError:
        opa_payload = {"raw": completed.stdout, "stderr": completed.stderr}
    checks = review_repository(ROOT)
    document = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "command": "opa test policies --format json",
        "opa_exit_code": completed.returncode,
        "opa": opa_payload,
        "design_review_passed": all(item["passed"] for item in checks),
        "note": "Local verification only. No AWS API was called and no resource was created.",
    }
    destination = ROOT / "artifacts" / "last-verification.json"
    destination.parent.mkdir(exist_ok=True)
    destination.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {destination}")
    return 0 if completed.returncode == 0 and document["design_review_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

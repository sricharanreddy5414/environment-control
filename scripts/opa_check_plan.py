#!/usr/bin/env python3
"""Evaluate a Terraform plan JSON file with the OPA bundle. Exit 1 on any denial."""

from __future__ import annotations

import sys
from pathlib import Path

from um_platform.policy_gate import PolicyGateError, evaluate


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: opa_check_plan.py PLAN.json", file=sys.stderr)
        return 2
    try:
        denials = evaluate(Path(argv[1]))
    except PolicyGateError as exc:
        print(exc, file=sys.stderr)
        return 2
    if denials:
        print(f"OPA denials: {len(denials)}")
        for denial in denials:
            print(f"- {denial}")
        return 1
    print("OPA: no denials")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

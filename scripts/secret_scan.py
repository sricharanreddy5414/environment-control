#!/usr/bin/env python3
"""Scan the repository and print rule ids only. Exit 1 when a secret pattern matches."""

from __future__ import annotations

import sys
from pathlib import Path

from um_platform.secret_scan import scan_repo


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    findings = scan_repo(root)
    if not findings:
        print("secret scan: no findings")
        return 0
    for finding in findings:
        print(f"{finding['path']}:{finding['line']}: {finding['rule']}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

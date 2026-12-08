#!/usr/bin/env python3
"""Exit 1 when a GitHub Actions workflow breaks the approval model."""

from __future__ import annotations

import sys
from pathlib import Path

from um_platform.workflow_review import review


def main() -> int:
    problems = review(Path(__file__).resolve().parents[1])
    if not problems:
        print("workflow review: approval model holds")
        return 0
    for problem in problems:
        print(problem)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

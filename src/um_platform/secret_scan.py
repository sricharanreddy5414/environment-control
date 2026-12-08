"""Repository secret scan.

Findings report the rule and location only. The matched value is not printed.
"""

from __future__ import annotations

import re
from pathlib import Path

RULES = (
    ("aws-access-key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("private-key", re.compile(r"-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----")),
    ("github-token", re.compile(r"ghp_[A-Za-z0-9]{20,}")),
    ("slack-token", re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}")),
    (
        "aws-secret-assignment",
        re.compile(r"(?i)aws_secret_access_key\s*=\s*['\"][A-Za-z0-9/+=]{20,}"),
    ),
)

SKIP_DIRS = {".git", ".venv", "venv", ".terraform", "__pycache__", ".pytest_cache", "node_modules"}
MAX_BYTES = 1_000_000


def scan_paths(paths: list[Path]) -> list[dict[str, str | int]]:
    findings: list[dict[str, str | int]] = []
    for path in paths:
        if path.is_dir():
            for file in path.rglob("*"):
                if not file.is_file() or any(part in SKIP_DIRS for part in file.parts):
                    continue
                findings.extend(_scan_file(file))
        elif path.is_file():
            findings.extend(_scan_file(path))
    return findings


def _scan_file(path: Path) -> list[dict[str, str | int]]:
    if path.stat().st_size > MAX_BYTES:
        return []
    try:
        text = path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return []
    findings = []
    for number, line in enumerate(text.splitlines(), start=1):
        for rule, pattern in RULES:
            if pattern.search(line):
                findings.append({"path": str(path), "line": number, "rule": rule})
    return findings


def scan_repo(root: Path) -> list[dict[str, str | int]]:
    return scan_paths([root])

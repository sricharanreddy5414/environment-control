from pathlib import Path

from um_platform.secret_scan import scan_paths, scan_repo

ROOT = Path(__file__).resolve().parents[1]


def test_repo_has_no_secret_findings():
    assert scan_repo(ROOT) == []


def test_scanner_reports_a_key_without_echoing_it(tmp_path):
    key = "AKIA" + "IOSFODNN7EXAMPLE"
    (tmp_path / "leak.txt").write_text(f"aws_access_key_id={key}\n", encoding="utf-8")
    findings = scan_paths([tmp_path])
    assert len(findings) == 1
    assert findings[0]["rule"] == "aws-access-key"
    assert key not in str(findings[0])

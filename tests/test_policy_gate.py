from pathlib import Path

from um_platform.policy_gate import evaluate

ROOT = Path(__file__).resolve().parents[1]


def test_compliant_fixture_has_no_denials():
    assert evaluate(ROOT / "testdata/plans/compliant.json") == []


def test_public_ssh_fixture_is_denied():
    denials = evaluate(ROOT / "testdata/plans/public_ssh.json")
    assert denials
    assert any("dangerous" in denial.lower() or "ssh" in denial.lower() or "ingress" in denial.lower() for denial in denials)

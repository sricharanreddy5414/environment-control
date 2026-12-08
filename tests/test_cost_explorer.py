import pytest

from um_platform.cost_explorer import (
    CostExplorerDisabled,
    fetch_month_to_date,
    live_mode_enabled,
    parse_cost_and_usage,
    public_error,
)


def test_live_mode_is_off_by_default(monkeypatch):
    monkeypatch.delenv("UM_COST_EXPLORER", raising=False)
    assert live_mode_enabled() is False


def test_fetch_does_not_call_aws_when_disabled(monkeypatch):
    monkeypatch.delenv("UM_COST_EXPLORER", raising=False)

    def boom():
        raise AssertionError("Cost Explorer client was constructed")

    with pytest.raises(CostExplorerDisabled):
        fetch_month_to_date(client_factory=boom)


def test_parse_keeps_only_known_environments():
    payload = {
        "ResultsByTime": [
            {
                "Groups": [
                    {
                        "Keys": ["Environment$dev", "Amazon Simple Storage Service"],
                        "Metrics": {"UnblendedCost": {"Amount": "1.25", "Unit": "USD"}},
                    },
                    {
                        "Keys": ["Environment$qa", "Amazon Simple Storage Service"],
                        "Metrics": {"UnblendedCost": {"Amount": "9.00", "Unit": "USD"}},
                    },
                    {
                        "Keys": ["Environment$prod", "AWS Key Management Service"],
                        "Metrics": {"UnblendedCost": {"Amount": "1.00", "Unit": "USD"}},
                    },
                ]
            }
        ]
    }
    parsed = parse_cost_and_usage(payload)
    assert parsed["dev"]["total"] == 1.25
    assert parsed["prod"]["services"]["AWS Key Management Service"] == 1.00
    assert parsed["staging"]["total"] == 0.0
    assert "qa" not in parsed


def test_public_error_redacts_a_key(monkeypatch):
    monkeypatch.setenv("UM_COST_EXPLORER", "live")
    key = "AKIA" + "IOSFODNN7EXAMPLE"
    secret = "supersecret" + "value123456"
    message = public_error(RuntimeError(f"failed for {key} and secret_access_key={secret}"))
    assert key not in message
    assert secret not in message


def test_live_fetch_uses_the_fixed_filter(monkeypatch):
    monkeypatch.setenv("UM_COST_EXPLORER", "live")
    seen = {}

    class FakeClient:
        def get_cost_and_usage(self, **request):
            seen.update(request)
            return {"ResultsByTime": []}

    result = fetch_month_to_date(client_factory=lambda: FakeClient())
    assert set(result) == {"dev", "staging", "prod"}
    assert seen["Filter"]["Tags"]["Values"] == ["dev", "staging", "prod"]
    assert seen["Metrics"] == ["UnblendedCost"]

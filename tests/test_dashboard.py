import sys
from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]


def _visible(app: AppTest) -> str:
    chunks: list[str] = []
    for attr in ("markdown", "title", "header", "subheader", "caption", "info", "success", "error", "warning", "text", "json"):
        for node in getattr(app, attr, []):
            value = getattr(node, "value", None)
            if isinstance(value, str):
                chunks.append(value)
    return "\n".join(chunks)


def test_dashboard_renders_without_an_exception():
    app = AppTest.from_file(str(ROOT / "dashboard/app.py"), default_timeout=60)
    app.run()
    assert not app.exception
    titles = [node.value for node in app.title]
    assert any("Infrastructure control plane" in title for title in titles)
    for page in (
        "Development",
        "Staging",
        "Production",
        "Deployment history",
        "Promotion pipeline",
        "Approval gates",
        "OPA policy results",
        "Cost breakdown",
        "Monthly cost charts",
        "Recovery status",
    ):
        app.sidebar.radio[0].set_value(page).run()
        assert not app.exception, page
        visible = _visible(app)
        assert "SIMULATED" in visible
        assert "/home/" not in visible
        assert "/agent/" not in visible
        assert "AKIA" not in visible
        assert "AWS_SECRET" not in visible


def test_dashboard_ignores_aws_environment(monkeypatch):
    monkeypatch.setenv("UM_COST_EXPLORER", "live")
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "test-access")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "test-secret")
    monkeypatch.setenv("UM_CE_ACCESS_KEY_ID", "test-access")
    monkeypatch.setenv("UM_CE_SECRET_ACCESS_KEY", "test-secret")
    sys.path.insert(0, str(ROOT / "dashboard"))
    import views

    source = (ROOT / "dashboard" / "views.py").read_text(encoding="utf-8")
    assert "boto3" not in source
    assert "fetch_month_to_date" not in source
    costs = views._costs()
    assert costs["source"] == "simulated"
    assert "boto3" not in sys.modules

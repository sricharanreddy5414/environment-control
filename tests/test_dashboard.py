from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]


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

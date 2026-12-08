"""Pages for the local infrastructure control plane."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from um_platform.cost import budget_variance, environment_share, nat_monthly_estimate
from um_platform.cost_explorer import fetch_month_to_date, live_mode_enabled, public_error
from um_platform.design_review import review_repository
from um_platform.sample_data import (
    DEPLOYMENTS,
    PIPELINE,
    POLICY_SCENARIOS,
    cost_snapshot,
    designed_resources,
)
from um_platform.sample_data import ENVIRONMENTS
from um_platform.status import fleet_summary, promotion_blockers

ROOT = Path(__file__).resolve().parents[1]
PAGES = [
    "Executive overview",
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
]
ENV_BY_PAGE = {
    "Development": "dev",
    "Staging": "staging",
    "Production": "prod",
}
COLORS = {"dev": "#6ea8fe", "staging": "#f5c16c", "prod": "#e38bba"}


def render() -> None:
    _css()
    page = st.sidebar.radio("Navigate", PAGES, label_visibility="collapsed")
    st.sidebar.caption("Local-only mode. No AWS account is connected.")
    costs = _costs()
    if page == "Executive overview":
        _overview(costs)
    elif page in ENV_BY_PAGE:
        _environment(ENV_BY_PAGE[page], costs)
    elif page == "Deployment history":
        _history()
    elif page == "Promotion pipeline":
        _pipeline()
    elif page == "Approval gates":
        _approvals()
    elif page == "OPA policy results":
        _policies()
    elif page == "Cost breakdown":
        _cost_breakdown(costs)
    elif page == "Monthly cost charts":
        _monthly(costs)
    else:
        _recovery()


def _css() -> None:
    st.markdown(
        """
        <style>
        div[data-testid="stMetric"] {
          background: #121a2b;
          border: 1px solid #243049;
          padding: 12px 14px;
          border-radius: 12px;
        }
        .banner {
          background: #3a2a12;
          color: #f8e7c0;
          border: 1px solid #8a6a2f;
          padding: 10px 14px;
          border-radius: 10px;
          margin-bottom: 14px;
        }
        .banner strong { color: #f5c16c; }
        .live-banner {
          background: #143026;
          color: #d7f5e8;
          border: 1px solid #2f8a62;
          padding: 10px 14px;
          border-radius: 10px;
          margin-bottom: 14px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _banner(costs: dict | None = None) -> None:
    source = (costs or {}).get("source", "simulated")
    if source == "cost-explorer":
        st.markdown(
            '<div class="live-banner"><strong>COST EXPLORER</strong> '
            "Month-to-date cost on this page came from AWS. "
            "Deployment history, health, and the rest of the control plane stay simulated.</div>",
            unsafe_allow_html=True,
        )
        return
    reason = (costs or {}).get("fallback_reason")
    extra = f" Live Cost Explorer was not used ({reason})." if reason else ""
    st.markdown(
        '<div class="banner"><strong>SIMULATED</strong> '
        "Figures on this page are local sample data for the internship demonstration. "
        "No AWS resource has been created from this project."
        f"{extra}</div>",
        unsafe_allow_html=True,
    )


def _costs() -> dict:
    snapshot = cost_snapshot()
    if not live_mode_enabled():
        return snapshot
    try:
        with st.spinner("Reading AWS Cost Explorer"):
            snapshot["month_to_date"] = fetch_month_to_date()
        snapshot["source"] = "cost-explorer"
    except Exception as exc:
        snapshot["fallback_reason"] = public_error(exc)
    return snapshot


def _style(fig: go.Figure, title: str) -> go.Figure:
    fig.update_layout(
        title=title,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#121a2b",
        font={"color": "#e7eefc"},
        margin={"l": 40, "r": 16, "t": 56, "b": 40},
        legend={"bgcolor": "rgba(0,0,0,0)"},
    )
    fig.update_xaxes(gridcolor="#243049")
    fig.update_yaxes(gridcolor="#243049")
    return fig


def _overview(costs: dict) -> None:
    _banner(costs)
    st.title("Infrastructure control plane")
    st.write(
        "Dev, staging, and production are separate Terraform roots, separate state keys, "
        "and, in the target design, separate AWS accounts. This view is the operating picture "
        "for that design. Account IDs shown here are placeholders."
    )
    summary = fleet_summary(ENVIRONMENTS)
    month = costs["month_to_date"]
    spend = round(sum(item["total"] for item in month.values()), 2)
    left, middle, right, far = st.columns(4)
    left.metric("Environments", summary["total"])
    middle.metric("Healthy in the simulation", summary["healthy"])
    right.metric("Needs attention", summary["attention"])
    far.metric("December month-to-date", f"${spend:.2f}")
    st.caption(f"Data source: {costs['source'].upper()}. As of {costs['as_of']}.")

    names = [ENVIRONMENTS[key]["title"] for key in ("dev", "staging", "prod")]
    values = [month[key]["total"] for key in ("dev", "staging", "prod")]
    fig = go.Figure(go.Bar(
        x=names,
        y=values,
        marker_color=[COLORS["dev"], COLORS["staging"], COLORS["prod"]],
        text=[f"${value:.2f}" for value in values],
        textposition="outside",
    ))
    st.plotly_chart(
        _style(fig, "Simulated month-to-date spend by environment"),
        width="stretch",
        theme=None,
        alt="Bar chart of simulated December spend for development, staging, and production",
    )
    st.subheader("Designed account map")
    st.dataframe(
        pd.DataFrame([
            {"Account": "Management", "Placeholder ID": "111111111111", "Role": "State bootstrap and organization design"},
            {"Account": "Development", "Placeholder ID": "222222222222", "Role": "Dev workload stack"},
            {"Account": "Staging", "Placeholder ID": "333333333333", "Role": "Staging workload stack"},
            {"Account": "Production", "Placeholder ID": "444444444444", "Role": "Production workload stack"},
        ]),
        width="stretch",
        hide_index=True,
    )
    avoided = nat_monthly_estimate()
    st.info(
        f"NAT Gateways are off in every environment. A single gateway is a planning estimate of "
        f"${avoided:.2f} per month before data processing, and that estimate was not taken from a bill."
    )


def _environment(key: str, costs: dict) -> None:
    _banner(costs)
    env = ENVIRONMENTS[key]
    st.title(env["title"])
    st.write(env["health_detail"])
    one, two, three, four = st.columns(4)
    one.metric("Health", env["health"])
    two.metric("VPC", env["vpc_cidr"])
    three.metric("Encryption", env["encryption"])
    variance = budget_variance(costs["month_to_date"][key]["total"], env["budget_usd"])
    four.metric("Budget used", f"{variance['percent_used']}%", delta=f"${variance['remaining']:.2f} left")
    st.dataframe(
        pd.DataFrame([
            {"Setting": "Placeholder account", "Value": env["account_id"]},
            {"Setting": "Region", "Value": env["region"]},
            {"Setting": "State key", "Value": env["state_key"]},
            {"Setting": "State bucket placeholder", "Value": env["state_bucket"]},
            {"Setting": "NAT gateway", "Value": "disabled" if not env["nat_enabled"] else "enabled"},
            {"Setting": "Flow logs", "Value": "disabled" if not env["flow_logs"] else "enabled"},
            {"Setting": "force_destroy", "Value": str(env["force_destroy"]).lower()},
            {"Setting": "Log retention", "Value": f"{env['log_retention_days']} days"},
            {"Setting": "Monthly ceiling", "Value": f"${env['budget_usd']:.0f}"},
            {"Setting": "Cost center", "Value": env["cost_center"]},
            {"Setting": "GitHub environment", "Value": env["github_environment"]},
            {"Setting": "Data classification", "Value": env["data_classification"]},
        ]),
        width="stretch",
        hide_index=True,
    )
    st.subheader("Resources in the Terraform design")
    st.caption("This inventory is the module composition. It is not a list of resources that exist in AWS.")
    for item in designed_resources(key):
        st.write(f"- {item}")
    if not designed_resources(key):
        st.info("No resources are designed for this environment.")


def _history() -> None:
    _banner()
    st.title("Deployment history")
    st.write("These rows illustrate how the pipeline would read during a review. They are not GitHub Actions runs.")
    frame = pd.DataFrame(DEPLOYMENTS)
    if frame.empty:
        st.info("No simulated deployments are recorded.")
        return
    st.dataframe(frame, width="stretch", hide_index=True)
    counts = frame.groupby(["environment", "result"]).size().reset_index(name="count")
    fig = go.Figure()
    for result in sorted(counts["result"].unique()):
        subset = counts[counts["result"] == result]
        fig.add_bar(name=result, x=subset["environment"], y=subset["count"])
    fig.update_layout(barmode="stack")
    st.plotly_chart(
        _style(fig, "Simulated activity by environment and result"),
        width="stretch",
        theme=None,
        alt="Stacked bar chart of simulated deployment results",
    )


def _pipeline() -> None:
    _banner()
    st.title("Promotion pipeline")
    st.write("A change moves from dev to staging to production only when the gates for the target are met.")
    columns = st.columns(3)
    for column, stage in zip(columns, PIPELINE):
        with column:
            st.metric(stage["environment"], stage["state"])
            st.write(stage["detail"])
    evidence = {
        "dev": {"tests_pass": True, "opa_pass": True, "change_ticket": True},
        "staging": {"tests_pass": True, "opa_pass": True, "change_ticket": True, "reviewer_approval": False},
        "prod": {
            "tests_pass": True,
            "opa_pass": True,
            "change_ticket": True,
            "reviewer_approval": False,
            "manual_approval": False,
            "confirmation_phrase": False,
        },
    }
    rows = []
    for target, gates in evidence.items():
        blockers = promotion_blockers(target, gates)
        rows.append({
            "Target": target,
            "Promotion allowed": "yes" if not blockers else "no",
            "Missing gates": ", ".join(blockers) if blockers else "none",
        })
    st.subheader("Simulated gate evaluation")
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)


def _approvals() -> None:
    _banner()
    st.title("Approval gates")
    st.write(
        "Production cannot deploy from a push. A person must dispatch the workflow, type "
        "`deploy-production`, and pass the required reviewers on the production GitHub environment."
    )
    frame = pd.DataFrame(cost_snapshot()["approval_gates"])
    frame["automatic"] = frame["automatic"].map({True: "yes", False: "no"})
    frame["can_apply"] = frame["can_apply"].map({True: "workflow can apply after approval", False: "workflow cannot apply"})
    st.dataframe(frame, width="stretch", hide_index=True)
    st.subheader("Still requires your explicit approval")
    st.write(
        "- `terraform apply` in any account\n"
        "- Creating the Organizations accounts\n"
        "- Bootstrapping the state bucket\n"
        "- Enabling a NAT Gateway, flow logs, EC2, or RDS\n"
        "- Turning on the paid Cost Explorer API"
    )


def _policies() -> None:
    _banner()
    st.title("OPA policy results")
    st.write(
        "The policies in `policies/` deny public S3 access, missing encryption, missing tags, "
        "dangerous security group rules, unapproved NAT gateways, and weak production settings. "
        "The table below is a simulated reading of those rules, separate from a fresh `opa test` run."
    )
    st.dataframe(pd.DataFrame(POLICY_SCENARIOS), width="stretch", hide_index=True)
    passed = sum(1 for row in POLICY_SCENARIOS if row["result"] == "pass")
    failed = sum(1 for row in POLICY_SCENARIOS if row["result"] == "fail")
    fig = go.Figure(go.Pie(
        labels=["Pass scenarios", "Fail scenarios"],
        values=[passed, failed],
        marker={"colors": ["#3dd68c", "#ff6b6b"]},
        hole=0.55,
    ))
    st.plotly_chart(
        _style(fig, "Simulated policy scenarios"),
        width="stretch",
        theme=None,
        alt="Donut chart of simulated policy pass and fail scenarios",
    )
    artifact = ROOT / "artifacts" / "last-verification.json"
    st.subheader("Last recorded local verification")
    if not artifact.is_file():
        st.info("No artifacts/last-verification.json yet. Run `make verify` to record one.")
        return
    document = json.loads(artifact.read_text(encoding="utf-8"))
    st.write(f"Recorded at {document.get('generated_at', 'unknown time')}. {document.get('note', '')}")
    opa = document.get("opa", {})
    if isinstance(opa, dict) and "fail" in str(opa):
        st.json({"opa_exit_code": document.get("opa_exit_code"), "design_review_passed": document.get("design_review_passed")})
    else:
        st.json({"opa_exit_code": document.get("opa_exit_code"), "design_review_passed": document.get("design_review_passed")})


def _cost_breakdown(costs: dict) -> None:
    _banner(costs)
    st.title("Environment cost breakdown")
    month = costs["month_to_date"]
    rows = []
    for key, payload in month.items():
        for service, amount in payload["services"].items():
            rows.append({"Environment": key, "Service": service, "USD": amount})
    frame = pd.DataFrame(rows)
    if frame.empty:
        st.info("No cost rows are available.")
        return
    st.dataframe(frame, width="stretch", hide_index=True)
    totals = {key: payload["total"] for key, payload in month.items()}
    shares = environment_share(totals)
    fig = go.Figure(go.Pie(
        labels=list(shares),
        values=list(totals.values()),
        marker={"colors": [COLORS[key] for key in shares]},
        hole=0.45,
    ))
    st.plotly_chart(
        _style(fig, "Share of month-to-date spend"),
        width="stretch",
        theme=None,
        alt="Pie chart of spend share by environment",
    )
    variance_rows = []
    for key, payload in month.items():
        variance = budget_variance(payload["total"], ENVIRONMENTS[key]["budget_usd"])
        variance_rows.append({"Environment": key, **variance})
    st.subheader("Against the monthly ceiling")
    st.dataframe(pd.DataFrame(variance_rows), width="stretch", hide_index=True)


def _monthly(costs: dict) -> None:
    _banner(costs)
    st.title("Monthly cost charts")
    if costs["source"] == "cost-explorer":
        st.caption("The history series stays simulated. Only the current month-to-date total can come from Cost Explorer.")
    else:
        st.caption("December is month-to-date through 8 December 2026 in the sample, not a full month.")
    history = costs["history"]
    if not history:
        st.info("No monthly history is available.")
        return
    fig = go.Figure()
    for key in ("dev", "staging", "prod"):
        fig.add_scatter(
            name=ENVIRONMENTS[key]["title"],
            x=[row["month"] for row in history],
            y=[row["environments"][key] for row in history],
            mode="lines+markers",
            line={"color": COLORS[key]},
        )
    st.plotly_chart(
        _style(fig, "Monthly environment spend"),
        width="stretch",
        theme=None,
        alt="Line chart of monthly simulated spend for three environments",
    )
    total = go.Figure(go.Bar(
        x=[row["month"] for row in history],
        y=[row["total"] for row in history],
        marker_color="#8eb6ff",
    ))
    st.plotly_chart(
        _style(total, "Combined monthly total"),
        width="stretch",
        theme=None,
        alt="Bar chart of combined monthly simulated spend",
    )


def _recovery() -> None:
    _banner()
    st.title("Infrastructure recovery status")
    st.write(
        "The checks below read the Terraform in this checkout. They confirm the design: "
        "encrypted S3 state, versioned buckets, separate keys, and S3 lock files. "
        "They do not prove that a bucket exists."
    )
    try:
        checks = review_repository()
    except Exception as exc:
        st.error(f"Design review could not read the repository: {exc}")
        checks = []
    if not checks:
        st.info("No design checks were produced.")
    else:
        frame = pd.DataFrame(checks)
        frame["passed"] = frame["passed"].map({True: "pass", False: "fail"})
        st.dataframe(frame, width="stretch", hide_index=True)
        failed = [row for row in checks if not row["passed"]]
        if failed:
            st.error(f"{len(failed)} design check(s) failed.")
        else:
            st.success(f"All {len(checks)} repository design checks passed.")
    st.subheader("Simulated recovery drill")
    st.dataframe(
        pd.DataFrame([
            {"Step": "Identify the state key", "Result": "not run", "Note": "Keys are env/dev, env/staging, and env/prod."},
            {"Step": "Read the lock object", "Result": "not run", "Note": "A stuck lock is <key>.tflock. No lock exists because nothing has been applied."},
            {"Step": "Restore a previous state version", "Result": "not run", "Note": "Versioning is in the S3 module. No version has been written."},
        ]),
        width="stretch",
        hide_index=True,
    )
    st.caption("RPO target in the design is the last successful state write. RTO target is a re-apply from that state. Neither has been measured.")

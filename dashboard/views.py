"""Pages for the local infrastructure control plane."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from um_platform.cost import budget_variance, environment_share, nat_monthly_estimate
from um_platform.safe_files import review_documentation, verification_summary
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
    st.sidebar.caption(
        "Public review copy. Every cost, health, and deployment figure is SIMULATED. "
        "Account IDs are PLACEHOLDER. This app does not call AWS."
    )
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
          padding: 12px 14px 14px 14px;
          border-radius: 12px;
          height: 100%;
          min-height: 108px;
        }
        div[data-testid="stMetric"] label,
        div[data-testid="stMetric"] [data-testid="stMetricLabel"],
        div[data-testid="stMetric"] [data-testid="stMetricValue"],
        div[data-testid="stMetric"] [data-testid="stMetricDelta"],
        div[data-testid="stMetric"] [data-testid="stMarkdownContainer"],
        div[data-testid="stMetric"] [data-testid="stMarkdownContainer"] *,
        div[data-testid="stMetric"] p,
        div[data-testid="stMetric"] span {
          white-space: normal !important;
          text-wrap: wrap !important;
          overflow: visible !important;
          text-overflow: unset !important;
          height: auto !important;
          max-height: none !important;
          line-height: 1.3 !important;
          overflow-wrap: anywhere;
          min-width: 0 !important;
        }
        div[data-testid="stMetricValue"] {
          font-size: 1.35rem !important;
        }
        div[data-testid="stHeading"] h1,
        div[data-testid="stHeading"] h2,
        div[data-testid="stHeading"] h3 {
          overflow-wrap: anywhere;
          line-height: 1.25;
        }
        section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p,
        section[data-testid="stSidebar"] label p {
          white-space: normal !important;
          overflow-wrap: anywhere;
        }
        .banner {
          background: #3a2a12;
          color: #f8e7c0;
          border: 1px solid #8a6a2f;
          padding: 10px 14px;
          border-radius: 10px;
          margin-bottom: 14px;
          overflow-wrap: anywhere;
          line-height: 1.45;
        }
        .banner strong { color: #f5c16c; }
        @media (max-width: 1100px) {
          div[data-testid="stHorizontalBlock"] {
            flex-wrap: wrap !important;
            gap: 0.75rem !important;
          }
          div[data-testid="stColumn"] {
            flex: 1 1 240px !important;
            width: calc(50% - 0.75rem) !important;
            min-width: 220px !important;
          }
        }
        @media (max-width: 640px) {
          div[data-testid="stColumn"] {
            flex: 1 1 100% !important;
            width: 100% !important;
            min-width: 100% !important;
          }
          div[data-testid="stMetricValue"] {
            font-size: 1.2rem !important;
          }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _banner() -> None:
    st.markdown(
        '<div class="banner"><strong>SIMULATED</strong> '
        "Cost, health, and deployment figures on this page are sample data. "
        "Account IDs are <strong>PLACEHOLDER</strong>. "
        "No AWS resource has been created, and this app does not call AWS.</div>",
        unsafe_allow_html=True,
    )


def _costs() -> dict:
    """Sample snapshot only. Host AWS variables are ignored and no client is built."""
    return cost_snapshot()


def _table(frame: pd.DataFrame) -> None:
    st.dataframe(frame, width="stretch", height="content", hide_index=True)


def _spend_chart(names: list[str], values: list[float], title: str) -> None:
    peak = max(values) if values else 1
    fig = go.Figure(go.Bar(
        x=names,
        y=values,
        marker_color=[COLORS["dev"], COLORS["staging"], COLORS["prod"]],
        text=[f"${value:.2f} SIMULATED" for value in values],
        textposition="outside",
        textfont={"color": "#f5c16c", "size": 12},
        cliponaxis=False,
    ))
    fig.update_yaxes(range=[0, peak * 1.45], title_text="USD (SIMULATED)")
    st.plotly_chart(
        _style(fig, title),
        width="stretch",
        theme=None,
        alt="Bar chart of simulated spend. Each environment is labelled with its dollar value.",
    )


def _style(fig: go.Figure, title: str) -> go.Figure:
    fig.update_layout(
        title={"text": title, "x": 0, "xanchor": "left", "font": {"size": 16}, "automargin": True},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#121a2b",
        font={"color": "#e7eefc", "size": 13},
        margin={"l": 56, "r": 20, "t": 72, "b": 72},
        legend={
            "orientation": "h",
            "yanchor": "top",
            "y": -0.22,
            "x": 0,
            "xanchor": "left",
            "font": {"size": 12, "color": "#e7eefc"},
            "bgcolor": "rgba(0,0,0,0)",
        },
        height=440,
        autosize=True,
    )
    fig.update_xaxes(gridcolor="#243049", automargin=True)
    fig.update_yaxes(gridcolor="#243049", automargin=True)
    return fig


def _overview(costs: dict) -> None:
    _banner()
    st.title("Infrastructure control plane")
    st.write(
        "Dev, staging, and production are separate Terraform roots, separate state keys, "
        "and, in the target design, separate AWS accounts. This view is the operating picture "
        "for that design."
    )
    summary = fleet_summary(ENVIRONMENTS)
    month = costs["month_to_date"]
    spend = round(sum(item["total"] for item in month.values()), 2)
    top_left, top_right = st.columns(2)
    bottom_left, bottom_right = st.columns(2)
    top_left.metric("Environments", summary["total"])
    top_right.metric("SIMULATED healthy", summary["healthy"])
    bottom_left.metric("SIMULATED attention", summary["attention"])
    bottom_right.metric(
        "SIMULATED December month-to-date",
        f"${spend:.2f}",
        help="Sample through 8 December 2026. Not an AWS bill.",
    )
    st.caption("Data source: SIMULATED. Account IDs below are PLACEHOLDER. As of the sample date in the cost model.")

    names = [ENVIRONMENTS[key]["title"] for key in ("dev", "staging", "prod")]
    values = [month[key]["total"] for key in ("dev", "staging", "prod")]
    _spend_chart(names, values, "SIMULATED month-to-date spend by environment (USD)")
    _table(pd.DataFrame([
        {"Label": "SIMULATED", "Environment": name, "USD": f"${value:.2f}"}
        for name, value in zip(names, values)
    ]))
    st.subheader("Designed account map")
    st.caption("PLACEHOLDER IDs. They are not AWS account numbers in use.")
    _table(pd.DataFrame([
        {"Label": "PLACEHOLDER", "Account": "Management", "ID": "111111111111", "Role": "State bootstrap and organization design"},
        {"Label": "PLACEHOLDER", "Account": "Development", "ID": "222222222222", "Role": "Dev workload stack"},
        {"Label": "PLACEHOLDER", "Account": "Staging", "ID": "333333333333", "Role": "Staging workload stack"},
        {"Label": "PLACEHOLDER", "Account": "Production", "ID": "444444444444", "Role": "Production workload stack"},
    ]))
    avoided = nat_monthly_estimate()
    st.info(
        f"SIMULATED planning estimate only. NAT Gateways are off in every environment. "
        f"A single gateway is about ${avoided:.2f} per month before data processing. "
        "That figure was not taken from a bill."
    )


def _environment(key: str, costs: dict) -> None:
    _banner()
    env = ENVIRONMENTS[key]
    st.title(env["title"])
    st.write(env["health_detail"])
    st.caption("Health and budget use are SIMULATED. The account ID is a PLACEHOLDER.")
    top_left, top_right = st.columns(2)
    bottom_left, bottom_right = st.columns(2)
    top_left.metric("Health", f"SIMULATED · {env['health']}")
    top_right.metric("VPC", env["vpc_cidr"])
    bottom_left.metric("Encryption", env["encryption"])
    variance = budget_variance(costs["month_to_date"][key]["total"], env["budget_usd"])
    bottom_right.metric("SIMULATED budget used", f"{variance['percent_used']}%", delta=f"${variance['remaining']:.2f} left")
    _table(pd.DataFrame([
            {"Setting": "Account ID", "Value": f"PLACEHOLDER {env['account_id']}"},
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
    ]))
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
        st.info("No SIMULATED deployments are recorded.")
        return
    frame.insert(0, "Label", "SIMULATED")
    _table(frame)
    counts = frame.groupby(["environment", "result"]).size().reset_index(name="count")
    fig = go.Figure()
    for result in sorted(counts["result"].unique()):
        subset = counts[counts["result"] == result]
        fig.add_bar(name=result, x=subset["environment"], y=subset["count"])
    fig.update_layout(barmode="stack")
    st.plotly_chart(
        _style(fig, "SIMULATED activity by environment and result"),
        width="stretch",
        theme=None,
        alt="Stacked bar chart of simulated deployment results",
    )


def _pipeline() -> None:
    _banner()
    st.title("Promotion pipeline")
    st.write("A change moves from dev to staging to production only when the gates for the target are met.")
    st.caption("The states below are SIMULATED. No promotion has been executed.")
    columns = st.columns(3)
    for column, stage in zip(columns, PIPELINE):
        with column:
            st.metric(stage["environment"], f"SIMULATED · {stage['state']}")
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
    _table(pd.DataFrame(rows))


def _approvals() -> None:
    _banner()
    st.title("Approval gates")
    st.write(
        "Production cannot deploy from a push. A person must dispatch the workflow, type "
        "`deploy-production`, and pass the required reviewers on the production GitHub environment."
    )
    for gate in cost_snapshot()["approval_gates"]:
        st.subheader(gate["change"])
        st.write(gate["mechanism"])
        st.caption(
            f"Scope: {gate['scope']}. "
            f"{'Runs automatically.' if gate['automatic'] else 'Starts only when someone asks for it.'} "
            f"{'The workflow can apply after its gate.' if gate['can_apply'] else 'This path does not apply infrastructure.'}"
        )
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
    _table(pd.DataFrame(POLICY_SCENARIOS))
    passed = sum(1 for row in POLICY_SCENARIOS if row["result"] == "pass")
    failed = sum(1 for row in POLICY_SCENARIOS if row["result"] == "fail")
    fig = go.Figure(go.Pie(
        labels=["Pass scenarios", "Fail scenarios"],
        values=[passed, failed],
        marker={"colors": ["#3dd68c", "#ff6b6b"]},
        hole=0.55,
        textinfo="label+value",
        textposition="inside",
        insidetextorientation="horizontal",
    ))
    st.plotly_chart(
        _style(fig, "SIMULATED policy scenarios"),
        width="stretch",
        theme=None,
        alt="Donut chart of simulated policy pass and fail scenarios",
    )
    st.subheader("Last recorded local verification")
    summary = verification_summary(ROOT)
    if summary is None:
        st.info("No public verification summary is available. File contents are not shown.")
        return
    st.write(f"Recorded at {summary['generated_at']}. {summary['note']}")
    st.json({"opa_exit_code": summary["opa_exit_code"], "design_review_passed": summary["design_review_passed"]})


def _cost_breakdown(costs: dict) -> None:
    _banner()
    st.title("Environment cost breakdown")
    st.caption("Every dollar amount in this section is SIMULATED.")
    month = costs["month_to_date"]
    rows = []
    for key, payload in month.items():
        for service, amount in payload["services"].items():
            rows.append({"Environment": key, "Service": service, "USD": amount})
    frame = pd.DataFrame(rows)
    if frame.empty:
        st.info("No SIMULATED cost rows are available.")
        return
    frame.insert(0, "Label", "SIMULATED")
    _table(frame)
    totals = {key: payload["total"] for key, payload in month.items()}
    shares = environment_share(totals)
    labels = [f"{ENVIRONMENTS[key]['title']}" for key in shares]
    amounts = [totals[key] for key in shares]
    fig = go.Figure(go.Pie(
        labels=labels,
        values=amounts,
        marker={"colors": [COLORS[key] for key in shares]},
        hole=0.45,
        textinfo="percent",
        textposition="inside",
        insidetextorientation="horizontal",
        hovertemplate="%{label}<br>$%{value:.2f} SIMULATED<extra></extra>",
        sort=False,
    ))
    styled = _style(fig, "SIMULATED share of month-to-date spend (USD)")
    st.plotly_chart(
        styled,
        width="stretch",
        theme=None,
        alt="Pie chart of simulated spend. Each environment shows its dollar value outside the slice.",
    )
    variance_rows = []
    for key, payload in month.items():
        variance = budget_variance(payload["total"], ENVIRONMENTS[key]["budget_usd"])
        variance_rows.append({"Environment": key, **variance})
    st.subheader("Against the monthly ceiling")
    _table(pd.DataFrame(variance_rows))


def _monthly(costs: dict) -> None:
    _banner()
    st.title("Monthly cost charts")
    st.caption(
        "SIMULATED series. December 2026 is month-to-date through 8 December in the sample, not a full month. "
        "The table lists every environment value."
    )
    history = costs["history"]
    if not history:
        st.info("No SIMULATED monthly history is available.")
        return
    rows = []
    for row in history:
        rows.append({
            "Label": "SIMULATED",
            "Month": row["month"] + (" partial" if row["partial"] else ""),
            "Development USD": f"${row['environments']['dev']:.2f}",
            "Staging USD": f"${row['environments']['staging']:.2f}",
            "Production USD": f"${row['environments']['prod']:.2f}",
            "Combined USD": f"${row['total']:.2f}",
        })
    _table(pd.DataFrame(rows))
    fig = go.Figure()
    positions = {"dev": "bottom center", "staging": "middle right", "prod": "top center"}
    for key in ("dev", "staging", "prod"):
        series = [row["environments"][key] for row in history]
        fig.add_scatter(
            name=ENVIRONMENTS[key]["title"],
            x=[row["month"] for row in history],
            y=series,
            mode="lines+markers+text",
            text=[f"${value:.2f}" for value in series],
            textposition=positions[key],
            textfont={"color": COLORS[key], "size": 11},
            line={"color": COLORS[key]},
            cliponaxis=False,
        )
    peak = max(row["environments"][key] for row in history for key in ("dev", "staging", "prod"))
    fig.update_yaxes(range=[0, peak * 1.45], title_text="USD (SIMULATED)")
    st.plotly_chart(
        _style(fig, "SIMULATED monthly environment spend (USD)"),
        width="stretch",
        theme=None,
        alt="Line chart of simulated monthly spend. Each point is labelled with its dollar value.",
    )
    totals = [row["total"] for row in history]
    total = go.Figure(go.Bar(
        x=[row["month"] for row in history],
        y=totals,
        marker_color="#8eb6ff",
        text=[f"${value:.2f} SIMULATED" for value in totals],
        textposition="outside",
        textfont={"color": "#f5c16c", "size": 12},
        cliponaxis=False,
    ))
    total.update_yaxes(range=[0, max(totals) * 1.35], title_text="USD (SIMULATED)")
    st.plotly_chart(
        _style(total, "SIMULATED combined monthly spend (USD)"),
        width="stretch",
        theme=None,
        alt="Bar chart of simulated combined monthly spend with a dollar label on every bar.",
    )


def _recovery() -> None:
    _banner()
    st.title("Infrastructure recovery status")
    st.write(
        "The table checks an explicit allowlist of project documents. "
        "It does not open Terraform state, credentials, environment files, private keys, "
        "or any path outside this project. File contents are not shown. "
        "A pass does not mean a bucket exists."
    )
    try:
        checks = review_documentation(ROOT)
    except Exception:
        st.error("The documentation review could not be completed. No file contents are shown.")
        checks = []
    if not checks:
        st.info("No documentation checks were produced.")
    else:
        frame = pd.DataFrame(checks)
        frame["passed"] = frame["passed"].map({True: "pass", False: "fail"})
        _table(frame)
        failed = [row for row in checks if not row["passed"]]
        if failed:
            st.error(f"{len(failed)} allowlisted documentation check(s) failed.")
        else:
            st.success(f"All {len(checks)} allowlisted documentation checks passed.")
    st.subheader("SIMULATED recovery drill")
    _table(pd.DataFrame([
        {"Step": "Identify the state key", "Result": "not run", "Note": "Keys are env/dev, env/staging, and env/prod."},
        {"Step": "Read the lock object", "Result": "not run", "Note": "A stuck lock is <key>.tflock. No lock exists because nothing has been applied."},
        {"Step": "Restore a previous state version", "Result": "not run", "Note": "Versioning is in the S3 module. No version has been written."},
    ]))
    st.caption("RPO target in the design is the last successful state write. RTO target is a re-apply from that state. Neither has been measured.")

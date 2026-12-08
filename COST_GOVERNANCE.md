# Cost governance

No AWS bill exists for this project. No budget notification has been sent. The dollar figures in the dashboard and in `COST_ESTIMATION.md` are a **SIMULATED** planning model. They are not Cost Explorer results and they are not a measured run rate.

The same model is what the public dashboard shows: https://environment-control-ibtrauzdevzgubeyc2qvys.streamlit.app. Source: https://github.com/sricharanreddy5414/environment-control. The hosted app does not call Cost Explorer. Live mode is not enabled.

## What is implemented

- Every environment must carry `Project`, `Environment`, `Owner`, `CostCenter`, `ManagedBy`, and `DataClassification`. The tagging module rejects an unknown environment and rejects an override of those keys.
- Dev, staging, and production tfvars set distinct cost centers: `CC-UM-DEV`, `CC-UM-STG`, and `CC-UM-PRD`.
- The budgets module defines one monthly AWS Budget per environment, filtered on the cost-allocation tag `user:Environment$<env>`.
- Forecast notifications are at 80 percent. Actual notifications are at 100 percent.
- Ceilings in the committed tfvars are $25 (dev), $75 (staging), and $200 (production). A Terraform test rejects a ceiling above the platform cap of $500.
- The planning model excludes NAT Gateways, Elastic IPs, EC2, RDS, and flow logs. Those stay off unless a later change turns them on. Production rejects `enable_nat_gateway=true`. The deploy role denies `ec2:CreateNatGateway` and `ec2:AllocateAddress`.
- `src/um_platform/cost_explorer.py` can group `GetCostAndUsage` by the `Environment` tag and service. Tests use a fake client. The real client is constructed only when `UM_COST_EXPLORER=live`.

## What is simulated

| Figure | Where it appears | What it is |
| --- | --- | --- |
| December month-to-date sample | Dashboard cost pages | Full-month planning rate times 8/31 |
| Earlier months | Monthly charts | Factors 0.72, 0.80, 0.88, 0.93, and 1.00, chosen so the chart shows a ramp |
| Service split | Cost breakdown | S3, CloudWatch, KMS, SNS, and VPC lines from `COST_ESTIMATION.md` |
| NAT "$32.85" | Executive overview | 730 hours at about $0.045, labelled as a planning estimate that was not taken from a bill |
| Environment health | Dev, staging, production pages | Sample status. The detail text says no apply has been run |

The planning full-month rates are $1.50 dev, $2.80 staging, and $5.90 production. VPC, the internet gateway, security groups, SNS at this volume, and AWS Budgets at this volume are treated as $0. The production KMS line is a $1 planning allowance per customer managed key. Confirm current `ap-south-1` prices before any apply.

## What requires a future AWS deployment

- Creating the budget resources and the SNS subscription. The notification address in tfvars is `platform-alerts@example.com`. Replace it before an approved apply. No email has been sent.
- Activating `Environment` as a cost allocation tag in the billing console. Until that account setting is on, Cost Explorer cannot group spend by the tag this design filters on. That activation was not performed.
- Setting `UM_COST_EXPLORER=live` plus `UM_CE_ACCESS_KEY_ID` and `UM_CE_SECRET_ACCESS_KEY` if a live query is approved. Each `GetCostAndUsage` request is about $0.01. The dashboard has no control that lets a visitor turn this on.
- Any NAT Gateway, flow log, or other paid service. Those are out of the default plan and need an explicit change, not a dashboard toggle.

## Reporting

Local reporting is the Streamlit cost breakdown and the monthly charts. Both pages carry the SIMULATED banner, including on the public site. `make verify` does not call AWS. `dashboard/views.py` ignores `UM_COST_EXPLORER` and does not build a Cost Explorer client, so the public banner does not switch to a live label. Deployment history and health stay on sample data.

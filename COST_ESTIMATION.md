# Cost estimation

Governance rules for tags, budgets, and the Cost Explorer switch are in `COST_GOVERNANCE.md`. This file is the planning model those rules use.

No AWS bill exists for this project. The numbers below are a planning model used by the dashboard and by the budget resources. They are not Cost Explorer results. Confirm current `ap-south-1` prices before any apply.

## Designed footprint

The stacks create a VPC, subnets, an internet gateway, one S3 gateway endpoint, security groups, one artifact bucket, IAM, a log group, an SNS topic, and a budget. Production adds one customer managed KMS key. There is no NAT Gateway, no Elastic IP, no EC2, no RDS, and no flow logs.

| Environment | S3 | CloudWatch | KMS | SNS | VPC | Full-month run rate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Dev | 0.40 | 1.10 | 0.00 | 0.00 | 0.00 | 1.50 |
| Staging | 0.70 | 2.10 | 0.00 | 0.00 | 0.00 | 2.80 |
| Prod | 1.40 | 3.50 | 1.00 | 0.00 | 0.00 | 5.90 |

The KMS figure uses the long-standing order of magnitude of about one US dollar per customer managed key per month, plus a negligible request charge at this size. Treat it as a planning allowance.

VPC, subnets, route tables, security groups, and the S3 gateway endpoint have no hourly charge. Internet gateways have no hourly charge. SNS topics and AWS Budgets, at this notification volume, are treated as zero in the model. Confirm both before apply.

## Month-to-date sample

The dashboard's December 2026 sample is that run rate multiplied by 8/31, because the demonstration date is 8 December. Earlier months use factors 0.72, 0.80, 0.88, 0.93, and 1.00 so the chart shows a ramp rather than a fabricated invoice.

## What was left off on purpose

| Item | Planning estimate | Where it is blocked |
| --- | --- | --- |
| One NAT Gateway | about $0.045 per hour, $32.85 for 730 hours, before data processing | `enable_nat_gateway` default false, production guard, OPA, IAM deny |
| Elastic IP attached to that NAT | included with the NAT while attached; unattached EIPs are billed | same switch, and `ec2:AllocateAddress` is denied |
| Flow logs | depends on rejected-connection volume | `enable_flow_logs` default false |
| Cost Explorer `GetCostAndUsage` | about $0.01 per request | `UM_COST_EXPLORER` must be `live` |

## Budgets

| Environment | Monthly ceiling | Forecast alert | Actual alert | Filter |
| --- | ---: | ---: | ---: | --- |
| Dev | $25 | 80% | 100% | `user:Environment$dev` |
| Staging | $75 | 80% | 100% | `user:Environment$staging` |
| Prod | $200 | 80% | 100% | `user:Environment$prod` |

The ceilings sit far above the planning run rate so a small platform does not page on day one, and they are capped in Terraform at $500 so a typo cannot set a large budget. The notification address in tfvars is `platform-alerts@example.com`. Replace it before any approved apply. No email has been sent.

Cost allocation only works in Cost Explorer after the `Environment` tag is activated as a cost allocation tag in the billing console. That activation is an account setting and was not performed.

## Optional live client

`src/um_platform/cost_explorer.py` can call `GetCostAndUsage` grouped by the `Environment` tag and service. The filter values are fixed to dev, staging, and prod. The client is not used by tests, by CI, or by the dashboard unless the process environment sets `UM_COST_EXPLORER=live` and supplies `UM_CE_ACCESS_KEY_ID` and `UM_CE_SECRET_ACCESS_KEY`. Do not set that until you accept the per-request charge.

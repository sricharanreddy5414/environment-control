# Final project report

**Title:** Multi-Environment Infrastructure-as-Code Platform (Terraform + AWS, Multi-Account)

**Prepared for:** Unified Mentor internship review

**Mode:** Local design and verification. No AWS deployment.

## Objective

Build a reviewable platform that can later run the same infrastructure in development, staging, and production accounts, with separate state, policy checks, manual production approval, and a control plane a reviewer can click through without a cloud bill.

## What was built

The Terraform is split into modules for network, IAM, S3, monitoring, budgets, and tags. Each environment is its own root. Dev uses 10.10.0.0/16 and AES256. Staging uses 10.20.0.0/16. Production uses 10.30.0.0/16, a customer managed key, and a confidential classification. NAT Gateways, flow logs, EC2, and RDS are not part of the default plan, and production cannot turn NAT on without failing a precondition.

Remote state is an encrypted, versioned, private S3 bucket with Terraform 1.10+ S3 lock files and a different key per environment. The bucket is not created yet. Bootstrap refuses to plan until an operator sets `confirm_bootstrap=true`.

AWS Organizations is drawn as a management account plus three workload accounts. The Terraform for that stays at zero resources. Member accounts would be reached by GitHub OIDC roles whose subject is the GitHub environment name. A break-glass role, kept in a separate stack, requires MFA and an external id that is not stored in git.

OPA rejects public S3 settings, missing encryption, missing mandatory tags, dangerous world ingress, unapproved NAT, and compute or databases. Production objects must use KMS, versioning, and a confidential or restricted tag. GitHub Actions validates on pull request and can apply only from a manual dispatch. Production also requires the phrase `deploy-production` and a protected environment.

The Streamlit dashboard shows the operating model: overview, three environments, history, promotion, approvals, policies, cost, monthly charts, and recovery. The banner says the figures are simulated. A file review on the recovery page reads this repository and is not simulated. The optional Cost Explorer client is implemented and switched off.

## What was verified

On 8 December 2026 at 5:22 PM IST the local suite recorded:

- Terraform fmt clean, validate clean, 28 `terraform test` assertions passed
- OPA 19/19 passed
- pytest 24 passed, including a render of every dashboard page
- secret scan clean
- production SSH fixture rejected by the plan gate

The full command list and the defects those commands exposed are in `TEST_REPORT.md`. Those defects were fixed and the suite was run again.

## What was not done

No AWS account, bucket, VPC, role, budget, or log group was created. No Cost Explorer request was sent. Costs in the dashboard are a planning model, documented in `COST_ESTIMATION.md`, not a bill.

At the 5:22 PM IST review, no GitHub Actions run had been observed. Later on 8 December 2026 the validation workflow did run on GitHub. Terraform and OPA jobs succeeded. The Python job failed because OPA was missing from that job. See `TEST_REPORT.md`. Those hosted runs did not apply infrastructure.

## Submission review

A second local pass on 8 December 2026 is recorded in `TEST_REPORT.md`. Terraform tests finished at 5:38 PM IST with 29 passed and 0 failed, after a staging acknowledgement test was added. OPA remained 19/19 and pytest remained 24 passed. The print report is `SUBMISSION_REPORT.md` and `docs/Multi-Environment-IaC-Platform-Report.pdf`. The timed talk is `DEMO_SCRIPT.md`.

## How to review it

Follow `DEMO_GUIDE.md`. The short path is `opa test policies`, `pytest`, and the Streamlit app on port 8741.

## Closing

The repository is ready for an internship review of the design, the tests, and the control plane. A real deployment remains a separate approval, starting with the bootstrap steps in `DEPLOYMENT_GUIDE.md`.

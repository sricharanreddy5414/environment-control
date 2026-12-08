# Multi-Environment Infrastructure-as-Code Platform

Local-only internship project for Unified Mentor. The repository is a complete Terraform, policy, CI, and dashboard design for three AWS accounts. **Nothing in this repository has been applied to AWS.** `terraform apply`, account creation, NAT Gateways, EC2, and RDS are intentionally unavailable until you approve them.

Published copies, checked on 8 December 2026:

- GitHub: https://github.com/sricharanreddy5414/environment-control
- Dashboard: https://environment-control-ibtrauzdevzgubeyc2qvys.streamlit.app

The public dashboard uses the same simulated cost, health, and deployment history as the local app. It does not call AWS. Account IDs remain placeholders. The two videos and the Unified Mentor portal submission are still pending.

## What you can do today

- Review the Terraform modules and the dev, staging, and production roots.
- Run formatting, validation, Terraform tests, OPA tests, and Python tests with no AWS credentials.
- Open the Streamlit control plane. Costs, health, and deployment history there are labelled **SIMULATED**.

## Layout

| Path | Purpose |
| --- | --- |
| `terraform/modules` | Networking, IAM, S3, monitoring, budgets, and tagging |
| `terraform/environments` | Independent dev, staging, and production roots |
| `terraform/bootstrap` | Encrypted, versioned, private state bucket. Refuses to plan until `confirm_bootstrap=true` |
| `terraform/accounts` | Organizations design and a break-glass role template. Accounts are not created |
| `policies` | Rego policies and positive and negative tests |
| `testdata/plans` | Synthetic Terraform plan JSON used by the OPA gate |
| `.github/workflows` | Validation, and manual deploy workflows for each environment |
| `dashboard` | Streamlit control plane |
| `src/um_platform` | Cost, status, design review, and the optional Cost Explorer client |

## Run the dashboard

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m streamlit run dashboard/app.py --server.address 127.0.0.1 --server.port 8741
```

Open the local URL Streamlit prints, or the public dashboard linked above. The sidebar moves through the eleven review sections. Every cost, health, and deployment figure is SIMULATED, and account IDs are PLACEHOLDER. The dashboard does not call AWS.

Hosting is documented in `HOSTING.md`. Streamlit Community Cloud runs this app. Vercel’s Python function host cannot start Streamlit, so do not point that publisher at this app.

## Run the checks

Tools used for the recorded run: Terraform 1.17.3, OPA 1.23.0, Python 3.12.

```bash
export PATH="$HOME/.local/bin:$PATH"
terraform fmt -check -recursive terraform
# init -backend=false and terraform test in each root; see the Makefile
make test-terraform
opa test policies -v
.venv/bin/pytest
```

`make verify` runs that set and writes `artifacts/last-verification.json`. Details and the actual results are in `TEST_REPORT.md`. Those results are local. GitHub Actions results are a separate record in the same file. A green local run is not a green hosted check, and a hosted check is not an AWS deployment.

## Safety switches

| Switch | Default | Effect |
| --- | --- | --- |
| `confirm_apply` | `false` | Environment plans are refused |
| `confirm_bootstrap` | `false` | State bucket plan is refused |
| `create_organization` | `false` | No AWS accounts are created |
| `enable_nat_gateway` | `false` | No NAT Gateway and no Elastic IP |
| `UM_COST_EXPLORER` | unset | Dashboard stays on simulated cost |

Production also requires KMS, `force_destroy=false`, and a confidential or restricted classification. The production GitHub workflow cannot run on push. Apply needs the phrase `deploy-production` and the `production` environment.

Account IDs, bucket suffixes, the GitHub organization, and `platform-alerts@example.com` are placeholders. Replace them only as part of an approved change. Do not commit a break-glass external id. `terraform/accounts/cross-account/terraform.tfvars` is gitignored.

## Documents

`ARCHITECTURE.md`, `SECURITY.md`, `COST_GOVERNANCE.md`, `COST_ESTIMATION.md`, `DEPLOYMENT_GUIDE.md`, `RECOVERY_GUIDE.md`, `RECOVERY_PLAN.md`, `CHANGE_MANAGEMENT.md`, `DEMO_GUIDE.md`, `DEMO_SCRIPT.md`, `INTERNSHIP_EXPERIENCE_SCRIPT.md`, `TEST_REPORT.md`, `SUBMISSION_REPORT.md`, `docs/Multi-Environment-IaC-Platform-Report.pdf`, `FINAL_PROJECT_REPORT.md`, `FINAL_SUBMISSION_CHECKLIST.md`, `PUBLICATION_SECURITY_REPORT.md`, `HOSTING.md`, `GITHUB_PUBLICATION_REPORT.md`, `FINAL_SUBMISSION_LINKS.md`, `REQUIREMENTS_TRACEABILITY.md`, and `PROJECT_STATUS.md`.

`SUBMISSION_REPORT.md` is the print source for the PDF. Account IDs in every document are placeholders. Cost, health, and deployment figures are simulated unless a sentence says they came from a local file review.

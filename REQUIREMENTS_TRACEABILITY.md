# Requirements traceability

| Requirement | Where it is met | How it was checked |
| --- | --- | --- |
| New project, no existing Terraform or dashboard | This repository | Empty workspace, files added here |
| Git repository, no automatic GitHub remote | Existing workspace git history | No new remote was created |
| README, gitignore, requirements, status, traceability, plan | Repository root | Review |
| Networking, IAM, S3, monitoring, tagging modules | `terraform/modules` | `terraform validate` and `terraform test` |
| Dev, staging, production roots | `terraform/environments` | Composition tests, 2 / 2 / 2 passed on 8 December 2026, 5:38 PM IST |
| Variables, outputs, per-environment config | Each environment | tfvars and outputs tests |
| Separate state keys | `backend.tf` in each environment | Design review and composition tests |
| Encrypted, versioned, private state bucket | `terraform/bootstrap` and the S3 module | Bootstrap test, 2 passed |
| S3 lock file, not DynamoDB | `use_lockfile = true` | Design review rejects `dynamodb_table` |
| Bootstrap and recovery documentation | `DEPLOYMENT_GUIDE.md`, `RECOVERY_GUIDE.md`, `RECOVERY_PLAN.md` | Review |
| Management, dev, staging, prod accounts | `terraform/accounts/organization` | Test asserts zero accounts by default |
| Cross-account role and trust policy | `terraform/accounts/cross-account`, IAM module | IAM tests, 5 passed |
| GitHub OIDC | IAM module and deploy workflows | OIDC subject assertion, workflow review |
| No AWS apply | `confirm_apply`, `confirm_bootstrap`, CI scope | Tests expect the acknowledgement to fail when unset |
| OPA: public S3, encryption, tags, security groups, production | `policies/*.rego` | `opa test` 19/19, plan gate exit 0 and exit 1 |
| Validation and three deploy workflows | `.github/workflows` | YAML parse and `workflow_review.py` |
| Prod manual approval, never automatic | `deploy-prod.yml` | Test asserts `workflow_dispatch` only and `needs: approve` |
| Streamlit sections and Plotly | `dashboard/` | `AppTest` visits every page |
| Simulated data labelled | Dashboard banner and `sample_data.py` | Page render |
| Optional Cost Explorer | `src/um_platform/cost_explorer.py` | Unit test proves no client when the flag is off |
| Cost tags, budgets, thresholds | Tagging and budgets modules, `COST_GOVERNANCE.md`, `COST_ESTIMATION.md` | Budget test, 2 passed |
| NAT off by default | Networking module and tfvars | Networking and composition tests |
| No paid services created | No apply | This report |
| Least privilege, encryption, TLS, public access block, secret scan | Modules and `scripts/secret_scan.py` | S3 tests, IAM tests, secret scan clean |
| Terraform fmt, validate, tests | Makefile and validation workflow | `TEST_REPORT.md`. 5:38 PM IST re-run: 29 passed |
| Python tests for dashboard, cost, status | `tests/` | pytest 24 passed at 5:36 PM IST |
| Documentation set | Root markdown files | This table |

Items that were required to stay undone, and are undone: `terraform apply`, AWS account creation, NAT Gateways, EC2, RDS, and any change to existing AWS infrastructure.

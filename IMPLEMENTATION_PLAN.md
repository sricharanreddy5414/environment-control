# Implementation plan

The work was done in the requested phases. Each phase landed as files in this repository. No phase created AWS resources.

## Phase 1. Project

Repository layout, `.gitignore`, `requirements.txt`, `pytest.ini`, and `Makefile`. Git was already initialised by the empty workspace. `git init` was run again and left that history in place. No new GitHub remote was created.

## Phase 2. Terraform

Reusable modules for tagging, networking, S3, IAM, and monitoring, plus a budgets module for the cost phase. Three roots under `terraform/environments` with their own tfvars, outputs, and state keys. `confirm_apply` defaults to false.

## Phase 3. Remote state

S3 backend blocks with `encrypt` and `use_lockfile`. Bucket name is a backend config, not a hardcoded live bucket. Bootstrap module reuses the S3 module and refuses to plan without `confirm_bootstrap`. Recovery steps are in `RECOVERY_PLAN.md`.

## Phase 4. Multi-account

Organizations resources and two SCP JSON files, gated by `create_organization=false` and a refusal of `@example.com` emails. Cross-account break-glass role with MFA, external id, and role-only principals. GitHub OIDC trust is on the environment deploy role.

## Phase 5. OPA

Rego for public S3, encryption, tags, dangerous security groups, and production rules including unapproved NAT and out-of-scope compute. Nineteen `opa test` cases. `scripts/opa_check_plan.py` evaluates plan JSON through `data.terraform.main.deny`.

## Phase 6. GitHub Actions

`terraform-validation.yml` on pull request and push. `deploy-dev.yml`, `deploy-staging.yml`, and `deploy-prod.yml` are workflow_dispatch only. Production requires the confirmation phrase and an approve job on the `production` environment. Workflows use OIDC variables and do not contain static AWS keys.

## Phase 7. Dashboard

Streamlit app with the eleven sections, Plotly charts, and simulated data. `AppTest` opens each page.

## Phase 8. Cost

Environment tags, budget module, planning model in `src/um_platform/cost.py`, and a Cost Explorer client that stays off unless `UM_COST_EXPLORER=live`. NAT is not in the run rate.

## Phase 9. Security

Least-privilege deploy policy, encryption, TLS deny, public access block, OIDC, secret scan, and the OPA gate. Documented in `SECURITY.md`.

## Phase 10. Tests

Terraform fmt, validate, and `terraform test`. OPA positive and negative tests. Pytest. Workflow review. Results are in `TEST_REPORT.md`, including the failures those commands found and the fixes.

## Phase 11. Documentation

This set: README, architecture, security, cost, deployment, recovery, change management, test report, demo guide, traceability, status, and the final report.

## Left for an approved follow-up

Real AWS accounts, bootstrap apply, environment apply, GitHub environment reviewers, and any paid API. Those are change-managed. They are not incomplete code.

# Multi-Environment Infrastructure-as-Code Platform (Terraform + AWS, Multi-Account)

Prepared for Unified Mentor internship evaluation.

Review date: 8 December 2026. Mode: local design and local tests. No AWS deployment was performed for this project.

## Abstract

This repository is a complete local design for running the same platform in development, staging, and production AWS accounts. It contains reusable Terraform modules, separate state keys, an encrypted S3 backend with Terraform's S3 lock file, an AWS Organizations sketch that creates no accounts, GitHub OIDC trust policies, Open Policy Agent checks, manual GitHub Actions workflows, and a Streamlit control plane.

Nothing in the repository has been applied. Account IDs are placeholders. Cost, health, and deployment figures are simulated. The tests reported below were executed on this workspace on 8 December 2026. They did not call AWS.

The repository is public at https://github.com/sricharanreddy5414/environment-control. The dashboard is public at https://environment-control-ibtrauzdevzgubeyc2qvys.streamlit.app. The public pages use the simulated model. They are not live AWS monitoring, and the project is not a production deployment. The explanation video, the internship experience video, and the Unified Mentor portal submission were still pending when this report was prepared.

## Problem statement

A single Terraform root shared across environments makes state, approval, and cost hard to separate. Production then changes on the same path as development, and a public bucket or an open security group can ship because nothing checks the plan. A multi-account layout avoids that only if the accounts, the state, the identity, and the policy gate are designed before anyone creates a resource.

This project had to be demonstrable without creating those resources. The internship constraint was local-only work: no `terraform apply`, no Organizations account creation, no NAT Gateway, no EC2, and no RDS.

## Objectives

- Give development, staging, and production independent roots, variables, and state keys.
- Keep remote state encrypted, versioned, private, and locked with Terraform's supported S3 lock file.
- Draw a management account plus three workload accounts, and stop the Terraform from creating them by default.
- Authenticate a future pipeline with GitHub OIDC, not long-lived access keys.
- Reject public S3, missing encryption, missing tags, dangerous security groups, and weak production settings before apply.
- Require a person to start a production deploy and to type a confirmation phrase.
- Show the operating model in a dashboard whose sample figures are labelled simulated.
- Put a budget ceiling and cost-allocation tags in the design without calling a paid API.

## Architecture and technology stack

The intended layout is one management account and one account per environment. Those accounts are not created by this repository.

| Placeholder | Role |
| --- | --- |
| 111111111111 | Management. State bootstrap and the organization design |
| 222222222222 | Development |
| 333333333333 | Staging |
| 444444444444 | Production |

| Tool | How it is used | Version observed on 8 December 2026 |
| --- | --- | --- |
| Terraform | Modules, environment roots, tests with a mocked AWS provider | 1.17.3 |
| AWS provider | Declared and locked. Tests mock it. No live provider call was made | 6.75.0 in the lock files |
| Open Policy Agent | Rego v1 policies and `opa test` | 1.23.0 |
| GitHub Actions | Workflow files. They have not run on a hosted runner | YAML reviewed locally |
| Python | Cost model, status rules, scanners, dashboard | 3.12.3 |
| Streamlit and Plotly | Control plane | 1.68.0 and 7.2.0, from requirements.txt |
| pytest | Python tests | 9.2.0 |

Workload resources are designed for `ap-south-1`. A future Cost Explorer call would use `us-east-1`, because that is where the API lives. The SCP template allows those two regions and denies other regions for regional services. The SCP has not been attached.

## Terraform module structure

| Module | What a future approved apply would create |
| --- | --- |
| tagging | Project, Environment, Owner, CostCenter, ManagedBy, DataClassification |
| networking | VPC, two public and two private subnets, internet gateway, S3 gateway endpoint, closed default security group, HTTPS egress only |
| s3 | Versioning, four public-access blocks, BucketOwnerEnforced, TLS-only policy, AES256 or a rotating customer managed key |
| iam | GitHub OIDC provider, environment-scoped deploy role, optional MFA break-glass role |
| monitoring | Log group with a retention cap, SNS topic encrypted with alias/aws/sns |
| budgets | Monthly budget filtered on user:Environment$env, forecast at 80 percent, actual at 100 percent |

NAT Gateways and flow logs default off. Private subnets have no default route to the internet. The deploy role explicitly denies ec2:RunInstances, ec2:CreateNatGateway, ec2:AllocateAddress, RDS, EKS, ElastiCache, Redshift, IAM users, and access keys.

## Multi-environment strategy

| | Dev | Staging | Prod |
| --- | --- | --- | --- |
| CIDR | 10.10.0.0/16 | 10.20.0.0/16 | 10.30.0.0/16 |
| State key | env/dev/terraform.tfstate | env/staging/terraform.tfstate | env/prod/terraform.tfstate |
| Encryption | AES256 | AES256 | aws:kms |
| Log retention | 7 days | 14 days | 30 days |
| Budget ceiling | $25 | $75 | $200 |
| GitHub environment | development | staging | production |
| Classification | internal | internal | confidential |

Each root refuses to plan until `confirm_apply=true`. That default is false. Production also rejects NAT and requires KMS, `force_destroy=false`, and a confidential or restricted classification. The name suffix in the committed tfvars is `example`. The GitHub organization is `REPLACE_GITHUB_ORG`.

Promotion is dev, then staging, then production. Validation never applies. Production never starts from a push.

## Remote state and locking

Each environment backend sets `encrypt = true` and `use_lockfile = true`. Locking is Terraform's S3 lock object, `<key>.tflock`, not DynamoDB. The bucket name is supplied at `terraform init` with `-backend-config`, so a missing bucket is not implied by a hardcoded name.

Bootstrap is a separate root. It reuses the S3 module: versioning, public access block, owner-enforced ACLs, AES256, a TLS deny, and `force_destroy=false`. It refuses to plan until `confirm_bootstrap=true`. The first bootstrap apply would use local state, because the bucket cannot store its own state yet. `backend.tf.example` shows a later migration to `bootstrap/terraform.tfstate`. That migration has not been run. No state object exists.

## IAM and security controls

- Deploy workflows request `id-token: write` and assume a role with `sts:AssumeRoleWithWebIdentity`. They do not reference `AWS_ACCESS_KEY_ID`.
- The OIDC subject is `repo:<org>/<repo>:environment:<github-environment>`, not a branch wildcard.
- The break-glass role is a separate stack. Trust requires MFA and an external id. The principal must be an IAM role ARN. The external id is a sensitive variable. `terraform/accounts/cross-account/terraform.tfvars` is gitignored. No value is committed.
- S3 public access block settings are hardcoded true. There is no variable to turn them off.
- The bucket policy denies `s3:*` when `aws:SecureTransport` is false. That deny uses a star principal because a deny has to match every caller. It is not a public allow.
- Production KMS rotation is on, with a 30 day deletion window.
- The platform security group has HTTPS egress and no ingress. The default security group is managed with no rules.
- OPA rejects world SSH, RDP, and database ports, and it rejects `aws_instance` and RDS resources.
- `scripts/secret_scan.py` fails on access-key IDs, private keys, GitHub tokens, Slack tokens, and secret-key assignments. It prints the rule and the location, not the matched value.

No penetration test was run. CloudTrail, Config, and GuardDuty are not defined. They are account-level services and stay out of scope until a separate approval.

## OPA policy enforcement

`policies/main.rego` collects denials from the public-S3, encryption, tag, security-group, and production modules. `scripts/opa_check_plan.py` evaluates a Terraform plan JSON document. Fixtures live in `testdata/plans`, outside the policy directory, so `opa eval` does not load them as data.

Positive and negative Rego tests cover public buckets, encryption, tags, security groups, production force-destroy, and unapproved NAT and compute. On 8 December 2026, `opa test policies` reported `PASS: 19/19`.

The same day, the compliant fixture printed `OPA: no denials` and exited 0. The public SSH fixture exited 1 and printed:

`module.network.aws_vpc_security_group_ingress_rule.ssh allows a dangerous ingress rule from the internet`

That exit 1 is the negative demonstration, not a failed test run.

## GitHub Actions workflows

| Workflow | Trigger | Apply |
| --- | --- | --- |
| terraform-validation.yml | pull request and push to main | never |
| deploy-dev.yml | workflow_dispatch | only when the dispatcher selects apply, on the development environment |
| deploy-staging.yml | workflow_dispatch | only after the staging environment |
| deploy-prod.yml | workflow_dispatch | only after the phrase deploy-production and the production environment |

Production apply `needs` the approve job. Concurrency groups do not cancel an in-progress run. Required reviewers for the GitHub environments are not in the workflow file. They are configured in GitHub after a repository exists. `scripts/review_workflows.py` checks the file rules locally. On 8 December 2026 it printed `workflow review: approval model holds`.

A local YAML review is not a green GitHub check. On 8 December 2026, after the repository was pushed, three hosted runs of `terraform-validation.yml` completed: https://github.com/sricharanreddy5414/environment-control/actions/runs/48064560798, https://github.com/sricharanreddy5414/environment-control/actions/runs/48064639533, and https://github.com/sricharanreddy5414/environment-control/actions/runs/48065778235. In each run the format, validate, and test job succeeded, and the OPA job succeeded. The Python job failed: `opa` was not on PATH, so `tests/test_policy_gate.py` raised `PolicyGateError`, with 30 passed and 2 failed. Secret scan and workflow review were skipped because pytest failed first. The workflow was then changed to install OPA 1.23.0 in that job. Run https://github.com/sricharanreddy5414/environment-control/actions/runs/48068860772 then completed at 6:51 PM IST on commit `9e3030ae9381c8a6489846a043382b855ada3306` with all three jobs successful: Terraform test 29 passed, OPA `PASS: 19/19`, pytest 32 passed, secret scan clean, and workflow review clean. That run did not apply infrastructure.

GitHub environments were checked the same day. The environments list was empty. `development`, `staging`, and `production` are not protected yet. Actions variables `AWS_DEPLOY_ROLE_ARN` and `TF_STATE_BUCKET` were unset. Deploy workflows were not dispatched. No apply ran.

## Streamlit dashboard

`dashboard/app.py` has eleven sections: executive overview, development, staging, production, deployment history, promotion pipeline, approval gates, OPA policy results, cost breakdown, monthly charts, and recovery status. Charts use Plotly.

Every sample page shows a banner that begins with SIMULATED and states that no AWS resource has been created. Account IDs on the overview are the placeholders above. Production health text says a simulated release is waiting for manual approval. The recovery page checks an allowlist of project documents and does not show their contents. A pass does not mean a bucket exists. The drill rows stay on "not run". The Terraform design assertions stay in the local test helper and are not called by the dashboard.

`AppTest` opened every sidebar page during pytest. That test checks that the page renders. It is not a screenshot and it is not a user session in a browser.

## Cost governance

Tags and budgets are described in `COST_GOVERNANCE.md`. The numeric planning model is in `COST_ESTIMATION.md`.

The planning full-month rates are $1.50 dev, $2.80 staging, and $5.90 production, with NAT excluded. The dashboard's December sample multiplies those rates by 8/31 because the demonstration date is 8 December 2026. Earlier chart months use factors 0.72, 0.80, 0.88, 0.93, and 1.00 so the line is a ramp, not an invoice. A NAT planning estimate of about $32.85 for 730 hours is shown as something the design leaves off. It was not taken from a bill.

The Cost Explorer client exists and was not called. Tests assert that the client is not constructed when live mode is off. Activating the Environment cost-allocation tag in the billing console was not done, so a future Cost Explorer grouping by that tag would not work until the account setting is on.

## Testing methodology and actual results

Tests are local. `terraform test` uses `mock_provider "aws"`. Pytest does not build a cloud client unless a test passes a fake one. No performance benchmark was run. No load figure is claimed.

First submission pass, 5:35 PM to 5:36 PM IST on 8 December 2026:

| Command | Result |
| --- | --- |
| terraform fmt -check -recursive terraform | Exit 0, no diff |
| make validate | Exit 0 for all 12 roots |
| make test-terraform | Exit 0, 28 passed, 0 failed |
| opa test policies | PASS: 19/19 |
| pytest -q | 24 passed |
| scripts/secret_scan.py | secret scan: no findings |
| scripts/review_workflows.py | workflow review: approval model holds |
| compliant plan gate | Exit 0 |
| public SSH plan gate | Exit 1, one expected denial |

The 28-count staging root had a composition test and did not yet assert the `confirm_apply` refusal. That run was added in `terraform/environments/staging/tests/composition.tftest.hcl`. Formatting stayed clean. `terraform test` for all 12 roots was run again and finished at 5:38 PM IST, exit 0, 29 passed, 0 failed. Staging then showed 2 passed. Validate was not repeated after that test-only edit, because the configuration files did not change.

The 5:22 PM IST pass earlier the same day, including defects those commands found and the fixes, is the first half of `TEST_REPORT.md`. This report does not replace that record.

A later local polish pass on the same day ran from 6:39 PM to 6:40 PM IST (13:09:02 UTC to 13:10:01 UTC). `terraform fmt -check -recursive terraform` exited 0. `make validate` exited 0 for all 12 roots. `make test-terraform` exited 0 with 29 passed and 0 failed. `opa test policies` reported `PASS: 19/19`. `.venv/bin/pytest -q` reported 32 passed. The secret scan printed `secret scan: no findings`. The workflow review printed `workflow review: approval model holds`. No AWS call was made.

## Dashboard screenshots

This PDF does not include screenshots. The public dashboard was opened in a browser on 8 December 2026 at 6:28 PM IST, and that check is written in `GITHUB_PUBLICATION_REPORT.md`. No performance measurement was taken.

Not run: `terraform apply`, `terraform plan` against AWS, Organizations, Cost Explorer, GitHub-hosted workflow runs, and a third-party image scanner.

## Recovery strategy

Versioning on the state bucket is the recovery copy. The lock is the `.tflock` object. The operator order for a stuck lock, a state-version restore, and a lost local bootstrap state is in `RECOVERY_GUIDE.md`. None of those steps have been executed, because no state has been written. RPO and RTO are design targets, not measured times. The state bucket is not replicated to a second region.

## Limitations and future enhancements

Implemented now: modules, three environments, backend blocks, bootstrap guard, organization sketch, OIDC and break-glass templates, Rego and tests, workflow files, dashboard, budgets in code, secret scan, and the documents in the repository root.

Simulated: dashboard cost, health, deployment history, promotion samples, and the recovery drill status.

Requires a future approved AWS deployment, which this project does not perform: bootstrap apply, real account IDs, real emails, GitHub environment reviewers, the state bucket, workload apply, budget notifications, and cost-allocation tag activation.

Reasonable later work, still not done: a measured recovery drill, CloudTrail if approved, cross-region state replication if the cost is accepted, required reviewers on the GitHub environments, and a hosted validation run that passes after OPA is installed for pytest. The repository itself now exists.

Remaining submission work: record `DEMO_SCRIPT.md` and `INTERNSHIP_EXPERIENCE_SCRIPT.md`, then submit the portal yourself. This report does not complete that submission.

## Conclusion

The repository is ready for a reviewer to clone and run locally. The design separates environments, locks state, keeps production on a manual path, and rejects the unsafe plans the policies name. The 8 December 2026 commands recorded in `TEST_REPORT.md` are the evidence for that statement.

It is not a completed multi-account deployment. No resource was created. Hosted validation has run and is recorded above, including the Python failure. No Unified Mentor portal upload was made by this review. A real apply remains the sequence in `DEPLOYMENT_GUIDE.md`, and it still needs explicit approval.

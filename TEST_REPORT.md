# Test report

Recorded on this workspace on 8 December 2026, 5:22 PM IST (11:52 UTC). No AWS account was called. `terraform apply` was not run. GitHub Actions did not execute on a runner. The workflow results below are a local YAML review.

## Tools

| Tool | Version |
| --- | --- |
| Terraform | 1.17.3 |
| AWS provider, from the lock file | 6.75.0 |
| OPA | 1.23.0 |
| Python | 3.12 |
| pytest | 9.2.0 |
| Streamlit | 1.68.0 |
| Plotly | 7.2.0 |

## Commands and results

`terraform fmt -check -recursive terraform` completed with no diff.

`terraform validate` completed for all twelve roots after `terraform init -backend=false`: tagging, networking, S3, IAM, monitoring, budgets, bootstrap, dev, staging, prod, organization, and cross-account.

`terraform test` in those roots, after init:

| Root | Result |
| --- | --- |
| modules/tagging | 3 passed |
| modules/networking | 2 passed |
| modules/s3 | 5 passed |
| modules/iam | 5 passed |
| modules/monitoring | 1 passed |
| modules/budgets | 2 passed |
| bootstrap | 2 passed |
| environments/dev | 2 passed |
| environments/staging | 1 passed |
| environments/prod | 2 passed |
| accounts/organization | 2 passed |
| accounts/cross-account | 1 passed |

28 passed, 0 failed. The tests use `mock_provider "aws"` and do not create cloud resources. They check public access block, TLS deny on the bucket policy, NAT count zero, the production guard, OIDC subject pinning, the break-glass MFA and external-id precondition, and that organization accounts stay at count zero.

`opa test policies` reported `PASS: 19/19`. That is  positive and negative cases for public buckets, encryption, tags, security groups, production force-destroy, unapproved NAT, EC2, and the aggregated bundle.

`pytest` reported 24 passed. Coverage includes cost maths, promotion gates, the static design review, sample data against tfvars, the OPA plan gate, Cost Explorer parsing with a fake client and a test that the client is not constructed when live mode is off, the secret scanner, workflow approval rules, and a Streamlit `AppTest` that opens every sidebar page.

`scripts/secret_scan.py` printed `secret scan: no findings`.

`scripts/review_workflows.py` printed `workflow review: approval model holds`.

`scripts/opa_check_plan.py testdata/plans/compliant.json` printed `OPA: no denials`.

`scripts/opa_check_plan.py testdata/plans/public_ssh.json` exited 1 and printed:

`module.network.aws_vpc_security_group_ingress_rule.ssh allows a dangerous ingress rule from the internet`

`scripts/record_verification.py` wrote `artifacts/last-verification.json` with `opa_exit_code` 0 and `design_review_passed` true.

## Defects found by those runs and fixed

| Failure | Fix |
| --- | --- |
| `terraform test` reported an unknown AWS provider until init | Makefile and the validation workflow run `init -backend=false` first |
| Budget assertions indexed `cost_filter` and `notification`, which are sets | Assertions use `for` filters |
| `opa eval -d policies` merged the two plan fixtures because they lived under `policies/` | Fixtures moved to `testdata/plans` |
| Design review looked for a quoted `"Effect"` key | It now matches HCL `Effect = "Deny"` |
| Workflow review looked for the exact text `terraform validate` | It accepts `terraform -chdir=... validate` |

## Not run

- `terraform apply` and `terraform plan` against AWS
- AWS Organizations, Cost Explorer, and any paid API
- The GitHub-hosted workflow runs
- A third-party scanner such as Trivy. Security checks that did run are OPA, the secret scan, and the IAM and network assertions in `terraform test`

## Submission review, 8 December 2026

These commands were run again for the submission review. No AWS API was called. `terraform apply` was not run. GitHub Actions did not execute on a hosted runner.

The first pass started at 5:35 PM IST (12:05 UTC) and the log finished at 5:36 PM IST.

| Command | Result |
| --- | --- |
| `terraform fmt -check -recursive terraform` | Exit 0, no diff |
| `make validate` | Exit 0. All 12 roots printed `Success! The configuration is valid.` |
| `make test-terraform` | Exit 0. 28 passed, 0 failed. Staging had one run |
| `opa test policies` | `PASS: 19/19` |
| `.venv/bin/pytest -q` | 24 passed (`........................`) |
| `scripts/secret_scan.py` | `secret scan: no findings` |
| `scripts/review_workflows.py` | `workflow review: approval model holds` |
| `scripts/opa_check_plan.py testdata/plans/compliant.json` | Exit 0, `OPA: no denials` |
| `scripts/opa_check_plan.py testdata/plans/public_ssh.json` | Exit 1, one denial: dangerous ingress from the internet. This exit is the expected negative result |

Tool versions in that pass: Terraform 1.17.3, OPA 1.23.0, Python 3.12.3, pytest 9.2.0.

Staging did not yet assert the `confirm_apply` refusal that dev and production already assert. `terraform/environments/staging/tests/composition.tftest.hcl` gained `refuses_to_plan_without_acknowledgement`. `terraform fmt -check -recursive terraform` was run again and stayed clean. `terraform test` was then run for all 12 roots and finished at 5:38 PM IST (12:08 UTC), exit 0:

| Root | Result |
| --- | --- |
| modules/tagging | 3 passed |
| modules/networking | 2 passed |
| modules/s3 | 5 passed |
| modules/iam | 5 passed |
| modules/monitoring | 1 passed |
| modules/budgets | 2 passed |
| bootstrap | 2 passed |
| environments/dev | 2 passed |
| environments/staging | 2 passed |
| environments/prod | 2 passed |
| accounts/organization | 2 passed |
| accounts/cross-account | 1 passed |

29 passed, 0 failed. `terraform validate` was not repeated after that test-only edit. The configuration files did not change.

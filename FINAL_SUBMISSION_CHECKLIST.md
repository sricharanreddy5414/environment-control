# Final submission checklist

Reviewed on 8 December 2026. This file records what is in the repository and what has not been done. It does not submit the project.

## Completed deliverables

| Deliverable | Status |
| --- | --- |
| Terraform modules: tagging, networking, S3, IAM, monitoring, budgets | In the repository |
| Dev, staging, and production roots with separate state keys | In the repository |
| S3 backend blocks with `encrypt` and `use_lockfile` | In the repository. Bucket not created |
| Bootstrap root that refuses to plan unless `confirm_bootstrap=true` | In the repository. Not applied |
| Organizations sketch and break-glass role template | In the repository. `create_organization` is false. No accounts created |
| GitHub OIDC trust pinned to the GitHub environment name | In the IAM module and the deploy workflows |
| OPA policies and positive and negative tests | `policies/`. `opa test` PASS 19/19 at 5:36 PM IST |
| GitHub Actions workflow files | Four files. Not executed on a hosted runner |
| Streamlit dashboard, eleven sections, Plotly, SIMULATED banner | In `dashboard/` |
| Cost tags, budget ceilings, Cost Explorer client left off | `COST_GOVERNANCE.md` |
| Secret scan and workflow review | Both clean at 5:36 PM IST |
| Documentation set | Root markdown files listed in `README.md` |
| Print report | `SUBMISSION_REPORT.md` and `docs/Multi-Environment-IaC-Platform-Report.pdf` |
| Timed demonstration script | `DEMO_SCRIPT.md` |

## Actual test results

Recorded on this workspace. No AWS API was called.

From 5:35 PM to 5:36 PM IST:

- `terraform fmt -check -recursive terraform`: exit 0, no diff
- `make validate`: exit 0, 12 roots valid
- `make test-terraform`: exit 0, 28 passed, 0 failed
- `opa test policies`: PASS 19/19
- `.venv/bin/pytest -q`: 24 passed
- `scripts/secret_scan.py`: no findings
- `scripts/review_workflows.py`: approval model holds
- Compliant plan gate: exit 0
- Public SSH plan gate: exit 1 with one denial. That exit is expected

After adding the staging `confirm_apply` refusal test, `terraform fmt -check` was clean again. `terraform test` for all 12 roots finished at 5:38 PM IST: 29 passed, 0 failed. Staging was 2 passed. `terraform validate` was not repeated after that test-only edit.

An earlier pass the same day at 5:22 PM IST is the first half of `TEST_REPORT.md`.

A polish pass from 6:39 PM to 6:40 PM IST is also in `TEST_REPORT.md`: fmt clean, 12 validates clean, Terraform tests 29 passed, OPA 19/19, pytest 32 passed, secret scan clean, workflow review clean. Those are local results. The hosted Python job had already failed because OPA was missing, and that failure is recorded separately.

## Remaining manual tasks

1. In GitHub settings for https://github.com/sricharanreddy5414/environment-control, create environments named exactly `development`, `staging`, and `production`. On staging and production, turn on required reviewers and add yourself. The environments API on 8 December 2026 returned no environments, so this is not done.
2. Do not add AWS access keys. Leave Actions variables `AWS_DEPLOY_ROLE_ARN` and `TF_STATE_BUCKET` unset until an approved deployment. Both were unset when checked the same day. Do not run the deploy workflows.
3. Replace `REPLACE_GITHUB_ORG`, `name_suffix=example`, placeholder account IDs, and `platform-alerts@example.com` only when you approve a real deploy.
4. Do not run `terraform apply`, bootstrap, or account creation until you have approved the cost. `DEPLOYMENT_GUIDE.md` is the sequence. It is not an instruction to run it now.
5. Upload `docs/Multi-Environment-IaC-Platform-Report.pdf` wherever Unified Mentor asks for the report.
6. Record the project explanation from `DEMO_SCRIPT.md` and the short experience video from `INTERNSHIP_EXPERIENCE_SCRIPT.md`.
7. Submit through the Unified Mentor portal yourself. This review cannot see that portal.

## GitHub repository publication status

Published: https://github.com/sricharanreddy5414/environment-control

Hosted Actions have run the validation workflow on push. They have not applied infrastructure. The results, including the Python job failure before OPA was added to that job, are in `TEST_REPORT.md`. GitHub environments and Actions variables are not configured.

## Dashboard publication status

Published: https://environment-control-ibtrauzdevzgubeyc2qvys.streamlit.app

Opened without a sign-in on 8 December 2026 at 6:28 PM IST. The figures are simulated. Streamlit secrets were left empty.

## PDF report status

Generated locally from `SUBMISSION_REPORT.md` as `docs/Multi-Environment-IaC-Platform-Report.pdf` during this review. It contains the test results above. It contains no deployment screenshot and no measured performance figure.

## Video recording status

Not recorded. Scripts are `DEMO_SCRIPT.md` and `INTERNSHIP_EXPERIENCE_SCRIPT.md`.

## Unified Mentor submission status

Not submitted. The GitHub repository and the public dashboard exist. Portal submission is still yours to complete after both videos are recorded.

## Ready or not

A reviewer can open the GitHub repository and the public dashboard. AWS infrastructure has not been deployed. The submission is not finished until both videos are recorded and you submit the portal form yourself.

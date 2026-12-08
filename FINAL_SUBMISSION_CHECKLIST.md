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

## Remaining manual tasks

1. Create the GitHub repository you will submit, if you want one. This review did not create it and did not push.
2. On that repository, create GitHub environments `development`, `staging`, and `production`, and add required reviewers on staging and production.
3. Replace `REPLACE_GITHUB_ORG`, `name_suffix=example`, placeholder account IDs, and `platform-alerts@example.com` only when you approve a real deploy.
4. Do not run `terraform apply`, bootstrap, or account creation until you have approved the cost. `DEPLOYMENT_GUIDE.md` is the sequence. It is not an instruction to run it now.
5. Upload `docs/Multi-Environment-IaC-Platform-Report.pdf` wherever Unified Mentor asks for the report.
6. Record the demonstration from `DEMO_SCRIPT.md` if the evaluation requires a video.
7. Submit through the Unified Mentor portal yourself. This review cannot see that portal.

## GitHub repository publication status

Not published. No github.com repository was created for this submission during the review. Workflow files have not run on GitHub-hosted runners.

## Dashboard publication status

Not published. This review did not publish the app and did not accept publishing terms. Run it locally with the command in `DEMO_SCRIPT.md`.

## PDF report status

Generated locally from `SUBMISSION_REPORT.md` as `docs/Multi-Environment-IaC-Platform-Report.pdf` during this review. It contains the test results above. It contains no deployment screenshot and no measured performance figure.

## Video recording status

Not recorded.

## Unified Mentor submission status

Not submitted. The local project can be reviewed from a clone. Portal submission, the GitHub remote you choose, and any required video are still yours to complete.

## Ready or not

The repository is ready for a local internship review: clone it, follow `README.md`, and use `DEMO_SCRIPT.md`.

It is not a finished submission until you publish the Git repository you intend to hand in, upload the PDF, and complete whatever video or portal step the mentor assigned. Do not describe the platform as deployed.

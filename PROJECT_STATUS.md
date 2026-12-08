# Project status

Status date: 8 December 2026, 5:38 PM IST. Mode: local only. AWS resources created: none.

## Phase summary

### Phase 1. Initialise

The workspace git repository was already initialised. The project files, Python dependencies, and ignore rules were added. No GitHub repository was created.

### Phase 2. Terraform architecture

Modules and three environment roots are in place. `terraform validate` succeeded for every root. `terraform test` passed 28 assertions with the AWS provider mocked.

### Phase 3. Remote state

Backends use encrypted S3 and `use_lockfile`. Bootstrap is a separate root that refuses to plan unless `confirm_bootstrap=true`. Recovery steps are documented and have not been executed against AWS.

### Phase 4. Multi-account

Organization resources exist and stay at count zero. A test proves that requesting creation with `@example.com` emails fails. The break-glass role requires MFA, an external id, and an IAM role principal. GitHub OIDC trust is pinned to the GitHub environment name.

### Phase 5. OPA

Nineteen policy tests passed. A compliant synthetic plan is allowed. A public SSH rule is denied.

### Phase 6. GitHub Actions

Four workflows are valid YAML. Validation does not apply. Deploy workflows are manual. Production apply depends on the approve job and the `production` environment. These workflows have not run on GitHub.

### Phase 7. Dashboard

The Streamlit app covers the eleven requested sections with Plotly. Sample data is labelled SIMULATED. `AppTest` opened every page without an exception.

### Phase 8. Cost

Budgets are $25, $75, and $200, filtered on the Environment tag. The planning model excludes NAT. Cost Explorer code exists and was not called.

### Phase 9. Security

Public access block, TLS deny, encryption, least-privilege denies, OIDC, and the secret scan are implemented. The secret scan reported no findings.

### Phase 10. Testing

Results, including defects the tests found, are in `TEST_REPORT.md`. Pytest: 24 passed. OPA: 19 passed. Terraform tests: 28 passed. fmt check: clean.

### Phase 11. Documentation

The requested documents are in the repository root, including this file.

### Submission review

On 8 December 2026 the local suite was run again. From 5:35 PM to 5:36 PM IST: fmt clean, 12 validates clean, Terraform tests 28 passed, OPA 19/19, pytest 24 passed, secret scan clean, workflow review clean. The public SSH plan fixture exited 1, which is the expected denial.

Staging was missing the acknowledgement refusal test. That test was added. All 12 roots were tested again and finished at 5:38 PM IST with 29 passed and 0 failed. `SUBMISSION_REPORT.md`, `DEMO_SCRIPT.md`, `COST_GOVERNANCE.md`, `RECOVERY_GUIDE.md`, and `FINAL_SUBMISSION_CHECKLIST.md` record that review. The PDF is `docs/Multi-Environment-IaC-Platform-Report.pdf`.

At 5:38 PM IST no GitHub repository had been published, the dashboard was not public, no demo video had been recorded, and nothing had been submitted to the Unified Mentor portal.

### Public-readiness audit

The dashboard no longer calls AWS. The recovery page checks ten allowlisted documents and does not show file contents. Pytest after that change: 32 passed. Secret scan: no findings. A browser pass of all eleven pages found the SIMULATED and PLACEHOLDER labels. Details are in `PUBLICATION_SECURITY_REPORT.md`. The app was not public at the time of that audit.

### Hosting

Vercel cannot run this Streamlit process. `HOSTING.md` is the deployment path: Streamlit Community Cloud, or the Dockerfile. A clean local copy on 8 December 2026 at 5:57 PM IST returned HTTP 200 `ok` from `/_stcore/health` and HTTP 101 from `/_stcore/stream`. No public site had been tested at that time. The image was not built, because Docker is not available here.

## Publication, later on 8 December 2026

GitHub `main` is https://github.com/sricharanreddy5414/environment-control. The public dashboard is https://environment-control-ibtrauzdevzgubeyc2qvys.streamlit.app. It was opened without a sign-in at 6:28 PM IST. The figures are simulated. No AWS resource was created.

Three hosted runs of Terraform validation completed. The format, validate, and test job succeeded, and the OPA job succeeded. The Python job failed because `opa` was not on that job's PATH: 30 passed, 2 failed. That is a hosted result, not a local one. The workflow file was then changed to install OPA 1.23.0 before pytest. Run 48068860772 completed at 6:51 PM IST with all three jobs successful, including pytest 32 passed. That run did not apply infrastructure.

GitHub environments `development`, `staging`, and `production` are not configured. Actions variables `AWS_DEPLOY_ROLE_ARN` and `TF_STATE_BUCKET` are unset. Deploy workflows were not dispatched.

The project explanation video, the internship experience video, and the Unified Mentor portal submission are still pending.

## Remaining, on purpose

- Approving and running bootstrap
- Creating or attaching real AWS accounts
- Replacing placeholder emails, GitHub org, account IDs, and the bucket suffix
- Configuring GitHub environment reviewers
- Any NAT, flow log, EC2, RDS, or Cost Explorer use

Do not treat the dashboard figures as an AWS bill.

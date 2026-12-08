# Project explanation script

About six and a half minutes. Read the lines in order. Do not log in to AWS, do not run `terraform apply`, and do not dispatch a deploy workflow.

Use the public dashboard when you demonstrate the pages:

https://environment-control-ibtrauzdevzgubeyc2qvys.streamlit.app

The repository on screen is:

https://github.com/sricharanreddy5414/environment-control

If a command fails, read the output. Do not describe an older result as if that failure just passed. Local results and GitHub Actions results are different, and both are in `TEST_REPORT.md`.

## 0:00 – 0:45. Problem

Say:

> A shared Terraform root makes development and production change the same state, with the same approval path. A public bucket or an open security group can then ship because nothing checks the plan. This project designs development, staging, and production as separate roots, separate state keys, and, later, separate AWS accounts. The constraint for the internship was to show that design without creating the accounts or the resources. Nothing in this repository has been applied. There is no VPC, no state bucket, and no bill.

Show the first paragraphs of `README.md`, including the two published URLs.

## 0:45 – 1:30. Architecture

Open `ARCHITECTURE.md` and the account table in `SUBMISSION_REPORT.md`.

Say:

> The target is one management account and one account per environment. The IDs 111111111111, 222222222222, 333333333333, and 444444444444 are placeholders. Management would hold the state bucket. Each environment would keep its own state key. GitHub Actions would assume a role with OIDC, not a long-lived access key. That diagram is the design. It is not a map of live accounts.

## 1:30 – 2:30. Terraform environments

Open `terraform/environments/prod/terraform.tfvars`. Point at the placeholder account ID, `enable_nat_gateway = false`, `sse_algorithm = "aws:kms"`, and `github_org = "REPLACE_GITHUB_ORG"`.

Say:

> Dev uses 10.10.0.0/16 and AES256. Staging uses 10.20.0.0/16. Production uses 10.30.0.0/16, a customer managed key, and a confidential classification. Each root refuses to plan until confirm_apply is true. Production also refuses a NAT Gateway. The modules cover tags, networking, S3, IAM, monitoring, and budgets. NAT, flow logs, EC2, and RDS stay off. I am not going to turn them on.

## 2:30 – 3:30. Security and OPA

From the repository root:

```bash
export PATH="$HOME/.local/bin:$PATH"
opa test policies
PYTHONPATH=src .venv/bin/python scripts/opa_check_plan.py testdata/plans/public_ssh.json
echo "public_ssh_exit:$?"
```

Say, after the public SSH command exits 1:

> That exit is the negative test. The policy denied a world SSH rule. The policies also deny public S3 access, missing encryption, missing tags, unapproved NAT, and weak production settings. The compliant fixture is the opposite case, and it is recorded as exit 0 in the test report. The deploy role denies creating NAT Gateways, instances, and RDS. No penetration test was run.

## 3:30 – 4:20. CI/CD

Open `.github/workflows/deploy-prod.yml` and `.github/workflows/terraform-validation.yml`.

Say:

> A push or a pull request runs validation only. It does not apply. Development, staging, and production deploys start only from workflow_dispatch. Production also requires the phrase deploy-production and the GitHub environment named production. Those environments are not configured yet. I checked: the environments list was empty, and the deploy role variable is unset. I am not going to dispatch a deploy.

Then say the hosted result exactly:

> GitHub has run the validation workflow. Three earlier runs passed Terraform and OPA and failed Python because opa was not installed on that job. After that install, run 48068860772 completed at 6:51 PM IST with all three jobs successful: 29 Terraform tests, OPA 19 of 19, and pytest 32 passed. That is a hosted result. It still did not apply anything. Local tests are a separate record in the same report.

## 4:20 – 5:50. Dashboard

Open https://environment-control-ibtrauzdevzgubeyc2qvys.streamlit.app. On each page, read the banner. It begins with SIMULATED.

1. Executive overview. Four placeholder account IDs. The spend chart is a sample, about $0.38, $0.72, and $1.52. The NAT figure is a planning estimate, not a bill.
2. Production. Encryption `aws:kms`, NAT disabled, state key `env/prod/terraform.tfstate`.
3. Promotion pipeline. Production stays blocked until the manual gates are present.
4. Approval gates. Read the list that still requires explicit approval, including apply, account creation, bootstrap, NAT, and Cost Explorer.
5. Monthly cost charts. The titles say SIMULATED. December is a partial sample through 8 December 2026.
6. Recovery status. Ten allowlisted documents. File contents are not shown. The drill steps say "not run".

Say:

> This site does not call AWS. Health, cost, and deployment history are simulated. A passing recovery row means the document is on the allowlist. It does not mean a bucket exists.

## 5:50 – 6:30. Testing evidence

Say:

> On 8 December 2026, a local pass from 6:39 PM to 6:40 PM IST recorded fmt clean, 12 validates clean, 29 Terraform tests passed, OPA 19 of 19, and pytest 32 passed. The secret scan found nothing, and the workflow review said the approval model holds. An earlier local pass at 5:38 PM IST is the same Terraform count. The hosted Python failure is also written down. I am not mixing those two.

## 6:30 – 7:00. Limitations

Say:

> What is implemented is the Terraform, the policies, the workflow files, the cost model, and this dashboard. What is simulated is cost, health, and deployment history. What is not done is AWS bootstrap, account creation, GitHub environment reviewers, and any apply. The videos can be recorded from this script and from the short experience script. The Unified Mentor portal is still mine to submit. I have not submitted it, and I have not deployed the platform.

# Demonstration script

About six and a half minutes. Speak the lines. Run the commands. Do not log in to AWS, do not run `terraform apply`, and do not dispatch a deploy workflow.

If a command fails, read the output. Do not describe `TEST_REPORT.md` as if that failure just passed.

## 0:00 – 0:45. What this is

Say:

> This is a local design for a three-environment Terraform platform: development, staging, and production. The modules, the remote-state bucket, the organization, the policies, and the GitHub workflows are in the repository. None of them have been applied. There is no AWS account, no VPC, and no bill. The account IDs 111111111111, 222222222222, 333333333333, and 444444444444 are placeholders. Every cost, health, and deployment figure in the dashboard is simulated.

Show the first paragraph of `README.md`.

## 0:45 – 1:30. Safety switches

Open `terraform/environments/prod/terraform.tfvars`. Point at:

- `account_id = "444444444444"`
- `enable_nat_gateway = false`
- `sse_algorithm = "aws:kms"`
- `data_classification = "confidential"`
- `github_org = "REPLACE_GITHUB_ORG"`

Say:

> Production cannot plan until confirm_apply is set, and it still refuses a NAT Gateway. The deploy role denies creating NAT Gateways, instances, and RDS. I will not turn those switches on.

Open `terraform/modules/iam/policies.tf` and show `DenyUnapprovedPaidServicesAndLongLivedCredentials`.

## 1:30 – 3:00. Policies and tests

From the repository root, with the virtualenv already installed:

```bash
export PATH="$HOME/.local/bin:$PATH"
opa test policies
PYTHONPATH=src .venv/bin/python scripts/opa_check_plan.py testdata/plans/public_ssh.json
echo "public_ssh_exit:$?"
PYTHONPATH=src .venv/bin/python scripts/opa_check_plan.py testdata/plans/compliant.json
```

Say, after the public SSH command exits 1:

> That exit is the negative test. The policy denied a world SSH rule. The compliant plan should print no denials.

If you have another minute, run one Terraform root instead of the full suite:

```bash
terraform -chdir=terraform/environments/prod test
```

Say:

> The full twelve-root suite was run on 8 December 2026 and finished at 5:38 PM IST with 29 passed and 0 failed. Pytest was 24 passed. Those commands are in TEST_REPORT.md. I am not going to claim a GitHub Actions run, because these workflows have not executed on a hosted runner.

## 3:00 – 5:15. Dashboard

```bash
.venv/bin/python -m streamlit run dashboard/app.py --server.address 127.0.0.1 --server.port 8741
```

Open the URL Streamlit prints. On each page, read the banner. It begins with SIMULATED.

1. Executive overview. Placeholder account map. NAT callout is a planning estimate of about $32.85, not a bill.
2. Production. Encryption `aws:kms`, NAT disabled, state key `env/prod/terraform.tfstate`. The health line is a simulated approval wait, not an AWS alarm.
3. Promotion pipeline. Production is blocked until the manual gates are present.
4. Approval gates. Production needs the phrase `deploy-production` and the GitHub environment `production`.
5. Cost breakdown. Service rows and the budget ceilings $25, $75, and $200.
6. Recovery status. Design checks read the repository. The drill table says the steps were not run.

Say:

> The recovery checks are the one local reading of this checkout. They pass when the files still match the design. They do not mean a bucket exists.

## 5:15 – 6:15. CI that has not run

Open `.github/workflows/deploy-prod.yml`. Show:

- `on` contains only `workflow_dispatch`
- apply exits unless `confirmation` is `deploy-production`
- the apply job `needs` the approve job
- both jobs set `environment: production`

Say:

> A pull request runs validation and does not apply. Production cannot start from a push. Required reviewers still have to be set on the GitHub environment after a repository exists. The workflow file cannot do that by itself.

## 6:15 – 6:45. Close

Say:

> What is implemented is the Terraform, the OPA policies, the workflow files, the cost model, and this dashboard. What is simulated is cost, health, and deployment history. What is not done is AWS bootstrap, account creation, and any apply. The next step, only with explicit approval, is DEPLOYMENT_GUIDE.md. I have not taken that step.

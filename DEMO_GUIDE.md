# Demo guide

`DEMO_SCRIPT.md` is the timed 5–7 minute talk, with the words to say and the commands to run. This file is the same path in checklist form.

## Public review

The dashboard is a demonstration. It is safe to look at without AWS credentials. It does not call AWS, even if `UM_COST_EXPLORER`, `AWS_ACCESS_KEY_ID`, or `AWS_SECRET_ACCESS_KEY` are present in the environment.

**SIMULATED** means the cost, health, deployment history, promotion state, policy scenario counts, and recovery drill were not read from AWS or from GitHub Actions. **PLACEHOLDER** means the account IDs `111111111111`, `222222222222`, `333333333333`, and `444444444444` are not real accounts.

The Recovery page checks only these documents, and it does not show their contents: `README.md`, `ARCHITECTURE.md`, `SECURITY.md`, `COST_GOVERNANCE.md`, `COST_ESTIMATION.md`, `DEPLOYMENT_GUIDE.md`, `RECOVERY_GUIDE.md`, `RECOVERY_PLAN.md`, `CHANGE_MANAGEMENT.md`, and `DEMO_GUIDE.md`. It does not open `.env` files, Terraform state, `terraform.tfvars`, private keys, or paths outside the project.

Do not treat a green documentation check, a "succeeded" deployment row, or a dollar figure as evidence that infrastructure was created. No account, bucket, VPC, or budget has been applied.

Use this order in a local review. Do not log in to AWS and do not dispatch a deploy workflow against a real account.

## 1. Show the safety switches

Open `terraform/environments/prod/terraform.tfvars` and `terraform/environments/prod/main.tf`.

Point out:

- `enable_nat_gateway = false`
- `sse_algorithm = "aws:kms"`
- `data_classification = "confidential"`
- `confirm_apply` defaults to false
- the production precondition

Then show `terraform/modules/iam/policies.tf` and the statement `DenyUnapprovedPaidServicesAndLongLivedCredentials`.

## 2. Run the checks

```bash
export PATH="$HOME/.local/bin:$PATH"
terraform fmt -check -recursive terraform
opa test policies
.venv/bin/pytest -q
PYTHONPATH=src .venv/bin/python scripts/opa_check_plan.py testdata/plans/public_ssh.json
```

The last command is expected to exit 1. That is the negative demonstration. The compliant fixture exits 0:

```bash
PYTHONPATH=src .venv/bin/python scripts/opa_check_plan.py testdata/plans/compliant.json
```

The recorded results are in `TEST_REPORT.md`. If a command fails, use that output. Do not describe an older run as if it just passed.

## 3. Walk the dashboard

```bash
.venv/bin/python -m streamlit run dashboard/app.py --server.address 127.0.0.1 --server.port 8741
```

Visit, in order:

1. Executive overview. The banner says SIMULATED and PLACEHOLDER. Each environment bar is labelled with a dollar amount, and the same amounts are in the table under the chart. The NAT callout is a SIMULATED planning estimate.
2. Production. The health value starts with SIMULATED. The account ID starts with PLACEHOLDER. Encryption is `aws:kms`, NAT is disabled, and the state key is `env/prod/terraform.tfstate`.
3. Promotion pipeline. The production state is SIMULATED · blocked.
4. Approval gates. Production needs the phrase `deploy-production`.
5. OPA policy results. The scenario table is SIMULATED. The verification summary shows only an exit code, a pass flag, a timestamp, and a fixed note.
6. Cost breakdown and monthly charts. Titles say SIMULATED. December is month-to-date in the sample. The monthly table lists development, staging, and production on every row.
7. Recovery status. The table names the allowlisted documents. The drill table says the steps were not run.

## 4. Show CI without pretending it ran in GitHub

Open `.github/workflows/deploy-prod.yml`. Show that `on` contains only `workflow_dispatch`, that apply `needs: approve`, and that both jobs set `environment: production`.

## 5. Say what was not done

No account, bucket, VPC, or budget exists in AWS because this project was not applied. The next step, if the reviewer wants it, is the approved bootstrap in `DEPLOYMENT_GUIDE.md`.

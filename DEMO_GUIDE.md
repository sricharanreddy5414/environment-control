# Demo guide

`DEMO_SCRIPT.md` is the timed 5–7 minute talk, with the words to say and the commands to run. This file is the same path in checklist form.

Use this order in a review. Everything here is local. Do not log in to AWS and do not dispatch a deploy workflow against a real account.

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

1. Executive overview. The banner says SIMULATED. Account IDs are placeholders. The NAT callout is a planning estimate.
2. Production. Encryption is `aws:kms`, NAT is disabled, the state key is `env/prod/terraform.tfstate`.
3. Promotion pipeline. Production is blocked.
4. Approval gates. Production needs the phrase `deploy-production`.
5. OPA policy results. The scenario table is simulated. If `artifacts/last-verification.json` exists, the bottom of the page is the recorded local OPA run.
6. Cost breakdown and monthly charts. December is month-to-date in the sample.
7. Recovery status. The design checks read the repository. The drill table says the steps were not run.

## 4. Show CI without pretending it ran in GitHub

Open `.github/workflows/deploy-prod.yml`. Show that `on` contains only `workflow_dispatch`, that apply `needs: approve`, and that both jobs set `environment: production`.

## 5. Say what was not done

No account, bucket, VPC, or budget exists in AWS because this project was not applied. The next step, if the reviewer wants it, is the approved bootstrap in `DEPLOYMENT_GUIDE.md`.

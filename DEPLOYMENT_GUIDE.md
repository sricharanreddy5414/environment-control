# Deployment guide

Local validation does not need AWS credentials and does not create resources. A real deploy is a separate decision. Do not run `terraform apply` from this guide until you have approved the account, the bucket names, and the cost.

## 1. Local validation

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
export PATH="$HOME/.local/bin:$PATH"   # Terraform 1.17.3 and OPA 1.23.0
make verify
```

`make verify` formats, initialises each root with `-backend=false`, runs `terraform test`, `opa test`, pytest, the secret scan, and the workflow review.

To validate one environment without applying:

```bash
terraform -chdir=terraform/environments/dev init -backend=false -input=false
terraform -chdir=terraform/environments/dev validate
terraform -chdir=terraform/environments/dev test
```

`terraform plan` in an environment fails until `-var=confirm_apply=true`. That failure is deliberate.

## 2. What has to change before an approved apply

1. Replace `REPLACE_GITHUB_ORG` and `name_suffix=example`.
2. Replace placeholder account IDs if real accounts exist.
3. Replace `platform-alerts@example.com`.
4. Create the GitHub environments `development`, `staging`, and `production`. Put required reviewers on `staging` and `production`.
5. Set GitHub Actions variables `AWS_DEPLOY_ROLE_ARN` and `TF_STATE_BUCKET` per environment. Do not create `AWS_ACCESS_KEY_ID` secrets for these workflows.
6. Confirm the GitHub OIDC thumbprints. The IAM API still requires a thumbprint list. AWS does not use it to validate GitHub's tokens. The defaults are the historical GitHub values `6938fd4d98bab03faadb97b34396831e3780aea1` and `1c58a3a8518e8759bf075b76b750d4f2df264fcd`.

Thumbprint check, run only when you are ready to compare:

```bash
openssl s_client -servername token.actions.githubusercontent.com \
  -showcerts -connect token.actions.githubusercontent.com:443 </dev/null 2>/dev/null \
  | openssl x509 -fingerprint -noout -sha1
```

## 3. Bootstrap, once, by hand

Bootstrap uses local state first. CI does not apply it.

```bash
terraform -chdir=terraform/bootstrap init -backend=false
terraform -chdir=terraform/bootstrap plan \
  -var=confirm_bootstrap=true \
  -var=account_id=YOUR_ACCOUNT_ID \
  -var=state_bucket_name=YOUR_GLOBALLY_UNIQUE_BUCKET
```

Review the plan. Apply only after explicit approval. Then copy `backend.tf.example` to `backend.tf` and migrate state with `terraform init -migrate-state`. The bootstrap key is `bootstrap/terraform.tfstate`, which does not collide with `env/*`.

## 4. Environment plan and apply

After the bucket exists:

```bash
terraform -chdir=terraform/environments/dev init -input=false \
  -backend-config="bucket=YOUR_STATE_BUCKET"
terraform -chdir=terraform/environments/dev plan -input=false \
  -var=confirm_apply=true -out=tfplan
```

Do not apply that plan from a laptop if the GitHub workflow is the path you want to audit. The workflows are:

| Workflow | Trigger | Apply condition |
| --- | --- | --- |
| `terraform-validation.yml` | pull request and push to main | never applies |
| `deploy-dev.yml` | workflow_dispatch | `action=apply`, GitHub environment `development` |
| `deploy-staging.yml` | workflow_dispatch | `action=apply` after the `staging` environment |
| `deploy-prod.yml` | workflow_dispatch | phrase `deploy-production`, then the `production` environment, then apply |

Production has no `push` trigger. A saved plan is uploaded as an artifact with one-day retention and applied only by the later job.

## 5. Single-account lab

The design is one environment per account, because each account can have one GitHub OIDC provider URL. Applying all three roots in one account will conflict on that provider. For a lab, set `create_oidc_provider=false` on the second and third roots and pass the existing provider ARN. State keys still stay distinct.

## 6. Organizations

`terraform/accounts/organization` creates nothing while `create_organization` is false. Setting it true with `@example.com` emails fails a precondition. Real account creation sends email and must be a separate approved change. CI does not target this directory.

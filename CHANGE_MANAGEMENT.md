# Change management

Promotion is dev, then staging, then production. Validation never applies. Production never starts from a push.

## Gates

| Change | How it is allowed | Applies infrastructure |
| --- | --- | --- |
| Pull request | `terraform-validation.yml` | No |
| Dev plan or apply | Manual `deploy-dev.yml` dispatch. Apply uses GitHub environment `development` | Only if someone selects apply |
| Staging apply | Dispatch, then the `staging` environment job | Only after that job |
| Production apply | Dispatch, type `deploy-production`, then the `production` environment job | Only after both |
| State bucket | `confirm_bootstrap=true` on a manual plan | Not in CI |
| New AWS accounts | `create_organization=true` and non-example.com emails | Not in CI |
| NAT Gateway | Code change, `NatApproval=approved`, and an IAM policy change to remove the deny | Not in the default role |
| Cost Explorer | `UM_COST_EXPLORER=live` plus credentials | Paid API, off by default |

`src/um_platform/status.py` encodes the same promotion rules the dashboard shows. Production evidence must include tests, OPA, a change ticket, reviewer approval, manual approval, and the confirmation phrase.

## What a change request should include

- Environment and state key
- Whether `confirm_apply` will be set
- Plan output, or the Terraform test and OPA result if the change is still local
- Cost impact, using `COST_GOVERNANCE.md` and `COST_ESTIMATION.md` until a real bill exists
- Rollback: previous state version id, or "no remote state yet". The procedure is in `RECOVERY_GUIDE.md`

## Separation

Dev may use AES256. Production cannot. The guard is a `terraform_data` precondition, so a bad production tfvars fails `terraform test` and would fail a plan. OPA checks the same rule on plan JSON, so a hand-edited plan still fails the policy gate.

Placeholder account IDs and `name_suffix=example` are there so tests are deterministic. Changing them is a reviewed edit, not a local secret.

## Rollback of a workflow

Deploy concurrency groups do not cancel in progress. To stop a bad production apply, cancel the GitHub run before the apply job starts. After an apply has changed real resources, roll back with a state version as described in `RECOVERY_GUIDE.md`, then plan again. No such apply has happened.

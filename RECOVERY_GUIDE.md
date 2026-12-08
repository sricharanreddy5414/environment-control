# Recovery guide

No state file has been written to AWS. There is no lock object, no state version, and no backup to restore. This guide is the procedure to use after an approved bootstrap. It has not been executed. The dashboard drill table says the steps were not run.

The same page is public at https://environment-control-ibtrauzdevzgubeyc2qvys.streamlit.app on Recovery status. On 8 December 2026 at 6:28 PM IST it reported that all 10 allowlisted documentation checks passed, showed no file contents, and left the three drill steps on "not run". The repository is https://github.com/sricharanreddy5414/environment-control. A documentation pass does not mean a bucket exists.

`RECOVERY_PLAN.md` records the same design. Use this guide when you need the operator order.

## What you can show today, with no AWS account

1. Open the Recovery status page in the dashboard.
2. The design-check table reads this checkout: state keys, encryption, `use_lockfile`, NAT defaults, the S3 public access block, and the three acknowledgement defaults.
3. A passing row means the file still matches the design. It does not mean a bucket exists.
4. The drill table stays on "not run" until someone actually lists a lock or a state version.

The public recovery page runs `review_documentation()` and only opens the documentation allowlist in `src/um_platform/safe_files.py`. It does not show file contents. `review_repository()` remains a local test of the Terraform files and is not called by the dashboard.

## Targets, once a bucket exists

| Target | Design | Measured |
| --- | --- | --- |
| RPO | The last successful state write. Versioning keeps prior copies of the state object | Not measured. Nothing has been deployed |
| RTO | Re-init the backend and apply the restored state | Not measured |
| Lock | S3 object `<state-key>.tflock`, from Terraform `use_lockfile` | No lock exists |

State keys:

- `env/dev/terraform.tfstate`
- `env/staging/terraform.tfstate`
- `env/prod/terraform.tfstate`
- `bootstrap/terraform.tfstate` after the optional migration in `terraform/bootstrap/backend.tf.example`

## What the bucket is designed to guarantee

The bootstrap root uses the S3 module:

- Versioning `Enabled`
- All four Block Public Access settings
- Bucket owner enforced
- Default encryption AES256
- A bucket policy that denies non-TLS transport
- `force_destroy=false`
- Noncurrent versions expire after 90 days
- Incomplete multipart uploads abort after 7 days

The deploy role can read and write objects under its environment prefix and cannot delete the bucket. `prevent_destroy` is not set on the bucket, because Terraform tests destroy ephemeral resources and a hardcoded `prevent_destroy` fails that cleanup. Bucket deletion is blocked by IAM instead. This repository does not replicate the state bucket to another region.

## Stuck lock

Run this only after a real apply has created a lock. Do not invent a lock id.

1. Confirm no apply is still running. Check the GitHub Actions run and the concurrency group `terraform-dev`, `terraform-staging`, or `terraform-prod`.
2. Read the lock id from `env/<environment>/terraform.tfstate.tflock`.
3. If the writer is dead, run `terraform force-unlock LOCK_ID` from that environment directory.
4. Do not delete the lock object by hand unless `force-unlock` cannot run and you have confirmed the writer has stopped.

## Restore a previous state version

1. List versions of the state key. Versioning is hardcoded in the S3 module.
2. Copy the chosen version over the current key, or download it and write it back with the same encryption settings. One operator holds the lock while you do this.
3. Run `terraform plan` and compare it with the last approved plan before any apply.
4. Record the version id in the change ticket.

Do not disable versioning to clean up a bad apply. Noncurrent versions are the recovery copy.

## Lost local bootstrap state

Bootstrap starts on local state, because the bucket cannot store its own state on the first apply. If that apply had succeeded and the local state file was then lost:

1. The bucket still exists.
2. Recreate the configuration's state with `terraform import` for the bucket and its attached resources, or restore the local state file from your own backup.
3. Migrate to the remote backend with `terraform init -migrate-state`. The bootstrap key is `bootstrap/terraform.tfstate`.

`*.tfstate` is gitignored. Do not commit state to fix this.

## Account or region loss

Workload resources are designed for `ap-south-1` only. Account-level recovery depends on AWS Organizations. This repository draws that organization and leaves `create_organization` false. No member account has been created.

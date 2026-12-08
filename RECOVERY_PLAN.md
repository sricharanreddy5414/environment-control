# Recovery plan

The operator steps for a review, and the same recovery design, are also written up in `RECOVERY_GUIDE.md`.

No state file has been written to AWS, so there is no backup to restore yet. This plan describes how the design recovers once a bootstrap has been approved and applied. The dashboard's recovery drill table is simulated and says the steps were not run.

## Targets

| Target | Design |
| --- | --- |
| RPO | The last successful state write. Versioning keeps prior copies of the state object. |
| RTO | Re-init the backend and apply the restored state. Not measured, because nothing has been deployed. |
| Lock | S3 object `<state-key>.tflock`, created by Terraform `use_lockfile` |

State keys:

- `env/dev/terraform.tfstate`
- `env/staging/terraform.tfstate`
- `env/prod/terraform.tfstate`
- `bootstrap/terraform.tfstate` after the optional migration

## What the bucket is designed to guarantee

The bootstrap uses the S3 module:

- Versioning `Enabled`
- All four Block Public Access settings
- Bucket owner enforced
- Default encryption AES256
- TLS-only bucket policy
- `force_destroy=false`
- Noncurrent versions expire after 90 days
- Incomplete multipart uploads abort after 7 days

The deploy role can read and write objects under its environment prefix and cannot delete the bucket. `prevent_destroy` is not set, because Terraform tests destroy their ephemeral resources and a hardcoded `prevent_destroy` fails that cleanup. Bucket deletion is blocked by IAM instead.

## Stuck lock

1. Confirm no apply is still running. Check the GitHub Actions run and the concurrency group `terraform-dev`, `terraform-staging`, or `terraform-prod`.
2. Read the lock id from `env/<environment>/terraform.tfstate.tflock`.
3. If the process is dead, run `terraform force-unlock LOCK_ID` from that environment directory.
4. Do not delete the lock object by hand unless `force-unlock` cannot run and you have confirmed the writer has stopped.

This procedure was not executed. There is no lock object.

## Restore a previous state version

1. List versions of the state key. Versioning has to be on, which the module hardcodes.
2. Copy the chosen version over the current key, or download it and push it back with the same encryption settings. Keep the lock held by a single operator while you do this.
3. Run `terraform plan` and compare it with the last approved plan before any apply.
4. Record the version id you restored in the change ticket.

Do not disable versioning to "clean up" a bad apply. Noncurrent versions are the recovery copy.

## Lost local bootstrap state

If bootstrap was applied and the local state file was lost before migration:

1. The bucket still exists if the apply succeeded.
2. Recreate the configuration's state with `terraform import` for the bucket and its attached resources, or restore the local state file from your own backup.
3. Then migrate to the remote backend.

`*.tfstate` is gitignored. Do not commit state to fix this. State can contain resource attributes you do not want in git.

## Region and account loss

Workload resources are in one region, `ap-south-1`. This design does not replicate the state bucket to another region. Cross-region replication would be a separate cost decision. Account-level recovery depends on AWS Organizations, which this repository only designs.

## Dashboard check

The public recovery page checks an allowlist of project documents and does not show their contents. A passing check means those documents are present and did not match the secret or local-path rules. It does not mean a bucket exists. The Terraform design assertions stay in `review_repository()`, which the dashboard does not call.

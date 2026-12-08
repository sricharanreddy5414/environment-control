# Security

This project is local-only. The controls below are in the code and in CI. They have not been deployed.

## Identity and secrets

- No AWS access keys are committed, and the workflows do not reference `AWS_ACCESS_KEY_ID` or `AWS_SECRET_ACCESS_KEY`.
- Deploy workflows request `id-token: write` and assume `vars.AWS_DEPLOY_ROLE_ARN` with GitHub OIDC.
- The OIDC subject is pinned to a GitHub environment, not to a long-lived branch wildcard.
- The break-glass external id is a sensitive variable with no committed value. `terraform.tfvars` for that stack is gitignored.
- `scripts/secret_scan.py` fails on access-key IDs, private keys, GitHub tokens, Slack tokens, and secret-key assignments. It prints the rule and location, not the matched value.
- Cost Explorer credentials, if an operator later approves a live query, are read from `UM_CE_ACCESS_KEY_ID` and `UM_CE_SECRET_ACCESS_KEY`. They are not logged. The dashboard has no control that lets a visitor turn live mode on.

## Data protection

- S3 public access block settings are hardcoded `true`. There is no variable to weaken them.
- Bucket owner enforced disables ACLs.
- A bucket policy denies `s3:*` when `aws:SecureTransport` is false. That deny uses `Principal = "*"` because a deny must match every caller. It is not a public allow.
- Versioning is always enabled.
- `force_destroy` defaults to false. Production composition rejects true.
- Production encryption must be `aws:kms`, with key rotation and a 30 day deletion window. The key policy grants the account root so the key cannot be orphaned, and it limits S3 and CloudWatch Logs with `aws:SourceAccount` or an encryption-context ARN.
- The SNS topic uses `alias/aws/sns`. Its policy allows the account root to administer it and allows only `budgets.amazonaws.com` and `cloudwatch.amazonaws.com` to publish, with `AWS:SourceAccount`.
- The default security group is managed with no rules. Public subnets do not map public IPs. The platform group has HTTPS egress and no ingress.

## Network and paid services

- NAT Gateways and Elastic IPs are count zero unless `enable_nat_gateway` is true. Production rejects that flag. OPA rejects a NAT gateway unless `NatApproval=approved`. The deploy role denies `ec2:CreateNatGateway` and `ec2:AllocateAddress` anyway.
- OPA rejects `aws_instance`, `aws_db_instance`, `aws_db_cluster`, and `aws_rds_cluster`.
- OPA rejects SSH, RDP, and common database ports from `0.0.0.0/0` or `::/0`, and it rejects all-protocol or all-port rules from the internet. Production also rejects any IPv4 world ingress.
- Flow logs default off so CloudWatch ingestion is not created by accident. REJECT-only logs exist behind `enable_flow_logs` for a later approved change.

## Least privilege exceptions

Some EC2, KMS, and IAM list actions cannot be bound to a resource ARN that exists before the resource is created. Those statements are limited by region where the API supports `aws:RequestedRegion`, and by name prefix for roles, log groups, topics, budgets, and the artifact bucket. State object access is limited to `env/<environment>/*`. The role can delete state objects, which Terraform needs for the lock file, and it cannot delete the state bucket. `iam:PassRole` is not granted because this platform creates no compute that needs a passed role.

## CI gates

Validation runs on pull request and push and does not contain `terraform apply`. Dev, staging, and production deploys are `workflow_dispatch` only, with separate concurrency groups. Production apply needs the approve job, the `production` environment, and the phrase `deploy-production`. Reviewer lists for GitHub environments are configured in GitHub after a repository exists. They are not something a workflow file can fully enforce by itself. `scripts/review_workflows.py` fails the build if those workflow rules drift.

## What this does not claim

No penetration test was run. No AWS Config, CloudTrail, or GuardDuty resources are defined, because those are account-level services that should be turned on only with approval. The first CloudTrail management trail is often free, and it is still out of scope until you ask for it.

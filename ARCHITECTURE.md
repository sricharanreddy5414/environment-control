# Architecture

The platform is three independent Terraform roots that share modules. The intended AWS layout is one management account and one account per environment. Those accounts are **not** created by this repository. The IDs below are placeholders so plans and tests have stable values. No VPC, bucket, role, or budget exists in AWS.

The design is published at https://github.com/sricharanreddy5414/environment-control. The operating picture is the simulated dashboard at https://environment-control-ibtrauzdevzgubeyc2qvys.streamlit.app. The diagram below is the target design, not a map of live accounts.

```mermaid
flowchart LR
  subgraph github [GitHub Actions]
    pr[Validation on pull request]
    devw[workflow_dispatch dev]
    stgw[workflow_dispatch staging]
    prdw[workflow_dispatch production]
  end
  opa[OPA policies]
  pr --> opa
  devw --> opa
  stgw --> opa
  prdw --> opa
  subgraph mgmt [Management account 111111111111]
    org[Organizations design]
    boot[State bucket bootstrap]
  end
  subgraph deva [Dev account 222222222222]
    dev[env/dev state key]
  end
  subgraph stga [Staging account 333333333333]
    stg[env/staging state key]
  end
  subgraph proda [Prod account 444444444444]
    prod[env/prod state key]
  end
  devw -->|OIDC| deva
  stgw -->|OIDC| stga
  prdw -->|OIDC| proda
  boot -. designed keys .-> dev
  boot -. designed keys .-> stg
  boot -. designed keys .-> prod
```

## Modules

| Module | What it creates when a future apply is approved |
| --- | --- |
| `tagging` | Project, Environment, Owner, CostCenter, ManagedBy, DataClassification |
| `networking` | VPC, two public and two private subnets, IGW, S3 gateway endpoint, closed default security group, HTTPS egress only |
| `s3` | Versioning, Block Public Access, BucketOwnerEnforced, TLS-only policy, AES256 or a rotating CMK |
| `iam` | GitHub OIDC provider, environment-scoped deploy role, optional MFA break-glass role |
| `monitoring` | Log group with a retention cap, SNS topic encrypted with `alias/aws/sns` |
| `budgets` | Monthly cost budget filtered on `user:Environment$<env>`, forecast at 80% and actual at 100% |

Networking leaves NAT and VPC flow logs off. Private subnets have no default route to the internet. The S3 gateway endpoint is free and is the path to S3. The deploy role has an explicit deny for `ec2:RunInstances`, `ec2:CreateNatGateway`, `ec2:AllocateAddress`, RDS, EKS, ElastiCache, Redshift, IAM users, and access keys.

## Environments

| | Dev | Staging | Prod |
| --- | --- | --- | --- |
| CIDR | 10.10.0.0/16 | 10.20.0.0/16 | 10.30.0.0/16 |
| State key | `env/dev/terraform.tfstate` | `env/staging/terraform.tfstate` | `env/prod/terraform.tfstate` |
| Encryption | AES256 | AES256 | aws:kms |
| Log retention | 7 days | 14 days | 30 days |
| Budget ceiling | $25 | $75 | $200 |
| GitHub environment | development | staging | production |
| Classification | internal | internal | confidential |

Region for workload resources is `ap-south-1`. Cost Explorer, if enabled later, is called in `us-east-1` because that is where the API lives. The SCP template allows `ap-south-1` and `us-east-1` and denies other regions for regional services.

## Remote state

Each environment backend sets `encrypt = true` and `use_lockfile = true`. The bucket name is supplied at `terraform init` with `-backend-config` so a missing bucket cannot be implied. Locking uses Terraform's S3 lock file (`<key>.tflock`), not DynamoDB. Bootstrap starts on local state, because the bucket cannot store its own state on the first apply. `backend.tf.example` shows the later migration to `bootstrap/terraform.tfstate`.

## Identity

GitHub Actions assumes a role with `sts:AssumeRoleWithWebIdentity`. The trust policy requires audience `sts.amazonaws.com` and subject `repo:<org>/<repo>:environment:<github-environment>`. The committed org is `REPLACE_GITHUB_ORG`. The break-glass role is a separate stack. Its trust requires MFA and an external id, and the principal must be an IAM role ARN. The read policy denies `s3:GetObject`, `kms:Decrypt`, and secret reads.

## Policy gate

`policies/main.rego` unions denials from public S3, encryption, tags, security groups, and production. `scripts/opa_check_plan.py` runs `opa eval` on a Terraform plan JSON document. Fixtures live in `testdata/plans` so OPA does not load them as policy data.

## Control plane

The Streamlit app reads the Terraform files for the recovery checks and uses `src/um_platform` for simulated cost, promotion gates, and an optional Cost Explorer client. Live Cost Explorer is not called unless `UM_COST_EXPLORER=live`.

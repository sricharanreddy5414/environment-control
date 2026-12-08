mock_provider "aws" {}

variables {
  name_prefix          = "unified-mentor-iac-dev"
  account_id           = "222222222222"
  aws_region           = "ap-south-1"
  project              = "unified-mentor-iac"
  environment          = "dev"
  github_org           = "REPLACE_GITHUB_ORG"
  github_repo          = "multi-env-iac"
  github_environment   = "development"
  state_bucket_name    = "um-iac-tfstate-dev-example"
  state_key_prefix     = "env/dev"
  artifact_bucket_name = "unified-mentor-iac-dev-artifacts-example"
  tags = {
    Project            = "unified-mentor-iac"
    Environment        = "dev"
    Owner              = "platform-team"
    CostCenter         = "CC-UM-DEV"
    ManagedBy          = "terraform"
    DataClassification = "internal"
  }
}

run "execution_role_denies_nat_compute_and_long_lived_keys" {
  command = plan

  assert {
    condition     = length(aws_iam_role.break_glass) == 0
    error_message = "The break-glass role must not be created unless requested."
  }

  assert {
    condition = (
      strcontains(aws_iam_role_policy.github_terraform[0].policy, "DenyUnapprovedPaidServicesAndLongLivedCredentials") &&
      strcontains(aws_iam_role_policy.github_terraform[0].policy, "ec2:CreateNatGateway") &&
      strcontains(aws_iam_role_policy.github_terraform[0].policy, "ec2:RunInstances") &&
      strcontains(aws_iam_role_policy.github_terraform[0].policy, "iam:CreateAccessKey") &&
      strcontains(aws_iam_role_policy.github_terraform[0].policy, "rds:*")
    )
    error_message = "The execution policy must deny NAT, EC2 instances, RDS, and access keys."
  }

  assert {
    condition = (
      strcontains(aws_iam_role_policy.github_terraform[0].policy, "arn:aws:s3:::um-iac-tfstate-dev-example/env/dev/*") &&
      strcontains(aws_iam_role_policy.github_terraform[0].policy, "s3:DeleteObject") &&
      strcontains(aws_iam_role_policy.github_terraform[0].policy, "arn:aws:s3:::unified-mentor-iac-dev-artifacts-example")
    )
    error_message = "State writes must be limited to the environment prefix, and artifact permissions must name that bucket."
  }
}

run "oidc_trust_is_pinned_to_the_github_environment" {
  command = apply

  assert {
    condition = (
      strcontains(aws_iam_role.github_terraform[0].assume_role_policy, "repo:REPLACE_GITHUB_ORG/multi-env-iac:environment:development") &&
      strcontains(aws_iam_role.github_terraform[0].assume_role_policy, "token.actions.githubusercontent.com:aud") &&
      strcontains(aws_iam_role.github_terraform[0].assume_role_policy, "sts.amazonaws.com")
    )
    error_message = "GitHub OIDC trust must pin the audience and the environment subject."
  }
}

run "break_glass_requires_mfa_and_external_id" {
  command = apply

  variables {
    create_github_role         = false
    create_oidc_provider       = false
    create_break_glass_role    = true
    break_glass_principal_arns = ["arn:aws:iam::111111111111:role/um-management-auditor"]
    break_glass_external_id    = "test-external-id-not-secret"
  }

  assert {
    condition = (
      strcontains(aws_iam_role.break_glass[0].assume_role_policy, "aws:MultiFactorAuthPresent") &&
      strcontains(aws_iam_role.break_glass[0].assume_role_policy, "sts:ExternalId") &&
      strcontains(aws_iam_role.break_glass[0].assume_role_policy, "arn:aws:iam::111111111111:role/um-management-auditor") &&
      strcontains(aws_iam_role_policy.break_glass[0].policy, "DenyDataAndSecretReads")
    )
    error_message = "Break-glass trust must require MFA and an external id, and the policy must deny data reads."
  }
}

run "break_glass_rejects_a_short_external_id" {
  command = plan

  variables {
    create_break_glass_role    = true
    break_glass_principal_arns = ["arn:aws:iam::111111111111:role/um-management-auditor"]
    break_glass_external_id    = "too-short"
  }

  expect_failures = [aws_iam_role.break_glass]
}

run "rejects_account_root_as_break_glass_principal" {
  command = plan

  variables {
    break_glass_principal_arns = ["arn:aws:iam::111111111111:root"]
  }

  expect_failures = [var.break_glass_principal_arns]
}

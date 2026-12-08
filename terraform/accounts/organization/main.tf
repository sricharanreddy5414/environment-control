resource "terraform_data" "approval_guard" {
  input = var.create_organization

  lifecycle {
    precondition {
      condition = !var.create_organization || (
        !strcontains(var.dev_account_email, "@example.com") &&
        !strcontains(var.staging_account_email, "@example.com") &&
        !strcontains(var.prod_account_email, "@example.com")
      )
      error_message = "Refusing to create AWS accounts with example.com addresses. Set create_organization only after explicit approval and real email addresses."
    }
  }
}

resource "aws_organizations_organization" "this" {
  count = var.create_organization ? 1 : 0

  feature_set                   = "ALL"
  enabled_policy_types          = ["SERVICE_CONTROL_POLICY", "TAG_POLICY"]
  aws_service_access_principals = ["cloudtrail.amazonaws.com"]
}

resource "aws_organizations_organizational_unit" "workloads" {
  count = var.create_organization ? 1 : 0

  name      = "workloads"
  parent_id = aws_organizations_organization.this[0].roots[0].id
}

resource "aws_organizations_account" "dev" {
  count = var.create_organization ? 1 : 0

  name      = "um-development"
  email     = var.dev_account_email
  parent_id = aws_organizations_organizational_unit.workloads[0].id
  tags = {
    Project     = "unified-mentor-iac"
    Environment = "dev"
    ManagedBy   = "terraform"
  }
}

resource "aws_organizations_account" "staging" {
  count = var.create_organization ? 1 : 0

  name      = "um-staging"
  email     = var.staging_account_email
  parent_id = aws_organizations_organizational_unit.workloads[0].id
  tags = {
    Project     = "unified-mentor-iac"
    Environment = "staging"
    ManagedBy   = "terraform"
  }
}

resource "aws_organizations_account" "prod" {
  count = var.create_organization ? 1 : 0

  name      = "um-production"
  email     = var.prod_account_email
  parent_id = aws_organizations_organizational_unit.workloads[0].id
  tags = {
    Project     = "unified-mentor-iac"
    Environment = "prod"
    ManagedBy   = "terraform"
  }
}

resource "aws_organizations_policy" "scp" {
  for_each = var.create_organization ? toset(fileset("${path.module}/../scps", "*.json")) : toset([])

  name    = trimsuffix(each.value, ".json")
  content = file("${path.module}/../scps/${each.value}")
  type    = "SERVICE_CONTROL_POLICY"
}

resource "aws_organizations_policy_attachment" "scp" {
  for_each = aws_organizations_policy.scp

  policy_id = each.value.id
  target_id = aws_organizations_organizational_unit.workloads[0].id
}

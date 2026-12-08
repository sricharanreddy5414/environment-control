locals {
  name_prefix          = "${var.project}-${var.environment}"
  artifact_bucket_name = "${var.project}-${var.environment}-artifacts-${var.name_suffix}"
}

resource "terraform_data" "apply_acknowledgement" {
  input = var.confirm_apply

  lifecycle {
    precondition {
      condition     = var.confirm_apply
      error_message = "Set confirm_apply=true only when an approved workflow or an operator has accepted this change. This repository does not apply automatically."
    }
  }
}

resource "terraform_data" "prod_guard" {
  input = var.environment

  lifecycle {
    precondition {
      condition = var.environment != "prod" || (
        var.sse_algorithm == "aws:kms" &&
        var.enable_nat_gateway == false &&
        var.enable_flow_logs == false &&
        var.force_destroy_artifacts == false &&
        contains(["confidential", "restricted"], var.data_classification)
      )
      error_message = "Production requires aws:kms, NAT off, flow logs off, force_destroy off, and a confidential or restricted classification."
    }
  }
}

module "tags" {
  source = "../../modules/tagging"

  environment         = var.environment
  project             = var.project
  owner               = var.owner
  cost_center         = var.cost_center
  data_classification = var.data_classification
}

module "network" {
  source = "../../modules/networking"

  name_prefix                = local.name_prefix
  environment                = var.environment
  aws_region                 = var.aws_region
  vpc_cidr                   = var.vpc_cidr
  availability_zones         = var.availability_zones
  enable_nat_gateway         = var.enable_nat_gateway
  enable_flow_logs           = var.enable_flow_logs
  enable_s3_gateway_endpoint = true
  tags                       = module.tags.tags
}

module "artifacts" {
  source = "../../modules/s3"

  bucket_name   = local.artifact_bucket_name
  account_id    = var.account_id
  aws_region    = var.aws_region
  force_destroy = var.force_destroy_artifacts
  sse_algorithm = var.sse_algorithm
  tags          = module.tags.tags
}

module "iam" {
  source = "../../modules/iam"

  name_prefix          = local.name_prefix
  account_id           = var.account_id
  aws_region           = var.aws_region
  project              = var.project
  environment          = var.environment
  github_org           = var.github_org
  github_repo          = var.github_repo
  github_environment   = var.github_environment
  state_bucket_name    = var.state_bucket_name
  state_key_prefix     = "env/${var.environment}"
  artifact_bucket_name = local.artifact_bucket_name
  tags                 = module.tags.tags
}

module "monitoring" {
  source = "../../modules/monitoring"

  name_prefix        = local.name_prefix
  environment        = var.environment
  account_id         = var.account_id
  log_retention_days = var.log_retention_days
  log_kms_key_arn    = module.artifacts.kms_key_arn
  tags               = module.tags.tags
}

module "budget" {
  source = "../../modules/budgets"

  name_prefix         = local.name_prefix
  environment         = var.environment
  monthly_limit_usd   = var.monthly_budget_usd
  notification_emails = var.budget_notification_emails
  tags                = module.tags.tags
}

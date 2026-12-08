module "tags" {
  source = "../../modules/tagging"

  environment = "dev"
  cost_center = "CC-UM-DEV"
  extra_tags = {
    Purpose = "break-glass"
  }
}

module "break_glass" {
  source = "../../modules/iam"

  name_prefix                = "unified-mentor-iac-dev"
  account_id                 = var.account_id
  aws_region                 = var.aws_region
  project                    = "unified-mentor-iac"
  environment                = "dev"
  state_bucket_name          = "um-iac-tfstate-dev-example"
  state_key_prefix           = "env/dev"
  artifact_bucket_name       = "unified-mentor-iac-dev-artifacts-example"
  create_github_role         = false
  create_oidc_provider       = false
  create_break_glass_role    = true
  break_glass_principal_arns = var.break_glass_principal_arns
  break_glass_external_id    = var.break_glass_external_id
  tags                       = module.tags.tags
}

resource "terraform_data" "bootstrap_acknowledgement" {
  input = var.confirm_bootstrap

  lifecycle {
    precondition {
      condition     = var.confirm_bootstrap
      error_message = "Bootstrap is manual. Set confirm_bootstrap=true only after explicit approval to create the state bucket."
    }
  }
}

module "tags" {
  source = "../modules/tagging"

  environment = "management"
  cost_center = var.cost_center
  extra_tags = {
    Purpose = "terraform-state"
  }
}

module "state" {
  source = "../modules/s3"

  bucket_name   = var.state_bucket_name
  account_id    = var.account_id
  aws_region    = var.aws_region
  force_destroy = false
  sse_algorithm = "AES256"

  tags = module.tags.tags
}

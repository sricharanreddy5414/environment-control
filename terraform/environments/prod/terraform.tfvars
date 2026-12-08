# Placeholder account id. No AWS account is created or targeted by local validation.
environment                = "prod"
account_id                 = "444444444444"
name_suffix                = "example"
vpc_cidr                   = "10.30.0.0/16"
availability_zones         = ["ap-south-1a", "ap-south-1b"]
enable_nat_gateway         = false
enable_flow_logs           = false
force_destroy_artifacts    = false
sse_algorithm              = "aws:kms"
log_retention_days         = 30
monthly_budget_usd         = 200
budget_notification_emails = ["platform-alerts@example.com"]
cost_center                = "CC-UM-PRD"
data_classification        = "confidential"
github_org                 = "REPLACE_GITHUB_ORG"
github_environment         = "production"
state_bucket_name          = "um-iac-tfstate-prod-example"

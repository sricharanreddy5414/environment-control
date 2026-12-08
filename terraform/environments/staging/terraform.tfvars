# Placeholder account id. No AWS account is created or targeted by local validation.
environment                = "staging"
account_id                 = "333333333333"
name_suffix                = "example"
vpc_cidr                   = "10.20.0.0/16"
availability_zones         = ["ap-south-1a", "ap-south-1b"]
enable_nat_gateway         = false
enable_flow_logs           = false
force_destroy_artifacts    = false
sse_algorithm              = "AES256"
log_retention_days         = 14
monthly_budget_usd         = 75
budget_notification_emails = ["platform-alerts@example.com"]
cost_center                = "CC-UM-STG"
data_classification        = "internal"
github_org                 = "REPLACE_GITHUB_ORG"
github_environment         = "staging"
state_bucket_name          = "um-iac-tfstate-staging-example"

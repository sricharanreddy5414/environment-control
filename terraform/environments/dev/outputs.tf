output "environment" {
  description = "Environment name."
  value       = var.environment
}

output "vpc_cidr" {
  description = "VPC CIDR."
  value       = module.network.vpc_cidr
}

output "nat_gateway_count" {
  description = "NAT Gateways in this environment. The committed configuration keeps this at zero."
  value       = module.network.nat_gateway_count
}

output "artifact_bucket_name" {
  description = "Artifact bucket name."
  value       = module.artifacts.bucket_name
}

output "sse_algorithm" {
  description = "Artifact bucket encryption algorithm."
  value       = module.artifacts.sse_algorithm
}

output "force_destroy" {
  description = "Whether artifact objects would be deleted with the bucket."
  value       = module.artifacts.force_destroy
}

output "state_key" {
  description = "Remote state object key for this environment."
  value       = "env/${var.environment}/terraform.tfstate"
}

output "github_subject" {
  description = "GitHub OIDC subject trusted by the deploy role."
  value       = module.iam.github_subject
}

output "monthly_budget_usd" {
  description = "Monthly budget ceiling."
  value       = module.budget.monthly_limit_usd
}

output "log_retention_days" {
  description = "Platform log retention."
  value       = module.monitoring.log_retention_days
}

output "tags" {
  description = "Mandatory tags applied to this environment."
  value       = module.tags.tags
}

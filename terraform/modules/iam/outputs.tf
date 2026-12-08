output "github_role_arn" {
  description = "ARN of the GitHub Actions Terraform role, or null when it is not created."
  value       = try(aws_iam_role.github_terraform[0].arn, null)
}

output "github_role_name" {
  description = "Name of the GitHub Actions Terraform role, or null when it is not created."
  value       = try(aws_iam_role.github_terraform[0].name, null)
}

output "github_subject" {
  description = "OIDC subject the deploy role trusts."
  value       = local.github_subject
}

output "oidc_provider_arn" {
  description = "GitHub OIDC provider ARN when this module creates it."
  value       = try(aws_iam_openid_connect_provider.github[0].arn, null)
}

output "break_glass_role_arn" {
  description = "Break-glass role ARN, or null when the role is not created."
  value       = try(aws_iam_role.break_glass[0].arn, null)
}

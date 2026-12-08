output "break_glass_role_arn" {
  description = "Role a management-account auditor assumes with MFA and an external id."
  value       = module.break_glass.break_glass_role_arn
}

output "github_role_arn" {
  description = "Always null in this stack. Deploy roles live in the environment stacks."
  value       = module.break_glass.github_role_arn
}

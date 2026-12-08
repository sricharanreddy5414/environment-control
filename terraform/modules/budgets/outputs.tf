output "budget_name" {
  description = "Monthly budget name."
  value       = aws_budgets_budget.monthly.name
}

output "monthly_limit_usd" {
  description = "Configured monthly ceiling."
  value       = var.monthly_limit_usd
}

output "cost_filter" {
  description = "Tag filter that attributes spend to this environment."
  value       = format("user:%s$%s", var.environment_tag_key, var.environment)
}

mock_provider "aws" {}

variables {
  name_prefix         = "unified-mentor-iac-dev"
  environment         = "dev"
  monthly_limit_usd   = 25
  notification_emails = ["platform-alerts@example.com"]
  tags = {
    Project            = "unified-mentor-iac"
    Environment        = "dev"
    Owner              = "platform-team"
    CostCenter         = "CC-UM-DEV"
    ManagedBy          = "terraform"
    DataClassification = "internal"
  }
}

run "monthly_budget_filters_on_the_environment_tag" {
  command = plan

  assert {
    condition = (
      aws_budgets_budget.monthly.limit_amount == "25.00" &&
      aws_budgets_budget.monthly.time_unit == "MONTHLY" &&
      length([
        for filter in aws_budgets_budget.monthly.cost_filter : filter
        if contains(tolist(filter.values), "user:Environment$dev")
      ]) == 1 &&
      length([
        for note in aws_budgets_budget.monthly.notification : note
        if note.notification_type == "FORECASTED"
      ]) == 1 &&
      length([
        for note in aws_budgets_budget.monthly.notification : note
        if note.notification_type == "ACTUAL"
      ]) == 1
    )
    error_message = "The monthly budget must filter on the Environment tag and notify at forecast and actual thresholds."
  }
}

run "rejects_a_ceiling_above_the_platform_cap" {
  command = plan

  variables {
    monthly_limit_usd = 5000
  }

  expect_failures = [var.monthly_limit_usd]
}

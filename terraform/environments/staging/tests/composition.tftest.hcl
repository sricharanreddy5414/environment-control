mock_provider "aws" {}

run "staging_matches_its_isolation_boundary" {
  command = plan

  variables {
    confirm_apply = true
  }

  assert {
    condition = (
      output.nat_gateway_count == 0 &&
      output.vpc_cidr == "10.20.0.0/16" &&
      output.state_key == "env/staging/terraform.tfstate" &&
      output.monthly_budget_usd == 75 &&
      output.log_retention_days == 14 &&
      output.github_subject == "repo:REPLACE_GITHUB_ORG/multi-env-iac:environment:staging"
    )
    error_message = "Staging composition does not match its environment configuration."
  }
}

run "refuses_to_plan_without_acknowledgement" {
  command = plan

  expect_failures = [terraform_data.apply_acknowledgement]
}

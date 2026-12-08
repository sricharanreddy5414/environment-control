mock_provider "aws" {}

run "production_requires_kms_and_refuses_nat" {
  command = plan

  variables {
    confirm_apply = true
  }

  assert {
    condition = (
      output.nat_gateway_count == 0 &&
      output.sse_algorithm == "aws:kms" &&
      output.force_destroy == false &&
      output.vpc_cidr == "10.30.0.0/16" &&
      output.state_key == "env/prod/terraform.tfstate" &&
      output.monthly_budget_usd == 200 &&
      output.tags["DataClassification"] == "confidential" &&
      output.github_subject == "repo:REPLACE_GITHUB_ORG/multi-env-iac:environment:production"
    )
    error_message = "Production composition does not match the production security guard."
  }
}

run "production_rejects_nat_even_when_apply_is_acknowledged" {
  command = plan

  variables {
    confirm_apply      = true
    enable_nat_gateway = true
  }

  expect_failures = [terraform_data.prod_guard]
}

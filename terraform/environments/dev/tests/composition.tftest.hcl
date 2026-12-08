mock_provider "aws" {}

run "dev_stays_small_and_private" {
  command = plan

  variables {
    confirm_apply = true
  }

  assert {
    condition = (
      output.nat_gateway_count == 0 &&
      output.sse_algorithm == "AES256" &&
      output.force_destroy == false &&
      output.state_key == "env/dev/terraform.tfstate" &&
      output.artifact_bucket_name == "unified-mentor-iac-dev-artifacts-example" &&
      output.monthly_budget_usd == 25 &&
      output.github_subject == "repo:REPLACE_GITHUB_ORG/multi-env-iac:environment:development"
    )
    error_message = "Dev composition does not match the secure defaults."
  }
}

run "refuses_to_plan_without_acknowledgement" {
  command = plan

  expect_failures = [terraform_data.apply_acknowledgement]
}

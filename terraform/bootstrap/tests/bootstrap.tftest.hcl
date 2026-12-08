mock_provider "aws" {}

variables {
  confirm_bootstrap = true
  account_id        = "111111111111"
  state_bucket_name = "um-iac-tfstate-mgmt-example"
}

run "state_bucket_is_private_versioned_and_not_destroyed" {
  command = plan

  assert {
    condition = (
      output.public_access_blocked &&
      output.versioning_status == "Enabled" &&
      module.state.force_destroy == false &&
      output.environment_state_keys.dev == "env/dev/terraform.tfstate" &&
      output.environment_state_keys.prod == "env/prod/terraform.tfstate"
    )
    error_message = "The state bucket must block public access, enable versioning, and keep a distinct key per environment."
  }
}

run "refuses_to_plan_without_acknowledgement" {
  command = plan

  variables {
    confirm_bootstrap = false
  }

  expect_failures = [terraform_data.bootstrap_acknowledgement]
}

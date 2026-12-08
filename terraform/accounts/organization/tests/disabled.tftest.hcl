mock_provider "aws" {}

run "does_not_create_accounts_by_default" {
  command = plan

  assert {
    condition     = output.accounts_created == 0 && length(aws_organizations_organization.this) == 0
    error_message = "The organization stack must not create accounts unless create_organization is explicitly true."
  }
}

run "refuses_example_emails_when_creation_is_requested" {
  command = plan

  variables {
    create_organization = true
  }

  expect_failures = [terraform_data.approval_guard]
}

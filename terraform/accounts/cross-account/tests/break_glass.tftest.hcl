mock_provider "aws" {}

run "break_glass_stack_does_not_create_a_github_role" {
  command = apply

  variables {
    break_glass_principal_arns = ["arn:aws:iam::111111111111:role/um-management-auditor"]
    break_glass_external_id    = "test-external-id-not-secret"
  }

  assert {
    condition     = output.github_role_arn == null && output.break_glass_role_arn != null
    error_message = "The cross-account stack must create only the break-glass role."
  }
}

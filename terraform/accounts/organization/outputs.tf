output "accounts_created" {
  description = "Number of member accounts this configuration would create. Zero unless create_organization is true."
  value       = length(aws_organizations_account.dev) + length(aws_organizations_account.staging) + length(aws_organizations_account.prod)
}

output "designed_accounts" {
  description = "Account design. These ids are placeholders, not provisioned accounts."
  value = {
    management = "111111111111"
    dev        = "222222222222"
    staging    = "333333333333"
    prod       = "444444444444"
  }
}

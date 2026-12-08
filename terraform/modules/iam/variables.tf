variable "name_prefix" {
  description = "Prefix for IAM role names. Roles are created under this prefix so the execution policy can be scoped."
  type        = string
}

variable "account_id" {
  description = "Account where the roles are created."
  type        = string

  validation {
    condition     = can(regex("^[0-9]{12}$", var.account_id))
    error_message = "account_id must be 12 digits."
  }
}

variable "aws_region" {
  description = "Region condition applied to regional permissions."
  type        = string
}

variable "project" {
  description = "Project tag value recorded on roles."
  type        = string
}

variable "environment" {
  description = "Environment name recorded on roles."
  type        = string
}

variable "github_org" {
  description = "GitHub organization or user that is allowed to assume the deploy role."
  type        = string
  default     = "REPLACE_GITHUB_ORG"
}

variable "github_repo" {
  description = "GitHub repository that is allowed to assume the deploy role."
  type        = string
  default     = "multi-env-iac"
}

variable "github_environment" {
  description = "GitHub Actions environment claim required in the OIDC subject. Use development, staging, or production."
  type        = string
  default     = "development"
}

variable "state_bucket_name" {
  description = "Remote state bucket. The execution role can read and write state objects but cannot delete the bucket."
  type        = string
}

variable "state_key_prefix" {
  description = "Prefix inside the state bucket for this environment, for example env/dev."
  type        = string
}

variable "artifact_bucket_name" {
  description = "Workload artifact bucket this role is allowed to configure."
  type        = string
}

variable "create_github_role" {
  description = "Create the GitHub Actions Terraform role and its inline policy."
  type        = bool
  default     = true
}

variable "create_oidc_provider" {
  description = "Create the GitHub OIDC provider. Set false when the account already has one."
  type        = bool
  default     = true
}

variable "oidc_provider_arn" {
  description = "Existing GitHub OIDC provider ARN, required when create_oidc_provider is false and the GitHub role is created."
  type        = string
  default     = null
}

variable "github_oidc_thumbprints" {
  description = "Thumbprints required by the IAM API. AWS does not use these to validate GitHub tokens. Verify them before any approved apply."
  type        = list(string)
  default = [
    "6938fd4d98bab03faadb97b34396831e3780aea1",
    "1c58a3a8518e8759bf075b76b750d4f2df264fcd",
  ]
}

variable "create_break_glass_role" {
  description = "Create a read-only break-glass role. Default is false. Never commit the external id."
  type        = bool
  default     = false
}

variable "break_glass_principal_arns" {
  description = "IAM role ARNs allowed to assume the break-glass role. Account roots and users are rejected."
  type        = list(string)
  default     = []

  validation {
    condition = alltrue([
      for arn in var.break_glass_principal_arns :
      can(regex("^arn:aws:iam::[0-9]{12}:role/[A-Za-z0-9+=,._@/-]+$", arn))
    ])
    error_message = "Break-glass principals must be IAM role ARNs, not account roots or IAM users."
  }
}

variable "break_glass_external_id" {
  description = "External id required by the break-glass trust policy. Do not commit a real value."
  type        = string
  default     = null
  sensitive   = true
}

variable "tags" {
  description = "Mandatory tags from the tagging module."
  type        = map(string)
}

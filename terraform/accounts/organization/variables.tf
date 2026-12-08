variable "create_organization" {
  description = "Must stay false until the account owner explicitly approves AWS Organizations changes. CI never sets this."
  type        = bool
  default     = false
}

variable "aws_region" {
  description = "Region for the provider. Organizations itself is a global service."
  type        = string
  default     = "ap-south-1"
}

variable "dev_account_email" {
  description = "Unique email for the development account. example.com is refused when create_organization is true."
  type        = string
  default     = "um-dev@example.com"
}

variable "staging_account_email" {
  description = "Unique email for the staging account."
  type        = string
  default     = "um-staging@example.com"
}

variable "prod_account_email" {
  description = "Unique email for the production account."
  type        = string
  default     = "um-prod@example.com"
}

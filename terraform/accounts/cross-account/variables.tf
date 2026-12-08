variable "aws_region" {
  type    = string
  default = "ap-south-1"
}

variable "account_id" {
  description = "Account that hosts the break-glass role. Placeholder until an account exists."
  type        = string
  default     = "222222222222"
}

variable "break_glass_principal_arns" {
  description = "Management-account auditor role allowed to assume this role."
  type        = list(string)
}

variable "break_glass_external_id" {
  description = "Confidential external id. Supply it at plan time. Do not commit it."
  type        = string
  sensitive   = true
}

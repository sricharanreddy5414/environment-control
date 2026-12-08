variable "name_prefix" {
  description = "Prefix for the SNS topic name."
  type        = string
}

variable "environment" {
  description = "Environment segment of the log group name."
  type        = string
}

variable "account_id" {
  description = "Account allowed to administer the SNS topic and publish from AWS services."
  type        = string

  validation {
    condition     = can(regex("^[0-9]{12}$", var.account_id))
    error_message = "account_id must be 12 digits."
  }
}

variable "log_retention_days" {
  description = "CloudWatch Logs retention. Short retention is the cost default."
  type        = number

  validation {
    condition = contains([
      1, 3, 5, 7, 14, 30, 60, 90, 120, 150, 180, 365
    ], var.log_retention_days)
    error_message = "log_retention_days must be a CloudWatch retention value of 365 days or less."
  }
}

variable "log_kms_key_arn" {
  description = "Optional customer managed key for the log group. Null keeps the CloudWatch service key."
  type        = string
  default     = null
}

variable "tags" {
  description = "Mandatory tags from the tagging module."
  type        = map(string)
}

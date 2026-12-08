variable "name_prefix" {
  description = "Prefix for the budget name."
  type        = string
}

variable "environment" {
  description = "Environment tag value used as the budget cost filter."
  type        = string

  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "environment must be dev, staging, or prod."
  }
}

variable "monthly_limit_usd" {
  description = "Monthly cost ceiling in USD. This is a governance threshold, not a forecast."
  type        = number

  validation {
    condition     = var.monthly_limit_usd > 0 && var.monthly_limit_usd <= 500
    error_message = "monthly_limit_usd must be greater than 0 and no more than 500. Raising the ceiling is a change-management decision."
  }
}

variable "forecast_threshold_percent" {
  description = "Forecasted-spend notification threshold."
  type        = number
  default     = 80

  validation {
    condition     = var.forecast_threshold_percent > 0 && var.forecast_threshold_percent < 100
    error_message = "forecast_threshold_percent must be between 0 and 100."
  }
}

variable "actual_threshold_percent" {
  description = "Actual-spend notification threshold."
  type        = number
  default     = 100

  validation {
    condition     = var.actual_threshold_percent >= 100 && var.actual_threshold_percent <= 150
    error_message = "actual_threshold_percent must be between 100 and 150."
  }
}

variable "notification_emails" {
  description = "Mailbox that would receive budget notifications after an approved apply. Use a real mailbox only then."
  type        = list(string)

  validation {
    condition = length(var.notification_emails) > 0 && alltrue([
      for email in var.notification_emails : can(regex("^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$", email))
    ])
    error_message = "Provide at least one email address."
  }
}

variable "environment_tag_key" {
  description = "Tag key the budget filters on. Must match the tagging module."
  type        = string
  default     = "Environment"
}

variable "tags" {
  description = "Mandatory tags from the tagging module."
  type        = map(string)
}

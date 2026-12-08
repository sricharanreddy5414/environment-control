variable "environment" {
  description = "Workload environment, or management for the organization account bootstrap."
  type        = string

  validation {
    condition     = contains(["management", "dev", "staging", "prod"], var.environment)
    error_message = "environment must be management, dev, staging, or prod."
  }
}

variable "project" {
  description = "Value of the Project tag."
  type        = string
  default     = "unified-mentor-iac"

  validation {
    condition     = can(regex("^[a-z0-9-]+$", var.project))
    error_message = "project must contain only lowercase letters, digits, and hyphens."
  }
}

variable "owner" {
  description = "Team accountable for the resources."
  type        = string
  default     = "platform-team"
}

variable "cost_center" {
  description = "Cost allocation code used by budgets and Cost Explorer."
  type        = string

  validation {
    condition     = length(trimspace(var.cost_center)) > 0
    error_message = "cost_center must not be empty."
  }
}

variable "managed_by" {
  description = "Tool that manages the resource."
  type        = string
  default     = "terraform"
}

variable "data_classification" {
  description = "Data classification label."
  type        = string
  default     = "internal"

  validation {
    condition     = contains(["public", "internal", "confidential", "restricted"], var.data_classification)
    error_message = "data_classification must be public, internal, confidential, or restricted."
  }
}

variable "extra_tags" {
  description = "Additional tags. Mandatory keys cannot be overridden."
  type        = map(string)
  default     = {}

  validation {
    condition = length(setintersection(toset(keys(var.extra_tags)), toset([
      "Project",
      "Environment",
      "Owner",
      "CostCenter",
      "ManagedBy",
      "DataClassification",
    ]))) == 0
    error_message = "extra_tags cannot override mandatory tag keys."
  }
}

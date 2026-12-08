variable "confirm_apply" {
  description = "Safety switch. A plan is refused until an approved workflow or an operator sets this true. Validation does not require it."
  type        = bool
  default     = false
}

variable "project" {
  description = "Project slug used in names and tags."
  type        = string
  default     = "unified-mentor-iac"
}

variable "environment" {
  description = "Workload environment."
  type        = string

  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "environment must be dev, staging, or prod."
  }
}

variable "aws_region" {
  description = "Workload region."
  type        = string
  default     = "ap-south-1"
}

variable "account_id" {
  description = "Target account id. Committed values are placeholders until accounts are approved."
  type        = string

  validation {
    condition     = can(regex("^[0-9]{12}$", var.account_id))
    error_message = "account_id must be 12 digits."
  }
}

variable "name_suffix" {
  description = "Suffix that makes bucket names unique. Replace example before any approved apply."
  type        = string

  validation {
    condition     = can(regex("^[a-z0-9-]{3,20}$", var.name_suffix))
    error_message = "name_suffix must be 3-20 lowercase characters, digits, or hyphens."
  }
}

variable "vpc_cidr" {
  description = "VPC CIDR for this environment."
  type        = string
}

variable "availability_zones" {
  description = "Availability zones for the public and private subnets."
  type        = list(string)
}

variable "enable_nat_gateway" {
  description = "Must stay false unless a change request approves NAT Gateway spend."
  type        = bool
  default     = false
}

variable "enable_flow_logs" {
  description = "Must stay false unless a change request approves CloudWatch ingestion."
  type        = bool
  default     = false
}

variable "force_destroy_artifacts" {
  description = "Must stay false so a destroy cannot silently delete bucket objects."
  type        = bool
  default     = false
}

variable "sse_algorithm" {
  description = "AES256 for dev and staging. aws:kms for production."
  type        = string
  default     = "AES256"

  validation {
    condition     = contains(["AES256", "aws:kms"], var.sse_algorithm)
    error_message = "sse_algorithm must be AES256 or aws:kms."
  }
}

variable "log_retention_days" {
  description = "Platform log retention."
  type        = number
  default     = 14

  validation {
    condition     = contains([1, 3, 5, 7, 14, 30, 60, 90, 120, 150, 180, 365], var.log_retention_days)
    error_message = "log_retention_days must be a CloudWatch retention value of 365 days or less."
  }
}

variable "monthly_budget_usd" {
  description = "Monthly budget ceiling in USD."
  type        = number
}

variable "budget_notification_emails" {
  description = "Placeholder mailbox until a real notification address is approved."
  type        = list(string)
}

variable "cost_center" {
  description = "Cost center tag."
  type        = string
}

variable "owner" {
  description = "Owner tag."
  type        = string
  default     = "platform-team"
}

variable "data_classification" {
  description = "Data classification tag."
  type        = string
  default     = "internal"

  validation {
    condition     = contains(["public", "internal", "confidential", "restricted"], var.data_classification)
    error_message = "data_classification must be public, internal, confidential, or restricted."
  }
}

variable "github_org" {
  description = "GitHub org allowed to assume the deploy role. Replace the placeholder before any approved apply."
  type        = string
}

variable "github_repo" {
  description = "GitHub repository allowed to assume the deploy role."
  type        = string
  default     = "multi-env-iac"
}

variable "github_environment" {
  description = "GitHub Actions environment name embedded in the OIDC subject."
  type        = string

  validation {
    condition     = contains(["development", "staging", "production"], var.github_environment)
    error_message = "github_environment must be development, staging, or production."
  }
}

variable "state_bucket_name" {
  description = "Remote state bucket created by the approved bootstrap."
  type        = string
}

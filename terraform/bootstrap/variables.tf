variable "confirm_bootstrap" {
  description = "Must be set true only after explicit approval to create the state bucket. CI never sets this."
  type        = bool
  default     = false
}

variable "aws_region" {
  description = "Region for the state bucket."
  type        = string
  default     = "ap-south-1"
}

variable "account_id" {
  description = "Account that will own the state bucket."
  type        = string

  validation {
    condition     = can(regex("^[0-9]{12}$", var.account_id))
    error_message = "account_id must be 12 digits."
  }
}

variable "state_bucket_name" {
  description = "Globally unique name for the state bucket."
  type        = string
}

variable "cost_center" {
  description = "Cost center tag for the management account."
  type        = string
  default     = "CC-UM-MGMT"
}

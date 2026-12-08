variable "name_prefix" {
  description = "Prefix for Name tags and security group prefixes."
  type        = string
}

variable "environment" {
  description = "Environment name used in log group paths."
  type        = string
}

variable "aws_region" {
  description = "Region used in the S3 gateway endpoint service name."
  type        = string

  validation {
    condition     = can(regex("^[a-z]{2}-[a-z]+-[0-9]$", var.aws_region))
    error_message = "aws_region must look like ap-south-1."
  }
}

variable "vpc_cidr" {
  description = "IPv4 CIDR for the VPC."
  type        = string

  validation {
    condition     = can(cidrhost(var.vpc_cidr, 0))
    error_message = "vpc_cidr must be a valid IPv4 CIDR."
  }
}

variable "availability_zones" {
  description = "Two or three availability zones."
  type        = list(string)

  validation {
    condition     = length(var.availability_zones) >= 2 && length(var.availability_zones) <= 3
    error_message = "Provide two or three availability zones."
  }
}

variable "enable_nat_gateway" {
  description = "Creates a NAT Gateway and an Elastic IP when true. Default is false because NAT is a paid service."
  type        = bool
  default     = false
}

variable "enable_flow_logs" {
  description = "Creates REJECT-only VPC flow logs. Default is false to avoid CloudWatch ingestion cost."
  type        = bool
  default     = false
}

variable "enable_s3_gateway_endpoint" {
  description = "Creates a free S3 gateway endpoint so private subnets can reach S3 without NAT."
  type        = bool
  default     = true
}

variable "flow_log_retention_days" {
  description = "Retention for flow logs when they are enabled."
  type        = number
  default     = 7

  validation {
    condition = contains([
      1, 3, 5, 7, 14, 30, 60, 90, 120, 150, 180, 365
    ], var.flow_log_retention_days)
    error_message = "flow_log_retention_days must be a CloudWatch retention value of 365 days or less."
  }
}

variable "tags" {
  description = "Mandatory tags from the tagging module."
  type        = map(string)
}

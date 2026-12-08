mock_provider "aws" {}

variables {
  name_prefix        = "unified-mentor-iac-dev"
  environment        = "dev"
  aws_region         = "ap-south-1"
  vpc_cidr           = "10.10.0.0/16"
  availability_zones = ["ap-south-1a", "ap-south-1b"]
  tags = {
    Project            = "unified-mentor-iac"
    Environment        = "dev"
    Owner              = "platform-team"
    CostCenter         = "CC-UM-DEV"
    ManagedBy          = "terraform"
    DataClassification = "internal"
  }
}

run "nat_and_flow_logs_are_off_by_default" {
  command = plan

  assert {
    condition     = length(aws_nat_gateway.this) == 0 && length(aws_eip.nat) == 0 && length(aws_flow_log.this) == 0
    error_message = "NAT Gateways, Elastic IPs, and flow logs must not be created by default."
  }

  assert {
    condition     = length(aws_vpc_endpoint.s3) == 1
    error_message = "The free S3 gateway endpoint should exist so private subnets can reach S3 without NAT."
  }

  assert {
    condition     = aws_subnet.public["ap-south-1a"].map_public_ip_on_launch == false
    error_message = "Public subnets must not auto-assign public IPs."
  }
}

run "enabling_nat_creates_exactly_one_gateway" {
  command = plan

  variables {
    enable_nat_gateway = true
  }

  assert {
    condition     = length(aws_nat_gateway.this) == 1 && length(aws_eip.nat) == 1
    error_message = "Explicitly enabling NAT must create exactly one gateway and one Elastic IP."
  }
}

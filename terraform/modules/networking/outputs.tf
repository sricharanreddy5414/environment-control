output "vpc_id" {
  description = "VPC id."
  value       = aws_vpc.this.id
}

output "vpc_cidr" {
  description = "VPC CIDR."
  value       = aws_vpc.this.cidr_block
}

output "public_subnet_ids" {
  description = "Public subnet ids. These subnets do not assign public IPs automatically."
  value       = [for subnet in aws_subnet.public : subnet.id]
}

output "private_subnet_ids" {
  description = "Private subnet ids. They have no internet route unless NAT is explicitly enabled."
  value       = [for subnet in aws_subnet.private : subnet.id]
}

output "nat_gateway_count" {
  description = "Number of NAT Gateways. Zero unless enable_nat_gateway is true."
  value       = length(aws_nat_gateway.this)
}

output "flow_log_count" {
  description = "Number of VPC flow logs. Zero unless enable_flow_logs is true."
  value       = length(aws_flow_log.this)
}

output "s3_endpoint_count" {
  description = "Number of S3 gateway endpoints."
  value       = length(aws_vpc_endpoint.s3)
}

output "platform_security_group_id" {
  description = "Security group that allows HTTPS egress and no ingress."
  value       = aws_security_group.platform.id
}

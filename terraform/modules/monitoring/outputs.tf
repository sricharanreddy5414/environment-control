output "log_group_name" {
  description = "Platform log group name."
  value       = aws_cloudwatch_log_group.platform.name
}

output "log_retention_days" {
  description = "Configured retention."
  value       = aws_cloudwatch_log_group.platform.retention_in_days
}

output "alerts_topic_name" {
  description = "SNS topic that future alarms and budget actions can publish to."
  value       = aws_sns_topic.alerts.name
}

output "alerts_topic_arn" {
  description = "SNS topic ARN."
  value       = aws_sns_topic.alerts.arn
}

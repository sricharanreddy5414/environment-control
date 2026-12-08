mock_provider "aws" {}

variables {
  name_prefix        = "unified-mentor-iac-dev"
  environment        = "dev"
  account_id         = "222222222222"
  log_retention_days = 7
  tags = {
    Project            = "unified-mentor-iac"
    Environment        = "dev"
    Owner              = "platform-team"
    CostCenter         = "CC-UM-DEV"
    ManagedBy          = "terraform"
    DataClassification = "internal"
  }
}

run "log_retention_and_encrypted_topic" {
  command = plan

  assert {
    condition     = aws_cloudwatch_log_group.platform.retention_in_days == 7 && aws_cloudwatch_log_group.platform.name == "/unified-mentor-iac/dev/platform"
    error_message = "The platform log group name or retention does not match the input."
  }

  assert {
    condition     = aws_sns_topic.alerts.kms_master_key_id == "alias/aws/sns"
    error_message = "The alert topic must be encrypted with the AWS managed SNS key."
  }
}

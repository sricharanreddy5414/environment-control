mock_provider "aws" {}

variables {
  bucket_name = "unified-mentor-iac-dev-artifacts-example"
  account_id  = "222222222222"
  aws_region  = "ap-south-1"
  tags = {
    Project            = "unified-mentor-iac"
    Environment        = "dev"
    Owner              = "platform-team"
    CostCenter         = "CC-UM-DEV"
    ManagedBy          = "terraform"
    DataClassification = "internal"
  }
}

run "public_access_is_blocked_and_versioning_is_on" {
  command = plan

  assert {
    condition     = aws_s3_bucket_public_access_block.this.block_public_acls && aws_s3_bucket_public_access_block.this.block_public_policy && aws_s3_bucket_public_access_block.this.ignore_public_acls && aws_s3_bucket_public_access_block.this.restrict_public_buckets
    error_message = "All four S3 public access block settings must be true."
  }

  assert {
    condition     = aws_s3_bucket_versioning.this.versioning_configuration[0].status == "Enabled"
    error_message = "Versioning must be Enabled."
  }

  assert {
    condition     = aws_s3_bucket.this.force_destroy == false
    error_message = "force_destroy must default to false."
  }

  assert {
    condition     = aws_s3_bucket_ownership_controls.this.rule[0].object_ownership == "BucketOwnerEnforced"
    error_message = "ACLs must be disabled with BucketOwnerEnforced."
  }
}

run "encryption_defaults_to_aes256_without_a_cmk" {
  command = plan

  assert {
    condition     = var.sse_algorithm == "AES256" && length(aws_kms_key.bucket) == 0
    error_message = "The default encryption path must be AES256 and must not create a KMS key."
  }
}

run "kms_mode_creates_a_rotating_key" {
  command = plan

  variables {
    sse_algorithm = "aws:kms"
  }

  assert {
    condition     = length(aws_kms_key.bucket) == 1 && aws_kms_key.bucket[0].enable_key_rotation == true
    error_message = "aws:kms must create one rotating customer managed key."
  }
}

run "bucket_policy_denies_insecure_transport" {
  command = apply

  assert {
    condition     = strcontains(aws_s3_bucket_policy.this.policy, "DenyInsecureTransport") && strcontains(aws_s3_bucket_policy.this.policy, "aws:SecureTransport")
    error_message = "Bucket policy must deny requests that are not using TLS."
  }
}

run "rejects_unknown_encryption_algorithm" {
  command = plan

  variables {
    sse_algorithm = "none"
  }

  expect_failures = [var.sse_algorithm]
}

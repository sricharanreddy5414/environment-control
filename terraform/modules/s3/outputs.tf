output "bucket_name" {
  description = "Bucket name."
  value       = aws_s3_bucket.this.bucket
}

output "bucket_arn" {
  description = "Bucket ARN."
  value       = aws_s3_bucket.this.arn
}

output "block_public_acls" {
  description = "True when public ACLs are blocked."
  value       = aws_s3_bucket_public_access_block.this.block_public_acls
}

output "block_public_policy" {
  description = "True when public bucket policies are blocked."
  value       = aws_s3_bucket_public_access_block.this.block_public_policy
}

output "ignore_public_acls" {
  description = "True when public ACLs are ignored."
  value       = aws_s3_bucket_public_access_block.this.ignore_public_acls
}

output "restrict_public_buckets" {
  description = "True when public bucket policies are restricted."
  value       = aws_s3_bucket_public_access_block.this.restrict_public_buckets
}

output "versioning_status" {
  description = "Versioning status. This module always enables versioning."
  value       = aws_s3_bucket_versioning.this.versioning_configuration[0].status
}

output "sse_algorithm" {
  description = "Default encryption algorithm."
  value       = var.sse_algorithm
}

output "kms_key_arn" {
  description = "Customer managed key ARN when sse_algorithm is aws:kms. Null for AES256."
  value       = try(aws_kms_key.bucket[0].arn, null)
}

output "force_destroy" {
  description = "Whether a later destroy would delete objects."
  value       = aws_s3_bucket.this.force_destroy
}

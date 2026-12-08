output "state_bucket_name" {
  description = "Bucket that should be passed to environment backend configuration after an approved bootstrap."
  value       = module.state.bucket_name
}

output "versioning_status" {
  description = "State bucket versioning status."
  value       = module.state.versioning_status
}

output "public_access_blocked" {
  description = "True when every public access block setting is enabled."
  value = (
    module.state.block_public_acls &&
    module.state.block_public_policy &&
    module.state.ignore_public_acls &&
    module.state.restrict_public_buckets
  )
}

output "environment_state_keys" {
  description = "State object keys used by the three workload environments."
  value = {
    dev     = "env/dev/terraform.tfstate"
    staging = "env/staging/terraform.tfstate"
    prod    = "env/prod/terraform.tfstate"
  }
}

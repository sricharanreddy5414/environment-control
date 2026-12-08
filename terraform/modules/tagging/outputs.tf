output "tags" {
  description = "Mandatory cost-allocation and ownership tags."
  value       = local.tags
}

output "mandatory_tag_keys" {
  description = "Tag keys enforced by the tagging module and by OPA."
  value       = local.mandatory_tag_keys
}

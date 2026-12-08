package terraform.production_test

import rego.v1

import data.terraform.production

prod_tags := {
	"Project": "unified-mentor-iac",
	"Environment": "prod",
	"Owner": "platform-team",
	"CostCenter": "CC-UM-PRD",
	"ManagedBy": "terraform",
	"DataClassification": "confidential",
}

dev_tags := object.union(prod_tags, {"Environment": "dev", "CostCenter": "CC-UM-DEV", "DataClassification": "internal"})

bucket(tags, force_destroy) := {
	"address": "module.artifacts.aws_s3_bucket.this",
	"type": "aws_s3_bucket",
	"change": {"actions": ["create"], "after": {"force_destroy": force_destroy, "tags": tags}},
}

version := {
	"address": "module.artifacts.aws_s3_bucket_versioning.this",
	"type": "aws_s3_bucket_versioning",
	"change": {"actions": ["create"], "after": {"versioning_configuration": [{"status": "Enabled"}]}},
}

kms := {
	"address": "module.artifacts.aws_s3_bucket_server_side_encryption_configuration.this",
	"type": "aws_s3_bucket_server_side_encryption_configuration",
	"change": {"actions": ["create"], "after": {"rule": [{
		"apply_server_side_encryption_by_default": {"sse_algorithm": "aws:kms"},
	}]}},
}

test_allows_a_compliant_production_bucket if {
	count(production.deny) == 0 with input as {"resource_changes": [
		bucket(prod_tags, false),
		version,
		kms,
	]}
}

test_rejects_force_destroy_in_production if {
	count(production.deny) > 0 with input as {"resource_changes": [
		bucket(prod_tags, true),
		version,
		kms,
	]}
}

test_allows_dev_aes256_without_production_rules if {
	aes := {
		"address": "module.artifacts.aws_s3_bucket_server_side_encryption_configuration.this",
		"type": "aws_s3_bucket_server_side_encryption_configuration",
		"change": {"actions": ["create"], "after": {"rule": [{
			"apply_server_side_encryption_by_default": {"sse_algorithm": "AES256"},
		}]}},
	}
	count(production.deny) == 0 with input as {"resource_changes": [
		bucket(dev_tags, false),
		version,
		aes,
	]}
}

test_rejects_an_unapproved_nat_gateway if {
	nat := {
		"address": "module.network.aws_nat_gateway.this",
		"type": "aws_nat_gateway",
		"change": {"actions": ["create"], "after": {"tags": dev_tags}},
	}
	count(production.deny) > 0 with input as {"resource_changes": [nat]}
}

test_rejects_an_ec2_instance if {
	instance := {
		"address": "aws_instance.app",
		"type": "aws_instance",
		"change": {"actions": ["create"], "after": {"tags": dev_tags}},
	}
	count(production.deny) > 0 with input as {"resource_changes": [instance]}
}

package terraform.encryption_test

import rego.v1

import data.terraform.encryption

tags := {
	"Project": "unified-mentor-iac",
	"Environment": "dev",
	"Owner": "platform-team",
	"CostCenter": "CC-UM-DEV",
	"ManagedBy": "terraform",
	"DataClassification": "internal",
}

bucket := {
	"address": "module.artifacts.aws_s3_bucket.this",
	"type": "aws_s3_bucket",
	"change": {"actions": ["create"], "after": {"tags": tags}},
}

encrypted := {
	"address": "module.artifacts.aws_s3_bucket_server_side_encryption_configuration.this",
	"type": "aws_s3_bucket_server_side_encryption_configuration",
	"change": {"actions": ["create"], "after": {"rule": [{
		"apply_server_side_encryption_by_default": {"sse_algorithm": "AES256"},
	}]}},
}

test_allows_aes256 if {
	count(encryption.deny) == 0 with input as {"resource_changes": [bucket, encrypted]}
}

test_rejects_a_bucket_without_encryption if {
	count(encryption.deny) > 0 with input as {"resource_changes": [bucket]}
}

test_rejects_an_unencrypted_volume if {
	volume := {
		"address": "aws_ebs_volume.data",
		"type": "aws_ebs_volume",
		"change": {"actions": ["create"], "after": {"encrypted": false, "tags": tags}},
	}
	count(encryption.deny) > 0 with input as {"resource_changes": [volume]}
}

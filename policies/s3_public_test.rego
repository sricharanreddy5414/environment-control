package terraform.s3_public_test

import rego.v1

import data.terraform.s3_public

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
	"change": {"actions": ["create"], "after": {"force_destroy": false, "tags": tags}},
}

block := {
	"address": "module.artifacts.aws_s3_bucket_public_access_block.this",
	"type": "aws_s3_bucket_public_access_block",
	"change": {"actions": ["create"], "after": {
		"block_public_acls": true,
		"block_public_policy": true,
		"ignore_public_acls": true,
		"restrict_public_buckets": true,
	}},
}

test_allows_a_fully_blocked_bucket if {
	count(s3_public.deny) == 0 with input as {"resource_changes": [bucket, block]}
}

test_rejects_a_bucket_without_a_public_access_block if {
	count(s3_public.deny) > 0 with input as {"resource_changes": [bucket]}
}

test_rejects_a_partial_public_access_block if {
	weak := object.union(block, {"change": {"actions": ["create"], "after": {
		"block_public_acls": true,
		"block_public_policy": false,
		"ignore_public_acls": true,
		"restrict_public_buckets": true,
	}}})
	count(s3_public.deny) > 0 with input as {"resource_changes": [bucket, weak]}
}

test_rejects_a_public_read_acl if {
	acl := {
		"address": "module.artifacts.aws_s3_bucket_acl.this",
		"type": "aws_s3_bucket_acl",
		"change": {"actions": ["create"], "after": {"acl": "public-read"}},
	}
	count(s3_public.deny) > 0 with input as {"resource_changes": [bucket, block, acl]}
}

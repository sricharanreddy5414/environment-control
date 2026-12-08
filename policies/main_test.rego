package terraform.main_test

import rego.v1

import data.terraform.main

tags := {
	"Project": "unified-mentor-iac",
	"Environment": "dev",
	"Owner": "platform-team",
	"CostCenter": "CC-UM-DEV",
	"ManagedBy": "terraform",
	"DataClassification": "internal",
}

test_compliant_plan_has_no_denials if {
	count(main.deny) == 0 with input as {"resource_changes": [
		{
			"address": "module.artifacts.aws_s3_bucket.this",
			"type": "aws_s3_bucket",
			"change": {"actions": ["create"], "after": {"force_destroy": false, "tags": tags}},
		},
		{
			"address": "module.artifacts.aws_s3_bucket_public_access_block.this",
			"type": "aws_s3_bucket_public_access_block",
			"change": {"actions": ["create"], "after": {
				"block_public_acls": true,
				"block_public_policy": true,
				"ignore_public_acls": true,
				"restrict_public_buckets": true,
			}},
		},
		{
			"address": "module.artifacts.aws_s3_bucket_server_side_encryption_configuration.this",
			"type": "aws_s3_bucket_server_side_encryption_configuration",
			"change": {"actions": ["create"], "after": {"rule": [{
				"apply_server_side_encryption_by_default": {"sse_algorithm": "AES256"},
			}]}},
		},
		{
			"address": "module.artifacts.aws_s3_bucket_versioning.this",
			"type": "aws_s3_bucket_versioning",
			"change": {"actions": ["create"], "after": {"versioning_configuration": [{"status": "Enabled"}]}},
		},
	]}
}

test_aggregated_policy_rejects_public_ssh if {
	count(main.deny) > 0 with input as {"resource_changes": [{
		"address": "module.network.aws_vpc_security_group_ingress_rule.ssh",
		"type": "aws_vpc_security_group_ingress_rule",
		"change": {"actions": ["create"], "after": {
			"cidr_ipv4": "0.0.0.0/0",
			"from_port": 22,
			"to_port": 22,
			"ip_protocol": "tcp",
			"tags": tags,
		}},
	}]}
}

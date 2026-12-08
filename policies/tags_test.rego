package terraform.tags_test

import rego.v1

import data.terraform.tags

complete := {
	"Project": "unified-mentor-iac",
	"Environment": "dev",
	"Owner": "platform-team",
	"CostCenter": "CC-UM-DEV",
	"ManagedBy": "terraform",
	"DataClassification": "internal",
}

test_allows_complete_tags if {
	vpc := {
		"address": "module.network.aws_vpc.this",
		"type": "aws_vpc",
		"change": {"actions": ["create"], "after": {"tags": complete}},
	}
	count(tags.deny) == 0 with input as {"resource_changes": [vpc]}
}

test_rejects_a_missing_cost_center if {
	incomplete := object.remove(complete, ["CostCenter"])
	vpc := {
		"address": "module.network.aws_vpc.this",
		"type": "aws_vpc",
		"change": {"actions": ["create"], "after": {"tags": incomplete}},
	}
	count(tags.deny) > 0 with input as {"resource_changes": [vpc]}
}

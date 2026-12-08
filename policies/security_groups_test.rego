package terraform.security_groups_test

import rego.v1

import data.terraform.security_groups

tags := {
	"Project": "unified-mentor-iac",
	"Environment": "dev",
	"Owner": "platform-team",
	"CostCenter": "CC-UM-DEV",
	"ManagedBy": "terraform",
	"DataClassification": "internal",
}

test_allows_a_group_without_ingress if {
	group := {
		"address": "module.network.aws_security_group.platform",
		"type": "aws_security_group",
		"change": {"actions": ["create"], "after": {"ingress": [], "tags": tags}},
	}
	count(security_groups.deny) == 0 with input as {"resource_changes": [group]}
}

test_rejects_ssh_from_the_internet if {
	rule := {
		"address": "module.network.aws_vpc_security_group_ingress_rule.ssh",
		"type": "aws_vpc_security_group_ingress_rule",
		"change": {"actions": ["create"], "after": {
			"cidr_ipv4": "0.0.0.0/0",
			"from_port": 22,
			"to_port": 22,
			"ip_protocol": "tcp",
			"tags": tags,
		}},
	}
	count(security_groups.deny) > 0 with input as {"resource_changes": [rule]}
}

test_allows_https_ingress_from_the_internet if {
	rule := {
		"address": "module.network.aws_vpc_security_group_ingress_rule.https",
		"type": "aws_vpc_security_group_ingress_rule",
		"change": {"actions": ["create"], "after": {
			"cidr_ipv4": "0.0.0.0/0",
			"from_port": 443,
			"to_port": 443,
			"ip_protocol": "tcp",
			"tags": tags,
		}},
	}
	count(security_groups.deny) == 0 with input as {"resource_changes": [rule]}
}

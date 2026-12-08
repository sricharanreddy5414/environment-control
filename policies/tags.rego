package terraform.tags

import rego.v1

required_tags := {
	"Project",
	"Environment",
	"Owner",
	"CostCenter",
	"ManagedBy",
	"DataClassification",
}

taggable := {
	"aws_s3_bucket",
	"aws_vpc",
	"aws_subnet",
	"aws_security_group",
	"aws_default_security_group",
	"aws_iam_role",
	"aws_sns_topic",
	"aws_cloudwatch_log_group",
	"aws_kms_key",
	"aws_internet_gateway",
	"aws_route_table",
	"aws_vpc_endpoint",
	"aws_budgets_budget",
	"aws_eip",
	"aws_nat_gateway",
	"aws_flow_log",
}

changes contains rc if {
	some rc in object.get(input, "resource_changes", [])
}

deny contains msg if {
	some rc in changes
	taggable[rc.type]
	rc.change.after != null
	missing := required_tags - tag_keys(rc.change.after)
	count(missing) > 0
	msg := sprintf("%s is missing tags: %s", [rc.address, concat(", ", sort([key | some key in missing]))])
}

tag_keys(after) := keys if {
	is_object(after.tags)
	keys := {key | some key, _ in after.tags}
}

tag_keys(after) := set() if {
	not is_object(after.tags)
}

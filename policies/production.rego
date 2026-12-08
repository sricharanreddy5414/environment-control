package terraform.production

import rego.v1

# Production rules, plus two platform-wide refusals: unapproved NAT gateways
# and out-of-scope compute or databases. Those resources are paid services
# this project does not create in any environment.

forbidden_types := {
	"aws_instance",
	"aws_db_instance",
	"aws_db_cluster",
	"aws_rds_cluster",
}

changes contains rc if {
	some rc in object.get(input, "resource_changes", [])
}

deny contains msg if {
	some rc in changes
	rc.type == "aws_nat_gateway"
	rc.change.after != null
	object.get(tag_map(rc.change.after), "NatApproval", "") != "approved"
	msg := sprintf("%s creates a NAT gateway without NatApproval=approved", [rc.address])
}

deny contains msg if {
	some rc in changes
	forbidden_types[rc.type]
	rc.change.after != null
	msg := sprintf("%s is out of scope. This platform does not create compute or databases.", [rc.address])
}

deny contains msg if {
	some bucket in changes
	bucket.type == "aws_s3_bucket"
	prod_tagged(bucket.change.after)
	bucket.change.after.force_destroy == true
	msg := sprintf("%s in prod must not set force_destroy", [bucket.address])
}

deny contains msg if {
	some bucket in changes
	bucket.type == "aws_s3_bucket"
	prod_tagged(bucket.change.after)
	not versioning_enabled(bucket)
	msg := sprintf("%s in prod must enable S3 versioning", [bucket.address])
}

deny contains msg if {
	some bucket in changes
	bucket.type == "aws_s3_bucket"
	prod_tagged(bucket.change.after)
	alg := encryption_algorithm(bucket)
	alg != "aws:kms"
	msg := sprintf("%s in prod must use aws:kms encryption", [bucket.address])
}

deny contains msg if {
	some rc in changes
	prod_tagged(rc.change.after)
	not classification_allowed(rc.change.after)
	msg := sprintf("%s in prod must be tagged confidential or restricted", [rc.address])
}

deny contains msg if {
	some rc in changes
	rc.type == "aws_vpc_security_group_ingress_rule"
	prod_tagged(rc.change.after)
	world_cidr(object.get(rc.change.after, "cidr_ipv4", ""))
	msg := sprintf("%s in prod must not allow ingress from 0.0.0.0/0", [rc.address])
}

prod_tagged(after) if {
	is_object(after)
	tag_map(after).Environment == "prod"
}

classification_allowed(after) if {
	tag_map(after).DataClassification in {"confidential", "restricted"}
}

versioning_enabled(bucket) if {
	some version in changes
	version.type == "aws_s3_bucket_versioning"
	version.change.after != null
	parent(version.address) == parent(bucket.address)
	version_status(version.change.after) == "Enabled"
}

encryption_algorithm(bucket) := alg if {
	some enc in changes
	enc.type == "aws_s3_bucket_server_side_encryption_configuration"
	enc.change.after != null
	parent(enc.address) == parent(bucket.address)
	alg := sse_algorithm(enc.change.after)
}

encryption_algorithm(bucket) := "missing" if {
	not encryption_present(bucket)
}

encryption_present(bucket) if {
	some enc in changes
	enc.type == "aws_s3_bucket_server_side_encryption_configuration"
	parent(enc.address) == parent(bucket.address)
}

sse_algorithm(after) := alg if {
	is_array(after.rule)
	alg := after.rule[0].apply_server_side_encryption_by_default.sse_algorithm
}

sse_algorithm(after) := alg if {
	is_object(after.rule)
	alg := after.rule.apply_server_side_encryption_by_default.sse_algorithm
}

version_status(after) := status if {
	is_array(after.versioning_configuration)
	status := after.versioning_configuration[0].status
}

version_status(after) := status if {
	is_object(after.versioning_configuration)
	status := after.versioning_configuration.status
}

tag_map(after) := tags if {
	is_object(after.tags)
	tags := after.tags
}

tag_map(after) := {} if {
	not is_object(after.tags)
}

world_cidr(value) if value == "0.0.0.0/0"

world_cidr(value) if value == "::/0"

parent(address) := text if {
	parts := split(address, ".")
	count(parts) > 2
	text := concat(".", array.slice(parts, 0, count(parts) - 2))
}

parent(address) := "" if {
	parts := split(address, ".")
	count(parts) <= 2
}

package terraform.encryption

import rego.v1

changes contains rc if {
	some rc in object.get(input, "resource_changes", [])
}

deny contains msg if {
	some bucket in changes
	bucket.type == "aws_s3_bucket"
	bucket.change.after != null
	not encryption_algorithm(bucket)
	msg := sprintf("%s has no server-side encryption configuration", [bucket.address])
}

deny contains msg if {
	some enc in changes
	enc.type == "aws_s3_bucket_server_side_encryption_configuration"
	enc.change.after != null
	alg := sse_algorithm(enc.change.after)
	not alg in {"AES256", "aws:kms"}
	msg := sprintf("%s uses unsupported encryption %s", [enc.address, alg])
}

deny contains msg if {
	some volume in changes
	volume.type == "aws_ebs_volume"
	volume.change.after != null
	volume.change.after.encrypted != true
	msg := sprintf("%s is an unencrypted EBS volume", [volume.address])
}

encryption_algorithm(bucket) := alg if {
	some enc in changes
	enc.type == "aws_s3_bucket_server_side_encryption_configuration"
	enc.change.after != null
	parent(enc.address) == parent(bucket.address)
	alg := sse_algorithm(enc.change.after)
	alg in {"AES256", "aws:kms"}
}

sse_algorithm(after) := alg if {
	is_array(after.rule)
	alg := after.rule[0].apply_server_side_encryption_by_default.sse_algorithm
}

sse_algorithm(after) := alg if {
	is_object(after.rule)
	alg := after.rule.apply_server_side_encryption_by_default.sse_algorithm
}

parent(address) := text if {
	parts := split(address, ".")
	count(parts) > 2
	text := concat(".", array.slice(parts, 0, count(parts) - 2))
}

parent(address) := "" if {
	parts := split(address, ".")
	count(parts) <= 2
}

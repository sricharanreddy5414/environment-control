package terraform.s3_public

import rego.v1

# Deny S3 buckets that are missing a public access block, or that do not
# enable every block setting. Also deny legacy public ACLs.

changes contains rc if {
	some rc in object.get(input, "resource_changes", [])
}

deny contains msg if {
	some bucket in changes
	bucket.type == "aws_s3_bucket"
	bucket.change.after != null
	not has_public_access_block(bucket)
	msg := sprintf("%s is missing an aws_s3_bucket_public_access_block", [bucket.address])
}

deny contains msg if {
	some block in changes
	block.type == "aws_s3_bucket_public_access_block"
	block.change.after != null
	not fully_blocked(block.change.after)
	msg := sprintf("%s does not enable all four public access block settings", [block.address])
}

deny contains msg if {
	some acl in changes
	acl.type == "aws_s3_bucket_acl"
	acl.change.after != null
	public_acl(acl.change.after)
	msg := sprintf("%s grants a public ACL", [acl.address])
}

has_public_access_block(bucket) if {
	some block in changes
	block.type == "aws_s3_bucket_public_access_block"
	block.change.after != null
	same_parent(block.address, bucket.address)
}

fully_blocked(after) if {
	after.block_public_acls == true
	after.block_public_policy == true
	after.ignore_public_acls == true
	after.restrict_public_buckets == true
}

public_acl(after) if {
	after.acl == "public-read"
}

public_acl(after) if {
	after.acl == "public-read-write"
}

public_acl(after) if {
	after.acl == "authenticated-read"
}

same_parent(left, right) if {
	parent(left) == parent(right)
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

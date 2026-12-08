package terraform.main

import rego.v1

deny contains msg if {
	some msg in data.terraform.s3_public.deny
}

deny contains msg if {
	some msg in data.terraform.encryption.deny
}

deny contains msg if {
	some msg in data.terraform.tags.deny
}

deny contains msg if {
	some msg in data.terraform.security_groups.deny
}

deny contains msg if {
	some msg in data.terraform.production.deny
}

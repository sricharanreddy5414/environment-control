package terraform.security_groups

import rego.v1

dangerous_ports := {22, 3389, 3306, 5432, 1433, 27017, 6379, 9200, 11211}

changes contains rc if {
	some rc in object.get(input, "resource_changes", [])
}

deny contains msg if {
	some rc in changes
	rc.type == "aws_security_group"
	rc.change.after != null
	some rule in ingress_rules(rc.change.after)
	some cidr in cidrs(rule)
	world_cidr(cidr)
	dangerous_rule(rule)
	msg := sprintf("%s allows a dangerous ingress rule from %s", [rc.address, cidr])
}

deny contains msg if {
	some rc in changes
	rc.type == "aws_vpc_security_group_ingress_rule"
	rc.change.after != null
	world_cidr(object.get(rc.change.after, "cidr_ipv4", ""))
	dangerous_rule(rc.change.after)
	msg := sprintf("%s allows a dangerous ingress rule from the internet", [rc.address])
}

deny contains msg if {
	some rc in changes
	rc.type == "aws_vpc_security_group_ingress_rule"
	rc.change.after != null
	world_cidr(object.get(rc.change.after, "cidr_ipv6", ""))
	dangerous_rule(rc.change.after)
	msg := sprintf("%s allows a dangerous IPv6 ingress rule from the internet", [rc.address])
}

ingress_rules(after) := rules if {
	is_array(after.ingress)
	rules := after.ingress
}

ingress_rules(after) := [] if {
	not is_array(after.ingress)
}

cidrs(rule) := values if {
	values := array.concat(string_list(object.get(rule, "cidr_blocks", [])), string_list(object.get(rule, "ipv6_cidr_blocks", [])))
}

string_list(value) := value if {
	is_array(value)
}

string_list(value) := [] if {
	not is_array(value)
}

world_cidr(value) if value == "0.0.0.0/0"

world_cidr(value) if value == "::/0"

dangerous_rule(rule) if {
	some port in dangerous_ports
	to_number(object.get(rule, "from_port", -1)) <= port
	to_number(object.get(rule, "to_port", -1)) >= port
}

dangerous_rule(rule) if {
	to_number(object.get(rule, "from_port", -1)) == 0
	to_number(object.get(rule, "to_port", -1)) >= 65535
}

dangerous_rule(rule) if {
	protocol := object.get(rule, "protocol", object.get(rule, "ip_protocol", ""))
	protocol in {"-1", "all"}
	world_open(rule)
}

world_open(rule) if {
	some cidr in cidrs(rule)
	world_cidr(cidr)
}

world_open(rule) if {
	world_cidr(object.get(rule, "cidr_ipv4", ""))
}

world_open(rule) if {
	world_cidr(object.get(rule, "cidr_ipv6", ""))
}

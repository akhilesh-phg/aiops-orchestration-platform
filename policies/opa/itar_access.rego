package itar.access

import rego.v1

default allow := true

# Deny non-US persons access to ITAR-tagged resources.
allow := false if {
    input.resource.itar_tagged == true
    input.user.is_us_person != true
}

deny_reason := "ITAR: US-person access only" if {
    input.resource.itar_tagged == true
    input.user.is_us_person != true
}

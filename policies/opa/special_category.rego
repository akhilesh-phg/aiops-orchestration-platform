package aiops.special_category

import rego.v1

# Deny agent access to special category data without explicit per-category consent
default allow := false

allow if {
    input.consent.special_category[input.category] == true
}

deny_reason := "gdpr.special_category.access_denied" if {
    not allow
}

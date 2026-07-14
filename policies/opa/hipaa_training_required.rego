package hipaa.training

import rego.v1

# Block PHI-scoped access without current HIPAA training completion.
default allow := false

allow if {
    not input.resource.phi_scoped
}

allow if {
    input.resource.phi_scoped
    input.user.hipaa_training_current == true
}

deny_reason := "HIPAA Privacy & Security training required before PHI access" if {
    input.resource.phi_scoped
    not input.user.hipaa_training_current
}

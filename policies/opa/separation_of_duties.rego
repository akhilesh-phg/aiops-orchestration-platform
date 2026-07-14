package aiops.sod

import future.keywords.if
import future.keywords.in

# Separation of duties enforcement for approvals and production deployments

default allow := false

allow if {
    not sod_violation
}

sod_violation if {
    input.action == "approval.grant"
    input.requester_id == input.approver_id
}

sod_violation if {
    input.action == "approval.grant"
    role_pair_violation
}

sod_violation if {
    input.action == "deployment.approved"
    input.environment == "production"
    input.triggered_by == input.approved_by
}

role_pair_violation if {
    pair := ["requester", "approver"]
    pair[0] in input.requester_roles
    pair[1] in input.approver_roles
}

role_pair_violation if {
    pair := ["developer", "deployer"]
    pair[0] in input.requester_roles
    pair[1] in input.approver_roles
}

role_pair_violation if {
    pair := ["auditor", "operator"]
    pair[0] in input.requester_roles
    pair[1] in input.approver_roles
}

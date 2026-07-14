package aiops.agent_authz

import future.keywords.if
import future.keywords.in

default allow := false

# Super admin can execute any agent in any mode
allow if {
    some role in input.user.roles
    role == "super_admin"
}

# Admin can run agents in advisory and supervised modes
allow if {
    some role in input.user.roles
    role == "admin"
    input.agent.mode in {"advisory", "supervised"}
}

# Operator can run advisory agents and supervised with approval
allow if {
    some role in input.user.roles
    role == "operator"
    input.agent.mode == "advisory"
}

allow if {
    some role in input.user.roles
    role == "operator"
    input.agent.mode == "supervised"
    input.task.approved == true
}

# Autonomous mode requires admin+ and production guardrails
allow if {
    some role in input.user.roles
    role in {"super_admin", "admin"}
    input.agent.mode == "autonomous"
    input.agent.environment != "production"
}

allow if {
    some role in input.user.roles
    role == "super_admin"
    input.agent.mode == "autonomous"
    input.agent.environment == "production"
    input.task.confidence_score >= 0.85
}

# ABAC: environment-scoped agent access
deny if {
    input.user.allowed_environments
    count(input.user.allowed_environments) > 0
    not input.agent.environment in input.user.allowed_environments
}

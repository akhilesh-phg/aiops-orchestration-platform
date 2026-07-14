package aiops.authz

import future.keywords.if
import future.keywords.in

# Role hierarchy for authorization decisions
role_level := {
    "viewer": 0,
    "operator": 1,
    "admin": 2,
    "super_admin": 3,
}

default allow := false

# Super admin and admin have full API access
allow if {
    some role in input.user.roles
    role in {"super_admin", "admin"}
}

# Viewer read access to activity, agents, connectors, audit, llm
allow if {
    input.method == "GET"
    some role in input.user.roles
    role in {"viewer", "operator"}
    startswith(input.path, "/api/v1/")
    not is_write_path(input.path)
}

# Operator can execute agents and connectors
allow if {
    input.method in {"POST", "PATCH"}
    some role in input.user.roles
    role == "operator"
    operator_allowed_path(input.path)
}

is_write_path(path) if {
    contains(path, "/execute")
}

is_write_path(path) if {
    contains(path, "/tasks")
}

operator_allowed_path(path) if {
    startswith(path, "/api/v1/agents/")
}

operator_allowed_path(path) if {
    startswith(path, "/api/v1/connectors/")
    contains(path, "/test")
}

operator_allowed_path(path) if {
    startswith(path, "/api/v1/connectors/")
    contains(path, "/execute")
}

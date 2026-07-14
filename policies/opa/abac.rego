package aiops.abac

import future.keywords.if
import future.keywords.in

# Attribute-based access control for resources with classification tags

default allow := false

# Users with matching clearance can access classified resources
allow if {
    resource_classification := input.resource.classification
    user_clearance := input.user.clearance
    clearance_level(user_clearance) >= clearance_level(resource_classification)
}

# Department-scoped access
allow if {
    input.resource.department == input.user.department
    input.action in input.user.allowed_actions
}

# Agent connector scope enforcement
allow if {
    input.actor.type == "agent"
    input.connector.id in input.agent.allowed_connector_ids
}

clearance_level(classification) := level if {
    levels := {
        "PUBLIC": 0,
        "INTERNAL": 1,
        "CONFIDENTIAL": 2,
        "RESTRICTED": 3,
    }
    level := levels[classification]
}

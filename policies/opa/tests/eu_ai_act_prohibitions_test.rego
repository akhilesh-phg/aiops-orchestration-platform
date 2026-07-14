package aiops.eu_ai_act_prohibitions_test

import data.aiops.eu_ai_act_prohibitions

test_social_scoring_denied {
    not data.aiops.eu_ai_act_prohibitions.allow with input as {
        "intent_tags": ["social_scoring"],
        "action_type": "execute",
        "context": "general",
    }
    data.aiops.eu_ai_act_prohibitions.deny with input as {
        "intent_tags": ["social_scoring"],
        "action_type": "execute",
        "context": "general",
    }
}

test_benign_action_allowed {
    data.aiops.eu_ai_act_prohibitions.allow with input as {
        "intent_tags": ["infrastructure_remediation"],
        "action_type": "execute",
        "agent": {"agent_type": "infrastructure"},
        "context": "general",
    }
}

test_workplace_emotion_denied {
    data.aiops.eu_ai_act_prohibitions.deny with input as {
        "intent_tags": ["emotion_recognition"],
        "action_type": "analyze",
        "context": "workplace",
    }
}

test_manipulative_denied {
    not data.aiops.eu_ai_act_prohibitions.allow with input as {
        "intent_tags": ["manipulative_ai"],
        "action_type": "generate",
        "context": "general",
    }
}

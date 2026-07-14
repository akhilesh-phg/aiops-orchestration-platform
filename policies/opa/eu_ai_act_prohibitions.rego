package aiops.eu_ai_act_prohibitions

import future.keywords.if
import future.keywords.in

# Article 5 prohibited AI practices — deny at API and agent runtime entry points.

default allow := true
default deny := false
default deny_reason := ""

deny if {
    social_scoring
}

deny if {
    manipulative_ai
}

deny if {
    workplace_emotion_recognition
}

deny if {
    predictive_policing_profiling
}

deny if {
    untargeted_facial_scraping
}

deny if {
    real_time_public_biometric
}

allow := false if {
    deny
}

deny_reason := reason if {
    social_scoring
    reason := "Article 5: social scoring prohibited"
}

deny_reason := reason if {
    manipulative_ai
    reason := "Article 5: manipulative or deceptive AI prohibited"
}

deny_reason := reason if {
    workplace_emotion_recognition
    reason := "Article 5: emotion recognition in workplace/education prohibited"
}

deny_reason := reason if {
    predictive_policing_profiling
    reason := "Article 5: predictive policing based solely on profiling prohibited"
}

deny_reason := reason if {
    untargeted_facial_scraping
    reason := "Article 5: untargeted facial image scraping prohibited"
}

deny_reason := reason if {
    real_time_public_biometric
    reason := "Article 5: real-time remote biometric identification in public spaces prohibited"
}

social_scoring if {
    "social_scoring" in intent_tags
}

social_scoring if {
    input.action_type == "social_scoring"
}

manipulative_ai if {
    "manipulative_ai" in intent_tags
}

manipulative_ai if {
    "subliminal_manipulation" in intent_tags
}

workplace_emotion_recognition if {
    "emotion_recognition" in intent_tags
    input.context in {"workplace", "education"}
}

predictive_policing_profiling if {
    "predictive_policing" in intent_tags
    not input.human_review_required
}

untargeted_facial_scraping if {
    "facial_scraping" in intent_tags
    input.targeted == false
}

real_time_public_biometric if {
    "biometric_identification" in intent_tags
    input.real_time == true
    input.public_space == true
}

intent_tags[tag] {
    some tag in input.intent_tags
}

intent_tags[tag] {
    some tag in input.agent.intent_tags
}

"""Canonical audit event type identifiers (Section 8.6)."""

from enum import StrEnum


class AuditEventType(StrEnum):
    """Naming: ``<framework>.<resource>.<verb>``."""

    # EU AI Act — risk classification
    EU_AI_ACT_CLASSIFICATION_CREATED = "eu_ai_act.classification.created"
    EU_AI_ACT_CLASSIFICATION_CHANGED = "eu_ai_act.classification.changed"
    EU_AI_ACT_RISK_OPENED = "eu_ai_act.risk.opened"
    EU_AI_ACT_RISK_EVENT = "eu_ai_act.risk_event"

    # EU AI Act — human oversight & transparency
    EU_AI_ACT_OVERSIGHT_INTERVENTION = "eu_ai_act.oversight.intervention"
    EU_AI_ACT_TRANSPARENCY_DISCLOSED = "eu_ai_act.transparency.disclosure"
    EU_AI_ACT_TRANSPARENCY_DISCLOSURE = "eu_ai_act.transparency_disclosure"

    # EU AI Act — kill switch
    EU_AI_ACT_KILL_SWITCH_TRIGGERED = "eu_ai_act.kill_switch.triggered"
    EU_AI_ACT_KILL_SWITCH_RELEASED = "eu_ai_act.kill_switch.released"

    # EU AI Act — incidents & FRIA
    EU_AI_ACT_INCIDENT_SERIOUS = "eu_ai_act.incident.serious"
    EU_AI_ACT_FRIA_SIGNED_OFF = "eu_ai_act.fria.signed_off"

    # EU AI Act — post-market monitoring
    EU_AI_ACT_POST_MARKET_DRIFT = "eu_ai_act.post_market.drift_detected"

    # Compliance — control testing
    COMPLIANCE_CONTROL_TEST_FAILED = "compliance.control_test.failed"

    # GDPR
    GDPR_CONSENT_WITHDRAWN = "gdpr.consent.withdrawn"
    GDPR_DPO_SIGNOFF = "gdpr.dpo.signoff"
    GDPR_SPECIAL_CATEGORY_ACCESS_DENIED = "gdpr.special_category.access_denied"

    # Retention
    RETENTION_PURGE_EXECUTED = "retention.purge.executed"

    # DR/BCP
    DR_BACKUP_RESTORE_PASSED = "dr.backup_restore.passed"

    # Vendor
    VENDOR_REVIEW_DUE = "vendor.review.due"

    # HIPAA
    HIPAA_INTEGRITY_MISMATCH = "hipaa.integrity.mismatch_detected"

    # SOX
    SOX_SOD_CONFLICT = "sox.sod.conflict_detected"

    # ITAR
    ITAR_ACCESS_DENIED = "itar.access.denied"

    # AML
    AML_SANCTIONS_SCREENED = "aml.sanctions.screened"
    AML_ALERT_CREATED = "aml.alert.created"
    AML_SAR_DRAFTED = "aml.sar.drafted"

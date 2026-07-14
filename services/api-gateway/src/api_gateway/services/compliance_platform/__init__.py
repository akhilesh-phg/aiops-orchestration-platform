"""Compliance platform services — controls, vendors, GDPR, EU AI Act Phase 3."""

from api_gateway.services.compliance_platform.platform import CompliancePlatformService
from api_gateway.services.compliance_platform.seeds import seed_compliance_platform

__all__ = ["CompliancePlatformService", "seed_compliance_platform"]

"""FedRAMP — NIST 800-53 SSP auto-generation (OSCAL JSON)."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

SSP_TEMPLATE: dict[str, Any] = {
    "system-security-plan": {
        "uuid": "",
        "metadata": {
            "title": "AIOps Orchestration Platform SSP",
            "last-modified": "",
            "version": "1.0",
            "oscal-version": "1.1.2",
        },
        "import-profile": {
            "href": "https://raw.githubusercontent.com/GSA/fedramp-automation/master/dist/content/rev5/baselines/json/FedRAMP_rev5_MODERATE-baseline_profile.json"
        },
        "system-characteristics": {
            "system-ids": [{"id": "aiops-platform"}],
            "system-name": "AIOps Orchestration Platform",
            "description": "Multi-agent AIOps platform with compliance controls",
            "security-sensitivity-level": "moderate",
            "authorization-boundary": {
                "description": "See docs/compliance/fedramp/authorization-boundary.mermaid"
            },
        },
        "control-implementation": {"implemented-requirements": []},
    }
}


class SspGeneratorService:
    def generate(
        self,
        *,
        baseline: str = "moderate",
        mapped_controls: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        ssp = SSP_TEMPLATE.copy()
        ssp["system-security-plan"] = dict(SSP_TEMPLATE["system-security-plan"])
        ssp["system-security-plan"]["uuid"] = str(uuid4())
        ssp["system-security-plan"]["metadata"] = {
            **SSP_TEMPLATE["system-security-plan"]["metadata"],
            "last-modified": datetime.now(UTC).isoformat(),
        }
        if baseline == "high":
            ssp["system-security-plan"]["system-characteristics"]["security-sensitivity-level"] = "high"
        requirements = []
        for ctrl in mapped_controls or []:
            requirements.append(
                {
                    "uuid": str(uuid4()),
                    "control-id": ctrl.get("reference", ctrl.get("control_id")),
                    "description": ctrl.get("title", ""),
                    "implementation-status": {
                        "state": ctrl.get("status", "implemented"),
                    },
                }
            )
        ssp["system-security-plan"]["control-implementation"] = {
            "implemented-requirements": requirements
        }
        return ssp

    def validate_oscal_shape(self, ssp: dict[str, Any]) -> dict[str, Any]:
        required = ["system-security-plan"]
        valid = all(k in ssp for k in required)
        inner = ssp.get("system-security-plan", {})
        has_metadata = "metadata" in inner
        has_controls = "control-implementation" in inner
        return {
            "valid": valid and has_metadata and has_controls,
            "oscal_version": inner.get("metadata", {}).get("oscal-version"),
        }

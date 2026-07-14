"""Data residency controls — region enforcement for cloud deployments."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any


class ResidencyRegion(str, Enum):
    US = "us"
    EU = "eu"
    UK = "uk"
    APAC = "apac"
    CA = "ca"
    LOCAL = "local"  # on-prem / air-gapped


class DeploymentMode(str, Enum):
    CLOUD = "cloud"
    ON_PREM = "on_prem"
    HYBRID = "hybrid"
    AIR_GAPPED = "air_gapped"


@dataclass
class DataResidencyPolicy:
    primary_region: ResidencyRegion
    allowed_regions: frozenset[ResidencyRegion]
    deployment_mode: DeploymentMode
    llm_egress_allowed: bool
    enforce_at_storage: bool = True
    enforce_at_llm: bool = True

    def validate_llm_request(self, *, target_region: ResidencyRegion | None = None) -> bool:
        if self.deployment_mode == DeploymentMode.AIR_GAPPED:
            return False
        if not self.llm_egress_allowed:
            return False
        if target_region and target_region not in self.allowed_regions:
            return False
        return True

    def to_dict(self) -> dict[str, Any]:
        return {
            "primary_region": self.primary_region.value,
            "allowed_regions": sorted(r.value for r in self.allowed_regions),
            "deployment_mode": self.deployment_mode.value,
            "llm_egress_allowed": self.llm_egress_allowed,
            "enforce_at_storage": self.enforce_at_storage,
            "enforce_at_llm": self.enforce_at_llm,
        }


DEFAULT_RESIDENCY = DataResidencyPolicy(
    primary_region=ResidencyRegion.US,
    allowed_regions=frozenset({ResidencyRegion.US}),
    deployment_mode=DeploymentMode.CLOUD,
    llm_egress_allowed=True,
)

AIR_GAPPED_RESIDENCY = DataResidencyPolicy(
    primary_region=ResidencyRegion.LOCAL,
    allowed_regions=frozenset({ResidencyRegion.LOCAL}),
    deployment_mode=DeploymentMode.AIR_GAPPED,
    llm_egress_allowed=False,
    enforce_at_storage=True,
    enforce_at_llm=True,
)

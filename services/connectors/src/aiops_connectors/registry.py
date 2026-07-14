"""Connector registry — dynamic loading of connector plugins."""

from __future__ import annotations

from typing import Any

from aiops_shared.connectors.base import BaseConnector

from aiops_connectors.argocd import ArgoCDConnector
from aiops_connectors.aws import AWSConnector
from aiops_connectors.azure import AzureConnector
from aiops_connectors.bitbucket import BitbucketConnector
from aiops_connectors.circleci import CircleCIConnector
from aiops_connectors.confluence import ConfluenceConnector
from aiops_connectors.datadog import DatadogConnector
from aiops_connectors.flux import FluxConnector
from aiops_connectors.gcp import GCPConnector
from aiops_connectors.github import GitHubConnector
from aiops_connectors.grafana import GrafanaConnector
from aiops_connectors.jenkins import JenkinsConnector
from aiops_connectors.jira import JiraConnector
from aiops_connectors.kubecost import KubecostConnector
from aiops_connectors.kubernetes import KubernetesConnector
from aiops_connectors.linear import LinearConnector
from aiops_connectors.newrelic import NewRelicConnector
from aiops_connectors.notion import NotionConnector
from aiops_connectors.opsgenie import OpsGenieConnector
from aiops_connectors.pagerduty import PagerDutyConnector
from aiops_connectors.prometheus import PrometheusConnector
from aiops_connectors.pulumi import PulumiConnector
from aiops_connectors.slack import SlackConnector
from aiops_connectors.snyk import SnykConnector
from aiops_connectors.sonarqube import SonarQubeConnector
from aiops_connectors.spinnaker import SpinnakerConnector
from aiops_connectors.teams import TeamsConnector
from aiops_connectors.terraform import TerraformConnector
from aiops_connectors.trivy import TrivyConnector
from aiops_connectors.vault_external import VaultExternalConnector

CONNECTOR_TYPES: dict[str, type[BaseConnector]] = {
    # Phase 1
    "github": GitHubConnector,
    "kubernetes": KubernetesConnector,
    "prometheus": PrometheusConnector,
    "pagerduty": PagerDutyConnector,
    "slack": SlackConnector,
    # Phase 2
    "bitbucket": BitbucketConnector,
    "aws": AWSConnector,
    "gcp": GCPConnector,
    "azure": AzureConnector,
    "terraform": TerraformConnector,
    "datadog": DatadogConnector,
    "grafana": GrafanaConnector,
    "opsgenie": OpsGenieConnector,
    "jira": JiraConnector,
    "linear": LinearConnector,
    "argocd": ArgoCDConnector,
    "jenkins": JenkinsConnector,
    "trivy": TrivyConnector,
    "vault-external": VaultExternalConnector,
    # Phase 3
    "pulumi": PulumiConnector,
    "flux": FluxConnector,
    "circleci": CircleCIConnector,
    "snyk": SnykConnector,
    "confluence": ConfluenceConnector,
    "notion": NotionConnector,
    "kubecost": KubecostConnector,
    "sonarqube": SonarQubeConnector,
    "teams": TeamsConnector,
    "spinnaker": SpinnakerConnector,
    "newrelic": NewRelicConnector,
}

PHASE1_CONNECTORS = frozenset({"github", "kubernetes", "prometheus", "pagerduty", "slack"})
PHASE2_CONNECTORS = frozenset(
    {
        "bitbucket",
        "aws",
        "gcp",
        "azure",
        "terraform",
        "datadog",
        "grafana",
        "opsgenie",
        "jira",
        "linear",
        "argocd",
        "jenkins",
        "trivy",
        "vault-external",
    }
)
PHASE3_CONNECTORS = frozenset(
    {
        "pulumi",
        "flux",
        "circleci",
        "snyk",
        "confluence",
        "notion",
        "kubecost",
        "sonarqube",
        "teams",
        "spinnaker",
        "newrelic",
    }
)


def create_connector(
    connector_type: str,
    connector_id: str,
    config: dict[str, Any] | None = None,
    *,
    demo_mode: bool | None = None,
) -> BaseConnector:
    import os

    mock = demo_mode
    if mock is None:
        mock = os.environ.get("MOCK_CONNECTORS", "").lower() in ("1", "true", "yes")
    if mock:
        from aiops_connectors.demo.registry import create_demo_connector

        return create_demo_connector(
            connector_type, connector_id, config, demo_mode=True
        )
    cls = CONNECTOR_TYPES.get(connector_type)
    if cls is None:
        raise ValueError(f"Unknown connector type: {connector_type}")
    return cls(connector_id=connector_id, config=config)


def list_connector_types(*, phase: int | None = None) -> list[str]:
    types = sorted(CONNECTOR_TYPES.keys())
    if phase == 1:
        return sorted(PHASE1_CONNECTORS)
    if phase == 2:
        return sorted(PHASE2_CONNECTORS)
    if phase == 3:
        return sorted(PHASE3_CONNECTORS)
    return types

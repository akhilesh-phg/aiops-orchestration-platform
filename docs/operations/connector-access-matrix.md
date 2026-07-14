# Connector Access Matrix

Per-connector credential types and minimum scopes required for Phase 1 and Phase 2 integrations.

## Phase 1 Connectors

| Connector | Credential Type | Minimum Scope | Used By Agent(s) |
|-----------|----------------|---------------|------------------|
| GitHub | PAT (fine-grained) | `contents:read`, `actions:read`, `actions:write` (for dispatch) | CI/CD |
| Kubernetes | Service account token | `get/list/watch` on target namespaces | CI/CD, Monitoring, Infrastructure |
| Prometheus | Basic auth or none (read-only) | PromQL query, alerts read | Monitoring |
| PagerDuty | API key | Incidents read/write, services read | Monitoring |
| Slack | Bot token + signing secret | `chat:write`, `commands` | Platform notifications |

## Phase 2 Connectors

| Connector | Credential Type | Minimum Scope | Used By Agent(s) |
|-----------|----------------|---------------|------------------|
| Bitbucket | App password / OAuth | `repository:read`, `pipeline:read`, `pipeline:write` | CI/CD |
| AWS | IAM access key or IRSA role | `ec2:Describe*`, `ecs:List*`, `tag:GetResources` | Infrastructure, Cost, Security |
| GCP | Service account JSON | `compute.instances.list`, `container.clusters.list` | Infrastructure, Cost |
| Azure | Service principal | `Microsoft.Resources/subscriptions/read` | Infrastructure, Cost |
| Terraform | API token (TFC/E) | Workspace read, run create | Infrastructure |
| Datadog | API key + App key | Monitors read, metrics query, incidents read | Monitoring |
| Grafana | API key | Dashboard read, alert rules read | Monitoring |
| OpsGenie | API key | Alerts read/ack/close, incidents read/write | Monitoring |
| Jira | API token + email | Issue read/create, project read | Documentation, Testing |
| Linear | API key | Issue read/write, team read | Documentation, Testing |
| ArgoCD | API token or user/pass | Application read/sync/rollback | Release, CI/CD |
| Jenkins | User API token | Job read, build trigger | CI/CD, Release |
| Trivy | Server token (optional) | Image/filesystem scan | Security |
| Vault-external | Vault token | KV read, policy list (customer Vault) | Security, Infrastructure |

## Phase 3 Connectors

| Connector | Credential Type | Minimum Scope | Used By Agent(s) |
|-----------|----------------|---------------|------------------|
| Pulumi | API token | Stack read, update trigger | Infrastructure |
| Flux | K8s service account / kubeconfig | Kustomization read/reconcile, HelmRelease read | Release |
| CircleCI | API token | Project read, pipeline trigger | CI/CD |
| Snyk | API token | Project read, test trigger | Security |
| Confluence | API token + email | Space/page read/write | Documentation |
| Notion | Integration token | Database read, page read/write | Documentation |
| Kubecost | API endpoint (optional token) | Cost allocation read | Cost |
| SonarQube | API token | Project read, quality gate read | Testing |
| Teams | Microsoft Graph OAuth | Channel read, message send | Platform notifications |
| Spinnaker | API token / session | Application read, pipeline trigger | Release |
| New Relic | API key | Application read, NRQL query, alerts read | Monitoring |

## TLS Requirements

All connectors enforce TLS 1.2+ via the connector SDK. Plaintext connections are rejected at client initialization.

---
name: AIOps Platform Architecture
overview: A production-grade, compliance-first, multi-agent AIOps Orchestration Platform that replaces DevOps engineers with AI -- delivered in three phases, deployable on-prem/cloud/hybrid/air-gapped, and architected from Day 1 for SOC 2, HIPAA, GDPR, SOX, ISO 27001, and industry-specific certifications.
todos:
  - id: phase1-foundation
    content: "Phase 1 Foundation (Weeks 1-2): Monorepo setup, Docker Compose, FastAPI skeleton, Next.js skeleton, Keycloak auth, CI pipeline, TLS everywhere, Vault integration, audit log schema"
    status: completed
  - id: phase1-core
    content: "Phase 1 Core Platform (Weeks 3-4): Auth flow, Agent runtime engine (with Advisory mode), Connector interface, GitHub + K8s + Prometheus + PagerDuty + Slack connectors, Activity feed with WebSocket, encryption-at-rest, RBAC middleware, LLM observability logging"
    status: completed
  - id: phase1-agents
    content: "Phase 1 First Agents (Weeks 5-6): CI/CD Agent, Monitoring/Incident Agent (both in Advisory mode), Confidence scoring v1, Human-in-the-loop approval engine, immutable audit trail per agent action"
    status: completed
  - id: phase1-ui
    content: "Phase 1 Dashboard + Slack (Weeks 7-8): Dashboard pages (incl. audit log viewer, LLM cost widget), Slack bot, mobile-responsive layout, CSP headers, session management"
    status: completed
  - id: phase1-polish
    content: "Phase 1 Polish (Weeks 9-10): Knowledge graph v1, basic reporting, e2e demo, Helm chart (on-prem + AWS), Docker Compose installer, sizing guide draft, deployment runbook, onboarding checklist"
    status: completed
  - id: phase2-connectors
    content: "Phase 2 Connectors (Weeks 11-14): Bitbucket, AWS, GCP, Azure, Terraform, Datadog, Grafana, OpsGenie, Jira, Linear, ArgoCD, Jenkins, Trivy, Vault-external"
    status: completed
  - id: phase2-agents
    content: "Phase 2 Agents (Weeks 11-16): Infrastructure, Security, Cost, Documentation, Testing, Release agents; OPA policy engine integration; agent Supervised/Autonomous mode promotion"
    status: completed
  - id: phase2-features
    content: "Phase 2 Features (Weeks 17-22): Knowledge graph maturity, full RBAC+ABAC, confidence scoring v2, report engine, granular permissions, data classification engine, PII detection/masking, load testing and sizing validation"
    status: completed
  - id: phase2-compliance
    content: "Phase 2 Compliance (Weeks 20-22): Compliance dashboard, evidence collection, data residency controls, retention policy engine, GDPR DSR workflows, prompt sanitizer, separation of duties, NetworkPolicies, Falco rules"
    status: completed
  - id: phase3-connectors
    content: "Phase 3 Connectors (Weeks 23-28): Pulumi, Flux, CircleCI, Snyk, Confluence, Notion, Kubecost, SonarQube, Teams, Spinnaker, New Relic"
    status: completed
  - id: phase3-enterprise
    content: "Phase 3 Enterprise (Weeks 23-36): SSO/SAML, theming engine, module marketplace, SOC 2 Type II audit prep, ISO 27001 controls, HIPAA BAA readiness, air-gapped deployment mode, FIPS 140-2, pentest, fine-tuning pipeline, upgrade/versioning strategy GA"
    status: completed
  - id: ui-auth-pages
    content: "UI: Build authentication pages (/login, /mfa, /forgot-password) with Keycloak OIDC integration"
    status: completed
  - id: ui-layout-shell
    content: "UI: Build global layout shell -- sidebar nav (role-aware), top bar (org switcher, search, notifications, user menu), breadcrumbs, mobile bottom nav"
    status: completed
  - id: ui-dashboard
    content: "UI: Build /dashboard with metric cards, agent health grid, LLM cost widget, recent activity, pending approvals summary"
    status: completed
  - id: ui-agents
    content: "UI: Build /agents list + /agents/:id detail with tabs (Overview, Actions, Configuration, Permissions) -- agent mode selector, confidence thresholds, allowed actions/resources/environments"
    status: completed
  - id: ui-approvals
    content: "UI: Build /approvals with pending/approved/rejected tabs, approve/reject/modify actions, slide-over detail view"
    status: completed
  - id: ui-activity-feed
    content: "UI: Build /activity with real-time WebSocket feed, filters, event detail panel"
    status: completed
  - id: ui-connectors
    content: "UI: Build /connectors list + /connectors/new wizard + /connectors/:id/settings with agent mapping and scope controls"
    status: completed
  - id: ui-audit
    content: "UI: Build /audit with searchable table, detail modal, export, hash chain integrity verification"
    status: completed
  - id: ui-llm-observability
    content: "UI: Build /llm cost dashboard + /llm/prompts inspector (Admin+ gated, access audit-logged)"
    status: completed
  - id: ui-reports
    content: "UI: Build /reports with report type cards, generate modal, past reports list, schedule configuration"
    status: completed
  - id: ui-knowledge-graph
    content: "UI: Build /knowledge-graph with interactive Neo4j visualization, node detail panels"
    status: completed
  - id: ui-compliance
    content: "UI: Build /compliance with framework cards, evidence status, DSR workflows, access reviews (Phase 2)"
    status: completed
  - id: ui-settings
    content: "UI: Build /settings sub-pages -- general, security, notifications, theme, features, retention, residency, api-keys"
    status: completed
  - id: ui-user-management
    content: "UI: Build /settings/users with user table, invite modal, role assignment, user detail page with deactivate/force-logout"
    status: completed
  - id: ui-org-management
    content: "UI: Build /settings/organization with teams, org units, service ownership mapping"
    status: completed
  - id: ui-setup-wizard
    content: "UI: Build /setup first-time wizard -- org profile, connect tool, configure agent, invite team, review"
    status: completed
  - id: ui-rbac-middleware
    content: "UI: Implement frontend RBAC middleware -- role-based sidebar visibility, button greying/hiding, route guards, tooltip explanations for restricted actions"
    status: completed
  - id: ui-cross-browser-responsive
    content: "UI: Implement full cross-browser responsive design -- fluid Tailwind breakpoints, touch-friendly 44x44px targets, mobile sidebar drawer, bottom nav, collapsible tables, safe-area-inset, tested on Chrome/Firefox/Safari/Edge/Brave and mobile browsers"
    status: completed
  - id: ui-universal-tooltips
    content: "UI: Implement universal tooltip system -- every button/icon/toggle/control gets descriptive tooltip on hover (Radix Tooltip via Shadcn/ui), with touch-friendly long-press fallback on mobile and ARIA attributes"
    status: completed
isProject: false
---

# AIOps Orchestration Platform -- Architecture and Implementation Plan

---

## 1. Product Vision and Phased Delivery Strategy

The platform is built in three phases, each delivering a working product that can be demonstrated and sold, while laying foundations for the next phase. **Compliance and security are not Phase 3 add-ons -- they are foundational from Week 1.**

| Phase | Timeline | Goal |
|---|---|---|
| Phase 1 - MVP | Weeks 1-10 | Demonstrable product: 2 working agents (Advisory mode), dashboard, Slack bot, human-in-the-loop. TLS everywhere, encryption at rest, immutable audit logs, Vault-managed secrets, LLM observability. 6 connectors. Deployment runbook and sizing guide. |
| Phase 2 - Beta | Weeks 11-22 | Feature-complete: all 8 agents (Supervised + Autonomous modes), knowledge graph, RBAC, reporting, confidence scoring. Data classification, PII masking, GDPR workflows, OPA policy engine, compliance dashboard. 14 additional connectors. Load-tested sizing guide. |
| Phase 3 - Enterprise | Weeks 23-36 | Certification-ready: SOC 2 Type II audit, ISO 27001 controls, HIPAA BAA readiness, air-gapped deployment mode, theming engine, module marketplace, upgrade/versioning strategy GA. 11 additional connectors. |

### 1.1 Target Compliance Certifications (Roadmap)

| Certification | Industry | Phase Ready | Notes |
|---|---|---|---|
| **SOC 2 Type II** | Cross-industry (SaaS/B2B baseline) | Phase 3 | Architecture supports from Day 1; formal audit in Phase 3 |
| **ISO 27001** | Cross-industry | Phase 3 | ISMS documentation + controls mapping |
| **GDPR** | Europe (geography) | Phase 2 | Data residency, consent, right-to-erasure, DPIAs |
| **HIPAA** | Healthcare (US) | Phase 3 | BAA readiness, PHI isolation, access controls, breach notification |
| **SOX** | Finance / Public companies | Phase 3 | Immutable audit trails, separation of duties, change management controls |
| **PCI DSS** | Payments / Banking | Phase 3+ | Network segmentation, cardholder data isolation (if platform handles payment infra) |
| **FedRAMP / ITAR** | US Government / Defence | Phase 3+ | Air-gapped deployment, US-only data residency, FIPS 140-2 crypto |
| **AML / KYC** | Banking / Finance | Phase 3+ | Audit trails for all automated financial-system actions |

The architecture is designed so that **controls are implemented once and mapped to multiple frameworks** (e.g., immutable audit logs satisfy SOC 2 CC7.2, SOX Section 404, HIPAA 164.312(b), and ISO 27001 A.12.4).

### 1.2 Tenancy Model

**Single-tenant per deployment.** Each customer gets their own fully isolated instance:

- **Dedicated Kubernetes namespace** (or dedicated cluster for enterprise/regulated customers)
- **Dedicated database instances**: separate PostgreSQL, Redis, Neo4j, Qdrant per customer
- **Dedicated Vault namespace**: customer-specific encryption keys, secrets, PKI
- **Dedicated Helm release**: independently upgradeable, independently configurable
- **Zero data commingling**: no shared tables, no shared queues, no shared storage buckets

**Rationale**:
- Required for on-prem, air-gapped, and hybrid deployments (customer-controlled infrastructure)
- Simplifies compliance: each deployment is independently auditable; no cross-customer data leak risk
- Eliminates noisy-neighbor performance risk (one customer's heavy agent workload cannot degrade another's)
- Each customer's knowledge graph, vector store, and LLM interaction history are strictly isolated

**Future**: A multi-tenant control plane (centralized billing, fleet management for our ops team) is a Phase 4+ consideration. Customer data planes remain single-tenant.

---

## 2. High-Level System Architecture

```mermaid
graph TB
    subgraph clientLayer ["Client Layer"]
        WebDash["Web Dashboard (Next.js)"]
        SlackApp["Slack App"]
        MobileWeb["Mobile-Optimized PWA"]
        CLI["CLI Tool"]
    end

    subgraph securityPerimeter ["Security Perimeter (Zero Trust)"]
        WAF["WAF / Rate Limiter"]
        Gateway["Traefik Gateway (mTLS)"]
        AuthMiddleware["Keycloak (OIDC/SAML)"]
        OPA["OPA Policy Engine"]
    end

    subgraph coreServices ["Core Platform Services"]
        OrchestratorAPI["Orchestrator API (FastAPI)"]
        AgentRuntime["Agent Runtime Engine (LangGraph)"]
        ApprovalEngine["Human-in-the-Loop Engine"]
        ConfidenceScorer["Confidence Scoring Service"]
        ReportEngine["Report Generation Service"]
        ConnectorHub["Connector Hub"]
        FeatureGate["Feature Gate / Module Manager"]
        ThemeService["Theme / Branding Service"]
        AuditService["Immutable Audit Log Service"]
        ComplianceEngine["Compliance / Policy Engine"]
        DataClassifier["Data Classification Service"]
        LLMObserver["LLM Observability Service"]
    end

    subgraph agentLayer ["AI Agent Layer"]
        CICDAgent["CI/CD Agent"]
        InfraAgent["Infrastructure Agent"]
        MonitorAgent["Monitoring and Incident Agent"]
        SecurityAgent["Security Agent"]
        CostAgent["Cost Optimization Agent"]
        DocAgent["Documentation Agent"]
        TestAgent["Testing Agent"]
        ReleaseAgent["Release Agent"]
    end

    subgraph dataLayer ["Data Layer (Encrypted at Rest, TDE)"]
        Postgres["PostgreSQL 16 (TDE + Row-Level Security)"]
        Redis["Redis 7 (TLS + AUTH)"]
        Neo4j["Neo4j 5 (Knowledge Graph, Encrypted)"]
        Qdrant["Qdrant (Vector Store, Encrypted)"]
    end

    subgraph secretsLayer ["Secrets and Key Management"]
        Vault["HashiCorp Vault"]
        CertManager["cert-manager (Auto TLS)"]
        KMS["Cloud KMS / LUKS (On-Prem)"]
    end

    subgraph llmLayer ["LLM Layer"]
        LLMRouter["LLM Router / Fallback"]
        OpenAI["OpenAI GPT-4o"]
        Anthropic["Claude 3.5 / 4 Sonnet"]
        LocalLLM["Llama 3.1 70B (On-Prem / Air-Gapped)"]
    end

    subgraph externalTools ["Customer Tool Integrations (mTLS)"]
        GitHub["GitHub / GitLab"]
        K8s["Kubernetes API"]
        AWS["AWS / GCP / Azure"]
        Terraform["Terraform / Pulumi"]
        Prometheus["Prometheus / Datadog"]
        PagerDuty["PagerDuty / OpsGenie"]
        Jira["Jira / Linear"]
        ArgoCD["ArgoCD / Flux"]
    end

    clientLayer -->|"HTTPS + CSP"| securityPerimeter
    securityPerimeter --> coreServices
    coreServices --> agentLayer
    coreServices --> AuditService
    agentLayer --> LLMObserver
    LLMObserver --> llmLayer
    agentLayer -->|"mTLS"| externalTools
    coreServices -->|"Encrypted"| dataLayer
    agentLayer --> dataLayer
    coreServices --> secretsLayer
    dataLayer --> secretsLayer
```

---

## 3. Compliance and Security Architecture (Day 1 Foundation)

This section defines the security and compliance controls that are baked into every layer of the platform from the first commit. Controls are designed to be **framework-agnostic**: implement once, map to SOC 2, ISO 27001, HIPAA, GDPR, SOX, PCI DSS, and FedRAMP simultaneously.

### 3.1 Encryption -- Data in Transit

| Layer | Mechanism | Implementation |
|---|---|---|
| Client to API Gateway | **TLS 1.3** (minimum TLS 1.2) | cert-manager with Let's Encrypt (cloud) or customer-provided CA (on-prem) |
| Service-to-service (internal) | **mTLS** (mutual TLS) | Istio service mesh or Linkerd; every pod has a sidecar that enforces mutual authentication |
| API to external integrations | **TLS 1.2+** | Connector SDK enforces TLS; rejects plaintext connections |
| WebSocket connections | **WSS** (WebSocket Secure) | Piggybacks on the same TLS certificates as HTTPS |
| Slack bot communication | **HTTPS** (Slack API enforces this) | Slack's request signing verified on every incoming webhook |
| Database connections | **TLS** | PostgreSQL `sslmode=verify-full`, Redis `--tls-port`, Neo4j `bolt+s://` |

**Cipher suites**: Only AEAD ciphers (AES-256-GCM, ChaCha20-Poly1305). No CBC, no RC4, no 3DES.

### 3.2 Encryption -- Data at Rest

| Data Store | Mechanism | Key Management |
|---|---|---|
| PostgreSQL | **TDE** (Transparent Data Encryption) via `pgcrypto` + filesystem encryption (LUKS/dm-crypt on-prem, cloud KMS for managed) | Vault transit engine or cloud KMS (AWS KMS, GCP CMEK, Azure Key Vault) |
| Redis | **Encrypted filesystem** (Redis does not support native TDE) | LUKS on-prem; encrypted EBS/PD in cloud |
| Neo4j | **Filesystem encryption** (LUKS / cloud disk encryption) | Same KMS as above |
| Qdrant | **Filesystem encryption** | Same KMS as above |
| Object storage (reports, backups) | **AES-256 server-side encryption** | S3 SSE-KMS / GCS CMEK / MinIO + Vault on-prem |
| Kubernetes Secrets | **Encrypted etcd** + Vault CSI driver | Vault with auto-unseal |

**Key rotation**: Automated via Vault. Encryption keys rotated every 90 days. Old keys retained for decryption only. Key rotation events are audit-logged.

### 3.3 Encryption -- Application-Level (Column/Field)

For regulated data (PHI, PII, financial records), application-level encryption is applied **on top of** TDE:

```python
class SensitiveField:
    """Encrypts specific columns before they reach the database.
    Even a database dump is useless without Vault access."""

    @staticmethod
    async def encrypt(plaintext: str, context: str) -> str:
        return await vault_client.transit_encrypt("tenant-key", plaintext, context)

    @staticmethod
    async def decrypt(ciphertext: str, context: str) -> str:
        return await vault_client.transit_decrypt("tenant-key", ciphertext, context)
```

Fields requiring application-level encryption: API tokens, customer credentials for connectors, PII fields (email, name if stored), PHI data, financial identifiers.

### 3.4 Immutable Audit Trail

Every action in the platform produces an audit event. These are **append-only** and **tamper-evident**.

```python
class AuditEvent:
    id: UUID
    timestamp: datetime          # UTC, nanosecond precision
    actor_type: str              # "user", "agent", "system"
    actor_id: str                # User ID or Agent ID
    action: str                  # "deployment.triggered", "approval.granted", etc.
    resource_type: str           # "pipeline", "service", "secret", etc.
    resource_id: str
    outcome: str                 # "success", "failure", "denied"
    metadata: dict               # Action-specific details
    confidence_score: float      # For agent actions
    ip_address: str
    session_id: str
    hash_chain: str              # SHA-256 hash of previous event + this event (tamper detection)
```

Storage: Dedicated append-only PostgreSQL table with `hash_chain` column forming a blockchain-like integrity chain. Periodically checkpointed to immutable object storage (S3 Glacier / MinIO with Object Lock).

Satisfies: SOC 2 CC7.2, SOX Section 404, HIPAA 164.312(b), ISO 27001 A.12.4, GDPR Article 30.

### 3.5 Data Classification Engine

All data flowing through the platform is tagged with a classification level:

| Classification | Description | Handling Rules | Examples |
|---|---|---|---|
| **PUBLIC** | No restrictions | Standard encryption | Dashboard metrics, public docs |
| **INTERNAL** | Business-sensitive | Encrypted, access-logged | Agent configs, pipeline definitions |
| **CONFIDENTIAL** | Regulated/sensitive | Encrypted + field-level encryption, restricted access | API keys, credentials, cost data |
| **RESTRICTED** | Highly regulated (PHI, PII, financial) | Encrypted + field-level + masking in logs + data residency enforced | Patient data, financial records, personal info |

The `DataClassifier` service auto-tags data on ingestion using regex patterns (SSN, credit card, email) and LLM-assisted classification for unstructured content. Tags propagate through the system and enforce handling rules at every layer (API responses redact RESTRICTED fields for non-privileged users, logs mask CONFIDENTIAL+ data).

### 3.6 PII Detection and Handling

| Capability | Implementation | Compliance Mapping |
|---|---|---|
| **PII detection** | Microsoft Presidio (open source, self-hosted) | GDPR Art. 5, HIPAA 164.514 |
| **PII masking in logs** | Structured logging middleware strips/masks detected PII before writing | SOC 2 CC6.1 |
| **Right to erasure** | Data Subject Request (DSR) workflow: locates all PII for a subject across all stores, deletes/anonymizes | GDPR Art. 17 |
| **Consent management** | Consent records stored per data subject; processing gated on valid consent | GDPR Art. 6, Art. 7 |
| **Data minimization** | Agents are instructed to collect only what is necessary; retention policies auto-purge | GDPR Art. 5(1)(c) |

### 3.7 GDPR-Specific Controls

| GDPR Requirement | Platform Implementation |
|---|---|
| **Data residency** | Deployment config specifies allowed regions; data never leaves the configured geography. On-prem deployment guarantees this by default. |
| **Right to access (Art. 15)** | DSR workflow exports all data associated with a subject in machine-readable format |
| **Right to erasure (Art. 17)** | DSR workflow: cascading delete across Postgres, Neo4j, Qdrant, Redis, backups (with retention hold exceptions) |
| **Data portability (Art. 20)** | Export API produces JSON/CSV bundles of all customer data |
| **Breach notification (Art. 33)** | Automated breach detection alerts; pre-drafted notification templates; 72-hour SLA tracking |
| **DPIA (Art. 35)** | Documented Data Protection Impact Assessments for each agent type; templates maintained in `/docs/compliance/dpias/` |
| **Data Processing Records (Art. 30)** | Auto-generated from audit trail; exportable on demand |

### 3.8 HIPAA-Specific Controls (Healthcare Customers)

| HIPAA Requirement | Platform Implementation |
|---|---|
| **PHI isolation** | Separate encrypted database schema or dedicated Postgres instance for PHI workloads; row-level security enforced |
| **Access controls (164.312(a))** | Unique user IDs, emergency access procedure, automatic logoff, encryption |
| **Audit controls (164.312(b))** | Immutable audit trail (Section 3.4) with specific PHI access logging |
| **Transmission security (164.312(e))** | mTLS + TLS 1.3 (Section 3.1) |
| **BAA readiness** | Business Associate Agreement template; platform is designed so customer's PHI never leaves their environment |
| **Minimum necessary rule** | Agents only access the minimum data required for a task; enforced via ABAC policies |

### 3.9 SOX-Specific Controls (Finance Customers)

| SOX Requirement | Platform Implementation |
|---|---|
| **Separation of duties** | Agents that propose changes cannot approve them; distinct roles for propose/approve/execute |
| **Change management** | Every infrastructure/code change via agents is logged with before/after state, approver, timestamp |
| **Access reviews** | Quarterly access review reports auto-generated; stale permissions flagged |
| **Immutable audit trail** | Section 3.4 -- hash-chained, checkpointed to immutable storage |

### 3.10 Network Security and Zero Trust

```mermaid
graph LR
    subgraph publicZone ["Public Zone"]
        WAF["WAF (ModSecurity / Cloud WAF)"]
    end

    subgraph dmz ["DMZ"]
        Gateway["API Gateway (Traefik)"]
        RateLimit["Rate Limiter"]
    end

    subgraph appZone ["Application Zone (K8s Namespace)"]
        API["FastAPI Services"]
        Agents["Agent Runtime"]
    end

    subgraph dataZone ["Data Zone (Isolated Namespace)"]
        DB["Databases"]
        VaultNode["Vault"]
    end

    publicZone -->|"TLS 1.3"| dmz
    dmz -->|"mTLS"| appZone
    appZone -->|"mTLS + NetworkPolicy"| dataZone
```

- **Kubernetes NetworkPolicies**: Default-deny ingress/egress. Explicit allow rules per service pair.
- **Service mesh (Istio/Linkerd)**: Automatic mTLS, traffic encryption, authorization policies.
- **WAF**: OWASP Top 10 protection, bot detection, request body inspection.
- **Rate limiting**: Per-user, per-API-key, per-IP. Configurable thresholds.
- **Egress control**: Agents can only reach whitelisted external endpoints (customer tools). No unrestricted internet access.

### 3.11 API Security

| Control | Implementation |
|---|---|
| **Authentication** | OAuth 2.0 / OIDC via Keycloak; API keys for service-to-service |
| **Authorization** | OPA (Open Policy Agent) for fine-grained policy decisions at every API endpoint |
| **Input validation** | Pydantic v2 strict mode; all inputs validated and sanitized |
| **Output filtering** | Response middleware strips fields the caller is not authorized to see |
| **Rate limiting** | Token bucket per user/API key; configurable per endpoint |
| **CORS** | Strict origin whitelist; no wildcard origins |
| **CSP headers** | `Content-Security-Policy`, `X-Frame-Options`, `X-Content-Type-Options`, `Strict-Transport-Security` |
| **Request signing** | HMAC-SHA256 for webhook endpoints (Slack, GitHub) |
| **API versioning** | `/api/v1/` prefix; deprecated endpoints return sunset headers |
| **OpenAPI spec** | Auto-generated, security schemes documented, published to customers |

### 3.12 Secrets Management

**HashiCorp Vault** is the single source of truth for all secrets across the platform:

| Secret Type | Vault Engine | Rotation |
|---|---|---|
| Database credentials | `database` secrets engine (dynamic credentials) | Every 24 hours (auto) |
| API keys (customer connectors) | `kv` v2 secrets engine (encrypted at rest) | Customer-controlled; platform reminds on expiry |
| TLS certificates | `pki` secrets engine + cert-manager | Auto-rotated 30 days before expiry |
| Encryption keys | `transit` secrets engine | 90-day rotation; old versions retained for decryption |
| Agent tokens (inter-service) | `approle` auth method | Short-lived tokens (1 hour TTL), auto-renewed |

On-prem: Vault deployed in HA mode within the customer's K8s cluster with auto-unseal via cloud KMS or Shamir's secret sharing.

### 3.13 Compliance Evidence Collection

The platform auto-collects evidence for audits, reducing manual work for certification:

| Evidence Type | Source | Storage |
|---|---|---|
| Access logs | Keycloak + API audit trail | Immutable audit log |
| Change records | Agent action logs with before/after state | Append-only Postgres + object storage |
| Encryption verification | Vault audit log, TLS certificate inventory | Vault audit backend |
| Vulnerability scans | Security Agent + Trivy reports | Report engine (scheduled) |
| Access reviews | RBAC role assignments, last-login timestamps | Compliance dashboard |
| Incident response records | Monitoring Agent incident lifecycle | Knowledge graph + audit log |
| Backup verification | Automated backup-restore tests | Compliance dashboard |

---

## 4. Deployment Models (On-Prem, Cloud, Hybrid, Air-Gapped)

The platform must deploy identically in any environment. This is achieved through a **Kubernetes-native, Helm-first architecture** with environment-specific value overlays.

### 4.1 Deployment Modes

```mermaid
graph TB
    subgraph onPrem ["On-Premises"]
        OP_K8s["Customer K8s Cluster"]
        OP_Vault["Vault (Local)"]
        OP_LLM["Llama 3.1 (Local GPU)"]
        OP_Data["All Data Local"]
        OP_Note["Zero external network calls possible"]
    end

    subgraph cloudMode ["Cloud (Managed)"]
        CL_K8s["EKS / GKE / AKS"]
        CL_Vault["Vault or Cloud KMS"]
        CL_LLM["OpenAI / Anthropic API"]
        CL_Data["Cloud-managed DBs"]
        CL_Note["Customer selects region"]
    end

    subgraph hybridMode ["Hybrid"]
        HY_K8s["On-Prem K8s for data plane"]
        HY_Control["Cloud for control plane"]
        HY_LLM["LLM calls via private link or local"]
        HY_Data["Sensitive data stays on-prem"]
        HY_Note["Best of both worlds"]
    end
```

### 4.2 Deployment Configuration Matrix

| Concern | On-Premises | Cloud | Hybrid |
|---|---|---|---|
| **Kubernetes** | Customer-managed (kubeadm, Rancher, OpenShift) | Managed (EKS, GKE, AKS) | Mixed |
| **LLM Inference** | Llama 3.1 70B via vLLM on local GPUs | OpenAI / Anthropic APIs | On-prem for sensitive; cloud for non-sensitive |
| **Secrets** | Vault (Shamir unseal or HSM) | Vault + Cloud KMS auto-unseal | Vault (hybrid unseal) |
| **Databases** | Self-hosted PostgreSQL, Redis, Neo4j, Qdrant | Cloud-managed (RDS, ElastiCache, etc.) or self-hosted in K8s | Data-plane DBs on-prem; metadata in cloud |
| **TLS Certificates** | Customer CA or internal PKI via Vault | Let's Encrypt + cert-manager | Mixed CA |
| **Object Storage** | MinIO (S3-compatible, self-hosted) | S3 / GCS / Azure Blob | MinIO on-prem + cloud bucket for cold storage |
| **Container Registry** | Harbor (self-hosted) | ECR / GCR / ACR | Harbor mirroring cloud registry |
| **Ingress** | NGINX / Traefik on bare metal or VM LB | Cloud ALB/NLB + Traefik | On-prem LB + cloud LB |
| **Monitoring** | Prometheus + Grafana (self-hosted) | Same, or customer's existing Datadog/New Relic | Same |
| **Air-gapped mode** | Full support -- no internet required after initial image pull | N/A | Partial -- data plane air-gapped, control plane connected |

### 4.3 Helm Chart Architecture

```
infra/helm/
  aiops-platform/              # Umbrella chart
    Chart.yaml
    values.yaml                # Defaults
    values-onprem.yaml         # On-prem overrides
    values-aws.yaml            # AWS-specific overrides
    values-gcp.yaml            # GCP-specific overrides
    values-azure.yaml          # Azure-specific overrides
    values-airgapped.yaml      # No external network
    charts/
      api-gateway/
      orchestrator/
      auth/
      agents/
      knowledge-graph/
      vector-store/
      vault/
      monitoring/
      compliance/
```

Single `helm install` deploys the entire platform. Feature gates in `values.yaml` control which sub-charts are deployed.

### 4.4 Air-Gapped Deployment (Defence / Government)

For FedRAMP, ITAR, or classified environments:
- All container images pre-pulled and loaded into an internal Harbor registry
- LLM inference runs entirely on local GPUs (Llama 3.1 via vLLM) -- no external API calls
- Vault uses Shamir's Secret Sharing (no cloud KMS dependency)
- All open-source dependencies vendored (no `pip install` or `npm install` at deploy time)
- Embedding model runs locally (nomic-embed-text or similar)
- Signed container images (Cosign/Sigstore) verified at deployment

### 4.5 Third-Party Software: Deployment Mode Compatibility

| Software | On-Prem | Cloud | Notes |
|---|---|---|---|
| PostgreSQL | Self-hosted | RDS / Cloud SQL / Azure DB | Helm sub-chart included |
| Redis | Self-hosted | ElastiCache / Memorystore | Helm sub-chart included |
| Neo4j | Self-hosted | Neo4j Aura or self-hosted on cloud K8s | Community Edition for on-prem |
| Qdrant | Self-hosted | Self-hosted on cloud K8s or Qdrant Cloud | Helm sub-chart included |
| Vault | Self-hosted (HA mode) | HCP Vault or self-hosted | Helm sub-chart included |
| Keycloak | Self-hosted | Self-hosted on cloud K8s | Helm sub-chart included |
| MinIO | Self-hosted (S3 replacement) | Not needed (use native S3/GCS) | Conditional sub-chart |
| Harbor | Self-hosted (registry) | Not needed (use ECR/GCR) | For air-gapped only |
| vLLM | Self-hosted (GPU node) | Not needed (use API) | For on-prem LLM inference |
| Istio/Linkerd | Self-hosted | Self-hosted on cloud K8s | Service mesh for mTLS |

---

## 5. Technology Stack (Specific Versions and Justifications)

### 5.1 Frontend

| Component | Technology | Justification |
|---|---|---|
| Framework | **Next.js 15** (App Router, RSC) | SSR for SEO-less dashboard perf, server actions, great DX |
| Language | **TypeScript 5.5+** | Type safety across the full stack |
| Styling | **Tailwind CSS v4** + CSS custom properties | CSS variables enable runtime theming per customer |
| Component Library | **Shadcn/ui** (headless, copy-paste) | Fully customizable, no vendor lock-in, accessible by default |
| State Management | **Zustand** (client), **TanStack Query** (server) | Lightweight, scalable, good cache invalidation |
| Real-time | **Socket.io** client | Live agent activity feed, approval notifications |
| Charts | **Recharts** | Composable, responsive, good for dashboards |
| Forms | **React Hook Form + Zod** | Performant forms with schema-first validation |
| Mobile | **PWA** (responsive design first) | No native app needed initially; `next-pwa` for installability |

### 5.2 Backend

| Component | Technology | Justification |
|---|---|---|
| API Framework | **Python 3.12+ / FastAPI** | Async-first, Pydantic integration, best AI/ML ecosystem |
| ORM | **SQLAlchemy 2.0 + Alembic** | Mature, async support, migration management |
| Task Queue | **Celery 5 + Redis** as broker | Distributed task execution for agents, retries, scheduling |
| WebSockets | **FastAPI WebSocket** | Real-time agent status, live feed |
| Validation | **Pydantic v2** | Shared models between API and agent layer |
| Background Jobs | **APScheduler** or **Celery Beat** | Scheduled scans, cost reports, health checks |

### 5.3 AI / Agent Layer

| Component | Technology | Justification |
|---|---|---|
| Agent Orchestration | **LangGraph** (v0.2+) | Stateful, cyclic agent graphs with checkpointing and human-in-the-loop built-in |
| LLM Abstraction | **LiteLLM** | Unified interface to 100+ LLM providers, fallback routing, cost tracking |
| Tool Use | **LangChain Tools** | Rich ecosystem of pre-built tool integrations |
| Embeddings | **OpenAI text-embedding-3-small** (cloud) / **nomic-embed-text** (on-prem) | Best quality/cost ratio |
| RAG Framework | **LangChain + Qdrant** | Retrieval-augmented generation for customer-specific knowledge |

### 5.4 Databases

| Database | Use Case | License / Cost |
|---|---|---|
| **PostgreSQL 16** | Primary relational store: users, orgs, audit logs, agent configs, approvals, LLM interaction logs | Free (open source) |
| **Redis 7** | Cache, pub/sub for real-time events, Celery broker, session store | Free (open source) |
| **Neo4j 5 Community** | Knowledge graph: service dependencies, incident patterns, runbook relationships | Free (Community) or $65K+/yr (Enterprise) |
| **Qdrant** | Vector store for RAG: embeddings of runbooks, docs, past incidents | Free (open source, self-hosted) |

### 5.5 Infrastructure and Deployment

| Component | Technology | Notes |
|---|---|---|
| Containerization | **Docker** | All services containerized; images signed with Cosign |
| Orchestration | **Kubernetes** (via Helm charts) | Customer deploys via Helm; supports EKS, GKE, AKS, OpenShift, bare-metal |
| Dev Environment | **Docker Compose** | Single-command local dev setup |
| IaC | **Terraform** modules (optional) | For customers who want managed cloud deployment |
| Ingress | **Traefik** or **NGINX Ingress** | API gateway, TLS termination, rate limiting |
| Secrets | **HashiCorp Vault** (primary) | Dynamic secrets, transit encryption, PKI, auto-rotation |
| Service Mesh | **Istio** or **Linkerd** | Automatic mTLS between all services, traffic policies |
| Certificate Management | **cert-manager** | Auto-provision and rotate TLS certs from Vault PKI or Let's Encrypt |
| Container Registry | **Harbor** (on-prem) or cloud-native | Image scanning (Trivy integrated), RBAC, replication |
| Object Storage | **MinIO** (on-prem) or S3/GCS/Azure Blob | For reports, backups, audit log archival; encrypted with KMS |

### 5.6 Authentication, Authorization, and Policy

| Component | Technology | Notes |
|---|---|---|
| Identity Provider | **Keycloak 24** | Free, open source. SAML 2.0, OIDC, LDAP, MFA, social login, brute-force protection |
| API Auth | **JWT** (RS256) via Keycloak | Stateless, verifiable tokens; short-lived (15 min) + refresh tokens |
| RBAC Engine | **Custom (Casbin-inspired)** | Roles: Super Admin, Admin, Operator, Viewer; per-agent and per-task permissions |
| Policy Engine | **OPA (Open Policy Agent)** | Fine-grained authorization decisions at API level; policies as code (Rego) |
| MFA | **Keycloak TOTP / WebAuthn** | Enforced for Admin+ roles; configurable per customer |
| Session Management | **Keycloak** + **Redis** | Configurable idle timeout, absolute timeout, concurrent session limits |

### 5.7 Security Tooling

| Component | Technology | License / Cost |
|---|---|---|
| Container scanning | **Trivy** | Free (Apache 2.0) |
| PII detection | **Microsoft Presidio** | Free (MIT) |
| Policy enforcement | **OPA / Gatekeeper** | Free (Apache 2.0) |
| Runtime security | **Falco** | Free (Apache 2.0) |
| Image signing | **Cosign (Sigstore)** | Free (Apache 2.0) |
| SAST (for platform itself) | **Semgrep** | Free tier available; Team plan ~$40/developer/mo |
| Dependency scanning | **Dependabot / Renovate** | Free |
| WAF | **ModSecurity** (on-prem) or **AWS WAF / Cloud Armor** (cloud) | ModSecurity: Free; Cloud WAF: ~$5/rule/month |

### 5.8 Observability (Platform Self-Monitoring)

| Component | Technology |
|---|---|
| Tracing | **OpenTelemetry SDK** (all services instrumented) |
| Metrics | **Prometheus** |
| Dashboards | **Grafana** (internal ops) |
| Logging | **Structured JSON logs** -> **Loki** or ELK |
| Log sanitization | Custom middleware: PII/secrets stripped before log emission |
| Audit logging | Immutable append-only store (see Section 3.4) |
| Load testing | **k6** or **Locust** (Phase 2: validate sizing and perf targets) |

---

## 6. Monorepo Structure

```
aiops-platform/
  apps/
    web/                    # Next.js dashboard
    slack-bot/              # Slack Bolt app (Python)
    cli/                    # CLI tool (Python/Click)
  packages/
    ui/                     # Shared UI components (Shadcn/ui based)
    theme-engine/           # CSS variable-based theming system
    shared-types/           # TypeScript types shared between frontend packages
  services/
    api-gateway/            # FastAPI main API
    orchestrator/           # Agent orchestration engine (LangGraph)
    auth/                   # Keycloak config + RBAC middleware + OPA policies
    connectors/             # Connector hub: each connector is a plugin
      # --- Phase 1 (6 connectors) ---
      github/
      gitlab/
      kubernetes/
      prometheus/
      pagerduty/
      slack/
      # --- Phase 2 (14 connectors) ---
      bitbucket/
      aws/
      gcp/
      azure/
      terraform/
      datadog/
      grafana/
      opsgenie/
      jira/
      linear/
      argocd/
      jenkins/
      trivy/
      vault-external/       # Customer's existing Vault instance
      # --- Phase 3 (11 connectors) ---
      pulumi/
      flux/
      circleci/
      snyk/
      confluence/
      notion/
      kubecost/
      sonarqube/
      teams/                # Microsoft Teams
      spinnaker/
      newrelic/
    agents/
      cicd/                 # CI/CD Pipeline Agent
      infrastructure/       # Infrastructure provisioning agent
      monitoring/           # Monitoring and Incident Response agent
      security/             # Security scanning and compliance agent
      cost/                 # Cost optimization agent
      documentation/        # Auto-documentation agent
      testing/              # Test strategy and execution agent
      release/              # Release orchestration agent
    knowledge-graph/        # Neo4j interaction layer
    vector-store/           # Qdrant RAG service
    report-engine/          # Report generation service
    confidence-scorer/      # Confidence scoring service
    approval-engine/        # Human-in-the-loop workflow engine
    feature-gate/           # Module enable/disable system
    audit-service/          # Immutable audit trail (append-only, hash-chained)
    compliance-engine/      # Compliance dashboard, evidence collection, DSR workflows
    data-classifier/        # PII detection (Presidio), data classification, masking
    secrets-manager/        # Vault integration layer, key rotation, dynamic credentials
    llm-observer/           # LLM interaction logging, cost tracking, prompt inspector
  policies/
    opa/                    # OPA Rego policies (authz, data access, agent permissions)
    network/                # K8s NetworkPolicy manifests
    falco/                  # Falco runtime security rules
  infra/
    docker/                 # Dockerfiles for all services
    helm/                   # Helm umbrella chart + sub-charts
      aiops-platform/
        values.yaml         # Defaults
        values-onprem.yaml  # On-prem overrides
        values-aws.yaml     # AWS overrides
        values-gcp.yaml     # GCP overrides
        values-azure.yaml   # Azure overrides
        values-airgapped.yaml # Air-gapped overrides
        charts/             # Sub-charts per service
    terraform/              # Optional Terraform for cloud infra provisioning
    docker-compose.yml      # Local dev environment
    docker-compose.secure.yml # Local dev with TLS + Vault
  docs/
    architecture/
    api/
    runbooks/
    compliance/
      soc2-controls.md
      iso27001-controls.md
      hipaa-controls.md
      gdpr-controls.md
      dpias/                # Data Protection Impact Assessments per agent
      evidence-catalog.md
    operations/
      sizing-guide.md       # Capacity planning and resource requirements
      deployment-runbook.md # Step-by-step per deployment mode
      upgrade-guide.md      # Versioning, helm upgrade, migration, rollback
      customer-onboarding.md # Team effort, roles, prerequisites
      connector-access-matrix.md # Per-connector credential types and scopes
  scripts/                  # Dev scripts, seed data, migration helpers
  turbo.json                # Turborepo config
  package.json              # Root workspace
  pyproject.toml            # Python workspace (uv/poetry)
```

---

## 7. Agent Architecture (Deep Dive)

### 7.1 Agent Operating Modes

Every agent operates in one of three modes, configurable per agent and per environment:

```mermaid
stateDiagram-v2
    [*] --> Advisory
    Advisory --> Supervised: Promoted by Admin
    Supervised --> Autonomous: Promoted by Admin
    Autonomous --> Supervised: Demoted
    Supervised --> Advisory: Demoted
```

| Mode | Behavior | When to Use |
|---|---|---|
| **Advisory** | Agent observes, analyzes, and generates recommendations but takes **zero actions**. All suggestions are posted to the dashboard and Slack as proposals. | Default for all new agents. Used during initial onboarding for trust-building. |
| **Supervised** | Agent proposes actions, which are **always queued for human approval** regardless of confidence score. Confidence thresholds are informational only. | After customer has validated Advisory recommendations for 1-2 weeks. |
| **Autonomous** | Full operation. Confidence thresholds determine auto-execute vs. approval-required (see Section 7.3). | After customer has validated Supervised actions in production. |

Default: new agents start in **Advisory mode**. Customer promotes to Supervised, then Autonomous, per environment. Production environments may remain in Supervised mode indefinitely by customer policy.

### 7.2 Agent Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Planning: Task Received
    Planning --> ConfidenceCheck: Plan Generated
    ConfidenceCheck --> Executing: Score >= Threshold AND Autonomous Mode
    ConfidenceCheck --> Recommending: Advisory Mode
    ConfidenceCheck --> AwaitingApproval: Supervised Mode OR Score < Threshold
    Recommending --> Idle: Recommendation Posted
    AwaitingApproval --> Executing: Human Approved
    AwaitingApproval --> Idle: Human Rejected
    Executing --> Reporting: Task Complete
    Executing --> Rollback: Failure Detected
    Rollback --> Reporting: Rollback Complete
    Reporting --> MemoryUpdate: Report Generated
    MemoryUpdate --> Idle: Knowledge Graph Updated
```

### 7.3 Confidence Scoring System

Each agent action receives a confidence score (0.0 - 1.0) based on:
- **Historical success rate** of similar actions (from knowledge graph)
- **Complexity score** of the change (files touched, blast radius)
- **Environment risk weight** (prod = high, staging = medium, dev = low)
- **Model self-reported confidence** (LLM logprobs / chain-of-thought analysis)
- **Recency of similar successful execution** (decay function)

Thresholds (configurable per customer, only effective in Autonomous mode):
- **>= 0.85**: Auto-execute, log for audit
- **0.60 - 0.84**: Execute with notification to Slack channel
- **0.30 - 0.59**: Queue for human approval
- **< 0.30**: Reject and escalate to human with explanation

### 7.4 Rollback Mechanics

Detailed rollback strategy per agent when executing actions in Supervised or Autonomous mode:

| Agent | Failure Detection | Rollback Strategy | Timeout |
|---|---|---|---|
| **CI/CD Agent** | Build failure exit code, test failure | Re-trigger previous passing build; revert PR merge if applicable | 30 min |
| **Infrastructure Agent** | Terraform plan/apply error, health check failure | `terraform destroy` on new resources or `terraform apply` with previous state | 15 min |
| **Monitoring Agent** | N/A (read-only triage) | No rollback needed; escalate to human if auto-triage incorrect | -- |
| **Release Agent** | K8s health checks fail (readiness/liveness), canary error rate exceeds threshold | Abort canary, scale previous ReplicaSet to 100%; ArgoCD rollback to previous revision | 10 min |
| **Security Agent** | Vault secret rotation causes auth failures in dependent services | Re-issue previous secret version, notify affected services | 5 min |
| **Cost Agent** | N/A (recommendations only in Phase 2) | No rollback needed; downsizing actions require human approval | -- |
| **Documentation Agent** | N/A (generates docs, no destructive actions) | Revert document to previous version in VCS | -- |
| **Testing Agent** | N/A (generates/runs tests, non-destructive) | No rollback needed | -- |

General rollback protocol:
1. Detect failure (health check, error rate, timeout)
2. Capture current state as evidence (before/after snapshot)
3. Execute rollback action
4. Emit audit event with before/after/rollback state
5. Notify via Slack and dashboard
6. Update knowledge graph with failure pattern (so confidence scoring learns)

### 7.5 Agent Definitions

| Agent | Capabilities | Key Connectors | Phase |
|---|---|---|---|
| **CI/CD Agent** | Trigger/monitor builds, analyze failures, suggest fixes, optimize pipeline configs | GitHub, GitLab, Jenkins, CircleCI, ArgoCD | Phase 1 |
| **Infrastructure Agent** | Provision/scale resources, manage IaC, drift detection, auto-remediation | Terraform, Pulumi, AWS/GCP/Azure, Kubernetes | Phase 2 |
| **Monitoring and Incident Agent** | Detect anomalies, correlate alerts, auto-triage, run playbooks, post-mortem generation | Prometheus, Datadog, Grafana, PagerDuty, OpsGenie | Phase 1 |
| **Security Agent** | Scan for vulnerabilities, enforce policies, audit configs, rotate secrets | Trivy, Snyk, Vault, AWS Security Hub, OPA | Phase 2 |
| **Cost Agent** | Identify waste, rightsize recommendations, reserved instance planning, budget alerts | AWS Cost Explorer, GCP Billing, Azure Cost Mgmt, Kubecost | Phase 2 |
| **Documentation Agent** | Auto-generate docs from changes, update runbooks, create ADRs | Confluence, Notion, GitHub Wiki, Markdown repos | Phase 2 |
| **Testing Agent** | Suggest test strategies, generate test cases, analyze coverage, detect flaky tests | Jest, Pytest, Cypress, SonarQube | Phase 2 |
| **Release Agent** | Coordinate releases, canary/blue-green orchestration, rollback decisions | ArgoCD, Flux, Spinnaker, K8s API | Phase 2 |

---

## 8. Connector/Plugin Architecture

### 8.1 Connector Interface

Each connector follows a standardized interface:

```python
class BaseConnector(ABC):
    """All connectors implement this interface."""

    @abstractmethod
    async def authenticate(self, credentials: dict) -> bool: ...

    @abstractmethod
    async def health_check(self) -> ConnectorHealth: ...

    @abstractmethod
    async def list_capabilities(self) -> list[Capability]: ...

    @abstractmethod
    async def execute(self, action: str, params: dict) -> ActionResult: ...

    @abstractmethod
    async def subscribe_events(self, event_type: str, callback: Callable) -> None: ...
```

Connectors are loaded dynamically at runtime. Customers enable only what they need. New connectors can be added as Python packages without redeploying the core platform.

### 8.2 Connector Access Matrix

Every connector requires specific credentials with minimum-scope permissions. This table is the source of truth for what access the customer must grant:

| Connector | Credential Type | Minimum Scope | Used By Agent(s) |
|---|---|---|---|
| **GitHub / GitLab / Bitbucket** | PAT or OAuth App | Repo read/write, webhook create/delete, Actions read/trigger | CI/CD, Documentation, Release |
| **Jenkins** | API token + user | Job read/trigger, build log read | CI/CD |
| **Kubernetes** | ServiceAccount (kubeconfig) | Per-namespace RBAC: get/list/watch pods, deployments, services, events; create/patch for Infra Agent only | Monitoring, Infrastructure, Release |
| **AWS** | IAM Role (assume-role preferred) | ReadOnly for Cost Agent; resource-scoped write for Infra Agent | Infrastructure, Cost, Security |
| **GCP** | Service Account (Workload Identity) | Same pattern as AWS | Infrastructure, Cost, Security |
| **Azure** | Service Principal | Same pattern as AWS | Infrastructure, Cost, Security |
| **Terraform Cloud** | API token | Workspace read; run create for Infra Agent | Infrastructure |
| **Prometheus** | API endpoint (no auth or basic auth) | Query API read | Monitoring |
| **Datadog** | API key + app key | Metrics read, events read | Monitoring |
| **PagerDuty / OpsGenie** | API token | Incident read/write, acknowledge, add notes | Monitoring |
| **Jira / Linear** | API token | Project read, issue create/update | Documentation, CI/CD |
| **Slack** | Bot token (OAuth) | Chat write, reactions, interactive messages | All agents (via approval engine) |
| **ArgoCD / Flux** | API token or kubeconfig | Application read, sync trigger | Release, CI/CD |
| **Trivy** | CLI (no API needed) | Runs as sidecar; needs image pull access | Security |
| **Snyk** | API token | Project read, test trigger | Security |
| **Vault (customer's existing)** | AppRole or token | Read secrets at specified paths | Any agent needing customer secrets |
| **Confluence / Notion** | API token | Space/page read/write | Documentation |
| **Kubecost** | API endpoint (no auth) | Cost data read | Cost |
| **SonarQube** | API token | Project read, quality gate read | Testing |
| **Microsoft Teams** | Bot registration (Azure AD) | Chat write, adaptive cards | All agents (via approval engine) |

### 8.3 Connector Phased Build Plan

| Phase | Connectors (count) | Connectors |
|---|---|---|
| **Phase 1** | 6 | GitHub, GitLab, Kubernetes, Prometheus, PagerDuty, Slack |
| **Phase 2** | 14 | Bitbucket, AWS, GCP, Azure, Terraform, Datadog, Grafana, OpsGenie, Jira, Linear, ArgoCD, Jenkins, Trivy, Vault-external |
| **Phase 3** | 11 | Pulumi, Flux, CircleCI, Snyk, Confluence, Notion, Kubecost, SonarQube, Teams, Spinnaker, New Relic |

---

## 9. Knowledge Graph Schema (Neo4j)

```mermaid
graph LR
    Service["Service"] -->|depends_on| Service
    Service -->|deployed_on| Infra["Infrastructure"]
    Service -->|monitored_by| Monitor["Monitor"]
    Service -->|owned_by| Team["Team"]
    Incident["Incident"] -->|affects| Service
    Incident -->|resolved_by| Runbook["Runbook"]
    Incident -->|similar_to| Incident
    Deployment["Deployment"] -->|targets| Service
    Deployment -->|triggered_by| Pipeline["Pipeline"]
    Pipeline -->|uses| ConnectorNode["Connector"]
    AgentAction["AgentAction"] -->|performed_on| Service
    AgentAction -->|executed_by| Agent["Agent"]
    AgentAction -->|resulted_in| Outcome["Outcome"]
```

Per-customer knowledge graph that learns:
- Service dependency maps
- Incident patterns and resolution paths
- Deployment success/failure correlations
- Cost trends per service/team
- Common failure modes and their fixes

---

## 10. Human-in-the-Loop Workflow

```mermaid
sequenceDiagram
    participant Agent
    participant ApprovalEngine as Approval Engine
    participant Dashboard as Web Dashboard
    participant SlackBot as Slack Bot
    participant Human

    Agent->>ApprovalEngine: Request approval (action + confidence score)
    ApprovalEngine->>Dashboard: Add to approval queue
    ApprovalEngine->>SlackBot: Send approval request with context
    SlackBot->>Human: Interactive message with Approve/Reject/Modify
    Human->>SlackBot: Clicks Approve
    SlackBot->>ApprovalEngine: Approval received
    ApprovalEngine->>Agent: Execute action
    Agent->>ApprovalEngine: Report result
    ApprovalEngine->>Dashboard: Update activity feed
    ApprovalEngine->>SlackBot: Notify result
```

---

## 11. Access Control Design

### 11.1 User Roles (RBAC)

| Role | Dashboard | Agents | Approvals | Settings | Connectors | Users |
|---|---|---|---|---|---|---|
| **Super Admin** | Full | Full | Full | Full | Full | Full |
| **Admin** | Full | Full | Full | Read/Write | Read/Write | Read |
| **Operator** | Full | Execute | Approve/Reject | Read | Read | None |
| **Viewer** | Read-only | View logs | View only | None | None | None |

### 11.2 Agent-Level Permissions (ABAC)

Each agent or task can be scoped with:
- **Operating mode**: Advisory, Supervised, or Autonomous (per environment)
- **Allowed environments**: prod, staging, dev
- **Allowed actions**: read-only, read-write, execute
- **Allowed resources**: specific services, namespaces, repositories
- **Time windows**: maintenance windows, business hours only
- **Required approvers**: minimum approval count, specific roles

---

## 12. Theming and Customization System

**Design flexibility note**: The visual design -- including fonts, color palette, spacing, border radii, and overall aesthetic -- is expected to evolve over the project lifecycle. The architecture is explicitly built to accommodate this: **every visual property is a runtime-configurable token, not a hardcoded value**. Changing the entire look-and-feel of the platform requires zero code changes and zero redeployment -- only a database update to the customer theme record or a Tailwind/CSS variable override. Font families, color schemes, spacing scales, and component styles can be swapped wholesale at any point without touching component logic.

The UI uses CSS custom properties (variables) at the `:root` level, stored per-customer in the database:

```typescript
interface CustomerTheme {
  primaryColor: string;       // e.g., "#1E40AF"  -- subject to change
  secondaryColor: string;
  accentColor: string;
  neutralScale: string;       // e.g., "slate" | "zinc" | "gray" -- Tailwind neutral palette
  fontFamily: string;         // e.g., "Inter, sans-serif" -- subject to change
  fontFamilyMono: string;     // e.g., "JetBrains Mono, monospace"
  fontSize: string;           // base font size scale factor
  logoUrl: string;
  faviconUrl: string;
  borderRadius: string;       // e.g., "8px" -- subject to change
  spacing: string;            // compact | default | relaxed
  darkMode: boolean;
  customCSS?: string;         // optional CSS overrides (Enterprise)
}
```

At page load, the API returns the customer's theme config, which is injected as CSS variables. Shadcn/ui components inherit these variables automatically. This requires zero redeployment for branding changes.

Implementation constraints to preserve future flexibility:
- **No hardcoded colors**: every color reference in components uses Tailwind semantic tokens (`bg-primary`, `text-muted-foreground`) that resolve to CSS variables, never raw hex values
- **No hardcoded fonts**: all `font-family` declarations use CSS variables (`var(--font-sans)`, `var(--font-mono)`)
- **No hardcoded spacing/radii**: border-radius and spacing use Tailwind theme tokens that map to CSS variables
- **Component-level style isolation**: Shadcn/ui components are copied into the project (`packages/ui/`), so any component's visual style can be updated without fighting an external library
- **Dark mode parity**: every color token has a light and dark variant; dark mode is not an afterthought
- **Theme preview**: the `/settings/theme` page includes a live preview panel so admins can see changes before saving

---

## 13. Module / Feature Gate System

Each feature is a module that can be toggled per customer (subscription tier):

```python
MODULES = {
    "cicd_agent":       {"tier": "starter", "default": True},
    "infra_agent":      {"tier": "pro",     "default": False},
    "monitoring_agent": {"tier": "starter", "default": True},
    "security_agent":   {"tier": "enterprise", "default": False},
    "cost_agent":       {"tier": "pro",     "default": False},
    "knowledge_graph":  {"tier": "pro",     "default": False},
    "slack_app":        {"tier": "starter", "default": True},
    "report_engine":    {"tier": "pro",     "default": False},
    "custom_theming":   {"tier": "enterprise", "default": False},
    "sso_saml":         {"tier": "enterprise", "default": False},
}
```

The `FeatureGate` service checks module availability at both API and UI levels. Disabled modules are not loaded into memory (true modularity, not just hidden UI).

---

## 14. Third-Party Software: Cost Matrix

### 14.1 Core Platform

| Software | Purpose | License | Cost |
|---|---|---|---|
| **PostgreSQL 16** | Primary database (TDE enabled) | Open source | Free |
| **Redis 7** | Cache, queue broker (TLS enabled) | Open source (BSD) | Free |
| **Neo4j Community 5** | Knowledge graph | GPLv3 | Free (Enterprise: ~$65K/yr if needed) |
| **Qdrant** | Vector store | Apache 2.0 | Free (self-hosted) |
| **Keycloak 24** | Identity/auth/SSO/MFA | Apache 2.0 | Free |
| **LangGraph** | Agent orchestration | MIT | Free |
| **LiteLLM** | LLM routing | MIT | Free |
| **OpenAI API** | LLM (cloud mode) | Commercial | ~$2.50-$10/1M input tokens (GPT-4o) |
| **Anthropic API** | LLM (cloud mode) | Commercial | ~$3-$15/1M input tokens (Claude 3.5 Sonnet) |
| **Llama 3.1 70B** | LLM (on-prem/air-gapped mode) | Meta License | Free (requires GPU: ~$2-5/hr cloud GPU) |
| **Docker** | Containerization | Apache 2.0 | Free |
| **Kubernetes** | Orchestration | Apache 2.0 | Free (hosting costs vary) |
| **Traefik** | API Gateway / Ingress | MIT | Free (Enterprise: from $600/yr) |
| **Prometheus** | Metrics | Apache 2.0 | Free |
| **Grafana** | Dashboards | AGPLv3 | Free (self-hosted) |
| **Slack API** | Bot integration | Commercial | Free (standard features) |
| **Turborepo** | Monorepo build | MIT | Free |

### 14.2 Security and Compliance Stack

| Software | Purpose | License | Cost |
|---|---|---|---|
| **HashiCorp Vault** | Secrets, encryption keys, PKI, dynamic credentials | BSL (source available) | Free (self-hosted); Enterprise: ~$0.03/hr per node |
| **OPA (Open Policy Agent)** | Fine-grained authorization, policy-as-code | Apache 2.0 | Free |
| **OPA Gatekeeper** | K8s admission control (enforce policies on deployments) | Apache 2.0 | Free |
| **Istio** or **Linkerd** | Service mesh (mTLS, traffic policies) | Apache 2.0 | Free |
| **cert-manager** | Automated TLS certificate lifecycle | Apache 2.0 | Free |
| **Trivy** | Container image vulnerability scanning | Apache 2.0 | Free |
| **Falco** | Runtime security monitoring (anomaly detection in containers) | Apache 2.0 | Free |
| **Microsoft Presidio** | PII detection and anonymization | MIT | Free |
| **Cosign (Sigstore)** | Container image signing and verification | Apache 2.0 | Free |
| **Semgrep** | SAST for platform codebase | LGPL 2.1 | Free tier; Team: ~$40/dev/mo |
| **MinIO** | S3-compatible object storage (on-prem) | AGPLv3 | Free (Enterprise: ~$10K/yr) |
| **Harbor** | Container registry (on-prem, air-gapped) | Apache 2.0 | Free |
| **ModSecurity** | WAF (on-prem) | Apache 2.0 | Free |
| **vLLM** | Local LLM serving (on-prem/air-gapped) | Apache 2.0 | Free (GPU hardware required) |

### 14.3 Estimated Cost Per Customer Deployment

| Deployment Mode | Monthly Estimate | Notes |
|---|---|---|
| **Cloud (small)** | $500-$2,000 | Managed K8s + LLM API costs + managed DBs |
| **Cloud (enterprise)** | $3,000-$10,000 | HA deployment, higher LLM volume, dedicated resources |
| **On-prem (no GPU)** | $0 software | All open-source; hardware is customer's; uses cloud LLM APIs ($200-2K/mo) |
| **On-prem (with GPU)** | $0 software | Fully air-gapped capable; GPU hardware cost is customer's |
| **Hybrid** | $1,000-$5,000 | Mix of cloud services and on-prem data plane |

---

## 15. Data Requirements and Data Governance

### 15.1 No Pre-Training Required
The platform uses pre-trained LLMs via API (cloud mode) or pre-trained open-weight models (on-prem). No custom model training is needed at launch.

### 15.2 Data Collected at Runtime (Per Customer)
- **Runbooks and documentation** (ingested into vector store for RAG)
- **Incident history** (from PagerDuty/OpsGenie, stored in knowledge graph)
- **Deployment history** (from CI/CD tools, stored in knowledge graph)
- **Infrastructure topology** (discovered via K8s API, cloud APIs)
- **Cost data** (from cloud billing APIs)
- **Agent action logs** (every decision and outcome, used for confidence scoring)
- **LLM interaction logs** (prompts, responses, token counts, costs -- see Section 17)
- **Audit events** (every action, every access, immutable)

### 15.3 Data Residency and Sovereignty

| Deployment Mode | Data Location | LLM Data Handling |
|---|---|---|
| **On-prem** | All data stays within customer's physical/virtual boundary | Local LLM (Llama) -- zero data leaves premises |
| **Cloud** | Customer selects region at deployment time; data stays in that region | Cloud LLM APIs -- data sent to provider (covered by provider's DPA) |
| **Hybrid** | Sensitive data on-prem; metadata/non-sensitive in cloud | Sensitive queries routed to local LLM; non-sensitive to cloud API |
| **Air-gapped** | Fully isolated, no network egress | Local LLM only |

For cloud LLM usage: platform sends only the minimum context needed. No customer credentials, PII, or PHI are included in LLM prompts. A **prompt sanitizer** strips sensitive content before it reaches the LLM API. Customers can configure a deny-list of data categories that must never be sent externally.

### 15.4 Data Retention and Lifecycle

| Data Type | Default Retention | Configurable | Deletion Method |
|---|---|---|---|
| Audit logs | 7 years (regulatory minimum) | Yes (min 1 year) | Auto-archived to immutable cold storage after active period |
| Agent action logs | 2 years | Yes | Soft delete -> hard purge after retention window |
| LLM interaction logs | 90 days | Yes | Auto-purged; metadata (hash, tokens, cost) retained in audit trail |
| Knowledge graph data | Indefinite (learning data) | Yes | Anonymization or full deletion via DSR workflow |
| Vector embeddings | Tied to source document lifecycle | Yes | Deleted when source document is deleted |
| Session data (Redis) | 24 hours | Yes | Auto-eviction |
| Reports | 1 year | Yes | Auto-archived to object storage |
| Backups | 90 days | Yes | Auto-purged; immutable backups in cold storage for compliance |

All retention policies are enforced by a **Retention Policy Engine** (Celery Beat scheduled job) that runs nightly.

### 15.5 Future Fine-Tuning (Phase 3+)
- Fine-tune smaller models on accumulated agent action logs for faster, cheaper inference
- Train classification models for incident categorization
- Train anomaly detection models on customer-specific metrics
- **All training data is per-customer, never cross-customer** (strict data isolation)
- On-prem customers: fine-tuning happens locally; no data leaves the environment

---

## 16. Report Generation

Reports are generated by a dedicated service that queries across all data stores:

| Report Type | Content | Format |
|---|---|---|
| **Agent Performance** | Actions taken, success rate, avg confidence, time saved | PDF, CSV, Dashboard widget |
| **Task Summary** | Per-task breakdown: what was done, outcome, duration | PDF, Slack digest |
| **Org-Wide Overview** | Total cost saved, incidents auto-resolved, deployments automated, DORA metrics | PDF, Executive dashboard |
| **Incident Post-Mortem** | Auto-generated timeline, root cause, actions taken, recommendations | Markdown, PDF |
| **Cost Optimization** | Savings realized, recommendations pending, trend analysis | PDF, CSV |
| **LLM Usage** | Token consumption, cost per agent/model, latency trends | Dashboard widget, CSV |
| **Compliance Evidence** | Audit trail summary, access reviews, encryption verification, vulnerability scans | PDF (for auditors) |

---

## 17. LLM Observability

Every LLM interaction is captured for debugging, trust-building, cost tracking, and compliance. All prompts pass through the `LLM Observer` service before reaching the LLM router.

### 17.1 Captured Fields

| Field | Description | Storage |
|---|---|---|
| `request_id` | Unique ID linking to parent agent action | Audit trail |
| `model` | Which model was used (e.g., gpt-4o, llama-3.1-70b) | Audit trail |
| `prompt_hash` | SHA-256 hash of the sanitized prompt | Audit trail (7-year retention) |
| `prompt_text` | Full sanitized prompt (after PII/credential stripping) | `llm_interactions` table (90-day retention) |
| `response_text` | Full LLM response | `llm_interactions` table (90-day retention) |
| `input_tokens` | Token count for the prompt | Audit trail |
| `output_tokens` | Token count for the response | Audit trail |
| `cost_usd` | Calculated cost for this call (via LiteLLM cost tracking) | Audit trail |
| `latency_ms` | End-to-end LLM call duration | Audit trail |
| `confidence_derived` | Confidence score derived from this response | Audit trail |

### 17.2 Dashboard Features

- **LLM cost dashboard**: daily/weekly/monthly cost per agent, per model, org-wide
- **Prompt inspector**: view the exact prompt/response for any agent action (Admin+ only, access is itself audit-logged)
- **Token usage trends**: per-agent token consumption over time, anomaly detection for unexpected spikes
- **Model performance comparison**: latency and confidence distribution per model (useful for tuning the LLM router fallback chain)

### 17.3 Storage and Retention

The `llm_interactions` table has its own retention policy (default 90 days, configurable) since it is high-volume. The audit trail retains the metadata (prompt hash, token count, cost, model, latency) for the full 7-year compliance retention. This means: after 90 days, you can still see *that* an LLM call was made, how much it cost, and which agent action it served, but you cannot see the full prompt/response text.

---

## 18. Capacity Planning and Sizing Guide

Resource requirements per deployment size. **All numbers are estimates to be validated by load testing in Phase 2.**

### 18.1 Compute Resources

| Deployment Size | Workload Profile | K8s Nodes | CPU (total) | RAM (total) | Storage | GPU |
|---|---|---|---|---|---|---|
| **Evaluation / POC** | Single VM, Docker Compose | 1 VM | 8 vCPU | 32 GB | 100 GB SSD | Not required |
| **Small Production** | Up to 50 services, 5 agents | 3 nodes | 12 vCPU | 48 GB | 200 GB SSD | Not required |
| **Medium Production** | Up to 200 services, 8 agents, HA | 5-7 nodes | 40-56 vCPU | 160-224 GB | 500 GB SSD | Optional (1x A100 for local LLM) |
| **Large / Enterprise** | 500+ services, all agents, HA, local LLM | 10+ nodes | 80+ vCPU | 320+ GB | 1+ TB SSD | 1-2x A100 80GB for vLLM HA |

### 18.2 Database Sizing (Per Customer)

| Database | Small (50 services) | Medium (200 services) | Large (500+ services) | Growth Rate |
|---|---|---|---|---|
| **PostgreSQL** | 5 GB | 20 GB | 50 GB | ~10 GB/year per 100 agent actions/day |
| **Neo4j** | 1 GB | 5 GB | 15 GB | ~2 GB/year per 100 services |
| **Qdrant** | 500 MB | 2 GB | 5 GB | ~2 GB per 100K embedded documents |
| **Redis** | 512 MB | 2 GB | 4 GB | Bounded (cache eviction) |

### 18.3 Network Bandwidth

- Internal (inter-service): ~100 Mbps sustained for medium deployment
- External (LLM API calls, connector traffic): ~10-50 Mbps depending on agent activity
- WebSocket (dashboard real-time): ~1 Mbps per 100 concurrent users

---

## 19. Performance and Scalability Targets

Quantifiable targets to be validated by load testing (k6 / Locust) in Phase 2.

| Metric | Target | Scaling Mechanism |
|---|---|---|
| **API throughput** | 2,000 req/s per API gateway pod (FastAPI, 4 uvicorn workers) | Horizontal Pod Autoscaler (HPA) |
| **Concurrent dashboard users** | 200 per WebSocket server pod | Multiple pods behind load balancer |
| **Agent concurrency** | 1 Celery worker per agent instance; default 8 concurrent | Add worker pods via HPA |
| **LLM latency (cloud APIs)** | 5s p95 | LiteLLM fallback routing; timeout + retry |
| **LLM latency (local vLLM)** | 10s p95 (70B model) | GPU scaling; smaller model fallback |
| **Audit log write throughput** | 1,000 events/second sustained | PostgreSQL append-only with batch inserts; partitioned table |
| **Knowledge graph query** | 100ms p95 for 2-hop traversals on 10K-node graph | Neo4j indexing; query optimization |
| **Dashboard page load** | 2s p95 (initial), 500ms p95 (subsequent, cached) | Next.js SSR + CDN (cloud); Redis cache |
| **Approval round-trip** | < 30s from Slack click to agent execution | WebSocket push; no polling |

---

## 20. Customer Deployment Runbook

### 20.1 Prerequisites

| Deployment Mode | Requirements |
|---|---|
| **All modes** | Helm 3.12+, `kubectl` access, DNS entry for the platform, TLS certificate (or CA for self-signed) |
| **Docker Compose (POC)** | VM with 8 vCPU, 32 GB RAM, 100 GB SSD; Docker 24+, Docker Compose v2 |
| **Kubernetes (Production)** | K8s 1.27+; at least 3 nodes; PV provisioner for persistent storage; Ingress controller |
| **Air-gapped** | Harbor registry pre-loaded with images; GPU node with NVIDIA drivers + nvidia-container-toolkit; no internet required |

### 20.2 Deployment Timeline

| Scenario | Duration | Steps |
|---|---|---|
| **POC / Evaluation** | 1-2 days | Provision VM -> pull images -> `docker-compose up` -> configure 1-2 connectors -> seed demo data -> walkthrough |
| **Production Pilot** | 1-2 weeks | Provision K8s cluster -> `helm install` -> configure Vault -> SSO integration -> onboard pilot team -> connect first tools -> verify audit trail -> run agents in Advisory mode |
| **Full Production** | 4-6 weeks | Phase rollout: staging first -> agent-by-agent enablement -> Advisory -> Supervised promotion -> confidence threshold tuning -> production cutover -> Autonomous promotion |
| **Air-Gapped / Defence** | 6-8 weeks | Image mirroring to Harbor -> GPU provisioning -> Vault Shamir ceremony -> network validation -> security review -> same phased agent rollout as above |

### 20.3 Rollback / Uninstall

- **Docker Compose**: `docker-compose down -v` removes all containers and volumes
- **Kubernetes**: `helm uninstall aiops-platform` removes all resources; PVCs retained by default for data recovery; `--cleanup` flag for full removal
- **Partial rollback**: individual agents can be disabled via Feature Gate without uninstalling the platform

---

## 21. Customer Onboarding -- Team Effort and Access Requirements

### 21.1 Team Effort Matrix

| Customer Role | Effort (POC) | Effort (Production) | Responsibilities |
|---|---|---|---|
| **Platform / Infra Engineer** | 4-8 hours | 2-3 days | Provision infrastructure, install Helm chart, configure networking/firewall, GPU setup (if on-prem LLM) |
| **DevOps Lead** | 2-4 hours | 1-2 days | Configure connectors (provide API tokens), define approval policies, set confidence thresholds, validate agent behavior in Advisory mode |
| **Security / Compliance** | 1-2 hours | 1-2 days | Review security architecture doc, approve network policies, configure SSO/LDAP, sign off on data handling, review DPIA |
| **IT Admin** | 1 hour | 2-4 hours | Install Slack app in workspace, configure SSO provider (SAML/OIDC), create DNS entries |
| **Ongoing (post-deploy)** | -- | 2-4 hours/month | Apply platform updates (`helm upgrade`), review agent performance reports, tune policies and confidence thresholds, promote agents between operating modes |

### 21.2 Onboarding Sequence

```mermaid
graph LR
    A["Day 1: Install"] --> B["Day 2-3: Connect Tools"]
    B --> C["Week 1: Advisory Mode"]
    C --> D["Week 2-3: Supervised Mode"]
    D --> E["Week 4+: Autonomous Mode"]
```

1. **Day 1**: Platform installed (Helm or Docker Compose). Keycloak configured with customer's SSO. Slack app installed.
2. **Day 2-3**: Connectors configured with customer-provided credentials. Agents discover services via K8s API and monitoring tools. Knowledge graph begins populating.
3. **Week 1**: All agents run in **Advisory mode**. Customer reviews recommendations. Trust is established.
4. **Week 2-3**: Agents promoted to **Supervised mode**. Customer approves/rejects every action. Confidence scoring calibrated.
5. **Week 4+**: Well-performing agents promoted to **Autonomous mode** (starting with staging, then production).

---

## 22. Platform Upgrade and Versioning Strategy

### 22.1 Versioning

- **Semantic versioning**: `MAJOR.MINOR.PATCH`
  - MAJOR: breaking API changes (rare, quarterly at most)
  - MINOR: new features, new agents, new connectors (monthly)
  - PATCH: bug fixes, security patches (weekly)

### 22.2 Upgrade Process

```bash
# Standard upgrade
helm upgrade aiops-platform ./aiops-platform --values values-customer.yaml

# Canary upgrade (enterprise)
helm upgrade aiops-platform ./aiops-platform --set agents.canary.enabled=true
# Verify agent pods, then complete rollout
helm upgrade aiops-platform ./aiops-platform --set agents.canary.enabled=false
```

- Database migrations run automatically via **init containers** (Alembic for Postgres, custom scripts for Neo4j schema changes).
- API versions are preserved for at least **2 major releases**. Deprecated endpoints return `Sunset` and `Deprecation` headers.
- Down-migrations are tested as part of CI, enabling safe rollback via `helm rollback aiops-platform <revision>`.

### 22.3 Upgrade Constraints

| Upgrade Type | Skip Versions? | Downtime? | Notes |
|---|---|---|---|
| **Patch** | Yes (can skip patches) | Zero downtime (rolling update) | Hot-fixes and security patches |
| **Minor** | No (apply sequentially) | Zero downtime (rolling update) | Migrations may depend on previous minor |
| **Major** | No (apply sequentially) | Possible brief downtime (~5 min) | Schema migrations, API version bumps |

### 22.4 Customer Communication

- Release notes published with each Helm chart version (auto-generated from conventional commits)
- Slack bot notification to the admin channel 1 week before scheduled minor/major updates
- Security patches released immediately with advisory

---

## 23. Phase 1 MVP -- Detailed Scope (Weeks 1-10)

### Week 1-2: Foundation (Security-First)
- Initialize monorepo (Turborepo + Python workspace)
- Set up Docker Compose for local dev (Postgres, Redis, Neo4j, Qdrant, Vault, Keycloak)
- **Docker Compose secure variant** with TLS on all connections from Day 1
- FastAPI skeleton with health checks, CORS, error handling, **security headers middleware** (CSP, HSTS, X-Frame-Options)
- Next.js skeleton with Tailwind, Shadcn/ui, basic layout
- Keycloak setup with 4 default roles + MFA for admin roles
- **Vault setup**: transit engine for field encryption, KV for secrets, AppRole auth for services
- **Audit log schema**: append-only table with hash-chain, API middleware that emits audit events
- **LLM observer schema**: `llm_interactions` table, LiteLLM callback integration
- CI pipeline (GitHub Actions) with **Trivy image scanning** and **Semgrep SAST**

### Week 3-4: Core Platform
- User auth flow (login, JWT RS256, role middleware, **session timeout**)
- **OPA integration**: basic authorization policies for API endpoints
- Agent runtime engine (LangGraph-based, single agent execution, **Advisory/Supervised/Autonomous mode support**)
- **Phase 1 connectors**: GitHub, GitLab, Kubernetes, Prometheus, PagerDuty, Slack -- **TLS enforced on all outbound connections**
- Activity feed API + real-time WebSocket push (WSS)
- **Secrets manager service**: all connector credentials stored/retrieved via Vault
- **Structured logging with PII-safe middleware**: logs are sanitized before emission
- **LLM observer service**: captures all LLM calls with tokens, cost, latency

### Week 5-6: First Two Agents
- **CI/CD Agent** (Advisory mode): Trigger builds, parse logs, suggest fixes for failures
- **Monitoring/Incident Agent** (Advisory mode): Ingest Prometheus alerts, correlate, auto-triage
- Confidence scoring v1 (simplified: model confidence + environment weight)
- Human-in-the-loop approval engine (API + dashboard queue)
- **Every agent action produces an audit event** with actor, action, resource, outcome, confidence

### Week 7-8: Dashboard + Slack
- Dashboard pages: Agent status, Activity feed, Approval queue, Basic metrics, **Audit log viewer**, **LLM cost widget**
- Slack bot: @mention for deploy, status check, approve/reject actions
- Mobile-responsive layout (Tailwind breakpoints)
- **CSP headers configured**: no inline scripts, strict source policies

### Week 9-10: Polish + Demo + Deployment Installer + Docs
- Knowledge graph v1 (service dependency map, basic incident patterns)
- Basic reporting (agent activity summary)
- End-to-end demo scenario: commit -> CI failure -> agent detects -> suggests fix -> human approves -> redeploy
- **Helm chart v1**: single `helm install` deploys entire platform to any K8s cluster
- **values-onprem.yaml** and **values-aws.yaml** overlays (first two deployment profiles)
- **Docker Compose installer**: for customers who want to evaluate without K8s
- Documentation:
  - Architecture overview and security architecture doc
  - **Sizing guide** (draft, based on estimates -- Section 18)
  - **Deployment runbook** (Docker Compose + Helm -- Section 20)
  - **Customer onboarding checklist** (team roles, access requirements -- Section 21)
  - **Connector access matrix** (Phase 1 connectors -- Section 8.2)
  - Compliance control mapping (draft)

### MVP Deliverables
- Working web dashboard with live agent activity, audit log viewer, LLM cost widget
- 2 functional agents (CI/CD + Monitoring) in Advisory mode, promotable to Supervised/Autonomous
- Slack bot with deploy and approval commands
- Human approval workflow (dashboard + Slack)
- Basic RBAC (4 roles) with OPA policy enforcement
- **TLS on all connections** (internal and external)
- **Vault-managed secrets** (no plaintext credentials anywhere)
- **Immutable audit trail** from Day 1
- **LLM observability** (prompt logging, token tracking, cost dashboard)
- **Structured, PII-safe logging**
- 6 connectors (GitHub, GitLab, Kubernetes, Prometheus, PagerDuty, Slack)
- Docker Compose for single-command local setup (plain and secure variants)
- Helm chart v1 for K8s deployment (on-prem and AWS profiles)
- **Container images scanned and signed**
- **Operations documentation**: sizing guide, deployment runbook, onboarding checklist, connector access matrix

---

## 24. Phase 2 and Phase 3 -- Milestones

### Phase 2 (Weeks 11-22)

**Connectors (Weeks 11-14)**:
- Build 14 additional connectors: Bitbucket, AWS, GCP, Azure, Terraform, Datadog, Grafana, OpsGenie, Jira, Linear, ArgoCD, Jenkins, Trivy, Vault-external

**Agents (Weeks 11-16)**:
- All remaining agents: Infrastructure, Security, Cost, Documentation, Testing, Release
- Agent Supervised/Autonomous mode promotion workflows
- OPA policy engine maturity: full ABAC policies for agents

**Features (Weeks 17-22)**:
- Knowledge graph maturity, full RBAC with ABAC, confidence scoring v2, report engine, granular permissions
- Data classification engine, PII detection/masking (Presidio)
- **Load testing suite** (k6/Locust): validate sizing guide and performance targets
- **Update sizing guide** with validated numbers from load testing

**Compliance (Weeks 20-22)**:
- Compliance dashboard, automated evidence collection
- Data residency controls, retention policy engine
- GDPR Data Subject Request workflows (access, erasure, portability)
- Prompt sanitizer: strip sensitive data from LLM prompts; configurable deny-lists
- Separation of duties enforcement
- K8s NetworkPolicies (default-deny), Falco runtime rules

### Phase 3 (Weeks 23-36)

**Connectors (Weeks 23-28)**:
- Build 11 additional connectors: Pulumi, Flux, CircleCI, Snyk, Confluence, Notion, Kubecost, SonarQube, Teams, Spinnaker, New Relic

**Enterprise Features**:
- SSO/SAML, theming engine, module marketplace
- **Platform upgrade/versioning strategy GA** (Section 22): canary upgrades, automated release notes, Slack notifications

**Compliance / Certification**:
- SOC 2 Type II preparation: control documentation, evidence automation, readiness assessment
- ISO 27001 ISMS: policies, risk register, statement of applicability
- HIPAA BAA readiness: PHI isolation mode, enhanced audit logging, BAA template
- SOX controls: change management audit reports, separation-of-duties verification reports
- Air-gapped deployment mode: Harbor registry, vendored dependencies, Shamir-unsealed Vault, local LLM
- FIPS 140-2 crypto (for FedRAMP): BoringSSL or FIPS-validated Go crypto in service mesh
- Penetration test: external pentest, remediate findings before GA
- Third-party security audit: code audit of agent execution engine and approval workflows
- Disaster recovery testing: documented and automated DR procedures, RTO/RPO targets met

**AI / Model**:
- Fine-tuning pipeline for customer-specific models (on-prem, per-customer data isolation)

---

## 25. Key Architectural Decisions Summary

1. **Python over Go for backend**: AI/ML ecosystem is Python-first; LangGraph, LangChain, and all agent tooling is Python-native. Performance-critical paths (API gateway) use async FastAPI which handles thousands of concurrent connections.

2. **LangGraph over CrewAI/AutoGen**: LangGraph provides explicit state machines with checkpointing, human-in-the-loop primitives, and cycle support -- critical for DevOps workflows that need deterministic control flow with AI decision-making.

3. **LiteLLM for LLM routing**: Abstracts away provider differences, enables fallback chains (try Claude, fall back to GPT-4o, fall back to local Llama), and provides built-in cost tracking per request. Also critical for deployment mode flexibility: cloud mode routes to APIs, on-prem mode routes to local vLLM.

4. **Keycloak over Auth0/Clerk**: Fully self-hosted (critical for on-prem and air-gapped deployments), supports SAML/OIDC/LDAP/MFA, and is free. Auth0/Clerk are SaaS-only, which violates on-prem requirements.

5. **Neo4j over plain SQL for knowledge graph**: Service dependency mapping, incident correlation, and "what services are affected if X goes down" queries are inherently graph problems. SQL would require expensive recursive CTEs.

6. **Shadcn/ui over Material UI**: Components are copied into the project (not imported from node_modules), giving full control for per-customer theming without fighting library constraints.

7. **Monorepo over polyrepo**: Shared types between frontend and backend, atomic changes across services, simplified CI, and easier onboarding for new developers.

8. **Vault over K8s Secrets alone**: K8s Secrets are base64-encoded (not encrypted by default), do not support dynamic credentials, rotation, or transit encryption. Vault is the industry standard for regulated environments and is required for SOC 2, HIPAA, and PCI DSS.

9. **OPA over custom authorization logic**: OPA provides a declarative, auditable, testable policy language (Rego). Policies can be version-controlled, reviewed in PRs, and automatically mapped to compliance controls. Custom if/else logic in code is unauditable.

10. **Helm-first over Terraform-first for deployment**: Helm charts are Kubernetes-native and work identically on-prem, in cloud, and in air-gapped environments. Terraform requires network access to providers and state management -- useful as an optional add-on but not the primary deployment mechanism.

11. **Compliance-by-architecture over compliance-by-checklist**: Controls are implemented once in code (encryption, audit logging, access control) and automatically satisfy multiple frameworks. This avoids "checkbox compliance" where controls exist on paper but not in practice.

12. **mTLS via service mesh over application-level TLS**: Istio/Linkerd automatically encrypts all inter-service traffic without application code changes. This ensures 100% coverage (no developer can forget to enable TLS on a new service) and satisfies encryption-in-transit requirements for all compliance frameworks.

13. **Single-tenant over multi-tenant**: Required for on-prem/air-gapped deployments, simplifies compliance (independently auditable), eliminates cross-customer data risk, and avoids noisy-neighbor performance issues. Multi-tenant control plane deferred to Phase 4+.

14. **Three-mode agent lifecycle (Advisory/Supervised/Autonomous)**: Enables gradual trust-building during customer onboarding. No customer is forced to let AI act autonomously from day one. This is both a safety feature and a sales feature.

15. **LLM observability as a first-class service**: Every LLM call is logged with prompt, response, tokens, cost, and latency. This provides cost transparency, debuggability, and audit compliance. It is not an afterthought bolted onto logging.

16. **Design tokens over hardcoded styles**: Every visual property (colors, fonts, spacing, radii) is a runtime-configurable CSS variable. The entire look-and-feel can be changed without code modifications or redeployment. This future-proofs the UI against design evolution and enables per-customer theming.

17. **Universal tooltips as a UX standard**: Every interactive element has a descriptive tooltip. This is enforced at the component level via an `<ActionTooltip>` wrapper and validated by a custom ESLint rule. Disabled buttons explain *why* they are disabled. This reduces support burden and makes the RBAC system self-documenting.

---

## 26. UI Architecture and Page Flow

This section defines the complete frontend architecture: every page, navigation flow, button/action mapping, role-based visibility, responsive behavior, and tooltip system.

---

### 26.1 Global Navigation Structure

The application uses a **persistent sidebar + top bar** layout. The sidebar is collapsible and role-aware -- items the user cannot access are either hidden or show a lock icon with a tooltip explaining the required role.

```mermaid
graph TD
    subgraph topBar ["Top Bar (always visible)"]
        OrgSwitcher["Org Switcher (Enterprise)"]
        GlobalSearch["Global Search (Cmd+K)"]
        NotifBell["Notification Bell"]
        UserAvatar["User Avatar + Dropdown"]
    end

    subgraph sidebar ["Sidebar Navigation"]
        NavDashboard["Dashboard"]
        NavAgents["Agents"]
        NavApprovals["Approval Queue (badge count)"]
        NavActivity["Activity Feed"]
        NavConnectors["Connectors"]
        NavKnowledgeGraph["Knowledge Graph"]
        NavReports["Reports"]
        NavLLM["LLM Observability"]
        NavAudit["Audit Logs"]
        NavCompliance["Compliance"]
        NavDivider["--- Settings ---"]
        NavSettings["Platform Settings"]
        NavUsers["User Management"]
        NavOrg["Organization"]
    end
```

#### Sidebar Visibility by Role

| Sidebar Item | Super Admin | Admin | Operator | Viewer |
|---|---|---|---|---|
| Dashboard | Visible | Visible | Visible | Visible |
| Agents | Visible | Visible | Visible | Visible |
| Approval Queue | Visible (badge) | Visible (badge) | Visible (badge) | Visible (no badge) |
| Activity Feed | Visible | Visible | Visible | Visible |
| Connectors | Visible | Visible | Visible (read) | Hidden |
| Knowledge Graph | Visible | Visible | Visible | Visible (read) |
| Reports | Visible | Visible | Visible | Visible (read) |
| LLM Observability | Visible | Visible | Visible | Visible (read) |
| Audit Logs | Visible | Visible | Visible | Visible (read) |
| Compliance | Visible | Visible | Hidden | Hidden |
| Platform Settings | Visible | Visible | Hidden | Hidden |
| User Management | Visible | Visible (read) | Hidden | Hidden |
| Organization | Visible | Visible (read) | Hidden | Hidden |

---

### 26.2 Authentication Flow

```mermaid
flowchart TD
    Start["User visits platform URL"] --> LoginPage["/login -- Login Page"]
    LoginPage -->|"Email + Password"| KeycloakAuth["Keycloak OIDC"]
    LoginPage -->|"SSO/SAML Button (Enterprise)"| SSORedirect["IdP Redirect"]
    SSORedirect --> KeycloakAuth
    KeycloakAuth -->|"MFA Enabled"| MFAPage["/mfa -- TOTP / WebAuthn"]
    KeycloakAuth -->|"MFA Not Required"| JWTIssued["JWT (RS256) Issued"]
    MFAPage -->|"Valid Code"| JWTIssued
    MFAPage -->|"Invalid Code"| MFAPage
    JWTIssued --> FetchTheme["Fetch Customer Theme Config"]
    FetchTheme --> FetchRoles["Fetch User Role + Permissions"]
    FetchRoles --> Dashboard["/dashboard"]

    LoginPage -->|"Forgot Password"| ForgotPW["/forgot-password"]
    ForgotPW -->|"Email Sent"| LoginPage
```

#### Login Page (`/login`) -- Buttons and Actions

- **Sign In** button -- submits credentials to Keycloak
- **Sign in with SSO** button -- redirects to customer's IdP (only visible if `sso_saml` module enabled, Enterprise tier)
- **Forgot Password** link -- navigates to `/forgot-password`
- Customer logo + theme colors applied from stored config

#### Session Management
- JWT access token: 15-minute expiry, auto-refreshed via refresh token
- Idle timeout: configurable (default 30 min) -- shows warning modal at 25 min
- Concurrent session limit: configurable (default 3)
- "Sign Out" in user avatar dropdown -- clears tokens, invalidates session in Keycloak + Redis

---

### 26.3 Page-by-Page Architecture

---

#### 26.3.1 Dashboard (`/dashboard`)

The landing page after login. Provides an at-a-glance overview of the entire platform.

```mermaid
flowchart TD
    subgraph dashboardPage ["/dashboard"]
        MetricCards["Metric Cards Row"]
        AgentHealthGrid["Agent Health Status Grid"]
        LLMCostWidget["LLM Cost Widget"]
        RecentActivity["Recent Activity Feed (mini)"]
        PendingApprovals["Pending Approvals Summary"]
        IncidentTicker["Active Incidents Ticker"]
    end

    MetricCards -->|"Click 'Agents Running'"| AgentsPage["/agents"]
    MetricCards -->|"Click 'Pending Approvals'"| ApprovalsPage["/approvals"]
    MetricCards -->|"Click 'Active Incidents'"| ActivityPage["/activity?filter=incidents"]
    MetricCards -->|"Click 'Deployments Today'"| ActivityPage2["/activity?filter=deployments"]
    AgentHealthGrid -->|"Click any agent card"| AgentDetail["/agents/:id"]
    LLMCostWidget -->|"Click 'View Details'"| LLMPage["/llm"]
    RecentActivity -->|"Click 'View All'"| ActivityFull["/activity"]
    RecentActivity -->|"Click any entry"| ActivityDetail["/activity/:id"]
    PendingApprovals -->|"Click 'Review All'"| ApprovalsPage
    PendingApprovals -->|"Click 'Approve' (inline)"| ApproveAction["Approve API Call"]
```

**Buttons and Actions:**

| Element | Action | Navigates To | Roles That See It |
|---|---|---|---|
| Metric card: "X Agents Running" | Click | `/agents` | All |
| Metric card: "X Pending Approvals" | Click | `/approvals` | All |
| Metric card: "X Active Incidents" | Click | `/activity?filter=incidents` | All |
| Metric card: "X Deployments Today" | Click | `/activity?filter=deployments` | All |
| Agent health card (per agent) | Click | `/agents/:id` | All |
| LLM Cost Widget "View Details" | Click | `/llm` | All |
| Recent Activity "View All" | Click | `/activity` | All |
| Pending Approvals "Review All" | Click | `/approvals` | All |
| Inline "Approve" on pending item | API call | Stays on page, toast confirmation | Operator, Admin, Super Admin |
| Inline "Approve" on pending item | Greyed out | Tooltip: "Viewer role cannot approve" | Viewer |

---

#### 26.3.2 Agents (`/agents`)

Lists all 8 agents with status, mode, and health.

```mermaid
flowchart TD
    subgraph agentsPage ["/agents"]
        AgentFilters["Filters: Status, Mode, Phase"]
        AgentGrid["Agent Cards Grid"]
        AgentCard["Per Agent Card: Name, Status, Mode Badge, Confidence Avg, Last Action"]
    end

    AgentCard -->|"Click card or 'View Details'"| AgentDetailPage["/agents/:id"]
    AgentCard -->|"Click 'Configure' button"| AgentSettingsPage["/agents/:id/settings"]
    AgentCard -->|"Toggle Start/Stop"| StartStopAPI["API: Start/Stop Agent"]
```

**Buttons per Agent Card:**

| Button | Action | Roles | Greyed Out For |
|---|---|---|---|
| "View Details" | Navigate to `/agents/:id` | All | Never |
| "Configure" (gear icon) | Navigate to `/agents/:id/settings` | Super Admin, Admin | Operator (greyed + tooltip), Viewer (hidden) |
| Start/Stop toggle | API call, stays on page | Super Admin, Admin, Operator | Viewer (greyed) |
| Mode badge (Advisory/Supervised/Autonomous) | Visual only, not clickable here | All | -- |

---

#### 26.3.3 Agent Detail (`/agents/:id`)

Deep-dive into a single agent with tabbed interface.

```mermaid
flowchart TD
    subgraph agentDetail ["/agents/:id"]
        Header["Agent Name + Status + Mode Badge"]
        Tabs["Tabs: Overview | Actions | Configuration | Permissions | Logs"]
    end

    subgraph overviewTab ["Overview Tab"]
        AgentMetrics["Confidence Avg, Success Rate, Actions/Day"]
        ModeTimeline["Mode History Timeline"]
        ConnectedTools["Connected Connectors List"]
    end

    subgraph actionsTab ["Actions Tab"]
        ActionsList["Paginated Action History"]
        ActionRow["Per Row: Timestamp, Action, Resource, Confidence, Outcome"]
    end

    subgraph configTab ["Configuration Tab (Admin+)"]
        ModeSelector["Operating Mode Selector"]
        ConfidenceSliders["Confidence Threshold Sliders"]
        EnvCheckboxes["Allowed Environments Checkboxes"]
        ActionScopes["Allowed Actions: Read-Only / Read-Write / Execute"]
        ResourceScopes["Allowed Resources (services, namespaces, repos)"]
        TimeWindows["Time Window Configuration"]
        ApproverConfig["Required Approvers Config"]
        SaveButton["Save Configuration Button"]
    end

    subgraph permissionsTab ["Permissions Tab (Admin+)"]
        ConnectorMatrix["Connector Access Matrix"]
        ResourceACL["Resource-Level ACL"]
        PolicyViewer["OPA Policy Preview (read-only)"]
    end

    ActionRow -->|"Click row"| ActionDetail["Slide-over: Full action context, LLM prompt (if Admin+)"]
    ModeSelector -->|"Change mode"| ConfirmModal["Confirm Mode Change Modal"]
    ConfirmModal -->|"Confirm"| SaveModeAPI["API: Update Agent Mode"]
    ConnectedTools -->|"Click connector"| ConnectorDetail["/connectors/:id"]
    SaveButton -->|"Click"| SaveConfigAPI["API: Save Agent Config"]
```

**This is the primary page where admins control what an agent can and cannot do.**

**Configuration Tab -- Detailed Controls:**

| Control | Description | Who Can Edit | Greyed For |
|---|---|---|---|
| **Operating Mode** dropdown | Advisory / Supervised / Autonomous | Super Admin, Admin | Operator, Viewer |
| **Confidence Thresholds** sliders | Auto-execute (>=0.85), Notify (0.60-0.84), Approval required (0.30-0.59), Reject (<0.30) | Super Admin, Admin | Operator, Viewer |
| **Allowed Environments** checkboxes | Production, Staging, Dev -- which environments this agent can operate in | Super Admin, Admin | Operator, Viewer |
| **Allowed Actions** radio group | Read-Only / Read-Write / Execute -- **this is where read-write access to AI/agents is granted** | Super Admin, Admin | Operator, Viewer |
| **Allowed Resources** multi-select | Specific services, K8s namespaces, Git repos the agent can touch | Super Admin, Admin | Operator, Viewer |
| **Time Windows** scheduler | Maintenance windows, business-hours-only toggles | Super Admin, Admin | Operator, Viewer |
| **Required Approvers** config | Minimum approval count, required role level | Super Admin, Admin | Operator, Viewer |
| **Save Configuration** button | Persists all settings, emits audit event | Super Admin, Admin | Operator, Viewer |
| **Reset to Defaults** button | Reverts to system defaults | Super Admin only | Admin (greyed), Operator, Viewer |

**Permissions Tab -- Agent-to-Connector Access:**

| Control | Description | Who Can Edit | Greyed For |
|---|---|---|---|
| **Connector toggle** per connector | Enable/disable agent access to a specific connector | Super Admin, Admin | Operator, Viewer |
| **Scope selector** per connector | Read / Read-Write / Full for each connector | Super Admin, Admin | Operator, Viewer |
| **Resource filter** per connector | Limit to specific repos, namespaces, projects | Super Admin, Admin | Operator, Viewer |

---

#### 26.3.4 Approval Queue (`/approvals`)

Central place for human-in-the-loop decisions.

```mermaid
flowchart TD
    subgraph approvalsPage ["/approvals"]
        Filters["Filters: Agent, Status, Confidence Range, Date"]
        Tabs2["Tabs: Pending | Approved | Rejected | All"]
        ApprovalList["Approval Request Cards/Rows"]
        ApprovalItem["Per Item: Agent, Action, Resource, Confidence Score, Risk Level, Requested At"]
    end

    ApprovalItem -->|"Click 'View Details'"| DetailSlideOver["Slide-over: Full context, diff, LLM reasoning"]
    ApprovalItem -->|"Click 'Approve'"| ApproveModal["Confirm Approval Modal (optional comment)"]
    ApprovalItem -->|"Click 'Reject'"| RejectModal["Reject Modal (require reason)"]
    ApprovalItem -->|"Click 'Modify'"| ModifyModal["Modify Action Modal (Admin+)"]
    ApproveModal -->|"Confirm"| ExecuteAPI["API: Approve -> Agent Executes -> Audit Event"]
    RejectModal -->|"Confirm"| RejectAPI["API: Reject -> Notify Agent -> Audit Event"]
    ModifyModal -->|"Submit"| ModifyAPI["API: Modify Params -> Re-queue for approval"]
```

**Buttons and Role Behavior:**

| Button | Action | Super Admin | Admin | Operator | Viewer |
|---|---|---|---|---|---|
| "Approve" | Approve action | Active | Active | Active | **Greyed** (tooltip: "Viewers cannot approve") |
| "Reject" | Reject with reason | Active | Active | Active | **Greyed** |
| "Modify" | Edit action params | Active | Active | **Greyed** (tooltip: "Admin required") | **Greyed** |
| "Bulk Approve" (top) | Approve selected | Active | Active | Active | **Greyed** |
| "View Details" | Open slide-over | Active | Active | Active | Active |
| "Export" (CSV) | Download approvals | Active | Active | **Greyed** | **Greyed** |

---

#### 26.3.5 Activity Feed (`/activity`)

Real-time, WebSocket-powered live stream of all platform events.

```mermaid
flowchart TD
    subgraph activityPage ["/activity"]
        LiveToggle["Live / Paused Toggle"]
        Filters3["Filters: Agent, Event Type, Date Range, Outcome"]
        Feed["Event Stream (newest first)"]
        EventRow["Per Event: Timestamp, Actor (User/Agent/System), Action, Resource, Outcome, Confidence"]
    end

    EventRow -->|"Click event"| EventDetail["Event Detail Panel"]
    EventDetail -->|"Click 'View in Audit Log'"| AuditEntry["/audit?id=:eventId"]
    EventDetail -->|"Click 'View Agent'"| AgentDetail2["/agents/:agentId"]
    EventDetail -->|"Click 'View Approval'"| ApprovalDetail["/approvals/:approvalId"]
```

| Button | Action | All Roles |
|---|---|---|
| Live/Paused toggle | Toggle WebSocket stream | All |
| Filter controls | Filter feed | All |
| Click event row | Open detail panel | All |
| "View in Audit Log" | Navigate to audit entry | All |

---

#### 26.3.6 Connectors (`/connectors`)

Manage integrations with external tools.

```mermaid
flowchart TD
    subgraph connectorsPage ["/connectors"]
        ConnectorGrid["Connector Cards Grid"]
        AddButton["'+ Add Connector' Button"]
        ConnCard["Per Card: Name, Type, Status (Connected/Error/Disconnected), Last Sync, Agent Count"]
    end

    AddButton -->|"Click"| AddConnectorWizard["/connectors/new -- Multi-step Wizard"]
    ConnCard -->|"Click card"| ConnectorDetailPage["/connectors/:id"]
    ConnCard -->|"Click 'Test Connection'"| TestAPI["API: Health Check"]
    ConnCard -->|"Click 'Configure'"| ConnectorSettingsPage["/connectors/:id/settings"]

    subgraph addWizard ["/connectors/new -- Add Connector Wizard"]
        Step1["Step 1: Select Connector Type (from available list)"]
        Step2["Step 2: Enter Credentials (stored in Vault)"]
        Step3["Step 3: Configure Scope and Permissions"]
        Step4["Step 4: Map to Agents (which agents can use this)"]
        Step5["Step 5: Test Connection + Save"]
    end

    Step1 --> Step2 --> Step3 --> Step4 --> Step5
```

**Connector Settings Page (`/connectors/:id/settings`)** -- controls what access agents have through this connector:

| Control | Description | Who Can Edit |
|---|---|---|
| **Credentials** section | API tokens, OAuth config (masked, stored in Vault) | Super Admin, Admin |
| **Minimum Scope** display | Shows required permissions (from connector access matrix) | Read-only for all |
| **Agent Mapping** toggles | Which agents can use this connector | Super Admin, Admin |
| **Per-Agent Scope** selectors | Read / Read-Write / Full per agent | Super Admin, Admin |
| **Webhook Configuration** | Incoming webhook URLs for event subscriptions | Super Admin, Admin |
| **Test Connection** button | Runs health check | Super Admin, Admin |
| **Disconnect** button (destructive) | Removes connector | Super Admin only |
| **Rotate Credentials** button | Triggers Vault secret rotation | Super Admin, Admin |

| Button | Super Admin | Admin | Operator | Viewer |
|---|---|---|---|---|
| "+ Add Connector" | Active | Active | **Greyed** | **Hidden** |
| "Configure" | Active | Active | **Greyed** | **Hidden** |
| "Test Connection" | Active | Active | **Greyed** | **Hidden** |
| "View Logs" | Active | Active | Active | **Hidden** |

---

#### 26.3.7 Audit Logs (`/audit`)

Immutable, searchable audit trail.

```mermaid
flowchart TD
    subgraph auditPage ["/audit"]
        SearchBar["Full-text Search"]
        Filters4["Filters: Date Range, Actor Type, Actor ID, Action, Resource, Outcome"]
        AuditTable["Audit Events Table (paginated)"]
        ExportBtn["Export Button"]
        IntegrityBadge["Chain Integrity Verification Badge"]
    end

    AuditTable -->|"Click row"| AuditDetail["Detail Modal: Full metadata, hash chain, IP, session, before/after state"]
    ExportBtn -->|"Click"| ExportModal["Export Modal: Format (CSV/PDF), Date Range, Filters"]
    IntegrityBadge -->|"Click"| IntegrityReport["Hash Chain Verification Report"]
```

| Button | Super Admin | Admin | Operator | Viewer |
|---|---|---|---|---|
| Search / Filter | Active | Active | Active | Active |
| Click row (view detail) | Active | Active | Active | Active |
| "Export" | Active | Active | **Greyed** | **Greyed** |
| "Verify Integrity" | Active | Active | **Greyed** | **Greyed** |
| "View Prompt" (in detail, if LLM action) | Active | Active | **Greyed** | **Greyed** |

---

#### 26.3.8 LLM Observability (`/llm`)

```mermaid
flowchart TD
    subgraph llmPage ["/llm"]
        CostDashboard["Cost Dashboard: Daily/Weekly/Monthly Charts"]
        TokenTrends["Token Usage Trends per Agent/Model"]
        ModelComparison["Model Performance Comparison"]
        PromptInspector["Prompt Inspector Button"]
    end

    CostDashboard -->|"Click agent in chart"| AgentLLMDetail["Filtered: Cost for specific agent"]
    PromptInspector -->|"Click"| PromptInspectorPage["/llm/prompts -- Prompt Inspector"]

    subgraph promptInspector ["/llm/prompts (Admin+ only)"]
        PromptList["List of LLM interactions"]
        PromptRow["Per Row: Agent, Model, Tokens, Cost, Latency"]
        PromptDetail["Click row: Full sanitized prompt + response"]
        AccessWarning["Banner: Access to this page is audit-logged"]
    end

    PromptRow -->|"Click"| PromptDetail
```

| Button | Super Admin | Admin | Operator | Viewer |
|---|---|---|---|---|
| View cost charts | Active | Active | Active | Active (read-only) |
| "Prompt Inspector" | Active | Active | **Greyed** (tooltip: "Admin required -- access is audit-logged") | **Hidden** |
| Export cost data | Active | Active | **Greyed** | **Greyed** |

---

#### 26.3.9 Reports (`/reports`)

```mermaid
flowchart TD
    subgraph reportsPage ["/reports"]
        ReportTypes["Report Type Cards: Agent Performance, Task Summary, Org Overview, Post-Mortem, Cost, LLM Usage, Compliance Evidence"]
        GenerateBtn["'Generate Report' Button"]
        PastReports["Past Reports List (downloadable)"]
        ScheduleBtn["'Schedule Reports' Button"]
    end

    GenerateBtn -->|"Click"| GenerateModal["Modal: Select Type, Date Range, Scope, Format"]
    GenerateModal -->|"Submit"| GenerateAPI["API: Queue Report Generation (Celery)"]
    ScheduleBtn -->|"Click"| SchedulePage["/reports/schedules"]
    PastReports -->|"Click 'Download'"| DownloadFile["Download PDF/CSV"]
    PastReports -->|"Click 'View'"| ReportViewer["In-app Report Viewer"]
```

| Button | Super Admin | Admin | Operator | Viewer |
|---|---|---|---|---|
| "Generate Report" | Active | Active | Active | Active (limited types) |
| "Download" | Active | Active | Active | Active |
| "Schedule Reports" | Active | Active | **Greyed** | **Greyed** |
| Compliance Evidence reports | Active | Active | **Greyed** | **Hidden** |

---

#### 26.3.10 Knowledge Graph (`/knowledge-graph`)

Interactive graph visualization.

- **Pan, zoom, search** controls -- all roles
- **Click node** -- opens detail panel with service info, dependencies, incidents
- **"Edit Relationships"** button -- Super Admin, Admin only (greyed for others)
- **"Export Graph"** button -- Admin+ only

---

#### 26.3.11 Compliance Dashboard (`/compliance`)

```mermaid
flowchart TD
    subgraph compliancePage ["/compliance"]
        FrameworkCards["Framework Cards: SOC2, ISO 27001, GDPR, HIPAA, SOX"]
        ComplianceScore["Overall Compliance Score Gauge"]
        EvidenceStatus["Evidence Collection Status Table"]
        DSRSection["Data Subject Requests (GDPR)"]
        AccessReviews["Access Review Reports"]
    end

    FrameworkCards -->|"Click framework"| FrameworkDetail["/compliance/:framework -- Control Mapping Detail"]
    DSRSection -->|"Click 'New DSR'"| DSRWizard["DSR Wizard: Access / Erasure / Portability"]
    DSRSection -->|"Click existing DSR"| DSRDetail["DSR Status + Actions Taken"]
    AccessReviews -->|"Click 'Generate Review'"| AccessReviewAPI["API: Generate Quarterly Access Review"]
    EvidenceStatus -->|"Click 'Export Evidence'"| EvidenceExport["Export: PDF bundle for auditors"]
```

| Button | Super Admin | Admin | Operator | Viewer |
|---|---|---|---|---|
| View compliance scores | Active | Active | **Hidden** | **Hidden** |
| "New DSR" | Active | Active | **Hidden** | **Hidden** |
| "Export Evidence" | Active | Active | **Hidden** | **Hidden** |
| "Generate Access Review" | Active | **Greyed** | **Hidden** | **Hidden** |

---

#### 26.3.12 Platform Settings (`/settings`)

```mermaid
flowchart TD
    subgraph settingsPage ["/settings"]
        SettingsSidebar["Settings Sub-nav"]
    end

    SettingsSidebar --> General["/settings/general"]
    SettingsSidebar --> Security["/settings/security"]
    SettingsSidebar --> Notifications["/settings/notifications"]
    SettingsSidebar --> Theme["/settings/theme"]
    SettingsSidebar --> FeatureGates["/settings/features"]
    SettingsSidebar --> DataRetention["/settings/retention"]
    SettingsSidebar --> DataResidency["/settings/residency"]
    SettingsSidebar --> APIKeys["/settings/api-keys"]
```

| Sub-page | Content | Super Admin | Admin | Operator | Viewer |
|---|---|---|---|---|---|
| `/settings/general` | Org name, timezone, language | Edit | Edit | **Hidden** | **Hidden** |
| `/settings/security` | MFA enforcement, session timeout, password policy, IP allowlist | Edit | Read | **Hidden** | **Hidden** |
| `/settings/notifications` | Slack channel config, email digest prefs, alert routing | Edit | Edit | **Hidden** | **Hidden** |
| `/settings/theme` | Logo, colors, fonts, dark mode (Enterprise module) | Edit | Edit | **Hidden** | **Hidden** |
| `/settings/features` | Feature gate toggles per module | Edit | Read | **Hidden** | **Hidden** |
| `/settings/retention` | Data retention policies per data type | Edit | Read | **Hidden** | **Hidden** |
| `/settings/residency` | Data residency region configuration | Edit | Read | **Hidden** | **Hidden** |
| `/settings/api-keys` | Create/revoke API keys for programmatic access | Edit | Edit | **Hidden** | **Hidden** |

---

#### 26.3.13 User Management (`/settings/users`)

**This is where users are added and role-based access is assigned.**

```mermaid
flowchart TD
    subgraph userMgmt ["/settings/users"]
        UserTable["Users Table: Name, Email, Role, Last Login, MFA Status, Status"]
        InviteBtn["'Invite User' Button"]
        BulkActions["Bulk Actions Dropdown"]
    end

    InviteBtn -->|"Click"| InviteModal["Invite Modal: Email, Role Selector, Team Assignment"]
    InviteModal -->|"Submit"| InviteAPI["API: Send Invite Email via Keycloak"]
    UserTable -->|"Click user row"| UserDetail["/settings/users/:id"]

    subgraph userDetail ["/settings/users/:id"]
        UserInfo["User Profile: Name, Email, Avatar"]
        RoleSelector["Role Dropdown: Super Admin, Admin, Operator, Viewer"]
        TeamAssignment["Team Assignment Multi-select"]
        MFAStatus["MFA Status + Enforce Toggle"]
        SessionList["Active Sessions List"]
        PermissionsSummary["Effective Permissions Summary (computed from role + team)"]
        ActionButtons["Deactivate | Reset Password | Force Logout"]
    end

    RoleSelector -->|"Change"| ConfirmRoleChange["Confirm Role Change Modal (audit-logged)"]
    ActionButtons -->|"Deactivate"| DeactivateModal["Confirm Deactivation (audit-logged)"]
    ActionButtons -->|"Force Logout"| ForceLogoutAPI["API: Invalidate All Sessions"]
```

| Button | Super Admin | Admin | Operator | Viewer |
|---|---|---|---|---|
| "Invite User" | Active | **Greyed** (tooltip: "Super Admin required") | **Hidden** (page hidden) | **Hidden** |
| Role dropdown (change role) | Active | **Greyed** | **Hidden** | **Hidden** |
| "Deactivate User" | Active | **Greyed** | **Hidden** | **Hidden** |
| "Reset Password" | Active | **Greyed** | **Hidden** | **Hidden** |
| "Force Logout" | Active | Active | **Hidden** | **Hidden** |
| View user list | Active | Active (read-only) | **Hidden** | **Hidden** |
| "Export Users" (CSV) | Active | Active | **Hidden** | **Hidden** |

**Additional Super Admin Constraint**: A Super Admin cannot demote themselves if they are the last Super Admin (prevents lockout).

---

#### 26.3.14 Organization (`/settings/organization`)

```mermaid
flowchart TD
    subgraph orgPage ["/settings/organization"]
        OrgInfo["Organization Profile: Name, Logo, Plan Tier"]
        TeamsSection["Teams List"]
        OrgUnits["Organizational Units (Enterprise)"]
    end

    TeamsSection -->|"Click 'Create Team'"| CreateTeamModal["Modal: Team Name, Members, Service Ownership"]
    TeamsSection -->|"Click team"| TeamDetail["/settings/organization/teams/:id"]

    subgraph teamDetail ["/settings/organization/teams/:id"]
        TeamMembers["Team Members (add/remove)"]
        ServiceOwnership["Owned Services (maps to Knowledge Graph)"]
        TeamAgentPrefs["Agent Notification Preferences"]
    end
```

| Button | Super Admin | Admin | Operator | Viewer |
|---|---|---|---|---|
| Edit org info | Active | **Greyed** | **Hidden** | **Hidden** |
| "Create Team" | Active | Active | **Hidden** | **Hidden** |
| Add/remove team members | Active | Active | **Hidden** | **Hidden** |
| View org info | Active | Active | **Hidden** | **Hidden** |

---

### 26.4 Complete Navigation Flow Diagram

```mermaid
flowchart TD
    Login["/login"] --> Dashboard["/dashboard"]

    Dashboard --> Agents["/agents"]
    Dashboard --> Approvals["/approvals"]
    Dashboard --> Activity["/activity"]
    Dashboard --> LLM["/llm"]

    Agents --> AgentDetail["/agents/:id"]
    AgentDetail --> AgentConfig["/agents/:id/settings"]
    AgentDetail --> ConnectorDetail["/connectors/:id"]
    AgentDetail --> ActionDetail["Action Slide-over"]

    Approvals --> ApprovalDetail["Approval Slide-over"]
    ApprovalDetail --> AgentDetail

    Activity --> AuditEntry["/audit?id=:id"]
    Activity --> AgentDetail

    Connectors["/connectors"] --> AddConnector["/connectors/new"]
    Connectors --> ConnectorDetail
    ConnectorDetail --> ConnectorSettings["/connectors/:id/settings"]

    LLM --> PromptInspector["/llm/prompts"]

    Audit["/audit"] --> AuditDetail["Audit Detail Modal"]

    Reports["/reports"] --> ReportSchedules["/reports/schedules"]

    KnowledgeGraph["/knowledge-graph"] --> ServiceDetail["Service Detail Panel"]

    Compliance["/compliance"] --> FrameworkDetail["/compliance/:framework"]
    Compliance --> DSRWizard["DSR Wizard"]

    Settings["/settings"] --> General["/settings/general"]
    Settings --> Security["/settings/security"]
    Settings --> Notifications["/settings/notifications"]
    Settings --> Theme["/settings/theme"]
    Settings --> Features["/settings/features"]
    Settings --> Retention["/settings/retention"]
    Settings --> Residency["/settings/residency"]
    Settings --> APIKeys["/settings/api-keys"]

    UserMgmt["/settings/users"] --> UserDetail["/settings/users/:id"]
    OrgMgmt["/settings/organization"] --> TeamDetail["/settings/organization/teams/:id"]
```

---

### 26.5 First-Time Setup Wizard (`/setup`)

Shown on first login after deployment (before dashboard).

```mermaid
flowchart LR
    Step1["1. Welcome + Org Profile"] --> Step2["2. Connect First Tool"]
    Step2 --> Step3["3. Configure First Agent"]
    Step3 --> Step4["4. Invite Team Members"]
    Step4 --> Step5["5. Review + Launch"]
    Step5 --> Dashboard["/dashboard"]
```

| Step | What Happens | Who Sees This |
|---|---|---|
| Step 1: Org Profile | Set org name, upload logo, select timezone | Super Admin (first user) |
| Step 2: Connect Tool | Guided connector setup (GitHub or K8s recommended) | Super Admin |
| Step 3: Configure Agent | Enable first agent in Advisory mode, select environments | Super Admin |
| Step 4: Invite Team | Enter emails, assign roles | Super Admin |
| Step 5: Review | Summary of setup, "Go to Dashboard" | Super Admin |

---

### 26.6 Key User Journeys

**Journey A: Admin Configures Agent Read-Write Access**

1. Navigate to `/agents` (sidebar)
2. Click agent card -> `/agents/:id`
3. Click "Configuration" tab
4. Under "Allowed Actions", select "Read-Write" or "Execute"
5. Under "Allowed Resources", scope to specific services/namespaces
6. Under "Allowed Environments", check desired environments
7. Click "Save Configuration"
8. Audit event emitted

**Journey B: Admin Grants Connector Access to Agent**

1. Navigate to `/agents/:id` -> "Permissions" tab
2. Toggle on connectors the agent should access
3. Set scope per connector (Read / Read-Write / Full)
4. Alternatively: Navigate to `/connectors/:id/settings` -> "Agent Mapping" section -> toggle agents and set scopes
5. Click "Save"

**Journey C: Super Admin Adds Users and Assigns Roles**

1. Navigate to `/settings/users` (sidebar)
2. Click "Invite User"
3. Enter email, select role (Super Admin / Admin / Operator / Viewer)
4. Optionally assign to team
5. Click "Send Invite"
6. User receives Keycloak invite email, sets password, configures MFA
7. Super Admin can later change role from `/settings/users/:id`

**Journey D: Operator Approves Agent Action**

1. See notification badge on "Approval Queue" in sidebar
2. Click -> `/approvals`
3. Review pending item: read confidence score, risk level, full context
4. Click "Approve" (or "Reject" with reason)
5. Agent executes action, result appears in Activity Feed

**Journey E: Admin Promotes Agent Mode**

1. Navigate to `/agents/:id` -> "Configuration" tab
2. Change "Operating Mode" from Advisory to Supervised (or Supervised to Autonomous)
3. Confirmation modal: "Are you sure? This allows the agent to [describe behavior change]"
4. Confirm -> audit event emitted
5. Agent now operates in new mode

---

### 26.7 Role-Based Greyed-Out Button Summary

| Page | Button/Action | Super Admin | Admin | Operator | Viewer |
|---|---|---|---|---|---|
| Dashboard | Inline Approve | Active | Active | Active | **Greyed** |
| Agents | Configure | Active | Active | **Greyed** | **Hidden** |
| Agents | Start/Stop | Active | Active | Active | **Greyed** |
| Agent Config | All config controls | Active | Active | **Greyed** | **Greyed** |
| Agent Config | Reset to Defaults | Active | **Greyed** | **Greyed** | **Greyed** |
| Approvals | Approve/Reject | Active | Active | Active | **Greyed** |
| Approvals | Modify | Active | Active | **Greyed** | **Greyed** |
| Connectors | Add Connector | Active | Active | **Greyed** | **Hidden** |
| Connectors | Configure/Test | Active | Active | **Greyed** | **Hidden** |
| Audit | Export | Active | Active | **Greyed** | **Greyed** |
| LLM | Prompt Inspector | Active | Active | **Greyed** | **Hidden** |
| Reports | Schedule Reports | Active | Active | **Greyed** | **Greyed** |
| Compliance | All actions | Active | Active | **Hidden** | **Hidden** |
| Settings | All sub-pages | Active | Mixed | **Hidden** | **Hidden** |
| Users | Invite/Edit/Deactivate | Active | **Greyed** | **Hidden** | **Hidden** |
| Users | View list | Active | Active | **Hidden** | **Hidden** |
| Organization | Create/Edit teams | Active | Active | **Hidden** | **Hidden** |

---

### 26.8 Cross-Browser Responsive Design

The UI must render and function identically across all mainstream browsers on every operating system and device form factor. This is a hard requirement for every page and component.

#### 26.8.1 Supported Browsers (Tier 1 -- full parity)

| Browser | Desktop (Windows, macOS, Linux) | Mobile (iOS, Android) |
|---|---|---|
| Google Chrome (and Chromium) | Supported | Supported |
| Mozilla Firefox | Supported | Supported |
| Microsoft Edge | Supported | Supported |
| Apple Safari | Supported (macOS) | Supported (iOS -- WebKit engine) |
| Brave | Supported | Supported |
| Samsung Internet | -- | Supported |
| Opera | Supported | Supported |

Minimum version policy: current release minus 2 major versions. Older browsers display a banner suggesting an upgrade but are not blocked.

#### 26.8.2 Responsive Breakpoints

Built with Tailwind CSS v4 utility-first responsive classes. Every page and component adapts fluidly across breakpoints.

| Breakpoint | Width | Target Devices | Layout Behavior |
|---|---|---|---|
| `xs` (default) | 0-639px | Phones (portrait) | Single column, bottom navigation bar, sidebar hidden (hamburger menu opens drawer overlay), tables become stacked cards, modals become full-screen sheets |
| `sm` | 640-767px | Phones (landscape), small tablets | Single column with wider margins, bottom nav persists |
| `md` | 768-1023px | Tablets (portrait), small laptops | Two-column where applicable, sidebar becomes collapsible rail (icons only), tables show key columns |
| `lg` | 1024-1279px | Tablets (landscape), laptops | Full sidebar (collapsed by default, expandable), all table columns visible |
| `xl` | 1280-1535px | Desktops, large laptops | Full sidebar expanded, multi-column dashboard grids |
| `2xl` | 1536px+ | Large/ultrawide monitors | Max-width container (1440px) centered, extra whitespace, side-by-side panels |

#### 26.8.3 Mobile-Specific Adaptations

| Component | Desktop | Mobile (< 768px) |
|---|---|---|
| **Sidebar** | Persistent left rail, collapsible | Hidden; hamburger icon in top bar opens full-height drawer overlay with backdrop |
| **Navigation** | Sidebar only | Bottom navigation bar with 5 key items: Dashboard, Agents, Approvals (with badge), Activity, More (opens drawer) |
| **Top bar** | Full width: org switcher, search, notifications, avatar | Compact: hamburger, logo, notification bell, avatar |
| **Data tables** | Full horizontal table with all columns | Stacked card layout -- each row becomes a card with label:value pairs; horizontal scroll as fallback for complex tables (audit logs) |
| **Modals / Dialogs** | Centered overlay (max 640px wide) | Full-screen bottom sheet (slides up), with swipe-down-to-dismiss |
| **Slide-overs** (approval detail, action detail) | Right-side panel (480px wide) | Full-screen sheet |
| **Charts** (Recharts) | Full width with hover tooltips | Full width, touch-friendly (tap for data point), simplified legends below chart |
| **Forms** | Multi-column where appropriate | Single-column stack, larger touch targets |
| **Buttons** | Standard sizing | Minimum 44x44px touch target (WCAG 2.5.5), increased padding |
| **Filters** | Inline row of dropdowns/inputs | Collapsed behind "Filters" button; opens bottom sheet with filter controls |
| **Approval actions** | Inline buttons per row | Swipe-to-approve / swipe-to-reject gesture + explicit buttons |
| **Knowledge graph** | Full interactive canvas | Pinch-to-zoom, simplified node rendering, detail panel as bottom sheet |
| **Setup wizard** | Horizontal stepper | Vertical stepper, one step per screen |

#### 26.8.4 Cross-Browser Considerations

| Concern | Approach |
|---|---|
| **CSS compatibility** | Tailwind CSS v4 compiles to standards-compliant CSS; autoprefixer handles vendor prefixes for `-webkit-`, `-moz-` |
| **Safari/WebKit quirks** | Explicit testing for: flexbox gap (supported since Safari 14.1), CSS `dvh` units for mobile viewport (100dvh instead of 100vh to handle Safari address bar), safe-area-inset padding for notched devices (`env(safe-area-inset-*)`) |
| **Firefox scrollbar styling** | CSS `scrollbar-width: thin` for Firefox alongside `::-webkit-scrollbar` for Chromium/Safari |
| **Brave shields** | No third-party tracking scripts; WebSocket connections use first-party domain; no fingerprinting APIs used |
| **PWA install** | `next-pwa` generates `manifest.json` and service worker; installable on Chrome, Edge, Samsung Internet, Safari (iOS 16.4+) |
| **Touch vs pointer** | Use `@media (pointer: coarse)` for touch-specific styles (larger targets, no hover-dependent interactions) |
| **Dark mode** | Respects `prefers-color-scheme` OS setting; manual toggle in user avatar dropdown; persisted in localStorage + server |
| **Reduced motion** | `@media (prefers-reduced-motion: reduce)` disables animations (WebSocket feed auto-scroll, chart transitions, page transitions) |
| **RTL readiness** | Tailwind `rtl:` variant used for padding/margin; Shadcn/ui components support `dir="rtl"` (Phase 3 localization) |
| **Font rendering** | `font-display: swap` for custom fonts; system font stack fallback (configurable via theme -- see Section 12) |

#### 26.8.5 Testing Matrix

Every PR touching UI components must pass visual regression and functional tests on:

| Test | Tool | Browsers |
|---|---|---|
| Unit / component tests | Vitest + Testing Library | jsdom (Chromium-equivalent) |
| Visual regression | Playwright + screenshot diffing | Chromium, Firefox, WebKit (Safari) |
| E2E functional | Playwright | Chromium, Firefox, WebKit |
| Mobile viewport | Playwright device emulation | iPhone 14 Pro, Pixel 7, iPad Air |
| Real device smoke | BrowserStack / manual | iOS Safari, Android Chrome, Samsung Internet |

---

### 26.9 Universal Tooltip System

**Every button, icon button, toggle, dropdown trigger, and interactive control in the application must display a descriptive tooltip when the user hovers their pointer over it.** This is a mandatory UX standard -- no interactive element is exempt.

#### 26.9.1 Tooltip Component

Built on Shadcn/ui `<Tooltip>` (wraps Radix UI `@radix-ui/react-tooltip`), which provides:
- Accessible by default (`role="tooltip"`, `aria-describedby` linking)
- Keyboard-focusable (tooltip shows on focus, not just hover)
- Configurable delay (default 300ms open, 100ms close)
- Collision-aware positioning (auto-flips if near viewport edge)
- Animation (fade + slight translate, respects `prefers-reduced-motion`)

#### 26.9.2 Tooltip Content Rules

| Element Type | Tooltip Content | Example |
|---|---|---|
| **Navigation item** | Page name + shortcut if applicable | "Dashboard (Ctrl+1)" |
| **Action button** | Verb + object describing what clicking does | "Approve this action" |
| **Greyed-out button** (RBAC) | Explanation of why it is disabled + required role | "Admin role required to configure agents" |
| **Icon-only button** | Label that the icon represents | "Settings", "Copy to clipboard", "Refresh" |
| **Toggle / switch** | Current state + what toggling does | "Agent is running -- click to stop" |
| **Status badge** | Full meaning of the status | "Advisory mode -- agent observes and recommends only" |
| **Confidence score** | Explanation of the score range | "0.87 -- High confidence: will auto-execute in Autonomous mode" |
| **Metric card** | What the metric measures + click action | "Active agents out of 8 total -- click to view all agents" |
| **Filter control** | What this filter does | "Filter by agent operating mode" |
| **Export button** | Format and scope of export | "Export audit logs as CSV for the selected date range" |
| **Destructive button** (red) | Warning + what will happen | "Permanently deactivate this user -- they will lose all access" |
| **Disabled module** (feature gate) | Why the module is unavailable | "Cost Agent requires Pro tier -- contact your administrator" |
| **Chart data point** | Value + context (handled by Recharts native tooltips) | "CI/CD Agent: $12.40 LLM cost on May 18" |
| **Table column header** | Sortability + column description | "Click to sort by confidence score (highest first)" |
| **Notification bell** | Count summary | "3 unread notifications" |
| **User avatar** | User name + role | "Akhilesh Mishra (Super Admin) -- click for account menu" |

#### 26.9.3 Mobile / Touch Device Behavior

On touch devices (detected via `@media (pointer: coarse)` or `'ontouchstart' in window`), hover is unreliable. Tooltips adapt:

| Desktop Behavior | Mobile Adaptation |
|---|---|
| Hover to show tooltip | **Long-press (500ms) to show tooltip** -- tooltip appears as a small popover near the element |
| Tooltip auto-dismisses on mouse leave | Tooltip dismisses on tap-away or after 3 seconds |
| Focus-triggered tooltip (keyboard) | Same -- tooltip shows when element receives focus via screen reader or external keyboard |

For greyed-out buttons specifically on mobile: tapping a disabled button shows a toast notification explaining why it is disabled (since long-press may not be discoverable).

#### 26.9.4 Tooltip Wrapper Utility

Every interactive element is wrapped using a standardized `<ActionTooltip>` component that enforces the tooltip requirement at the component level:

```tsx
interface ActionTooltipProps {
  label: string;
  shortcut?: string;
  disabled?: boolean;
  disabledReason?: string;
  side?: "top" | "bottom" | "left" | "right";
  children: React.ReactNode;
}
```

- If `disabled` is true and `disabledReason` is provided, the tooltip text automatically switches to the `disabledReason` string.
- A lint rule (`eslint-plugin-custom`) warns if a `<Button>`, `<IconButton>`, `<Toggle>`, or `<DropdownTrigger>` is used without being wrapped in `<ActionTooltip>` or `<Tooltip>`.

#### 26.9.5 Tooltip Catalog (Key Pages)

**Dashboard (`/dashboard`):**

| Element | Tooltip Text |
|---|---|
| "Agents Running" metric card | "X of Y agents currently active -- click to view all agents" |
| "Pending Approvals" metric card | "X actions waiting for human approval -- click to review" |
| "Active Incidents" metric card | "X unresolved incidents detected -- click to view" |
| "Deployments Today" metric card | "X deployments triggered today -- click to view deployment activity" |
| Agent health card (green) | "[Agent Name] -- Healthy, [Mode] mode -- click for details" |
| Agent health card (red) | "[Agent Name] -- Error state -- click to investigate" |
| LLM Cost Widget "View Details" | "Open full LLM cost and usage dashboard" |
| Inline "Approve" (active) | "Approve this agent action" |
| Inline "Approve" (greyed) | "Viewer role cannot approve actions -- contact an Admin for role upgrade" |

**Agents (`/agents`):**

| Element | Tooltip Text |
|---|---|
| "View Details" button | "View full details, action history, and configuration for [Agent Name]" |
| "Configure" gear icon (active) | "Open configuration for [Agent Name]" |
| "Configure" gear icon (greyed) | "Admin role required to configure agents" |
| Start/Stop toggle (active) | "[Agent Name] is running -- click to stop" or "[Agent Name] is stopped -- click to start" |
| Start/Stop toggle (greyed) | "Viewer role cannot start or stop agents" |
| Mode badge "Advisory" | "Advisory mode -- agent observes and recommends only, takes no actions" |
| Mode badge "Supervised" | "Supervised mode -- all actions require human approval before execution" |
| Mode badge "Autonomous" | "Autonomous mode -- agent auto-executes above confidence threshold" |

**Agent Configuration (`/agents/:id/settings`):**

| Element | Tooltip Text |
|---|---|
| Operating Mode dropdown (active) | "Set agent operating mode -- Advisory (observe only), Supervised (approval required), Autonomous (auto-execute)" |
| Operating Mode dropdown (greyed) | "Admin role required to change agent operating mode" |
| Confidence threshold slider | "Set confidence score threshold -- actions below this score require human approval" |
| Allowed Actions: Read-Only | "Agent can only observe and read data -- no modifications" |
| Allowed Actions: Read-Write | "Agent can read and modify resources within allowed scope" |
| Allowed Actions: Execute | "Agent can read, modify, and execute deployment/infrastructure actions" |
| "Save Configuration" button | "Save all configuration changes for this agent (audit-logged)" |
| "Reset to Defaults" (greyed) | "Only Super Admins can reset agent configuration to defaults" |

**Approval Queue (`/approvals`):**

| Element | Tooltip Text |
|---|---|
| "Approve" button (active) | "Approve this action -- the agent will execute immediately" |
| "Approve" button (greyed) | "Viewer role cannot approve actions" |
| "Reject" button (active) | "Reject this action -- you will be asked for a reason" |
| "Modify" button (greyed/Operator) | "Admin role required to modify action parameters" |
| "Bulk Approve" (greyed) | "Viewer role cannot approve actions" |
| Confidence score badge | "[Score] -- [High/Medium/Low] confidence -- [auto-execute threshold / approval required / rejected]" |

**Connectors (`/connectors`):**

| Element | Tooltip Text |
|---|---|
| "+ Add Connector" (active) | "Connect a new external tool or service" |
| "+ Add Connector" (greyed) | "Admin role required to add connectors" |
| "Test Connection" (active) | "Run a health check against [Connector Name]" |
| Status badge (green) | "Connected -- last successful sync [timestamp]" |
| Status badge (red) | "Connection error -- last error: [message]" |
| "Rotate Credentials" (active) | "Generate new credentials via Vault and update this connector" |
| "Disconnect" (active) | "Remove this connector permanently (Super Admin only)" |

**User Management (`/settings/users`):**

| Element | Tooltip Text |
|---|---|
| "Invite User" (active) | "Send an invitation email to add a new user to the platform" |
| "Invite User" (greyed) | "Super Admin role required to invite users" |
| Role dropdown (active) | "Change this user's role -- this is audit-logged" |
| Role dropdown (greyed) | "Super Admin role required to change user roles" |
| "Deactivate" button (active) | "Deactivate this user -- they will be signed out and lose all access" |
| "Force Logout" (active) | "Immediately invalidate all active sessions for this user" |
| MFA status indicator | "Multi-factor authentication is [enabled/disabled] for this user" |

---

### 26.10 Notification System (Top Bar Bell)

| Notification Type | Triggers | Navigates To |
|---|---|---|
| Pending approval | Agent requests approval | `/approvals` |
| Approval result | Your approval was executed | `/activity/:id` |
| Agent mode change | Agent promoted/demoted | `/agents/:id` |
| Connector health alert | Connector disconnected/error | `/connectors/:id` |
| Incident detected | Monitoring agent detects anomaly | `/activity?filter=incidents` |
| Report ready | Async report generation complete | `/reports` |
| User invited | New user joined (Admin+) | `/settings/users` |
| Security alert | Failed logins, policy violation | `/audit` |

---

### 26.11 UI Phase Mapping

| Page / Feature | Phase 1 (MVP) | Phase 2 | Phase 3 |
|---|---|---|---|
| Login + Auth | Yes | SSO/SAML | MFA enforcement policies |
| Dashboard | Basic metrics + 2 agents | All 8 agents, richer widgets | Full metrics |
| Agents (2) | CI/CD + Monitoring | All 8 agents | Fine-tuning config |
| Approval Queue | Yes | Bulk actions, modify | Policy-based auto-routing |
| Activity Feed | Yes (WebSocket) | Richer filters | -- |
| Connectors (6) | GitHub, GitLab, K8s, Prometheus, PagerDuty, Slack | +14 connectors | +11 connectors |
| Audit Logs | Yes (viewer) | Export, integrity check | Evidence bundling |
| LLM Observability | Cost widget only | Full page + prompt inspector | Model comparison |
| Reports | Basic (agent summary) | Full report engine | Compliance evidence |
| Knowledge Graph | v1 (basic) | Full interactive graph | -- |
| Compliance | -- | Dashboard + DSR | Full framework mapping |
| Settings | Basic (general, security) | All sub-pages | Theme engine, marketplace |
| User Management | Basic (invite, roles) | Teams, ABAC | Org units, access reviews |
| Setup Wizard | Yes | Enhanced | -- |
| Cross-browser responsive | Yes (all breakpoints) | Refined touch interactions | PWA install prompts |
| Universal tooltips | Yes (all elements) | Refined copy | Localized tooltip text |

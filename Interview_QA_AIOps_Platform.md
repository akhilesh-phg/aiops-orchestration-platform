# AIOps Orchestration Platform — Screening Call Q&A Prep

**Context for the interviewer**: This platform was architected by Claude Opus 4.6 (via Cursor) under my direction — I oversaw all design decisions and approved the architecture. The implementation/coding was handled by Cursor's Composer 2.0 agent. I directed the AI tooling, validated outputs, and made all product and architectural judgment calls.

---

## Q1: Give me the elevator pitch. What does this platform do?

**A:** It's a production-grade AIOps platform that replaces routine DevOps toil with AI agents. Eight specialized agents handle CI/CD, monitoring/incident response, infrastructure provisioning, security scanning, cost optimization, documentation, testing, and releases. The key differentiator is the trust model — agents start in Advisory mode (observe-only), get promoted to Supervised (human approves every action), and only then to Autonomous. It's compliance-first: architected from Day 1 for SOC 2, HIPAA, GDPR, and SOX with immutable audit trails, mTLS everywhere, and Vault-managed secrets. Deploys on-prem, cloud, hybrid, or fully air-gapped.

---

## Q2: Walk me through the high-level architecture.

**A:** Six layers:

1. **Client Layer** — Next.js dashboard, Slack bot, PWA, CLI
2. **Security Perimeter** — Zero-trust: WAF, Traefik gateway with mTLS, Keycloak for OIDC/SAML/MFA, OPA for policy-as-code authorization
3. **Core Services** — FastAPI orchestrator, approval engine, confidence scorer, audit service, compliance engine, data classifier (Presidio for PII), LLM observer, connector hub, feature gate
4. **AI Agent Layer** — 8 agents built on LangGraph with stateful execution graphs, checkpointing, and human-in-the-loop primitives. LLM calls routed through LiteLLM (supports OpenAI, Anthropic, local Llama 3.1)
5. **Data Layer** — PostgreSQL (TDE + RLS), Redis (TLS), Neo4j (knowledge graph for service dependencies/incident patterns), Qdrant (vector store for RAG)
6. **External Integrations** — 31 connectors across 3 phases, all communicating via mTLS

Single-tenant per deployment. Each customer gets fully isolated infra — separate DBs, Vault namespace, Helm release.

---

## Q3: Why did you choose LangGraph over CrewAI or AutoGen?

**A:** LangGraph gives us explicit state machines with checkpointing and built-in human-in-the-loop primitives. DevOps workflows need deterministic control flow with AI decision-making at specific nodes — not free-form agent collaboration. The state machine approach means we can pause execution at any node (for human approval), persist state across restarts, and have predictable rollback points. CrewAI and AutoGen are better for conversational multi-agent scenarios; we needed structured, auditable workflows.

---

## Q4: How does the confidence scoring work?

**A:** Each agent action gets a score from 0.0 to 1.0 based on five factors: historical success rate of similar actions (from the knowledge graph), complexity/blast radius of the change, environment risk weight (prod > staging > dev), the LLM's self-reported confidence via chain-of-thought analysis, and recency decay of similar successful executions. In Autonomous mode, scores above 0.85 auto-execute, 0.60-0.84 execute with notification, 0.30-0.59 queue for human approval, and below 0.30 reject outright with an escalation. The thresholds are configurable per customer.

---

## Q5: How do you handle compliance across multiple frameworks simultaneously?

**A:** Controls are implemented once and mapped to multiple frameworks. For example, the immutable audit trail (append-only PostgreSQL table with SHA-256 hash chains, checkpointed to immutable object storage) simultaneously satisfies SOC 2 CC7.2, SOX Section 404, HIPAA 164.312(b), ISO 27001 A.12.4, and GDPR Article 30. The compliance engine auto-collects evidence — access logs, change records, encryption verification, vulnerability scans — reducing manual audit prep. Data classification (PUBLIC/INTERNAL/CONFIDENTIAL/RESTRICTED) propagates through every layer, enforcing handling rules automatically.

---

## Q6: Explain the deployment flexibility — how does on-prem vs. cloud vs. air-gapped work?

**A:** Kubernetes-native, Helm-first architecture with environment-specific value overlays. One `helm install` deploys everything. The key differences:

- **Cloud**: Managed K8s (EKS/GKE/AKS), cloud KMS for secrets, OpenAI/Anthropic APIs for LLM
- **On-prem**: Customer K8s, self-hosted Vault with Shamir unseal, local LLM (Llama 3.1 70B via vLLM on GPUs)
- **Air-gapped**: All images pre-loaded into Harbor registry, vendored dependencies (no pip/npm at deploy time), Shamir-unsealed Vault, local LLM only, signed container images verified with Cosign

The LLM router (LiteLLM) abstracts this — same agent code works regardless of whether the LLM is a cloud API or a local vLLM endpoint.

---

## Q7: What's the agent trust/promotion model and why?

**A:** Three modes: Advisory → Supervised → Autonomous. New agents always start in Advisory (observe, analyze, recommend — zero actions taken). After 1-2 weeks of validated recommendations, an admin promotes to Supervised (agent proposes, human approves every action). After further validation, promotion to Autonomous (confidence thresholds determine auto-execute vs. approval-required).

Why: no enterprise customer will let AI touch production on day one. This graduated model builds trust incrementally and is both a safety feature and a sales feature. Production environments can stay in Supervised mode indefinitely — it's a customer policy decision.

---

## Q8: How did you use AI tooling in building this? What was your role vs. the AI's role?

**A:** I used two AI tools in distinct roles:

- **Claude Opus 4.6 (via Cursor)**: Architecture and design. I directed the overall vision — compliance-first, multi-deployment-mode, the trust model, tech stack decisions — and Opus generated the detailed architecture document (2500+ lines covering security controls, deployment matrices, capacity planning, etc.). I reviewed, challenged, and approved every section.
- **Cursor Composer 2.0**: Implementation. Given the approved architecture, Composer wrote the code — FastAPI services, Next.js dashboard, LangGraph agent definitions, Helm charts, Docker Compose configs.

My role was product owner + technical architect: I made the judgment calls (why LangGraph over CrewAI, why single-tenant, why Keycloak over Auth0, the three-mode agent lifecycle), directed the AI tooling, validated outputs against real-world constraints, and ensured architectural coherence across the 36-week plan.

---

## Q9: What's in the knowledge graph and why Neo4j?

**A:** The knowledge graph stores service dependency maps, incident patterns and resolution paths, deployment success/failure correlations, cost trends per service/team, and common failure modes with their fixes. It's per-customer and learns over time.

Neo4j because queries like "what services are affected if X goes down" or "find incidents similar to this one" are inherently graph traversal problems. In SQL you'd need expensive recursive CTEs. In Neo4j it's a 2-hop Cypher query that returns in under 100ms on a 10K-node graph.

---

## Q10: How do you prevent sensitive data from leaking to LLM APIs?

**A:** Multiple layers:

1. **Prompt sanitizer** — strips PII/credentials before any LLM call; configurable deny-lists per customer
2. **Data classification** — RESTRICTED data (PHI, PII, financial) is never included in prompts; enforced at the API layer
3. **PII detection** — Microsoft Presidio (self-hosted) auto-detects and masks sensitive content
4. **Deployment flexibility** — sensitive queries can route to local Llama (hybrid mode) while non-sensitive go to cloud APIs
5. **Air-gapped mode** — for regulated customers, zero data leaves the environment

The LLM Observer logs every prompt (post-sanitization) with hash, tokens, cost, and latency for audit purposes.

---

## Q11: What would you do differently if starting over?

**A:** A few things:

- **Start with fewer agents** — 2-3 agents deeply polished beats 8 agents at surface level for an initial demo
- **Earlier load testing** — sizing estimates without validation are guesses; I'd run k6 benchmarks in week 4, not week 17
- **Simpler initial auth** — Keycloak is powerful but heavy for a POC; might start with a simpler JWT flow and migrate to Keycloak when SSO/SAML is actually needed
- **More aggressive feature gating** — some Phase 2/3 code scaffolding exists that won't be needed for months; leaner would be better

---

## Q12: What's the current state and what's needed for a working demo?

**A:** The architecture plan marks all phases as complete in terms of design. The implemented codebase has the monorepo structure, FastAPI API gateway, LangGraph orchestrator with all 8 agent definitions, the Next.js dashboard, connector framework, and infrastructure configs (Docker Compose, Helm). For a demoable product, the focus is on getting the end-to-end flow working: commit → CI failure detected → agent recommends fix → human approves via dashboard/Slack → agent executes → result logged to audit trail. That's the core value prop in one flow.

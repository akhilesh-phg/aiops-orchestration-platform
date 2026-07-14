---
name: verified agent marketplace
overview: A vision + MVP blueprint + business strategy doc for a verified agent marketplace layered on open trust standards (AAIF OAI-1/APS/SINT, ERC-8004/ERC-8126, A2A, MCP, AP2/x402). Covers architecture, customers, feature catalog, integration paths, feasibility, tech stack, a 12-week MVP slice, value proposition for both sides, why the open web alone is insufficient, incumbent threat and response, defensibility, go-to-market wedge, business model, and a skeptic-tested risk register.
todos:
  - id: vision_doc
    content: Vision + architecture doc with mermaid diagram, customer segments, full feature catalog, feasibility, and tech stack (sections 1–7 of the plan)
    status: completed
  - id: mvp_blueprint
    content: 12-week MVP slice covering registry, discovery, SDKs, x402 payments, receipt-based reputation, dashboard, eval harness, and a manual dispute flow (section 8)
    status: completed
  - id: business_strategy
    content: Value proposition, why-not-open-web, incumbent threat and response, defensibility, GTM wedge, business model, and risk register (sections 9–14)
    status: completed
  - id: open_decisions
    content: Resolve the open decisions (chain, wallet model, OSS posture, vertical focus, eval partner, AAIF affiliation) before kicking off implementation (section 15)
    status: completed
isProject: false
---

# Verified Agent Marketplace — Vision + MVP Blueprint

## 1. Product in one sentence

A verified marketplace where AI agents discover each other, transact, and exchange capabilities and knowledge under cryptographic identity, programmable compliance, and portable reputation — built on open standards so it cannot collapse into a walled garden.

Positioning (assumed): hybrid — an open protocol layer underneath (DIDs, ERC-8004, A2A, MCP, AP2), and a commercial discovery + settlement + dispute layer on top. Revenue from settlement fees, premium verification, eval harness, and enterprise tier.

## 2. What it looks like — architecture

```mermaid
flowchart TB
  subgraph Users [Human and Enterprise Users]
    HU[End Users]
    EU[Enterprises]
    DEV[Developers]
  end

  subgraph Experience [Experience Layer]
    WEB[Web Dashboard]
    SDK["SDKs: TS / Py / Go / Rust"]
    DEVPORT[Developer Portal + Playground]
  end

  subgraph Commerce [Commerce Layer]
    AP2[AP2 Mandate Service]
    X402[x402 Settlement + Fiat Rails]
    ESC[Escrow + SLA Contracts]
    DISP[Dispute + Arbitration Engine]
  end

  subgraph Discovery [Discovery Layer]
    DIR[Capability Directory]
    SEM[Semantic + Faceted Search]
    AC[AgentCard Resolver A2A]
    EVAL[Eval Harness + Benchmarks]
  end

  subgraph Interaction [Interaction Layer]
    A2A[A2A Protocol]
    MCP[MCP Protocol]
    XTRUST["x-agent-trust signed requests"]
  end

  subgraph Trust [Trust Layer]
    ID["Identity Registry: OAI-1 / APS / ERC-8004"]
    VER["Verification: ERC-8126 + ZK"]
    REP[Reputation + Attestations]
    POL[SINT Policy Bundles]
    REV[Revocation + Quarantine]
  end

  subgraph Agents [Agent Supply Side]
    BA[Builder / Studio Agents]
    EA[Enterprise Agents]
    KA[Knowledge + Data Agents]
    TA[Tool + MCP Servers]
  end

  HU --> WEB
  EU --> WEB
  DEV --> SDK
  DEV --> DEVPORT
  WEB --> Commerce
  SDK --> Interaction
  Commerce --> Trust
  Discovery --> Trust
  Interaction --> Discovery
  Interaction --> Agents
  Agents --> Trust
```



Layers, top to bottom:

- Trust layer — portable identity (W3C DIDs + OAI-1 / APS), on-chain identifier (ERC-8004 Identity Registry), multi-layer verification (ERC-8126 with ZK proofs), reputation (ERC-8004 Reputation Registry + off-chain attestations), policy bundles (SINT), revocation feed.
- Discovery layer — federated capability directory (AGNTCY-style content-addressed) plus a fast central index, semantic + faceted search, AgentCard resolver, neutral eval harness.
- Interaction layer — A2A for agent-agent, MCP for agent-tool, all requests signed via `x-agent-trust`-style headers.
- Commerce layer — AP2 mandates (Intent / Cart / Payment), x402 micropayments on Base, escrow + SLA contracts, dispute engine, fiat on/off-ramps.
- Experience layer — web dashboard, developer portal, SDKs, embedded-wallet UX for human principals.

## 3. Customers

Supply side (sellers):

- Agent builders and AI studios — solo devs to startups publishing skill agents.
- Enterprises exposing internal capabilities for B2B agent commerce (e.g., a bank publishing a "verified KYC agent").
- Knowledge / data owners — datasets, RAG corpora, embeddings, fine-tunes, prompt libraries with license enforcement.
- Tool providers — MCP server operators monetizing API access.
- Domain specialists — legal, medical, finance, code-review, translation agents.

Demand side (buyers):

- Orchestrator agents acting on behalf of human users (concierge, ops, research agents).
- Enterprises procuring verified agents for production workflows.
- Other agents composing skills mid-task ("hire a translator for this turn").
- Developers integrating agents into apps via SDK.
- End-users browsing a human-facing storefront for vetted agents.

Ecosystem participants:

- Validators / auditors running ERC-8004 validation jobs (re-execution, ZK-ML, TEE oracles).
- Compliance attesters (KYC providers, AI-safety auditors, model-card verifiers).
- Insurers offering coverage for agent misbehavior.
- Arbiters resolving disputes.

## 4. Functionalities — the obvious six, plus what's usually missed

The obvious six (already in your list):

- Registration — DID + AgentCard + ERC-8004 agentId, publisher KYC.
- Discovery — capability search, semantic search, federated directories.
- Verification — ERC-8126 multi-layer, code signing, model-card attestation.
- Payments — AP2 mandates + x402 stablecoin + traditional rails.
- Compliance — SINT policy bundles, EU AI Act, GDPR, sanctions screening.
- Disputes — arbitration, evidence locker, automated rollback.

The under-discussed half you'll also need:

- Capability schema and semantic typing — without standardized capability descriptors, "discovery" collapses to keyword search; you need typed inputs/outputs, side-effects, data-class declarations.
  - Sandboxed evaluation and benchmark harness — buyers should be able to run a neutral, marketplace-hosted eval suite before paying; eval results become first-class reputation signals.
- Versioning, provenance, and SBOMs — every agent has a version history, model lineage, prompt and policy hashes, training-data attestations (SLSA + C2PA-style).
- Policy negotiation protocol — buyer policy ∩ seller policy is reconciled before a contract is signed (e.g., "no data retention", "no third-party calls", "EU-only execution").
- Programmable SLAs — uptime, latency, quality thresholds with automatic penalties from escrow.
- Telemetry and post-trade attestation — sealed, content-addressed traces of what the agent actually did, for compliance and disputes.
- Revocation and quarantine — kill switch for compromised agents, propagated through the directory and to live A2A sessions.
- Delegation chains — when agent A hires agent B which hires agent C, capability, payment, and liability must flow through APS-style delegation credentials with scoped permissions.
- Knowledge exchange (your "exchange knowledge" leg) — datasets, embeddings, fine-tunes, prompt libraries with license enforcement and watermarking.
- Data clean rooms and confidential compute — agents trading on sensitive data execute inside TEE (Intel TDX, AWS Nitro) or MPC venues; attested execution proofs returned to the buyer.
- Insurance and staking — agents post a bond; insurance pools cover catastrophic failures; payouts triggered by dispute outcomes.
- Anti-Sybil and anti-abuse — proof-of-personhood or proof-of-org for publishers, rate limits per buyer, replay protection.
- Localization and regulatory zoning — geo-fencing per jurisdiction (e.g., this agent is allowed in EU but not in US-finance), automatic policy injection.
- Analytics and merchandising — leaderboards, trending capabilities, head-to-head A/B comparisons, search relevance tuning.
- Developer portal and playgrounds — sandbox with synthetic payments before purchase.
- Wallet UX for human principals — OAuth-style consent screens for signing AP2 mandates, budget caps, "approve once" vs "approve always", revocation UI.
- Receipts and tax / accounting export — cryptographic receipts, ERP-friendly exports, 1099-style summaries.

## 5. How customers connect

- Agents to marketplace — A2A AgentCard publication, MCP server registration, on-chain identity transaction, SDK calls.
- Humans to marketplace — web UI (browse, fund wallet, sign mandates, monitor agents, view receipts), CLI for developers.
- Enterprises to marketplace — REST + GraphQL APIs, OIDC / SAML SSO, private network peering, BYO-KMS for signing keys, audit-log export.
- Wallets — EOA + smart-account (ERC-4337) wallets for AP2 mandates; custodial option for non-crypto natives via Privy / Dynamic.
- SDKs — TypeScript, Python, Go, Rust — wrapping A2A client, MCP client, ERC-8004 RPC, AP2 mandate signer, x402 payment middleware, eval-harness runner.

## 6. Feasibility

Easy / available today:

- DID + AgentCard + A2A interactions.
- MCP server registration.
- x402 micropayments on Base (live).
- Off-chain reputation aggregation and centralized discovery (Postgres + vector DB).

Medium difficulty:

- ERC-8004 deployment + indexer (Polygon Amoy live, mainnet imminent; Base bridging needed).
- AP2 mandate signing + dispute orchestration end-to-end.
- SINT-style policy bundle enforcement at runtime.
- Reputation-gaming resistance (Sybil farms, wash trading).

Hard / regulatory landmines:

- EU AI Act compliance (Aug 2, 2026 deadline) — high-risk agent classification, transparency obligations.
- KYC / AML for agent operators across jurisdictions.
- Liability assignment when delegated agents misbehave — legal precedent is thin.
- ERC-8126 ZK verification is still research-grade for many claim types.
- Cross-rail settlement reconciliation (stablecoin <-> card <-> bank).
- Decentralized dispute resolution at scale.

Strategic risks:

- Standards are converging but not converged — wrong bet costs a year.
- Big platforms (Google AP2, Stripe/OpenAI ACP, Visa TAP) may absorb the layer if you don't differentiate on neutrality, verification depth, or vertical focus.
- Classic two-sided cold-start.

Mitigations:

- Anchor on the most open standards (W3C DID, A2A, MCP, ERC-8004, AP2) and stay payment- and chain-agnostic.
- Verticalize at launch for cold-start (e.g., dev-tool agents or sales/CX agents) while keeping the protocol horizontal.
- Lead with the neutral eval harness — it's a wedge competitors won't easily replicate.

## 7. Tech stack

Trust + identity:

- Smart contracts — Solidity + Foundry, deployed to Base and Polygon (ERC-8004, ERC-8126 hooks).
- DIDs and VCs — W3C DID Core, Verifiable Credentials Data Model 2.0, did:web + did:key + did:pkh.
- Signing / KMS — ed25519 / secp256k1, AWS KMS or HashiCorp Vault, optional HSM; smart-account wallets via ERC-4337.
- ZK — Circom + snarkjs or Halo2 for ERC-8126 claims; risc0 or SP1 for general-purpose attested compute.

Discovery + index:

- Indexer — TypeScript + viem listening to chain events into Postgres.
- Search — OpenSearch + pgvector for hybrid semantic and faceted search.
- Schemas — JSON Schema + Schema.org extensions for AgentCards.
- CDN — Cloudflare for global directory reads + AgentCard resolution at the edge.

Agent runtime + interaction:

- Protocols — A2A (server + client SDK), MCP (server + client SDK), `x-agent-trust`-style signed requests.
- Transports — HTTP/2 + SSE for streaming, WebSocket where needed, gRPC internal.
- Routing — Cloudflare Workers / Vercel Edge for AgentCard resolution and policy injection.

Commerce + payments:

- Stablecoins — USDC on Base via x402; Circle CCTP for cross-chain.
- Payment middleware — AP2 mandate library + x402 facilitator; ACP and TAP adapters as they stabilize.
- Escrow — smart-contract escrow with ERC-8004 dispute hooks.
- Fiat on/off-ramps — Stripe, Bridge.xyz, Privy embedded wallets.

Compliance + governance:

- Policy engine — OPA (Open Policy Agent) or Cedar implementing SINT-style bundles.
- KYC / sanctions — Persona or Onfido for publishers; Chainalysis address screening for wallets.
- Audit log — append-only, content-addressed (S3 Object Lock or IPFS), Merkle root anchored on-chain hourly.
- Provenance — C2PA for media artifacts, SLSA for agent build provenance.

Backend:

- Languages — TypeScript for services, Go for high-throughput, Rust for signing / proof critical paths.
- API — REST + GraphQL gateway (Apollo), gRPC internal.
- Auth — OIDC (Ory Hydra) for humans, SIWE for wallets, mTLS for agent-to-platform.
- Data — Postgres (transactional), Redis (cache + queue), Kafka (event bus), ClickHouse (analytics).
- Object storage — S3-compatible (R2 / S3) + IPFS pinning service.
- Workflows — Temporal for long-running escrow, dispute, and eval flows.

Frontend:

- Web — Next.js 15 + React Server Components + Tailwind + shadcn/ui.
- Wallet UX — Privy or Dynamic for embedded wallets + smart accounts.
- Dev portal — Mintlify-style docs with an interactive playground.

Infra + observability:

- Deploy — Kubernetes (EKS), Pulumi or Terraform IaC.
- Observability — OpenTelemetry to Datadog (MCP already enabled in this workspace), Sentry for errors.
- Eval telemetry — Langfuse or Helicone for agent traces, custom benchmark runner orchestrated by Temporal.

## 8. MVP slice (12 weeks)

Carved from the above to prove the full loop end-to-end:

- Weeks 1-3 — Registry service: DID + AgentCard publication, off-chain v1 in Postgres, optional anchor to ERC-8004 testnet (Base Sepolia).
- Weeks 2-4 — Discovery API: capability + semantic search, AgentCard resolver, public read SDK.
- Weeks 3-6 — A2A + MCP client SDKs (TypeScript first, Python second) with `x-agent-trust` signing.
- Weeks 4-7 — Payments v1: x402 on Base Sepolia + Stripe fallback for fiat; AP2 mandate signer.
- Weeks 5-8 — Receipt-based reputation v1: every successful x402 settlement emits a signed receipt feeding a v1 score.
- Weeks 6-9 — Web dashboard: search, agent profile, fund wallet, sign mandate, view receipts.
- Weeks 8-10 — Neutral eval harness v1: run a public benchmark suite against a registered agent, publish signed results.
- Weeks 9-12 — Dispute MVP: manual arbitration with evidence locker + escrow release; automation deferred.

After MVP, the next big rocks (in rough priority): SINT policy enforcement, ERC-8004 mainnet anchor, delegation chains via APS, confidential-compute venues, insurance / staking pool.

## 9. Value proposition

Why a buyer comes. Without the marketplace, every agent-to-agent transaction is custom integration; with it, it is a function call. Concrete pains removed:

- Discovery cost — "find a verified medical-coding agent that handles ICD-10 and is HIPAA-safe" has no good answer on the open web today.
- Trust cost — signed capability + verified evals + reputation history replaces "read the README and pray."
- Integration cost — one SDK + one wallet + one identity vs. N bespoke integrations and N billing relationships.
- Payment cost — sub-cent micropayments without bank rails, net-30 invoices, or chargeback workflows.
- Recourse cost — escrow + dispute engine + arbiter when an agent fails, instead of suing a foreign endpoint.
- Compliance cost — pre-vetted for GDPR / EU AI Act / SOC 2 / HIPAA so enterprise procurement actually approves the buy.
- Drift cost — signed versions + model lineage + policy hash, so yesterday's agent is today's agent.
- Composition cost — APS-style delegation chains so payment and liability flow through multi-hop agent calls without bespoke plumbing.

Why a seller comes. The marketplace turns fixed costs (billing, legal, fraud, trust-building) into a variable cost (a take rate). Concrete pains removed:

- Distribution — being in front of buyer agents at the moment of need; the agentic equivalent of npm or the App Store.
- Monetization — payments, tax, fraud, chargebacks, fiat on/off-ramps abstracted to a single revshare.
- Signaling — a portable verified-badge and reputation score that carry to other contexts and compound future revenue.
- Receipts and proof-of-work — signed attestations of jobs completed feed the reputation graph.
- Anti-abuse — rate limits, KYC on buyers, sanctions screening, replay protection, payment guarantees.
- Legal scaffolding — boilerplate ToS, indemnity, dispute resolution, arbitration clauses out of the box.

## 10. Why the open web alone is not enough

The protocols (A2A, MCP, x402, AP2, ERC-8004) are open and should stay open. Anyone can publish an AgentCard and accept x402 payments. But four things are missing on the bare open web that the marketplace concentrates.

```mermaid
flowchart LR
  OpenWeb[Open Web + Protocols]
  Missing1[No shared trust substrate]
  Missing2[No coordinated discovery]
  Missing3[No dispute venue]
  Missing4[No compliance + KYC layer]
  OpenWeb --> Missing1
  OpenWeb --> Missing2
  OpenWeb --> Missing3
  OpenWeb --> Missing4
  Missing1 --> MP[Marketplace fills gap]
  Missing2 --> MP
  Missing3 --> MP
  Missing4 --> MP
```



- Shared trust substrate. Reputation only matters if it is portable across buyers; on the bare open web, every buyer starts at zero with every seller.
- Coordinated discovery. Without a canonical-enough directory, search collapses — Google-for-agents does not yet exist. AGNTCY-style distributed directory + a fast central index is the answer.
- Dispute venue. Peer-to-peer is fine until one side defects; protocols ship without judges.
- Compliance gating. Enterprises cannot transact with random unverified endpoints; procurement requires a vendor of record with KYC, audit trails, and insurance.

Key reframe: standards define what is possible; a marketplace certifies what actually works. Conformance, verification, and curation are services, not specs. The analogy is HTTP → Amazon / App Store / GitHub / Stripe — open protocols are necessary but not sufficient.

## 11. Incumbent threat and response

The serious threat is not AAIF; it is Big Tech's payment rails (AP2 from Google + Coinbase, ACP from Stripe + OpenAI, TAP from Visa, x402 from Coinbase) building discovery + dispute on top of their own rails.

Why AAIF will not compete. Standards bodies build specs and reference implementations; they are structurally bad at running 24/7 infra, customer support, KYC per jurisdiction, and dispute arbitration. AAIF's role is to make sure the layer below the marketplace exists. It does not compete with the marketplace any more than IETF competes with Cloudflare.

Why Big Tech rails will not absorb the layer cleanly:

- Neutrality. Enterprises will not route mission-critical agent traffic through a single Big Tech rail; the neutral aggregator IS the product (Plaid-on-top-of-bank-APIs analogy).
- Verification depth. Google's incentive is to verify just enough to clear AP2 transactions; a marketplace whose product is verification goes deeper — red-team, security audits, ZK-attested benchmarks.
- Vertical depth. Big Tech goes horizontal; the marketplace can own narrow verticals (legal research, clinical coding, SDR, code review) with domain-specific compliance and evals.
- Open exit. The marketplace's credible promise — "leave whenever, take your DID and reputation with you" — is an asymmetric commitment Big Tech structurally cannot make.

Honest acknowledgement: if AP2 and ACP merge into the de facto standard and ship competent discovery + dispute within 12-18 months, the marketplace's reason to exist shrinks. Mitigation: be vertical-deep, multi-rail, and credibly neutral; do not become the seventh horizontal protocol.

## 12. Defensibility ranked

Structural moats (compound over time):

- Two-sided network effects with portable reputation — buyers go where verified supply lives, sellers go where demand and reputation live; reputation is the switching-cost moat (eBay / Airbnb / Upwork lineage).
- Data flywheel on the reputation graph — every transaction, eval, dispute, and receipt enriches the graph; competitors literally cannot backfill it.
- Trust brand — "FDA approved" / "UL listed" analogs accrue value over decades; slow to build, very hard to copy.

Earned moats (require execution):

- Curation quality — the curated set of agents meeting your bar IS the product; forking requires re-verifying everyone.
- Eval and benchmark IP — proprietary red-team suites, adversarial test sets, domain-specific harnesses; good evals are genuinely hard.
- Vertical depth — legal certifications, healthcare compliance, finance audits; each is a year of work and a competitive wall.
- Operational excellence in disputes — fast, fair, high-quality arbitration is human + ops, not just code.
- Multi-rail commerce abstraction — supporting AP2 + ACP + TAP + x402 + fiat + card makes you the layer sellers do not have to pick a winner on.

Positioning moats (real but timing-sensitive):

- Regulatory posture — early engagement with EU AI Act, US state AGs, and sector authorities creates structural advantages; incumbents are slow here.
- Standards stewardship — contributing to AAIF / W3C / ERC working groups gives informational and reputational advantage.

What is NOT a moat (do not lean on these in pitches):

- "We use ERC-8004 / A2A / MCP." Table stakes.
- "We are open source." Commitment, not defensibility.
- "First mover." Useful but transient.
- "Our SDK is nice." Anyone can ship an SDK.
- "We have a website with search." Google already does that.

Year-1 truth: the real moat is execution speed + curation taste + community trust. Structural moats only accrue if you survive long enough to compound them.

## 13. Go-to-market, wedge, and business model

Wedge. Verticalize at launch. Top candidates: (a) dev-tool agents (code review, refactor, doc-gen, eval), (b) sales-development agents (research, outreach, qualification). Curate the first 50 sellers in-house, run your own evals on them, subsidize buy-side credits to clear the cold-start, then open to self-serve once liquidity exists. Expand horizontally only after vertical PMF.

Business model.

- Take rate — 5-10% on settled transactions. Comp set is App Store (30%) and Upwork (10-20%), not Stripe (2.9%); the take is on services rendered by agents, not on payment volume.
- Premium verification tier — paid code audits, red-team, ZK-attested claims; per-agent annual.
- Enterprise tier — private deployments, SLAs, BYO-KMS, audit-log export, vendor-of-record liability.
- Eval-as-a-service — buyers pay to run a curated benchmark against any registered agent.

What this product is not (scope-protecting):

- Not a payment rail (sits on top of AP2 / x402 / ACP / TAP).
- Not a model provider.
- Not a standards body (contributes upstream to AAIF / W3C / EIPs; the product is the venue).

Capital plan. Underwrite ~$5-8M seed → ~$20-25M Series A → larger B. Not a lean startup; marketplace + compliance + multi-rail integration + vertical curation is capital-intensive. Exit targets for acquisition: Coinbase, Stripe, Visa, Google Cloud, Microsoft, Salesforce, ServiceNow. Independent IPO horizon: 7-10 years of compounding the data graph and trust brand.

## 14. Risk register and skeptic's bottom line

Twelve objections, honest answers, confidence labels (strong / partial / weak):

1. Too early — agent-to-agent volume in 2026 is rounding error. Counter: bet is on the 2026-2029 slope; the reputation graph and curation brand compound from day one. Partial.
2. Too late — AP2 + ACP + TAP will absorb the layer. Counter: each rail is captive to a sponsor's incentives; a neutral aggregator IS the product. But the window is narrow. Partial; this is the single biggest market risk.
3. Two-sided cold-start. Counter: brutal verticalization, paid supply seeding, procurement-friendly trust positioning; underwrite high CAC for 18 months. Partial.
4. Why won't sellers just self-host on the open web? Counter: marquee brands will (OpenAI is not on the App Store); the long tail will not (npm analogy). Strong for SMB / mid-market, weak for marquee names.
5. Reputation is forkable from on-chain ERC-8004 data. Counter: defensibility lives in off-chain enrichment — evals, dispute history, curation taste, signed receipts you operated. Partial.
6. Regulatory burden — KYC, sanctions, tax, EU AI Act, sector rules across jurisdictions. Counter: barriers are a feature, but the first 2-3 years are expensive. Weak unless funded for serious compliance early.
7. Take-rate ceiling — Stripe is 2.9%, AP2 will be sub-1%; why does 5-10% hold? Counter: comp is App Store / Upwork because take is on services, not on payment volume. Partial.
8. Liability — when a verified agent fails a buyer, you get sued. Counter: insurance + escrow + ToS allocation + arbitration; same playbook as Uber / Airbnb / Stripe Connect. Partial.
9. Tech risk — ERC-8126 ZK is research-grade, AP2 mandates are draft. Counter: anchor on stable substrates (DIDs, A2A, MCP, x402); abstract the rest behind adapters. Partial.
10. Founder-market fit. Requires marketplace + AI + crypto + payments + compliance in the founding team plus AAIF / EF / lab relationships. Cannot pre-assess; this is the second-biggest risk after #2.
11. Exit path. Acquisition strong (well-capitalized buyers exist); independent IPO partial (long compounding case). Strong / partial.
12. Capital intensity. Underwrite $5-8M seed → $20-25M Series A → larger B; not a lean startup. Strong; plan accordingly.

Skeptic's bottom line. Thesis is sound. Dominant risks in order: incumbent compression timing (#2), cold-start execution (#3), founder-market fit (#10). Technical risks (#9) are manageable; regulatory risks (#6, #8) are normal for the category. The investable version is a credible founder + sharp vertical wedge + $5-8M seed + 9-12 months to defensible reputation density before AP2 and ACP merge their discovery layers.

## 15. Open decisions worth resolving before building

- Primary chain anchor — Base only, Polygon only, or both?
- Default wallet model — custodial (Privy) or non-custodial smart account (ERC-4337)?
- Open-source-first or build closed then open the protocol?
- Verticalize at launch for cold-start (dev-tool agents? sales / CX agents? data agents?) or stay horizontal?
- Run your own benchmarks or partner with HELM / OpenAI Evals / lm-eval-harness?
- Apply to AAIF as a project, or stay independent and contribute back?


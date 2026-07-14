# Demo Script — 15-Minute Live Narrative

Read aloud during a prospect call. Assumes **superadmin** on the hosted or local demo, with the **Demo Console** on a second screen.

**Timing:** ~15 minutes · **Audience:** Engineering leader + platform/SRE stakeholder

---

## 0:00 — Hook (1 min)

> “Today you’ll see Purplehornbill as if it were already running in your estate — agents, connectors, approvals, audit, and compliance — all on **simulated** systems so we can move fast without touching your production.”

Open **https://demo.purplehornbill.com** (or localhost:3100). Point out the **demo banner**.

> “Everything you see is isolated: separate database, realm, and credentials. Nothing here touches a customer production deploy.”

---

## 0:30 — Roles & governance (2 min)

Log in as **viewer** (or show credentials card).

> “A viewer can explore dashboards, audit, and the knowledge graph — but cannot approve actions or change settings.”

Sign out. Log in as **operator**.

> “Operators run supervised tasks — the platform recommends, humans approve, then we execute.”

Optional: show **MFA** on admin login (30 seconds).

> “Enterprise customers enforce MFA; our demo realm has a pre-seeded authenticator so you’re not watching QR enrollment.”

---

## 2:30 — CI/CD failure scenario (4 min)

Switch to **superadmin**. On the console, start **cicd_failure** (or use `/demo` → Trigger CI failure).

> “We just pushed a change that broke the pipeline. Watch the CI/CD agent diagnose the failure.”

Navigate to **Agents** → CI/CD agent → latest task.

> “In **Advisory** mode the agent only recommends — it doesn’t auto-execute. That’s how most teams start.”

Open **Approvals**.

> “When we promote to **Supervised**, sub-0.85 confidence routes here. The operator approves — and our mock GitHub connector actually advances fixture state so the next read shows a green workflow.”

Approve the task. Open **Activity** and **Audit**.

> “Every action is hash-chained. Your security team can verify integrity on demand.”

---

## 6:30 — Incident & knowledge graph (3 min)

Console: start **prod_incident** (step through if presenting slowly).

> “An alert fires. The monitoring agent correlates services in the **knowledge graph** — blast radius before we scale.”

Open **Knowledge Graph**. Highlight impacted services.

> “Approvals aren’t bureaucracy — they’re policy. OPA and confidence scoring decide when humans stay in the loop.”

---

## 9:30 — LLM cost & observability (2 min)

Open **LLM Observability**.

> “Every model call is tracked — tokens, latency, cost. FinOps and platform teams get one pane of glass.”

Console: **Inject cost spike** (or run **cost_spike** scenario).

> “When spend jumps 38%, the cost agent surfaces rightsizing — same approval pattern as incidents.”

---

## 11:30 — Compliance & audit integrity (2 min)

Open **Compliance**. Start **compliance_audit** scenario if not already running.

> “Evidence collection, DSR workflows, and framework scores — ready for SOC2/GDPR conversations.”

Console: **Inject tamper** → open **Audit** → **Verify chain**.

> “This is deliberate corruption — verify fails. In production you’d page on this. The demo auto-reverts so the next prospect gets a clean chain.”

---

## 13:30 — Enterprise progression (1.5 min)

Console → **Feature Gates**: toggle **SSO / SAML**, **Fine-Tuning**, **Air-Gapped**.

Open **Settings → Features**.

> “Same binary, different tiers — Starter, Pro, Enterprise — without redeploying. Your CISO sees SSO; your ML lead sees fine-tuning isolation.”

Branding tab: set client name to prospect name.

> “White-label ready for your QBR screenshots.”

---

## 15:00 — Close (30 sec)

> “We’ve covered read and write paths, human-in-the-loop approvals, audit integrity, LLM governance, and compliance — on mock connectors today, your GitHub and Kubernetes tomorrow. Next step: a POC namespace in your staging cluster with two real connectors.”

Offer: send **DEMO_PLAYBOOK** + pilot checklist.

---

## Console cheat sheet (presenter)

| Beat | Console action |
|------|----------------|
| Slow down story | Scenarios → **Pause** → **Next step** |
| Force approval | Agents → confidence **0.72** |
| Degraded connector | Connectors → **unhealthy** |
| Fresh timestamps | Time → **−1 day** |
| Clean exit | Reset → **all** (super_admin) |

# Risk Classifier Service

Classifies each `(tenant, agent, environment)` tuple per EU AI Act Annex III and gates agent execution.

## Usage

Integrated via `api-gateway` at `/api/v1/eu-ai-act/classifications/*`. The orchestrator calls `POST /classifications/check` before each agent task.

## Risk levels

- `minimal` — default for non-critical agents
- `limited` — critical infrastructure agents in non-production
- `high` — production critical infrastructure (forces supervised mode minimum)
- `prohibited` — blocks execution (Article 5 overlap)

## Seeds

Annex III category reference: `seeds/annex_iii_categories.yaml`

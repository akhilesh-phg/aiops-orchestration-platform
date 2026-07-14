# Keycloak AML Sanctions Screening Webhook

On user registration (`REGISTER` / admin user create), Keycloak must call the API Gateway sanctions screening endpoint before the account is activated.

## Endpoint

```
POST /api/v1/aml/keycloak/user-created
Content-Type: application/json
```

### Payload (Keycloak event format)

```json
{
  "userId": "<uuid>",
  "username": "jdoe",
  "firstName": "Jane",
  "lastName": "Doe"
}
```

### Response

- `activation_allowed: false` — user matched sanctions list (score ≥ 0.95); block Keycloak activation
- `activation_allowed: true` — clear or manual review only (0.85–0.95)

## Keycloak configuration

1. Enable realm events (`eventsEnabled: true` in `infra/keycloak/realm-aiops.json`).
2. Configure an HTTP event listener (custom SPI or `keycloak-events` extension) pointing to:

   ```
   ${API_GATEWAY_URL}/api/v1/aml/keycloak/user-created
   ```

3. Filter events: `REGISTER`, `ADMIN_USER_CREATE`.
4. On `activation_allowed: false`, disable the user or reject the registration flow.

## Recurring screening

Schedule daily rescreening of active subjects:

```
POST /api/v1/aml/screening/recurring
```

Lists screened: OFAC SDN, EU Consolidated, UN Sanctions, UK HMT, PEP.

## Screening thresholds

| Score | Status | Action |
|-------|--------|--------|
| ≥ 0.95 | blocked | Deny activation |
| 0.85–0.94 | review | Open manual review case |
| < 0.85 | clear | Allow activation |

Matching uses Jaro-Winkler fuzzy name comparison against seeded lists in `services/api-gateway/seeds/sanctions_lists.yaml`.

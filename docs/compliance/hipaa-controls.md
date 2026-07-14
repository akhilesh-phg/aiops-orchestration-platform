# HIPAA BAA Readiness

Controls for healthcare customers requiring Business Associate Agreement readiness.

| HIPAA Reference | Requirement | Platform Implementation |
|-----------------|-------------|------------------------|
| 164.308(a)(6) | Security incident procedures | Monitoring Agent + audit trail |
| 164.312(a)(1) | Access control | RBAC + ABAC + MFA via Keycloak |
| 164.312(b) | Audit controls | Immutable audit log (7-year retention) |
| 164.312(e)(2) | Encryption | TLS in transit, TDE at rest, Vault transit |
| 164.514 | De-identification | PII detection (Presidio) + prompt sanitizer |

## PHI Isolation Mode

Install the `hipaa-phi-mode` module from the marketplace to enable:

- Enhanced audit logging for PHI-adjacent actions
- RESTRICTED classification enforcement on LLM egress
- Separate Vault transit key for PHI fields

## BAA Template

A Business Associate Agreement template is available for enterprise customers. Platform design ensures PHI remains within the customer environment (on-prem or dedicated single-tenant cloud).

# HIPAA Contingency Plan — Emergency Mode Operation

During disaster, platform operates in **read-only emergency mode**:

- Agent autonomous actions disabled; Supervised mode only.
- PHI access limited to break-glass roles with MFA.
- All actions logged to immutable audit trail.

Activation: `kubectl set env deployment/api-gateway EMERGENCY_MODE=true`

# GDPR Control Mapping

| Article | Right / Obligation | Platform Implementation |
|---------|-------------------|------------------------|
| Art. 5 | Data minimization | Prompt sanitizer, data classification |
| Art. 15 | Right of access | DSR workflow — `/api/v1/compliance/dsr` |
| Art. 17 | Right to erasure | DSR erasure with resource deletion log |
| Art. 20 | Data portability | DSR export to machine-readable JSON |
| Art. 30 | Records of processing | Immutable audit trail |
| Art. 35 | DPIA | `docs/compliance/dpias/` per agent |

## Data Residency

Configure via `/api/v1/compliance/residency`:

- **EU**: Primary region `eu`, LLM egress configurable
- **On-prem**: All data local, LLM egress disabled
- **Air-gapped**: `POST /api/v1/compliance/residency/air-gapped`

## Retention

Default retention policies enforced nightly by the Retention Policy Engine. Customize via `/api/v1/compliance/retention`.

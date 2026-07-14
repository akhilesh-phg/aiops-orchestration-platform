# Expert Determination — HIPAA 164.514(b)(1)

A qualified statistician attests that the risk of re-identification is very small.

**Workflow:**

1. Apply Safe Harbor via `POST /api/v1/deidentify` with `method=safe_harbor`.
2. Statistician reviews residual risk on sample dataset.
3. Sign attestation stored in compliance evidence bundle.
4. Re-identification risk review annually.

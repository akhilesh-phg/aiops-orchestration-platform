# HIPAA Contingency Plan — Data Backup Plan (164.308(a)(7)(ii)(A))

- **Scope:** PostgreSQL (PHI tables), audit log, compliance cases.
- **Frequency:** Continuous WAL + daily full backup.
- **Retention:** 35 days online; 7 years archive per BAA.
- **Encryption:** AES-256 at rest; Vault transit for PHI HMAC keys.
- **Verification:** `POST /api/v1/dr/tests/run` quarterly.

# CUI Handling — NIST SP 800-171

Controlled Unclassified Information (CUI) requires:

1. **Classification:** `DataClassifier` tags `export_control=cui`; storage inherits tag.
2. **Access:** Role-based; US-person rules when combined with ITAR.
3. **Encryption:** FIPS 140-3 validated modules (`fips.crypto.modules` control).
4. **Audit:** All CUI access logged to hash-chained audit trail.

110 SP 800-171 controls mapped via `framework=sp_800_171` in `compliance_framework_mappings`.

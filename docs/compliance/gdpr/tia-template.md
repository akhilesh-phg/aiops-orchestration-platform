# Transfer Impact Assessment (TIA) Template

Per EDPB Recommendations 01/2020 on supplementary measures.

## 1. Transfer description

- **Data exporter:** [Customer legal entity]
- **Data importer:** [Sub-processor name]
- **Categories of data:** [prompts, logs, metadata]
- **Purpose:** [AI agent orchestration]
- **Source region:** [e.g., EU]
- **Destination region:** [e.g., US]

## 2. Legal mechanism

- [ ] Adequacy decision (Art. 45)
- [ ] Standard Contractual Clauses (Art. 46 + Decision 2021/914)
- [ ] Binding Corporate Rules (Art. 47)
- [ ] Derogation (Art. 49)

## 3. Assessment of laws in destination country

Document government access laws, surveillance frameworks, and redress mechanisms.

## 4. Supplementary measures

- Encryption in transit (TLS 1.3) and at rest
- Pseudonymisation of prompts before transfer
- Contractual audit rights
- Data minimisation

## 5. Conclusion

- [ ] Transfer may proceed
- [ ] Transfer blocked — additional measures required

**Reviewer:** DPO sign-off required (`POST /api/v1/dpo/cases/{id}/signoff`)

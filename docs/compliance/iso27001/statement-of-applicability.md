# Statement of Applicability (SoA) — ISO 27001:2022

| Annex A | Control theme | Applicable | Implementation | Platform control |
|---------|---------------|------------|----------------|------------------|
| A.5.1–A.5.37 | Organizational | Yes | Policies, roles, supplier management | `vendor.subprocessor_inventory`, `risk.register.iso31000` |
| A.6.1–A.6.8 | People | Yes | Training, screening, remote work | `training.compliance_tracking` |
| A.7.1–A.7.14 | Physical | Partial | Cloud provider physical security | Vendor DPAs |
| A.8.1–A.8.34 | Technological | Yes | Crypto, logging, development | See `seeds/framework_controls.yaml` mappings |

Generated artifact: run `seed_compliance_platform` and export `/api/v1/compliance/controls?framework=iso27001`.

All 93 Annex A controls are mapped in `compliance_framework_mappings` with `framework=iso27001`.

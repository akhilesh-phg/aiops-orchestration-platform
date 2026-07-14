# EU AI Act — Control Mapping

| Article | Control | Platform primitive |
|---------|---------|-------------------|
| Art. 4 | AI literacy | `ai_literacy_completions`, onboarding module |
| Art. 5 | Prohibited practices | `policies/opa/eu_ai_act_prohibitions.rego` |
| Art. 6 + Annex III | Risk classification | `services/risk-classifier`, `risk_classifications` |
| Art. 9 | Risk management | `risk_register`, confidence scoring |
| Art. 10 | Data governance | `dataset_lineage`, Qdrant `dataset_id` payload |
| Art. 11 + Annex IV | Technical documentation | `AnnexIVReportService` |
| Art. 12 | Record-keeping | `audit_log` + `AuditEventType` EU AI Act events |
| Art. 13 | Transparency to deployers | `docs/compliance/system-cards/` |
| Art. 14 | Human oversight | Kill switch, approval engine, operating modes |
| Art. 25 | Value chain (GPAI) | `gpai_model_passports`, `llm_interactions.model_passport_id` |
| Art. 27 | FRIA | `compliance_cases` (`case_type=fria`) |
| Art. 50 | Transparency to natural persons | Transparency middleware (Slack + web) |

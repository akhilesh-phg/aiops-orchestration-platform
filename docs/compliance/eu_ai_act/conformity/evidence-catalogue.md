# Conformity Assessment Evidence Catalogue

| Control area | Evidence source | API / location |
|--------------|-----------------|----------------|
| QMS | QMS docs + CI gate | `docs/compliance/qms/`, `.github/workflows/qms-check.yml` |
| Technical docs | Annex IV report | `GET /api/v1/reports/annex-iv` |
| Risk management | Risk register | `GET /api/v1/risks/heatmap` |
| Post-market | Drift metrics | `POST /api/v1/eu-ai-act/post-market/drift` |
| Incidents | Serious incidents | `POST /api/v1/eu-ai-act/incidents` |
| Control tests | Test results | `GET /api/v1/compliance/controls/{key}/results` |

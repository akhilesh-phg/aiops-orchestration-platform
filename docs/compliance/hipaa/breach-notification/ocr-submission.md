# OCR (HHS) Submission Workflow

1. Open `compliance_cases` with `case_type=hipaa_breach` (60-day SLA).
2. Review auto-generated drafts from `POST /api/v1/hipaa/breach`.
3. Submit at [HHS Breach Portal](https://ocrportal.hhs.gov/ocr/breach/wizard_breach.jsf).
4. Record submission: `PATCH` case with `hhs_notified_at` timestamp.

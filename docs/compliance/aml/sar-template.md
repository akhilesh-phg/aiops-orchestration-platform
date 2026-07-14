# Suspicious Activity Report (SAR) Template

## Filing institution
- Name: {{ institution_name }}
- FinCEN BSA ID: {{ bsa_id }}

## Subject information
- Customer ID: {{ customer_id }}
- Name: {{ customer_name }}
- Account(s): {{ accounts }}

## Suspicious activity
- Date range: {{ date_from }} to {{ date_to }}
- Total amount: {{ amount }} {{ currency }}
- Activity type: {{ activity_type }}
- Rule triggered: {{ rule_name }}

## Narrative
{{ narrative }}

## Supporting documentation
- Transaction IDs: {{ transaction_ids }}
- Agent action logs: {{ agent_logs }}

## Filing officer
- Name: {{ officer_name }}
- Date: {{ filing_date }}

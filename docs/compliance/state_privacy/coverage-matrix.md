# US State Privacy Laws — Coverage Matrix

## Supported jurisdictions

| State | Law | Sale opt-out | Sharing opt-out | GPC honored | Sensitive PI limits |
|-------|-----|-------------|-----------------|-------------|---------------------|
| California | CCPA / CPRA | Yes | Yes | Yes (required) | Yes |
| Virginia | VCDPA | Yes | Yes | Best effort | Yes |
| Connecticut | CTDPA | Yes | Yes | Best effort | Yes |
| Utah | UCPA | Yes | No (sale only) | Best effort | No |
| Colorado | CDPA | Yes | Yes | Best effort | Yes |

## Platform preference taxonomy

| Field | Description | API field |
|-------|-------------|-----------|
| Sale opt-out | Do not sell personal information | `sale_opt_out` |
| Sharing opt-out | Do not share for cross-context behavioral advertising | `sharing_opt_out` |
| Targeted ad opt-out | Do not use for targeted advertising | `targeted_ad_opt_out` |
| Sale of data flag | Whether data is currently sold | `sale_of_data` |
| GPC signal | Global Privacy Control applied | `gpc_signal` |
| Sensitive categories | Limit use of sensitive personal information | `sensitive_categories` |

## Sensitive personal information categories

Mapped per CPRA §1798.140(ae) and equivalent state definitions:

- Government identifier
- Financial account number
- Precise geolocation
- Racial or ethnic origin
- Religious beliefs
- Union membership
- Genetic data
- Biometric data
- Health data
- Sex life or sexual orientation
- Citizenship or immigration status
- Email or message content (CPRA)
- Children's data

## Global Privacy Control (GPC)

When a browser sends `Sec-GPC: 1`:

1. Web middleware forwards the signal to the API on authenticated requests
2. `POST /api/v1/privacy/gpc?subject_id={id}` applies opt-out preferences automatically
3. `sale_opt_out`, `sharing_opt_out`, and `targeted_ad_opt_out` are set to `true`
4. `sale_of_data` is set to `false`

## API endpoints

```
GET  /api/v1/privacy/preferences/{subject_id}
PUT  /api/v1/privacy/preferences/{subject_id}
POST /api/v1/privacy/gpc?subject_id={subject_id}   (reads Sec-GPC header)
GET  /api/v1/privacy/state-laws/coverage
```

## Last reviewed

2026-05-24

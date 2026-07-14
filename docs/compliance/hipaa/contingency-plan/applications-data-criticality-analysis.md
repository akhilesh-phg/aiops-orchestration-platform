# Applications and Data Criticality Analysis

| Asset | Criticality | PHI | Backup tier |
|-------|-------------|-----|-------------|
| API Gateway | Critical | Yes (indirect) | Tier 1 |
| PostgreSQL | Critical | Yes | Tier 1 |
| Agent Runtime | High | Possible | Tier 1 |
| Redis | High | Cache only | Tier 2 |
| Qdrant / Neo4j | Medium | Metadata | Tier 2 |

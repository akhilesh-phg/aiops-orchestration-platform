# AIOps Platform Helm Chart

Single `helm install` deploys the AIOps Orchestration Platform to any Kubernetes 1.27+ cluster.

## Quick start

```bash
# On-premises profile
helm install aiops-platform ./infra/helm/aiops-platform \
  -f infra/helm/aiops-platform/values.yaml \
  -f infra/helm/aiops-platform/values-onprem.yaml \
  --set postgres.auth.password="$(openssl rand -base64 24)" \
  --set neo4j.auth.password="$(openssl rand -base64 24)" \
  -n aiops --create-namespace

# AWS / EKS profile
helm install aiops-platform ./infra/helm/aiops-platform \
  -f infra/helm/aiops-platform/values.yaml \
  -f infra/helm/aiops-platform/values-aws.yaml \
  --set ingress.host=aiops.example.com \
  --set ingress.annotations."alb\.ingress\.kubernetes\.io/certificate-arn"=arn:aws:acm:... \
  -n aiops --create-namespace
```

## Profiles

| File | Use case |
|------|----------|
| `values.yaml` | Defaults |
| `values-onprem.yaml` | Self-hosted K8s, MinIO, local storage |
| `values-aws.yaml` | EKS, ALB ingress, RDS/ElastiCache hooks |

## Upgrade / rollback

```bash
helm upgrade aiops-platform ./infra/helm/aiops-platform -f values.yaml -n aiops
helm rollback aiops-platform 1 -n aiops
helm uninstall aiops-platform -n aiops
```

See [docs/operations/deployment-runbook.md](../../../docs/operations/deployment-runbook.md) for full procedures.

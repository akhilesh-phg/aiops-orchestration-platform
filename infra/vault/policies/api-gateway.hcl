# API Gateway service policy — least privilege for Phase 1

path "secret/data/connectors/*" {
  capabilities = ["create", "read", "update", "delete", "list"]
}

path "transit/encrypt/tenant-key" {
  capabilities = ["update"]
}

path "transit/decrypt/tenant-key" {
  capabilities = ["update"]
}

path "transit/keys/tenant-key" {
  capabilities = ["read"]
}

path "auth/token/lookup-self" {
  capabilities = ["read"]
}

path "auth/token/renew-self" {
  capabilities = ["update"]
}

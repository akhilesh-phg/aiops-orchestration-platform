#!/bin/sh
set -e

echo "Initializing Vault engines and policies..."

vault secrets enable -path=secret kv-v2 2>/dev/null || true
vault secrets enable transit 2>/dev/null || true

vault write -f transit/keys/tenant-key type=aes256-gcm96 2>/dev/null || true

vault policy write api-gateway /vault/policies/api-gateway.hcl 2>/dev/null || true

vault auth enable approle 2>/dev/null || true

vault write auth/approle/role/api-gateway \
  token_policies="api-gateway" \
  token_ttl=1h \
  token_max_ttl=4h \
  secret_id_ttl=0 2>/dev/null || true

ROLE_ID=$(vault read -field=role_id auth/approle/role/api-gateway/role-id)
SECRET_ID=$(vault write -f -field=secret_id auth/approle/role/api-gateway/secret-id)

echo "Vault initialization complete."
echo "  AppRole role_id: ${ROLE_ID}"
echo "  AppRole secret_id: ${SECRET_ID}"
echo "  Transit key: tenant-key"
echo "  KV path: secret/"

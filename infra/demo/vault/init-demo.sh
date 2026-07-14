#!/bin/sh
# Initialize Vault paths for demo only — never writes to secret/*
set -e

export VAULT_ADDR="${VAULT_ADDR:-http://vault:8200}"
export VAULT_TOKEN="${VAULT_TOKEN:-demo-root-token}"

echo "Waiting for Vault..."
until vault status >/dev/null 2>&1; do sleep 2; done

vault secrets enable -path=secret/demo kv-v2 2>/dev/null || true

vault kv put secret/demo/github token=demo-github-token
vault kv put secret/demo/kubernetes token=demo-k8s-token
vault kv put secret/demo/slack token=demo-slack-token

vault secrets enable transit 2>/dev/null || true
vault write -f transit/keys/demo-tenant-key 2>/dev/null || true

echo "Demo Vault initialized (secret/demo/* only)"

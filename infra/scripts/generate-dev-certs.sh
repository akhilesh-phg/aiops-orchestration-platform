#!/usr/bin/env bash
# Generate self-signed TLS certificates for local secure development.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CERTS_DIR="${SCRIPT_DIR}/../certs"
DAYS=365

mkdir -p "${CERTS_DIR}"/{postgres,redis,neo4j,vault,keycloak,traefik}

generate_ca() {
  if [[ -f "${CERTS_DIR}/ca.crt" ]]; then
    echo "CA already exists at ${CERTS_DIR}/ca.crt"
    return
  fi
  openssl req -x509 -newkey rsa:4096 -sha256 -days "${DAYS}" -nodes \
    -keyout "${CERTS_DIR}/ca.key" \
    -out "${CERTS_DIR}/ca.crt" \
    -subj "/CN=AIOps Dev CA/O=AIOps Platform"
}

generate_server_cert() {
  local name="$1"
  local dir="$2"
  local san="$3"

  if [[ -f "${dir}/server.crt" ]]; then
    echo "Certificate exists: ${dir}/server.crt"
    return
  fi

  openssl req -newkey rsa:2048 -nodes \
    -keyout "${dir}/server.key" \
    -out "${dir}/server.csr" \
    -subj "/CN=${name}/O=AIOps Platform"

  openssl x509 -req -in "${dir}/server.csr" \
    -CA "${CERTS_DIR}/ca.crt" -CAkey "${CERTS_DIR}/ca.key" -CAcreateserial \
    -out "${dir}/server.crt" -days "${DAYS}" -sha256 \
    -extfile <(printf "subjectAltName=%s" "${san}")

  rm -f "${dir}/server.csr"
}

generate_ca

generate_server_cert "postgres" "${CERTS_DIR}/postgres" "DNS:postgres,DNS:localhost"
generate_server_cert "redis" "${CERTS_DIR}/redis" "DNS:redis,DNS:localhost"
generate_server_cert "neo4j" "${CERTS_DIR}/neo4j" "DNS:neo4j,DNS:localhost"
generate_server_cert "vault" "${CERTS_DIR}/vault" "DNS:vault,DNS:localhost"
generate_server_cert "keycloak" "${CERTS_DIR}/keycloak" "DNS:keycloak,DNS:localhost"

# Traefik / generic local certs
cp "${CERTS_DIR}/vault/server.crt" "${CERTS_DIR}/traefik/local.crt"
cp "${CERTS_DIR}/vault/server.key" "${CERTS_DIR}/traefik/local.key"

# Redis expects specific filenames
cp "${CERTS_DIR}/redis/server.crt" "${CERTS_DIR}/redis/redis.crt"
cp "${CERTS_DIR}/redis/server.key" "${CERTS_DIR}/redis/redis.key"
cp "${CERTS_DIR}/ca.crt" "${CERTS_DIR}/redis/ca.crt"

# Neo4j expects specific filenames
cp "${CERTS_DIR}/neo4j/server.crt" "${CERTS_DIR}/neo4j/public.crt"
cp "${CERTS_DIR}/neo4j/server.key" "${CERTS_DIR}/neo4j/private.key"

# Keycloak expects tls.crt / tls.key
cp "${CERTS_DIR}/keycloak/server.crt" "${CERTS_DIR}/keycloak/tls.crt"
cp "${CERTS_DIR}/keycloak/server.key" "${CERTS_DIR}/keycloak/tls.key"

# Vault expects vault.crt / vault.key
cp "${CERTS_DIR}/vault/server.crt" "${CERTS_DIR}/vault/vault.crt"
cp "${CERTS_DIR}/vault/server.key" "${CERTS_DIR}/vault/vault.key"

echo "Dev TLS certificates generated in ${CERTS_DIR}"

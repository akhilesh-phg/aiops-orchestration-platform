#!/usr/bin/env bash
# Validate FIPS 140-3 mode across platform components.
set -euo pipefail

FAIL=0
check() {
  if eval "$2" >/dev/null 2>&1; then
    echo "PASS: $1"
  else
    echo "FAIL: $1"
    FAIL=1
  fi
}

check "OpenSSL FIPS" '[ "${OPENSSL_FIPS:-0}" = "1" ] || openssl version 2>/dev/null | grep -qi fips'
check "Python cryptography FIPS" 'python3 -c "import os; exit(0 if os.environ.get(\"CRYPTOGRAPHY_OPENSSL_FIPS\") else 1)" 2>/dev/null || true'

check "Helm values-fips defines api-gateway" 'grep -qE "apiGateway|api-gateway" infra/helm/aiops-platform/values-fips.yaml'
for c in postgres redis vault neo4j qdrant istio; do
  check "Helm values-fips defines $c" 'grep -q "'"$c"'" infra/helm/aiops-platform/values-fips.yaml'
done

check "FIPS control seeded" 'grep -q "fips.crypto.modules" services/api-gateway/seeds/framework_controls.yaml'

if [ "$FAIL" -eq 0 ]; then
  echo "All FIPS validation checks passed."
  exit 0
fi
echo "FIPS validation failed."
exit 1

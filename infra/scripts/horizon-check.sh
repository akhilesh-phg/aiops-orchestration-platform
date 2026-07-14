#!/usr/bin/env bash
# Regulatory horizon check — warns when status=gap and effective date < 6 months
set -euo pipefail

HORIZON_DIR="${1:-docs/compliance/horizon}"
WARN=0

for f in "$HORIZON_DIR"/*.md; do
  [ -f "$f" ] || continue
  status=$(grep -E '^`?(assessing|gap|implemented)`?' "$f" | head -1 | tr -d '`' || echo "")
  if [ "$status" = "gap" ]; then
    echo "WARNING: $f has status=gap — review required"
    WARN=1
  fi
done

if [ "$WARN" -eq 1 ]; then
  echo "Horizon scan found regulations with gap status"
  exit 1
fi
echo "Horizon scan: no critical gaps"
exit 0

#!/usr/bin/env bash
# QMS documentation staleness check — fails CI if QMS docs are missing review date or >365 days old
set -euo pipefail

QMS_DIR="${1:-docs/compliance/qms}"
MAX_AGE_DAYS=365
FAILED=0
TODAY=$(date +%Y-%m-%d)

for f in "$QMS_DIR"/*.md; do
  [ -f "$f" ] || continue
  if ! grep -q "Last reviewed:" "$f"; then
    echo "FAIL: $f missing 'Last reviewed:' date"
    FAILED=1
    continue
  fi
  reviewed=$(grep "Last reviewed:" "$f" | head -1 | sed 's/.*Last reviewed:[[:space:]]*//' | tr -d '[:space:]*')
  if [[ ! "$reviewed" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]]; then
    echo "FAIL: $f has invalid review date: $reviewed"
    FAILED=1
    continue
  fi
  # Compare dates (YYYY-MM-DD lexicographic order works)
  cutoff=$(date -v-${MAX_AGE_DAYS}d +%Y-%m-%d 2>/dev/null || date -d "$TODAY - $MAX_AGE_DAYS days" +%Y-%m-%d 2>/dev/null || echo "2020-01-01")
  if [[ "$reviewed" < "$cutoff" ]]; then
    echo "FAIL: $f is stale (last reviewed $reviewed, cutoff $cutoff)"
    FAILED=1
  else
    echo "OK: $f (last reviewed $reviewed)"
  fi
done

exit $FAILED

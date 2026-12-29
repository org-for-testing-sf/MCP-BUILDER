#!/usr/bin/env bash
# Extracts and filters warning events from a Kubernetes namespace

set -euo pipefail

NAMESPACE="${1:-default}"

echo "=== Fetching Warning Events for Namespace: $NAMESPACE ==="

if ! command -v kubectl &>/dev/null; then
  echo "Error: kubectl CLI is not installed or not in PATH."
  exit 1
fi

kubectl get events \
  -n "$NAMESPACE" \
  --field-selector type=Warning \
  --sort-by='.lastTimestamp' \
  -o custom-columns='LAST_SEEN:.lastTimestamp,TYPE:.type,REASON:.reason,OBJECT:.involvedObject.name,KIND:.involvedObject.kind,MESSAGE:.message'

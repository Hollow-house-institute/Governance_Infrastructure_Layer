#!/usr/bin/env bash
set -euo pipefail
mkdir -p runtime/bundles
ts=$(date -u +%Y%m%dT%H%M%SZ)
tar -czf "runtime/bundles/hhi_evidence_bundle_$ts.tar.gz" runtime/logs replay schema_registry survivability observability telemetry interoperability 2>/dev/null || true
sha256sum runtime/bundles/*.tar.gz > runtime/bundles/SIGNED_BUNDLE_SHA256SUMS

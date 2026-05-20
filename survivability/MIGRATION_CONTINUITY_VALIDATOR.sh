#!/usr/bin/env bash
set -euo pipefail
test -f replay/REPLAY_CONTINUITY_MANIFEST.json
test -f CHECKSUMS/GOVERNANCE_RUNTIME_CONTINUITY_SHA256SUMS
test -f schema_registry/governance_event_schema.json
echo "Migration continuity validation passed."

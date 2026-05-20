#!/usr/bin/env bash
set -euo pipefail
test -f provenance.json
test -f identifier_registry.json
test -f .github/governance/evidence_schema.json
test -f schema_registry/governance_event_schema.json
test -f governance_lineage/GOVERNANCE_LINEAGE_MAP.md
echo "Standards inheritance validation passed."

#!/usr/bin/env bash
set -euo pipefail
grep -R "Behavioral Drift\|Decision Boundary\|Stop Authority\|Governance Telemetry\|Execution-Time Governance" . --exclude-dir=.git >/dev/null
echo "Terminology drift validation passed."

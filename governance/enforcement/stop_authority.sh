#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
exec python3 -IB governance/enforcement/telemetry_input.py check "$@"

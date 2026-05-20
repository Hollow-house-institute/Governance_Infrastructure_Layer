#!/usr/bin/env bash
set -euo pipefail
mkdir -p runtime/heartbeat
date -u +"%Y-%m-%dT%H:%M:%SZ" > runtime/heartbeat/HEARTBEAT

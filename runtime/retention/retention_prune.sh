#!/usr/bin/env bash
set -euo pipefail
find runtime/logs/archive -type f -mtime +90 -name "*.jsonl" -print -delete 2>/dev/null || true

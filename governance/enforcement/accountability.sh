#!/bin/bash
set -euo pipefail

ACTOR=$(whoami)
TIME=$(date -u)

echo "actor: $ACTOR | time: $TIME" >> runtime/logs/auth.log
echo "Escalation logged by $ACTOR at $TIME" >> runtime/logs/escalation.log

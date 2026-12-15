#!/usr/bin/env bash
# D01 — Nano Banana 3 demo generator (skeleton)
#
# Usage: ./generate.sh <stage>
#   env-master | env-layers | env-depth | env-normals | chr-master | chr-views | prop1
#
# Requires: GOOGLE_API_KEY with NB3 access (Google AI Studio, model pinned
# gemini-nano-banana-3, API v1beta). See WORKFLOWS.md for stages and gates.
set -euo pipefail
cd "$(dirname "$0")"

: "${GOOGLE_API_KEY:?set GOOGLE_API_KEY (Google AI Studio key with NB3 access)}"

STAGE="${1:?usage: ./generate.sh <env-master|env-layers|env-depth|env-normals|chr-master|chr-views|prop1>}"

python3 nb3.py "$STAGE"
echo "done: $STAGE (see outputs/usage-log.jsonl)"

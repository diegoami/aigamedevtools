#!/usr/bin/env bash
# usage: run_c.sh <round> — runs one Astra + GPT Image edit round via Codex on the subscription
set -euo pipefail
cd "$(dirname "$0")"
r=${1:-1}
sed "s#r1.png#r${r}.png#" "prompts/C-edit-r${r}.md" | codex exec -m gpt-6.2-astra -c model_reasoning_effort=medium --skip-git-repo-check -s workspace-write -C "$PWD" -i outputs/C/raw/ref-input.png -

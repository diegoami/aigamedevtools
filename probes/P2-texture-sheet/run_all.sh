#!/usr/bin/env bash
# Regenerates every artifact of the probe from scratch (arm C and B call external models; see README for cost).
# Prerequisites: python3 + Pillow + numpy; node + `cd fixture && npm i`; CHROME=<path to chrome-headless-shell>;
#                codex CLI logged in (arm C); a venv with torch + diffusers>=0.43 at $FLUX_VENV (arm B).
set -euo pipefail
cd "$(dirname "$0")"
python3 gen/ref_tile.py                                     # R: cerea-vice's current tile, as a reference
python3 gen/facade_a.py                                     # A: Claude procedural -> outputs/A/facade.png + outputs/layout.json
python3 -c "from PIL import Image; Image.open('outputs/A/facade.png').resize((1024,1536), Image.NEAREST).save('outputs/C/raw/ref-input.png')"
[ -n "${SKIP_C:-}" ] || ./run_c.sh "${C_ROUND:-2}"          # C: Astra + GPT Image edit of A's layout (prompts/C-edit-r<N>.md)
python3 gen/facade_c_post.py "outputs/C/raw/r${C_ROUND:-2}.png" outputs/C/facade.png
[ -n "${SKIP_B:-}" ] || "${FLUX_VENV:?}/bin/python" gen/facade_b_flux.py prompts/B-prompt-r${B_ROUND:-1}.txt outputs/B/raw
python3 gen/facade_b_post.py "outputs/B/raw/seed${B_SEED:?}.png" outputs/B/facade.png
node fixture/capture.mjs R A B C                            # needs CHROME
python3 gen/compose.py

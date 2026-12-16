# Skills

Recipes with a `ship` verdict, packaged so a game repo can install them (copy a folder to `.claude/skills/<name>/` in the game repo, or to `~/.claude/skills/`). Each skill is self-contained: scripts, palette, prompt template and the steps, taken from the probe that produced it.

| Skill | From | What |
| --- | --- | --- |
| [`vehicle-from-three-view`](vehicle-from-three-view/SKILL.md) | P9 | text → NB3 three-view sheet → fal Hyper3D Low Poly → real-size, palette-coloured vehicle GLB |
| [`shop-sign-sheet`](shop-sign-sheet/SKILL.md) | P7 | one NB3 call → nine palette-locked 512×128 shop signs |
| [`landmark-from-reference`](landmark-from-reference/SKILL.md) | P1 | NB3 reference → TRELLIS.2 (local) → cleaned, decimated landmark GLB (for distant landmarks) |

Status: the scripts were re-run from their skill folders on the probes' existing inputs and reproduce the committed outputs (taxi 2,644 triangles, 9 signs, Säule 6,000 triangles); the skills have **not** been installed and exercised inside a fresh Claude Code session or a game repo yet, and the API steps (NB3, fal, ComfyUI) were not re-run during packaging.

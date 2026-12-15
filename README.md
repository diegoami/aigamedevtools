# aigamedevtools

Test-drive lab for AI game-dev tools. We scout what r/aigamedev is actually using,
build small demos to compare candidates head-to-head, and keep what survives.

Comes out of: sculpt/form (image-to-3D) — our first experiment. Next up:
Nano Banana, TRELLIS.2, Hunyuan3D, Tripo, Meshy, Rodin, audio, NPC brains.

## Contents

| File | What it is |
| --- | --- |
| [`docs/research.md`](docs/research.md) | Curated tool list from r/aigamedev (Oct–Dec 2026), with pricing, licenses, source threads |
| [`docs/plan.md`](docs/plan.md) | Demo/test-drive methodology, phases, decision rules |
| [`docs/backlog.md`](docs/backlog.md) | Phased backlog: tasks, estimates, budgets, acceptance criteria |
| [`docs/results-template.md`](docs/results-template.md) | Template every demo copies into `demos/<ID>/` |

## Layout

```
docs/            research, plan, backlog, results template
demos/           one folder per test-drive, named after the backlog ID (D01, D02, ...)
  D02-trellis2/
    README.md    filled-in results doc
    inputs/      prompts + reference images (fixed benchmark set)
    outputs/     raw generator output, kept for comparison
    game-ready/  cleaned/decimated/baked versions that actually imported
scripts/         shared helpers (fal calls, Blender cleanup, import checks)
```

## Method in one line

Same inputs → every candidate → objective numbers (price, time, tris, textures,
import success) → 5-angle lit renders → license check with quoted terms →
adopt / pilot / pass verdict written down before moving on.

## Sources

- r/aigamedev top posts and threads, Oct–Dec 2026 (links inline in research.md)
- [aigamedevs/awesome-ai-tools-for-game-dev](https://github.com/aigamedevs/awesome-ai-tools-for-game-dev) (CC0) — 94 tools, 20 categories, 2026 refresh
- [Patch.gg image-to-3D benchmark](https://patch.gg/blog/best-image-to-3d-model-game-assets) (Nov 2026) — the pricing/method baseline we adapt
- Nano Banana 3 + open-source 3D pipeline context guide (Dec 12, 2026 gist)

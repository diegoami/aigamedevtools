# aigamedevtools

AI-tool probes for one customer: **[cerea-vice](https://github.com/diegoami/cerea-vice)**,
the geography-first driving game. We no longer test tools in the abstract —
each probe fills a named slot in that game (district identity, landmarks, textures,
requests, ambience) and is judged by whether it could ship there: right style
(palette, flat-shaded, C64-ish), runtime-clean, and worth its cost.

Customer rescope (Dec 2026): ETS2-style abstracted Berlin — "learn Berlin by
driving it" — one detailed city, navigation-learning core kept. Comes out of:
sculpt/form (image-to-3D), a first overengineered lab plan,
and the Dec 2026 reset documented in `docs/plan.md` and issue #1.

## Contents

| File | What it is |
| --- | --- |
| [`docs/plan.md`](docs/plan.md) | Why the lab exists, what cerea-vice needs, probe format, what got parked |
| [`docs/backlog.md`](docs/backlog.md) | Probes P1–P5 + contingent/parked items, with verdicts |
| [`docs/research.md`](docs/research.md) | The original r/aigamedev tool survey (kept as reference; tools enter only via a probe) |
| [`docs/results-template.md`](docs/results-template.md) | Probe results skeleton |

## Layout

```
docs/            plan, backlog, research, results template
probes/          one folder per probe (P1-facades, P2-textures, ...)
  P1-facades/
    README.md    slot, approach, screenshots (side-by-side vs game), verdict
    outputs/     artifacts as they'd ship into cerea-vice
parked/D01-nano-banana/  parked scaffold from the first plan (kept, not active)
```

## Rules

1. State the game slot in one sentence or the probe doesn't start.
2. Runtime-clean: artifacts must be committable — cerea-vice fetches nothing.
3. A side-by-side screenshot against the existing world decides look.

# aigamedevtools

AI-tool probes for a new driving game (name/repo TBD): ETS2-style abstracted
loadable place packs, navigation-learning core ("learn Berlin by driving
it"). **We test tooling, not full-fledged projects** — each probe answers one
tool question with a sample artifact (district identity, landmarks,
textures, ambience) and a verdict, so the real project gets built on tools
that earned their place. Cerea-vice stays as the demo; its palette-driven
flat-shaded look is the reference aesthetic until the new project decides
its own.

Comes out of: sculpt/form (image-to-3D), a first overengineered lab plan,
and the Dec 2026 reset documented in `docs/plan.md` and issue #1.

## Contents

| File | What it is |
| --- | --- |
| [`docs/plan.md`](docs/plan.md) | Purpose, scope boundary, target design, probe format, what got parked |
| [`docs/backlog.md`](docs/backlog.md) | Probes P0–P5 + contingent/parked items, with verdicts |
| [`docs/research.md`](docs/research.md) | The original r/aigamedev tool survey (kept as reference; tools enter only via a probe) |
| [`docs/results-template.md`](docs/results-template.md) | Probe results skeleton |

## Layout

```
docs/            plan, backlog, research, results template
assets/          curated, load-ready outputs (vehicles/ so far), see assets/README.md
probes/          one folder per probe (P0-districts, P1-landmarks, ...)
  P1-landmarks/
    README.md    tool question, approach, screenshots (side-by-side vs
                 reference aesthetic), verdict
    outputs/     sample artifacts in pack-loadable form
parked/D01-nano-banana/  parked scaffold from the first plan (kept, not active)
```

## Rules

1. State the tool question in one sentence or the probe doesn't start.
2. Artifacts must be pack-loadable (data + assets, no engine surgery); the
   reference constraint is that the game fetches nothing at runtime.
3. A side-by-side screenshot against the reference aesthetic decides look.

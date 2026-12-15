# Backlog — probes serving cerea-vice

One probe = one game slot, one artifact, one verdict (`ship / keep / drop`).
Effort in half-days (H). Budget = external spend; most probes are $0 (run on
existing subscriptions or open weights). Full context: `docs/plan.md`.

| ID | Probe | Game slot | Approach | Effort | Budget | Status | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P1 | **Façade variety** | one street corner block, in-game style | A: LLM-written procedural generators (window grids, shutters, rooflines, palette.ts colors) vs B: image-to-3D low-poly building (TRELLIS.2/Tripo, decimated hard); side-by-side screenshot vs current boxes | 1H | A: $0 · B: <$2 | todo | — |
| P2 | **Texture sheet** | façade/road surfaces on one block | palette-constrained tileable texture atlas (NB3 or local FLUX), committed as game asset; runtime-clean | 0.5H | <$1 | todo | — |
| P3 | **Taxi request variety** | request list in a taxi shift | subscription LLM generates 50 structured requests matching TAXI.md schema → committed JSON, loaded like any data | 0.5H | $0 | todo | — |
| P4 | **Ambience audio** | engine loop + town ambience + horn | Stable Audio Open / ACE-Step (open weights), committed as OGG | 0.5H | $0 | todo | — |
| P5 | **Passenger walk** | passenger approaches + enters taxi | procedural bob vs Mixamo/Kimodo retarget on low-poly person — only if P1-P4 leave appetite | 1H | $0 | parked | — |

## Contingent (revives only on a P-verdict)

| ID | Trigger | What |
| --- | --- | --- |
| C1 | P1 verdict = AI meshes win | image-to-3D bake-off (TRELLIS.2, Rodin, Tripo, Hunyuan3D, Meshy via one key) on a cerea-vice building brief |
| C2 | P2 verdict = ship + want more | texture pipeline hardening: multi-block atlas, palette enforcement script |
| C3 | P3 verdict = ship | bulk generation: districts-worth of requests/names/directions phrasing |

## Parked (issue #1 thread has the record)

- D01 NB3 field-station scene — scaffold kept in `demos/D01-nano-banana/`;
  first-person low-poly 3D doesn't consume painterly raster scenes. NB3's
  texture path lives on inside P2.
- D01b provider comparison, benchmark sets, review machinery.

## Rules (three, not ten)

1. State the game slot in one sentence or the probe doesn't start.
2. Runtime-clean: everything committed to cerea-vice, game fetches nothing.
3. Side-by-side screenshot against the existing world decides look —
   no rubric, your eye is the metric.

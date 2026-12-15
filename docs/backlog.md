# Backlog — probes serving cerea-vice

One probe = one game slot, one artifact, one verdict (`ship / keep / drop`).
Effort in half-days (H). Budget = external spend; most probes are $0 (run on
existing subscriptions or open weights). Full context: `docs/plan.md`.

| ID | Probe | Game slot | Approach | Effort | Budget | Status | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P0 | **District identity** | Mitte vs Kreuzberg vs Prenzlauer Berg block, in-game style | A: LLM-written procedural district generators (heights, window rhythms, rooflines, palette.ts variants) vs B: district texture sheets (NB3/FLUX, palette-constrained); side-by-side screenshot vs current boxes | 1H | A: $0 · B: <$1 | todo | — |
| P1 | **Landmark bake-off** | 2–3 hero landmarks (Fernsehturm, Brandenburg Gate, Siegessäule) | image-to-3D bake-off (TRELLIS.2 vs Rodin vs Tripo; Hunyuan3D/Meshy optional) on landmark briefs, decimated hard to low-poly; landmark count stays 5–8 total — fits the few-objects economics | 1H | <$8 | todo | — |
| P2 | **Texture sheet** | façade/road surfaces on one district block | palette-constrained tileable texture atlas (NB3 or local FLUX), committed as game asset; runtime-clean | 0.5H | <$1 | todo | — |
| P3 | **Mission variety** | route jobs between landmarks/districts | subscription LLM generates structured jobs (from/to, phrasing, sign-based directions) → committed JSON, loaded like any data | 0.5H | $0 | todo | — |
| P4 | **City ambience** | engine loop, U-Bahn rumble, horns, street noise | Stable Audio Open / ACE-Step (open weights), committed as OGG | 0.5H | $0 | todo | — |
| P5 | **Pedestrian walk** | pedestrians at crossings/landmarks | procedural bob vs Mixamo retarget on low-poly person — only if P0-P2 leave appetite | 1H | $0 | parked | — |

## Contingent (revives only on a P-verdict)

| ID | Trigger | What |
| --- | --- | --- |
| C2 | P0/P2 verdict = ship + want more | texture pipeline hardening: district style guide, multi-block atlases, palette enforcement script |
| C3 | P3 verdict = ship | bulk generation: districts-worth of jobs, street-name phrasing, landmark descriptions |

## Parked (issue #1 thread has the record)

- D01 NB3 field-station scene — scaffold kept in `parked/D01-nano-banana/`;
  first-person low-poly 3D doesn't consume painterly raster scenes. NB3's
  texture path lives on inside P0/P2.
- C1 as a generic bake-off — replaced by P1 (landmark-specific, the workload
  where image-to-3D economics actually fit).

## Rules (three, not ten)

1. State the game slot in one sentence or the probe doesn't start.
2. Runtime-clean: everything committed to cerea-vice, game fetches nothing.
3. Side-by-side screenshot against the existing world decides look —
   no rubric, your eye is the metric.

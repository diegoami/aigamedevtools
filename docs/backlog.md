# Backlog — tool probes

One probe = one tool question, one sample artifact, one verdict
(`ship / keep / drop`). Effort in half-days (H). Budget = external spend;
most probes are $0 (existing subscriptions or open weights). Context:
`docs/plan.md`. The lab tests tooling, not full-fledged projects — the game
gets built elsewhere on the winners.

Target: the new driving game (name/repo TBD) — ETS2-style abstracted LoD
maps, loadable place packs, navigation-learning core, Berlin as first city
pack. Its stack and visual style are its own decisions; probes test whether
tools can hit that bar, using cerea-vice's palette-driven flat-shaded look
as the reference aesthetic until the new project decides its own.

| ID | Probe | Target slot | Approach | Effort | Budget | Status | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P0 | **District identity** | Mitte vs Kreuzberg vs Prenzlauer Berg block | Claude first writes the district style guide as **parameter JSON** (eaves height, storeys, window rhythm, roofline, palette slots), proposing 3–4 directions per district. Then A: one generic Claude-written generator consumes it (the pack carries only the JSON) vs B: district texture sheets (NB3/FLUX, palette-constrained) on the reference boxes. Render → Claude critique → revise (≤3 rounds) before the owner's side-by-side | 1H | A: $0 · B: <$1 | todo | — |
| P1 | **Landmark bake-off** | 2–3 hero landmarks (Fernsehturm, Brandenburg Gate, Siegessäule) | A: Claude-written parametric builders (Three.js or Blender headless → GLB; the Fernsehturm is nearly all primitives) vs B: image-to-3D (TRELLIS.2 vs Rodin vs Tripo; Hunyuan3D/Meshy optional) + a Claude-written Blender pass: decimate, flat-shade, **bake to palette vertex colours** (raw PBR textures don't match the look). Same tri budget for both arms; landmark count stays 5–8 total | 1H | A: $0 · B: <$8 | todo | — |
| P2 | **Texture sheet** | façade/road surfaces on one block | A: Claude-written canvas/SVG texture generators (palette-locked by construction, extending cerea-vice's canvas signs), baked to PNG vs B: tileable atlas from NB3 or local FLUX + a palette-quantize script. The pack ships PNGs either way | 0.5H | A: $0 · B: <$1 | todo | — |
| P3 | **Mission variety** | route jobs between landmarks/districts | Code picks from/to and computes the route on the map graph. Claude writes only the wording (request phrasing, sign-based directions naming streets *from the route*) via structured outputs → JSON in a pack-like layout. A validator rejects any street/landmark name not on the route. TAXI.md is prior art | 0.5H | $0 | todo | — |
| P4 | **City ambience** | U-Bahn rumble, horns, street noise (engine/brakes/reverse already synthesized in `Sound.ts`) | A: Claude-written WebAudio synth layers (the existing `Sound.ts` approach, no assets) vs B: Stable Audio Open / ACE-Step loops (open weights, OGG). Claude can't listen, so the owner judges by ear | 0.5H | $0 | todo | — |
| P5 | **Pedestrian walk** | pedestrians at crossings/landmarks | procedural bob vs Mixamo retarget on low-poly person — only if P0-P2 leave appetite | 1H | $0 | parked | — |

## Contingent (revives only on a P-verdict)

| ID | Trigger | What |
| --- | --- | --- |
| C2 | P0/P2 verdict = ship + want more | pipeline hardening: full district style guide, multi-block atlases, palette enforcement script, recipe packaged as a Claude Code skill |
| C3 | P3 verdict = ship | bulk generation: districts-worth of jobs, street-name phrasing, landmark descriptions. On the subscription in Claude Code by default; as a repeatable API recipe, Message Batches (50% off) + structured outputs + the P3 validator |
| C4 | P1 verdict = B wins | wider image-to-3D bake-off (props, vehicles); the old D02 scope |

## Parked (issue #1 thread has the record)

- D01 NB3 field-station scene — scaffold kept in `parked/D01-nano-banana/`;
  NB3's texture path lives on inside P0/P2.
- C1/D02 as a generic bake-off — replaced by P1 (landmark-specific, the
  workload where image-to-3D economics actually fit, against a parametric
  Claude arm); C4 revives the wider version.

## Rules (three, not ten)

1. State the tool question in one sentence or the probe doesn't start.
2. Artifacts must be pack-loadable (data + assets, no engine surgery) — the
   reference constraint: the game fetches nothing at runtime.
3. A side-by-side screenshot against the reference aesthetic decides look —
   no rubric, your eye is the metric.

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
| P0 | **District identity** | Mitte vs Kreuzberg vs Prenzlauer Berg block | Can parameter-driven geometry distinguish districts better than texture sheets alone? Claude proposes 3–4 directions per district as parameter JSON (eaves height, storeys, window rhythm, roofline, palette slots). A: one generic Claude-written generator consumes the JSON vs B: palette-constrained NB3/FLUX sheets on reference boxes. Same layout and windshield pose, ≤3 revisions. **No Astra arm** — a second style-guide author duplicates Claude's work. Reuse P2-C's PNG for B if it wins | 1H | A: $0 · B: <$1 | todo | — |
| P1 | **Landmark bake-off** | 2–3 hero landmarks (Fernsehturm, Brandenburg Gate, Siegessäule) | Can image-to-3D beat parametric builders for recognisable landmarks at the same triangle budget? A: Claude-written Three.js or Blender builders → GLB (start with the mostly primitive Fernsehturm) vs B: TRELLIS.2, Rodin or Tripo (Hunyuan3D/Meshy optional) + Claude-written Blender pass to decimate, flat-shade and bake palette vertex colours → GLB. Keep 5–8 landmarks total. **No Astra arm** — no native mesh generation or distinct advantage as a second Blender script author | 1H | A: $0 · B: <$8 (actual ≈ $0.15, TRELLIS.2 local) | done ([probe](../probes/P1-landmarks/README.md)) | **ship**: TRELLIS.2 for distant landmarks (`assets/landmarks/`); near landmarks via fal untested |
| P2 | **Texture sheet** | One Gründerzeit façade on a Berlin block | Can reference-guided editing add character while preserving the flat-shaded look? A: Claude canvas/SVG → palette-locked PNG vs B: NB3/FLUX → quantized PNG. **Add C: Astra + GPT Image.** Supply A's layout and the palette. Request a front-on, unlit edit adding stucco bands, lintels and restrained shopfront detail. Mask openings, composite the original openings back, offset and edit repeat edges, then quantize by script → `facade.png`. Render three adjacent repeats on the same boxes. C could preserve A's alignment with less hand-authored ornament and less layout drift than B | 1H total · C: +0.5H (actual ≈30 min wall incl. B2 local edit, see probe README) | A: $0 · B/B2: $0 (open weights) · C: $0 (subscription) | done ([probe](../probes/P2-texture-sheet/README.md)) | **keep**: A baseline adopted; edit recipe (C/B2) kept, not adopted |
| P3 | **Mission variety** | One landmark-to-landmark fare with sign-based directions | Can the driver's view improve navigation cues over route data alone? Code computes the route. A: Claude writes from route data (see TAXI.md). **Add B: Astra with windshield screenshots.** Supply the same route, ordered street/sign IDs and captures just before each turn. Select visible cues and write the request and directions as structured JSON. Reject unknown IDs, incorrect turn order and names outside the route for both arms → `mission.json`. Compare wording beside the same approach screenshots. B could avoid cues hidden from the driver. Claude also has vision, so either model could reuse a winning recipe | 1H total · B: +0.5H | A: $0 · B: $0 | todo | — |
| P4 | **City ambience** | U-Bahn rumble, horns, street noise, pavement crowd (engine/brakes/reverse already in `Sound.ts`) | Can procedural synthesis match the sense of place of generated ambience loops? A: Claude-written synth (numpy, seamless by construction) baked offline to OGG vs B: hosted sound-effect generators on fal.ai (ElevenLabs SFX v2 with its loop option, Stable Audio 3 Small SFX), since open-weight Stable Audio Open is gated behind a licence click. Four 20-24 s scenes: street traffic, U-Bahn arrival/departure, distant horns, pavement crowd. **No Astra arm**. Owner judges by ear (listening page) | 0.5H | A: $0 · B: ≈ $0.30 (ElevenLabs $0.002/s, Stable Audio $0.028/clip) | done ([probe](../probes/P4-city-ambience/README.md)) | **ship Stable Audio** (interim assets in `assets/ambience/`; local Stable Audio Open pending licence) |
| P5 | **Pedestrian walk** | pedestrians at crossings/landmarks | procedural bob vs Mixamo retarget on low-poly person — only if P0-P2 leave appetite | 1H | $0 | parked | — |
| P7 | **Street life** | Shop signs, parked cars and pedestrians on the P2 block, judged in windshield views | Can generated assets make one block feel inhabited at windshield distance while staying pack-loadable and palette-locked? A: Claude-written (shop-sign PNGs drawn with the game's bundled fonts; cars and people as parameter JSON, generators stay in the fixture; people port cerea-vice's `People.ts`) vs B: NB3 for a shop-sign sheet (spelling checked by OCR) and pedestrian sprites (chroma-cut billboards, palette-locked). Cars have no B arm here: AI-mesh vehicles belong to C4, which revives only if P1 says AI meshes win. Same block, same poses, three renders: P2 façade only / +A / +B. Owner judges whether it feels like a town | 1H | A: $0 · B: ≤$1.50 (NB3, usage logged) | done ([probe](../probes/P7-street-life/README.md)) | **ship** the NB3 sign sheet (`assets/signs/`); rest superseded by P9/P10 |
| P8 | **Vehicles** | 5 Berlin vehicles in the P7 street: cream taxi, Trabant, delivery van, BVG double-decker, BVG articulated bus | Can image-to-3D beat parametric builders for recognisable vehicles at a low-poly budget (cars 1,500 tris, buses 2,500)? A: Claude-written parametric builders → GLB (palette per-face colours) vs B: NB3 reference image → TRELLIS.2 (local, via ComfyUI, pipeline from P1) → weld, decimate, orient and scale to real length, bake palette vertex colours → GLB. This is the C4 question asked early at the owner's request, while P1's verdict is still open. Judged in the P7 windshield scene next to P7's box cars. No Astra arm | 1H | A: $0 · B: ≈$0.25 (NB3 refs; TRELLIS local) | done ([probe](../probes/P8-vehicles/README.md)) | **drop** (both arms); follow-up P9 |
| P9 | **Vehicles, second attempt** | The five P8 vehicles, rebuilt | After P8 (both arms dropped): can a native low-poly generator give game-quality vehicles? NB3 three-view sheet per vehicle (side, top, front) → fal.ai Hyper3D Low Poly image-to-3D (triangle mesh at a target face count) → orient, fit to real dimensions, palette vertex colours → GLB. My own silhouette-loft idea was tried first and abandoned. Same vehicles, palette, scene and camera as P8, judged against P8's A and B. No Astra arm | 1H | fal $1.00 · NB3 ≈ $0.25 | done ([probe](../probes/P9-vehicle-loft/README.md)) | **ship** (assets in `assets/vehicles/`) |
| P10 | **People via TRELLIS.2** | Pedestrians on the P7 block as 3D figures | Can TRELLIS.2 (local, free) turn the NB3 pedestrian images into usable low-poly 3D people? Six NB3 figures (P7's sheet) → TRELLIS.2 via ComfyUI → clean, smooth, decimate to 1,500 tris, bake palette vertex colours (the game's People.ts colours) → GLB. Judged next to P7's box figures (A) and billboard sprites (B) in the same street. Never tested before. No Astra arm | 0.5H | $0 | done ([probe](../probes/P10-people-trellis/README.md)) | **keep**: mid-distance standing people; sprites remain the cheap option |
| P11 | **Map levels of detail** | The pack's road graph in levels 1-3 for a free-roam Berlin, each split into regions | Concept validated by the owner: level 1 main streets, 2 + secondary, 3 + tertiary (level 4 dropped), at different map scales; compared with cerea-vice's Verona maps (data volume), and region counts per budget. Generator (OSM → per-level, per-region graph JSON + validation) not started | 1H concept, generator TBD | $0 | concept validated; generator not started ([probe](../probes/P11-map-lod-concept/README.md)) | levels 1-3 adopted, level 4 dropped |
| P13 | **Sky and clouds** | The game's sky: gradient by hour plus clouds (cerea-vice has the gradient, no clouds) | Can generated assets give a convincing low-poly sky in the game's palette? A: Claude-written low-poly cloud meshes (clustered flattened icospheres) vs B: NB3 cloud sprite sheet as palette-locked billboards vs P: NB3 painted sky panorama on a dome vs F: fal Hyper3D Low Poly cloud meshes from NB3 three-view sheets. All over the same cerea-vice-style gradient sky, judged in the street scene at 08:00, midday and 16:30. No Astra arm | 1H | NB3 ≈ $0.3 · fal 3 × $0.20 = $0.60 | awaiting verdict ([probe](../probes/P13-sky-clouds/README.md)) | — |
| P6 | **Landmark sightlines** | Recognising the Fernsehturm before a turn without GPS | Can screenshot-guided placement make a turn easier to recognise without distorting the abstracted city layout? **Add Astra** against the unmodified pack placement. Give it the P1 landmark, one block, allowed placement/scale ranges and three fixed windshield captures along the approach. Revise only the landmark transform within those bounds (≤3 render rounds) → `landmark-placement.json` using existing pack fields. Owner compares before/after screenshots for a useful cue visible before the junction | 0.5H | $0 | contingent on P1 and a block accepting placement data | — |

**First Astra arm — P2-C (done, verdict keep).** Start with P2-A's façade and spend at most
0.5H and $1 on one edited PNG. The owner's windshield comparison decides
whether the extra detail belongs. If it ships, reuse the recipe in P0.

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

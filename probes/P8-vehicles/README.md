# P8 — Vehicles

- **Tool question (one sentence):** Can image-to-3D beat parametric builders for recognisable Berlin vehicles (cars and buses) at a low-poly budget?
- **Game slot:** traffic and parked vehicles in a city pack: one flat-shaded, palette-coloured GLB per vehicle type, seen at windshield distance.
- **Date:** 2026-12-15
- **Verdict:** **drop** (owner, 2026-12-16: "the vehicles suck"). Both arms rejected as built; a new attempt, P9 (silhouette loft), follows.

This is the backlog's C4 question ("wider image-to-3D bake-off: props, vehicles"), asked early at the owner's request while P1's verdict is still open. Five vehicles: cream Berlin taxi (Mercedes E-Class), Trabant 601, white delivery van, BVG double-decker, BVG articulated bus. Budgets: cars and van 1,500 triangles, buses 2,500. Palette: `palette.json` (16 colours). Real lengths/heights/widths in `vehicles.json`. Convention: +X forward, +Z kerb side, origin on the ground at mid-length.

## Arms

| Arm | Tool | Access | Model / version + settings |
| --- | --- | --- | --- |
| A | Claude-written parametric builders (frustums for bodies and greenhouses, wheels, lights, livery, doors, bellows), `gen/mesh.py`, `gen/vehicles_a.py` | this session | Claude Sonnet 5.5, one pass, no revision round |
| B | NB3 reference image per vehicle → TRELLIS.2 (int8, local, ComfyUI, pipeline from P1) → my pass: weld by position, drop floating fragments, decimate to budget, yaw-align to +X, fit to the real L×H×W, sample the texture per face, snap to palette, flat-shade → GLB | NB3: Gemini API (paid tier); TRELLIS.2: open weights (MIT), local RTX 4090 Laptop 16 GB, `--disable-dynamic-vram` | `gemini-nano-banana-3`, 5 images at 2K (3:2; 16:9 for the articulated bus; `prompts/ref-*.txt`); TRELLIS.2 default workflow settings, upsample 1536 |

Improvements to B's post-process over P1 (so P1's B isn't directly comparable): floater removal, orientation alignment, non-uniform fit to real dimensions. The front/back direction is set by hand with `--flip` after looking at the lineup (all five needed it). Not run: hosted generators (Tripo, Rodin, fal.ai catalog), Pixal3D.

## Recipe

```bash
cd probes/P8-vehicles && (cd fixture && npm i)
~/comfy-lab/geo-venv/bin/python gen/vehicles_a.py                                  # A -> outputs/A/*.glb
GOOGLE_API_KEY=... python3 gen/nb3.py prompts/ref-taxi.txt outputs/B/raw/ref-taxi.png 3:2 2K   # x5 (16:9 for bus_artic)
# ComfyUI running with the TRELLIS.2 models (see P1/P2), graph from P1: comfy/trellis2-api.json
python3 gen/trellis_run.py outputs/B/raw/ref-taxi.png outputs/B/raw/taxi-trellis.glb
~/comfy-lab/geo-venv/bin/python gen/b_postprocess.py outputs/B/raw/taxi-trellis.glb outputs/B/taxi.glb 4.92 1500 --flip --height 1.46 --width 1.85
CHROME=<chrome-headless-shell> node fixture/capture.mjs lineup A B && node fixture/capture.mjs street A B && python3 gen/compose.py
```
Pack-loadable artifacts: `outputs/A/*.glb`, `outputs/B/*.glb` (≈ 0.3 MB each; vertex colours only). Raw TRELLIS GLBs (41–47 MB each) are regenerable and git-ignored.

## Side-by-side

`shots/compare-lineup.png` (each vehicle, A | B, same camera), `shots/compare-street-drive.png` (windshield along the P2 block) and `shots/compare-street-across.png` (from the opposite kerb, ~12 m), A over B. For the earlier P7 box cars on the same block see `probes/P7-street-life/shots/compare-drive.png`.

Measured:
- **Triangles:** A 468–840 (well under budget); B exactly on budget (1,500 / 2,500) from 700k-triangle sources.
- **Palette:** both palette-only by construction; B used 5–11 of 16 colours per vehicle.
- **TRELLIS time:** taxi 153 s, Trabant 138 s, van 264 s, double-decker 255 s, articulated 102 s (no OOM at 1536 for these shapes).
- **Raw proportions (before my fit):** B's van came out 3.0 m tall × 2.5 m wide (real ≈ 2.7 × 2.0) and the double-decker 5.0 × 3.2 (real 4.05 × 2.55); the taxi was 1.65 × 2.13 (real 1.46 × 1.85). Generated shapes are plausible, not dimensionally true; the fit step is mandatory.

## Observations

- **Cars and vans: B has the better silhouette.** The generated taxi, Trabant and especially the Sprinter-type van carry real design features (raked windscreen, wing mirrors, grille, wheel arches) that my parametric boxes lack. At windshield distance they read as real vehicles. Up close they are crumpled, with spiky wheels.
- **Buses: A wins clearly.** A bus is long flat panels and repeated windows, which decimation destroys: B's buses show dark holes where the glass was and ragged walls; A's buses stay crisp, with doors, window bands and livery readable.
- **B's colour is coarse:** one palette vote per face means taxi roof sign, lights and trim mostly vanish; A sets them exactly.
- **Control:** A's vehicles are exact in length, height, width and orientation by construction; B needed orientation and a dimension fit, and a visual check per asset.
- **Effort:** B reused the P1 pipeline, so five vehicles took ~15 minutes of model time and one script change; A took one afternoon-style authoring pass for five types (the car generator is reusable across car types).
- **Not tested:** a higher budget (3–4k), a retopology/remeshing step instead of quadric decimation (no Blender here), baking colour from several samples per face, hosted generators with native low-poly output.

## Cost

| Arm | Spend ($) | Time | Iterations | Imports cleanly? |
| --- | --- | --- | --- | --- |
| A | 0 | authoring only | 1 | yes |
| B | NB3: 5 calls, ≈ 16k tokens ≈ **$0.25 estimated** (≈ $0.05 per 2K image; the API logs tokens, not dollars, check billing). TRELLIS.2: $0 (local) | TRELLIS 912 s total across the five | 1 per vehicle | yes |

License: not assessed (commercial use out of scope for the lab).

## Provisional recommendation (Claude's, not the verdict)

**keep, split by vehicle type.** Buses (and any long flat-sided vehicle): parametric, no contest. Cars and vans: image-to-3D gives a visibly better silhouette but only reaches game quality with a better low-poly step than quadric decimation; until then a parametric car with better proportions (using the generated model as a reference) is the safer route. This repeats P1's pattern: the generator is good, the 1,500-triangle squeeze is the weak link, so the next experiment is the post-process (remesh, higher budget), not another generator.

## Verdict

**drop** — owner, 2026-12-16, after seeing the lineup and street renders: "the vehicles suck". Claude agrees: A is toy-like boxes, B is crumpled and its buses are broken. Neither arm's recipe is kept. What survives: the NB3 reference prompts, the TRELLIS.2 ComfyUI pipeline and the post-process improvements (floater removal, orientation, dimension fit), reused by P9. The lesson recorded for P9: the 1,500-triangle squeeze, not the generator, was the weak link, and a good low-poly vehicle needs a deliberate profile and cross-sections.

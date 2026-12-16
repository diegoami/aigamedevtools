# P1 — Landmark bake-off

- **Tool question (one sentence):** Can image-to-3D beat parametric builders for recognisable Berlin landmarks at the same triangle budget?
- **Game slot:** one GLB per hero landmark in a city pack (flat-shaded, palette vertex colours, no textures), seen from the windshield before a turn.
- **Date:** 2026-12-15
- **Verdict:** **ship** (owner, 2026-12-16): NB3 reference → TRELLIS.2 for distant landmarks. Parametric arm not adopted. Assets: `assets/landmarks/`.

Three landmarks (the backlog says 2–3 now, 5–8 eventually): Fernsehturm (368 m), Brandenburg Gate (26 m), Siegessäule (67 m). Budget: 3,000 triangles each. Palette: `palette.json` (16 colours, stone/concrete/steel/red/white/gold/granite/patina).

## Arms

| Arm | Tool | Access | Model / version + settings |
| --- | --- | --- | --- |
| A | Claude-written parametric builders (Python mesh kit → GLB with per-face palette colours), `gen/mesh.py`, `gen/landmarks_a.py` | this session | Claude Sonnet 5.5; 1 draft + 1 critique round (Säule too stubby → base narrowed) |
| B | **NB3** reference image per landmark → **TRELLIS.2** (4B, int8) through ComfyUI → my pass: weld, decimate to 3,000, sample the texture per face, snap to palette, flat-shade → GLB | NB3: Gemini API (paid tier). TRELLIS.2: open weights (MIT), local RTX 4090 Laptop 16 GB, ComfyUI `d165b10` with `--disable-dynamic-vram`, official 3D workflow converted to an API graph (`gen/comfy_ui2api.py`, `comfy/trellis2-api.json`) | `gemini-nano-banana-3`, 3 images (2:3, 3:2, 2:3 at 2K; `prompts/ref-*.txt`); TRELLIS.2 default workflow settings, upsample 1536 (1024 for the Gate, see below), seed as shipped |

Not run: Rodin / Tripo / Hunyuan3D / Meshy (hosted ones need keys, Hunyuan3D's licence excludes the EU); Pixal3D (bundled in the same ComfyUI workflow) not downloaded. No Astra arm (per backlog).

## Recipe

```bash
cd probes/P1-landmarks && (cd fixture && npm i)
~/comfy-lab/geo-venv/bin/python gen/landmarks_a.py                         # A -> outputs/A/*.glb   (venv: trimesh numpy scipy rtree fast-simplification)
GOOGLE_API_KEY=... python3 gen/nb3.py prompts/ref-fernsehturm.txt outputs/B/raw/ref-fernsehturm.png 2:3 2K   # B reference images (3:2 for the Gate)
# ComfyUI running (python main.py --listen 127.0.0.1 --port 8188 --disable-dynamic-vram), TRELLIS.2 models in place (see README of P2 for the ComfyUI setup)
python3 gen/comfy_ui2api.py <3d_pixal3d_trellis2_image_to_model.json> comfy/trellis2-api.json 322 --set-bool 316=true
python3 gen/trellis_run.py outputs/B/raw/ref-fernsehturm.png outputs/B/raw/fernsehturm-trellis.glb [--res 1024]
python3 gen/b_postprocess.py outputs/B/raw/fernsehturm-trellis.glb outputs/B/fernsehturm.glb 368 3000
CHROME=<chrome-headless-shell> node fixture/capture.mjs A B && python3 gen/compose.py
```
Pack-loadable artifacts: `outputs/A/*.glb`, `outputs/B/*.glb` (≈ 0.3 MB each, vertex colours only). Raw TRELLIS GLBs (35–54 MB each) are regenerable and git-ignored; the NB3 reference PNGs are kept in `outputs/B/raw/`.

## Side-by-side

`shots/compare-hero.png` (3/4 view, 38° lens) and `shots/compare-street.png` (windshield eye height 1.25 m, 75° lens, game fog), rows = landmarks, columns = A | B. Same camera for both arms.

Measured:
- **Triangles:** A 1,096 / 1,224 / 1,380 (under budget, no effort spent filling it); B exactly 3,000 each (source meshes 450k–700k tris).
- **Palette:** both arms are palette-only by construction (A picks palette ids, B snaps sampled colours). B used 10 / 4 / 7 palette colours.
- **TRELLIS run time:** Fernsehturm 48 s, Säule 126 s, Gate 291 s at upsample 1024. At the default 1536 the **Gate ran out of VRAM** in the shape-VAE decode (a wide object makes more sparse voxels); the workflow's resolution knob fixed it. Fernsehturm and Säule fit at 1536.

## Observations

- **Reference images are the quiet win.** NB3 drew all three landmarks recognisably and correctly on the first try (red granite base and gold Victoria on the Säule, red/white antenna, the Quadriga on the Gate). That alone is a usable concept/spec step for either arm.
- **Likeness favours B, especially at distance.** At windshield range B's Fernsehturm (pod structure, antenna) and Säule (slender column, Victoria with wings, gallery ring) read as the real thing more than A's. My first Säule was visibly stubby (a proportion mistake of mine, since narrowed); fixing it needed a human-style critique, B got it for free from the reference.
- **Cleanliness favours A.** At 3,000 triangles B is crumpled ("crystal" facets), has floating debris fragments around the bases and loses the material colours (the Säule's red granite base turns brown; antenna stripes mostly vanish: one colour vote per face). A is clean, exactly on-palette by intent, and every dimension is a parameter.
- **Scale/proportion control favours A.** B's Brandenburg Gate came out narrower than the real 65 m width at 26 m height (A is built from real dimensions). B needs the height normalisation I applied, plus per-asset checks.
- **Effort was lopsided.** A: three builders, a small mesh kit. B: a new tool stack: ComfyUI + 9 GB of weights, an API-graph converter for the official 45-node workflow (the template drifted from the server's node definitions: dynamic combos, widget order), a weld-then-decimate pass (UV seams stalled the decimator at 7–9k triangles until I welded by position), and one OOM workaround. Once built, adding a landmark is two commands and ~1–5 min; adding an A landmark is an hour of authoring.
- **Not tested:** a cleanup pass for B (floater removal, normal-smoothing before decimation, higher budget like 6k), colour from several texture samples per face, hosted tools (Tripo/Rodin).

## Round 2 (2026-12-16, $0): can TRELLIS be post-processed better?

Prompted by the owner ("the TRELLIS results were not that terrible"). Re-processed the raw TRELLIS meshes already on disk, no new generation:
- **Budget 3k → 6k → 10k** (`outputs/B6000`, `outputs/B10000`): looks almost the same. The roughness is not a triangle-count problem.
- **Cleanup + Taubin smoothing + neighbour-majority face colours** (`outputs/B6000s`, flags `--clean --smooth` in `gen/b_postprocess.py`): small gain (the Fernsehturm pod rounds out, debris gone, colour mottling reduced), but TRELLIS's own geometry on thin structures is broken (holes in the pod's window band, noisy Gate columns) and decimation keeps that noise.
- **Reading:** TRELLIS landmarks are good enough **at windshield distance**, where they beat my parametric ones on likeness (see `shots/compare-street.png`); up close (`shots/compare-round2-close.png`, `compare-round2-hero.png`, `compare-round2-street.png`) they are rough. A native low-poly generator (fal Hyper3D Low Poly, the route that fixed the vehicles in P9) is the untested alternative for near landmarks; estimated ≈ $0.25 per landmark.

## Cost

| Arm | Spend ($) | Time | Iterations | Imports cleanly? |
| --- | --- | --- | --- | --- |
| A | 0 | authoring only (model time negligible) | 2 | yes (GLB, vertex colours) |
| B | NB3: 3 calls, 8,656 tokens total ≈ **$0.15 estimated** (issue-#1 figure ≈ $0.05 per 2K image; the API logs tokens, not dollars — check billing). TRELLIS.2: $0 (local) | TRELLIS 48 s + 126 s + 291 s; one failed Gate run; ComfyUI/model setup and converter were the bulk | 1 per landmark (+1 retry at lower resolution) | yes |

License: not assessed (commercial use out of scope). TRELLIS.2 is MIT; NB3 output under Google's API terms (not reviewed).

## Provisional recommendation (Claude's, not the verdict)

**keep both, ship neither as final yet.** Image-to-3D does *not* clearly beat parametric builders at 3,000 triangles: it wins on likeness and speed per landmark, loses on cleanliness, material colour and dimensional control. The practical hybrid is the interesting result: use the NB3 reference image as the spec for a parametric build (A, with proportions taken from B), or add a cleanup pass to B and retest at 5–6k. If the game wants 5–8 landmarks quickly, B + cleanup is the cheaper route once the pipeline exists; if it wants a consistent hand-controlled look, A.

## Verdict

**ship** — owner, 2026-12-16. Adopted: NB3 reference image → TRELLIS.2 → cleanup, smoothing, decimation to 6,000 triangles, palette vertex colours, for landmarks seen from a distance (good likeness at windshield range, free and local). Round 2 showed that raising the budget does not fix close-up roughness; near landmarks are an open item (the untested route is fal Hyper3D Low Poly, ≈ $0.25 per landmark, the one that fixed the vehicles in P9). The parametric builders (A) are not adopted. Shipped files: `assets/landmarks/`; recipe packaged as the skill `skills/landmark-from-reference/`.

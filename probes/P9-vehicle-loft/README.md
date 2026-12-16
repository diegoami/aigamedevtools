# P9 — Vehicles, second attempt (three-view sheet → native low-poly generator)

- **Tool question (one sentence):** After P8 (both arms dropped), can a native low-poly 3D generator, fed NB3 three-view sheets, give game-quality Berlin vehicles?
- **Game slot:** same as P8: one flat-shaded, palette-coloured GLB per vehicle type for traffic and parked cars in a city pack.
- **Date:** 2026-12-16
- **Verdict:** **ship** (owner, 2026-12-16: "there is a hell of a difference, cars are much better"). The recipe and the five vehicles are adopted; see `assets/vehicles/`.

Why this exists: the owner's verdict on P8 was "the vehicles suck" (drop). The research done in between (aigamedev-style workflows, fal.ai's catalogue) showed that P8's weak link was the low-poly conversion, not the generator: fal.ai hosts generators that output a low-poly mesh natively, and "game-ready" AI cars on sale are 4–7k polygons, so P8's 1,500-triangle cap was unrealistically tight. Same five vehicles, palette, street scene and cameras as P8. Pivot made during the probe: my first idea was a silhouette loft (arm L), which failed and was replaced by fal (arm F).

## Arms

| Arm | Tool | Access | Settings |
| --- | --- | --- | --- |
| L | My silhouette loft: trace the three views, loft cross-sections, detect wheels, colour faces from the views (`gen/loft.py`) | this session | **Abandoned after the taxi test**: blocky camouflage look, wheels mis-detected (one wheel found). `outputs/L/taxi.glb` kept as the failed artifact; `loft.py` is kept only for its sheet segmentation |
| F | **fal.ai Hyper3D Low Poly image-to-3D**, fed the three views as labelled images (L, U, F) cut from one NB3 sheet; then my post-process (orient, fit to real L×H×W, sample the emissive texture per face, snap to palette, flat-shade) | fal.ai API (key in `~/.config/ai-keys.env`); NB3 sheets: Gemini API | NB3 `gemini-nano-banana-3`, one 16:9 2K sheet per vehicle (`prompts/sheet-*.txt`). fal: `hyper3d/lowpoly/image-to-3d`, `mesh_mode=Raw` (triangles), `face_count` 3000 (cars, van) / 4000 (buses), material Shaded, texture medium |
| A, B | P8's parametric builders and P8's NB3 → TRELLIS.2 vehicles, copied in unchanged as the comparison | - | see `probes/P8-vehicles/README.md` |

Fairness note: F has more triangles than P8 (2,582–3,315 vs P8's 468–840 for A and 1,500/2,500 for B). That is what the generator's native low-poly mode gives at 3,000/4,000 faces, and it is closer to what "game-ready" AI vehicles are in practice; a P8-style cap would need a re-run at lower face counts.

Also looked at (not used): MiniMax `image-01` (free on the plan; one test call gave only two of three views, the second the rear, washed out, so worse than NB3 for sheets) and OpenRouter (prepaid credit, image models only, no 3D) and OpenCode Go (text models). None offers a 3D generator.

## Recipe

```bash
cd probes/P9-vehicle-loft && (cd fixture && npm i)
GOOGLE_API_KEY=... python3 gen/nb3.py prompts/sheet-taxi.txt outputs/L/raw/sheet-taxi.png 16:9 2K    # x5, prompts/sheet-<id>.txt
FAL_AI_KEY=... python3 gen/fal_run.py outputs/L/raw/sheet-taxi.png outputs/L/raw/taxi-fal.glb 3000 Raw
python3 gen/postprocess.py outputs/L/raw/taxi-fal.glb outputs/F/taxi.glb 4.92 3000 --height 1.46 --width 1.85 --keep-parts
CHROME=<chrome-headless-shell> node fixture/capture.mjs lineup A B F && node fixture/capture.mjs street A B F && python3 gen/compose.py
```
(`gen/*.py` run in a venv with trimesh numpy scipy rtree networkx fast-simplification; real dimensions are in `vehicles.json`.) Pack-loadable artifacts: `outputs/F/*.glb` (≈ 0.3 MB each, vertex colours only). fal's raw textured GLBs are in `outputs/L/raw/` (≈ 0.5 MB each).

## Side-by-side

`shots/compare-lineup.png` (every vehicle, A | B | F, same camera), `shots/compare-street-drive.png` (windshield along the P2 block) and `shots/compare-street-across.png` (from the opposite kerb, ~12 m), A over B over F.

Measured:
- **Triangles (F):** taxi 2,644 · Trabant 2,690 · van 2,582 · double-decker 3,179 · articulated 3,315; fal's raw output has native low-poly topology (taxi 2,644 faces, 2,660 vertices), no decimation involved.
- **Palette:** palette-only by construction; 10–15 of 16 colours per vehicle.
- **fal run time:** 37 s (taxi), 42 s, 41 s, 85 s, 58 s.
- **Dimensions:** F's raw proportions were plausible but still fitted to the real L×H×W.

## Observations

- **Clearly the best of the three.** F's taxi reads as an E-Class (grille, headlights, window pillars, wheels with hubs), the Trabant as a Trabant, the Sprinter-type van with its cab, windscreen, mirror and chassis. P8's A (boxes) and B (crumpled) are visibly worse next to it, at windshield distance and close up.
- **Buses are good in silhouette and structure, soft on colour.** Wheels, doors, windscreen, destination board, mirrors and bumpers are modelled; but the window bands became a few large flat dark triangles because colour is sampled once per large face (the bus glass is the weakest area). Rear details are invented (no rear view in the sheet).
- **NB3 sheets are the unsung hero.** One call per vehicle gave aligned side/top/front views with the front pointing right; that is what makes the generator's job easy. It cost about $0.05 per sheet.
- **The earlier fix was in the right place.** P8's finding "the generator is fine, the squeeze is the problem" held: switching to a generator with native low-poly output fixed it. The post-process also needed two changes for fal's output: sample the **emissive** texture (fal's "Shaded" material keeps colour there) and **do not** run the floating-fragment filter (fal meshes are made of many legitimate parts; the filter deleted 62 of 63 components of a bus).
- **Not tested:** `mesh_mode=Quad`, higher face counts, PBR material, adding a rear view, multi-sample colour per face (the obvious next fix for the bus glass), other fal models (Tripo P2/H3.1, Meshy 7.1 lowpoly, Rodin).

## Cost

| Arm | Spend ($) | Time | Iterations | Imports cleanly? |
| --- | --- | --- | --- | --- |
| F | fal: 5 calls × $0.20 = **$1.00** (listed per-generation price on fal.ai). NB3: 5 sheets, 19,929 tokens ≈ **$0.25 estimated** (≈ $0.05 per 2K image; the API logs tokens, not dollars; check billing) | fal 37–85 s per vehicle; NB3 ≈ 20 s per sheet | 1 per vehicle | yes |
| L (abandoned) | $0 beyond one NB3 sheet | one test | 1 | n/a |

License: not assessed (commercial use out of scope for the lab). The images are NB3 outputs sent to fal.ai (no private data).

## Provisional recommendation (Claude's, not the verdict)

**ship the recipe** (NB3 three-view sheet → fal Hyper3D Low Poly → palette bake), with a known to-do: better colour baking for large glass areas. At $1.25 for five vehicles it is cheap, and the result is a different league from P8. If the budget needs to be lower than ~3k triangles, retest at smaller `face_count`. Parametric stays useful only for generic placeholder traffic. This also suggests re-testing the P1 landmarks with the same fal route (low-poly generator instead of TRELLIS + decimation).

## Verdict

**ship** — owner, 2026-12-16, after seeing the lineup and street renders. Adopted: the NB3 three-view sheet → fal Hyper3D Low Poly → palette-bake recipe, and `assets/vehicles/*.glb`. Open items carried forward: better colour baking for large glass areas, a rear view for the buses, other categories (landmarks, people) through the same route. A Claude Code skill packaging of the recipe is not written yet.

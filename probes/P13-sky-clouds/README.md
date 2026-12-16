# P13 — Sky and clouds

- **Tool question (one sentence):** Can generated assets give the game a convincing low-poly sky with clouds in its palette, on top of cerea-vice's gradient sky?
- **Game slot:** sky layer of the city pack: clouds as meshes or billboards, or a sky dome texture, over the existing gradient background (`World.ts` paints a 16×128 gradient by hour: zenith `#557e9b`, haze, glow `#e5c69d`, ground `#8f8676`; there are **no clouds** today).
- **Date:** 2026-12-16
- **Verdict:** **ship arm A** (owner, 2026-12-16: "pick A clouds"); assets in `assets/sky/`.

Prompted by the owner: "even the sky, we would need some clouds". My earlier test renders used a flat grey placeholder sky; this probe uses the game's own gradient.

## Arms

| Arm | Tool | Access | Settings |
| --- | --- | --- | --- |
| none | the game today: gradient sky, no clouds | - | cerea-vice gradient and haze stops, copied |
| A | Claude-written low-poly clouds: clusters of flattened faceted spheres on a flat base, 3 shapes (`gen/clouds_a.py`) | this session | 256-688 triangles each, unlit materials |
| B | **NB3** sprite sheet (six clouds on magenta, `prompts/clouds-sprites.txt`) → cut and locked to a 6-colour cloud palette with alpha → billboards | Gemini API | 512 px wide sprites, camera-facing around the vertical axis |
| F | **NB3** three-view sheets of 3 clouds → **fal Hyper3D Low Poly** → fitted to real cloud size, palette snapped to the cloud colours only | NB3 and fal APIs | 282-516 triangles each, unlit |
| P | **NB3** painted panorama (21:9, horizon at the bottom edge, zenith at the top) on an upper-hemisphere dome | Gemini API | 2048 × 878, not palette-locked (smooth gradient) |

## Recipe

```bash
cd probes/P13-sky-clouds && (cd fixture && npm i)
~/comfy-lab/geo-venv/bin/python gen/clouds_a.py                                   # A
GOOGLE_API_KEY=... python3 gen/nb3.py prompts/clouds-sprites.txt outputs/raw/clouds-sprites.png 3:2 2K    # B (then the cutter, see git history of this README's commands: process_b.grid + pal2.lock)
GOOGLE_API_KEY=... python3 gen/nb3.py prompts/sky-panorama.txt outputs/raw/sky-panorama.png 21:9 2K        # P
FAL_AI_KEY=... python3 gen/fal_run.py outputs/raw/sheet-cloud_cumulus.png outputs/raw/cloud_cumulus-fal.glb 600 Raw   # F, x3 (prompts/sheet-cloud_*.txt)
PALETTE_PREFIX=cloud_ python3 gen/postprocess.py outputs/raw/cloud_cumulus-fal.glb outputs/F/cloud_cumulus.glb 220 600 --height 90 --width 150 --keep-parts
CHROME=<chrome-headless-shell> HOURS=noon,morning,late node fixture/capture.mjs none A B F && node fixture/capture.mjs P && python3 gen/compose.py
```
The 2K NB3 images are git-ignored (regenerable; `shots/nb3-raw-contact.jpg` shows the sprite sheet and the panorama). Mesh clouds are in `outputs/{A,F}`, sprites in `outputs/B`, the dome texture in `outputs/P`.

## Side-by-side

`shots/compare-drive-noon.png` (driving along the block: the view that matters) and `compare-up-noon.png` (looking steeply up: a stress test), each: no clouds, A, B, F, P. `hours-{A,B,F}.png`: morning / noon / late.

## Observations

- **Clouds change the whole feel.** The gradient sky alone is pleasant but empty; any cloud set makes the street read as a daytime place.
- **A (parametric):** the cleanest at street level. Faceted, coherent with the vehicles and props, lightweight, and fully tunable (colour by hour, size, density). Slightly generic shapes.
- **F (fal meshes):** more organic silhouettes; from below the undersides read as a grey-blue overcast ceiling, from the side they look good. A first run used the sky-blue palette entries and showed "holes" in the cloud undersides; restricting the snap to cloud colours (`PALETTE_PREFIX=cloud_`) fixed it. Costs money; no clear gain over A so far.
- **B (sprites):** the boldest, whitest and most painterly, but the billboards are large and blobby, the posterised alpha edges show stair-steps, and my yaw-only billboards go edge-on when seen from below (the fixture would need fully camera-facing quads).
- **P (panorama dome):** pale and hazy, thin streaks at the horizon at street level, and the top pinches into concentric rings at the zenith (the unavoidable equirectangular problem), so it only suits a level view. It also bakes one time of day. Least convincing.
- **Time of day:** in my fixture only the haze colour changes with the hour (the real game also changes light), so the morning / noon / late renders look almost the same. This probe does **not** show how clouds should be tinted at dawn or dusk (warm undersides at late light is the obvious next step).
- **Palette note:** the sky gradient is smooth in the game; only the clouds are palette-locked here.

## Cost

| Arm | Spend ($) | Time | Imports cleanly? |
| --- | --- | --- | --- |
| A | 0 | seconds | yes (GLB) |
| B | NB3 sprite sheet ≈ $0.05 (estimate) | 24 s | yes (PNG + json) |
| F | NB3 3 sheets ≈ $0.15 + fal 3 × $0.20 = $0.60 | NB3 25-53 s, fal 30-42 s per cloud | yes (GLB) |
| P | NB3 ≈ $0.05 | 12 s | yes (PNG) |

Total ≈ $0.85 at list prices (the APIs log tokens, not dollars; check billing). License: not assessed (commercial use out of scope).

## Provisional recommendation (Claude's, not the verdict)

**Use mesh clouds, and A is enough:** it is free, clean, looks right at street level and can be tinted per hour, so the generated cloud meshes (F, $0.2 each) are optional variety rather than a necessity. B is worth revisiting only with full billboards and higher-resolution alpha; P is not recommended. Next step if adopted: tint clouds by hour (warm undersides at late light), add slow drift, and tune cloud count and height for the level view.

## Verdict

**ship (A, parametric clouds)** — owner, 2026-12-16. Adopted: the Claude-written low-poly clouds (`clouds_a.py`), used unlit over the game's gradient sky; assets in `assets/sky/`. Not adopted: NB3 sprites (B), fal meshes (F), painted panorama dome (P). Open: tint by hour, drift, density and height for the level view.

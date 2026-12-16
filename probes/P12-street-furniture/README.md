# P12 — Street furniture and trees

- **Tool question (one sentence):** Do the shipped recipes (NB3 three-view sheet → fal Hyper3D Low Poly → palette bake) also work for small props and trees, and do they beat cerea-vice's parametric way of building them?
- **Game slot:** pavement and street props in a city pack: one flat-shaded, palette-coloured GLB per prop type, placed by the pack's data.
- **Date:** 2026-12-16
- **Verdict:** **ship** (owner, 2026-12-16): the recipe for props; assets in `assets/street-furniture/`.

> **Colour note (2026-12-16):** the first renders of this probe were washed out by a lab-wide bug (palette sRGB colours written into glTF vertex colours, which are linear). The props, vehicles and screenshots here are the corrected ones; see `assets/README.md`.

## Arms

| Arm | Tool | Access | Settings |
| --- | --- | --- | --- |
| A | Claude-written parametric builders for tree, pine, lamp, Litfaßsäule, bench, bin (`gen/props_a.py`, the way cerea-vice builds props) | this session | 48-352 triangles each; only 6 of the 10 props (the simple ones) |
| F | the P9 recipe for all ten props: NB3 (`gemini-nano-banana-3`) three-view sheet → fal.ai `hyper3d/lowpoly/image-to-3d` (triangles, 600-3,000 target faces) → `gen/postprocess.py` (fit to real L×H×W, palette per face, flat shading) | NB3 and fal.ai APIs | `items.json` holds descriptions, real sizes and face budgets; the bike rack needed a label override (its first sheet view is the long front, not the left side) |

Palette: `palette.json` (21 colours: foliage greens, trunk/bark, lamp green, steel, wood, BSR orange, U-Bahn blue, poster colours).

## The ten props (arm F)

| Prop | What | Real size L × H × W (m) | Triangles |
| --- | --- | --- | ---: |
| linden | a Berlin linden street tree (Linde) | 7.0 × 12.0 × 7.0 | 1,798 |
| pine | a Scots pine (Kiefer) tree typical of Berlin parks, tall b | 6.0 × 15.0 × 6.0 | 2,590 |
| lamp | a classic Berlin street lamp (Berliner Aufsatzleuchte) | 0.6 × 4.5 × 0.6 | 1,318 |
| litfass | a Litfasssaeule, the Berlin advertising column | 1.2 × 3.2 × 1.2 | 906 |
| bench | a public park bench | 1.8 × 0.85 × 0.6 | 1,220 |
| bin | an orange BSR municipal street litter bin on a short post | 0.5 × 1.0 × 0.5 | 592 |
| bus_shelter | a modern city bus shelter | 3.5 × 2.6 × 1.5 | 2,358 |
| bike_rack | a steel bicycle rack | 2.0 × 0.9 × 0.5 | 813 |
| traffic_light | a pedestrian and traffic light pole | 0.6 × 3.6 × 0.6 | 1,168 |
| ubahn_sign | a Berlin U-Bahn station entrance sign | 0.7 × 3.2 × 0.4 | 562 |

## Recipe

```bash
cd probes/P12-street-furniture && (cd fixture && npm i)
GOOGLE_API_KEY=... python3 gen/nb3.py prompts/sheet-<id>.txt outputs/raw/sheet-<id>.png 16:9 2K        # prompts built from the vehicle skill's template + items.json
FAL_AI_KEY=... python3 gen/fal_run.py outputs/raw/sheet-<id>.png outputs/raw/<id>-fal.glb <faces> Raw [labels]
python3 gen/postprocess.py outputs/raw/<id>-fal.glb outputs/F/<id>.glb <L> <faces> --height <H> --width <W> --keep-parts
~/comfy-lab/geo-venv/bin/python gen/props_a.py
CHROME=<chrome-headless-shell> node fixture/capture.mjs street none A F && node fixture/capture.mjs lineup A F
```
Pack-loadable artifacts: `outputs/F/*.glb` (0.1-0.3 MB each) and `outputs/A/*.glb`. The 2K sheets are regenerable and git-ignored (`shots/sheets-contact.jpg` shows them).

## Side-by-side

`shots/compare-street-drive.png` (driving along the block), `compare-street-close.png` (pavement level), `compare-street-across.png` (from the opposite kerb): baseline (façade, road and the shipped vehicles) over A over F, same camera. `lineup-A-*.png` and `lineup-F-*.png` show every prop on its own.

## Observations

- **Everything looks more like a place.** Even the parametric set changes the street from a stage into a street; the generated set adds the recognisably Berlin items (the lantern-topped lamp on a cast-iron post, the Litfaßsäule with its domed cap and posters, the orange BSR bin, the U-Bahn sign).
- **F beats A where shape matters:** the lamp, the Litfaßsäule and the trees. F trees are irregular, faceted and read as trees; A's are the classic lollipop (trunk plus spheres), which is clean but generic. A's strength is exact control and 5-10× fewer triangles.
- **Weak spots in F** (all palette or silhouette issues): the bike rack's thin arches are fragile at this triangle count (they read as posts from the side); the traffic-light pole came out cream instead of steel grey (my palette has no light steel colour); the pine's orange bark was snapped to the BSR-bin orange (no reddish-brown in the palette); the bench is small and plain at distance. These are fixable by adding two palette colours and re-baking, without regenerating.
- **Sheets worked first time for all ten** (10 of 10), including round and symmetric objects, with one label override.
- **Orientation:** symmetric props need none; the benches' seat direction was not checked against the façade (they sit with their back to the wall by luck of the PCA yaw), so seat-facing needs a per-asset check.
- **Not tested:** collision/footprint data, LoD variants, trees seasonally coloured, a grove/park of mixed trees, instancing.

## Cost

| Arm | Spend ($) | Time | Iterations | Imports cleanly? |
| --- | --- | --- | --- | --- |
| A | 0 | seconds | 1 | yes |
| F | fal: 10 × $0.20 = **$2.00** (list price). NB3: 10 sheets, about $0.5 estimated (the API logs tokens, not dollars; check billing) | NB3 15-44 s, fal 30-42 s per prop | 1 per prop | yes |

License: not assessed (commercial use out of scope for the lab).

## Provisional recommendation (Claude's, not the verdict)

**ship the recipe for props**: about $0.25 per prop, 1 minute each, and clearly the better look for lamps, columns, trees and street items. Keep the parametric builders only as cheap fallbacks (generic benches, bins, instanced filler trees). Before adopting the set, add a steel-grey and a reddish-brown to the palette and re-bake the traffic light and the pine, and check the bike rack at game distance.

## Verdict

**ship** — owner, 2026-12-16. Adopted: the NB3 three-view sheet → fal Hyper3D Low Poly → palette bake recipe for props and trees (it is the `vehicle-from-three-view` skill, no separate skill); the ten props are in `assets/street-furniture/`. Open items: steel-grey and reddish-brown palette entries and a re-bake for the traffic light and the pine; check bike-rack arches and bench orientation at game distance.

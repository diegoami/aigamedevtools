# Assets

Curated, load-ready outputs of the lab's probes. The probes themselves (recipes, prompts, scripts, side-by-side screenshots, verdicts) live in `probes/`; this folder only holds what is good enough to use.

| Folder | What | From | Status |
| --- | --- | --- | --- |
| [`vehicles/`](vehicles/README.md) | taxi, Trabant, van, two BVG buses (GLB, vertex colours) | P9 | **ship** |
| [`landmarks/`](landmarks/README.md) | Fernsehturm, Brandenburg Gate, Siegessäule (GLB, vertex colours, 6k tris) | P1 round 2 | **ship** for distant landmarks |
| [`signs/`](signs/README.md) | nine shop-sign PNGs, 512×128, palette-locked | P7 | **ship** |
| [`street-furniture/`](street-furniture/README.md) | ten Berlin props and trees (GLB, vertex colours) | P12 | **ship** |
| [`sky/`](sky/README.md) | three low-poly clouds (GLB, use unlit) | P13 | **ship** arm A |
| [`ambience/`](ambience/README.md) | four city ambience loops (OGG) | P4 | **ship** Stable Audio (interim hosted clips) |

Not curated (still inside their probe folders): façade sheet `probes/P2-texture-sheet/outputs/A/facade.png` (P2 baseline, verdict keep), pedestrian figures `probes/P10-people-trellis/outputs/C/people/` (verdict keep) and sprites `probes/P7-street-life/outputs/B/people/`.

## Colour space (fixed 2026-12-16)

Until this date every GLB stored the palette's **sRGB** hex values directly in glTF `COLOR_0`, which the glTF spec defines as **linear**. Three.js therefore brightened them on output and all assets, and every probe screenshot before this date, looked washed out. All assets here are now converted (`tools/fix_vertex_colours.py`) and marked `asset.extras.vertexColourSpace = "linear"`; the lab's mesh exporter converts at export from now on. Probe screenshots older than the fix show the pale version.

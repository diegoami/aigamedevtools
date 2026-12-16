# Vehicles (P9, fal.ai Hyper3D Low Poly)

Five Berlin vehicles, ready to load: cream taxi (Mercedes E-Class), Trabant 601, white delivery van, BVG double-decker, BVG articulated bus.

| File | Vehicle | L × H × W (m) | Triangles |
| --- | --- | --- | ---: |
| `taxi.glb` | Berlin taxi | 4.92 × 1.46 × 1.85 | 2,644 |
| `trabant.glb` | Trabant 601 | 3.56 × 1.45 × 1.50 | 2,690 |
| `van.glb` | delivery van | 5.90 × 2.70 × 2.00 | 2,582 |
| `bus_dd.glb` | BVG double-decker | 11.90 × 4.05 × 2.55 | 3,179 |
| `bus_artic.glb` | BVG articulated bus | 18.00 × 3.00 × 2.55 | 3,315 |

**Conventions:** metres, **+X forward**, +Y up, +Z kerb side (right-hand traffic), origin at mid-length on the ground. Geometry is flat-shaded with **vertex colours only** (no textures, no materials to fetch); colours are snapped to `palette.json` (16 colours: liveries, glass, tyre, chrome, lights). Sizes and counts in `vehicles.json`. `preview-lineup.png` shows them next to the earlier attempts.

**Provenance:** NB3 (`gemini-nano-banana-3`) three-view sheet → fal.ai `hyper3d/lowpoly/image-to-3d` (triangle mesh, 3,000/4,000 target faces, 5 × $0.20) → `gen/postprocess.py` (orient, fit to real L×H×W, sample the texture per face, snap to palette). Full recipe, prompts, scripts and the side-by-side with the other approaches: [`probes/P9-vehicle-loft/`](../../probes/P9-vehicle-loft/README.md); the dropped first attempt is [`probes/P8-vehicles/`](../../probes/P8-vehicles/README.md). The textured originals from fal are in `probes/P9-vehicle-loft/outputs/L/raw/`.

**Known weak spots:** bus window bands are a few large flat dark triangles (one colour per face); bus rears are invented (no rear view in the source sheet); no interior, no separate wheels (wheels are part of the mesh, not rotating nodes). Licence terms of the generated assets were not reviewed (the lab is not commercial).

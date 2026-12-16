# P10 — People via TRELLIS.2

- **Tool question (one sentence):** Can TRELLIS.2 (local, free) turn NB3 pedestrian images into usable low-poly 3D people?
- **Game slot:** pedestrians on pavements and crossings: one flat-shaded, palette-coloured GLB per figure, standing, 1.75 m, facing the road at yaw 0.
- **Date:** 2026-12-16
- **Verdict:** **keep** (owner, 2026-12-16): good for mid-distance standing pedestrians; not adopted yet.

Requested by the owner after P1 ("TRELLIS landmarks were not that terrible; people were never tested with TRELLIS"). Same six pedestrians as P7's sprites: cut from P7's NB3 sheet, so no new NB3 spend.

## Arms

| Arm | Tool | Access | Settings |
| --- | --- | --- | --- |
| A | P7's box figures (port of cerea-vice `People.ts`) | this session | unchanged from P7 |
| B | P7's NB3 sprites (billboards, 160 px tall, People.ts palette) | NB3 | unchanged from P7 |
| C | each NB3 person image on white → **TRELLIS.2** (int8, local, ComfyUI, workflow from P1) → Taubin smoothing, floating-fragment removal, decimate to 1,500 triangles, scale to 1.75 m, per-face colour from the texture with neighbour majority, snapped to the 12 People.ts colours → GLB | local RTX 4090 Laptop 16 GB, `--disable-dynamic-vram` | TRELLIS defaults, upsample 1536; `gen/b_postprocess.py --clean --smooth` |

## Recipe

```bash
cd probes/P10-people-trellis && (cd fixture && npm i)
# person-<i>.png are cut from P7's NB3 sheet (magenta -> white), see outputs/C/raw/
# ComfyUI running with the TRELLIS.2 models (see P1), graph from P1: comfy/trellis2-api.json
python3 gen/trellis_run.py outputs/C/raw/person-0.png outputs/C/raw/person-0-trellis.glb      # x6
~/comfy-lab/geo-venv/bin/python gen/b_postprocess.py outputs/C/raw/person-0-trellis.glb outputs/C/people/person-0.glb 1.75 1500 --clean --smooth
CHROME=<chrome-headless-shell> node fixture/lineup.mjs 0 && node fixture/capture.mjs A B C
```
Pack-loadable artifacts: `outputs/C/people/person-0..5.glb` (about 0.1 MB each, vertex colours only). Raw TRELLIS GLBs (39–43 MB each) are regenerable and git-ignored.

## Side-by-side

`shots/lineup-front.png` (the six figures, front view; `lineup-yaw{90,180,270}.png` show side and back), then street views A over B over C: `shots/compare-people-close.png` (pavement level, people 3–10 m away), `compare-people-drive.png` (windshield along the block) and `compare-people-across.png` (from the opposite kerb).

Measured:
- **Triangles:** 1,500 per figure (from ~700k); palette colours used 5–9 of the 12.
- **TRELLIS time:** 108–171 s per figure, no OOM; spend $0 (local).
- **Orientation:** the generated figures already face +Z (the road) at yaw 0, no per-asset flip needed (unlike the vehicles).

## Observations

- **They read as real, varied people** (jackets, hoods, scarves, bags, hair) at the 3–10 m distance the player sees pedestrians, clearly more alive than the box figures and equal to the sprites at that range.
- **True 3D is the point.** Unlike the sprites they can be lit with the scene, turned to walk along the pavement, seen from the side and rotated by crossing logic, with no billboard flattening.
- **Close up (< ~3 m) they are rough:** faces are a few crumpled facets, the sprites stay crisper there. Some figures have light patches on the legs where thin geometry was decimated (visible in the back views).
- **Colour is plausible but limited** to the People.ts colours (the nearest-colour snap merges similar clothing tones; skin tones and shirt colours stay recognisable).
- **No rig, no animation:** these are static poses. Walking would need a rig (fal's Hyper3D Low Poly has an auto-rig option whose price is not listed, about $0.20 per generation for the mesh).
- **Not tested:** the fal Hyper3D Low Poly route for people (≈ $0.25 per figure, untested), higher triangle counts, a head-only crispening pass, animation.

## Cost

| Arm | Spend ($) | Time | Iterations | Imports cleanly? |
| --- | --- | --- | --- | --- |
| C | $0 (TRELLIS local; the NB3 sheet was P7's) | 108–171 s per figure | 1 per figure | yes |

License: not assessed (commercial use out of scope for the lab).

## Provisional recommendation (Claude's, not the verdict)

**keep:** use TRELLIS people for standing pedestrians seen at mid distance, free and 2–3 minutes each, with sprites as the cheaper alternative if the player never gets closer than ~3 m. If the game needs close-ups or walking people, test fal Hyper3D Low Poly (with rigging) on two figures first (about $0.50 plus the unknown rigging add-on) before committing.

## Verdict

**keep** — owner, 2026-12-16. TRELLIS people are viable for standing pedestrians at mid distance; sprites stay as the cheaper alternative. Before committing to close-ups or walking people, test fal Hyper3D Low Poly with rigging on two figures (about $0.50 plus the unpriced rigging add-on). Not packaged as a skill (that is for `ship`).

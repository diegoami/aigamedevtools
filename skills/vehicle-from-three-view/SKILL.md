---
name: vehicle-from-three-view
description: Make a low-poly, flat-shaded, palette-coloured GLB of a real vehicle (car, van, bus) from a text description - NB3 draws one orthographic three-view sheet, fal.ai Hyper3D Low Poly builds a native low-poly mesh, a post-process fits it to real dimensions and bakes palette vertex colours. Use when the user wants game-ready vehicle assets for the lab's style.
---

# Vehicle from a three-view sheet (lab probe P9, verdict ship)

Result quality: recognisable, clean vehicles at ~2.6-3.3k triangles (see `assets/vehicles/` in the lab repo). Cost per vehicle: NB3 sheet about $0.05 (estimate; the API logs tokens, not dollars) + fal $0.20.

## Also works for props and trees
The same pipeline made ten street props (lamp, Litfaßsäule, bench, bin, trees ...) in probe P12 (`assets/street-furniture/`): put the object's real length, height and width in the items file and, for tall or round objects, symmetric sheets work without a front/back flip. For objects whose first sheet view is not the left side (the bike rack), pass the view labels as the 5th argument of `fal_run.py` (for example `F,U,R`).

## Needs
- `GOOGLE_API_KEY` (Gemini API project on a **paid** tier: `gemini-nano-banana-3` has no free API tier) and `FAL_AI_KEY` (fal.ai), exported from `~/.config/ai-keys.env`. Never print them.
- Python venv with `trimesh numpy scipy rtree networkx fast-simplification pillow`.
- Run everything from this skill's folder (scripts use it as root: `palette.json`, `vehicles.json`, `outputs/`).

## Steps
1. Add the vehicle to `vehicles.json`: `{"<id>": {"name": "...", "length_m": L, "height_m": H, "width_m": W}}` (real dimensions; they are enforced later).
2. Write the sheet prompt from `sheet-prompt-template.txt` (replace the vehicle description; keep "front pointing to the RIGHT", three views, white background). Generate:
   `python3 gen/nb3.py prompts/sheet-<id>.txt outputs/raw/sheet-<id>.png 16:9 2K`
   Check the image: three aligned views (side upper-left, top below, front right), front pointing right.
3. Native low-poly mesh: `python3 gen/fal_run.py outputs/raw/sheet-<id>.png outputs/raw/<id>-fal.glb 3000 Raw` (use 4000 for buses). `Raw` = triangles.
4. Fit and bake: `python3 gen/postprocess.py outputs/raw/<id>-fal.glb outputs/<id>.glb <length_m> <face_budget> --height <H> --width <W> --keep-parts`
5. Look at it from the side: it must face **+X**. If the front is at -X rerun step 4 with `--flip`.

Output conventions: metres, +X forward, +Y up, +Z kerb side, origin at mid-length on the ground, vertex colours only, palette = `palette.json`.

## Colour space
glTF vertex colours (`COLOR_0`) are linear. `gen/mesh.py` converts the palette's sRGB bytes at export and marks the GLB with `asset.extras.vertexColourSpace = "linear"`. Skipping that makes everything look washed out; check any older GLB with `tools/fix_vertex_colours.py` (idempotent).

## Gotchas (all hit in the probe)
- fal's "Shaded" material keeps colour in the **emissive** texture slot, not base colour (already handled in `postprocess.py`).
- Do **not** drop small floating parts for fal meshes (`--keep-parts`): they are many legitimate parts (wheels, glass, panels); the TRELLIS-style filter deleted most of a bus.
- Weld vertices by position before any decimation (UV seams otherwise stall the decimator); degenerate triangles give NaN barycentrics (guarded).
- Sampling one colour per large face turns bus window bands into a few flat dark triangles; rear details are invented (the sheet has no rear view). Fixing the colour bake and adding a rear view are the known to-dos.
- fal also offers Tripo (about $1.00-1.30) and Meshy (about $0.80-1.20); Hyper3D Low Poly at $0.20 is the cheap one and was enough.

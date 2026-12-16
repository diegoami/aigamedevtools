---
name: landmark-from-reference
description: Make a low-poly, palette-coloured GLB of a famous landmark from a text description - Nano Banana 3 draws a stylised reference image, TRELLIS.2 (local, via ComfyUI, free) builds the mesh, a post-process cleans, smooths, decimates, scales to the real height and bakes palette vertex colours. Good for landmarks seen from a distance. Use when the user wants landmark or large-building assets for the lab's style.
---

# Landmark from a reference image (lab probe P1, verdict ship for distant landmarks)

Result: recognisable at windshield distance, rough close up (see `assets/landmarks/` in the lab repo, incl. `preview-close.png`). Cost: NB3 reference about $0.05; TRELLIS.2 is local ($0). For near landmarks use the fal Hyper3D Low Poly route (about $0.25 each, probe P14, verdict ship: NB3 three-view sheet, `vehicle-from-three-view` recipe with `FAL_PROMPT` set for buildings, `--samples 4` in `postprocess.py`; `probes/P14-demo-landmarks/README.md`). It fixed the TRELLIS proportion problem (Brandenburg Gate 65 m wide). Limits: a thin tower on a wide block (Rotes Rathaus) and highly repetitive fields (Holocaust-Mahnmal) failed and are better built in code.

## Needs
- `GOOGLE_API_KEY` (paid-tier Gemini API) for the reference image.
- **ComfyUI** (git clone of `comfyanonymous/ComfyUI`, own venv with torch+CUDA) with the TRELLIS.2 models, all ungated (Comfy-Org on Hugging Face): `diffusion_models/trellis_2_int8_convrot.safetensors` (5.3 GB, repo `Comfy-Org/TRELLIS.2`), `vae/trellis_2_shape_vae_bf16.safetensors`, `vae/trellis_2_texture_vae_bf16.safetensors`, `clip_vision/dino_v3_vit_l.safetensors` (same repo), `background_removal/birefnet.safetensors` (`Comfy-Org/BiRefNet`). The scripts assume ComfyUI at `~/comfy-lab/ComfyUI` (edit `COMFY` in `gen/trellis_run.py`). Start it with `python main.py --listen 127.0.0.1 --port 8188 --disable-dynamic-vram` (the default dynamic-VRAM manager segfaulted on the test GPU, a 16 GB RTX 4090 Laptop).
- Python venv with `trimesh numpy scipy rtree networkx fast-simplification pillow`.
- `comfy/trellis2-api.json` is the official ComfyUI "Pixal3D & TRELLIS.2" template converted to an API graph (TRELLIS branch only) by `gen/comfy_ui2api.py`; regenerate it from the template shipped in the `comfyui-workflow-templates` package if node definitions change.

## Steps
1. Reference image: adapt `reference-prompt-template.txt` (isolated object, 3/4 view, plain white background, low-poly look, no ground or shadow) and run `python3 gen/nb3.py prompts/ref-<id>.txt outputs/B/raw/ref-<id>.png 2:3 2K` (3:2 for wide objects).
2. Mesh: with ComfyUI running, `python3 gen/trellis_run.py outputs/B/raw/ref-<id>.png outputs/B/raw/<id>-trellis.glb` (48-290 s). For **wide** objects add `--res 1024`: the default 1536 ran out of VRAM on a 65 m-wide gate.
3. Game asset: `python3 gen/b_postprocess.py outputs/B/raw/<id>-trellis.glb outputs/B/<id>.glb <real_height_m> 6000 --clean --smooth`.
4. Check in a viewer at the distance it will be seen, and check the **width-to-height ratio** against the real thing.

Output: metres, +Y up, vertex colours only (`palette.json`, 16 colours), flat-shaded.

## Colour space
glTF vertex colours (`COLOR_0`) are linear. `gen/mesh.py` converts the palette's sRGB bytes at export and marks the GLB with `asset.extras.vertexColourSpace = "linear"`. Skipping that makes everything look washed out; check any older GLB with `tools/fix_vertex_colours.py` (idempotent).

## Gotchas (all hit in the probe)
- More triangles do not fix roughness (3k, 6k and 10k looked alike). `--clean --smooth` (floating-fragment removal, Taubin smoothing, neighbour-majority colours) helps a little; thin structures stay holey.
- The script scales by **height only**; proportions come from the generated model (the Brandenburg Gate came out 30 m wide instead of about 65 m). A non-uniform fit to real dimensions (as in the vehicle skill) is the fix and is not applied here.
- One palette colour per face loses small material details (granite base turned brown, antenna stripes mostly lost).
- ComfyUI/template drift: widget order and dynamic combo inputs differ between template and server; `comfy_ui2api.py` handles the cases met so far.

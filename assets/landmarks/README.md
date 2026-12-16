# Landmarks (P1, NB3 reference → TRELLIS.2)

Fernsehturm (368 m), Brandenburg Gate (26 m tall), Siegessäule (67 m), as GLB at about 6,000 triangles each.

**Conventions:** real-world metres, +Y up, origin at the centre of the footprint on the ground, flat-shaded, **vertex colours only** (16-colour `palette.json`). Sizes, extents and triangle counts in `landmarks.json`.

**Use them for landmarks seen from a distance** (hundreds of metres for the tower and column, 50 m or more for the Gate): likeness is good there. Close up they are rough (noisy surfaces, a few holes in thin structures such as the Fernsehturm pod); `preview-close.png` shows it honestly. For near landmarks, the untested route is fal.ai Hyper3D Low Poly (it fixed the vehicles), about $0.25 each.

**Known errors:** the Brandenburg Gate is **too narrow** (30 m wide in the file, the real gate is about 65 m): the generated model's width-to-height ratio was wrong and I normalised by height only. Fix by a non-uniform fit to the real dimensions (the vehicle pipeline already does this), or regenerate. The Fernsehturm base (about 79 m across) includes its flat pavilion and is plausible.

**Provenance:** NB3 (`gemini-nano-banana-3`) reference image per landmark → TRELLIS.2 (int8, local ComfyUI) → `probes/P1-landmarks/gen/b_postprocess.py --clean --smooth` at 6,000 triangles (Taubin smoothing, floating-fragment removal, neighbour-majority palette colours). Recipe and prompts: [`skills/landmark-from-reference/`](../../skills/landmark-from-reference/SKILL.md) and [`probes/P1-landmarks/`](../../probes/P1-landmarks/README.md) (round 2 holds the settings used here). Licence terms not reviewed (the lab is not commercial).

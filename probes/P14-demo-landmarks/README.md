# P14 — Demo landmarks, wave 1 (fal Hyper3D Low Poly, NB3 three-view sheets)

- **Tool question:** Can the vehicle recipe (NB3 three-view sheet → fal Hyper3D Low Poly → fit to real L×H×W → palette vertex colours) make recognisable, correctly proportioned landmark buildings for the Berlin demo?
- **Game slot:** the five wave-1 landmark models of the `berlin-drive` demo (wave 1: Brandenburger Tor, Siegessäule, Reichstag, Berliner Dom; wave 2: Gedächtniskirche, Hauptbahnhof, Schloss Bellevue, Kollhoff-Haus at Potsdamer Platz; the Fernsehturm stays the P1 TRELLIS model; the Rotes Rathaus and the Holocaust-Mahnmal are built in code).
- **Date:** 2026-12-16
- **Verdict:** **ship** (owner, 2026-12-16) for the generated models; the Rotes Rathaus and the Holocaust-Mahnmal are code-built exceptions (see below).

## Recipe (all in this folder)

```bash
cd probes/P14-demo-landmarks      # gen/ is the vehicle skill's gen/, with two changes: FAL_PROMPT env var in fal_run.py, --samples N in postprocess.py
set -a; . ~/.config/ai-keys.env; set +a
python3 gen/nb3.py prompts/sheet-<id>.txt outputs/raw/sheet-<id>.png 16:9 2K        # 4:3 for the Siegessäule
FAL_PROMPT="a low-poly stylised landmark building, ..." python3 gen/fal_run.py outputs/raw/sheet-<id>.png outputs/raw/<id>-fal.glb <faces> Raw
python3 gen/postprocess.py outputs/raw/<id>-fal.glb outputs/fal/<id>.glb <L> <faces> --height <H> --width <W> --keep-parts --samples 4
```
Real dimensions (L×H×W, m) and face budgets are in `items.json`. Models: `assets/landmarks/demo/`. Geometry: metres, +Y up, long side along +X, front along +Z (Brandenburger Tor: passage along Z).

## Findings

- All five sheets came out as clean three-view drawings first time; fal returned meshes in 38-75 s each. Cost: fal 5 × $0.20 = $1.00, NB3 sheets about $0.25 (estimate; the API logs tokens, not dollars).
- The recipe fixes the **proportions** the TRELLIS Gate got wrong (65.5 × 26 × 11 m as specified); the gate, Reichstag, Dom and Säule read well at windshield distance.
- **Colour bake:** sampling 4 points per triangle left random dark/white triangles on big red faces (Rotes Rathaus). Majority vote over 16 points (`--samples 4`) fixed most of it; fine details such as windows are lost on large faces.
- **Rotes Rathaus** is the weakest: the tower breaks into two fragments with a detached corner piece.
- Placement in the demo: the model is fitted to the minimum bounding rectangle of the OSM footprint (position and yaw), whose footprint is not drawn.

## Wave 2 and the Rotes Rathaus (same day)

- Wave 2 used the same recipe: Gedächtniskirche (ruined tower + modern hall + bell tower), Hauptbahnhof (glass hall + two bridging office blocks, 320 × 160 × 46 m), Schloss Bellevue, Kollhoff-Haus (103 m). `gen/loft.py` now merges sheet parts closer than 70 px (the Gedächtniskirche sheet had gaps between the ruin and the hall and failed the three-view segmentation).
- **Rotes Rathaus: the recipe failed twice.** Sheet v1 produced a mesh whose tower broke into fragments; sheet v2 (single attached tower) produced a plain block without the tower, and fitting it to the real height of 74 m stretched the whole block into a tall slab (the fit is by bounding box). The demo builds the Rathaus **in code** instead (`berlin-drive/src/rathaus.ts`: brick block with a canvas-drawn arched-window texture, roof, clock tower, copper cap). Lesson: for a building whose identity is a thin tower on a wide block, the bounding-box fit needs the tower to survive, or the model should be split.
- The Holocaust-Mahnmal is also code (a field of about 2,700 instanced concrete stelae of varying height, `berlin-drive/src/memorial.ts`); a generated mesh could not carry that many repeats at this budget.
- Postprocess option `--samples 4` (majority colour over 16 samples per triangle) is used for all models.
- Total spend for P14 (list-price estimates, APIs log tokens not dollars): fal 10 requests × $0.20 = $2.00 (the Gedächtniskirche request failed before it was sent, then ran once) + NB3 sheets (11) about $0.55, so about $2.55 against the owner's $2.5 budget.

# Plan: per-tool demos, testforma-style

Same shape as testforma's Field Station: **one demo per tool / tool set**, each
a self-contained mini-project with real exports, a small experience built
*around* the tool's output, reproducible `generate.sh`, and a results doc with
the rubric + license verdict. A gallery `index.html` ties them together.

## Demo anatomy (every demo has exactly this)

```
demos/D01-nano-banana/
  WORKFLOWS.md      # handoffs: what goes in, what comes out, how it joins the next step
  generate.sh       # reruns the whole demo end to end (strict mode)
  inputs/           # prompts + reference images (from the frozen benchmark set)
  outputs/          # raw generated artifacts, committed
  scene/            # the built-around bit: small Three.js scene / page using the outputs
  RESULTS.md        # numbers, 5-angle renders, rubric /10, license quote, verdict
```

The built-around bit is what separates a demo from a model output dump — each
demo answers "what does this tool unlock in a game?" with something you can
click, drag, or play in the browser gallery.

## The demo series

| # | Tool / set | Built-around artifact | Depends on |
| --- | --- | --- | --- |
| D01 | **Nano Banana 3** (image, Google direct) | Field-station scene: layer parallax + depth displacement + normal-map relighting; CHR-1 turnaround; **PROP-1 = CHR-1's surveying instrument, exported as the frozen baseline image for D02** | — |
| D02 | **Image-to-3D bake-off** — TRELLIS.2, Rodin 2.5, Tripo H3.1, Hunyuan3D, Meshy via one fal key | Turntable gallery: the PROP-1 instrument image through every model, side by side, with tri/texture/price labels; multiview scored separately where supported | D01 |
| D03 | **Game-ready pipeline** — Blender headless + Blender MCP | A small assembled scene (prop table) from cleaned/baked GLBs; import-check script | D02 winners |
| D04 | **Audio set** — Chatterbox/Kokoro, ACE-Step, Stable Audio Open (+ ElevenLabs pilot) | Ambient scene: generated music loop, SFX, and a voiced character line, all in one page | — |
| D05 | **NPC brains** — Player2 first, then NobodyWho/LLMUnity local | Talkable NPC in a browser/scene: memory, structured output, voice | D04 voice |
| D06 | **Motion** — Kimodo, Uthana, Mixamo baseline | Character viewer cycling 5 generated clips on the same rig | D03 clean mesh |
| D07 | **Engine MCP loop** — godot-mcp / Unity-MCP / Unreal-MCP | Agent closes the loop: generate → import → place → run, recorded | D03 |
| D08 | Exploratory: worlds (HunyuanWorld/Marble/Skybox), pixel art (PixelLab), splats (Idol) | One ENV/SPR artifact each, added to gallery when a project needs them | — |

Sequencing rationale: D01 feeds D02 (everything consumes its concepts);
D03 is the step every serious Reddit pipeline insists on; D04–D05 are the
cheapest independent wins; D06 needs D03's clean mesh.

## Method per demo (unchanged from the research)

1. Freeze inputs from the benchmark set — never regenerate per demo.
2. Same inputs per candidate; record price, wall time, tris, textures, import.
3. Judge in the built-around scene at game camera distance, 5 lit angles.
4. License check with the vendor's exact quoted sentence + URL + date.
5. Verdict (adopt / pilot / pass) written before starting the next demo; the
   script stays so we rerun when models update.

Rubric: Quality, Game-readiness, Speed & cost, Pipeline fit, License — 0–2
each. ≥7 with license 2 → adopt; 5–7 → pilot; below or license 0 → pass.

## Repo layout

```
index.html            gallery: one card per demo, offline, like testforma
demos/<ID-name>/      per-demo anatomy above
demos/_benchmark/     frozen CHR-1 / PROP-1 / PROP-2 / TEX-1 / ENV-1 / SPR-1
scripts/              shared fal helpers, Blender cleanup, import checks
docs/                 research.md (tool list), backlog.md, this file
```

## Budget & effort

Hosted demos ≤ half a day each, $10 hard cap per demo (Phase 2 bake-off ~$25
total at fal list prices; D01 concepts <$5; D04–D05 mostly free/open-weight).
Local arms (TRELLIS.2 ComfyUI, Kimodo) only where open weights are the point.

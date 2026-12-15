# Backlog

Status legend: `todo` → `in-progress` → `blocked` → `done` / `passed`.
Effort in focused half-days (H). Budget = external API spend cap.
Each task produces a testforma-style demo: `demos/D<NN>-<name>/` with
WORKFLOWS.md, generate.sh, inputs/outputs, a built-around scene, RESULTS.md,
and a gallery card.

| ID | Demo (tool / set) | Deliverable | Effort | Budget | Status | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| L00 | Lab setup | Repo scaffold: `demos/`, `scripts/`, gallery `index.html` skeleton, results template | 0.5H | $0 | todo | — |
| L01 | Benchmark set | 6 frozen master concepts (CHR-1…SPR-1) in `demos/_benchmark/` | 1H | <$2 | todo | — |
| D01 | **Nano Banana 3** (Google direct, `gemini-nano-banana-3` v1beta) | Field-station scene (ENV-1): layer parallax, depth displacement (decode rainbow encoding first), normal-map relighting; CHR-1 turnaround with 10°/5%-landmark gating; **PROP-1 instrument image frozen for D02**. Offline test with networking disabled | 1.5H | <$3 | todo | — |
| D01b | Provider comparison (parked until D01 closes) | Same prompts/settings/scoring on GPT Image 2, qwen-image (opt-in), NB Pro vs NB3 | 1H | <$5 | parked | — |
| D02 | **Image-to-3D bake-off**: TRELLIS.2, Rodin 2.5, Tripo H3.1, Hunyuan3D 3.x, Meshy 7.1 (one fal key) | Turntable gallery: the frozen PROP-1 instrument image through all five, tri/texture/price/time labels; per-model adopt/pilot/pass | 1.5H | <$25 | todo | — |
| D03 | **Game-ready pipeline**: Blender headless cleanup + Blender MCP | Prop-table scene assembled from cleaned/baked GLBs; decimate→bake→GLB→import-check script kept in `scripts/` | 1H | $0 | todo | — |
| D04 | **Audio set**: Chatterbox + Kokoro (local), ACE-Step, Stable Audio Open, ElevenLabs pilot | Ambient page: generated music loop + 10 SFX + one voiced character line; local-vs-paid verdict per use | 1H | <$5 | todo | — |
| D05 | **NPC brains**: Player2 (free) → NobodyWho (Godot/local) or LLMUnity | Talkable NPC: memory + structured output + voice in the gallery scene | 1H | $0 | todo | — |
| D06 | **Motion**: Kimodo (Blender), Uthana, Mixamo baseline | Character viewer cycling 5 generated clips on one rig; hands/contact quality notes | 1H | <$5 | todo | — |
| D07 | **Engine MCP loop**: godot-mcp / Unity-MCP / Unreal-MCP | Recorded agent run: generate → import → place → run; notes on where MCP beats scripts | 1H | $0 | todo | — |
| D08 | Exploratory: HunyuanWorld/Marble/Skybox, PixelLab/Retro Diffusion, Idol splats | One ENV-1/SPR-1 artifact each; gallery cards only when a project needs them | 1H | <$5 | todo | — |

Dependencies: L01 blocks everything. D01 → D02 (concepts). D02 → D03 (raw
meshes). D03 → D06 (clean rigged-ready mesh) and D07. D04 → D05 (voice).
D08 independent.

## Standing decisions needed

1. **Target engine** for import checks (Godot / Unity / Unreal / Three.js) — picks D05/D07 variants.
2. **GPU** — if ≥16GB locally, add a local TRELLIS.2 (ComfyUI) arm to D02 and Kimodo arm to D06.
3. **Commercial intent** — if outputs may ship in a paid game, license=2 is a hard filter (drops Hunyuan3D 2.x weights and all free tiers early).
4. **fal.ai key** — not on this machine (checked `~/.config/ai-keys.env`, env, projects); create at fal.ai/dashboard/keys, add as `export FAL_KEY=` to `~/.config/ai-keys.env`. Blocks D02, costs ~$0.15 to verify.

## Verdict log

Appended when each demo closes: `D<NN> — tool — adopt/pilot/pass — one line`.

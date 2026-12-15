# Backlog

Status legend: `todo` → `in-progress` → `blocked` → `done` / `passed`.
Budget = external API spend cap. Effort in focused half-days (H).

| ID | Phase | Task | Effort | Budget | Status | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| D00 | 0 | Lab setup: `demos/` scaffold, `scripts/` skeleton, rubric | 0.5H | $0 | todo | — |
| D01 | 0 | Benchmark set: 6 master concepts (CHR-1…SPR-1) approved and frozen | 1H | <$2 | todo | — |
| D02 | 1 | **Nano Banana 3 baseline**: concept gen, multi-view sheet, transparent cutout, layer split, depth+normal map; API quirks (no temperature, thinking_level, 300s timeouts) | 0.5H | <$5 | todo | — |
| D03 | 2 | **TRELLIS.2** via fal (`fal-ai/trellis-2`) on CHR-1, PROP-1, PROP-2 | 0.5H | <$5 | todo | — |
| D04 | 2 | **Rodin Gen-2.5** via fal on same 3 slots | 0.5H | <$5 | todo | — |
| D05 | 2 | **Tripo H3.1** via fal on same 3 slots (clay mode + default) | 0.5H | <$5 | todo | — |
| D06 | 2 | **Hunyuan3D 3.1 Pro / 3.6** via fal on same 3 slots; note EU/UK/KR license impact for shipping | 0.5H | <$5 | todo | — |
| D07 | 2 | **Meshy 7.1** via fal on same 3 slots (lightest mesh; test its rig/anim add-on on CHR-1) | 0.5H | <$5 | todo | — |
| D08 | 2 | Bake-off synthesis: Patch.gg-style comparison table, per-slot winners, adopt/pilot/pass per model | 0.5H | $0 | todo | — |
| D09 | 2 | Optional local arm: TRELLIS.2 via ComfyUI native nodes (needs ≥16GB GPU); measure peak VRAM + time/prop | 1H | $0 | todo | — |
| D10 | 3 | **Blender headless cleanup script**: join, decimate to budget, normals, UV, bake hi→lo normal map, origin/axis, GLB; run on every D03–D07 winner | 1H | $0 | todo | — |
| D11 | 3 | **Blender MCP** drive-test: agent builds/arranges a scene from cleaned assets; note where MCP beats scripts | 0.5H | $0 | todo | — |
| D12 | 3 | Import check automation: headless engine import + tri/texture budget assert (target engine TBD) | 0.5H | $0 | todo | — |
| D13 | 3 | Texture re-paint pass: grey render sheet → NB paint → projection back with visibility weights; IoU check | 1H | <$5 | todo | — |
| D14 | 4 | **Chatterbox + Kokoro** local TTS: same 10 lines, compare quality/speed/VRAM vs | 0.5H | $0 | todo | — |
| D15 | 4 | **ElevenLabs** TTS + SFX pilot on the same 10 lines + 10 SFX; emotion tags | 0.5H | <$5 | todo | — |
| D16 | 4 | **ACE-Step** music: 3 loops for one scene mood; loop-seamlessness check | 0.5H | $0 | todo | — |
| D17 | 4 | **Stable Audio Open** SFX/ambience: 10 SFX; pick open vs ElevenLabs winner per use | 0.5H | $0 | todo | — |
| D18 | 5 | **Player2** NPC demo: free API, no keys — one NPC with memory + voice in a minimal scene | 0.5H | $0 | todo | — |
| D19 | 5 | **NobodyWho** local NPC in Godot (structured output + built-in STT/TTS) — or **LLMUnity** if Unity target | 1H | $0 | todo | — |
| D20 | 5 | **Convai** pilot (Unity/Unreal plugin) only if D18/D19 fall short on polish | 1H | <$5 | todo | — |
| D21 | 6 | **Kimodo** text-to-motion Blender plugin: 5 combat/idle clips onto cleaned CHR-1; quality of hands/contact | 1H | $0 | todo | — |
| D22 | 6 | **Uthana** text/video motion + retarget on the same 5 clips; compare vs Kimodo | 0.5H | <$5 | todo | — |
| D23 | 6 | **Mixamo** fallback rig+library run on CHR-1; baseline all motion demos are judged against | 0.5H | $0 | todo | — |
| D24 | 7 | Engine **MCP server** for our main project (godot-mcp / Unity-MCP / Unreal-MCP); agent closes the loop: generate → import → scene place → run | 1H | $0 | todo | — |
| D25 | 7 | Playtest smoke bot: ML-Agents or scripted agent runs the demo scene and reports errors | 1H | $0 | todo | — |
| D26 | 8 | **HunyuanWorld 1.0** / Marble / Skybox AI — one ENV-1 vignette each (only if a project needs environments) | 1H | <$5 | todo | — |
| D27 | 8 | **PixelLab** vs **Retro Diffusion** on SPR-1 (only if a 2D project is active) | 1H | <$5 | todo | — |
| D28 | 8 | **Idol** splats: PLY → gsplat viewer; assess splat→mesh or billboard use | 0.5H | <$5 | todo | — |

Dependency notes: D01 blocks every demo. D02 blocks D13. D03–D07 need D01;
D08 needs D03–D07; D10 needs a Phase 2 winner; D13 needs D02+D10. Phase 6
(D21–D23) needs D10 for a clean mesh. D24 needs our target engine decided.

## Standing decisions to make before Phase 2

1. **Target engine** for import checks (Godot / Unity / Unreal / Three.js) — picks D12/D19/D24 variants.
2. **GPU situation** — decides whether D09 (local TRELLIS.2) is worth a slot.
3. **Commercial intent** — if outputs may ship in a paid game, license=2 is a
   hard requirement and Hunyuan3D 2.x weights + all free tiers drop out early.

## Demo results files

Each demo copies `docs/results-template.md` to `demos/<ID>-<name>/README.md`
and fills it in. The Verdict column above gets the one-line summary.

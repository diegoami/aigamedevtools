# AI game-dev tooling — research from r/aigamedev (Oct–Dec 2026)

Curated from top posts and threads on r/aigamedev, the aigamedevs/awesome list
(94 tools, 20 categories), Patch.gg's image-to-3D benchmark, and the Dec 12
Nano Banana 3 pipeline context guide. Every tool below has recent community
validation — not just a landing page.

Statuses: `proven` = multiple independent builders report production use;
`promising` = strong recent signal, early field reports; `watch` = interesting,
unproven or risky.

---

## 1. Image generation (the input to everything)

The subreddit meta: an image model produces the concept / reference sheet /
texture pass, and a 3D or 2D pipeline consumes it. Nano Banana is the default.

| Tool | Type | Access | Status | Notes |
| --- | --- | --- | --- | --- |
| **Nano Banana 3** (`gemini-nano-banana-3`) | image model | Google Interactions API v1beta, or `fal-ai/nano-banana-pro` | proven (NB2/Pro), promising (NB3, launched Dec 8 2026) | Transparent PNG, **layer splits**, dense maps (depth, normals, segmentation), SVG, upscale. No temperature/topP/seed — tune with `thinking_level` + `image_size`. High-thinking 4K calls take minutes (300s timeouts). ~$0.15/image. |
| FLUX (schnell/dev) | image model | open weights, local | proven | The free local baseline; many local pipelines start here. |
| Stable Diffusion 3.5 | image model | open weights | proven | Community license; fine for most indie use. |
| ComfyUI | node UI | open source (GPL-3.0) | proven | The hub that chains local image/3D/audio models; TRELLIS.2 ships native nodes. |

Reddit-sourced technique notes (NB→3D):
- Concept images: single subject, neutral light, **no baked shadows, mid-grey
  background** (white merges with white objects during cutout), pose that
  survives rotation.
- Multi-view sheets: verify every view against the others — generated side
  views were measured 25°+ off the requested angle in one toolkit's tests.
- Branch edits from one approved master in 1–2 hops; end edit prompts with a
  "keep" clause naming what must not change. Long edit chains soften quality.

## 2. Image-to-3D (we did sculpt/form; this is the bake-off field)

Patch.gg's Nov 2026 head-to-head (same knight/chest/mech/sneaker inputs, Blender
verification) — our pricing/quality baseline:

| Model | Price/mesh | Time | Tris | Textures | Known for |
| --- | --- | --- | --- | --- | --- |
| **TRELLIS.2** (Microsoft) | $0.35 | 2m07s | ~493k | 2 maps, 2048, **no normal map** | MIT-licensed 4B model; local via ComfyUI (~80s/prop on a 3090); PBR out. Pipeline deps (RMBG-2.0 CC-BY-NC, nvdiffrast) need care for commercial use — ComfyUI native path avoids nvdiffrast. |
| **Rodin Gen-2.5** (Hyper3D) | $0.40 | 2m10s | ~500k | 3 maps, 2048 | Fastest hosted, cheapest "keep"; chalky steel in one test. |
| **Tripo H3.1** | $0.60 | 4m18s | ~1.9M | 3 maps, **4096** | Densest, sharpest carve in clay mode; plan to decimate. |
| **Hunyuan3D 3.1 Pro** | $0.675 | 4m21s | ~500k | 3 maps, 4096 | Tencent hosted (3.6 released Nov 30 2026: cleaner high-poly, PBR, characters/creatures). **License excludes EU/UK/KR** on open 2.x weights. Local open option: Hunyuan3D-2mv (multi-view, 6–10GB VRAM). |
| **Meshy 7.1** | $1.20 | 4m23s | ~117k | 3 maps, 2048 | **Lightest meshes**, plus rigging/animation add-ons; smeared back-faces in one test. |
| Idol (Speridlabs) | ? | ? | 262k Gaussians | baked | Only open-weights entrant, outputs a **Gaussian splat** not a mesh — different downstream use. |

All five hosted ones are callable through **fal.ai with one API key** (Runway
Dev also resells Tripo/TRELLIS.2/Hunyuan). Community verdicts: TRELLIS.2 and
Pixel3D "did a fantastic job" texturing the same clay model (u/dilberry);
RTX 3070 8GB user runs Hunyuan3D 2.1 → Hi3D refine → decimate → TRELLIS.2
texture → normal bake (u/zjgkkn, 94 points).

Local hardware reality: TRELLIS.2 wants 24GB officially but fits a 3090
(18.1GB peak) and has a low-VRAM streaming fork (<3GB). Hunyuan3D-2 needs
6GB shape / ~24GB shape+texture (run as separate stages).

## 3. Game-ready cleanup (what actually makes outputs usable)

The strongest community consensus in the whole research: **never ship raw
generator output.** Every pipeline worth copying ends in Blender headless.

- **Blender MCP** (MIT) — Claude/agents drive Blender directly: prompt-assisted
  modeling, scene assembly. "Getting good results with Claude driving Blender
  over MCP" is a recurring answer.
- Blender headless Python pass (the standard): join → decimate to poly budget →
  fix normals → UV unwrap → bake (normal from the hi-poly) → set origin/forward
  axis → export GLB. Keep the script so assets regenerate.
- Validate: render 5 angles with real lighting; check folded edges and tri
  counts automatically after every run.
- Texture re-paint trick: render the grey model from fixed cameras, let NB paint
  the render sheet preserving silhouettes, project back with camera-visibility
  weights; measure silhouette IoU.

## 4. 2D, sprites, pixel art

| Tool | Type | Status | Notes |
| --- | --- | --- | --- |
| **PixelLab** | pixel art gen | proven | Characters, animation, sprite sheets, environments; Aseprite plugin. |
| **Retro Diffusion** | pixel art gen | proven | Designed with pixel artists; sprite/animation focus. |
| stage-gen | open source 2D pipeline | promising | GPT-Image 2 with native transparency → validated/assembled assets; authoring rules stay yours. |
| SpriteCook | sprites + MCP | promising | SpriteCook ships an MCP server so agents generate pixel art for you. |

## 5. Animation & motion

The pain point: "combat animations in opus... utterly useless" (u/BladenBranch)
— hand-authored LLM animation keeps failing; dedicated motion models are the fix.

| Tool | Type | Status | Notes |
| --- | --- | --- | --- |
| **NVIDIA Kimodo (text-to-motion)** | open source Blender plugin + server | promising | Open-sourced Oct 30 2026; runs on own GPU, outputs standard armature keyframes. |
| **Uthana** | text/video → human motion | promising | Retargets across characters. |
| Cascadeur | physics-assisted keyframing | proven | AI posing + mocap cleanup; watch free-tier license. |
| Rokoko Vision / DeepMotion | video mocap | proven | Free webcam mocap entry points. |
| Mixamo | rigging + anim library | proven | Still the free fallback for humanoid rig + library. |
| Meshy rigging/animation | mesh → rigged | promising | Auto-rig the winning image-to-3D mesh directly. |

## 6. Audio: voice, SFX, music

| Tool | Type | Status | Notes |
| --- | --- | --- | --- |
| **ACE-Step** | music foundation model | proven | Open source (Apache-2); the subreddit's open music pick. |
| **Chatterbox** (Resemble AI) | TTS | proven | MIT, zero-shot cloning, emotion exaggeration control. |
| **Kokoro-82M** | TTS | proven | Tiny/fast; runs locally alongside a game. |
| ElevenLabs | TTS + SFX | proven | Best expressive quality; costs scale with lines. Lip-sync pairing seen in the Action-RPG showcase post. |
| Stable Audio Open | SFX/loops/ambience | proven | Open weights, short-form audio. |
| AudioCraft (MusicGen/AudioGen) | music + SFX | proven | Local generation, MIT code. |
| MMAudio | video → synced audio/Foley | promising | Trailers and cutscenes. |

## 7. NPC brains

| Tool | Type | Status | Notes |
| --- | --- | --- | --- |
| **Player2** | free NPC API | promising | Free AI NPC APIs for games/mods, **no API keys needed** — lowest-friction first demo. |
| **NobodyWho** | local LLM in-game | proven | Godot/Flutter/RN/Swift bindings; streaming, tool calling, structured output, built-in STT+TTS, no server. |
| **LLMUnity** | local LLM in Unity | proven | RAG support, Apache-2. |
| Convai | NPC platform | proven | Voice + actions, Unity/Unreal plugins. |
| Inworld | realtime character AI | proven | Paid, polished. |
| NVIDIA ACE | digital-human suite | promising | On-device + cloud: speech, intelligence, facial animation. |
| whisper.cpp / faster-whisper | STT | proven | Player voice input; whisper.unity exists for in-engine. |

## 8. Engine integrations, agents, playtesting

| Tool | Type | Status | Notes |
| --- | --- | --- | --- |
| Godot-MCP / Coding-Solo godot-mcp | MCP servers | proven | Launch editor, run project, read debug output from an agent. |
| Unity-MCP / MCP Unity | MCP servers | proven | 100+ editor tools; scene/object/test manipulation. |
| Unreal-MCP | MCP server | promising | UE 5.7, C++ plugin + .NET sidecar. |
| nunu.ai / modl.ai | playtest agents | watch | Paid; agents playtest like humans on real devices. |
| Unity ML-Agents | RL training | proven | Free; test bots, balancing. |

## 9. World & level generation

| Tool | Type | Status | Notes |
| --- | --- | --- | --- |
| HunyuanWorld 1.0 | open weights world gen | promising | Explorable 3D worlds from text/image (same EU/UK/KR license caveat). |
| Marble (World Labs) | persistent 3D worlds | promising | Text/image/video → editable world. |
| Skybox AI | 360° skyboxes | proven | Quick environment wins. |

## 10. Evaluated & parked

- **Kimi 3D Make** (K3.1 Pro, Oct 30 2026) — evaluated Dec 2026, not adopted.
  Agent layer that drives Blender/CAD; its mesh generation is a Tripo plugin
  billed to Kimi credits. Overlaps our D03 (Claude + Blender MCP, vendor
  neutral) and can't replace Tripo in D02 (no 3D-gen API — web/chat only, so
  not scriptable, opaque model version/settings). Its unique strength is
  parametric/CAD (BenchCAD 92.7% self-reported) — irrelevant to our current
  demos. K3.1 Pro weights are open either way. **Decision:** plan resigned;
  revisit only if D02's winner is Tripo AND we end up hand-driving assets
  through a chat UI at volume — then "bundled credits vs per-mesh API" is a
  real cost question.

## 11. The license trap (read before shipping anything)

u/jonnygravity read the terms of 36 tools (132-point post, Oct 21 2026):
**most free tiers can't go into a paid game, and some paid tiers can't either.**
Specifics that affect our shortlist:

- Hunyuan3D 2.x weights: territory exclusion (EU/UK/KR) + permission needed
  above 1M MAU. TRELLIS.2: MIT weights, but default pipeline pulls RMBG-2.0
  (CC-BY-NC) and nvdiffrast (non-commercial) — use the ComfyUI native path.
- Tripo, Sloyd, Scenario, Luma, Cascadeur, Recraft, Suno free tiers: no
  commercial use of outputs.
- Rule for every demo: record the vendor's exact sentence + URL + date in the
  results doc, like the license post did (212 claims re-verified).

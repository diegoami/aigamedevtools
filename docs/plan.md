# Plan: how we create demos and test-drive tools

## Goal

Turn the r/aigamedev shortlist into evidence we can act on: for each candidate,
a working demo in this repo, objective numbers, a license verdict, and a
decision (adopt / pilot / pass) with integration notes for our projects.

## Principles (taken from what worked on r/aigamedev)

1. **Same inputs, every candidate.** A fixed benchmark set makes results
   comparable (Patch.gg's method: same knight/chest/mech/sneaker through six
   models).
2. **Measure, don't vibe.** Record price, wall time, tri count, texture maps
   and sizes, file size, and import success. Count them in Blender or the
   engine, not from the vendor's UI.
3. **Judge in-engine.** 5-angle lit renders + a real import into the target
   engine. Never judge from one flat render.
4. **License check is part of the demo, not an afterthought.** Quote the exact
   term + URL + date. If commercial status is unresolved, the tool caps at
   "pilot for internal demos only".
5. **Timebox ruthlessly.** Hosted demos ≤ half a day. Local installs ≤ 1 day
   and only when open weights are the point (cost, privacy, offline).
6. **Keep the scripts.** Every demo leaves behind a runnable script so the
   pipeline reruns when models update (the space moves monthly).

## The benchmark set (Phase 0 defines it once, everything reuses it)

| Slot | Asset | Why |
| --- | --- | --- |
| CHR-1 | One humanoid character (hero quality) | stresses topology, rigging, animation |
| PROP-1 | One hard-surface prop (chest / mech part) | stresses geometry detail |
| PROP-2 | One organic prop (plant / creature) | stresses organic shapes |
| TEX-1 | One tileable PBR material | texture-pipeline demos |
| ENV-1 | One small environment vignette | world/skybox demos |
| SPR-1 | One sprite character, 4 directions | 2D/pixel-art demos |

Each slot gets a Nano Banana "master concept" image, approved once, kept in
`demos/_benchmark/inputs/`. All demos branch from these — never regenerate
per-demo, or comparisons rot.

## Scoring rubric (0–2 each, recorded in every results doc)

- **Quality**: does output look right at game camera distance?
- **Game-readiness**: tri count, texture budget, import success, no manual fixing needed?
- **Speed & cost**: wall time and $ per asset, at our expected batch sizes (~50–500 assets)?
- **Pipeline fit**: scriptable via API/CLI? Fits our repo + engine?
- **License**: commercial use clear? (2 = yes with quote, 1 = unresolved, 0 = no)

Verdicts: **adopt** (≥7/10 with license 2) → goes into a project;
**pilot** (5–7) → second, bigger demo before deciding; **pass** (<5 or license 0
for commercial use) → write down why.

## Phases

Ordered by (a) leverage — image models feed everything — and (b) cheap wins
first. Phase 2 is the direct successor of our sculpt/form experiment.

- **Phase 0 — Lab setup** (repo, benchmark set, rubric, scripts skeleton)
- **Phase 1 — Image generation baseline**: Nano Banana 3 (concept, multiview
  sheet, layer split, depth/normal map, transparent cutout). Everything later
  consumes these outputs.
- **Phase 2 — Image-to-3D bake-off**: TRELLIS.2, Rodin 2.5, Tripo H3.1,
  Hunyuan3D 3.1 Pro / 3.6, Meshy 7.1 — one fal key, same inputs, Patch.gg-style
  comparison table. Optional local arm: TRELLIS.2 via ComfyUI if we have ≥16GB.
- **Phase 3 — Game-ready pipeline**: Blender headless cleanup script + Blender
  MCP; decimate, bake normals from hi-poly, UV, GLB, import check. This phase
  turns Phase 2's raw meshes into shippable assets — the step every Reddit
  pipeline insists on.
- **Phase 4 — Audio** (cheapest wins, no 3D dependency): Chatterbox/Kokoro
  local TTS, ElevenLabs, ACE-Step music, Stable Audio Open SFX.
- **Phase 5 — NPC brains**: Player2 (free, no keys) → NobodyWho (local Godot)
  / LLMUnity (local Unity) → Convai if we need polish.
- **Phase 6 — Motion**: Kimodo Blender plugin, Uthana, Meshy auto-rig + anim,
  Mixamo fallback. Depends on Phase 3 (need a clean rigged-ready mesh).
- **Phase 7 — Agent loop**: engine MCP server for our main project + automated
  import checks; optionally ML-Agents smoke-test bots.
- **Phase 8 — Exploratory**: HunyuanWorld / Marble / Skybox, pixel-art tools
  (PixelLab, Retro Diffusion), splats (Idol) — only when a project actually
  needs them.

## Cost envelope

Patch.gg's numbers let us budget precisely: a full Phase 2 bake-off is ~$3–5
per benchmark asset at list price; the whole phase across 5 slots with reruns
fits in **~$25**. Phase 1 concepts: ~$0.15/image, **<$5** total. Phases 4–7 are
mostly free/open-weight; ElevenLabs/Convai pilots capped at a few dollars of
credits. Hard cap per demo: **$10** unless we decide to scale a winner.

## What "done" means for a phase

Every demo folder contains: filled results doc (rubric scores, numbers,
license quote, verdict), the runnable script, inputs, raw outputs, and the
game-ready artifact that passed the import check. Phase close-out appends a
one-line verdict row to the table in `docs/backlog.md` and, for adopted tools,
an integration note describing exactly how a project uses it (API snippet,
where files land, regeneration command).

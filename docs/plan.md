# Plan — the lab serves a new game (name TBD)

**Purpose of this lab:** test tooling — **not full-fledged projects**, the
game or anything else. Deliverables here are: probe verdicts, sample
artifacts in loadable content-pack form, and reusable recipes (scripts,
prompts, pipelines). When a probe starts wanting to become a real feature,
that's the tool graduating — the work moves out to a real repo and the
verdict stays here.

**Customer:** a **new project** (name/repo TBD) — not a rescope of
cerea-vice, which stays as the demo it already is. The new game carries over
the decided design:

- ETS2-style abstracted LoD maps (OSM-inspired, relative positions kept,
  accuracy pretense dropped) — "learn Berlin by driving it"
- navigation-learning core intact: signs, landmarks, compass, no GPS
- place-agnostic engine: towns, cities, regions are **loadable content
  packs**; Berlin is the first city-LoD pack, NRW a future region pack;
  no pack special-cased in engine code
- presentable visual bar from day one (the lab exists to enforce this)

**Prior art to borrow, not inherit:** cerea-vice's palette-driven
flat-shaded style, canvas sign generation, loadable district JSON pattern,
and its LLM-written-builders pipeline are references — each gets re-decided
for the new project.

## The lesson that reshaped this plan (Dec 2026)

The first plan (per-tool demos: NB3 parallax scene, image-to-3D bake-off,
gates, metrics, benchmark freeze protocol) was overengineering: tools without
a target. The review process added process to compensate for the missing
purpose. This plan inverts it: **a probe exists only to answer a named tool
question for the target game.** One question, one afternoon-ish, one sample
artifact.

## What the rebooted game actually needs (LoD-Berlin)

| Need | Current state | Tool question |
| --- | --- | --- |
| **District identity** (Mitte ≠ Kreuzberg ≠ Prenzlauer Berg) | flat-shaded boxes, one palette | Claude-written generator driven by per-district parameter JSON vs palette-constrained texture sheets? |
| **Landmarks** (Fernsehturm, Brandenburg Gate, Siegessäule, …) | none | Claude-written parametric builders vs image-to-3D (decimated, baked to palette) on 2–3 of the 5–8 hero landmarks. Ideal workload: few objects, hero quality |
| Map LoD abstraction (ring/radial/district from OSM) | real-place OSM pipeline (prior art) | core engineering for the game project, not a lab probe |
| Surface richness | zero textures | palette-constrained tileable façade sheets per district style |
| Missions/audio | templated requests; synthesized engine/brake/reverse (`Sound.ts`), no ambience | LLM mission wording over graph-computed routes (committed data); city ambience: synth vs open-weight samples |
| Passenger animation | People.ts (simple) | lowest priority |

Berlin reference anchors for everything visual: Fernsehturm (north star),
Ringbahn/Stadtring (circles), Spree (river), radial arteries, district
style guide = the district-identity probe's target.

## What Claude brings (and doesn't)

The lab runs in Claude Code, and the prior art (cerea-vice's world builders,
canvas signs, `Sound.ts` engine synth) was already LLM-written code. So every
probe gets a **Claude arm**, and Claude is the default orchestrator. Know its
limits before assigning it a role:

| Claude can | Claude can't |
| --- | --- |
| write generators: Three.js geometry, canvas/SVG textures, WebAudio synths, Blender headless Python | output raster images, meshes or audio directly; those come from NB3/FLUX, image-to-3D, Stable Audio |
| emit schema-valid JSON (structured outputs) for missions and pack data | know Berlin street topology reliably; routes come from the graph, Claude only writes the wording |
| look at renders (vision up to 2576 px, reads screenshots well) and critique them against a reference | replace the owner's eye; its critique filters drafts, the side-by-side decides (rule 3) |
| write style guides and specs from architectural knowledge (Traufhöhe, Gründerzeit vs Plattenbau rhythms) | match a look on the first try; ask for 3–4 distinct directions first, then build the one you pick (current models take no temperature, so variety comes from asking) |

Two consequences for the format:

- **Code is not a pack asset.** A Claude-written generator lives in the
  engine, written once and generic. Packs carry only its **parameters**
  (district JSON) or its **baked output** (PNG/GLB/OGG). A probe passes only if
  the identity it shows is expressible that way. Otherwise it's engine surgery
  (rule 2).
- **Recipes graduate as skills.** A `ship` verdict packages its recipe
  (prompt + script + validator) as a Claude Code skill the game repo can
  install. Record the model and effort used, because they're part of the recipe.

## What Astra brings (and doesn't)

Astra here means **GPT-6.2 Astra** (`gpt-6.2-astra`) through Codex or the
OpenAI API. Claude stays the default orchestrator. Give Astra an arm where
image editing or inspection changes how we author the asset.

| Astra can | Astra can't |
| --- | --- |
| Generate and edit raster images through the **GPT Image** tool, including reference-guided façade sheets, textures and decals. Script tiling, palette quantization and PNG export | Emit pixels directly from the reasoning model or guarantee seamless repeats, exact colours, UV alignment or correctly spelled signs from a prompt |
| Write and run Three.js, Blender Python and canvas/SVG generators and inspect renders | Directly generate meshes, GLBs, rigs or animations. P1 still needs a builder or an image-to-3D tool |
| Write procedural audio generators, mix samples, inspect spectrograms and run OGG encoders | Listen directly or generate environmental recordings. Separate speech models offer little for P4 |
| Read text, screenshots, photographs, diagrams and texture sheets. Compare a windshield view against a reference and revise the source | Read raw audio or video natively, or generate video. Extract frames or use a separate tool for video inspection |
| Emit schema-constrained JSON through Structured Outputs. Use function calling, shell commands, browser automation, Python, file search and image tools | Guarantee factual correctness through a schema. Check routes, turn order and palette membership in code |
| Stream text and operate interactive authoring tools. Separate OpenAI Realtime models support live voice interaction | Act as a native live audiovisual model. All generation stays offline from the game's perspective |
| Work through Codex on an eligible ChatGPT subscription or through a metered API. Run generated scripts locally | Run Astra locally or offline. No downloadable Astra weights. Subscription limits apply and API billing is separate |

**Cost basis (December 2026).** [ChatGPT Plus](https://help.openai.com/en/articles/6950777-what-is-chatgpt-plus)
is $20/month. [Astra access](https://openai.com/index/introducing-gpt-6-2-astra-sol/)
includes Codex on eligible Plus, Pro, Enterprise and Edu plans. Existing
subscription capacity counts as $0 incremental spend. [Standard Astra API rates](https://developers.openai.com/api/docs/models/gpt-6.2-astra)
per million tokens for short contexts are $8 input, $0.40 cached input and
$40 output. [GPT Image](https://developers.openai.com/api/docs/guides/image-generation)
is metered separately on the API. GPT-Image-2.6 costs $30 per million
billable image output tokens plus inputs. Backlog caps assume subscription
capacity for reasoning.

Bake everything before delivery. The pack receives only JSON, PNG, GLB or
OGG. Prompts, model calls, scripts and validators stay in the lab recipe.
The owner's side-by-side screenshot decides the look.

## Probe format (replaces gates/metrics/benchmark protocol)

1. Name the **slot** in the game (what ships, where).
2. Build the smallest artifact that fills it, in the game's style
   (palette, flat-shading, no runtime fetches).
3. Judge: does it look right next to the existing world (side-by-side
   screenshot), does it import, what did it cost? Screenshots come from
   cerea-vice's `tools/capture-views.mjs` (fixed poses + colour statistics),
   so Claude can run a render → critique → revise loop headlessly (≤3
   rounds) before the owner sees anything. Palette adherence is measured by
   script, not by eye or by Claude.
4. Verdict in the probe folder: **ship / keep / drop** — recipes and sample
   artifacts stay here for the game project to adopt; the lab never builds
   the game itself.

Style references: cerea-vice's palette-driven flat-shaded look as the
standing reference until the new project defines its own. No benchmark sets,
no scoring rubrics,
no cross-demo freeze rules. If a probe can't state its game slot in one
sentence, it doesn't start.

## What got parked (not deleted)

- D01 NB3 field-station scene (parallax/depth/relight): parked with its
  scaffold — first-person low-poly 3D doesn't consume painterly raster
  scenes. NB3 returns only as the texture-sheet probe (P2) if wanted.
- Generic image-to-3D bake-off (D02/C1): folded into P1, which runs it on
  landmarks only, against a Claude-written parametric arm. A wider bake-off
  (props, vehicles) revives only if P1 says AI meshes beat parametric builders.
- D01b provider comparison, benchmark sets, review-prompt machinery: parked
  with the issue #1 thread for the record.

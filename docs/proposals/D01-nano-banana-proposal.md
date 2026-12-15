# D01 proposal — Nano Banana demo

Status: draft for review. Reviewer prompt at the bottom (paste into any model).

## Context

- Goal: first demo of the aigamedevtools lab, testforma-style: one tool, one
  self-contained demo folder, a small built-around Three.js scene, published
  on GitHub Pages (single repo, relative paths, works offline).
- Tool under test: **Nano Banana 3** (`gemini-nano-banana-3`, launched
  2026-12-08) and/or **Nano Banana Pro**. Image model — no mesh output. New
  capabilities relevant here: transparent PNG, **layer splits**,
  **dense perception maps** (depth, surface normals, segmentation), SVG out,
  upscale. Tuned via `thinking_level` + `image_size` (no temperature/seed).
  Multi-layer/high-thinking 4K calls can take minutes (300s timeouts).
- Budget: ~$3 cap for this demo (NB Pro was $0.15/image in Patch.gg's Nov
  test; NB3 price unconfirmed — first call pins it).
- Outputs of this demo feed D02 (image-to-3D bake-off), so whatever we build
  must also produce clean multi-view reference images of one character.

## Candidate designs

### A — "Living painting" 2.5D scene (recommended core)

One environment vignette (e.g., alpine survey post — matches testforma's
Field Station identity). Then:

1. **Layer split**: bg / midground / foreground as transparent PNGs → Three.js
   composites with mouse-move parallax.
2. **Depth displacement**: same scene + its depth map → displaced plane, slow
   camera fly-through. Toggle between the two modes on one page.

Proves: layer + perception-map outputs are usable as *game* inputs (parallax
backgrounds, 2.5D levels). Instantly gallery-worthy. Testable numbers:
depth-map edge agreement with RGB (we measure, e.g., gradient correlation),
layer cleanliness (fringe/halo pixels at cutout edges), cost/time per image.

### B — Character turnaround studio (recommended section, feeds D02)

One approved master character → 4-view sheet (front / left / back / 3-4).
Research claim to verify: generated side views drift 25°+ off the requested
angle; some left/right swaps. We check views against each other (silhouette
IoU), regen from master what fails, and hand the approved views to D02.
Built-around: turnaround viewer + D02's mesh turntable beside the sheet.

### C — Style-locked asset brancher (alternative)

One master → 8–10 variants in 1–2 hops with explicit "keep clauses" (same
character, new pose/outfit/item). Tests the community pain point: long edit
chains soften quality, style drifts across sessions. Built-around: asset-sheet
explorer toggling variants in a scene. Highest *research* value (answers "can
we build a consistent asset pack with this?"), least visually dramatic.

### D — SVG output footnote

NB3 emits SVG — a wayfinding plate / UI icon set composited into a Three.js
scene (testforma's Clipen plate, but AI-generated). Cheap; only as a small
extra section, not a standalone demo.

## Recommendation

**A + B in one demo page**: fly through the environment (depth + layers),
flip to the character turnaround that D02 consumes. ~13–15 images ≈ $2–3.
C runs later as its own mini-demo if the reviewer likes it — it doesn't
block D02.

## API routing (no hard dependency on fal)

fal is a convenience aggregator (NB + all five D02 models, one key), not a
requirement. Options, cheapest-friction first:

| Route | What it gives | Cost | Notes |
| --- | --- | --- | --- |
| Google AI Studio key (direct) | NB3 / NB Pro, Interactions API v1beta, all new features first | free tier exists, then paid | feature-complete path; needs a Google key |
| **OpenRouter (existing credit)** | Gemini image models incl. nano banana family | pay-per-use credit we already hold | owner's standing preference is to not lean on OpenRouter; verify it exposes NB3's layer/depth params |
| fal.ai key | NB Pro/NB3 + D02's five models, one key | ~$0.15/img list | consolidate when D02 starts, if at all |
| **OpenAI (existing plan)** | GPT Image 2 — *native transparency* | API spend (separate from ChatGPT sub) | strongest comparison column for A's cutout/layer features |
| Alibaba qwen-image / image-edit (existing plan) | image gen + edit | covered by token plan; owner rule: only on explicit request | optional comparison column |
| MiniMax image-01 | image gen | needs one call to check Token Plan coverage | optional comparison column |
| FLUX / SD 3.5 local | free, open weights | $0 | fallback if APIs fail; no layer/depth features |

Subscriptions that *cannot* generate images (kimi, claude, open go / mimo):
use for prompt engineering and output critique instead.

## Open questions for the reviewer

1. Is A+B the right demo, or is there a more compelling built-around artifact
   for an image model with layer/depth/SVG outputs? 2D game jam? Fake
   isometric level? Storyboard → animatic?
2. Should D01 compare providers (NB3 vs GPT Image 2 vs qwen-image) on the
   same features, or stay single-tool to keep the demo focused? (Compare now =
   more valuable research, blurrier demo story; compare later = a D01b.)
3. Depth-map quality: is gradient correlation vs RGB the right cheap metric,
   or is there a standard perception-map benchmark worth adopting?
4. Any reason to prefer Google-direct over OpenRouter/fal for NB3 given the
   owner's existing plans and his OpenRouter caution?
5. What would make this demo fail its purpose for D02 — how clean must the
   turnaround views be to trust the bake-off?

## Success criteria

- Demo page on Pages: parallax + depth fly-through toggle, turnaround viewer,
  works offline, no console errors.
- RESULTS.md: real per-image price from first call, time per call type, depth
  agreement number, view-drift IoU numbers, license quote (Gemini terms re:
  training on outputs / commercial use) with URL + date.
- D02 inputs exported: one approved 4-view character sheet + one prop concept.

---

## Review prompt (paste into any reviewer model)

You are reviewing a demo proposal for a small AI-game-dev tooling lab. Read
this file: it contains context, four candidate designs, a recommendation, API
routing options, and open questions. Judge: (1) is the recommended demo the
most compelling and useful choice given the constraints (GitHub Pages,
testforma-style built-around artifact, ~$3 budget, outputs must feed an
image-to-3D bake-off next)? (2) answer the five open questions; (3) propose
at least one materially different alternative demo design if you think a
better one exists, with its built-around artifact and what it would prove;
(4) list anything factually risky in the pricing/API claims. Be specific and
adversarial; do not restate the proposal.

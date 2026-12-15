# D01 proposal — Nano Banana demo

Status: **approved with revisions** — review posted in
[issue #1](https://github.com/diegoami/aigamedevtools/issues/1); revisions
folded in below. Reviewer prompt kept at the bottom for reference.

## What the demo is (post-review)

One **field station** scene (ENV-1) carrying three interaction modes, plus
the character turnaround that feeds D02:

1. **Layered parallax** — bg/mid/fg transparent layers (Google documents 3–6
   full-canvas layers per split; verify base is opaque, foreground layers
   have usable alpha)
2. **Depth displacement** — fly-through of the painting; must decode Google's
   nonlinear depth encoding before displacing
3. **Normal-map relighting** — NB3 surface normals drive a movable light

CHR-1 (asymmetric outfit, distinctive silhouette) carries a surveying
instrument that doubles as **PROP-1**: its clean, isolated image is the
frozen common baseline that D02 runs through all five image-to-3D models.
Multiview scoring happens separately, only where supported.

Turnaround: views generated from the one approved master, sheet assembled
locally. "Left" defined from the character's perspective; three-quarter angle
specified numerically.

**Follow-up (parked, issue #1 discussion):** inspection game — flashlight
relights via surface normals, segmentation masks make instruments clickable,
transparent cutouts populate an inventory. Also parked: **D01b** provider
comparison (GPT Image 2 transparency is preview-only support; qwen-image
opt-in; prompts/settings/scoring saved from D01 to reuse).

## Metrics (revised by review)

Depth map (annotate the source image *before* seeing the map; decode the
rainbow encoding before scoring — RGB gradient correlation rejected, it
rewards copying paint and shadows):

- Near/far ordering correct on ≥18/20 unambiguous point pairs
- Boundary F1 ≥ 0.75 within 3px at 1K on annotated occlusion edges
- No tearing/exposed holes on a fixed camera sweep; save frames at both
  extremes

Turnaround gating (silhouette IoU rejected — penalizes legitimate
foreshortening):

- Each view within ~10° of target, no mirrored details
- Normalized landmark heights within 5% in a fixed pose
- Complete silhouette, consistent framing, clean background, equipment
  unchanged
- ≤2 retries per failed view within budget; rejected views recorded; a
  failed sheet is withheld from multiview use — the PROP-1 single-image
  benchmark proceeds regardless

## API routing (decided)

**Google direct**, model pinned `gemini-nano-banana-3`, API v1beta.

Owner's Google subscription ("agy") covers interactive concept exploration
(Gemini app / AI Studio UI): seed-picking and master approval happen there at
no marginal cost. The scripted pipeline still runs on the API — subscription
quota doesn't extend to it (no free NB3 tier per the review) — so the frozen
batch itself stays ~$0.50–$0.76 at 1K–2K. First check in AI Studio billing:
whether the plan bundles any API credits.

Pricing (Google's standard API pricing page, per review): no free NB3 tier;
15 image outputs ≈ **$0.50 (1K) / $0.76 (2K) / $1.70 (4K)** before inputs and
thinking — a layered split bills *every returned layer*, so the $3 cap
assumes 1K–2K starts, ≤2 retries per view, and per-operation usage logging.

Other routes stay documented for D01b: OpenRouter credit (owner prefers not
to lean on it; NB3 feature parity unverified), fal (~$0.15/img Pro list),
GPT Image 2 (preview transparency), qwen-image (opt-in only), MiniMax
image-01 (coverage unverified), local FLUX/SD3.5 (free fallback).

## Success criteria

- Demo page on Pages: parallax + depth fly-through + normal relighting on
  the field station, works offline with networking disabled (Three.js
  bundled locally), no console errors
- RESULTS.md: real per-image and per-layer cost from usage logs, time per
  call type, the three depth metrics, the four turnaround checks, license
  quote (Gemini terms) with URL + date
- D02 inputs exported: frozen PROP-1 instrument image + approved CHR-1
  views (or the recorded rejects if the sheet fails)

## Original candidates (kept for reference)

A: living painting 2.5D scene · B: turnaround studio · C: style-locked
brancher (later mini-demo) · D: SVG footnote — full descriptions in issue #1
and in git history.

---

## Review prompt (superseded, kept for reference)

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

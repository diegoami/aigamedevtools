# D01 — Nano Banana field station · workflows

Tool: **Nano Banana 3**, Google AI Studio direct, model pinned
`gemini-nano-banana-3`, API v1beta. Demo page: `scene/index.html` (offline,
Three.js bundled in `scene/vendor/`).

## Handoffs

```
ENV-1 master (benchmark) ──► layer split ──► outputs/env-layers/*.png ─► parallax mode
        └──────────────────► depth map ────► outputs/env-depth.png ────► depth mode (decode encoding first!)
        └──────────────────► normal map ───► outputs/env-normals.png ───► relight mode
CHR-1 master (benchmark) ──► 4 views (one call each, from master) ─────► turnaround gate ─► D02 multiview
        └──────────────────► PROP-1 isolated instrument ───────────────► frozen D02 baseline image
```

## Pipeline stages (`generate.sh <stage>`)

| Stage | Calls | Budget note |
| --- | --- | --- |
| `env-master` | 1 × 2K high-thinking | concept, seeds if needed |
| `env-layers` | 1 split (3–6 layers **billed per layer**) | verify base opaque, fg alpha clean |
| `env-depth` | 1 | decode rainbow encoding before use/scoring |
| `env-normals` | 1 | tangent-space |
| `chr-master` | 1 × 2K | asymmetric outfit per benchmark prompt |
| `chr-views` | ≤4 + ≤2 retries per failed view | one call per view, from master |
| `prop1` | 1 | isolated instrument → D02 |

Every call appends one line to `outputs/usage-log.jsonl`:
`{stage, model, images_returned, tokens_in/out, cost_usd, seconds, date}` —
the RESULTS.md numbers come from this log, not memory.

## Gates (from review, issue #1)

- Depth: ≥18/20 near/far point pairs correct; boundary F1 ≥ 0.75 within 3px
  at 1K on annotated occlusion edges (annotate source *before* seeing the
  map); no tearing/holes on fixed camera sweep — save frames at extremes.
- Turnaround: within ~10° of target, no mirrored details (asymmetric outfit
  makes flips obvious), landmark heights within 5%, clean framing/equipment,
  ≤2 retries per view, rejects kept in `outputs/rejected/`.
- A failed view sheet is withheld from D02 multiview — the PROP-1
  single-image benchmark proceeds regardless.

## Offline rule

`scene/` has zero CDN references; test with networking disabled
(`browser --offline` or devtools throttle) before publishing.

## RESULTS.md

Copy `docs/results-template.md` → this folder as `RESULTS.md` when the first
batch runs; per-image/per-layer cost, times, metrics, license quote
(Gemini terms + URL + date), verdict.

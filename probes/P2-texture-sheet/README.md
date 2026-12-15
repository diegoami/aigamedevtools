# P2 — Texture sheet

- **Tool question (one sentence):** Can reference-guided image editing (Astra + GPT Image, fed A's layout) give a Gründerzeit façade more character than a procedural or independently generated sheet while preserving cerea-vice's flat-shaded look?
- **Game slot:** `facade.png`, one palette-locked sheet in a district pack: 16 m × 24 m at 32 px/m (512 × 768), repeating horizontally, mapped on a building wall.
- **Date:** 2026-12-15
- **Verdict:** **keep** (owner, 2026-12-15): A is the baseline sheet; the reference-edit recipe (C hosted, B2 local) is kept, not adopted, until tuned. No skill packaged yet (that is for `ship`).

Slot facts taken from cerea-vice (read-only): façades are `CanvasTexture` tiles drawn with `fillRect` (`paintedFacade` in `src/world/Scenery.ts`), 128 px per 4 m = 32 px/m, `NearestFilter` magnification, `MeshLambertMaterial`, no runtime fetches; palette in `src/world/palette.ts`. The shipped tile is one storey and two shuttered windows, repeated in both directions (arm **R** below, rendered for reference only).

## Arms

| Arm | Tool | Access | Model / version + settings |
| --- | --- | --- | --- |
| A | Claude-written procedural drawing (Python/Pillow, hard-edged rects and polygons, no AA) | this session | Claude Sonnet 5.5, default effort, 1 draft + 1 fix |
| B | Local FLUX.2 [klein] 4B, text-to-image only, no layout reference | open weights (Apache-2.0), RTX 4090 Laptop 16 GB, diffusers 0.43, bf16 + CPU offload, 4 steps, guidance 1.0, 768×1152 | 2 prompt rounds × 4 seeds; seed 2 of round 2 picked by Claude's critique |
| B2 | Local FLUX.2 [klein] 4B fp8 **reference edit of A's sheet** (same job as C), headless through ComfyUI (stock template `image_flux2_klein_image_edit_4b_distilled`, `comfy/b2-api-workflow.json`), 4 steps, cfg 1, euler, ~7–21 s per run | open weights (Apache-2.0), RTX 4090 Laptop 16 GB, ComfyUI `d165b10`, torch 2.15 + cu132, run with `--disable-dynamic-vram` (default dynamic-VRAM manager `comfy-aimdo` 0.6.2 segfaulted on the first offload) | 1 prompt round (`prompts/B2-edit-r1.txt`), 6 runs: seeds 0–1 × {plain, circular-VAE, circular-VAE + latent roll}; plain seed 1 picked by best raw seam; same post-process as C |
| NB3 | Nano Banana 3, Gemini API v1beta `generateContent`, 2:3 at 2K (1664×2496), key from `~/.config/ai-keys.env` | API (paid-tier project) | `modelVersion: gemini-nano-banana-3`; 3 edit runs of A's layout (`prompts/NB3-edit.txt`, the C r2 prompt without the tool instructions) + 2 text-only runs; edit-0 picked (all 3 near-identical); `gen/facade_nb3.py`, `outputs/NB3/usage-log.jsonl` |
| B3 | Local FLUX.2 [klein] **9B** (bf16 file cast to fp8 on load), same ComfyUI edit workflow as B2 | open weights, HF token (gated repo) | 1 prompt (`prompts/B2-edit-r2.txt`, palette-aware), 3 seeds; seed 1 shown |
| C | Codex CLI → `gpt-6.2-astra` (effort medium) → built-in GPT Image tool (`gpt-image-2` per the Codex image skill), reference = A's sheet ×2 | ChatGPT Pro subscription via Codex | 2 rounds (`prompts/C-edit-r1.md`, `-r2.md`); r2 used |
| R | cerea-vice's shipped façade tile on the same wall | n/a | reference only, not an arm |

Note: `docs/plan.md` says "GPT-6.2 Astra"; the Codex default on this machine is `gpt-6.3-astra`. I pinned `-m gpt-6.2-astra` (accepted, logged as `model: gpt-6.2-astra`).

## Recipe

```bash
cd probes/P2-texture-sheet && (cd fixture && npm i)          # three@0.180, playwright-core
export CHROME=<chrome-headless-shell>                         # e.g. ~/.cache/ms-playwright/chromium_headless_shell-*/…
python3 gen/facade_a.py                                       # A  -> outputs/A/facade.png + outputs/layout.json
./run_c.sh 2 && python3 gen/facade_c_post.py outputs/C/raw/r2.png outputs/C/facade.png     # C
$FLUX_VENV/bin/python gen/facade_b_flux.py prompts/B-prompt-r2.txt outputs/B/raw-r2 0,1,2,3
python3 gen/facade_b_post.py outputs/B/raw-r2/seed2.png outputs/B/facade.png               # B
node fixture/capture.mjs R A B C && python3 gen/compose.py    # shots/
```
`run_all.sh` chains this. `palette.json` (16 colours: 13 from cerea-vice `palette.ts`, 3 lab-derived tints, marked) is the one palette all arms are locked to by `gen/palette.py` (CIELAB nearest, quantized at 2× then reduced with a rare-colour-biased 2×2 vote, then islands < 12 px removed; thin mouldings survive).

**C pipeline in one line:** A's sheet ×2 + palette in the prompt → Astra drives GPT Image → `facade_c_post.py` re-composites A's 24 openings (frames + glass/door), restores A's repeat-edge pilaster (12 px each side), snaps to palette. Astra authored the prompt-side work only; the post script is Claude's.

Artifacts: `outputs/{A,B,C}/facade.png` are the pack-loadable sheets, `outputs/layout.json` is A's opening layout. `outputs/*/raw*` are provenance (raw model output), not pack content.

## Side-by-side

Same wall (3 repeats = 48 m × 24 m), same cerea-vice light/camera settings (75° FOV, Hemisphere 2.3 + sun 2, haze fog, pixel ratio 1), eye height 1.25 m:

- `shots/compare-inspect.png`: front-on orthographic, three adjacent repeats (inspection distance)
- `shots/compare-approach.png`: T-junction, façade dead ahead at 34 m (normal driving distance)
- `shots/compare-across.png`: from the opposite kerb at ~12 m, 45° (close)
- each `compare-*.png` shows five panels: R (cerea-vice reference tile), A, C, B2 (local edit) and B (local text-only)
- `shots/compare-approach-retro.png`: the 34 m view at 960×540 without AA (cerea-vice's Retro 540p mode, approximated)
- `shots/reference-cerea-vice-windshield.png`: an existing cerea-vice windshield screenshot (copied, unmodified) for the reference aesthetic. My attempt to capture fresh views through `capture-views.mjs` timed out in the save/load step, so I did not use it.

Palette/seam (from the scripts): all three sheets 100 % on-palette; repeat-edge step A 0.0, C 0.0, **B 5.9 (vs 4.2 interior)**. C kept all 24 of A's openings in place before re-compositing (mean glass overlap 0.92, none below 0.8).

Claude's critique rounds (≤3 allowed):
- **A:** r0 head ornaments clipped by the storey bands → shortened windows. Fixed.
- **C r1:** layout kept, rich result, but ashlar joints on all four upper storeys: busy, darkens the façade away from the palette's cream, and not Gründerzeit. → r2 prompt: smooth stucco upper walls, rustication ground storey only, narrow edge pilaster. Better. Post-process bug found on the way: my first 3×3 mode filter erased the joints and mottled the wall; replaced by 2× quantize + 2×2 vote + island removal.
- **B r1:** FLUX draws a freestanding building (mansard roof, white margins, 3 axes): unusable as a repeat. → r2 asked for a cropped continuous tileable section: full-bleed now, but see weaknesses.

## Observations

| | Strengths | Weaknesses |
| --- | --- | --- |
| A | Exact layout, exact palette, perfect seam, readable at every distance, $0, deterministic, parameterised (this layout JSON is what C consumes). Closest in feel to cerea-vice's flat tile | Ornament is hand-authored and thin: pediments are 3-colour polygons, no relief. Reads clean but generic next to C at close range |
| B | Zero layout input and a one-minute run; surprising ornament ideas (carved portals, ironwork) | No repeat awareness: seam is a cross-fade with **ghost windows** at every 16 m, a balcony runs across the shopfronts, a pavement strip is baked into the bottom, colours drift off-palette so quantization blotches the shop zone. Without A's layout it cannot be aimed at a slot. 4-step distilled 4B model; NB3 not tested |
| B2 | Same layout-preserving edit as C, entirely local, free and fast; free to iterate with seeds; bold lintels and pediments; recipe = one workflow JSON + one script | Wall drifts pale off the palette, rougher edges and rustication, one prompt round only so untuned; ComfyUI + 12 GB models + crash workaround; klein 4B is weaker than GPT Image on detail discipline |
| C | Keeps A's layout (24/24 openings) with real moulding character: carved portal with keystone, pilastered shopfronts, modillion cornice, bracketed sills. The model obeyed the palette closely (ΔE ≈ 1–3 per colour). 2 rounds, 75–80 s each, subscription | Needs scripting around it: scale (1254² square at first call, 1024×1536 once the input was 2:3), edge repair, openings re-composite, speckle clean-up. Residual plaster flecks. Its detail is only visible closer than ~20 m (see below) |

**Caveat on B (added after review; B2 below is the follow-up):** B was a deliberately weak local arm: text-to-image only, a 4-step distilled 4B model, and a blend-based seam fix. Local tooling can do better: reference-image editing with FLUX.2 klein (A's layout as input), masked inpainting, and circular-padded latent/VAE tiling for real seamless output instead of a cross-fade. B's result says "text-only FLUX + cross-fade fails", not "local fails". B2 (added at the owner's request) is the fair local competitor to C.

**B2 results (local edit, ComfyUI):**
- It works: layout kept (24/24 openings in place before re-compositing), richer pediments than C, ~7–21 s a run, unlimited seeds at $0.
- **Colour drift:** the wall comes out pale. `wall` covers 37 % of A and 31 % of C but only 2.8 % of B2, which uses `wall_light` for 36 % (palette-locking snaps it there). Rustication and moulding edges are ragged and flecked more than C's.
- **The seamless-tiling nodes did not help in edit mode.** Raw wrap-seam steps (edge/interior, lower is better): plain 1.16 / 0.62 (seeds 0/1), circular VAE 1.40 / 0.87, VAE + latent roll 1.57 / **7.16**. The reference (A, whose edges are a pilaster) already carries the seam; the roll node moves the latent but not klein's reference latent, so in edit mode it fights the layout. Tiling nodes matter for text-to-image only. Final B2 also uses A's edge strip like C, so its seam is 0.0 by construction.
- Setup cost was real: ComfyUI clone + venv, 12.4 GB of single-file weights, one reviewed custom node (Universal Seamless Tiles, commit c10836d, read in full before install), and a native crash on default settings.

**Does it pay off at driving distance?** At 34 m (`approach`) A and C are nearly indistinguishable; C's extra detail shows as slightly richer edges. At ~12 m (`across`) C is clearly richer (portal, moulded surrounds, cornice). In the 540p retro mode both lose most ornament. Both A and C look *less* like cerea-vice's current look than R does, in a good way for a "Berlin" bar: R has shutters, its identity is Italian.

## Cost

| Arm | Spend ($) | Wall time | Iterations | Imports cleanly? |
| --- | --- | --- | --- | --- |
| A | 0 | minutes (part of the ~19 min total) | 2 | yes (PNG, 100 % on palette) |
| B | 0 (one-off ~15 GB weights download, 3.6 min, plus the torch stack; 8 FLUX runs, 12–17 s each) | downloads ran in parallel with A/C; the first plan (FLUX.1-schnell) hit a gated repo, switched to ungated FLUX.2 klein | 2 rounds × 4 seeds | yes, but ghosts |
| C | 0 (Pro subscription: ~16–17 k Codex tokens/round; 2 rounds 81 s + 73 s) | 2.5 min of model time, plus post-process debugging | 2 | yes |
| B2 | 0 (12.4 GB one-off download in 4 min, ~1 GB ComfyUI deps; 6 runs) | ~10 min incl. install, node review and the crash | 1 round × 6 runs | yes |
| fixture + palette tooling | 0 | within the total | | |

**Total wall clock: ≈ 31 min** (session clock 11:21 → 11:52, ≈ 19 min for A/B/C and ≈ 12 min for B2, includes the whole fixture, quantizer and the HF gating detour; it ran with parallel background jobs, so it is well under the 1H + 0.5H estimate). Model run times are from logs; per-arm splits are not tracked separately.

## License

> FLUX.2 [klein] 4B: Apache-2.0 (Hugging Face model card, `black-forest-labs/FLUX.2-klein-4B`, accessed 2026-12-15). Not used for the shipped pick unless B wins.

GPT Image output through Codex on a ChatGPT subscription: **unresolved**, I did not look up current OpenAI commercial-use terms for generated assets; check before adopting C. A is the owner's own work. Commercial use: A clear, B clear (open weights, Apache-2.0), C unresolved.

## Addendum: NB3 and klein 9B (added after the verdict, same day)

Why: the first pass substituted weaker models when a token was missing. With `HF_TOKEN` and a paid-tier `GOOGLE_API_KEY` configured, I ran both.

| | Result |
| --- | --- |
| **NB3 edit** (3 runs, ~17–21 s each) | Best colour fidelity of the edit arms: the wall stays the palette's warm cream (35.7 % `wall`, vs 37 % for A), flat and restrained, 24/24 openings in place, no repair needed beyond the shared post-process. Ornament is **subtler than C's**: mouldings, brackets and a rusticated ground storey, but fewer bold surrounds. The three runs are near-identical, so it is stable. |
| **NB3 text-only** (2 runs) | Same failure as FLUX text-only: a single freestanding building with a margin, not a repeat sheet. Good-looking, unusable as a tile without A's layout. |
| **klein 9B edit** (3 seeds) | **Worse than 4B on colour**: the wall comes out ochre or blotched despite the prompt giving the cream hex (seed 0 blotchy, seeds 1–2 ochre). Layout kept (24/24). Not prompt-tuned beyond one round, so not a verdict on the model. |

Measured palette share of the `wall` colour: A 37 %, C 31 %, **NB3 35.7 %**, B2 (4B) 2.8 % (pale), **B3 (9B) 10 % with 41 % `ochre`** (wrong wall colour). NB3's cost: **5 calls, 6,023 input + 8,400 image-output + 13,362 thinking tokens** (`outputs/NB3/usage-log.jsonl`). The dollar figure is not logged by the API; at the issue-#1 estimate of ≈ $0.05 per 2K image that is **≈ $0.25**, which is an estimate, check the Google billing page.

Reading: for "edit A's layout, stay on the palette, stay restrained", **NB3 ≈ C ≈ A in look at driving distance**, with C the richest and NB3 the safest colour match. Local 4B/9B klein are free and fast but need colour handling that the hosted models do for free. This supports the existing verdict (A baseline, edit recipe kept): none of the added arms is a clear step up over C at close range or over A at 34 m.

## Local models, ComfyUI recipe (B2)

```bash
git clone https://github.com/comfyanonymous/ComfyUI ~/comfy-lab/ComfyUI   # d165b10; venv with torch + requirements.txt
# models (ungated): flux-2-klein-4b-fp8.safetensors -> models/diffusion_models  (black-forest-labs/FLUX.2-klein-4b-fp8)
#                   qwen_3_4b.safetensors            -> models/text_encoders    (Comfy-Org/z_image_turbo split_files)
#                   flux2-vae.safetensors            -> models/vae              (Comfy-Org/flux2-dev split_files)
# optional node: ComfyUI-Universal-Seamless-Tiles @ c10836d (not needed in edit mode)
python main.py --listen 127.0.0.1 --port 8188 --disable-dynamic-vram
python3 gen/facade_b2_comfy.py outputs/B2/raw/plain-seed1.png --seed 1      # add --vae-tile / --roll-tile to test the node
python3 gen/facade_c_post.py outputs/B2/raw/plain-seed1.png outputs/B2/facade.png
```

## Provisional recommendation (Claude's, not the verdict)

**Keep the edit recipe, ship A as the default baseline for now.** Reasoning: the reference-edit idea works with both C (hosted) and B2 (local); C is cleaner and more palette-faithful, B2 is free, fast and unlimited but needs another tuning round and a pale-wall fix (a palette-aware prompt, or colour-matching before quantizing). The payoff of either only shows within ~20 m and costs a dozen lines of fragile post-processing; A already gives 90 % of the look at 34 m for $0 and is the layout source C needs. B (as run) is a drop for a repeat sheet. The owner's side-by-side decides: if the `across` shot in `compare-across.png` reads as meaningfully better than A, ship C and keep `facade_a.py` + `run_c.sh` + `facade_c_post.py` as the recipe (skill packaging per plan.md). If not, drop C. P0 can reuse C's PNG only if C ships.

## Verdict

**keep** — decided by the owner on 2026-12-15 on Claude's provisional recommendation (owner's words: "do as recommended").

- **Adopted now:** arm A as the baseline façade sheet (`outputs/A/facade.png`, `gen/facade_a.py`, `outputs/layout.json`, `palette.json`).
- **Kept, not adopted:** the reference-edit recipe, in two forms: C (Codex/Astra + GPT Image, `run_c.sh`, `prompts/C-edit-r2.md`, `gen/facade_c_post.py`) and B2 (local klein edit via ComfyUI, `gen/facade_b2_comfy.py`, `comfy/b2-api-workflow.json`). Revisit when a district probe (P0) needs more close-range character; B2 first needs a palette-aware prompt or colour matching for its pale wall.
- **Dropped:** B (text-only generation as a repeat sheet) and the tiling nodes for edit mode.
- **NB3 / klein 9B** were added later the same day, after tokens were configured; see the addendum. They did not change the verdict.
- Not a `ship`, so no Claude Code skill was packaged.

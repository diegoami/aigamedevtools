# P4 — City ambience

- **Tool question (one sentence):** Can procedural synthesis match the sense of place of generated ambience loops?
- **Game slot:** looping ambience beds for the city (street traffic, U-Bahn station, distant horns, pavement crowd), played under the driving sound already in cerea-vice's `Sound.ts`. Pack data: OGG loops.
- **Date:** 2026-12-16
- **Verdict:** **ship Stable Audio** (owner, 2026-12-16: "stable audio is enough"; the owner wants the local, free **Stable Audio Open**, which is gated and not yet tested). Interim assets: `assets/ambience/` (hosted Stable Audio 3 Small SFX).

**Listening page (play, pick, copy your picks):** https://claude.ai/artifact/BvLVzBKv9J3une5S19GFCY (private to the owner; MP3 copies of `outputs/`, optional blind mode). Claude cannot hear audio: everything below the "Measured" heading is objective checking, not a quality judgement.

## Arms

| Arm | Tool | Access | Settings |
| --- | --- | --- | --- |
| A | Claude-written synth (`gen/synth_a.py`: numpy/scipy; circular-FFT noise beds, loop-safe modulation, wrapping events: car passes with Doppler and pan, U-Bahn approach/squeal/hiss/beeps/departure, horn pairs, formant-shaped babble and clinks, reverb) | this session | 24 s stereo, seeds fixed, -23 dBFS RMS |
| B1 | **ElevenLabs Sound Effects v2** on fal.ai (`fal-ai/elevenlabs/sound-effects/v2`) | fal.ai API | 22 s, `loop: true`, prompt influence 0.5, mp3 44.1 kHz 192k; $0.002 per second |
| B2 | **Stable Audio 3 Small SFX** on fal.ai (`fal-ai/stable-audio-3/small/sfx/base/text-to-audio`) | fal.ai API | 24 s, 50 steps, **guidance 1.5** (at 7 and 3 the output was hard-clipped), wav; $0.0283 per clip |

Same prompt for B1 and B2 per scene (`scenes.json`). Not run: Stable Audio **Open** (open weights, local, free) is gated on Hugging Face and needs a one-click licence acceptance on the owner's account; Mirelo SFX (about $0.015 per second); ACE-Step (music-oriented).

## Recipe

```bash
cd probes/P4-city-ambience
~/comfy-lab/geo-venv/bin/python gen/synth_a.py                      # A -> raw/A-*.wav, outputs/A/*.ogg
FAL_AI_KEY=... python3 gen/fal_audio.py B1 B2                        # B -> raw/B*-*.{mp3,wav}, outputs/B*/*.ogg
~/comfy-lab/geo-venv/bin/python gen/normalize.py                     # loudness match to -23 dBFS RMS + lookahead limiter; crossfade-loop clips that fail the seam check
~/comfy-lab/geo-venv/bin/python gen/analyze.py                       # outputs/metrics.json, spectrograms.png
```
Raw generator outputs are in `raw/` (about 35 MB, git-ignored, regenerable). Pack-loadable artifacts: `outputs/{A,B1,B2}/<scene>.ogg` (Vorbis q5, 20-24 s, 44.1 kHz stereo, about 0.2-0.3 MB each).

## Measured

- **Loudness:** all 12 clips at -23 dBFS RMS (B2 crowd -26.9: a few very loud transients are limited); peaks below 0 dBFS.
- **Loops:** no audible-click signature in any clip (click ratio 0.7-1.5, 1 = clean). Raw B2 clips fade out or end abruptly, so they got a 2 s equal-power crossfade (22 s loops); B1 ubahn also (20 s). A is seamless by construction.
- **Defect found in B2:** at the usual guidance (7) Stable Audio 3 Small SFX returns hard-clipped audio (10-12 % of samples at full scale, RMS about -2 dBFS); at guidance 3 still 4 % clipped; at 1.5 clean but quiet. Lower guidance may follow the prompt less closely.
- **Structure (spectrograms, `spectrograms.png`):** A has readable events (car passes, the U-Bahn arrival-squeal-hiss-beeps-departure sequence, horns, clinks) on a clean bed; B1 looks like dense natural texture and its U-Bahn clip has a clear brake squeal; B2 is mostly broadband noise with little event structure and one loud transient in the crowd clip.

## Cost

| Arm | Spend ($) | Time | Iterations | Imports cleanly? |
| --- | --- | --- | --- | --- |
| A | 0 | seconds to render | 1 | yes (OGG) |
| B1 | ≈ 0.18 (4 × 22 s × $0.002, list price) | about 11 s per clip | 1 | yes |
| B2 | ≈ 0.28 (4 clips, 4 re-run at guidance 1.5, 2 guidance tests; $0.0283 each, list price) | about 11 s per clip | 2 | yes, after normalising and looping |

Total fal spend ≈ $0.46 at list prices (fal does not return a dollar figure in the response; check the billing page). License: not assessed (commercial use out of scope for the lab).

## Provisional recommendation (Claude's, not the verdict)

Nothing about sound quality can be claimed without listening. On objective grounds: **A** is free, deterministic, fully controllable (every event's time, pan and level is a parameter) and loops perfectly, but only as real as the synthesis; **B1** is cheap, fast, loops natively and its spectrograms look like real recordings; **B2** needed a fix for clipping and for looping and shows the least event structure. A hybrid is plausible: B1 beds plus A's controllable events (horns, U-Bahn sequence) layered by the game. Decide by ear, then I will record ship/keep/drop.

## Verdict

**ship (Stable Audio)** — owner, 2026-12-16, after listening: "stable audio is enough". The synth (A) and ElevenLabs (B1) are not adopted. Adopted recipe: Stable Audio generation per scene prompt, guidance low enough not to clip, loudness match, crossfaded loops. Open item: the owner picked the **local Stable Audio Open** (free, open weights) over the hosted Stable Audio 3 Small SFX; it needs a licence acceptance on the owner's Hugging Face account (`stabilityai/stable-audio-open-1.0` and `-small`, both returned 403 on 2026-12-16), then a local test. Until then `assets/ambience/` holds the hosted clips. Not packaged as a skill yet (waiting for the local recipe).

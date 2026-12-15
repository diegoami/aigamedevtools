# Plan — the lab serves the cerea-vice reboot

**Customer:** [cerea-vice](https://github.com/diegoami/cerea-vice) — being
rescoped (Dec 2026): **"learn Berlin by driving it"** — ETS2-style abstracted
LoD maps (OSM-inspired, relative positions kept, accuracy pretense dropped),
one detailed city first, navigation-learning core intact (signs, landmarks,
compass, no GPS). Same stack: Three.js + TypeScript + Vite, code-built
flat-shaded world, palette colors, zero runtime fetches.

## The lesson that reshaped this plan (Dec 2026)

The first plan (per-tool demos: NB3 parallax scene, image-to-3D bake-off,
gates, metrics, benchmark freeze protocol) was overengineering: tools without
a target. The review process added process to compensate for the missing
purpose. This plan inverts it: **a demo exists only when cerea-vice has a
need for its output.** One need, one afternoon-ish, one artifact that could
ship into the game.

## What the rebooted game actually needs (LoD-Berlin)

| Need | Current state | Tool question |
| --- | --- | --- |
| **District identity** (Mitte ≠ Kreuzberg ≠ Prenzlauer Berg) | flat-shaded boxes, one palette | procedural district generators (LLM code) vs AI meshes vs district texture sheets? |
| **Landmarks** (Fernsehturm, Brandenburg Gate, Siegessäule, …) | none | image-to-3D bake-off on 5–8 hero landmarks, decimated to low-poly — ideal workload: few objects, hero quality |
| Map LoD abstraction (ring/radial/district from OSM) | real-place OSM pipeline | core engineering (LLM-assisted), lives in cerea-vice, not a lab probe |
| Surface richness | zero textures | palette-constrained tileable façade sheets per district style |
| Missions/audio | templated requests; no audio | LLM mission/request variety (committed data); open-weight ambience |
| Passenger animation | People.ts (simple) | lowest priority |

Berlin reference anchors for everything visual: Fernsehturm (north star),
Ringbahn/Stadtring (circles), Spree (river), radial arteries, district
style guide = the district-identity probe's target.

## Probe format (replaces gates/metrics/benchmark protocol)

1. Name the **slot** in the game (what ships, where).
2. Build the smallest artifact that fills it, in the game's style
   (palette, flat-shading, no runtime fetches).
3. Judge: does it look right next to the existing world (side-by-side
   screenshot), does it import, what did it cost?
4. Verdict in the probe folder: **ship / keep / drop** — and the artifact
   either lands in cerea-vice or the probe dies.

Style references are the existing game itself: palette.ts colors,
builders.ts boxes, VISION.md wording. No benchmark sets, no scoring rubrics,
no cross-demo freeze rules. If a probe can't state its game slot in one
sentence, it doesn't start.

## What got parked (not deleted)

- D01 NB3 field-station scene (parallax/depth/relight): parked with its
  scaffold — first-person low-poly 3D doesn't consume painterly raster
  scenes. NB3 returns only as the texture-sheet probe (P2) if wanted.
- Image-to-3D bake-off (D02): contingent — revives only if P1's verdict
  says AI meshes beat procedural generators for façades.
- D01b provider comparison, benchmark sets, review-prompt machinery: parked
  with the issue #1 thread for the record.

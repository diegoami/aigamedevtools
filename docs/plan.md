# Plan — the lab serves cerea-vice

**Customer:** [cerea-vice](../link) — geography-first driving game, Three.js +
TypeScript + Vite, first-person, low-poly flat-shaded world built entirely by
code (`builders.ts`: boxes + palette Lambert materials), canvas-generated
signs, **zero runtime asset fetches** (everything committed), C64/Amiga
aesthetic per `VISION.md`.

## The lesson that reshaped this plan (Dec 2026)

The first plan (per-tool demos: NB3 parallax scene, image-to-3D bake-off,
gates, metrics, benchmark freeze protocol) was overengineering: tools without
a target. The review process added process to compensate for the missing
purpose. This plan inverts it: **a demo exists only when cerea-vice has a
need for its output.** One need, one afternoon-ish, one artifact that could
ship into the game.

## What cerea-vice actually needs (from its own docs + code)

| Need | Current state | Tool question |
| --- | --- | --- |
| Façade variety | flat-shaded boxes, palette-only | better procedural generators (LLM code) vs low-poly AI meshes (image-to-3D)? |
| Surface richness | zero textures | palette-constrained tileable façade/road texture sheets (image gen)? |
| Taxi request variety | templated | LLM-generated structured requests, committed as data (generation-time AI, runtime-clean)? |
| Audio | none? | engine loop / town ambience from open audio tools, committed |
| Passenger animation | People.ts (simple) | procedural bob vs mocap (Mixamo/Kimodo) — lowest priority |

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

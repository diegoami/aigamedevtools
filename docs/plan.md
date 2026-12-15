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
| **District identity** (Mitte ≠ Kreuzberg ≠ Prenzlauer Berg) | flat-shaded boxes, one palette | procedural district generators (LLM code) vs AI meshes vs district texture sheets? |
| **Landmarks** (Fernsehturm, Brandenburg Gate, Siegessäule, …) | none | image-to-3D bake-off on 5–8 hero landmarks, decimated to low-poly — ideal workload: few objects, hero quality |
| Map LoD abstraction (ring/radial/district from OSM) | real-place OSM pipeline (prior art) | core engineering for the game project, not a lab probe |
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
- Image-to-3D bake-off (D02): contingent — revives only if P1's verdict
  says AI meshes beat procedural generators for façades.
- D01b provider comparison, benchmark sets, review-prompt machinery: parked
  with the issue #1 thread for the record.

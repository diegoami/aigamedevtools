# Frozen benchmark set

These are the shared inputs every demo consumes. **Freeze once, never
regenerate per demo** — the bake-offs are only comparable if inputs stay
identical. Approved images land in `inputs/`; the exact prompts live in
`prompts/`.

| Slot | Asset | First needed by | Status |
| --- | --- | --- | --- |
| ENV-1 | Alpine survey field station, layered composition | D01 | prompt frozen, image pending |
| CHR-1 | Field surveyor, asymmetric outfit, carries instrument | D01 | prompt frozen, image pending |
| PROP-1 | CHR-1's surveying instrument, isolated image | D02 (frozen by D01) | prompt frozen, image pending |
| PROP-2 | Organic prop | D02 (optional 3rd slot) | TBD — freeze when needed |
| TEX-1 | Tileable PBR material | D03 texture pass | TBD — freeze when needed |
| SPR-1 | Sprite character, 4 directions | D08 pixel art | TBD — freeze when needed |

## Rules

1. A prompt file is frozen when its image is approved. Fixes = regenerate
   from master, not edit chains (long chains soften quality).
2. Concept images: single subject, neutral diffuse light, **no baked
   shadows, mid-grey background**, full body visible, pose survives rotation
   (no three-quarter head turns, no limbs toward camera).
3. CHR-1's outfit is deliberately **asymmetric** so mirrored views are
   detectable (review requirement, issue #1).
4. Derivations (views, layers, maps, PROP-1 export) always reference their
   approved master; each derivation names the master in its prompt file.
5. Rejected generations are kept in the demo's `outputs/` with the reason —
   they are evidence, not garbage.

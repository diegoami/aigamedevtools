# ENV-1 — Alpine survey field station

- **Slot:** ENV-1 · **First needed by:** D01 · **Status:** prompt frozen, image pending
- **Mode:** 1 scene, generated at 2K, `thinking_level: high` (layered composition)

## Master prompt

> An alpine survey field station on a mountain ridge at golden hour,
> stylized painterly illustration. The composition reads as three clear
> depth layers: foreground — a rocky ledge with survey markers, a coiled
> cable and loose stones; midground — a wooden station hut with a tall
> antenna, weather instruments and a small solar panel on the ridgeline;
> background — two successive blue mountain ranges and a glacier under a
> clean sky with light cloud. Single consistent light source from the left,
> soft warm key with cool ambient fill. No text, no people, no watermark.

## Why it is built this way

- Three explicit depth bands so the layer split (3–6 full-canvas layers,
  per Google's documented behavior) has unambiguous content per band.
- Single left light source makes the normal-map relighting mode visually
  demonstrable (moving the light clearly changes shading).
- No people (CHR-1 is a separate slot), no text (decoding/cutout noise).

## Derivations (all reference this approved master)

| Derivation | Prompt intent | Output |
| --- | --- | --- |
| Layer split | "split this exact scene into background / midground / foreground full-canvas layers, background fully opaque, foreground layers with clean transparent alpha, silhouettes preserved" | `env-layers/bg|mid|fg.png` |
| Depth | "monocular metric depth map of this exact scene, Google's documented depth encoding" | `env-depth.png` |
| Normals | "surface normal map of this exact scene, tangent-space" | `env-normals.png` |

## Approval checks (before freezing)

- [ ] All three depth bands clearly separated, no subject straddling bands
- [ ] Light from the left, no baked strong shadows crossing layer boundaries
- [ ] Reads correctly at game camera distance (small window)

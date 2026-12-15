# PROP-1 — Brass surveying theodolite (isolated)

- **Slot:** PROP-1 · **First needed by:** D02 (frozen by D01) · **Status:** prompt frozen, image pending
- **Derived from:** approved [CHR-1 master](CHR-1-field-surveyor.md)
- **Mode:** 1 image, 2K, plain call (no layers/maps needed)

## Prompt

> The brass surveying theodolite instrument carried by this character,
> shown alone as a clean product shot: the complete instrument (scope,
> calibrated dials, adjustment knobs, short pole mount) centered and large
> in frame, three-quarter view showing two sides, plain mid-grey seamless
> background, neutral diffuse lighting, no cast shadows, crisp edges, no
> text, no watermark.

## Role in the lab

This image is the **frozen common baseline**: D02 runs exactly this image
through all five image-to-3D models (TRELLIS.2, Rodin 2.5, Tripo H3.1,
Hunyuan3D 3.x, Meshy 7.1). Per review (issue #1): freeze this single image,
score multiview separately only where a model supports it.

## Why a theodolite

- Hard-surface with thin elements (tripod pole, scope tube, knobs) —
  exposes generator weaknesses (review: "stresses geometry detail")
- Calibrated dials give texture-detail comparisons something to bite on
- Lives naturally in the ENV-1/CHR-1 world — one coherent field-station
  identity across demos

## Approval checks (before freezing)

- [ ] Same instrument as the approved CHR-1 master (dials/knobs consistent)
- [ ] Two sides visible, nothing important hidden
- [ ] Clean silhouette, mid-grey background, no shadows
- [ ] Survives the rotation test mentally (no occluded-but-important detail)

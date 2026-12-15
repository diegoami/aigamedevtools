# CHR-1 — Field surveyor (character master)

- **Slot:** CHR-1 · **First needed by:** D01 · **Status:** prompt frozen, image pending
- **Mode:** 1 character master, 2K, `thinking_level: high`

## Master prompt

> Full-body character concept of a field surveyor, standing straight in a
> neutral A-pose, facing front, entire body visible head to boots, centered
> on a plain mid-grey seamless background. Neutral diffuse studio lighting,
> no cast shadows on the ground or background. Stylized painterly
> illustration. Asymmetric outfit, deliberately: a long khaki survey coat
> with the left tail cut short, a single brown leather pauldron on the
> RIGHT shoulder only, a red knit glove on the left hand and a bare right
> hand holding a brass surveying theodolite on a short pole, one rolled
> trouser leg, mismatched boots, a flat compass clipped on the left chest
> only. Head straight, eyes forward. No text, no watermark.

## Why it is built this way

- **Asymmetry everywhere** (single pauldron, one glove, one coat tail, one
  compass, one rolled leg): mirrored or flipped generated views are
  instantly detectable — review requirement (issue #1, turnaround gate
  "no mirrored details").
- A-pose, front-facing, no three-quarter head turn, no limbs toward camera
  → pose survives rotation for image-to-3D use.
- Mid-grey background (not white) — cutout/segmentation safety.
- The theodolite is this character's link to **PROP-1**.

## Derivations (all reference this approved master)

| Derivation | Prompt intent | Output |
| --- | --- | --- |
| Views ×4 | "the SAME character, unchanged outfit and equipment, seen from the LEFT side (character's left), from the BACK, from the RIGHT side (character's right), and from a 30° three-quarter front" — one view per call, from master, assembled into a sheet locally | `chr-views/left|back|right|threequarter.png` |
| PROP-1 export | see [PROP-1-theodolite.md](PROP-1-theodolite.md) | `prop1-theodolite.png` |

## Approval checks (before freezing)

- [ ] Full body visible, A-pose, front-facing, head straight
- [ ] All asymmetric markers present and on the stated sides
- [ ] Instrument clearly readable (it becomes PROP-1)
- [ ] Mid-grey background, no cast shadows

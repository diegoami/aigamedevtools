# P7 — Street life

- **Tool question (one sentence):** Can generated assets (shop signs, pedestrians, cars) make one block feel inhabited at windshield distance while staying pack-loadable and palette-locked?
- **Game slot:** per-district pack data: a sign PNG per shopfront fascia (+ a sign list), pedestrian sprites or people parameters, and car parameters (type + paint + position). Generators stay in the engine/fixture.
- **Date:** 2026-12-15
- **Verdict:** **ship** the NB3 shop-sign sheet (owner, 2026-12-16); the rest is kept/superseded (people → P10, vehicles → P9).

Why this probe exists: after P2 the owner found façade texture richness underwhelming ("the interesting things are signs, cars, landmarks, people"). P2's block (A façade, three repeats, shop fascias left blank on purpose) is the base here.

## Arms

| Part | A (Claude-built) | B (generated) |
| --- | --- | --- |
| Shop signs (9, one per fascia of the P2 block) | PIL drawing from `gen/signs.json` (text, colours, icon, font), fonts = the game's bundled VT323 + DejaVu Sans Bold; `gen/signs_a.py` | **NB3** (`gemini-nano-banana-3`, Gemini API, 2K 1:1): one call for a 3×3 sheet on magenta, cut by script and palette-locked (`gen/process_b.py`, `prompts/B-signs.txt`) |
| Pedestrians (8 on the sidewalk) | Port of cerea-vice `People.ts` standing figure (boxes + faceted head), parameters in `outputs/A/street.json` | **NB3** (one call, 3:4 2K): 6-person sprite sheet on magenta, cut, alpha-eroded, locked to the game's People.ts colours, drawn as yaw-only billboards (`prompts/B-people.txt`) |
| Cars (6 parked, 2 moving) | Parametric low-poly generator (4 types: hatch, sedan, van, taxi; 7 paints), parameters in `outputs/A/street.json` | **none**: AI-mesh vehicles belong to the wider image-to-3D follow-up (C4), which the plan revives only if P1 says AI meshes win |

Fixture: P2's disposable Three.js page extended (`fixture/index.html`), same light/camera settings as cerea-vice, same block; three renders: P2 façade only, +A, +B (B = NB3 signs + NB3 people + A's cars). No Astra arm: a second raster author on the same sheets would duplicate NB3 here.

## Recipe

```bash
cd probes/P7-street-life && (cd fixture && npm i)
python3 gen/signs_a.py                                       # A signs -> outputs/A/signs
export GOOGLE_API_KEY=...                                    # paid-tier project (NB3 has no free API tier)
python3 gen/nb3.py prompts/B-signs.txt  outputs/B/raw/signs-0.png  1:1 2K
python3 gen/nb3.py prompts/B-people.txt outputs/B/raw/people-0.png 3:4 2K
(cd gen && python3 process_b.py signs-0.png people-0.png)    # cut, resize, palette-lock -> outputs/B/signs, outputs/B/people
CHROME=<chrome-headless-shell> node fixture/capture.mjs base A B && python3 gen/compose.py
```
Pack-loadable artifacts: `outputs/{A,B}/signs/sign-*.png` (512×128), `outputs/B/people/person-*.png` + `people.json`, `outputs/A/street.json`. `outputs/B/raw/` is provenance.

## Side-by-side

`shots/compare-drive.png` (driving along the block, façade on the left: the key one), `compare-across.png` (from the opposite kerb, ~12 m), `compare-approach.png` (34 m), `compare-drive-retro.png` (540p, no AA). Each shows P2 baseline / A / B on the same poses.

Measured:
- **Palette:** every sign and sprite is 100 % on its palette (signs: the 16 P2 colours + 5 lab-chosen accents; people: the 12 People.ts colours).
- **Sign text (B):** NB3 spelled all nine correct, umlauts included (BÄCKEREI, SPÄTI, DÖNER, CAFÉ) — checked by eye on the raw sheet and by OCR (tesseract `eng`, 9/9 on base letters; it drops diacritics, so 3 words fail a strict compare for that reason only). Note: it ignored the 4:1 board ratio and drew ≈ 3.26:1, so the 512×128 PNGs are stretched ~20 % wide.
- **Segmentation:** both sheets split cleanly on the first try (9/9 signs, 6/6 people), no retries.

## Observations

- **Any street life does most of the work.** The baseline is a beautiful wall on an empty road; +A or +B already reads as a place. Signs are the strongest single addition: they give each shopfront an identity and the view a human scale.
- **B signs beat A signs on character** (real icons: bottle, kebab spit, newspaper, book, bread loaf; varied boards) for ~$0.05 and 18 s, versus my fixed-layout templates. A is fully controllable (text, colours from JSON) and costs nothing; B needs the OCR/eye spelling check and a per-board aspect fix.
- **B people read as people** (faces, bags, scarves, hoods, different builds) — far more life than A's toy figures — but they are billboards and painterly-pixel in style against a blocky world; fine at windshield range, visibly flat at an oblique close pass. A's figures match the world's style but look like props. Sprite density (≈ 90 px/m) is higher than the façade (32 px/m).
- **Cars are the weakest part in both** (and have no B arm): parametric boxes with wheels read as cars at distance but as toys up close. This is where image-to-3D (P1/C4) or a hand-built set would matter most; a side-view NB3 sprite wrapped on the body is an untested option.
- Sprites and signs both survive the 540p retro render; mouldings from P2 do not.

## Cost

| Arm | Spend ($) | Time | Iterations | Imports cleanly? |
| --- | --- | --- | --- | --- |
| A | 0 | script only | 2 (stripe overlapped text) | yes |
| B | **≈ $0.10** estimated: 2 NB3 calls (405 in + 3,360 image-out + 4,369 thinking tokens; 18 s and 15 s). The API logs tokens, not dollars; estimate uses issue-#1's ≈ $0.05 / 2K image. Check Google billing | 2 calls, 0 retries | 1 | yes |

Session wall-clock was not tracked reliably (the machine clock jumped between turns); model run times above are from logs.

## License

Not assessed (owner: commercial use is out of scope for the lab). Fonts: VT323 is OFL (`cerea-vice/public/fonts/OFL.txt`); DejaVu is free.

## Provisional recommendation (Claude's, not the verdict)

- **ship** the NB3 sign-sheet recipe (prompt + cutter + palette lock + spell check): cheapest and biggest character win.
- **keep** pedestrians: B sprites give life now; decide the style question (billboard sprites vs low-poly figures) when the game's look is chosen.
- **cars: open.** A's parametric set is a placeholder; revisit after P1 tells us whether image-to-3D can do vehicles.

## Verdict

**ship (signs) / keep (rest)** — owner, 2026-12-16. Adopted: the NB3 shop-sign sheet recipe (prompt + cutter + palette lock + spelling check; 9 of 9 signs spelled correctly). Everything else in P7 is superseded or kept as reference: pedestrians were later redone as 3D in P10 (verdict keep), and the box cars were replaced by P9's vehicles (verdict ship). Shipped files: `assets/signs/`; recipe packaged as the skill `skills/shop-sign-sheet/`.

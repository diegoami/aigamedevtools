---
name: shop-sign-sheet
description: Generate a set of palette-locked shop fascia sign PNGs (e.g. Berlin shops, with umlauts) from one Nano Banana 3 call - a 3x3 sheet on magenta that is cut, resized to 512x128 and snapped to a palette by script, with a spelling check. Use when the user wants shop signs or similar flat label textures for the lab's low-poly style.
---

# Shop-sign sheet (lab probe P7, verdict ship for signs)

Result: nine signs from one call (about $0.05, estimated), all spelled correctly in the probe (BÄCKEREI, APOTHEKE, SPÄTI, DÖNER, BLUMEN, FRISEUR, CAFÉ, BUCHHANDLUNG, KIOSK); see `assets/signs/` in the lab repo.

## Needs
- `GOOGLE_API_KEY` (paid-tier Gemini API project; model `gemini-nano-banana-3`), exported from `~/.config/ai-keys.env`.
- Python with `numpy pillow`; `tesseract` (optional, for the spelling check). Run from this skill's folder.

## Steps
1. Edit the texts in `sign-sheet-prompt.txt` (nine words, 3 rows × 3 columns; keep "exactly like this" and the magenta background).
2. `python3 gen/nb3.py sign-sheet-prompt.txt outputs/B/raw/signs-0.png 1:1 2K`
3. Cut, resize to 512×128 and lock to the palette (`palette.json`, key `signs`):
   `python3 -c "import sys; sys.path.insert(0,'gen'); import process_b as p; p.signs(p.ROOT/'outputs/B/raw/signs-0.png', p.ROOT/'outputs/B/signs')"`
4. Check spelling: look at the raw sheet (OCR with `tesseract --psm 7` drops diacritics, so compare base letters only and eyeball umlauts).

## Gotchas
- NB3 ignores the requested 4:1 board ratio (drew about 3.26:1); the cutter stretches to 4:1. If the game's boards differ, change the target size in `process_b.signs`.
- Segmentation assumes exactly 3×3 well-separated signs on magenta; it asserts otherwise.
- The sheet cutter crops 4 px inside each board to avoid magenta fringe.
- Not tested: more than nine signs per call, other languages.

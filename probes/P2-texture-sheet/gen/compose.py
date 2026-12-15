#!/usr/bin/env python3
"""Stack the per-arm fixture shots into labelled 2x2 comparison images: shots/compare-<view>.png.
Usage: python3 gen/compose.py [arm ...]   (default R A B C, skipping missing ones)"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
LABEL = {"R": "R  cerea-vice current tile (reference)", "A": "A  Claude procedural", "B": "B  FLUX.2 klein text-only (local)", "B2": "B2  klein 4B edit of A (local, ComfyUI)", "B3": "B3  klein 9B edit of A (local, ComfyUI)", "NB3": "NB3  Nano Banana 3 edit of A (Gemini API)", "B-nb3": "B  NB3", "C": "C  Astra + GPT Image"}
arms = sys.argv[1:] or ["R", "A", "B", "C"]
try: font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
except OSError: font = ImageFont.load_default()
for view in ("inspect", "approach", "across", "approach-retro"):
    panels = [(a, ROOT / "shots" / f"{a}-{view}.png") for a in arms if (ROOT / "shots" / f"{a}-{view}.png").exists()]
    if not panels: continue
    first = Image.open(panels[0][1]); pw = 960; ph = round(first.height * pw / first.width)
    cols = 2; rows = (len(panels) + 1) // 2
    sheet = Image.new("RGB", (cols * pw, rows * (ph + 30)), (24, 24, 24)); d = ImageDraw.Draw(sheet)
    for i, (a, p) in enumerate(panels):
        x, y = (i % cols) * pw, (i // cols) * (ph + 30)
        d.text((x + 10, y + 4), LABEL.get(a, a), fill=(240, 240, 240), font=font)
        im = Image.open(p).convert("RGB").resize((pw, ph), Image.LANCZOS if "retro" not in view else Image.NEAREST)
        sheet.paste(im, (x, y + 30))
    sheet.save(ROOT / "shots" / f"compare-{view}.png"); print("wrote", f"compare-{view}.png", len(panels), "panels")

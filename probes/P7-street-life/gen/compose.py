#!/usr/bin/env python3
"""Stack the per-arm fixture shots into labelled 2x2 comparison images: shots/compare-<view>.png.
Usage: python3 gen/compose.py [arm ...]   (default R A B C, skipping missing ones)"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
LABEL = {"base": "P2 façade only (baseline)", "A": "A  Claude-built signs, cars, people", "B": "B  NB3 signs + NB3 people sprites (cars as A)"}
arms = sys.argv[1:] or ["base", "A", "B"]
try: font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
except OSError: font = ImageFont.load_default()
for view in ("approach", "drive", "across", "drive-retro"):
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

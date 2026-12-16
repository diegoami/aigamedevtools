#!/usr/bin/env python3
"""Comparison sheets: shots/compare-lineup.png (A | B per vehicle, 3/4 view) and shots/compare-street-<view>.png (A over B)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)
ids = [('taxi', 'Berlin taxi'), ('trabant', 'Trabant 601'), ('van', 'Delivery van'), ('bus_dd', 'BVG double-decker'), ('bus_artic', 'BVG articulated')]
pw, ph = 640, 360; t = Image.new('RGB', (pw * 2, (ph + 30) * len(ids)), (24, 24, 24)); d = ImageDraw.Draw(t)
for i, (v, n) in enumerate(ids):
    for j, arm in enumerate('AB'):
        x, y = j * pw, i * (ph + 30); d.text((x + 10, y + 4), f"{n}  |  {'A  Claude parametric' if arm == 'A' else 'B  NB3 ref -> TRELLIS.2'}", fill=(240, 240, 240), font=font)
        t.paste(Image.open(ROOT / 'shots' / f'{v}-{arm}-hero.png').resize((pw, ph), Image.LANCZOS), (x, y + 30))
t.save(ROOT / 'shots' / 'compare-lineup.png')
for view in ('drive', 'across'):
    pw, ph = 960, 540; t = Image.new('RGB', (pw, (ph + 30) * 2), (24, 24, 24)); d = ImageDraw.Draw(t)
    for j, arm in enumerate('AB'):
        y = j * (ph + 30); d.text((10, y + 4), 'A  Claude parametric vehicles' if arm == 'A' else 'B  NB3 reference -> TRELLIS.2 vehicles', fill=(240, 240, 240), font=font)
        t.paste(Image.open(ROOT / 'shots' / f'street-{arm}-{view}.png').resize((pw, ph), Image.LANCZOS), (0, y + 30))
    t.save(ROOT / 'shots' / f'compare-street-{view}.png')
print('ok')

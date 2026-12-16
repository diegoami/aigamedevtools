#!/usr/bin/env python3
"""Comparison sheets: shots/compare-lineup.png (A | B | F per vehicle) and shots/compare-street-<view>.png (A, B, F stacked).
A = P8 parametric builders, B = P8 NB3 ref -> TRELLIS.2, F = P9 NB3 three-view sheet -> fal.ai Hyper3D Low Poly."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
LAB = {'A': 'A  P8 parametric', 'B': 'B  P8 TRELLIS.2', 'F': 'F  P9 fal Hyper3D Low Poly'}
ids = [('taxi', 'Berlin taxi'), ('trabant', 'Trabant 601'), ('van', 'Delivery van'), ('bus_dd', 'BVG double-decker'), ('bus_artic', 'BVG articulated')]
pw, ph = 480, 270; t = Image.new('RGB', (pw * 3, (ph + 28) * len(ids)), (24, 24, 24)); d = ImageDraw.Draw(t)
for i, (v, n) in enumerate(ids):
    for j, arm in enumerate('ABF'):
        x, y = j * pw, i * (ph + 28); d.text((x + 8, y + 3), f"{n} | {LAB[arm]}", fill=(240, 240, 240), font=font)
        t.paste(Image.open(ROOT / 'shots' / f'{v}-{arm}-hero.png').resize((pw, ph), Image.LANCZOS), (x, y + 28))
t.save(ROOT / 'shots' / 'compare-lineup.png')
for view in ('drive', 'across'):
    pw, ph = 960, 540; t = Image.new('RGB', (pw, (ph + 28) * 3), (24, 24, 24)); d = ImageDraw.Draw(t)
    for j, arm in enumerate('ABF'):
        y = j * (ph + 28); d.text((8, y + 3), LAB[arm], fill=(240, 240, 240), font=font)
        t.paste(Image.open(ROOT / 'shots' / f'street-{arm}-{view}.png').resize((pw, ph), Image.LANCZOS), (0, y + 28))
    t.save(ROOT / 'shots' / f'compare-street-{view}.png')
print('ok')

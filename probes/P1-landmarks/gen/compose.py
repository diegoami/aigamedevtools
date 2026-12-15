#!/usr/bin/env python3
"""Per-view comparison sheets: shots/compare-<view>.png (rows = landmarks, columns = A | B)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
lm = [('fernsehturm', 'Fernsehturm (368 m)'), ('brandenburger_tor', 'Brandenburg Gate (26 m)'), ('siegessaeule', 'Siegessäule (67 m)')]
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)
for view in ('hero', 'street'):
    pw, ph = 640, 360; t = Image.new('RGB', (pw * 2, (ph + 30) * 3), (24, 24, 24)); d = ImageDraw.Draw(t)
    for i, (l, n) in enumerate(lm):
        for j, arm in enumerate(('A', 'B')):
            x, y = j * pw, i * (ph + 30); d.text((x + 10, y + 4), f"{n}  |  {'A  Claude parametric' if arm == 'A' else 'B  NB3 ref -> TRELLIS.2'}", fill=(240, 240, 240), font=font)
            t.paste(Image.open(ROOT / 'shots' / f'{l}-{arm}-{view}.png').resize((pw, ph), Image.LANCZOS), (x, y + 30))
    t.save(ROOT / 'shots' / f'compare-{view}.png')
print('ok')

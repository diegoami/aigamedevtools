#!/usr/bin/env python3
"""Comparison sheets: shots/compare-{drive,up}-noon.png (all arms) and shots/hours-{A,B,F}.png (morning / noon / late, drive over up)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent; font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
LAB = {'none': 'No clouds (the game today: gradient sky only)', 'A': 'A  Claude parametric low-poly clouds', 'B': 'B  NB3 cloud sprites, palette-locked billboards', 'F': 'F  fal Hyper3D Low Poly cloud meshes', 'P': 'P  NB3 painted sky panorama on a dome'}
def sheet(view, hour, sets, out, cols=2):
    pw, ph = 960, 540; rows = (len(sets) + cols - 1) // cols; t = Image.new('RGB', (pw * cols, (ph + 28) * rows), (24, 24, 24)); d = ImageDraw.Draw(t)
    for j, s in enumerate(sets):
        x, y = (j % cols) * pw, (j // cols) * (ph + 28); d.text((x + 8, y + 3), LAB[s] + f'  [{hour}]', fill=(240, 240, 240), font=font); t.paste(Image.open(ROOT / 'shots' / f'{s}-{hour}-{view}.png').resize((pw, ph), Image.LANCZOS), (x, y + 28))
    t.save(out)
for view in ('drive', 'up'): sheet(view, 'noon', ['none', 'A', 'B', 'F', 'P'], ROOT / 'shots' / f'compare-{view}-noon.png')
for s in ('A', 'B', 'F'):
    pw, ph = 640, 360; t = Image.new('RGB', (pw * 3, (ph + 28) * 2), (24, 24, 24)); d = ImageDraw.Draw(t)
    for r, view in enumerate(('drive', 'up')):
        for c, h in enumerate(('morning', 'noon', 'late')):
            x, y = c * pw, r * (ph + 28); d.text((x + 8, y + 3), f'{s} · {h} · {view}', fill=(240, 240, 240), font=font); t.paste(Image.open(ROOT / 'shots' / f'{s}-{h}-{view}.png').resize((pw, ph), Image.LANCZOS), (x, y + 28))
    t.save(ROOT / 'shots' / f'hours-{s}.png')
print('ok')

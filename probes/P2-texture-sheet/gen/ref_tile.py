#!/usr/bin/env python3
"""Port of cerea-vice's paintedFacade(variant=1) canvas tile (src/world/Scenery.ts, read-only) to PIL.
128x128 px = 4 m wide x 3.2 m tall, repeated. Used only as the 'R' reference arm in the fixture, not a lab arm."""
from PIL import Image, ImageDraw
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
wall, plinth, frame, glass, slat, mullion = "#dcc8a6", "#a08b72", "#e8dac1", "#2f3d47", "#2b2a28", "#c7b99b"
shutter = "#6f513f"   # shutters[1], walnut
im = Image.new("RGB", (128, 128), wall); d = ImageDraw.Draw(im)
d.rectangle([0, 120, 127, 127], fill=plinth); d.rectangle([0, 1, 127, 3], fill=plinth)
for x in (20, 82):
    d.rectangle([x - 3, 22, x + 31, 85], fill=frame)
    d.rectangle([x, 25, x + 28, 80], fill=glass)
    for sx in (x - 13, x + 29):
        d.rectangle([sx, 23, sx + 11, 83], fill=shutter)
        for y in range(28, 80, 6): d.line([sx, y, sx + 12, y], fill=slat)
    d.rectangle([x + 13, 25, x + 14, 80], fill=mullion); d.rectangle([x, 50, x + 28, 51], fill=mullion)
(ROOT / "outputs" / "R").mkdir(parents=True, exist_ok=True)
im.save(ROOT / "outputs" / "R" / "ref-tile.png")

#!/usr/bin/env python3
"""P7 arm A — shop signs drawn by Claude with PIL: 512x128 PNGs (the P2 fascia boards are 94x24 px = 2.94 x 0.75 m, ~4:1),
parameters in gen/signs.json (that JSON is the pack data), fonts = the game's bundled VT323 + DejaVu Sans Bold (stand-in for the game's canvas 'bold Arial').
Output: outputs/A/signs/sign-<i>.png palette-locked to the 'signs' palette."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from pal2 import lock, adherence, ROOT
W, H = 512, 128
params = json.loads((Path(__file__).parent / "signs.json").read_text())
fonts = {"sans": "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "vt323": str(Path(__file__).parent / "VT323-Regular.ttf")}

def icon(d, kind, x, y, h, c):
    if kind == "cross":
        d.rectangle([x + h * .36, y, x + h * .64, y + h], fill=c); d.rectangle([x, y + h * .36, x + h, y + h * .64], fill=c)
    elif kind == "bun":
        d.ellipse([x, y + h * .2, x + h, y + h * .95], fill=c); d.rectangle([x + h * .2, y + h * .42, x + h * .8, y + h * .5], fill="#a26754")
    elif kind == "flower":
        for dx, dy in ((.5, .15), (.15, .45), (.85, .45), (.3, .8), (.7, .8)):
            d.ellipse([x + h * dx - h * .2, y + h * dy - h * .2, x + h * dx + h * .2, y + h * dy + h * .2], fill=c)
        d.ellipse([x + h * .38, y + h * .38, x + h * .62, y + h * .62], fill="#e3b94f")
    elif kind == "cup":
        d.rectangle([x + h * .1, y + h * .3, x + h * .7, y + h * .85], fill=c); d.rectangle([x + h * .7, y + h * .42, x + h * .92, y + h * .6], outline=c, width=5)
        d.rectangle([x, y + h * .88, x + h * .8, y + h * .96], fill=c)
    elif kind == "comb":
        d.rectangle([x, y + h * .35, x + h, y + h * .6], fill=c)
        for i in range(7): d.rectangle([x + i * h * .15, y + h * .6, x + i * h * .15 + 5, y + h * .95], fill=c)

def draw(p):
    im = Image.new("RGB", (W, H), p["bg"]); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W - 1, H - 1], outline=p["accent"], width=6)
    d.rectangle([14, 14, W - 15, H - 15], outline=p["fg"] if p["fg"] != p["bg"] else p["accent"], width=2)
    x0 = 30
    if p["icon"] not in ("stripe",):
        icon(d, p["icon"], 30, 26, 76, p["accent"]); x0 = 124
    size = 80
    while size > 20:
        f = ImageFont.truetype(fonts[p["font"]], size if p["font"] == "sans" else int(size * 1.5)); box = d.textbbox((0, 0), p["text"], font=f)
        if box[2] - box[0] <= W - x0 - 30 and box[3] - box[1] <= 84: break
        size -= 2
    cx = x0 + (W - x0 - 30 - (box[2] - box[0])) / 2
    d.text((cx - box[0], (H - (box[3] - box[1])) / 2 - box[1] - 2), p["text"], font=f, fill=p["fg"])
    return im

out = ROOT / "outputs" / "A" / "signs"; out.mkdir(parents=True, exist_ok=True)
for i, p in enumerate(params):
    lock(draw(p), "signs", (W, H)).save(out / f"sign-{i}.png")
print("wrote", len(params), "signs; on-palette %:", min(adherence(out / f"sign-{i}.png", "signs") for i in range(len(params))))

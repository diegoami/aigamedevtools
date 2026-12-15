#!/usr/bin/env python3
"""P2 arm A — Claude procedural baseline.

Draws one Gründerzeit façade sheet (16 m x 24 m at 32 px/m, repeats in x) with hard-edged
rectangles/polygons straight in palette colours (no anti-aliasing, like cerea-vice's canvas
fillRect textures). Writes outputs/A/facade.png and outputs/layout.json, the opening layout
that arm C uses as its reference and re-composites after editing.

Usage: python3 gen/facade_a.py
"""
import json
from pathlib import Path
from PIL import Image, ImageDraw
from palette import col, quantize, adherence, seam_error, SIZE, ROOT

W, H = SIZE
PPM = 32
AXES = [64, 192, 320, 448]                 # four window axes, 4 m pitch
GROUND = H
EG_TOP = 614                               # 4.8 m ground storey
FLOORS = [490, 365, 240, 115]              # tops of 1.OG .. 4.OG (3.9 m storeys)
CORNICE = (77, 115)                        # 1.2 m cornice zone above 4.OG
openings = []                              # reference layout for arm C


def rect(d, x0, y0, x1, y1, c):
    d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=col(c))


def wrap_rect(d, x0, y0, x1, y1, c):
    """Rect that may cross the repeat edge: draw the wrapped copies so the sheet tiles seamlessly."""
    for dx in (-W, 0, W):
        rect(d, x0 + dx, y0, x1 + dx, y1, c)


def window(d, cx, top, bottom, kind, floor, balcony=False):
    """One window unit centred on cx. kind picks the head ornament."""
    w = 48
    x0, x1 = cx - w // 2, cx + w // 2
    # surround (frame colour) then glass
    rect(d, x0 - 5, top - 5, x1 + 5, bottom, "frame")
    rect(d, x0, top, x1, bottom, "glass")
    rect(d, x0 + 3, top + 3, x0 + 17, top + 9, "glass_light")           # sky reflection
    rect(d, cx - 1, top, cx + 1, bottom, "mullion")                     # centre mullion
    rect(d, x0, top + (bottom - top) // 3, x1, top + (bottom - top) // 3 + 2, "mullion")  # transom
    openings.append({"type": "window", "floor": floor, "x0": x0 - 5, "y0": top - 5, "x1": x1 + 5, "y1": bottom,
                     "glass": [x0, top, x1, bottom]})
    # head ornament
    hx0, hx1 = x0 - 9, x1 + 9
    if kind == "triangle":
        d.polygon([(hx0 - 2, top - 5), (hx1 + 2, top - 5), (cx, top - 21)], fill=col("wall_light"))
        d.polygon([(hx0 + 5, top - 7), (hx1 - 5, top - 7), (cx, top - 17)], fill=col("wall_shade"))
        rect(d, hx0 - 2, top - 9, hx1 + 2, top - 5, "wall_light")
    elif kind == "segment":
        d.pieslice([hx0 - 2, top - 30, hx1 + 2, top + 14], 180, 360, fill=col("wall_light"))
        d.pieslice([hx0 + 5, top - 22, hx1 - 5, top + 8], 180, 360, fill=col("wall_shade"))
        rect(d, hx0 - 2, top - 8, hx1 + 2, top - 4, "wall_light")
    else:  # flat lintel with keystone
        rect(d, hx0, top - 13, hx1, top - 5, "wall_light")
        rect(d, hx0, top - 6, hx1, top - 5, "wall_shade")
        if kind == "keystone":
            rect(d, cx - 5, top - 17, cx + 5, top - 5, "frame")
    # sill + brackets
    if not balcony:
        rect(d, x0 - 9, bottom, x1 + 9, bottom + 5, "wall_light")
        rect(d, x0 - 9, bottom + 5, x1 + 9, bottom + 7, "wall_shade")
        for bx in (x0 - 4, x1 - 2):
            rect(d, bx, bottom + 7, bx + 6, bottom + 17, "wall_light")
            rect(d, bx + 4, bottom + 7, bx + 6, bottom + 17, "wall_shade")


def build():
    img = Image.new("RGB", (W, H), col("wall"))
    d = ImageDraw.Draw(img)

    # --- attic zone with ochre frieze and small attic windows ---
    rect(d, 0, 0, W, CORNICE[0], "ochre")
    rect(d, 0, 0, W, 7, "wall_light")                  # parapet cap
    rect(d, 0, 7, W, 10, "wall_shade")
    for cx in AXES:
        rect(d, cx - 17, 28, cx + 17, 54, "frame")
        rect(d, cx - 14, 31, cx + 14, 51, "glass")
        rect(d, cx - 14, 31, cx - 6, 36, "glass_light")
        rect(d, cx - 1, 31, cx + 1, 51, "mullion")
        openings.append({"type": "attic", "floor": 5, "x0": cx - 17, "y0": 28, "x1": cx + 17, "y1": 54,
                         "glass": [cx - 14, 31, cx + 14, 51]})
    # --- cornice with dentils ---
    rect(d, 0, CORNICE[0], W, CORNICE[0] + 5, "wall_light")
    rect(d, 0, CORNICE[0] + 5, W, CORNICE[0] + 9, "wall_shade")
    for x in range(0, W, 8):
        rect(d, x + 1, CORNICE[0] + 9, x + 6, CORNICE[0] + 17, "wall_light")
        rect(d, x + 1, CORNICE[0] + 17, x + 6, CORNICE[0] + 19, "wall_shade")
    rect(d, 0, CORNICE[0] + 21, W, CORNICE[1] - 3, "grey")
    rect(d, 0, CORNICE[1] - 3, W, CORNICE[1], "wall_shade")

    # --- storey bands (Gurtgesims) and upper windows ---
    kinds = ["triangle", "segment", "keystone", "plain"]
    tops = [EG_TOP] + FLOORS
    for i, (yb, yt) in enumerate(zip(tops[:-1], tops[1:])):
        floor = i + 1
        rect(d, 0, yb - 5, W, yb, "wall_light")        # band sits on the storey line
        rect(d, 0, yb, W, yb + 3, "wall_shade")
        if floor == 1:                                 # piano nobile: ochre field above the band
            rect(d, 0, yt + 6, W, yb - 5, "wall")
        balcony_floor = floor == 2
        for ai, cx in enumerate(AXES):
            on_balcony = balcony_floor and ai in (1, 2)
            height = 70 if floor == 1 else 60
            bottom = yb - (8 if on_balcony else 28)
            top = bottom - (height + (22 if on_balcony else 0))
            window(d, cx, top, bottom, kinds[floor - 1], floor, balcony=on_balcony)
        if balcony_floor:                              # joint balcony across axes 2-3
            bx0, bx1 = AXES[1] - 36, AXES[2] + 36
            slab = yb - 8
            rect(d, bx0 - 6, slab, bx1 + 6, slab + 6, "wall_light")
            rect(d, bx0 - 6, slab + 6, bx1 + 6, slab + 9, "wall_shade")
            rect(d, bx0 - 6, slab - 26, bx1 + 6, slab - 24, "iron")      # top rail
            for bx in range(bx0 - 4, bx1 + 6, 6):
                rect(d, bx, slab - 24, bx + 2, slab, "iron")
            for bx in (bx0, (bx0 + bx1) // 2 - 3, bx1 - 6):
                rect(d, bx, slab + 9, bx + 6, slab + 26, "wall_light")   # consoles
                rect(d, bx + 4, slab + 9, bx + 6, slab + 26, "wall_shade")
    # --- Lisenen (pilaster strips) straddling the repeat edge: drawn wrapped so the seam is invisible ---
    for yb, yt in zip(tops[:-1], tops[1:]):
        wrap_rect(d, -9, yt + 3, 9, yb - 5, "wall_light")
        wrap_rect(d, 9, yt + 3, 11, yb - 5, "wall_shade")

    # --- rusticated ground storey ---
    rect(d, 0, EG_TOP, W, GROUND, "stone")
    for row, y in enumerate(range(EG_TOP, GROUND, 19)):
        rect(d, 0, y, W, y + 2, "stone_dark")
        off = 0 if row % 2 == 0 else 32
        for x in range(off, W + 64, 64):
            wrap_rect(d, x - 1, y + 2, x + 1, y + 19, "stone_dark")
    rect(d, 0, GROUND - 14, W, GROUND, "stone_dark")      # plinth
    rect(d, 0, GROUND - 14, W, GROUND - 12, "stone")
    # shopfronts at axes 1,3,4; portal at axis 2
    for ai, cx in enumerate(AXES):
        if ai == 1:
            x0, x1 = cx - 29, cx + 29
            rect(d, x0 - 7, EG_TOP + 14, x1 + 7, GROUND - 14, "wall_light")        # stone surround
            rect(d, x0 - 7, EG_TOP + 14, x1 + 7, EG_TOP + 17, "wall_shade")
            rect(d, x0, EG_TOP + 24, x1, GROUND - 14, "door")
            for px in range(x0 + 6, x1 - 6, 14):
                rect(d, px, EG_TOP + 32, px + 8, GROUND - 40, "sign")              # door panels
            rect(d, x0, EG_TOP + 24, x1, EG_TOP + 38, "glass")                      # transom light
            rect(d, cx - 1, EG_TOP + 24, cx + 1, EG_TOP + 38, "mullion")
            rect(d, x1 - 10, GROUND - 60, x1 - 6, GROUND - 54, "brass")
            openings.append({"type": "door", "floor": 0, "x0": x0 - 7, "y0": EG_TOP + 14, "x1": x1 + 7, "y1": GROUND - 14,
                             "glass": [x0, EG_TOP + 24, x1, GROUND - 14]})
        else:
            x0, x1 = cx - 42, cx + 42
            rect(d, x0 - 5, EG_TOP + 12, x1 + 5, GROUND - 14, "wall_light")        # stone/stucco frame
            rect(d, x0, EG_TOP + 40, x1, GROUND - 24, "glass")                      # shop glass
            rect(d, x0, EG_TOP + 40, x0 + 26, EG_TOP + 46, "glass_light")
            rect(d, x0, GROUND - 24, x1, GROUND - 14, "sign")                       # stall riser
            rect(d, x0 - 5, EG_TOP + 14, x1 + 5, EG_TOP + 38, "sign")               # fascia band, left blank for the game's sign generator
            rect(d, x0 - 5, EG_TOP + 14, x1 + 5, EG_TOP + 17, "brass")
            rect(d, x0 - 5, EG_TOP + 36, x1 + 5, EG_TOP + 38, "brass")
            rect(d, cx - 1, EG_TOP + 40, cx + 1, GROUND - 24, "mullion")
            openings.append({"type": "shopfront", "floor": 0, "x0": x0 - 5, "y0": EG_TOP + 12, "x1": x1 + 5, "y1": GROUND - 14,
                             "glass": [x0, EG_TOP + 40, x1, GROUND - 24], "fascia": [x0 - 5, EG_TOP + 14, x1 + 5, EG_TOP + 38]})
    return img


if __name__ == "__main__":
    out = ROOT / "outputs" / "A"
    out.mkdir(parents=True, exist_ok=True)
    img, _ = quantize(build())          # no-op for exact colours; keeps the same pipeline as arms B/C
    img.save(out / "facade.png")
    (ROOT / "outputs" / "layout.json").write_text(json.dumps({"sheet": [W, H], "px_per_m": PPM, "openings": openings}, indent=1) + "\n")
    print(json.dumps({"palette": adherence(out / "facade.png"), "seam": seam_error(out / "facade.png")}, indent=1))

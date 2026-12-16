#!/usr/bin/env python3
"""P7 arm B post-process: NB3 raw sheets (magenta key) -> per-asset palette-locked PNGs.
  signs-0.png  (3x3 grid)  -> outputs/B/signs/sign-<i>.png   512x128, 'signs' palette
  people-0.png (3x2 grid)  -> outputs/B/people/person-<i>.png RGBA, 'people' palette, 160 px tall + people.json
Segmentation = projection gaps of the non-magenta mask; no scipy."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from pal2 import lock, adherence, ROOT

def bg_mask(im):
    a = np.asarray(im.convert("RGB")).astype(int)
    return ((a[..., 0] + a[..., 2]) / 2 - a[..., 1]) > 90          # magenta-tinted = background

def bands(profile, min_gap=12, min_len=20):
    on = profile > 0; out = []; start = None; gap = 0
    for i, v in enumerate(on):
        if v:
            if start is None: start = i
            gap = 0; last = i
        elif start is not None:
            gap += 1
            if gap >= min_gap: out.append((start, last + 1)); start = None
    if start is not None: out.append((start, last + 1))
    return [b for b in out if b[1] - b[0] >= min_len]

def grid(fg, rows, cols):
    rb = bands(fg.sum(1)); assert len(rb) == rows, f"expected {rows} row bands, got {len(rb)}"
    cells = []
    for r0, r1 in rb:
        cb = bands(fg[r0:r1].sum(0)); assert len(cb) == cols, f"expected {cols} col bands, got {len(cb)}"
        for c0, c1 in cb:
            sub = fg[r0:r1, c0:c1]; ys, xs = np.where(sub)
            cells.append((c0 + xs.min(), r0 + ys.min(), c0 + xs.max() + 1, r0 + ys.max() + 1))
    return cells

def signs(src, out):
    im = Image.open(src).convert("RGB"); fg = ~bg_mask(im); out.mkdir(parents=True, exist_ok=True)
    for i, (x0, y0, x1, y1) in enumerate(grid(fg, 3, 3)):
        crop = im.crop((x0 + 4, y0 + 4, x1 - 4, y1 - 4))        # inside the board edge: no magenta fringe
        lock(crop, "signs", (512, 128)).save(out / f"sign-{i}.png")
        print(f"sign {i}: source {x1-x0}x{y1-y0} aspect {(x1-x0)/(y1-y0):.2f}")

def people(src, out, height=160):
    im = Image.open(src).convert("RGB"); fg = ~bg_mask(im); out.mkdir(parents=True, exist_ok=True); meta = []
    for i, (x0, y0, x1, y1) in enumerate(grid(fg, 2, 3)):
        crop = im.crop((x0, y0, x1, y1)); m = Image.fromarray((fg[y0:y1, x0:x1] * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(5))
        w = round((x1 - x0) * height / (y1 - y0))
        sprite = lock(crop, "people", (w, height), alpha=np.asarray(m) > 127)
        sprite.save(out / f"person-{i}.png"); meta.append({"file": f"person-{i}.png", "w": w, "h": height})
    (out / "people.json").write_text(json.dumps(meta, indent=1)); print("people:", meta)

if __name__ == "__main__":
    raw = ROOT / "outputs" / "B" / "raw"
    signs(raw / sys.argv[1], ROOT / "outputs" / "B" / "signs"); people(raw / sys.argv[2], ROOT / "outputs" / "B" / "people")

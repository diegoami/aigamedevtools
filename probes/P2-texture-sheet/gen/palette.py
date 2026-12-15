"""Shared palette helpers: load palette.json, quantize an image to it (CIELAB nearest), report adherence."""
import json
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PAL = json.loads((ROOT / "palette.json").read_text())
IDS = [c["id"] for c in PAL["colours"]]
RGB = np.array([[int(c["hex"][i:i + 2], 16) for i in (1, 3, 5)] for c in PAL["colours"]], dtype=np.uint8)
SIZE = (PAL["sheet"]["width_px"], PAL["sheet"]["height_px"])

def col(name):
    return tuple(int(v) for v in RGB[IDS.index(name)])

def _lab(rgb):
    a = np.asarray(rgb, dtype=np.float64) / 255.0
    a = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    m = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = a @ m.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 216 / 24389, np.cbrt(xyz), (24389 / 27 * xyz + 16) / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)

_PAL_LAB = _lab(RGB)

def quantize(img):
    """Nearest palette colour per pixel in CIELAB. Returns (image, index map)."""
    arr = np.asarray(img.convert("RGB"))
    lab = _lab(arr.reshape(-1, 3))
    d = ((lab[:, None, :] - _PAL_LAB[None, :, :]) ** 2).sum(-1)
    idx = d.argmin(1)
    return Image.fromarray(RGB[idx].reshape(arr.shape)), idx.reshape(arr.shape[:2])

def adherence(path):
    """Share of pixels exactly on a palette colour, and the usage per colour."""
    arr = np.asarray(Image.open(path).convert("RGB")).reshape(-1, 3)
    hit = (arr[:, None, :] == RGB[None, :, :]).all(-1)
    exact = hit.any(1).mean()
    usage = {IDS[i]: round(float(hit[:, i].mean()) * 100, 2) for i in range(len(IDS))}
    return {"on_palette_pct": round(float(exact) * 100, 3), "distinct_colours": int(len({tuple(p) for p in arr[::7]})), "usage_pct": usage}

def seam_error(path):
    """Mean absolute RGB step between the last and first columns vs. the mean step between adjacent interior columns."""
    a = np.asarray(Image.open(path).convert("RGB")).astype(float)
    edge = np.abs(a[:, -1] - a[:, 0]).mean()
    interior = np.abs(a[:, 1:] - a[:, :-1]).mean()
    return {"edge_step": round(float(edge), 2), "interior_step": round(float(interior), 2)}

def to_sheet(img):
    """Any-size image -> palette-locked sheet. Quantize at 2x sheet resolution, then reduce each 2x2 block to one palette
    colour by majority, ties going to the globally rarer colour so 1-2 px mouldings and joints survive. No blending, no mode filter."""
    hi = img.convert("RGB").resize((SIZE[0] * 2, SIZE[1] * 2), Image.BOX if img.width >= SIZE[0] * 2 else Image.LANCZOS)
    _, idx = quantize(hi)
    freq = np.bincount(idx.ravel(), minlength=len(IDS)) / idx.size
    blocks = np.stack([idx[0::2, 0::2], idx[0::2, 1::2], idx[1::2, 0::2], idx[1::2, 1::2]], -1)   # h/2, w/2, 4
    score = np.zeros(blocks.shape[:2] + (len(IDS),))
    for k in range(4):
        np.add.at(score, (*np.indices(blocks.shape[:2]), blocks[..., k]), 1.0)
    score = score - freq[None, None, :] * 0.5          # tie-break toward rarer colours (freq < 1, so counts still dominate)
    score[np.stack([blocks == c for c in range(len(IDS))], -1).any(2) == False] = -9
    out = score.argmax(-1)
    return Image.fromarray(RGB[out]), out   # callers may despeckle(out) afterwards

def despeckle(idx, min_area=12):
    """Reassign 4-connected single-colour islands smaller than min_area to their most common neighbouring colour.
    Area-based, so long thin mouldings and joints survive while plaster speckle goes. Pure python flood fill (no scipy)."""
    from collections import Counter, deque
    h, w = idx.shape
    out = idx.copy(); seen = np.zeros((h, w), bool)
    for y0 in range(h):
        for x0 in range(w):
            if seen[y0, x0]: continue
            c = idx[y0, x0]; comp = [(y0, x0)]; seen[y0, x0] = True; q = deque(comp); nb = Counter()
            while q:
                y, x = q.popleft()
                for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                    if 0 <= yy < h and 0 <= xx < w:
                        if idx[yy, xx] == c:
                            if not seen[yy, xx]: seen[yy, xx] = True; comp.append((yy, xx)); q.append((yy, xx))
                        else: nb[idx[yy, xx]] += 1
            if len(comp) < min_area and nb:
                r = nb.most_common(1)[0][0]
                for y, x in comp: out[y, x] = r
    return out

"""Palette lock for P7 assets: CIELAB-nearest, quantize at 2x then reduce with a rare-colour-biased 2x2 vote (same recipe as P2),
optional chroma/alpha handling so sprites keep a clean cut-out. Reads P7 palette.json by name."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent
_PAL = json.loads((ROOT / "palette.json").read_text())

def colours(name):
    return np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in _PAL[name]], dtype=np.uint8)

def lab(rgb):
    a = np.asarray(rgb, dtype=np.float64) / 255.0
    a = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    m = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = a @ m.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 216 / 24389, np.cbrt(xyz), (24389 / 27 * xyz + 16) / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)

def lock(img, name, size, alpha=None):
    """img (RGB) -> palette-locked RGB(A) at `size`. alpha: optional bool mask (True = opaque) at img resolution."""
    pal = colours(name); plab = lab(pal)
    W, H = size
    hi = img.convert("RGB").resize((W * 2, H * 2), Image.LANCZOS)
    arr = np.asarray(hi); d = ((lab(arr.reshape(-1, 3))[:, None, :] - plab[None]) ** 2).sum(-1)
    idx = d.argmin(1).reshape(H * 2, W * 2)
    freq = np.bincount(idx.ravel(), minlength=len(pal)) / idx.size
    blocks = np.stack([idx[0::2, 0::2], idx[0::2, 1::2], idx[1::2, 0::2], idx[1::2, 1::2]], -1)
    score = np.zeros(blocks.shape[:2] + (len(pal),))
    for k in range(4): np.add.at(score, (*np.indices(blocks.shape[:2]), blocks[..., k]), 1.0)
    score = score - freq[None, None] * 0.5
    score[np.stack([blocks == c for c in range(len(pal))], -1).any(2) == False] = -9
    rgb = pal[score.argmax(-1)]
    if alpha is None:
        return Image.fromarray(rgb)
    a = np.asarray(Image.fromarray((alpha * 255).astype(np.uint8)).resize((W, H), Image.BOX)) > 127
    return Image.fromarray(np.dstack([rgb, (a * 255).astype(np.uint8)]), "RGBA")

def adherence(path, name):
    arr = np.asarray(Image.open(path).convert("RGBA")).reshape(-1, 4)
    arr = arr[arr[:, 3] > 0][:, :3]
    pal = colours(name)
    return round(float((arr[:, None, :] == pal[None]).all(-1).any(1).mean()) * 100, 2)

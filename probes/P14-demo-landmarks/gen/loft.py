#!/usr/bin/env python3
"""P9 silhouette loft: one NB3 three-view sheet (side, top, front) -> clean low-poly vehicle GLB.
 - segment the sheet into three silhouettes (projection bands, no scipy)
 - roof line from the side view, half-width from the top view, taper from the front view, wheels from where the side silhouette touches the ground
 - loft cross-sections along the length, colour every face from the views and snap to the palette, flat-shade
Usage: python3 gen/loft.py <sheet.png> <out.glb> <vehicle id>"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from mesh import Kit, ROOT, _PAL

V = json.loads((ROOT / "vehicles.json").read_text())
CFG = {"taxi": dict(y0=0.20, dx=0.20, mirror=0.30), "trabant": dict(y0=0.20, dx=0.18, mirror=0.25), "van": dict(y0=0.32, dx=0.25, mirror=0.35),
       "bus_dd": dict(y0=0.40, dx=0.25, mirror=0.55), "bus_artic": dict(y0=0.40, dx=0.30, mirror=0.55)}
PAL = np.array(list(_PAL.values()), np.uint8); IDS = list(_PAL.keys())

def lab(rgb):
    a = np.asarray(rgb, float) / 255.0; a = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    xyz = a @ np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]]).T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 216 / 24389, np.cbrt(xyz), (24389 / 27 * xyz + 16) / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
PLAB = lab(PAL)

def bands(profile, min_gap, min_len=30):
    out = []; start = None; gap = 0; last = 0
    for i, v in enumerate(profile > 0):
        if v:
            if start is None: start = i
            gap = 0; last = i
        elif start is not None:
            gap += 1
            if gap >= min_gap: out.append((start, last + 1)); start = None
    if start is not None: out.append((start, last + 1))
    return [b for b in out if b[1] - b[0] >= min_len]

def segment(path):
    im = Image.open(path).convert("RGB"); a = np.asarray(im)
    m = Image.fromarray(((a.min(2) < 243) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(7)).filter(ImageFilter.MaxFilter(7))   # opening removes the thin ground lines
    mask = np.asarray(m) > 127; rb = bands(mask.sum(1), 25)
    assert len(rb) == 2, f"expected 2 row bands, got {rb}"
    cb = bands(mask[rb[0][0]:rb[0][1]].sum(0), 40)
    while len(cb) > 2 and min(cb[i + 1][0] - cb[i][1] for i in range(len(cb) - 1)) < 70:      # a view made of separate parts (a ruin beside a hall): merge parts closer than 70 px
        k = min(range(len(cb) - 1), key=lambda i: cb[i + 1][0] - cb[i][1]); cb = cb[:k] + [(cb[k][0], cb[k + 1][1])] + cb[k + 2:]
    assert len(cb) == 2, f"expected side+front in the top band, got {cb}"
    def crop(r0, r1, c0, c1):
        sub = mask[r0:r1, c0:c1]; ys, xs = np.where(sub); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        return sub[y0:y1, x0:x1], np.asarray(im)[r0:r1, c0:c1][y0:y1, x0:x1]
    side = crop(rb[0][0], rb[0][1], *cb[0]); front = crop(rb[0][0], rb[0][1], *cb[1]); top = crop(rb[1][0], rb[1][1], 0, mask.shape[1])
    return side, top, front

def vote(img, pts):
    """Majority palette index over sample points (u, v in pixels)."""
    H, W = img.shape[:2]; px = np.array([img[int(np.clip(v, 0, H - 1)), int(np.clip(u, 0, W - 1))] for u, v in pts])
    idx = ((lab(px)[:, None, :] - PLAB[None]) ** 2).sum(-1).argmin(1); return int(np.bincount(idx, minlength=len(PAL)).argmax())

def med(a, k):
    p = k // 2; ap = np.pad(a, p, mode="edge"); return np.array([np.median(ap[i:i + k]) for i in range(len(a))])

def build(sheet, vid):
    c = CFG[vid]; L, H, W = V[vid]["length_m"], V[vid]["height_m"], V[vid]["width_m"]; y0 = c["y0"]
    (mS, iS), (mT, iT), (mF, iF) = segment(sheet); hS, wS = mS.shape; hT, wT = mT.shape; hF, wF = mF.shape
    sx, sy = L / wS, H / hS                       # side px -> metres (non-uniform fit to the real length and height)
    tx, tz = L / wT, (W + c["mirror"]) / hT       # top view includes the mirrors; the median below removes them
    n = max(8, int(round(L / c["dx"]))); xs = np.linspace(-L / 2, L / 2, n + 1)
    ytop = []; half = []
    for x in xs:
        u = int(np.clip((x + L / 2) / L * (wS - 1), 0, wS - 1)); col = np.where(mS[:, u])[0]; ytop.append((hS - col.min()) * sy if len(col) else y0 + .3)
        u = int(np.clip((x + L / 2) / L * (wT - 1), 0, wT - 1)); col = np.where(mT[:, u])[0]; half.append((col.max() - col.min()) / 2 * tz if len(col) else .3)
    ytop = np.maximum(med(np.array(ytop), 3), y0 + 0.25); half = np.minimum(med(np.array(half), 5), W / 2)
    # front-view taper: half-width ratio vs height (median over rows removes the mirrors and the wheel bulge)
    fh = np.linspace(0.06, 0.97, 24); fw = []
    for f in fh:
        r = int(np.clip(hF - f * (hF - 1) - 1, 0, hF - 1)); cols = np.where(mF[r])[0]; fw.append((cols.max() - cols.min()) / 2 if len(cols) else 0)
    fw = med(np.array(fw), 5); ratio = np.clip(fw / fw.max(), 0.45, 1.0); ry = lambda y: np.interp(y / H, fh, ratio)
    # wheels: columns where the side silhouette reaches the ground
    low = mS[int(hS * 0.965):].any(0); wb = bands(low.astype(int), 6, 6); wheels = [((a + b) / 2 * sx - L / 2, np.clip((b - a) / 2 * sx, 0.26, 0.55)) for a, b in wb]
    print(vid, "stations", len(xs), "wheels at", [(round(x, 2), round(r, 2)) for x, r in wheels], "H/W fit", round(H, 2), round(W, 2))
    k = Kit(); fr = [0.0, 0.4, 0.75, 1.0]; verts = []; ring_y = []
    for i, x in enumerate(xs):
        top = ytop[i]; ys = [y0 + f * (top - y0) for f in fr]; w = half[i] * np.array([ry(y) / ratio.max() for y in ys]); w[0] = min(w[0] * 0.92, w[0])
        left = [(x, ys[j], -w[j]) for j in range(4)]; right = [(x, ys[j], w[j]) for j in range(4)][::-1]; verts.append(left + right); ring_y.append(ys)
    verts = np.array(verts)                       # (stations, 8, 3): L0..L3, R3..R0
    def colour_side(xm, ym): u = (xm + L / 2) / sx; v = hS - ym / sy; return vote(iS, [(u + du, v + dv) for du in (-4, 0, 4) for dv in (-6, 0, 6)])
    def colour_top(xm, zm): u = (xm + L / 2) / tx; v = hT / 2 + zm / tz; return vote(iT, [(u + du, v + dv) for du in (-4, 0, 4) for dv in (-8, 0, 8)])
    def colour_front(zm, ym): u = wF / 2 + zm / (W * wF / (2 * fw.max() * 2 / 1.0) if False else (W / wF)) ; v = hF - ym / (H / hF); return vote(iF, [(u + du, v + dv) for du in (-6, 0, 6) for dv in (-6, 0, 6)])
    for i in range(n):
        for seg in range(7):                      # edges: L0-L1, L1-L2, L2-L3, L3-R3, R3-R2, R2-R1, R1-R0
            a, b = seg, seg + 1; p = [verts[i, a], verts[i, b], verts[i + 1, b], verts[i + 1, a]]
            cen = np.mean(p, 0); axis = np.array([cen[0], (y0 + ytop[i]) / 2, 0.0]); xm, ym, zm = cen
            col = colour_top(xm, zm) if seg == 3 else colour_side(xm, ym)
            f = [[0, 1, 2], [0, 2, 3]]; tri = np.array(p)[f]; nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
            for t, nv in zip(f, nrm):
                if np.dot(nv, cen - axis) < 0: t = t[::-1]
                k.add(np.array(p), [t], IDS[col], orient=False)
    for end, sgn in ((0, -1), (n, 1)):            # front and rear caps (fan), coloured from the front view
        ring = verts[end]; cen = ring.mean(0)
        for j in range(8):
            a, b = ring[j], ring[(j + 1) % 8]
            if j == 7: continue                    # bottom edge closes the underside, not visible
            col = colour_front((a[2] + b[2] + cen[2]) / 3, (a[1] + b[1] + cen[1]) / 3); t = [0, 1, 2]
            nv = np.cross(b - a, cen - a)
            if np.dot(nv, [sgn, 0, 0]) < 0: t = [0, 2, 1]
            k.add(np.array([a, b, cen]), [t], IDS[col], orient=False)
    tyre, hub = IDS.index("tyre"), IDS.index("chrome")
    for x, r in wheels:
        for sz in (-1, 1):
            k.wheel(x, r, sz * (half.max() * 0.98 - 0.12), r, 0.26, "tyre", sides=10); k.wheel(x, r, sz * (half.max() * 0.98 - 0.12 + 0.14), r * 0.55, 0.05, "chrome", sides=8)
    return k

if __name__ == "__main__":
    k = build(sys.argv[1], sys.argv[3]); print("tris", k.save(sys.argv[2]))

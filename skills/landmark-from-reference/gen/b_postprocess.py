#!/usr/bin/env python3
"""P1 arm B step 2: TRELLIS.2 textured GLB -> game-ready landmark: real-world scale, decimated to the triangle budget, flat-shaded,
per-face colour sampled from the original texture and snapped to the landmark palette (no textures in the output, vertex colours only).
Usage: python3 gen/b_postprocess.py <in.glb> <out.glb> <height_m> [tris=3000]"""
import json, sys
from pathlib import Path
import numpy as np
import trimesh
from mesh import _PAL, ROOT, Kit

def lab(rgb):
    a = np.asarray(rgb, float) / 255.0; a = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    xyz = a @ np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]]).T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 216 / 24389, np.cbrt(xyz), (24389 / 27 * xyz + 16) / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
PAL = np.array(list(_PAL.values()), np.uint8); PLAB = lab(PAL)

def load_single(path):
    s = trimesh.load(path, force="scene"); geoms = [g for g in s.dump() if len(g.faces)]
    return trimesh.util.concatenate(geoms) if len(geoms) > 1 else geoms[0]

def texture_lookup(mesh, tex):
    """Return fn(points)->RGB by projecting points on the original surface and reading the base colour texture."""
    uv = mesh.visual.uv; img = np.asarray(tex.convert("RGB")); H, W = img.shape[:2]; tris = mesh.triangles
    def f(pts):
        cp, _, tid = trimesh.proximity.closest_point(mesh, pts)
        bc = trimesh.triangles.points_to_barycentric(tris[tid], cp)
        t = np.nan_to_num((uv[mesh.faces[tid]] * bc[..., None]).sum(1), nan=0.0, posinf=0.0, neginf=0.0)   # degenerate triangles give NaN barycentrics
        x = np.clip((t[:, 0] % 1.0) * (W - 1), 0, W - 1).astype(int); y = np.clip((1 - (t[:, 1] % 1.0)) * (H - 1), 0, H - 1).astype(int)
        return img[y, x]
    return f

def main(src, dst, height, tris):
    m = load_single(src); orig_tris = len(m.faces)
    mat = m.visual.material; tex = getattr(mat, "baseColorTexture", None) or getattr(mat, "image", None)
    assert tex is not None and m.visual.uv is not None, "expected a textured mesh with UVs"
    ext = m.extents; print("source", orig_tris, "tris, extents", ext.round(2), "tallest axis", int(np.argmax(ext)))
    if int(np.argmax(ext)) != 1 and "--no-reorient" not in sys.argv: print("WARNING: tallest axis is not Y; check orientation")
    look = texture_lookup(m, tex)
    # decimate geometry only; colours come from the original surface afterwards
    d = trimesh.Trimesh(m.vertices, m.faces, process=True); d.merge_vertices(merge_tex=True, merge_norm=True)
    if "--smooth" in sys.argv:                                                      # round 2: Taubin smoothing (no shrinkage) removes TRELLIS surface noise before decimation
        trimesh.smoothing.filter_taubin(d, lamb=0.5, nu=-0.53, iterations=12); print('taubin smoothed')   # weld UV-split vertices by position, or the decimator treats every UV seam as a border
    print('welded', len(m.vertices), '->', len(d.vertices), 'verts')
    if "--clean" in sys.argv:                                                      # round 2: drop floating fragments (debris around the bases in round 1)
        parts = d.split(only_watertight=False); area = np.array([p.area for p in parts]); keep = [p for p, a in zip(parts, area) if a >= 0.02 * area.max()]
        if len(keep) < len(parts): d = trimesh.util.concatenate(keep); print('removed', len(parts) - len(keep), 'floating fragments of', len(parts), 'components')
    for agg in (7, 9, 10, 10, 10):                                                # one pass often stops early on thin/wide shapes: repeat until within 3 % of the budget
        if len(d.faces) <= tris * 1.03: break
        d = d.simplify_quadric_decimation(face_count=tris, aggression=agg); d = trimesh.Trimesh(d.vertices, d.faces, process=True)
    s = height / d.extents[1]; d.apply_scale(s); m.apply_scale(s)                 # scale both so lookups stay aligned
    shift = np.array([-(d.bounds[0][0] + d.bounds[1][0]) / 2, -d.bounds[0][1], -(d.bounds[0][2] + d.bounds[1][2]) / 2]); d.apply_translation(shift); m.apply_translation(shift)
    look = texture_lookup(m, tex)
    tri = d.triangles; bcs = [(1 / 3, 1 / 3, 1 / 3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6)]
    votes = []
    for b in bcs:
        rgb = look((tri * np.array(b)[None, :, None]).sum(1))
        votes.append(((lab(rgb)[:, None, :] - PLAB[None]) ** 2).sum(-1).argmin(1))
    votes = np.stack(votes, 1); idx = np.array([np.bincount(v, minlength=len(PAL)).argmax() for v in votes])
    if "--smooth" in sys.argv:                                                      # majority vote over each face and its edge neighbours, twice: removes baked-shading mottling
        adj = d.face_adjacency; nb = [[] for _ in range(len(idx))]
        for a, b in adj: nb[a].append(b); nb[b].append(a)
        for _ in range(2): idx = np.array([np.bincount([idx[i]] + [idx[j] for j in nb[i]], minlength=len(PAL)).argmax() for i in range(len(idx))])
    k = Kit(); k.add(d.vertices, d.faces, "stone"); k.c = [list(PAL[i]) for i in idx]   # reuse the Kit's flat-shaded exporter
    n = k.save(dst); print("wrote", dst, n, "tris,", len(set(idx.tolist())), "palette colours used, height", round(float(d.extents[1]), 1))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]) if len(sys.argv) > 4 and not sys.argv[4].startswith("--") else 3000)

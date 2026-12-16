#!/usr/bin/env python3
"""Make a lighter copy of a flat-shaded vertex-colour GLB (quadric decimation, face colours re-projected from the original).
Usage: python3 tools/lod_glb.py <in.glb> <out.glb> <faces>   (run with a venv that has trimesh numpy scipy rtree fast-simplification; uses probes/P14-demo-landmarks/gen/mesh.py for the exporter)"""
import sys
from pathlib import Path
import numpy as np, trimesh
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "probes/P14-demo-landmarks/gen"))
from mesh import Kit

def srgb(lin):  # linear 0..1 -> sRGB bytes
    a = np.clip(lin, 0, 1); return (np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055) * 255 + .5).astype(np.uint8)

src, dst, faces = sys.argv[1], sys.argv[2], int(sys.argv[3])
sc = trimesh.load(src, force="scene"); m = trimesh.util.concatenate([g for g in sc.dump() if len(g.faces)])
fc = np.asarray(m.visual.face_colors)[:, :3] / 255.0                         # linear (file) values; face_colors reads COLOR_0 per face
if len(m.faces) > faces:
    d = trimesh.Trimesh(m.vertices, m.faces, process=True); d.merge_vertices()
    d = d.simplify_quadric_decimation(face_count=faces, aggression=7)
else: d = m
_, _, tid = trimesh.proximity.closest_point(m, d.triangles_center)
k = Kit(); k.add(d.vertices, d.faces, "stone"); k.c = [list(c) for c in srgb(fc[tid])]
print(Path(dst).name, len(m.faces), "->", k.save(dst), "tris")

"""Tiny low-poly mesh kit for P1 arm A: primitives -> flat-shaded, per-face palette colour -> GLB (via trimesh).
Y is up, metres. Every primitive takes a palette colour id; faces are unwelded on export so shading is flat."""
import json
from pathlib import Path
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parent.parent
_PAL = {c["id"]: [int(c["hex"][i:i + 2], 16) for i in (1, 3, 5)] for c in json.loads((ROOT / "palette.json").read_text())["colours"]}

class Kit:
    def __init__(self): self.v = []; self.f = []; self.c = []; self.n = 0
    def add(self, verts, faces, colour, orient=True):
        verts = np.asarray(verts, float); faces = np.asarray(faces, int)
        if orient:
            tri = verts[faces]; nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); out = tri.mean(1) - verts.mean(0)
            flip = (nrm * out).sum(1) < 0; faces = faces.copy(); faces[flip] = faces[flip][:, ::-1]          # convex primitives: normals point away from the centre
        faces = faces + self.n
        self.v.append(verts); self.f.append(faces); self.c += [_PAL[colour]] * len(faces); self.n += len(verts)
    # --- primitives (all return None; they append) ---
    def box(self, cx, cy, cz, w, h, d, colour, yaw=0.0):
        x, y, z = w / 2, h / 2, d / 2
        v = np.array([[-x, -y, -z], [x, -y, -z], [x, y, -z], [-x, y, -z], [-x, -y, z], [x, -y, z], [x, y, z], [-x, y, z]])
        f = [[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7], [0, 1, 5], [0, 5, 4], [3, 7, 6], [3, 6, 2], [0, 4, 7], [0, 7, 3], [1, 2, 6], [1, 6, 5]]
        self.add(_yaw(v, yaw) + [cx, cy, cz], f, colour)
    def prism(self, cx, y0, cz, r0, r1, h, sides, colour, rot=0.0, caps=True, rz=None):
        """Tapered prism/cylinder/cone: bottom radius r0 at y0, top radius r1 at y0+h. rz = optional z radius scale for ellipses."""
        a = np.linspace(0, 2 * np.pi, sides, endpoint=False) + rot
        bot = np.stack([cx + r0 * np.cos(a), np.full(sides, y0), cz + r0 * np.sin(a) * (rz or 1)], 1)
        top = np.stack([cx + r1 * np.cos(a), np.full(sides, y0 + h), cz + r1 * np.sin(a) * (rz or 1)], 1)
        v = np.vstack([bot, top, [[cx, y0, cz], [cx, y0 + h, cz]]]); f = []
        for i in range(sides):
            j = (i + 1) % sides
            if r1 > 1e-6: f += [[i, j, sides + j], [i, sides + j, sides + i]]
            else: f += [[i, j, sides + i]]
            if caps:
                if r0 > 1e-6: f.append([2 * sides, j, i])
                if r1 > 1e-6: f.append([2 * sides + 1, sides + i, sides + j])
        self.add(v, f, colour)
    def sphere(self, cx, cy, cz, r, colour, lon=12, lat=7, sy=1.0):
        v = [[cx, cy + r * sy, cz]]
        for i in range(1, lat):
            t = np.pi * i / lat
            for j in range(lon):
                p = 2 * np.pi * j / lon; v.append([cx + r * np.sin(t) * np.cos(p), cy + r * sy * np.cos(t), cz + r * np.sin(t) * np.sin(p)])
        v.append([cx, cy - r * sy, cz]); f = []
        for j in range(lon): f.append([0, 1 + (j + 1) % lon, 1 + j])
        for i in range(lat - 2):
            for j in range(lon):
                a, b = 1 + i * lon + j, 1 + i * lon + (j + 1) % lon; c, d = a + lon, b + lon; f += [[a, b, d], [a, d, c]]
        last = len(v) - 1
        for j in range(lon): f.append([last, 1 + (lat - 2) * lon + j, 1 + (lat - 2) * lon + (j + 1) % lon])
        self.add(v, f, colour)
    def frustum(self, cx, y0, cz, l0, w0, l1, w1, h, colour, dx=0.0):
        """Rectangular frustum: bottom l0 (x) by w0 (z) at y0, top l1 by w1 at y0+h, top shifted by dx along x. Bodies, greenhouses, windscreens."""
        v = [[-l0 / 2, 0, -w0 / 2], [l0 / 2, 0, -w0 / 2], [l0 / 2, 0, w0 / 2], [-l0 / 2, 0, w0 / 2],
             [-l1 / 2 + dx, h, -w1 / 2], [l1 / 2 + dx, h, -w1 / 2], [l1 / 2 + dx, h, w1 / 2], [-l1 / 2 + dx, h, w1 / 2]]
        f = [[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7], [0, 1, 5], [0, 5, 4], [3, 7, 6], [3, 6, 2], [0, 4, 7], [0, 7, 3], [1, 2, 6], [1, 6, 5]]
        self.add(np.array(v) + [cx, y0, cz], f, colour)
    def wheel(self, cx, cy, cz, r, w, colour, sides=10):
        """Cylinder with its axis along z (a wheel), centred at (cx, cy, cz)."""
        a = np.linspace(0, 2 * np.pi, sides, endpoint=False); ring = np.stack([r * np.cos(a), r * np.sin(a)], 1)
        v = np.vstack([np.c_[ring, np.full(sides, -w / 2)], np.c_[ring, np.full(sides, w / 2)], [[0, 0, -w / 2], [0, 0, w / 2]]]); f = []
        for i in range(sides):
            j = (i + 1) % sides; f += [[i, j, sides + j], [i, sides + j, sides + i], [2 * sides, j, i], [2 * sides + 1, sides + i, sides + j]]
        self.add(v + [cx, cy, cz], f, colour)
    def wedge(self, cx, cy, cz, w, h, d, colour):          # triangular prism, ridge along z (pediment / roof)
        x, z = w / 2, d / 2
        v = [[-x, 0, -z], [x, 0, -z], [0, h, -z], [-x, 0, z], [x, 0, z], [0, h, z]]
        self.add(np.array(v) + [cx, cy, cz], [[0, 2, 1], [3, 4, 5], [0, 1, 4], [0, 4, 3], [0, 3, 5], [0, 5, 2], [1, 2, 5], [1, 5, 4]], colour)
    # --- output ---
    def tris(self): return sum(len(f) for f in self.f)
    def mesh(self):
        v = np.vstack(self.v); f = np.vstack(self.f)
        tv = v[f].reshape(-1, 3); tf = np.arange(len(tv)).reshape(-1, 3)
        col = np.repeat(_linear(np.array(self.c, np.uint8)), 3, axis=0);   # glTF COLOR_0 is LINEAR: convert the palette's sRGB bytes
        col = np.hstack([col, np.full((len(col), 1), 255, np.uint8)])
        m = trimesh.Trimesh(tv, tf, vertex_colors=col, process=False)
        t = tv[tf]; fn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
        m.vertex_normals = np.repeat(fn, 3, axis=0)                          # unwelded vertices: vertex normal == face normal (flat shading)
        return m
    def save(self, path):
        m = self.mesh(); m.fix_normals() if False else None
        Path(path).parent.mkdir(parents=True, exist_ok=True); m.export(path); _mark_linear(path); return self.tris()

def _linear(rgb_u8):
    c = rgb_u8 / 255.0; return np.round(np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4) * 255).astype(np.uint8)

def _mark_linear(path):
    from pygltflib import GLTF2
    g = GLTF2().load_binary(str(path)); g.asset.extras = dict(g.asset.extras or {}, vertexColourSpace="linear"); g.save_binary(str(path))

def _yaw(v, a):
    c, s = np.cos(a), np.sin(a); return v @ np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])

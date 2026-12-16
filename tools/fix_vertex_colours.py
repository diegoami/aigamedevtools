#!/usr/bin/env python3
"""Convert a GLB's COLOR_0 vertex colours from sRGB to linear, in place, once.
Why: glTF defines COLOR_0 as linear, but the lab's exporter wrote palette sRGB hex values straight into it, so Three.js brightened them on output and every asset
looked washed out. Fixed assets carry asset.extras.vertexColourSpace = "linear"; files already marked are skipped, so running this twice is harmless.
Usage: python3 tools/fix_vertex_colours.py <file.glb|dir> [...]"""
import sys
from pathlib import Path
import numpy as np
from pygltflib import GLTF2

def s2l(c):
    c = np.asarray(c, dtype=np.float64); return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)

def fix(path):
    g = GLTF2().load_binary(str(path))
    if g.asset.extras and g.asset.extras.get("vertexColourSpace") == "linear": return "already linear"
    blob = bytearray(g.binary_blob()); n = 0
    for mesh in g.meshes:
        for prim in mesh.primitives:
            ai = prim.attributes.COLOR_0
            if ai is None: continue
            acc = g.accessors[ai]; bv = g.bufferViews[acc.bufferView]; comps = 4 if acc.type == "VEC4" else 3
            size = {5121: 1, 5123: 2, 5126: 4}[acc.componentType]; stride = bv.byteStride or comps * size; start = (bv.byteOffset or 0) + (acc.byteOffset or 0)
            for i in range(acc.count):
                o = start + i * stride
                for ch in range(3):                                         # RGB only, never alpha
                    p = o + ch * size
                    if acc.componentType == 5121: blob[p] = int(round(float(s2l(blob[p] / 255.0)) * 255))
                    elif acc.componentType == 5123: v = int.from_bytes(blob[p:p + 2], "little"); blob[p:p + 2] = int(round(float(s2l(v / 65535.0)) * 65535)).to_bytes(2, "little")
                    else: v = np.frombuffer(bytes(blob[p:p + 4]), "<f4")[0]; blob[p:p + 4] = np.float32(s2l(v)).tobytes()
            n += acc.count
    if n == 0: return "no COLOR_0"
    g.set_binary_blob(bytes(blob)); g.asset.extras = dict(g.asset.extras or {}, vertexColourSpace="linear"); g.save_binary(str(path)); return f"converted {n} vertices"

if __name__ == "__main__":
    files = [f for a in sys.argv[1:] for f in ([Path(a)] if Path(a).is_file() else sorted(Path(a).rglob("*.glb")))]
    for f in files: print(f"{f}: {fix(f)}")

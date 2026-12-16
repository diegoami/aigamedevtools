#!/usr/bin/env python3
"""P13 arm A — Claude-written low-poly clouds: clusters of flattened faceted spheres, white tops, blue-grey undersides, flat base. Metres.
Usage: python3 gen/clouds_a.py -> outputs/A/{cloud_cumulus,cloud_flat,cloud_small}.glb"""
import json, numpy as np
from mesh import Kit, ROOT
def cloud(blobs, base_w, base_l, base_y=0.0, flat=0.55):
    k = Kit(); k.prism(0, base_y, 0, base_w, base_w * .9, 3.0, 10, "cloud_shade", rz=base_l / base_w)
    for x, y, z, r in blobs:
        top = y > np.mean([b[1] for b in blobs]); c = "cloud_white" if y > base_y + r * .9 + 10 else "cloud_light"
        k.sphere(x, base_y + y, z, r, c if top or y > 20 else "cloud_light", lon=9, lat=5, sy=flat)
    return k
def cumulus():
    return cloud([(0, 24, 0, 46), (-52, 14, 12, 34), (50, 12, -10, 36), (22, 40, 18, 32), (-24, 36, -22, 30), (70, 8, 18, 22), (-78, 8, -8, 24)], 100, 70)
def flat():
    b = [(x, 8 + 5 * np.sin(x / 35), 6 * np.cos(x / 20), 30 - abs(x) / 9) for x in np.linspace(-120, 120, 9)]
    return cloud(b, 135, 60, flat=.42)
def small():
    return cloud([(0, 12, 0, 22), (-26, 6, 4, 16), (24, 6, -3, 17)], 48, 28)
if __name__ == "__main__":
    out = ROOT / "outputs" / "A"; print(json.dumps({n: f().save(out / f"{n}.glb") for n, f in (("cloud_cumulus", cumulus), ("cloud_flat", flat), ("cloud_small", small))}))

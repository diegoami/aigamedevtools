#!/usr/bin/env python3
"""P1 arm A — Claude-written parametric builders -> palette-coloured, flat-shaded GLB. One function per landmark, real-world metres.
Usage: python3 gen/landmarks_a.py   -> outputs/A/{fernsehturm,brandenburger_tor,siegessaeule}.glb + tri counts"""
import json
import numpy as np
from mesh import Kit, ROOT

def fernsehturm():
    k = Kit()
    k.box(0, 3, 0, 70, 6, 46, "concrete_dark")                               # low pavilion round the foot
    k.prism(0, 0, 0, 26, 9.5, 22, 16, "concrete")                            # flared concrete base
    k.prism(0, 22, 0, 9.5, 5.2, 180, 16, "concrete")                         # shaft (Schaft), 16 m at the foot tapering up
    for y in (60, 110, 150): k.prism(0, y, 0, 8.4 - (y - 22) * 0.02, 8.4 - (y - 22) * 0.02, 1.6, 16, "concrete_dark")   # construction rings
    k.prism(0, 196, 0, 5.2, 12.5, 12, 16, "concrete")                        # flare under the pod
    k.sphere(0, 214, 0, 16, "steel", lon=16, lat=9)                          # the silver sphere (Kugel)
    k.prism(0, 210, 0, 16.6, 16.6, 6, 16, "glass", rot=0.2, caps=False)      # window band at the equator
    k.prism(0, 203.5, 0, 17.2, 17.2, 1.4, 16, "steel_dark")                  # lower ring
    k.prism(0, 228, 0, 7, 2.6, 18, 12, "concrete_dark")                      # cone above the sphere
    k.prism(0, 246, 0, 2.6, 1.7, 56, 8, "steel")                             # lower mast
    y = 302
    for i in range(8):                                                       # red/white striped top (Antennenspitze)
        k.prism(0, y + i * 8.2, 0, 1.7 - i * 0.14, 1.7 - (i + 1) * 0.14, 8.2, 8, "red" if i % 2 == 0 else "white"); 
    k.prism(0, y + 8 * 8.2, 0, 0.6, 0.0, 6, 6, "steel_dark")
    return k

def brandenburger_tor():
    k = Kit(); W, D = 65.5, 11.0
    k.box(0, 0.4, 0, W + 2, 0.8, D + 2, "stone")                             # plinth
    # cross walls (piers) between the five passages; passages 3.8 m wide, centre one 5.6 m
    walls = [(-W / 2, -26.0), (-21.9, -16.4), (-11.6, -8.1), (8.1, 11.6), (16.4, 21.9), (26.0, W / 2)]   # solid piers
    for a, b in walls: k.box((a + b) / 2, 7.4, 0, b - a, 14.6, D - 1.2, "sandstone")
    for a, b in [(-8.1, -2.8), (2.8, 8.1)]: k.box((a + b) / 2, 7.4, 0, b - a, 14.6, D - 1.2, "sandstone")
    # twelve Doric columns: 6 in front, 6 behind
    cols = [-23.9, -14.0, -5.5, 5.5, 14.0, 23.9]
    for z in (-D / 2 + 0.9, D / 2 - 0.9):
        for x in cols:
            k.prism(x, 0.8, z, 0.95, 0.8, 13.6, 8, "sandstone", rot=0.39)
            k.box(x, 14.5, z, 2.3, 0.7, 2.3, "limestone")                    # capital
    k.box(0, 15.6, 0, W - 4, 2.2, D, "limestone")                            # architrave + frieze
    k.box(0, 17.1, 0, W - 3, 0.9, D + 0.8, "sandstone_shade")                # cornice
    k.box(0, 19.0, 0, 30, 3.0, D - 2, "sandstone")                           # attic block over the centre
    k.box(0, 18.0, 0, W - 8, 1.6, D - 2.5, "sandstone")                      # attic strip
    for sx in (-1, 1): k.wedge(sx * 30.5, 17.6, 0, 8, 2.4, D - 1, "limestone")   # side pediments
    # Quadriga: chariot, four horses abreast, Victoria with the staff
    k.box(0, 21.4, 0, 4.2, 1.2, 3.2, "patina"); k.box(0, 22.4, -1.5, 4.2, 1.6, 0.4, "patina")
    for sx in (-1, 1): k.prism(sx * 2.2, 20.8, 0, 0.9, 0.9, 0.35, 8, "patina", rot=0)
    for i, x in enumerate([-3.5, -1.2, 1.2, 3.5]):
        k.box(x, 22.2, 3.8, 1.5, 1.5, 3.2, "patina"); k.box(x, 23.2, 5.4, 0.7, 1.6, 0.8, "patina"); k.box(x, 24.0, 6.0, 0.6, 0.6, 1.3, "patina")
        for lx in (-0.45, 0.45):
            for lz in (2.7, 5.0): k.box(x + lx, 20.9, lz, 0.3, 1.6, 0.3, "patina")
    k.prism(0, 22.5, -0.6, 0.9, 0.4, 2.6, 6, "patina"); k.sphere(0, 25.4, -0.6, 0.45, "patina", lon=6, lat=4)
    k.box(-1.3, 24.4, -0.6, 1.4, 0.2, 0.5, "patina"); k.box(1.3, 24.4, -0.6, 1.4, 0.2, 0.5, "patina"); k.prism(0.0, 22.5, 0.2, 0.08, 0.08, 4.4, 4, "patina")
    return k

def siegessaeule():
    k = Kit()
    k.box(0, 0.6, 0, 23, 1.2, 23, "stone_dark"); k.box(0, 1.8, 0, 19.5, 1.2, 19.5, "stone")      # stepped square base
    k.prism(0, 2.4, 0, 8.6, 7.6, 7.5, 8, "granite", rot=0.39)                 # octagonal red-granite pedestal
    k.prism(0, 9.9, 0, 8.0, 8.0, 1.2, 8, "limestone", rot=0.39)               # cornice ring
    for i in range(8): k.box(7.9 * np.cos(i * np.pi / 4 + 0.78), 5.8, 7.9 * np.sin(i * np.pi / 4 + 0.78), 3.2, 3.2, 0.5, "gold", yaw=-(i * np.pi / 4 + 0.78))   # relief panels
    k.prism(0, 11.1, 0, 5.8, 4.6, 2.6, 16, "sandstone")                         # base of the column
    for i, y in enumerate((13.7, 22.0, 30.3)):                                  # three drums, each ringed with gilded cannon barrels
        k.prism(0, y, 0, 3.3, 3.3, 7.4, 16, "sandstone")
        k.prism(0, y + 7.4, 0, 3.7, 3.7, 0.9, 16, "gold")
    k.prism(0, 38.6, 0, 4.2, 6.4, 3.5, 16, "sandstone_shade")                   # capital flare
    k.prism(0, 42.1, 0, 6.6, 6.6, 1.0, 16, "limestone")                         # viewing platform slab
    for i in range(12):                                                         # little colonnade round the viewing gallery
        a = i * np.pi / 6; k.prism(5.4 * np.cos(a), 43.1, 5.4 * np.sin(a), 0.28, 0.28, 3.6, 6, "limestone")
    k.prism(0, 46.7, 0, 6.0, 5.2, 0.9, 16, "limestone"); k.prism(0, 47.6, 0, 4.4, 1.6, 3.6, 16, "steel_dark")   # roof + pedestal of Victoria
    # Victoria: gilded figure with wings, wreath and staff
    k.prism(0, 51.2, 0, 1.7, 0.7, 3.2, 8, "gold"); k.box(0, 55.1, 0, 1.4, 1.5, 0.9, "gold"); k.sphere(0, 56.5, 0, 0.55, "gold", lon=8, lat=5)
    for s in (-1, 1): k.box(s * 1.9, 55.6, -0.5, 2.6, 0.5, 0.3, "gold", yaw=s * 0.5); k.box(s * 1.1, 54.9, 0.45, 0.4, 1.6, 0.4, "gold")
    k.prism(1.3, 52.5, 0.4, 0.08, 0.08, 6.0, 4, "gold"); k.prism(-0.1, 56.9, 0, 0.5, 0.5, 0.18, 8, "gold")
    return k

if __name__ == "__main__":
    out = ROOT / "outputs" / "A"; rep = {}
    for name, fn in (("fernsehturm", fernsehturm), ("brandenburger_tor", brandenburger_tor), ("siegessaeule", siegessaeule)):
        rep[name] = fn().save(out / f"{name}.glb")
    print(json.dumps(rep), "budget", json.loads((ROOT / "palette.json").read_text())["triangle_budget"])

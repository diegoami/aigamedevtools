#!/usr/bin/env python3
"""P12 arm A — Claude-written parametric props (the baseline: cerea-vice builds trees and lamps this way). Metres, +Y up, origin on the ground at the object's centre.
Usage: python3 gen/props_a.py   -> outputs/A/{linden,pine,lamp,litfass,bench,bin}.glb"""
import json
import numpy as np
from mesh import Kit, ROOT

def linden():
    k = Kit(); k.prism(0, 0, 0, .28, .2, 4.0, 8, "trunk")
    for x, y, z, r, c in [(0, 8.2, 0, 3.4, "foliage"), (1.8, 7.0, .6, 2.4, "foliage_light"), (-1.7, 7.3, -.8, 2.5, "foliage_dark"), (.4, 9.6, -.9, 2.2, "foliage_light"), (-.5, 6.2, 1.9, 2.1, "foliage")]:
        k.sphere(x, y, z, r, c, lon=8, lat=5)
    return k
def pine():
    k = Kit(); k.prism(0, 0, 0, .34, .16, 11.5, 7, "trunk")
    for x, y, z, r, sy, c in [(0, 13.2, 0, 2.9, .38, "pine_green"), (1.4, 11.8, .5, 2.2, .35, "foliage_dark"), (-1.3, 12.1, -.7, 2.0, .35, "pine_green")]:
        k.sphere(x, y, z, r, c, lon=8, lat=5, sy=sy)
    return k
def lamp():
    k = Kit(); k.prism(0, 0, 0, .3, .13, .9, 8, "lamp_green"); k.prism(0, .9, 0, .1, .08, 2.9, 8, "lamp_green"); k.prism(0, 3.8, 0, .16, .3, .15, 8, "lamp_green")
    k.prism(0, 3.95, 0, .3, .22, .55, 6, "glass_light"); k.prism(0, 4.5, 0, .34, 0, .35, 6, "lamp_green"); return k
def litfass():
    k = Kit(); k.prism(0, 0, 0, .66, .6, .35, 12, "lamp_green"); k.prism(0, .35, 0, .6, .6, 2.3, 12, "lamp_green")
    cols = ["red", "yellow", "white", "ubahn_blue", "bsr_orange", "red", "white", "yellow", "ubahn_blue", "white", "red", "yellow"]
    for i, c in enumerate(cols):
        a = 2 * np.pi * i / 12; k.box(.6 * np.cos(a), 1.5, .6 * np.sin(a), .1, 1.7 - .25 * (i % 3), .38, c, yaw=-a)
    k.prism(0, 2.65, 0, .62, .5, .15, 12, "lamp_green"); k.prism(0, 2.8, 0, .5, 0, .35, 12, "lamp_green"); return k
def bench():
    k = Kit()
    for i in range(4): k.box(0, .45, -.2 + i * .14, 1.8, .04, .1, "wood")
    for i in range(3): k.box(0, .62 + i * .12, -.27, 1.8, .09, .04, "wood", yaw=0)
    for sx in (-.82, .82): k.box(sx, .22, 0, .05, .44, .5, "iron"); k.box(sx, .65, -.26, .05, .5, .05, "iron")
    return k
def bin_():
    k = Kit(); k.prism(0, 0, 0, .05, .05, .75, 6, "post_grey"); k.frustum(0, .62, 0, .42, .36, .36, .32, .5, "bsr_orange"); k.box(0, 1.1, 0, .38, .04, .34, "bark_dark"); return k
BUILD = {"linden": linden, "pine": pine, "lamp": lamp, "litfass": litfass, "bench": bench, "bin": bin_}
if __name__ == "__main__":
    out = ROOT / "outputs" / "A"; print(json.dumps({n: fn().save(out / f"{n}.glb") for n, fn in BUILD.items()}))

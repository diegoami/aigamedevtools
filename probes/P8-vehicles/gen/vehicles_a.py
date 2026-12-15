#!/usr/bin/env python3
"""P8 arm A — Claude-written parametric vehicle builders -> palette-coloured flat-shaded GLB. Real-world metres, +X = forward, +Y = up,
+Z = right (kerb side). Origin: centre of the length, on the ground. Usage: python3 gen/vehicles_a.py"""
import json
from mesh import Kit, ROOT

def lights(k, L, W, y, front_c="white", rear_c="red", n=2):
    for sz in (-1, 1):
        k.box(L / 2 - 0.03, y, sz * W * 0.34, 0.08, 0.16, 0.34, front_c); k.box(-L / 2 + 0.03, y, sz * W * 0.36, 0.08, 0.16, 0.30, rear_c)

def wheels(k, xs, W, r, w=0.24, track=None, arch=True):
    z = track or (W / 2 - w / 2 + 0.02)
    for x in xs:
        for sz in (-1, 1):
            k.wheel(x, r, sz * z, r, w, "tyre"); k.wheel(x, r, sz * (z + w / 2 - 0.02), r * 0.55, 0.05, "chrome", sides=8)
            if arch: k.box(x, r * 1.75, sz * (W / 2 - 0.01), r * 2.5, r * 0.5, 0.06, "iron")      # dark arch above each wheel

def car(k, L, W, y0, h_body, h_cab, cab0, cab1, cab_dx, r, body, roof=None, hood_len=None):
    k.box(0, y0 / 2 + 0.06, 0, L * 0.94, y0, W * 0.9, "iron")                              # underbody
    k.frustum(0, y0, 0, L, W, L * 0.97, W * 0.9, h_body, body)                              # lower body
    k.frustum(cab_dx, y0 + h_body, 0, cab0, W * 0.9, cab1, W * 0.8, h_cab, roof or body)    # greenhouse
    k.frustum(cab_dx, y0 + h_body + h_cab * 0.14, 0, cab0 * 0.985, W * 0.915, cab1 * 0.93, W * 0.815, h_cab * 0.64, "glass")   # window band
    for fx in (-0.34, 0.0, 0.34):                                                           # B/C pillars crossing the glass
        k.box(cab_dx + fx * (cab0 + cab1) / 2 * 0.62, y0 + h_body + h_cab * 0.46, 0, 0.07, h_cab * 0.62, W * 0.92, roof or body)
    k.box(L / 2 - 0.02, y0 + 0.18, 0, 0.1, 0.16, W * 0.92, "chrome"); k.box(-L / 2 + 0.02, y0 + 0.18, 0, 0.1, 0.16, W * 0.92, "chrome")   # bumpers
    k.box(L / 2 - 0.01, y0 + h_body * 0.55, 0, 0.06, 0.2, W * 0.38, "iron")                 # grille
    lights(k, L, W, y0 + h_body * 0.62); wheels(k, (L * 0.31, -L * 0.30), W, r)

def taxi():
    k = Kit(); car(k, 4.92, 1.85, 0.30, 0.64, 0.52, 2.75, 1.9, -0.25, 0.34, "taxi_cream")
    k.box(-0.2, 1.52, 0, 0.5, 0.16, 0.3, "white"); k.box(-0.2, 1.52, 0, 0.52, 0.04, 0.32, "bvg_yellow"); return k

def trabant():
    k = Kit(); car(k, 3.56, 1.5, 0.26, 0.58, 0.62, 2.1, 1.75, -0.1, 0.29, "trabant_blue", roof="white"); return k

def van():
    k = Kit(); L, W = 5.9, 2.0
    k.box(0, 0.25, 0, L * 0.95, 0.35, W * 0.9, "iron")
    k.box(-0.95, 1.35, 0, 4.0, 2.0, W, "white")                                             # cargo box
    k.frustum(2.0, 0.42, 0, 1.9, W * 0.98, 1.9, W * 0.98, 1.0, "white")                      # cab lower / hood
    k.frustum(1.55, 1.42, 0, 1.5, W * 0.96, 0.9, W * 0.9, 0.95, "white", dx=0.3)              # cab upper, raked windscreen
    k.frustum(1.55, 1.50, 0, 1.46, W * 0.975, 0.86, W * 0.92, 0.78, "glass", dx=0.3)
    k.box(L / 2 - 0.03, 0.55, 0, 0.1, 0.18, W * 0.95, "chrome"); k.box(-L / 2 + 0.03, 0.55, 0, 0.1, 0.18, W * 0.95, "chrome")
    lights(k, L, W, 0.95); wheels(k, (1.95, -1.75), W, 0.38, 0.26); return k

def bus(L, decks, artic=False, W=2.55):
    k = Kit(); H = 2.95 if decks == 1 else 4.05
    def segment(x0, x1):
        ln = x1 - x0; cx = (x0 + x1) / 2
        k.box(cx, 0.3, 0, ln * 0.97, 0.3, W * 0.9, "iron")                                    # skirt / chassis
        k.box(cx, 0.45 + (H - 0.45) / 2, 0, ln, H - 0.45, W, "bvg_yellow")                    # body
        k.box(cx, H + 0.06, 0, ln * 0.96, 0.12, W * 0.86, "mid_grey")                          # roof
        bands = [(0.95, 1.95)] if decks == 1 else [(0.95, 1.85), (2.6, 3.5)]
        for y0, y1 in bands:
            k.box(cx, (y0 + y1) / 2, 0, ln * 0.985, y1 - y0, W + 0.04, "glass")
            n = max(2, int(ln / 2.3)); step = ln / n
            for i in range(1, n): k.box(x0 + i * step, (y0 + y1) / 2, 0, 0.1, y1 - y0, W + 0.06, "bvg_yellow")   # window pillars
        return cx
    if not artic:
        segment(-L / 2, L / 2)
        xs = (L / 2 - 2.9, -L / 2 + 3.1); doors = (L / 2 - 1.5, 0.6)
    else:
        a = L * 0.5; segment(-L / 2, -L / 2 + a - 0.0); segment(-L / 2 + a + 1.1, L / 2)
        k.box(-L / 2 + a + 0.55, 1.3, 0, 1.1, 2.4, W * 0.9, "iron"); k.box(-L / 2 + a + 0.55, 2.6, 0, 1.1, 0.2, W * 0.8, "mid_grey")   # bellows
        xs = (L / 2 - 2.9, -L / 2 + a - 2.6, -L / 2 + 2.9); doors = (L / 2 - 1.5, 0.8, -L / 2 + a - 1.2)
    wheels(k, xs, W, 0.5, 0.32, track=W / 2 - 0.16, arch=False)
    for x in xs:
        for sz in (-1, 1): k.box(x, 0.85, sz * (W / 2 + 0.01), 1.3, 0.35, 0.05, "iron")
    for dx in doors: k.box(dx, 1.2, W / 2 + 0.05, 1.2, 1.7, 0.06, "glass_light"); k.box(dx, 1.2, W / 2 + 0.07, 0.05, 1.7, 0.04, "white")     # doors on the kerb (right) side
    k.box(L / 2 + 0.01, 1.75 if decks == 1 else 2.15, 0, 0.06, 1.55 if decks == 1 else 1.1, W * 0.9, "glass")                                 # windscreen
    if decks == 2: k.box(L / 2 + 0.01, 1.3, 0, 0.06, 0.9, W * 0.9, "glass")
    k.box(L / 2 + 0.04, 2.8 if decks == 1 else 3.7, 0, 0.06, 0.22, W * 0.7, "iron"); k.box(L / 2 + 0.07, 2.8 if decks == 1 else 3.7, 0, 0.04, 0.1, W * 0.6, "bvg_yellow")   # destination board
    k.box(L / 2 + 0.02, 0.55, 0, 0.12, 0.28, W * 0.96, "iron")                                                                                # front bumper
    for sz in (-1, 1): k.box(L / 2 + 0.04, 0.8, sz * W * 0.38, 0.06, 0.2, 0.4, "white"); k.box(-L / 2 - 0.02, 0.9, sz * W * 0.4, 0.06, 0.3, 0.3, "red")
    return k

BUILD = {"taxi": taxi, "trabant": trabant, "van": van, "bus_dd": lambda: bus(11.9, 2), "bus_artic": lambda: bus(18.0, 1, artic=True)}

if __name__ == "__main__":
    out = ROOT / "outputs" / "A"; rep = {}
    for name, fn in BUILD.items(): rep[name] = fn().save(out / f"{name}.glb")
    print(json.dumps(rep))

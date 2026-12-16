#!/usr/bin/env python3
"""P11 concept renders: Berlin road network by level (OSM highway class sets), at several map scales, plus a geometry-abstraction demo.
Levels: L1 motorway/trunk/primary, L2 +secondary, L3 +tertiary, L4 +residential/unclassified/living_street (service roads, footways, paths, tracks never drawn).
Usage: python3 gen/render.py <berlin.pkl>   -> renders/*.png, renders/stats.json"""
import json, pickle, sys
from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from shapely.geometry import LineString
ROOT = Path(__file__).resolve().parent.parent
D = pickle.load(open(sys.argv[1], "rb"))
LAT0, LON0 = 52.5208, 13.4094                                        # Fernsehturm = local origin
KX, KY = 111320 * np.cos(np.radians(LAT0)), 110540
def proj(pts): a = np.asarray(pts); return np.column_stack([(a[:, 0] - LON0) * KX, (a[:, 1] - LAT0) * KY])
LEVELS = {1: ["motorway", "motorway_link", "trunk", "trunk_link", "primary", "primary_link"],
          2: ["secondary", "secondary_link"], 3: ["tertiary", "tertiary_link"], 4: ["residential", "unclassified", "living_street"]}
CUM = lambda L: sum((LEVELS[i] for i in range(1, L + 1)), [])
CLS = {c: i for i, cs in LEVELS.items() for c in cs}
WIDTH_M = {"motorway": 22, "trunk": 18, "primary": 14, "secondary": 11, "tertiary": 9, "residential": 6.5, "unclassified": 6.5, "living_street": 5}
MINPX = {"motorway": 2.4, "trunk": 2.2, "primary": 2.0, "secondary": 1.5, "tertiary": 1.15, "residential": 0.8, "unclassified": 0.8, "living_street": 0.6}
BASE = lambda c: c.replace("_link", "")
LAND, WATER, RAIL, ROAD, CASE, INK = "#e8dac1", "#668e94", "#aaa9a8", "#52535a", "#f3eedf", "#2b2a28"
LM = {"Fernsehturm": (52.52084, 13.40945), "Brandenburger Tor": (52.51628, 13.37770), "Siegessäule": (52.51453, 13.35012)}
roads = {c: [proj(w) for w in ws] for c, ws in D["roads"].items() if c in CLS}; rail = [proj(w) for w in D["rail"]]; water = [proj(w) for w in D["water"]]
lmx = {k: proj([(lon, lat)])[0] for k, (lat, lon) in LM.items()}

def length_km(L, box=None):
    """Total road length (km) and way count for levels 1..L; with a box, only the part of each way inside it is counted."""
    from shapely.geometry import box as sbox
    tot = 0.0; n = 0; bx = sbox(box[0], box[2], box[1], box[3]) if box is not None else None
    for c in CUM(L):
        for w in roads.get(c, []):
            if bx is None: tot += np.hypot(*np.diff(w, axis=0).T).sum(); n += 1; continue
            if not ((w[:, 0] > box[0]) & (w[:, 0] < box[1]) & (w[:, 1] > box[2]) & (w[:, 1] < box[3])).any(): continue
            tot += LineString(w).intersection(bx).length; n += 1
    return round(tot / 1000), n

def panel(ax, cx, cy, half, L, title, simplify=0.0, markers=True, px=800, colours=None):
    box = (cx - half, cx + half, cy - half, cy + half); mpp = 2 * half / px; ax.set_facecolor(LAND)
    def lines(ws, simp=0):
        out = []
        for w in ws:
            if not ((w[:, 0] > box[0] - 200) & (w[:, 0] < box[1] + 200) & (w[:, 1] > box[2] - 200) & (w[:, 1] < box[3] + 200)).any(): continue
            out.append(np.asarray(LineString(w).simplify(simp).coords) if simp > 0 and len(w) > 2 else w)
        return out
    wl = lines(water); ax.add_collection(LineCollection(wl, colors=WATER, linewidths=max(.8, 40 / mpp * 72 / 100 * .15) if half < 3000 else 1.2, zorder=1))
    rl = lines(rail); ax.add_collection(LineCollection(rl, colors=RAIL, linewidths=.55, zorder=2))
    for c in reversed(CUM(L)):                                       # minor first so main roads sit on top
        b = BASE(c); w = max(MINPX[b], WIDTH_M[b] / mpp); ls = lines(roads.get(c, []), simplify)
        ax.add_collection(LineCollection(ls, colors=CASE, linewidths=(w + 1.2) * .72, zorder=3 + (5 - CLS[c]) * .01, capstyle="round"))
        ax.add_collection(LineCollection(ls, colors=(colours[CLS[c]] if colours else ROAD), linewidths=w * .72 * (1.25 if colours else 1), zorder=4 + (5 - CLS[c]) * .01, capstyle="round"))
    if markers:
        for k, (x, y) in lmx.items():
            if box[0] < x < box[1] and box[2] < y < box[3]:
                ax.plot(x, y, marker="^", ms=7, mfc="#b5473a", mec=INK, mew=.8, zorder=9); ax.annotate(k, (x, y), xytext=(6, 4), textcoords="offset points", fontsize=8, color=INK, zorder=10, weight="bold")
    ax.set_xlim(box[0], box[1]); ax.set_ylim(box[2], box[3]); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_color(INK); s.set_linewidth(1)
    km, n = length_km(L, box); ax.set_title(f"{title}\n{km:,} km of road inside the frame · {n:,} ways touching it", fontsize=11, color=INK, loc="left")
    bar = 1000 if half < 4000 else 5000 if half < 15000 else 10000; x0, y0 = box[0] + .04 * 2 * half, box[2] + .04 * 2 * half
    ax.plot([x0, x0 + bar], [y0, y0], color=INK, lw=3, zorder=11); ax.text(x0, y0 + .012 * 2 * half, f"{bar // 1000} km", fontsize=8, color=INK, zorder=11)

def sheet(name, panels, cols=2, size=7.4, suptitle=None):
    rows = (len(panels) + cols - 1) // cols; fig, axes = plt.subplots(rows, cols, figsize=(size * cols, size * rows + .5), dpi=100, facecolor="#f3eedf"); axes = np.atleast_1d(axes).ravel()
    for ax, p in zip(axes, panels): panel(ax, *p[:5], simplify=(p[5] if len(p) > 5 else 0.0))
    for ax in axes[len(panels):]: ax.axis("off")
    if suptitle: fig.suptitle(suptitle, fontsize=14, color=INK, x=.01, ha="left", weight="bold")
    fig.tight_layout(rect=(0, 0, 1, .97 if suptitle else 1)); (ROOT / "renders").mkdir(exist_ok=True); fig.savefig(ROOT / "renders" / f"{name}.png"); plt.close(fig); print("wrote", name)

cx, cy = *lmx["Brandenburger Tor"] * .45 + lmx["Fernsehturm"] * .55,
DESC = {1: "Level 1: motorways, trunk and primary roads", 2: "Level 2: + secondary roads", 3: "Level 3: + tertiary roads", 4: "Level 4: + residential and local streets"}
# A. same area (central Berlin, 9 km), three levels (level 4 dropped by the owner)
sheet("levels-same-area", [(cx, cy, 4500, L, DESC[L]) for L in (1, 2, 3)], cols=3, size=6.6, suptitle="Same area, three levels of road detail (OSM Berlin)")
# B. scale ladder: whole city -> ring -> district
ft = lmx["Fernsehturm"]
sheet("scale-ladder", [(0, 0, 24000, 1, "Level 1 · whole city, ~48 km across"), (ft[0] - 2500, ft[1] - 1000, 9500, 2, "Level 2 · inside the Ring, ~19 km across"),
                       (cx, cy, 3000, 3, "Level 3 · a district, ~6 km across")], cols=3, size=6.6, suptitle="Level and map scale go together: more detail only where you are zoomed in")
# B2. the whole of Berlin at level 3, plain and colour-coded by level
for name, cols_, ttl in (("whole-berlin-level3", None, "Level 3 across the whole of Berlin (main + secondary + tertiary)"), ("whole-berlin-levels-coloured", {1: "#1f2326", 2: "#b5473a", 3: "#3f5f86"}, "Whole Berlin, levels colour-coded: level 1 black, level 2 red, level 3 blue")):
    fig, ax = plt.subplots(figsize=(14, 14.6), dpi=140, facecolor="#f3eedf"); panel(ax, 0, 0, 24000, 3, ttl, px=1750, colours=cols_)
    fig.tight_layout(); fig.savefig(ROOT / "renders" / f"{name}.png"); plt.close(fig); print("wrote", name)
# C. abstraction: raw vs simplified geometry at level 3
sheet("abstraction", [(cx, cy, 2000, 3, "Level 3, raw OSM geometry"), (cx, cy, 2000, 3, "Level 3, simplified (25 m tolerance)", 25.0), (cx, cy, 2000, 3, "Level 3, strongly simplified (70 m)", 70.0)], cols=3, size=6.2, suptitle="Geometry abstraction at the same level")
stats = {f"L{L}": {"classes": CUM(L), "km_whole_berlin": length_km(L)[0], "ways": length_km(L)[1]} for L in (1, 2, 3, 4)}
extra = {c: len(w) for c, w in D["roads"].items() if c in ("service", "footway", "path", "cycleway", "track", "steps")}
json.dump({"levels": stats, "never_drawn_way_counts": extra}, open(ROOT / "renders" / "stats.json", "w"), indent=1); print(json.dumps(stats, indent=1))

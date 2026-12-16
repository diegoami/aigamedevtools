#!/usr/bin/env python3
"""P11: how many map regions does each level need? Adaptive quadtree over the simplified road graph of levels 1..L:
a cell is split until it has at most NAMES unique street names and SEGS road segments (segments assigned to a cell by their midpoint; a street
crossing a boundary can appear in two regions, so name counts are slightly optimistic). Min cell 500 m. Cells with no roads are dropped.
Usage: python3 gen/regions.py <berlin.pkl>  -> renders/regions.json, renders/regions-level{1,2,3}.png"""
import json, pickle, sys, collections
from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from shapely.geometry import LineString
ROOT = Path(__file__).resolve().parent.parent
D = pickle.load(open(sys.argv[1], "rb")); LAT0, LON0 = 52.5208, 13.4094; KX, KY = 111320 * np.cos(np.radians(LAT0)), 110540
LEVELS = {1: ["motorway", "motorway_link", "trunk", "trunk_link", "primary", "primary_link"], 2: ["secondary", "secondary_link"], 3: ["tertiary", "tertiary_link"]}
CUM = lambda L: sum((LEVELS[i] for i in range(1, L + 1)), []); TOL = {1: 40.0, 2: 20.0, 3: 10.0}
BUDGETS = {"Cerea-sized (60 names, 1,000 segments)": (60, 1000), "Verona-sized (130 names, 2,700 segments)": (130, 2700), "Lower-Verona-sized (360 names, 6,900 segments)": (360, 6900)}   # the owner found both Verona maps unacceptable; Cerea (51 names, 583 roads) is the comfortable reference
def segments(L):
    mid, nm = [], []
    for c in CUM(L):
        for w, n in zip(D["roads"].get(c, []), D["names"].get(c, [])):
            a = np.asarray(w); xy = np.column_stack([(a[:, 0] - LON0) * KX, (a[:, 1] - LAT0) * KY])
            xy = np.asarray(LineString(xy).simplify(TOL[L]).coords) if len(xy) > 2 else xy
            for p, q in zip(xy[:-1], xy[1:]): mid.append(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)); nm.append(n or "")
    return np.array(mid), np.array(nm, dtype=object)
def split(mid, nm, box, idx, names_max, segs_max, out, min_size=500.0):
    sel = idx[(mid[idx, 0] >= box[0]) & (mid[idx, 0] < box[1]) & (mid[idx, 1] >= box[2]) & (mid[idx, 1] < box[3])]
    if len(sel) == 0: return
    n = len({x for x in nm[sel] if x}); w = box[1] - box[0]
    if (n <= names_max and len(sel) <= segs_max) or w / 2 < min_size: out.append((box, n, len(sel))); return
    mx, mz = (box[0] + box[1]) / 2, (box[2] + box[3]) / 2
    for b in ((box[0], mx, box[2], mz), (mx, box[1], box[2], mz), (box[0], mx, mz, box[3]), (mx, box[1], mz, box[3])): split(mid, nm, b, sel, names_max, segs_max, out, min_size)
res = {}
for L in (1, 2, 3):
    mid, nm = segments(L); res[f"L{L}"] = {"segments": int(len(mid)), "unique_names": len({x for x in nm if x}), "budgets": {}}
    ext = max(np.abs(mid).max(), 1) * 1.01; box0 = (-ext, ext, -ext, ext); allidx = np.arange(len(mid))
    for bname, (nmax, smax) in BUDGETS.items():
        cells = []; split(mid, nm, box0, allidx, nmax, smax, cells)
        names = [c[1] for c in cells]; segs = [c[2] for c in cells]
        res[f"L{L}"]["budgets"][bname] = {"regions": len(cells), "median_names": int(np.median(names)), "max_names": int(max(names)), "median_segments": int(np.median(segs)), "max_segments": int(max(segs)), "median_cell_km": round(float(np.median([(c[0][1] - c[0][0]) / 1000 for c in cells])), 1)}
        print(f"L{L} {bname}: {res[f'L{L}']['budgets'][bname]}")
        if bname.startswith("Cerea"):
            fig, ax = plt.subplots(figsize=(11, 11), dpi=110, facecolor="#f3eedf"); ax.set_facecolor("#e8dac1")
            ax.scatter(mid[:, 0], mid[:, 1], s=.6, c="#52535a", linewidths=0)
            for (b, n, s) in cells:
                ax.add_patch(Rectangle((b[0], b[2]), b[1] - b[0], b[3] - b[2], fill=False, ec="#b5473a", lw=1.1))
                if b[1] - b[0] >= 1500: ax.text((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, f"{n}", ha="center", va="center", fontsize=7, color="#b5473a")
            ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([]); ax.set_title(f"Level {L}: {len(cells)} regions at {bname}\n(numbers = street names in the region)", loc="left", fontsize=11)
            fig.tight_layout(); fig.savefig(ROOT / "renders" / f"regions-level{L}.png"); plt.close(fig)
json.dump(res, open(ROOT / "renders" / "regions.json", "w"), indent=1)

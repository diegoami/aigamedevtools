#!/usr/bin/env python3
"""P11: Berlin road levels vs cerea-vice's maps, same measures, same JSON style (nodes + road segments with names, no buildings).
Usage: python3 gen/compare_cerea.py <berlin.pkl> <path/to/cerea-vice>   -> renders/compare_cerea.json  (cerea-vice is only read)"""
import json, pickle, sys, collections
from pathlib import Path
import numpy as np
from shapely.geometry import LineString
ROOT = Path(__file__).resolve().parent.parent
D = pickle.load(open(sys.argv[1], "rb")); CV = Path(sys.argv[2])
LAT0, LON0 = 52.5208, 13.4094; KX, KY = 111320 * np.cos(np.radians(LAT0)), 110540
LEVELS = {1: ["motorway", "motorway_link", "trunk", "trunk_link", "primary", "primary_link"], 2: ["secondary", "secondary_link"], 3: ["tertiary", "tertiary_link"], 4: ["residential", "unclassified", "living_street"]}
CUM = lambda L: sum((LEVELS[i] for i in range(1, L + 1)), []); TOL = {1: 40.0, 2: 20.0, 3: 10.0, 4: 5.0}; COMP = {1: 20, 2: 10, 3: 5, 4: 2}
def graph_stats(segments):
    """segments: list of (x1, z1, x2, z2, name, cls). Returns counts in the same terms as a cerea-vice manifest."""
    ids = {}; deg = collections.Counter(); km = 0.0; names = set(); out_roads = []
    def nid(x, z):
        k = (round(x * 2), round(z * 2))
        if k not in ids: ids[k] = len(ids)
        return ids[k]
    for x1, z1, x2, z2, name, cls in segments:
        a, b = nid(x1, z1), nid(x2, z2)
        if a == b: continue
        deg[a] += 1; deg[b] += 1; km += np.hypot(x2 - x1, z2 - z1) / 1000
        if name: names.add(name)
        out_roads.append({"a": str(a), "b": str(b), "name": name or "", "roadClass": cls})
    nodes = [{"id": str(i), "x": round(k[0] / 2, 1), "z": round(k[1] / 2, 1)} for k, i in ids.items()]
    size_kb = len(json.dumps({"nodes": nodes, "roads": out_roads}, separators=(",", ":"), ensure_ascii=False).encode()) / 1024
    return {"nodes": len(nodes), "roads": len(out_roads), "junctions_deg3plus": sum(1 for v in deg.values() if v >= 3), "road_km": round(km, 1), "unique_names": len(names), "json_kb_nodes_roads_only": round(size_kb)}
out = {"cerea_vice": {}, "berlin": {}}
for name, rel in [("cerea", "public/maps/cerea.json"), ("verona", "public/maps/verona/manifest.json"), ("lower-verona", "public/maps/lower-verona/manifest.json")]:
    d = json.load(open(CV / rel)); nd = {n["id"]: n for n in d["nodes"]}
    segs = [(nd[r["a"]]["x"], nd[r["a"]]["z"], nd[r["b"]]["x"], nd[r["b"]]["z"], r.get("name"), r.get("roadClass")) for r in d["roads"] if r["a"] in nd and r["b"] in nd]
    st = graph_stats(segs); st["buildings"] = len(d.get("buildings", [])); st["manifest_kb_with_buildings"] = round((CV / rel).stat().st_size / 1024)
    out["cerea_vice"][name] = st
for L in (1, 2, 3, 4):
    segs = []
    for c in CUM(L):
        for w, nm in zip(D["roads"].get(c, []), D["names"].get(c, [])):
            a = np.asarray(w); xy = np.column_stack([(a[:, 0] - LON0) * KX, (a[:, 1] - LAT0) * KY])
            xy = np.asarray(LineString(xy).simplify(TOL[L]).coords) if len(xy) > 2 else xy
            for p, q in zip(xy[:-1], xy[1:]): segs.append((p[0], p[1], q[0], q[1], nm, c))
    st = graph_stats(segs); st["simplify_tolerance_m"] = TOL[L]; st["compression"] = f"1:{COMP[L]}"; st["in_game_road_km"] = round(st["road_km"] / COMP[L]); out["berlin"][f"L{L}"] = st; print("L", L, st)
for k, v in out["cerea_vice"].items(): print(k, v)
json.dump(out, open(ROOT / "renders" / "compare_cerea.json", "w"), indent=1, ensure_ascii=False)

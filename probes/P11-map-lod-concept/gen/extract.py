#!/usr/bin/env python3
"""P11: pull roads, rail and water out of a Geofabrik OSM extract into a compact pickle (lon/lat polylines by class).
Usage: python3 gen/extract.py <berlin.osm.pbf> <out.pkl>    (pyosmium)"""
import pickle, sys, collections
import osmium
roads = collections.defaultdict(list); names = collections.defaultdict(list); rail = []; water = []
fp = osmium.FileProcessor(sys.argv[1]).with_locations().with_filter(osmium.filter.KeyFilter('highway', 'railway', 'waterway'))
for o in fp:
    if not o.is_way(): continue
    try: pts = [(n.lon, n.lat) for n in o.nodes]
    except osmium.InvalidLocationError: continue
    if len(pts) < 2: continue
    t = o.tags
    if 'highway' in t: roads[t['highway']].append(pts); names[t['highway']].append(t.get('name'))
    elif t.get('railway') in ('rail', 'light_rail'): rail.append(pts)
    elif t.get('waterway') in ('river', 'canal'): water.append(pts)
pickle.dump({"roads": dict(roads), "names": dict(names), "rail": rail, "water": water}, open(sys.argv[2], "wb"))
print({k: len(v) for k, v in roads.items()}, "rail", len(rail), "water", len(water))

# P11 — Map levels of detail (concept, for validation)

- **Tool question (one sentence):** What should the game's free-roam Berlin look like at level 1 (only the main streets), level 2 (some side streets) and beyond, at different map scales, and how do we generate those levels from OSM without cerea-vice's impractical level of detail?
- **Game slot:** the pack's road graph, in several levels (data: abstracted graph JSON per level) for a free-roam town where the player first learns the main streets.
- **Date:** 2026-12-16
- **Status:** **CONCEPT, awaiting owner validation.** No generator yet; nothing here is a verdict. Requested by the owner ("establish the general idea first", Berlin data, not cerea-vice's detail, judged by side-by-side top-down renders).

Data: Geofabrik Berlin extract (100 MB, © OpenStreetMap contributors, ODbL), parsed locally. The extract and the intermediate pickle are **not committed**; only the renders, the stats and the scripts.

## The idea: three dials per level

1. **Road set (density).** Which OSM road classes exist. Level 1 = motorway, trunk, primary; each next level adds one tier. Service roads, footways, paths, cycleways, tracks and steps are never drawn (they are 90 % of the ways in Berlin: 119k service, 209k footway, 19k path ...).
2. **World scale (compression).** ETS2-style: the world is smaller than the real city; level 1 is the most compressed. Placeholder ratios below, to be validated.
3. **Geometry abstraction.** How faithful the geometry is. The renders show that plain line simplification barely changes the look (`renders/abstraction.png`); the abstraction that matters is merging Berlin's doubled dual-carriageway roads into one road, straightening junctions and keeping the graph connected. Not built yet.

| Level | Roads | New OSM classes | Real road km (all Berlin) | Ways | Proposed compression | Crossing Berlin (46 km real) | In-game road km |
| --- | --- | --- | ---: | ---: | --- | --- | ---: |
| 1 | main streets | motorway, trunk, primary | 621 | 6,930 | 1:20 | 2.3 km (~3 min at 50 km/h) | 31 km |
| 2 | + secondary | secondary | 1,619 | 23,457 | 1:10 | 4.6 km (~6 min at 50 km/h) | 162 km |
| 3 | + tertiary | tertiary | 2,265 | 34,202 | 1:5 | 9.2 km (~11 min at 50 km/h) | 453 km |
| 4 | + residential/local | residential, unclassified, living_street | 6,672 | 92,057 | 1:2 | 23.0 km (~28 min at 50 km/h) | 3,336 km |

The compression ratios and times are my placeholders (assumptions), not measurements; the road kilometres and way counts come from the extract.

## What the renders show

- `renders/levels-same-area.png`: the same 9 km of central Berlin at levels 1-4. Level 1 alone already carries the structure (the east-west axis through Siegessäule and Brandenburg Gate, the ring roads, the Spree); level 2 adds the connecting grid; level 4 is the dense neighbourhood fabric (across all of Berlin level 4 has about 11× the road length of level 1: 6,672 km against 621 km).
- `renders/scale-ladder.png`: whole city (level 1), inside the Ring (2), a district (3), a neighbourhood (4): detail grows only where the map is zoomed in.
- `renders/abstraction.png`: raw vs simplified geometry at level 3 (barely different; see dial 3).

## Open design questions for the owner

1. **What is a "level"?** A progression (the same city rebuilt denser each time the player advances) or level-of-detail while roaming (denser as you get close)? The wording "at level 1 you have only the main streets" suggests progression; the scale ladder suggests both.
2. **How many levels, and what else unlocks** besides roads (landmarks, people, traffic, signs)?
3. **Compression per level** (how long should crossing the city take at each level?).
4. **Navigation learning:** at level 1, do all main streets get names/signs? Do side streets added later get names?
5. **Abstraction priorities:** dual-carriageway merging, junction cleanup, keeping every kept road connected, anchoring landmark approaches.

## After validation (not started)

A generator from OSM to per-level graph JSON (pack data) with a connectivity/validation check and the same top-down renders as the test; tool question: LLM-written pipeline vs existing graph-simplification tools; later link with P6 (landmark sightlines).

## Recipe (concept renders)

```bash
cd probes/P11-map-lod-concept
curl -sSL -o berlin.osm.pbf https://download.geofabrik.de/europe/germany/berlin-latest.osm.pbf
python3 gen/extract.py berlin.osm.pbf berlin.pkl        # needs pyosmium
python3 gen/render.py berlin.pkl                        # needs numpy, matplotlib, shapely
```
Cost: $0 (public data, local).

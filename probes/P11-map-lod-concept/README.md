# P11 — Map levels of detail

- **Tool question (one sentence):** How should the free-roam Berlin be cut into levels (level 1 only the main streets, more side streets per level, different map scales) and into regions, so that streets stay findable and the data stays loadable, unlike cerea-vice's maps?
- **Game slot:** the pack's road graph in three levels, each split into regions (map sheets).
- **Date:** 2026-12-16
- **Status:** **concept validated by the owner; no generator built yet.** Owner decisions (2026-12-16): **levels 1-3 adopted, level 4 (residential/local streets) dropped as too much**; judged by side-by-side top-down renders; Berlin data, not cerea-vice's level of detail; maps must be split by part of town because big maps made streets impossible to find.

Data: Geofabrik Berlin extract (100 MB, © OpenStreetMap contributors, ODbL), parsed locally; the extract and intermediate files are not committed (renders, stats and scripts are). Cost $0.

## The levels (adopted)

| Level | Roads | OSM classes | Real road km (all Berlin) | Proposed compression | Crossing Berlin (46 km real) | In-game road km |
| --- | --- | --- | ---: | --- | --- | ---: |
| 1 | main streets | motorway, trunk, primary | 618 | 1:20 | 2.3 km (~3 min at 50 km/h) | 31 km |
| 2 | + secondary | secondary | 1,615 | 1:10 | 4.6 km (~6 min) | 162 km |
| 3 | + tertiary | tertiary | 2,262 | 1:5 | 9.2 km (~11 min) | 452 km |
| ~~4~~ | ~~+ residential/local~~ | dropped | 6,661 | ~~1:2~~ | | ~~3,331 km~~ |

Compression ratios and times are my placeholders (assumptions); kilometres come from the extract (roads simplified at 40/20/10 m). Service roads, footways, paths and cycleways are never drawn.

## How big is that, compared with cerea-vice? (data volume only)

Same measures, same style (nodes + road segments with names, no buildings). cerea-vice maps are real-scale (read-only, from `public/maps/`). Berlin is simplified at 40 m (L1), 20 m (L2) and 10 m (L3) so each polyline bend is a node, as in cerea-vice.

| Map | Road segments | Nodes | Junctions (3+) | Road km | Street names | Roads-only JSON | Buildings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| cerea-vice Cerea | 583 | 558 | 66 | 11 | 51 | 60 KB | 1,081 |
| cerea-vice Verona | 2,695 | 2,419 | 569 | 52 | 417 | 281 KB | 3,554 |
| cerea-vice Lower Verona | 6,870 | 5,402 | 1,829 | 149 | 361 | 690 KB | 9,795 |
| Berlin level 1 | 7,009 | 6,796 | 617 | 618 | 179 | 720 KB | not counted |
| Berlin level 2 | 23,790 | 22,411 | 2,525 | 1,615 | 727 | 2,530 KB | not counted |
| Berlin level 3 | 35,313 | 33,038 | 3,925 | 2,262 | 1,311 | 3,769 KB | not counted |
| Berlin level 4 (dropped) | 102,718 | 100,042 | 14,128 | 6,661 | 9,430 | 11,358 KB | not counted |

Reading:
- **Berlin level 1 alone already has as many road segments as Lower Verona** (7,009 vs 6,870) and 4× the kilometres, with fewer junctions (617 vs 1,829) and fewer names (179 vs 361). Level 2 is 3.5× and **level 3 is 5×** Lower Verona's segments (35,313), with 1,311 street names (3.6×) and 3.8 MB of roads-only JSON.
- Both Verona maps were unacceptable for the owner, and Verona is 4.6 times and Lower Verona 11.8 times Cerea's size in segments (2,695 and 6,870 against 583), so the whole of Berlin at any level is far beyond a single map. Even level 1 (7k segments) is at the size that already hurt.
- cerea-vice's own notes say its first limit is **street-name plates**: about 1 MiB of texture each with mipmaps (driver dependent), so 1,311 names would be about **1.3 GiB** if all were loaded at once, against about 130 MiB for the 130 names that worked in one town (`docs/REGION_SPIKE.md`, `docs/TILED_PROTOTYPE.md`).
- **Not measured:** buildings (Lower Verona's 9,795 buildings are probably as big a cost as the roads), draw calls, memory, frame time. This is a data-volume comparison, not a performance test; cerea-vice's docs themselves record no proof of a 60 fps budget on Windows.

## Splitting into regions

Adaptive square cells over the simplified road graph, split until a cell has at most N street names and M road segments (segments assigned by midpoint; a street crossing a border can appear in two regions). Because both Verona maps were unacceptable, the comfortable reference is **Cerea-sized** (51 names, 583 roads in cerea-vice).

| Budget per region | Cerea-sized (60 names, 1,000 segments) | Verona-sized (130, 2,700) | Lower-Verona-sized (360, 6,900) | Typical region at Cerea size |
| --- | ---: | ---: | ---: | --- |
| Level 1 | 29 | 7 | 4 | 5 names / 191 segments |
| Level 2 | 60 | 30 | 10 | 16 names / 347 segments |
| Level 3 | 98 | 39 | 19 | 19 names / 328 segments |

- Cerea-sized regions: **about 30 at level 1, 60 at level 2, 100 at level 3**; a typical level-3 region has 19 street names. Region count follows road density, not area: the centre needs many small cells, the outskirts a few large ones (`renders/regions-level3.png`).
- Distances: a level-3 region is about 3 km real (600 m in game at 1:5), so regions here are streaming/data cells; the player-facing atlas pages could be coarser (the Verona-sized column: about 40 at level 3).
- The right number depends on the budget the engine can really afford, which needs a measurement on the target machine; region borders should follow real boundaries (Ringbahn, Spree, districts), not squares.

## Renders

- `renders/whole-berlin-level3.png`: the whole of Berlin at level 3 (2,265 km of road, 34,202 ways).
- `renders/whole-berlin-levels-coloured.png`: the same, level 1 black, level 2 red, level 3 blue.
- `renders/levels-same-area.png`, `renders/scale-ladder.png`: three levels over the same 9 km, and whole city / inside the Ring / district.
- `renders/regions-level{1,2,3}.png`: the regions at Cerea size, numbers are street names per region.
- `renders/abstraction.png`: raw vs simplified geometry (barely different). The abstraction that matters, merging Berlin's doubled dual carriageways, is not built.
- `renders/concept-v1/`: the first four-level renders the owner saw (level 4 dropped afterwards).
- `renders/compare_cerea.json`, `regions.json`, `stats.json`: the numbers.

## Open design questions

1. **What is a level?** Progression (the same city rebuilt denser as the player advances) or level of detail while roaming? Not answered; "levels 1-3 good, level 4 dropped" settles the road sets only.
2. **What else unlocks** besides roads (landmarks, people, traffic, signs)?
3. **Compression per level:** confirm or change the placeholder 1:20 / 1:10 / 1:5.
4. **Navigation learning:** names for every level-1 street? names for added streets?
5. **Region borders:** follow Berlin's districts, rings and rivers; how many pages does the atlas have per level?
6. **Abstraction priorities:** dual-carriageway merging, junction cleanup, connectivity, landmark approaches.

## Next (after the owner's go)

A generator from OSM to per-level, per-region graph JSON (pack data) with a connectivity/validation check and the same renders; tool question: LLM-written pipeline vs existing graph-simplification tools; later link with P6 (landmark sightlines). Not started.

## Recipe

```bash
cd probes/P11-map-lod-concept
curl -sSL -o berlin.osm.pbf https://download.geofabrik.de/europe/germany/berlin-latest.osm.pbf
python3 gen/extract.py berlin.osm.pbf berlin.pkl                       # pyosmium
python3 gen/render.py berlin.pkl                                       # numpy, matplotlib, shapely
python3 gen/compare_cerea.py berlin.pkl /path/to/cerea-vice            # reads cerea-vice only
python3 gen/regions.py berlin.pkl
```

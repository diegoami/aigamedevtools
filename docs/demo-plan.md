# Berlin drive demo — plan (decisions of the owner, 2026-12-16, plus Claude's proposals)

**What it is:** a browser demo like cerea-vice, but not a game: a taxi drives itself on a fixed 10-minute tour along Berlin's central axis, past eleven landmarks, with brown landmark signs, blue street-name plates and a pop-up atlas map every few minutes. Deployed on GitHub Pages. Smaller in scope than cerea-vice by design.

**Not in scope:** player driving, missions, fares, saves, GPS, multiplayer. (cerea-vice's "no GPS, no route line" rule is relaxed only inside the atlas pop-up, which shows the car and the route so far, as decided.)

## Decisions (owner)

| Topic | Decision |
| --- | --- |
| Area | the central axis: Siegessäule, Brandenburger Tor, Unter den Linden, Alexanderplatz / Fernsehturm, with the Spree and the Tiergarten (about 6 × 6 km window) |
| Landmarks (11) | have: Fernsehturm, Brandenburger Tor, Siegessäule. New: Reichstag, Berliner Dom, Gedächtniskirche, Rotes Rathaus / Weltzeituhr, Potsdamer Platz (Sony Center roof), Holocaust-Mahnmal, Berlin Hauptbahnhof, Schloss Bellevue or Neue Nationalgalerie. **Two waves**: wave 1 = Fernsehturm, Brandenburger Tor, Siegessäule, Reichstag, Berliner Dom, Rotes Rathaus / Weltzeituhr; wave 2 = the other five |
| Landmark modelling | fal Hyper3D Low Poly for all new ones (~$0.25 each), and re-generate the Brandenburger Tor (currently too narrow) and Siegessäule that way |
| Driving | a fixed tour loop through all landmarks, about 10 minutes; the car is the Berlin taxi |
| Cameras | cockpit with dashboard like cerea-vice, chase camera, free look |
| Viewer controls | pause/resume, show the map now, switch camera, mute, speed x2/x4 |
| Map pop-up | atlas pages split into regions that follow the car (about 6-10 regions, at most ~60 street names each, borders along the Spree / Tiergarten / rail); shows street names, landmarks, the car and the route so far; every ~2 min for ~12 s and on arrival at each landmark |
| Signs | German style: brown tourist signs (Sehenswürdigkeiten) with arrow and name for landmarks, white-on-blue street-name plates; drawn in code, flat, palette-locked |
| Roads | P11 level 2 (main + secondary streets); levels 1-2 only drivable/drawn |
| Buildings | real OSM footprints, extruded, wearing the shipped P2 façade (palette variants), flat roofs |
| Street life | parked cars, moving traffic including BVG buses, pedestrians, props (trees, lamps, Litfaßsäulen, benches, bins) |
| Light | slow day cycle across the tour, starting in the morning; clouds (shipped arm A) |
| Sound | ambience loops after a "Start" click, no engine sound |
| Devices | desktop **and** recent phones/tablets; tested by the owner on a Windows PC with a discrete GPU and a laptop with integrated graphics (no phone/tablet testing available to the owner) |
| Hosting | new public repo `berlin-drive` under the owner's account, static site on GitHub Pages, assets fetched from the site |
| Code reuse | yes: selected cerea-vice modules (junction direction signs, street plates, district loading, town/region ideas), with attribution notes |
| Review | each milestone is deployed and the owner gets the live link |

## Claude's proposals (open, please correct)

- **World scale:** the real tour is about 12-15 km; compress the geometry by about 0.6-0.7 (as cerea-vice's region spike did) so a loop takes about 10 minutes at 50-60 km/h. To tune live.
- **Stack:** Vite + TypeScript + Three.js (the version cerea-vice uses), GitHub Actions build and deploy to Pages.
- **Data packs (static files next to the page):** per region: road graph JSON, street names, merged building geometry, prop placements; global: tour route, landmark list, sign rules. Derived map data is public under the **ODbL** with a `NOTICE.md` and an on-screen "© OpenStreetMap contributors" credit (cerea-vice's `docs/LICENSING.md` explains the obligations; I am not a lawyer).
- **Performance lessons from cerea-vice's own notes:** street-name plates in **one atlas texture** (not ~1 MiB per name), building geometry merged per region, props, vehicles and people **instanced**, region streaming with a fixed budget, quality tiers for phones (render scale, shadows off, density), no per-frame allocation. Headless tests here use a software renderer and cannot measure real frame rates, so budgets are checked in data volume and on the owner's two machines.
- **Autopilot:** tour waypoints along the road graph, curvature- and junction-aware speed, simple lane keeping; other traffic follows the graph with gap keeping.
- **Signs by rule:** landmark signs at junctions on the tour (pointing to landmarks within a few km, arrow + name + distance), street plates on corners.
- **Day cycle:** hour-dependent sun/hemisphere colour and intensity, sky gradient, fog, tinted clouds.
- **Code licence for the new repo:** the owner decides (cerea-vice has none); the map data stays ODbL either way.

## Milestones (each deployed, each reviewed live)

1. **M1 Roads, buildings, driving loop.** Level-2 road graph for the axis (the P11 generator: junction nodes, simplified geometry, dual carriageways merged, connected), OSM buildings with the façade, the taxi autopilot driving the loop, Pages deployment, ODbL notice. *Done when:* the loop runs end to end on the owner's two machines.
2. **M2 Landmarks (wave 1), signs, plates.** Six landmarks (fal), brown signs and blue plates by rule, street-name atlas texture. *Done when:* every landmark is passed, announced by a sign and readable.
3. **M3 Map, sound, light, controls, life.** Pop-up atlas by region, ambience, day cycle and clouds, the viewer controls, parked and moving traffic, pedestrians, props. *Done when:* a full 10-minute tour shows all of it and the owner can use every control.
4. **M4 Wave 2 landmarks, phones, polish.** Five more landmarks, quality tiers for phones and tablets, performance pass, credits page.

## Budget (external spend, estimate)

Eight new landmarks plus two re-generations via NB3 sheet + fal: about 10 × $0.25 = **$2.5**. Everything else is local or already generated (ambience loops, vehicles, props, clouds, people). The Stable Audio Open licence click (local, free) would replace the interim hosted loops.

## Risks (honest)

- **Scope is large for "smaller than cerea-vice":** OSM buildings + level-2 roads + eleven landmarks + traffic + people + phones + day cycle + atlas regions. Cuts that keep the idea: simple traffic (no overtaking), people only near landmarks, phone support only in M4, landmarks wave 2 last.
- **Performance is unproven:** cerea-vice's own docs record no 60 fps proof on Windows; Berlin at level 2 over 6 km is several times its Lower Verona map in road segments. Mitigation is architectural (atlas, merging, instancing, streaming) and measured on real machines each milestone.
- **The road-graph generator does not exist yet** (P11 is a concept); building and validating it (connectivity, dual carriageways, names) is the biggest part of M1.
- **Generated assets in a public demo:** licence terms of NB3 / fal outputs were never reviewed (the lab treated commercial use as out of scope); a public Pages demo is not selling, but the owner may want to review before wide sharing.
- **No testing on phones/tablets** by the owner: the mobile tier will be tuned blind in M4 (only headless emulation here).

## Status (2026-12-16): M1–M4 delivered, owner: "for now it is ok"

Live: https://diegoami.github.io/berlin-drive/ (repo `diegoami/berlin-drive`, MIT, map data ODbL). Tour: 8 stops, 14.4 km, about 12.5 min (owner kept it over the 10 min target). Wave-2 landmarks Hauptbahnhof, Schloss Bellevue and Gedächtniskirche are off-route (map, signs, skyline). Rotes Rathaus and Holocaust-Mahnmal are built in code.
Not verified: real-GPU frame rate (headless software renderer only), audio by ear, pedestrians by eye. Known improvements left: cockpit dashboard, local Stable Audio Open ambience (licence click pending), night, Gate/Hauptbahnhof/Bellevue placement against OSM footprints, region borders along the Spree/rail, Fernsehturm still about 200 m from the road.

# Street furniture and trees (P12, ship)

Ten Berlin props: `linden` (street tree), `pine`, `lamp` (Berlin street lamp), `litfass` (advertising column), `bench`, `bin` (orange BSR), `bus_shelter`, `bike_rack`, `traffic_light`, `ubahn_sign`. Real sizes and triangle counts in `props.json` (562-2,590 triangles each). Convention: metres, +Y up, origin on the ground at the footprint centre, flat-shaded vertex colours (linear, marked; see `assets/README.md`), 21-colour `palette.json`.

Provenance: NB3 three-view sheet → fal.ai Hyper3D Low Poly → palette bake, the recipe of [`skills/vehicle-from-three-view`](../../skills/vehicle-from-three-view/SKILL.md); details and the comparison with parametric props in [`probes/P12-street-furniture/`](../../probes/P12-street-furniture/README.md) (verdict **ship**, owner 2026-12-16).

Known weak spots: the bike rack's thin arches are fragile at this triangle count; the traffic-light pole came out cream instead of steel grey and the pine's bark orange (the palette lacks a steel grey and a reddish brown: add two colours and re-bake before relying on them); benches have not been checked for which way the seat faces. Licence terms not reviewed.

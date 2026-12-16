# Sky: clouds (P13, owner picked the parametric arm A)

Three low-poly cloud meshes (`cloud_cumulus`, `cloud_flat`, `cloud_small`, 256-688 triangles, see `clouds.json`), built in code by `probes/P13-sky-clouds/gen/clouds_a.py`. Use them **unlit** (`MeshBasicMaterial({vertexColors: true, fog: false})`, the colours already carry the shading), 150-800 m up, in clusters over the street axis, on top of the game's gradient sky (cerea-vice `World.ts` already paints that gradient by hour; it has no clouds). `preview-drive.png` shows the effect (A is the second panel).

Not done: tint by hour (warm undersides at late light), drift, density tuning for the level view. The alternatives (NB3 sprites, fal meshes, painted panorama) were rejected or optional; see [`probes/P13-sky-clouds/`](../../probes/P13-sky-clouds/README.md).

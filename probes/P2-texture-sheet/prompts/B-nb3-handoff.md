# P2 arm B (optional second option) — NB3 handoff for the owner

NB3 (gemini-nano-banana-3) needs a Google AI Studio API key, which this machine does not have, so the lab ran
arm B with local FLUX.2 [klein] instead. If you want NB3 in the comparison, run this in the Gemini app / AI Studio
(your Google subscription; no API spend), **text-to-image only, no reference image** (a reference with A's layout
is arm C's job):

Prompt (paste as is, ask for a 2:3 portrait image):

> Flat vector-style straight-on front elevation of a Berlin Gründerzeit apartment building façade, perfectly orthographic with no perspective, fills the whole frame edge to edge. Warm cream stucco upper walls, five storeys with four evenly spaced tall windows per floor, moulded window surrounds with triangular, segmental and flat lintels and small sill brackets, a joint cast-iron balcony on the second floor, storey bands, a dentil cornice, an ochre attic frieze with small attic windows, and a rusticated stone ground storey with three shopfronts with blank fascia boards and one carved doorway. Flat colours with crisp hard edges like a low-poly game texture. Limited palette: cream, ochre, stone brown, pale stucco highlights, dark blue-grey glass. No shading, no shadows, no gradients, no text, no people, no plants, no sky, no border.

1. Save the best result as `probes/P2-texture-sheet/outputs/B-nb3/raw.png`.
2. Post-process: `python3 gen/facade_b_post.py outputs/B-nb3/raw.png outputs/B-nb3/facade.png`
3. Render: `CHROME=<chrome-headless-shell> node fixture/capture.mjs B-nb3`
4. Note the model/version shown by the app, number of tries and any quota used in the README cost table.

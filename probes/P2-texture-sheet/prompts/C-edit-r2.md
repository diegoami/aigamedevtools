Use the image generation tool (GPT Image, edit mode, with the attached image `outputs/C/raw/ref-input.png` as the reference) to produce ONE edited image.

The attached image is a flat, front-on, orthographic elevation of one repeat of a Berlin Gründerzeit street façade (16 m wide x 24 m tall, portrait 2:3). It is a texture sheet for a low-poly, flat-shaded driving game. Its layout is fixed: four window axes, a stone ground storey with three shopfronts and one portal (door), four upper storeys with fixed window positions, a joint balcony across the two middle axes of the 2nd floor, a cornice, and an ochre attic frieze with small windows.

EDIT TASK: add the architectural character a real Gründerzeit façade has, restrainedly:
- ground storey ONLY: rusticated ashlar (offset courses, crisp joints) in the stone colours, moulded shopfront surrounds and pilasters, a carved portal surround with keystone or console brackets; leave the shop fascia boards blank (no text, no signs, no lettering)
- upper storeys: the wall field stays SMOOTH, PLAIN, FLAT cream stucco (#dcc8a6) with NO joints, NO ashlar lines, NO brick pattern, NO texture at all. All character comes from the mouldings: stucco window surrounds ("Ohrenfenster" ears), varied lintels and pediments per floor (triangular on the 1st, segmental on the 2nd, flat with keystone on the 3rd, plain on the 4th), sill brackets, moulded storey bands in lighter and darker stucco tones, the existing cast-iron balcony kept
- top: a deeper cornice with dentils and modillions, a plain frieze
- the vertical pilaster strip on the left and right edges must be NARROW (no wider than 1/60 of the image width on each edge) and exactly as in the reference; add no other vertical pilaster strips anywhere

HARD CONSTRAINTS (the result is checked by script):
1. Keep every window, door and shopfront opening in EXACTLY the same position, size and shape as in the reference. Do not add, remove or move openings. Do not alter the glass or door fills.
2. Keep the storey lines, the cornice height and the attic frieze at the same heights.
3. Keep a vertical pilaster strip centred on the left and right image edges, identical on both edges, so the sheet tiles seamlessly when repeated side by side.
4. FLAT unlit elevation. No perspective, no cast shadows, no ambient occlusion, no gradients, no photographic grain, no noise, no weathering, no lighting direction. Only flat fills with crisp hard edges and a few one-step relief tones, like a low-poly game texture drawn with a vector tool.
5. Use ONLY this palette: #dcc8a6 #ebdfc8 #bda987 #d2a878 #ca9680 #a08b72 #7d6b58 #e8dac1 #2f3d47 #4c5a62 #c7b99b #2b2a28 #463d35 #775a48 #e3c584 #c4beb2. The mood is warm cream stucco, ochre, stone and dark glass.
6. No text, no letters, no numbers, no signs, no people, no plants, no vehicles, no sky.
7. Output the full façade as a portrait 2:3 image with no border, margin, caption or frame.

AFTER generating: copy the generated file into the working directory as `outputs/C/raw/r2.png` (create nothing else, modify no other file) and print its pixel size. Report which model you are running as.

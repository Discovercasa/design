# PEC-CQ-01 — Kitchen island family, warm contemporary (carpintaria-cozinha)
- Seen in: REF-CQ-01 (main view, rounded wood end), REF-CQ-07 (stone-clad radius corner + fluted walnut face), REF-CQ-08 (waterfall Calacatta + walnut front + LED), REF-CQ-10 (walnut + green-stone waterfall end), REF-CQ-14 (cream waterfall + wood front + LED), REF-CQ-15 (waterfall marble + fluted oak face), REF-CQ-18 (monolithic stone block) · Style(s): contemporaneo-quente · Priority: A — the kitchen's focal piece in 7 of the folder's kitchens · Complexity: medium
- Recognisable design: no (generic custom joinery)

## Visual description
A heavy, calm block at worktop height in two materials — warm wood (walnut, mid oak) and a pale or veined stone — with one
softening gesture: a rounded end, a radius corner, or a waterfall edge. The seating side is often recessed under an overhang
and lit by a hidden LED that grazes a fluted or flat wood face.

## Geometry — silhouette, proportions, curves, thicknesses, edges and radii, structure, base / feet
- Variants (one parametric piece): (a) rounded end: half-cylinder end of radius = depth/2, top follows the radius (REF-CQ-01); (b) radius corner ≈ r 0,15–0,25 on the end panel, stone wraps the corner (REF-CQ-07); (c) waterfall: stone top turns down at one or both ends to the floor, wood front set back (REF-CQ-08/14/15); (d) wood body + stone waterfall end (REF-CQ-10); (e) monolith: stone on all visible faces (REF-CQ-18).
- Top visual thickness 4–6 cm (mitred edge) for waterfall/monolith; 3–4 cm with eased edge for (a).
- Seating overhang ≈ 25–30 cm (est.); recessed seating face; recessed plinth ≈ 8–10 cm high, 5–8 cm set back (a).
- Proportion: length ≈ 2,5–3,5 × depth; never a cube.

## Components and joints — parts, separate elements, visible joints, seams, hardware, material splits
- Top + waterfall panels (mitred 45° corners, veins continuous over the edge in (c)/(e)); body/carcass; seating face (flat veneer or fluted reeds ≈ 2–3 cm); plinth; LED groove under the overhang (≈ 2 cm, set back 3–5 cm from the edge); sink + tap; optional hob.
- Drawer fronts on the working side: handleless (push / grip channel) or slim brass pulls (REF-CQ-01).

## Materials (PBR, per component) — base colour HEX≈, roughness≈, metallic, relief / texture scale; texture source
- Walnut veneer: #5E4636–#6B4A33, r 0,4–0,5, m 0; vertical grain ≈ 1:1 scale, book-matched — to make from a reference (no walnut set in `_trabalho/assets/polyhaven/`; `red_oak_veneer` re-tinted only as a placeholder).
- Mid oak (REF-CQ-14/15): #7E5E44 / #A9865F, r 0,45 — `oak_veneer_01`.
- Stone: greige limestone/quartzite #BDB2A3, r 0,35–0,45; Calacatta #E9E2D8 veins #9C7A55, r 0,15–0,25; taupe veined marble #A89A88; cream marble #EADCC8 — `acg_Marble021` (re-tint per variant) or to make from a reference for dramatic veining.
- Fluted face: same wood, real geometry reeds (not only normal map) for the hero view.

## Dimensions — status: estimated
- Worktop height 0,90 (house standard); depth 0,90–1,10 incl. overhang; length 2,0–3,6 (est. from 3–4 stools at ≈ 0,55–0,60 centres in REF-CQ-01/07/14) · never shown as a product size.

## Must survive optimisation (web / AR)
- The softening edge (radius / waterfall); top thickness; the dark recess under the overhang and its light; vein continuity across the waterfall (bake it).

## Unknown — to interpret when modelling
- Working-side layout (drawers, dishwasher, bins) — not visible in most views; the inside of the radius end (storage or blind).

## Build notes
- Separate objects: top+waterfall, body, seating face, plinth, LED strip (emissive), sink, tap. Origin: floor, centre of the footprint. Parametric length/depth/variant. LOD: fluting as geometry in full, normal + baked AO in web/AR. AR budget ≈ 300–600 tris (catalogue `OBJ_KITCHEN_ISLAND` 300; fluting raises it). Collision: simple box.

# PEC-MN-01 — Low modular sofa on a recessed oak plinth (sofas-poltronas)
- Seen in: REF-MN-01 (main view), REF-MN-06, REF-MN-13, REF-MN-17, REF-MN-28, REF-MN-31 · Style(s): mediterraneo-natural (core) · Priority: A — the seating piece of the style: low, deep, block-like, "floating" · Complexity: medium
- Recognisable design: no (generic modular type)

## Visual description
A very low, deep sofa made of rectangular modules (seats, a chaise or a loose ottoman) with soft but squared cushions, in
ecru linen / cotton, set on a slightly recessed plinth (oak in REF-MN-01, same fabric in REF-MN-06) that leaves a dark
shadow line under the seats. L or U configurations; loose cushions in cream, ochre, mushroom.

## Geometry — silhouette, proportions, curves, thicknesses, edges and radii, structure, base / feet
- Seat modules ≈ 0,95–1,0 m deep, seat height ≈ 0,38–0,40 m, back cushions ≈ 0,25 m thick, back top ≈ 0,65–0,70 m.
- Arms (when present) block-like ≈ 0,20–0,25 m wide, same height as the back or lower.
- Edges: soft radius ≈ 3–5 cm on every cushion; slight crown on seat tops; fronts slightly bulged.
- Plinth recessed ≈ 5–8 cm from the front, ≈ 6–10 cm high.

## Components and joints
Plinth (oak or fabric-wrapped) · seat base per module · seat cushion · back cushion · optional arm block · loose scatter
cushions · optional ottoman module (same section, no back). Visible seams: piping-free welts on cushion edges (soft).

## Materials (PBR, per component)
- Upholstery: linen/cotton slub, #E6DCCC–#ECE3D5, roughness ≈ 0,9, fine weave normal; texture `rough_linen` (Poly Haven, tint ecru).
- Plinth: oak #B98A5A, roughness ≈ 0,55; `oak_veneer_01`.
- Accent cushions: ochre #B37843, mushroom #A48E73 (same linen texture).

## Dimensions — status: estimated
L-shape ≈ 3,2 m × 2,0–2,6 m (REF-MN-01, by the door height ≈ 2,1 m and the coffee table Ø ≈ 1,0 m); a 3-seat straight
version ≈ 2,4–2,8 m. Never a product's real size.

## Must survive optimisation (web / AR)
The low proportion, the plinth shadow gap, the soft cushion radii and the fabric creases at seat fronts.

## Unknown — to interpret when modelling
Back of the sofa (when free-standing), the module joints underneath, frame structure.

## Build notes
Each module a separate object (re-configurable); pivot at floor centre of the module; baked AO in the gap between seat
and back; LOD1 keeps cushion radii with fewer segments. AR budget ≈ 2 000–2 500 tris for an L (scale like OBJ_SOFA_3 1 800).
Collision: simple boxes per module.

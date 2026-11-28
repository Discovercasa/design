# PEC-BR-31 — Ceiling cove / LED slot (wall-washing) (arquitetura)
- Seen in: REF-BR-07 (main view), REF-BR-28, REF-BR-29, REF-BR-30 · Style(s): brutalista (urban / pure) · Priority: A — the signature brutalist light move: a warm line that washes textured walls · Complexity: low
- Recognisable design: no

## Visual description
A hidden LED in a recessed slot where the ceiling meets a wall (perimeter cove), washing the wall down; variants run along a window head, under a stair landing soffit, or vertically at the joint of two materials.

## Geometry — silhouette, proportions, curves, thicknesses, edges and radii, structure, base / feet
- Slot ≈ 5–10 cm wide × 8–12 cm deep along the wall, ≈ 5–10 cm off the wall face.
- Light strongest at the top, fading over ≈ 0,8–1,2 m (REF-BR-07, REF-BR-30).
- Vertical variant: full-height slot ≈ 2–3 cm at a concrete/oak joint (REF-BR-28).

## Components and joints
- Pladur ceiling with a shadow-gap/cove profile; LED strip in an aluminium channel aimed at the wall.
- No visible fitting from normal eye height.

## Materials (PBR, per component)
- Emissive 2700 K line (2400 K for evening drama).
- The washed wall: concrete with strong normal/roughness detail (`brushed_concrete` + tie-hole mask) — without texture the wash reads as a painted gradient.

## Dimensions — status: estimated (never the real size of a product)
Estimated; the slot is architecture — adapt to each ceiling. MÉDIA.

## Must survive optimisation (web / AR)
- Gradient on the wall and the invisible source.
- Same colour temperature for all coves in one room.

## Unknown — to interpret when modelling
- Exact recess depth vs the ceiling build-up in each house (check the Pladur ceiling and roof zone).

## Build notes
- Model the recess in the ceiling object; place a line/area light inside aimed at the wall.
- AR: geometry ≈ 20 tris; bake the wash into the wall lightmap (no real-time lights in AR).

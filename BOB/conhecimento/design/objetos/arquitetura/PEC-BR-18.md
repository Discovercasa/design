# PEC-BR-18 — Recessed wall niches (lit) (arquitetura)
- Seen in: REF-BR-10 (main view), REF-BR-04, REF-BR-11 · Style(s): brutalista (soft / spa) · Priority: B — storage and light carved into the wall; repeats in bathrooms and living rooms · Complexity: low
- Recognisable design: no

## Visual description
Recessed niches in a mineral wall — arched or rectangular in showers, tall vertical bays with thick oak shelves beside a vanity, or tall display niches in living rooms — lit by a hidden warm LED at the head or in the side reveals.

## Geometry — silhouette, proportions, curves, thicknesses, edges and radii, structure, base / feet
- Shower niche ≈ 0,40 × 0,35 m (rect.) or ≈ 0,35 × 0,60 m (arched, semicircular head), depth ≈ 0,12–0,15 m.
- Vanity side bays ≈ 0,40 wide × 2,2–2,3 m high, depth ≈ 0,25–0,30 m, shelves ≈ 5 cm oak every ≈ 0,35–0,45 m.
- Display niches (REF-BR-11) ≈ 0,5 × 2,0 m, depth ≈ 0,30 m.
- Inner corners slightly rounded; same finish inside.

## Components and joints
- Box framed between studs (clear width ≤ stud spacing) or built in a service wall.
- LED profile recessed at the niche head (or vertically in the front reveals) behind a lip; waterproofing continuous in wet zones.

## Materials (PBR, per component)
- Microcement/tadelakt: base #B5A894≈ (sand) or #B3A693≈, roughness ≈ 0,75; texture: `beige_wall_001` / `painted_plaster_wall` or make.
- Shelves: rough oak #6A5340≈, roughness ≈ 0,7; texture `oak_wood_planks` (Poly Haven).
- LED: 2700 K emissive strip, hidden.

## Dimensions — status: estimated (never the real size of a product)
Estimated from tapware, bottles and the vanity height; MÉDIA.

## Must survive optimisation (web / AR)
- Recess depth with real shadow; the warm glow gradient inside.
- Hidden source (never show the strip dots).

## Unknown — to interpret when modelling
- Exact LED position (head vs reveals) per niche; drainage slope of shower niches.

## Build notes
- Architecture: boolean recesses in the wall object; LED as a line light inside.
- AR: ≈ 50–100 tris per niche; bake the glow into a lightmap for AR.
- TEC: IP-rated LED in wet zones; niches only where studs allow.

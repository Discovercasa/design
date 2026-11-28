# PEC-MN-07 — Ceiling-perimeter cove / shadow-gap LED, grazing (arquitetura)
- Seen in: REF-MN-21 (main view, ceiling + vertical edge of a stone wall), REF-MN-01, -15, -18, -30, -33 · Style(s): mediterraneo-natural (core lighting system) · Priority: A — makes plaster and stone textures glow; the style's key artificial light · Complexity: low
- Recognisable design: no (architecture / lighting detail)

## Visual description
A recess at the wall–ceiling junction (shadow gap or small cove) hiding a warm LED strip that grazes down the wall, giving
a bright band under the ceiling that fades downwards and reveals the texture of plaster, travertine, glossy tile or rough
stone. Variant: a vertical slot at the edge of a feature wall (REF-MN-21).

## Geometry
Shadow gap ≈ 5–8 cm wide × 5–10 cm deep in the Pladur ceiling, LED ≈ 3–5 cm from the wall face; or a dropped cove lip
≈ 10 cm. Vertical slot ≈ 3–5 cm wide.

## Components and joints
Ceiling gap/cove · aluminium profile with diffuser · LED strip 2700 K · driver (accessible).

## Materials (PBR)
Plaster as the ceiling; emissive 2700 K strip; the wall below needs a real roughness/normal map — the effect is in the wall.

## Dimensions — status: estimated
From the band width and falloff in the images.

## Must survive optimisation
The gradient (bright at the top, fading in ≈ 0,8–1,2 m) — a uniform glow looks fake.

## Unknown
Profile brand (none — choose in the project).

## Build notes
Part of the ceiling/wall mesh; emissive strip + line/area light close to the wall; AR: bake the gradient into the wall's
lightmap if real-time lights are limited.

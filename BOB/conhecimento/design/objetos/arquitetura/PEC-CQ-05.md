# PEC-CQ-05 — Perimeter / tray ceiling step with hidden LED cove (arquitetura)
- Seen in: REF-CQ-08 (main view, built photo), REF-CQ-01, REF-CQ-05, REF-CQ-11, REF-CQ-13, REF-CQ-14, REF-CQ-15, REF-CQ-26, REF-CQ-31 · Style(s): contemporaneo-quente · Priority: A — the folder's most repeated lighting device (9 images) · Complexity: low
- Recognisable design: no

## Visual description
A false-ceiling step that creates a continuous warm line of light: either a raised central field with LED in the step
(tray, REF-CQ-01/14/15), a lowered perimeter band whose edge carries the LED (REF-CQ-08/31), or an LED line at the
ceiling–wall junction washing the wall (REF-CQ-05/11/26). Variant: a thin black shadow reveal around a tray (REF-CQ-13/19).

## Geometry
- Step height 10–15 cm (enough at a 2,50 pé direito; keep ≥ 2,40 under the lowered band — RGEU).
- Cove type A (up-light): open slot ≈ 10–15 cm wide in the lower band, LED on the slot floor ≈ 5 cm back, lights the higher ceiling.
- Type B (wall-wash): slot ≈ 5–8 cm at the wall, LED aimed down, ≈ 5 cm from the wall.
- Type C (shadow reveal): 1–2 cm black recessed reveal, no light.
- Band width 0,40–0,80 around the perimeter or along one wall only.

## Components and joints
- Plasterboard band (lower level), step face, slot/lip, LED strip (emissive), optional aluminium profile; downlights in the band (pairs in REF-CQ-08).

## Materials (PBR, per component)
- Ceiling paint: warm white #E6DED3–#E9E3DA, r 0,85–0,9 — `painted_plaster_wall` (fine) or flat.
- LED: emissive 2700 K (2700–3000), strength so the gradient fades within ≈ 40–60 cm.
- Reveal: black matte #1A1A1A.

## Dimensions — status: estimated (geometry from the photos; step and slot are our general practice)

## Must survive optimisation (web / AR)
- The gradient on the ceiling/wall (bake it); the line must never appear as a bright stripe on the surface itself.

## Unknown — to interpret when modelling
- Exact slot geometry in each image (hidden) — interpret per room.

## Build notes
- Model as part of the room shell (not furniture); LED as an emissive strip inside the slot, plus an area light for Cycles. In real-time: baked lightmap. Coordinate with curtain pockets (PEC-CQ-28) and the 0,20 estore box over windows (`sistema-construtivo.md`). AR: not needed (architecture).

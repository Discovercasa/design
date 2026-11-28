# Lighting library (cross-style synthesis)
Version 1 · 2026-11-28 · status: rascunho (para revisão do utilizador) · Written by `designer-interiores` from §8 and the
lighting extracts (L-lines) of the four style sheets in `../estilos/`, with the LED object sheets PEC-BR-31, PEC-CQ-05,
PEC-MN-07 and PEC-NC-22 (`../objetos/arquitetura/`). Guidelines, not rules.

**How to read.** `BR-07` = REF-BR-07 (brutalista); CQ contemporâneo quente; MN mediterrâneo natural; NC nórdico claro.
Confidence ALTA / MÉDIA / BAIXA. All dimensions, K and intensities are **estimates read from images** (most of them AI
renders) or general practice — labelled; never product data. Tags [EST] [REC] [CTX] [TEC]. The rulebook's general light
chapter is `../06-luz-styling.md`; realism and Blender/Unreal parity `../07-realismo-digital.md`.

## 1. Principles (cross-style)
1. [EST] **One warm temperature for all artificial light: 2700 K by default** — BR §8, CQ-01/05/07/08/26, MN-18/23,
   NC §8 — ALTA. Ranges seen: NC 2400–3000 K; CQ 3000 K for task downlights; BR 2200–2400 K for evening drama; MN visible
   "jewel" lamps 2200–2700 K. **Contradiction kept with context**: 2200 K as the ambient of a whole room reads artificial
   (CQ-20, the outlier), while 2200–2400 K is right for visible filament / flame-like jewels and dark evening scenes
   (BR-03/15/24, MN-19). Never mix warm and cool whites inside (CQ §12, MN §12, NC §12).
2. [EST] **Hidden source, visible effect**: light belongs on vertical textured surfaces (walls, splashes, curtains, niche
   backs); the fitting is never seen from normal eye height — ALTA in all four (BR-07, CQ-05, MN-01, NC-05). A bright line
   on a surface is an LED only with a falloff on what it washes; otherwise "possible LED or reflection — BAIXA" (skill rule).
3. [TEC] **Never graze flat paint**: a wash on a flat wall reads as a painted gradient; give the lit wall texture (plaster
   cloud, concrete pores, slats, fluting, stone) — CQ T3 (CQ-02/11/13), PEC-BR-31, PEC-MN-07, NC §12 — ALTA.
4. [EST] **No downlight grid as the main light**; downlights only as sparse fill — NC §8 (every image that has them), CQ
   (sparse trimless, pairs in a band: CQ-08), MN-04/11 (flat even light = the generic catalogue look) — ALTA.
5. [EST] **2–3 fixture families per space, one decorative "jewel" per zone** — BR-27 shows the excess; NC §8; MN L6 — MÉDIA.
6. [EST] **Warm inside, cooler outside is intentional** (dusk, snow, daylight 5500–6500 K against 2700 K) — BR-03/04/07/35,
   CQ-08/25/34, MN-01/03 — ALTA. The alternative is all-warm golden hour (BR-17/26, MN L5).
7. [EST] **Light builds depth**: a lit back zone (kitchen alcove, niche, curtain) pulls the eye through an open plan —
   NC-03/04/30, BR-03/05 (backlit shelves), MN-09/16 (axis ended by light) — ALTA. Pools at different heights zone a large
   room (BR-27, MN-02/06, NC §15) — MÉDIA.
8. [REC] **Stack the lines on one wall** rather than spreading them: ceiling line + top of unit + under unit (CQ-05/11/26 P5)
   — ALTA.

## 2. Hidden LED systems — rebuildable recipes
For each: where · geometry and offsets · aim · K · intensity (relative) · REF · conf. Then how to build it in Pladur and in
Blender / Unreal. General practice for the strips themselves (not from the images): continuous dot-free strip in an
aluminium profile with an opal diffuser; driver accessible; IP rating for wet zones as the rules require [TEC, B2].

| # | System | Where exactly | Geometry, offsets | Aim | K≈ | Int.≈ | REF (styles) | Conf. |
|---|---|---|---|---|---|---|---|---|
| R1 | **Perimeter wall-wash slot** (shadow gap / cove at the wall) | ceiling–wall junction along the textured wall (feature, bed, TV, stone wall), full length; may turn along a window head (BR-07) | slot 4–8 cm wide (BR up to 10), 5–12 cm deep; LED **≈ 5 cm** off the wall face (MN 3–5, NC ≈ 5, BR 5–10) | down the wall | 2700 (2400 for evening drama) | medium — the room's identity | BR-07/28/29/30; CQ-05/11/26 (type B); MN-01/15/18/21/33; NC-05/13 | ALTA |
| R2 | **Ceiling step / tray cove** (up-light) | raised central field or lowered perimeter band, all round or one wall | step 10–15 cm; band 0,40–0,80 wide; LED on the slot floor 5–8 cm back from the lip | up into the higher ceiling | 2700 (–3000) | medium; gradient fades in 40–60 cm | CQ-01/08/14/15/31 (PEC-CQ-05); NC-13/17/19/26/35 (PEC-NC-22) | ALTA |
| R2c | Shadow reveal (no light) | around a tray | 1–2 cm black recessed reveal | — | — | — | CQ-13/19 | MÉDIA |
| R3 | **Curtain pocket wash** | ceiling pocket over the curtain track, window wall | pocket ≈ 15 × 15 cm; LED at the top front of the pocket | down the curtain folds | 2700 | low-medium | CQ-08/23/26/35/36; NC-26 | ALTA |
| R4 | **Under-cabinet / under-shelf splash graze** | front underside of wall units, open shelves or an overhead volume, **0,45–0,75 m** above the worktop | strip at the front edge, set back 1–2 cm behind the lip | back and down onto the splash (≈ 30–45°) | 2700–3000 | medium | BR-13/24/32/35; CQ-01/07/11/15/24; MN-02/15/31; NC-04/11/14/32 (11 NC images) | ALTA |
| R5 | **Underglow of floating pieces** (toe-kick, plinth, bench, vanity, TV unit) | under the front lip of islands, floating benches (lip at 0,35–0,45 m), vanities, TV units | recess ≥ 5 cm (NC-32); strip 3–5 cm back from the front | down to the floor → glow line, the piece floats | 2700 | low-medium | CQ-05/07/08/11/14/22/28/30; BR-15; MN-03/23; NC-21/27/32/33 | ALTA |
| R6 | **Floating unit up + down** (TV wall) | behind the top edge of the unit + under it (R5) | strip on the back edge of the top, 2–3 cm off the wall | up the wall / down to the floor | 2700 | medium / low | CQ-05/11 (L4) | ALTA |
| R7 | **Lit niche** | niche head (front edge) or the front reveals; one strip per shelf in shelf niches | niche 12–15 cm deep in a lining (BR §14) or between studs | down/back onto the niche back and objects | 2700 | low | BR-04/10/15; CQ-03/11/17/30; MN-06/09/17/23/28/33; NC-17/21/31/33/36/37 | ALTA |
| R8 | **Backlit / halo mirror** | behind the bathroom mirror | mirror stood off the wall ≈ 2–4 cm (general practice) | halo onto tile/plaster | 2700 | low-medium | BR-10; CQ-03/22/28/29/30; MN-03/18/23; NC-27/33 | ALTA |
| R9 | **Headboard band / ledge / panelling cap** | top of a headboard band, a built ledge at 0,5 or 1,1 m, or the cap of half-height panelling (≈ 1,1 m) | strip in a recess on the top face | up the wall (grazing plaster) | 2700 | low-medium | BR-05/30 (L2); CQ-16/23/26 (L5); NC-22 | ALTA |
| R10 | **Backlit shelving** | back of open bays | strip on the bay's back edges or behind a panel | onto the wall behind → silhouettes | 2700 | low | BR-03/05 (L6); NC-31/37 | MÉDIA |
| R11 | **Island overhang graze** | under the worktop overhang of an island | strip under the overhang, 2–3 cm in | down the fluted/flat wood face | 2700 | low-medium | CQ-07/08/14 (L3) | ALTA (CQ) |
| R12 | **Vertical light slot** | at a material joint or a feature-wall edge, full height | slot 2–5 cm wide | along the adjoining wall | 2700 | low | BR-28; MN-21; CQ-36 | MÉDIA |
| R13 | Stair soffit / step lights | under a landing, in stair walls | recessed | onto treads / the soffit | 2700 | low | BR-29; MN-09 | MÉDIA |
| R14 | Skylight wash | roof slot over a wall | — | down the wall | daylight | — | BR-04/25 (L10) | MÉDIA, [CTX] roof |

**Falloff targets** (what makes it read real, ALTA): R1 bright at the top, fading in ≈ 0,8–1,2 m (BR-07, MN-01/21,
PEC-BR-31, PEC-MN-07); R2 fades in ≈ 40–60 cm across the ceiling; R4 fades across the splash height; R5 a soft line on the
floor ≤ ≈ 30 cm deep. A uniform glow or a hard stripe on the surface itself looks fake (PEC-MN-07, PEC-CQ-05).

### 2.1 Building it in Pladur (our false ceiling and linings) [TEC — check with `mestre-construtor` before showing as buildable]
- **R1 slot**: the ceiling board stops 5–8 cm short of the wall; a vertical return (board or a shadow-gap profile) forms the
  slot 8–12 cm deep; the strip's profile is fixed to the return, facing the wall. Needs that depth in the ceiling void (ceiling
  wool, joists — per house).
- **R2 tray**: a lowered band 10–15 cm on furring channels, an open lip on the inside edge; at the default pé direito 2,50
  keep **≥ 2,40 clear under the band** (RGEU art. 65.º, `../../construcao-madeira.md`); at 2,40 use R1 (costs no height).
- **R3 pocket**: a 15 × 15 cm recess along the window wall; coordinate with the window's estore box (`../../metodo/03-vaos-topo-paredes.md`).
- **R7 niche**: in a furred-out lining or between studs of an interior wall; not in external walls without the method
  (insulation, vapour control) — BR §17, CQ §17, NC §17.
- **R5/R6/R8/R9**: the light is in the joinery, but the floating pieces need **blocking in the wall panels** planned before
  module fabrication (BR §17, CQ §17, MN §17) — open item in `../10-discovercasa.md` §6.

### 2.2 Building it in Blender and Unreal (same look in both, `../07-realismo-digital.md`)
- **Geometry first**: model the slot, lip, recess or stand-off as part of the room shell (not furniture) — PEC-CQ-05,
  PEC-MN-07. The emitter is never visible from the camera positions.
- **Blender (Cycles)**: a thin emissive strip (1–2 cm) inside the slot for the visible glow + a rectangular **area light**
  of the run's length × 2 cm, rotated to the system's aim, for clean sampling; Spread ≈ 60–120° to soften; same K on every
  emitter of the room (set by blackbody/colour, not by tinting the wall). Calibrate strength by exposure — start where the
  brightest part of the wash sits about one stop below a daylight-lit wall and the falloff matches the targets above
  (starting point, not a measurement — BAIXA). **The lit wall needs real roughness/normal detail** or the gradient reads painted.
- **Unreal**: a **Rect Light** per run (Source Width = run length, Source Height 1–2 cm, Barn Door 45–70° to stop spill),
  or the emissive mesh for Lumen when the run is short; static/baked for the web and AR versions.
- **Web 3D, AR, VR**: bake the gradients into the wall/ceiling lightmaps — zero real-time lights, near-zero AR cost
  (PEC-NC-22, PEC-BR-31). The gradient must survive baking (check resolution on the lit wall).

## 3. Architectural lighting (visible, part of the building)
- **Trimless downlights as fill only**, 3000 K allowed for task; pairs in the lowered band (CQ-08) — ALTA (CQ, NC).
- **Raw ceilings get surface or suspended fixtures** (black tracks on rods aligned with beams, cylinder spots, surface
  squares) — BR-14/17/18/22/34 (L11) — MÉDIA. [CTX] **Contradiction kept**: brutalista avoids recessed downlights because
  its ceilings read as raw concrete; CQ and NC use recessed trimless fill in Pladur. Every DiscoverCasa ceiling is Pladur,
  so both are possible: choose by the look of the ceiling (concrete-effect → tracks; plaster/warm white → trimless).
- Timber ceilings stay clean: light from coves, walls and pendants, no spots in the boards (NC-08) — MÉDIA.

## 4. Decorative lighting (the "jewels")
| Family | REF (styles) | Where / how high | Conf. |
|---|---|---|---|
| Woven natural-fibre pendants (rattan, seagrass, paper cord), filament bulbs | MN 13 sheets (PEC-MN-02/31), NC-02/07/10/23/25/34 (PEC-NC-07), BR-01 | over tables and islands, 0,75–0,85 m above the top (MN-02 sheet; rulebook 75–90 cm) | ALTA |
| Paper / linen lanterns, pleated linen flush lights | CQ-06/13/21/34; NC (PEC-NC-10, NC-31); MN-26 (PEC-MN-59) | dining, bedrooms; flush version for low rooms (MN-26) | ALTA |
| Plaster / stone domes and hourglasses | MN-02 (PEC-MN-11), MN-05 (PEC-MN-26); NC-36 domes | over islands and tables, in 3s | MÉDIA |
| Opal / alabaster globes and sconces | NC-04/05/15/28 (PEC-NC-02); MN-22 (PEC-MN-57); BR-32/36 clear globes | vanities at ≈ 1,6–1,7 m (BR L7); clusters over tables | ALTA |
| Brass pendants, linear and multi-light, halo chandeliers | CQ-01/03/07/15; NC-05/15/21/26/32 (PEC-NC-21, PEC-NC-54) | V1 dark luxe, NC neutral luxe; **avoid** in the MN shell (MN-04/11 sputnik) — contradiction kept | MÉDIA |
| Organic pebble / petal / wave pendants | NC-13/14/22 (PEC-NC-51/52/58); CQ-36 | ONE organic piece per room (NC §6) | MÉDIA |
| Slim pendants at the bed edges | BR-05/30; NC-17/19/36 at ≈ 1,2–1,4 m from the floor; CQ-35 | instead of bedside lamps in small rooms | ALTA |
| Halo / stone wall sconces | CQ-16/23/26; BR-33 (PEC-BR-81) | bed walls, vanities | MÉDIA |
| Arc and lantern floor lamps, table lamps | BR (PEC-BR C); CQ-09/12/21/32/34; MN-22; NC-03/09/35 | living corners; evening lamps-only scenes | ALTA |
| Flames: fireplace, candles | BR-03/11/17; CQ-12/24; MN-17/28; NC-03/35 | evening; fireplaces need clearances to timber [B2] | ALTA |
- [REC] Proportions: a linear pendant ≈ 40–60 % of the table/island length (CQ P3 ≈ 60 %, MN-19/24); pendants in 3s at
  staggered heights (MN-19/24); one sculptural pendant on the axis of a round/oval table (CQ-06/21/33/34) — ALTA/MÉDIA.

## 5. Day vs evening
**Day** (the sales image of every style):
- D1 **Low warm sun + leaf gobo** (dappled shadows from an olive/tree outside) — sun ≈ 3300–4500 K look (MN L5 ≈ 3500 K),
  elevation ≈ 10–25° (BR L8) — MN-03/06/09/21/22/23/24/27/35; CQ-03/04/06/21/24/27/33; NC-02/07/11/14/31; BR-02/17/26 — ALTA.
- D2 **Sun line**: a sharp-shadowed sun patch crossing a plain textured wall — BR-23 (L9) — ALTA; keep one wall plain for it.
- D3 **Soft diffuse through ceiling-hung sheers** — NC-02/09/29/30; MN-01/16/26; CQ-08/23/26 — ALTA.
- D4 **Cool daylight + warm hidden lines** (5500–6500 K outside, 2700 K lines on, low) — BR-03/04/07/35; MN-01/03 — ALTA.
- [REC] In a day scene the hidden lines may stay on at low strength (MN-01, BR-07); decorative lamps off or barely on.
  Daylight outside with table lamps at full is the image-level error seen in our own renders (`../10-discovercasa.md` §7).
- [TEC] AI references over-idealise (perfect sun patches, impossible reflections — NC §20): follow physics, not the effect.

**Evening**:
- E1 **Layers, no ceiling light**: hidden lines + one jewel per zone + table/floor lamps + candles — CQ-09/34 (L8),
  NC-03, BR-03/11/17 — ALTA.
- E2 **Blue hour / snow outside**: the cool exterior makes the interior read warmer — CQ-08/25/34; BR-03 — ALTA.
- E3 **Dark luxe**: very dark envelope, warm lines and statement soft furniture — BR-15/24; CQ V1 (07/08/12/24) — MÉDIA;
  fine for media rooms and evening looks (BR §12 exception).

## 6. Combinations per room (starting points)
| Room | Day | Evening (layers, all 2700 K) | REF | Conf. |
|---|---|---|---|---|
| Living | D1 or D3; sun line on the feature wall | R1 on the feature/TV wall + R6 TV unit up/down + one floor or table lamp + one jewel; lamps-only variant | CQ-05/11/26; BR-07/23; MN-01/21; NC-03/05 | ALTA |
| Kitchen | D1 raking the worktop and splash | R4 under-cabinet graze on a textured splash + R5 toe-kick + R11 overhang (if fluted) + 2–3 pendants or one linear (40–60 %) + optional R1/R2 | BR-13/24/35; CQ-01/07/08/14; MN-02/15/31; NC-04/11/14/32 | ALTA |
| Dining | D1 through sheers / tree gobo | one sculptural or woven pendant 0,75–0,85 above the top + R1 on one wall + candles; table set (NC-35) | CQ-06/21/33/34; MN-07/19; NC-05/13/35 | ALTA |
| Bedroom | D3 sheers; D2 sun line | R9 headboard band/ledge + bedside pendants (1,2–1,4 m) or halo sconces + R1/R2 cove + R3 curtain pocket | BR-05/30; CQ-16/23/26/35; NC-17/19/22/26 | ALTA |
| Bathroom | D1/D4 (window or skylight) | R8 halo mirror + R7 lit niche (IP-rated) + R5 under-vanity + R1 slot grazing the shower wall; or two sconces at 1,6–1,7 m | BR-04/10; CQ-03/17/22/28/29/30; MN-03/18/23; NC-21/27/33 | ALTA |
| Hall / corridor | a window or light at the end of the axis | R7 niche or one vessel lit + R13 step lights; runner | MN-09/16; BR-29 | MÉDIA |

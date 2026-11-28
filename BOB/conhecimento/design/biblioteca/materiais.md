# Materials library (cross-style synthesis)
Version 1 · 2026-11-28 · status: rascunho (para revisão do utilizador) · Written by the agent `designer-interiores` from the
«Library extracts» and §3–5 of the four style sheets (`../estilos/brutalista.md`, `contemporaneo-quente.md`,
`mediterraneo-natural.md`, `nordico-claro.md`), checked against the REF sheets where a claim was doubtful.
Guidelines, not rules: break any line when the result is better and say why.

**How to read.** REF ids are shortened: `BR-03` = REF-BR-03 (brutalista), `CQ-` contemporâneo quente, `MN-` mediterrâneo
natural, `NC-` nórdico claro (NC-20 = MN-22, same image). Confidence ALTA / MÉDIA / BAIXA as in the skill. HEX≈ are photo
colours, never measurements; roughness≈ is a PBR starting value. Tags: [EST] aesthetic · [REC] recommended practice ·
[CTX] depends on the project · [TEC] technical. Texture source: a set in the local Poly Haven library
`_trabalho/assets/polyhaven/` (folder name) or **make** = make from a reference (`07-realismo-digital.md` §12.4).
Corrections to the style sheets: `walnut_veneer` (4K) **is** in the local library (downloaded 2026-11-27 for the extending
table — CQ §4 says there is none); `marble_01` is a stone paving with joints, **not for slab tops** (`10-discovercasa.md` §3)
— for marble/quartz slabs use `acg_Marble021` (ambientCG, 4K) re-tinted (the sheets were corrected on 2026-11-28).

## 0. What all four styles agree on (ALTA — each confirmed in ≥ 3 folders)
- [EST] Matte to satin everywhere; gloss only as one deliberate counterpoint per room (BR §5, CQ-03/34, MN-27/33, NC §5).
- [EST] Warm undertones throughout; contrast by **value and texture scale**, not by hue (BR-03/08, CQ-01/05/15, MN-01/06, NC-03/07).
- [EST] A short material list: one wood family + one stone/mineral + one fibre family + one metal (MN fundamental 2,
  CQ-02/22, NC-21, BR-20/34).
- [TEC] Every mineral or plaster surface needs a large-scale variation map (≥ 1 m clouds, stains) plus fine detail: a
  uniform grey or cream reads as plastic or painted Pladur (BR-01/02/14 notes, MN-34, CQ T3, NC §12).

## 1. Woods
| Material | HEX≈ (photo) | Finish · roughness≈ | Styles (REF) | Texture | Conf. |
|---|---|---|---|---|---|
| Pale oak (floors) | #D9CBB5–#CDB291 | matt oil / white oil · 0,55–0,65 | NC base (NC-02, 11, 29); MN floors | `oak_wood_planks`, `wood_floor` (lighten, desaturate) | ALTA |
| Light natural oak (joinery, tables) | #C9A57C–#CDB08A (NC) · #C4A47F (MN) · #B48A5E (CQ) · #A88865 (BR) | matt oil · 0,5–0,6 | all four: NC-04/18/24/28, MN-05/22, CQ-14/15/16/27, BR-02/06 | `oak_veneer_01` (vertical grain), `wood_table_001` (solid tops) | ALTA |
| Honey oak | #B98A5A | matt-satin · 0,5–0,6 | MN-01, 02; CQ-33 knotty | `oak_veneer_01` warmed | ALTA (MN) |
| Mid oak · smoked oak | #8E6440 (CQ) · #6E5A48 (BR) | satin · 0,45–0,55 | CQ-14/27 light variant; BR-13/35 envelope | `oak_veneer_01` darkened; smoked: make | MÉDIA |
| Walnut | #5E4636–#6B4A33, dark #4E3526 (CQ) · #5E3B25 (BR) · #4E3424–#7A5638 (MN) | satin, book-matched vertical grain · 0,4–0,5 | CQ core (01, 05, 07, 18, 24, 26); BR-14/21/29; MN accent only (05, 12, 20, 26); NC: thin legs only | `walnut_veneer` (4K) | ALTA |
| Teak / iroko tone | #8A5A3B | oiled · 0,5 | BR-09/18/26; MN wet zones | `red_oak_veneer` re-tinted or make | MÉDIA |
| Reclaimed / hewn / weathered | grey-brown, checks | raw · 0,7–0,85 | BR-10/11/27/31; MN-08/14/35 beams | make (scan-like) | MÉDIA |
| Light spruce / pine / cedar boards (ceilings) | warm pale | matt · 0,6–0,7 | NC-08; CQ-27; BR-09/17/19/32/35; MN beams | `japanese_cedar_planks` (lighten for NC) | ALTA |
| Fluted / reeded oak | as the oak | matt | MN-02/04/13/22/27; NC-06/07/10/14/15/16/19/20/24/28/32/35; CQ-15 | geometry, not a normal map, in close views (NC §12) | ALTA |
- [EST] One oak tone repeated across floor, joinery and furniture binds an open plan (NC-04/18/24/28/34, ALTA); two oaks that
  almost match look like an error (`10-discovercasa.md` §7) — match them or separate them clearly by value (CQ three-value rule).
- [EST] **Contradiction kept**: walnut as architecture is the core of contemporâneo quente (CQ-01/05/24) and a secondary in
  brutalista, but nórdico claro avoids dark wood on large surfaces (NC §12; exception thin legs, one antique — NC-05/26/37)
  and mediterrâneo uses it only as one dark accent with pale stone and floor (MN-12). Context decides.
- [TEC] Floors: wide oak planks honey/greige (CQ-01/04/12/14, NC-02/11/29), knots allowed (NC-02), herringbone/chevron as an
  option (CQ-10/23) — ALTA. Grain direction and board length must vary (no visible repeat).

## 2. Stone
| Material | HEX≈ | Finish · roughness≈ | Styles (REF) | Texture | Conf. |
|---|---|---|---|---|---|
| **Honed travertine** (vein-cut or filled cross-cut) | #CDBFA8 (BR) · #CDB9A0 (CQ) · #D6C1A3, veins #B49B78 (MN) · #D9CDBB–#DDD1BF (NC) | honed · 0,45–0,6 | **all four**: BR-03/06/14/23; CQ-03/09/17/32; MN-01/05/24; NC-03/06/07/31 | make (no local set) | ALTA |
| Ivory / greige limestone, quartzite | #E3D8C8 (MN) · #CBBFAE (CQ) | honed · 0,5–0,6 | MN-09/15; CQ-01/18/24; BR-04/25 | make; placeholder `acg_Marble021` desaturated (BAIXA match) | MÉDIA |
| White / Calacatta / veined taupe marble, white quartz | white-cream, gold or grey veins | polished 0,15–0,3 or honed 0,4 | CQ-07/08/15 (V1); BR-07/24/32/35; NC-15/18/32; MN-22 beige | `acg_Marble021` re-tinted | ALTA |
| Black veined marble · dark brown polished marble · green quartzite | dark | polished 0,15–0,3 | BR-36; CQ-17; CQ-10 (outlier) | make | MÉDIA–BAIXA |
| Rough split-face / rubble / boulder | warm grey-beige | raw · 0,8–0,9 | BR-11/17; CQ-13; MN-15/17/21 (MN-21: stone or sculpted plaster — BAIXA); MN-30 boulder | `old_stone_wall`, `rock_wall_10` tuned | ALTA |
| Tumbled travertine, Versailles pattern (floors) | beige | tumbled · 0,7 | MN-35; BR-33 (outlier) | make | MÉDIA |
- [EST] One stone continuous (floor → island → reveal) beats several stone types (MN-24, MÉDIA; CQ-17/22 bathrooms, ALTA).
- [TEC] Mitred waterfalls with continuous veins; crisp edges with a small arris; table and stone furniture edges eased
  (MN-05/24, CQ-01/06, NC §5) — ALTA.
- [CTX] Heavy stone pieces on a timber floor → light core (EPS/timber) clad in a thin stone or stone-look skin (BR §17, MN §17).

## 3. Cementitious, plaster, limewash
| Material | HEX≈ | Finish · roughness≈ | Styles (REF) | Texture | Conf. |
|---|---|---|---|---|---|
| **Lime plaster / limewash / clay plaster** | sand-cream #E2D2BE, lit/shade #E3CFB2/#CDB394, warm white #EEE7DC (MN) · cream #DCCFBC, greige #CDBFAE/#BFAF9A (CQ) · warm white #EEE8DF–#E6DDD1, greige #D8CDBE (NC) · greige #B5A894/#BDB4A8, taupe #8A7E73 (BR) | matt, cloudy · 0,85–0,95 | **all four**: MN 30/36 sheets; CQ-06/11/21/25/32; NC-05/08/22/36/37; BR-08/11/26 | `painted_plaster_wall`, `beige_wall_001` tinted + cloud map ≥ 1 m + fine trowel normal | ALTA |
| Smooth warm/clean white paint | #F3F2EF (NC cool pole) · #E6DED3 ceilings (CQ) | matt · 0,85–0,9 | NC-02/18/29/30; CQ ceilings 05/08/14 | `painted_plaster_wall` at low strength | ALTA |
| Microcement / tadelakt (seamless) | #918B82, sand #B5A894 (BR) · #BDB2A3 (CQ) · clay-taupe (MN) | matt-satin · 0,6–0,85 | BR-01/04/10/13/34; CQ-18 floor, 29 walls; MN-13/30/34; NC-12/25 light slabs | `brushed_concrete`, `concrete_floor_02` tinted + large-scale cloud | ALTA |
| In-situ concrete: tie holes, board marks, panel joints, stains | neutral #8A8783 · warm #9A968F | matt · 0,75–0,9 | BR only (fundamental 1): BR-03/07/14/18/22/23/29/36 | `brushed_concrete` + masks to make (tie holes ≈ 0,6 m grid, boards 10–15 cm, joints ≈ 1,2 m) | ALTA |
| Polished concrete floor | #8F8D89–#A39C93 | satin · 0,3–0,5 (never mirror) | BR-02/12/23/29 | `concrete_floor_02` | ALTA |
- [EST] Plaster is the most shared surface of the whole library: the mineral shell is what makes all four styles feel
  "made", whatever the colour (ALTA). Same plaster on the ceiling is a MN fundamental (MN-06/13/27/34/35) and an option elsewhere.
- [TEC] In a DiscoverCasa house these are finishes on Pladur (mineral paint, limewash, microcement, concrete-effect panels);
  microcement in wet zones only on cement board + membrane (BR-34, MN-30) → check with `mestre-construtor`.

## 4. Ceramics
| Material | HEX≈ | Finish · roughness≈ | Styles (REF) | Texture | Conf. |
|---|---|---|---|---|---|
| Large-format stone-look porcelain (walls = floor in bathrooms) | warm beige / off-white | matt or soft polish · 0,3–0,6 | CQ-22/28/30; NC-01/21/27/33; budget swap in all four | `large_grey_tiles`, `marble_tiles` re-tinted (joints must show) | ALTA |
| Glossy handmade tile / zellige (stack-bonded) | cream (MN) · chestnut (CQ-03) | gloss · 0,1–0,2 with per-tile tilt | MN-27/33; CQ-03 | make (per-tile tone + normal variation) | MÉDIA |
| Ribbed / fluted tile | cream (NC-14) · terracotta band (CQ-16) | satin | NC-14; CQ-16 | make | MÉDIA |
| Terracotta / stoneware / earthenware vessels | #8F7563–#9A6239 (BR) · #A9785A–#B8774F (MN) · cream glazed (NC) | raw or glazed | BR 17 images (PEC-BR-04); MN-08/34; NC-09/23; CQ throughout | `ceramic_vase_01/02/04` (models) as a start | ALTA |
| White ceramic (sinks, tableware, basins) | white | gloss | BR-02 (kitchen triad); NC basins | procedural | ALTA |

## 5. Metals
| Material | HEX≈ | PBR | Styles (REF) | Conf. |
|---|---|---|---|---|
| Brushed / aged brass | #A88B5A–#B08D57 (CQ) · #B8904F (MN) · #B48D55–#C4A060 (NC) · #B08D4E (BR) | metallic 1 · r 0,3–0,55 · brushed anisotropy | CQ-01/03/07/15; MN-22/27/32; NC-05/11/14/15/32/35/37; BR-33/35 | ALTA |
| Bronze | #4A3F33 (BR) · #7A5E3E (CQ) | metallic 1 · r 0,4–0,55 | BR-04/10; CQ-18/33 | MÉDIA |
| Matte black (powder-coated steel) | #1C1C1C–#1E1D1B | metallic 0 · r 0,5–0,6 | lines only in CQ-14/18/22/30, MN-03/10/23, NC-07/12/27/33; structure in BR industrial (BR-12/14/22/34) | ALTA |
| Chrome / polished nickel | — | — | avoid in quantity (CQ §12; NC-01 mixes brass + nickel — its weakest point) | MÉDIA |
- [EST] **One metal per room** (CQ-02/03/22, MN-10/22/27, NC-21 vs NC-01) — ALTA as a cross-style rule; matte black lines may
  join it as a graphic, not as a second metal (BR-12/22/34, MN-10/22). On cream stone, brass reads warmer than black (MN-22,
  NC-32) — MÉDIA.

## 6. Glass and mirror
- Backlit / halo mirrors (round, pill, soft rectangle) — BR-10; CQ-03/22/28/29/30; MN-03/18/23; NC-27/33 — ALTA.
- Thin-framed mirrors (arched, round; oak, brass, black) — MN-04/10/16/22/32; NC-01/17/20/21/37 — ALTA.
- Frameless shower glass — CQ-02/17/30, NC-21/27/33, MN-23 — ALTA. Steel-framed glazing — BR-12/14 (industrial) — MÉDIA.
- Smoked glass (pendants, tables) — BR-03, CQ-23 — MÉDIA. Rippled/textured glass as one expressive surface — MN-18 — BAIXA.
- Opal / frosted globes and discs, "alabaster" — NC-04/05/15/28; MN-22 (alabaster sconce); clear globes BR-32/36 — ALTA.
  [TEC] Alabaster / opal: subsurface or translucent shader with a veined texture (make); a solid emissive ball reads cheap.

## 7. Fabrics
| Material | HEX≈ | Roughness≈ | Styles (REF) | Texture | Conf. |
|---|---|---|---|---|---|
| **Cream / ivory bouclé** | #E4DED2 (BR) · #E2D8C8 (CQ) · #EAE2D5–#E8E1D7 (NC) · cream (MN) | 0,9 | **all four**: BR-03/23/29; CQ-04/08/23/27/33; MN-02/14/26/27/28/35; NC-03/07/09/17 | make (loop normal/displacement 3–5 mm) | ALTA |
| Washed linen (sofas, bedding, curtains) | oatmeal #CFC6B8 (BR) · ecru #ECE3D5/#DCCDB8 (MN) · ivory (NC, CQ) | 0,85–0,9 | all four: BR-08/17; MN-01/06; NC-09/19; CQ bedding | `rough_linen` | ALTA |
| Sheer linen / voile (ceiling-hung) | ivory | translucent | NC-02/09/29/30; MN-01/16/26; CQ-08/23/26 | `rough_linen` with transmission | ALTA |
| Velvet / plush | rust, olive, taupe, chocolate | 0,6–0,8 sheen | CQ only (CQ-10/12/21/23, V1/V4) | `velour_velvet` re-tinted | ALTA (CQ) |
| Corduroy · wool melange · grey wool | grey / warm grey | 0,9 | BR-12; BR-07/14; NC-02/29 | `fabric_pattern_05` or make | MÉDIA |
| Chunky knit throws | cream / oatmeal | 0,95 | BR-01; MN-11/21/25; NC (sofa or bed in most rooms) | make (geometry + normal) | ALTA |
**Accent textiles** (pick one family per room, earthy only): terracotta / rust #B4573A–#A2502F (CQ), #B4643C (NC-10),
#7A4A35 (MN-08) · olive #5D6232 (CQ-10), #6E7550 (MN) · moss / sage #4F5333 / #7E8A68 (BR-12/23), #9DA895 (MN-21),
#A3A895 (NC-16/34) · ochre / caramel #C08A3A (CQ), #B37843 (MN-01/26) · oxblood #6B2A26 (CQ-25/34) · mocha #6A4E3C (NC-05/15/26) — ALTA.

## 8. Natural fibres
| Material | HEX≈ | Styles (REF) | Texture | Conf. |
|---|---|---|---|---|
| Jute (chunky braided, flat), seagrass | #A48E73–#B48A55 (MN) · #A9896A–#C9A97E (NC) | all four: BR-08/26; CQ-04/11/24/32; MN-01/06/16; NC-03/10/25/31 | make (weave normal); `wicker_basket_01` (model) as a reference | ALTA |
| Rattan / cane / paper cord / rope | #B99360–#C4A170 (MN) | MN-06/17/21; NC-10/25/40; CQ-16/19; BR-01/10/31 | make | ALTA |
| High-pile ivory / flecked wool rugs | ivory | CQ-23; NC-09 | make (hair/particles or displaced card) | MÉDIA |

## 9. Leather
- Cognac leather — #8A4E2B–#9A5A2E (BR-03/14/29/36), #6A3A26 band (MN-05) — semi-gloss r ≈ 0,4, creases at seams —
  make — ALTA in BR (its usual accent), MÉDIA elsewhere. Sling chairs and lounge chairs (PEC-BR-52, PEC-BR-58).

## 10. Lacquer and paint (joinery)
- Matt lacquer, never gloss: white, cream, greige #CFC3B4, sage #A3A895 kitchen fronts (NC-11/16/18/24); taupe #8E8174,
  greige, cream (CQ-05/08/15) — r 0,6–0,75 — ALTA. Semi-gloss oxblood as one statement piece (CQ-34) — MÉDIA.
- Concrete-look slab fronts (BR-32) — MÉDIA. Panel the appliances: stainless steel in view is the one cold note (MN-02) — MÉDIA.

## 11. Wall and ceiling finishes
- **Walls**: mineral plaster (all four, §3) · tie-hole / board-formed concrete feature wall (BR) · walnut slats on a dark
  backing (CQ-05/19/22) · fluted stone (CQ-02) · rough stone (BR-11/17, CQ-13, MN-15/17/21) · half-height oak panelling with an
  LED cap at ≈ 1,1 m (NC-22) · vertical timber slats (BR-18, CQ-15) — ALTA as a family; one feature wall per room.
- **Ceilings**: same plaster as walls (MN fundamental; NC classic) · warm white with steps and coves (CQ-05/08/14) · raw
  concrete (BR-07/22/26) · **timber boards** (BR-09/17/19/32/35, CQ-27, NC-08) · beams, rustic or limewashed (MN-08/10/14/15/25/
  35/36, BR-22) — ALTA. [CTX] A timber ceiling is the one finish that all four sheets propose as a DiscoverCasa signature
  (BR §17, CQ §17, MN §17, NC §17) — a building decision: check with `mestre-construtor`; never assume it (B1).

## Combinations (strongest pairings across styles — why they work)
| # | Pairing | REF (styles) | Why it works | Conf. |
|---|---|---|---|---|
| K1 | **Matte mineral shell + warm oak** (plaster or microcement + light/honey oak + linen/jute) | BR-02/06/22/35 (M1, M5); CQ-11/16/27 (M5, M8, M11); MN-16/25; NC-08/22 | the mineral gives mass and calm; oak gives the warm hue and hand scale the mineral lacks; both matte, so contrast is value + texture | ALTA |
| K2 | **Cream bouclé + honed travertine + jute (+ light oak)** | BR-03/08/14/29 (M2, M3); CQ-32 (M10); MN-01/06; NC-03/07/31 | the most repeated trio of the library: one warm hue at three texture scales (loop, pore, weave) | ALTA |
| K3 | **Dark walnut + pale warm stone + aged brass** | CQ-01/07/08/24 (M1, M4); BR-14 (M7, with cognac); MN-05/24 (walnut stools + travertine) | strong value contrast with no hue contrast; brass bridges the two warm tones | ALTA |
| K4 | **Floating light oak + one pale stone/porcelain box + one warm metal** (bathrooms) | CQ-02/17/28/30 (M2); MN-22 = NC-20; NC-01/21/27/33; BR-20/34 (M8, matt black) | the box is one calm material; oak is the only warm object; one metal keeps it quiet | ALTA |
| K5 | **Limewash + terracotta + light oak + cream linen** | CQ-16/19 (M8); MN-08/34; NC-10 (boho) | the earthy accent repeats the plaster's undertone — the warmest bridge between CQ, MN and NC | ALTA |
| K6 | **Grey/greige concrete + cognac leather + walnut** | BR-03/14/29/36 (M2, M7) | cold shell, warm touch: the leather is the only saturated warm note | ALTA (BR) |
| K7 | **One gloss surface in an all-matt room** (zellige, glazed tile, polished black block) | MN-27/33; CQ-03 (M3); BR-36 | gloss catches the hidden light and becomes the jewel; two gloss surfaces compete | MÉDIA |
| K8 | **Rustic shell + soft modern furniture** (beams, tumbled stone + bouclé, linen) | MN-08/35; BR-17/26 | the shell carries the age, the furniture keeps it current; rustic + rustic turns into a tavern (MN §12) | MÉDIA |
| K9 | **Timber ceiling + plaster walls + light oak + bouclé/jute** | CQ-27 (M11); NC-08; BR-35 (smoked-oak envelope); MN-36 | warm overhead plane unifies the room; natural fit for a timber company | MÉDIA |
| K10 | **Matte white + one oak "box" + brushed brass** | NC-18/32; CQ-15 (cream variant, M7) | a white room gains warmth exactly where the hand touches | ALTA (NC) |
**Pairings that usually fail** (with their exceptions): chrome + brass, or two metals of one family (NC-01) · grey on grey
with no warm wood or warm light (BR-07 note, BR-28; exception: a dramatic evening media room, BR-15/24) · cool white light
on warm wood (CQ §12, NC §12) · brass sputnik chandelier or crown mouldings in a plaster shell (MN-04/11; but crown cornices
belong to the classic Danish pole, NC-02/06/28/34 — **contradiction kept with its context**) · polished floors: a
counterpoint in CQ dark luxe (CQ-05/15/22/30) but to avoid in brutalista (BR-27) and absent in MN/NC — choose per style ·
dark-stained wood on large surfaces in nórdico claro (NC §12).

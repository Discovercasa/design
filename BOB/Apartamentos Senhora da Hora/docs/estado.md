# Apartamentos Senhora da Hora — status

## ▶ Where we stopped (2026-12-01)
**Stage 1 delivered, waiting for the user's approval of the surroundings** (gate) and answers to the open questions
below. The sketch page (`modelos/esboco/Esboco_sitio.html`: 3D with the GE/Street View viewpoints and the three
apartments, comparisons with a slider) and `folha_comparacao.jpg` were sent to the user; nothing interior modelled yet.
Rebuild: `blender -b --factory-startup --python ferramentas/apartamentos/sitio_blender.py -- "Apartamentos Senhora da Hora"`
(17 s), then `python ferramentas/apartamentos/pagina_esboco.py "Apartamentos Senhora da Hora"`. Data: `dados/sitio.json`
(local). Method: `conhecimento/levantamento-sitio.md`. Next, once approved: stage 2 (plans and furniture).

## Site facts measured in stage 1 (satellite at known scale, Street View back-projection, Google Earth camera solved)
- **The volumetry page is stretched**: building 37,2 × 18,9 m there; real **33,6 × 18,3 m** (11 % along, 3 % across).
  The whole site plan was corrected (scale 0,968 E / 0,90 N) and the neighbours redrawn on the satellite; the T3
  (measured on site) keeps its size; the **T2 now sits at the north end, N 23,15–33,6**; the T1 is assumed at
  N 13,1–21,1 on the west facade (to confirm).
- **7 levels, 2,9 m floor to floor** (page: 2,85), R/C floor +0,4 above the west street; a **blind band ~3 m at the top**
  (parapet top ~23,8 m above the west street) — open question.
- **West facade** (grey-beige render): main plane with three columns of light spandrel panels (N 7,1–9,6, 12,8–17,1,
  23,9–26,8) between window rows; both end bays recessed ~1,1 m (N 0–3,7 and 29,6–33,6). **East facade** (warm cream):
  stacked projecting balconies with solid parapets (N 9,2–11,9, 15,9–19,0, 23,6–25,7), a continuous ledge at the
  level-1 slab, the R/C in the same plane, a **basement visible** below it. South end: two window columns (E ~5,6 and
  ~11,9 — the T3's south window). North end against the red-roof neighbour except E > 12 (the T2's north windows).
- **The ground on the east side is ~1,9 m lower** than the west street: the T3's windows are ~2,3 m above the garden
  and the parking (estimated transition E 6–14 m) — open question.
- The page's T2 windows on the east facade match Street View within ~0,3 m once the T2 sits at the north end; the
  T1's do not (real: 2,6 m and 1,5 m wide, 1,3 m apart; page: 2,4 and 1,6 m, 2,2 m apart) — adjust the T1 plan in stage 2.
- Surroundings added (not in the page): five tall brick buildings to the north (8–10 floors), terraced houses to the
  west; 284 trees from the satellite canopy (the east garden trees reach the 5th floor).

## Open questions (asked with the sketch, 2026-12-01)
1. The ~3 m blind band at the top: only a parapet, or a technical floor / attic?
2. Is the east side really ~2 m below the west street (basement visible)?
3. Does the T2 have a balcony (Street View shows a balcony column in its zone; the page draws none)?
4. T1: is it in the middle of the west facade (N 13–21 m from the south end)? Its windows differ from the page.
5. Any neighbour or road missing or wrong (floors, material)?

## Stages and approval gates (renders only from stage 4; everything before is cheap to change)
| # | Stage | Delivered to the user | Gate |
|---|---|---|---|
| 0 | Survey: Google Earth all round + top view for the site plan, Street View all round (pegman), heights measured | prints | — |
| 1 | Site sketch: site plan to scale; the building with its real window, panel and balcony grid per facade; neighbours with their real materials (light beige brick, concrete balcony boxes, green frames; dark stone bases), floors, trees by canopy, streets, cobbled parking — grey/flat colours, side by side with the same Google Earth views | sketch page + comparison sheet | the surroundings |
| 2 | Plans and furniture: per apartment a dimensioned plan (walls, doors with swing, windows with sill/head) and the furniture layout, with the automatic checks below; a grey 3D of each apartment | plans + grey 3D | the layout |
| 3 | Style boards: T3 and T1 warm contemporary, T2 minimalist; palette, materials (real-size textures), key pieces (scanned CC0 or ours) — `designer-interiores` | boards | the style |
| 4 | Pilot room at the extending-table quality (the T3 living room): light, white balance, materials, cameras, one 360° view | page + Cycles stills | the look |
| 5 | Production: the three apartments (T3 current + proposal), each baked separately and once, 360° views per room; review by `designer-interiores` before the user | per apartment | each apartment |
| 6 | Exterior at full quality and delivery: facades and neighbours textured, scanned trees, the single page (building → apartment 3D → 360° → back), phone version; uploaded to the hub's Páginas | the page | delivery |

## Quality gates (automatic; a render or bake does not start while one fails)
Before any bake (per apartment):
1. Every piece inside its room: its real mesh (not only the box) within the room's outline minus the wall finish.
2. No overlaps: no two pieces intersect (BVH test, 2 mm tolerance); intended contacts are declared (a vase ON the
   sideboard, a rug UNDER the table) and checked as contact, not intersection.
3. Nothing floats: the lowest point of every standing piece on the floor or on its declared support (±3 mm); wall and
   ceiling pieces touch their wall/ceiling.
4. Function: door swings and window sills free (curtains excepted), main passages ≥ 0,90 m, others ≥ 0,80 m, the
   clearances of `conhecimento/design/02-planeamento-medidas.md`.
5. Scale: every piece's dimensions within its type's range (`05-pecas.md`); textures at real size; no missing maps,
   flipped normals or zero-area faces.
After the bake: no black or stretched lightmap islands; previews and the page compared with numbers (method §5 of
`13-pagina-3d-realista.md`); every 360° camera at eye height, not inside furniture, nothing clipped by walls.
Then the `designer-interiores` review; only then the user.

## Risks
- **T2 and T1 plans**: taken from a page that drew them as examples; the user says they are real but has no plans.
  If a room is wrong, its bake is redone — ask the owner to confirm the main measures before stage 5. The page's site
  plan proved 11 % off (stage 1): its apartment drawings may carry similar errors — check each against the facade grid.
- **T3 measures ±5 %** (robot-vacuum map + video): fine for the proposal; built-in pieces need a site measure.
- **One page with everything**: far above a single file's comfortable size → the page loads each apartment only when it
  is entered. The hub's Páginas open one HTML from memory today; they need a small extension (the page asks the hub for
  short-lived links to its other files) — to build and test in stage 6 (the storage per-file limit to check).
- **Google imagery**: reference only; we model ourselves (Google's 3D cannot be copied into our model).

# Apartamentos Senhora da Hora — status

## ▶ Where we stopped (2026-12-01)
Stage 0 under way: source data extracted (`dados/volumetria.json`: building outline, 7 levels × 2,85 m, 14
neighbours, 7 roads, parking, 27 trees, entrance; T3 9 rooms / 14 openings, T2 5 / 10, T1 5 / 5, each placed in the
building); references captured (Google Earth: top views, 3D from the south and the east; Street View: 9 views — the
street on the west side, and from the south-east: the south end, the parking to the south, the east garden). The east
facade (T3, T2) is almost hidden behind big trees and a garden: that is what the T3 sees from its windows. Still to
capture when needed: the entrance (north part of the west facade) and the north-east (T2). Next: stage 1.
How Street View works with the browser pane hidden: the Maps link `…/maps/@?api=1&map_action=pano&viewpoint=<lat>,<lon>`
resolves the nearest panorama (sometimes only after ~30 s), then its static thumbnail (1024 × 576) per heading.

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
  If a room is wrong, its bake is redone — ask the owner to confirm the main measures before stage 5.
- **T3 measures ±5 %** (robot-vacuum map + video): fine for the proposal; built-in pieces need a site measure.
- **One page with everything**: far above a single file's comfortable size → the page loads each apartment only when it
  is entered. The hub's Páginas open one HTML from memory today; they need a small extension (the page asks the hub for
  short-lived links to its other files) — to build and test in stage 6 (the storage per-file limit to check).
- **Google imagery**: reference only; we model ourselves (Google's 3D cannot be copied into our model).

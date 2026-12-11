# Apartamentos Senhora da Hora — status

> 2026-12-11 (user, verbatim in `registo-conversas-2026-4.md`): the surroundings ambience seen in a reel is **not needed for this
> apartments project** (wanted for single houses); the reel's UI is the target for our 3D visits (`design/13-pagina-3d-realista.md` §12).

> **Order (user 2026-12-11, verbatim in the registo)**: «para já vamos ver a página e depois avançamos com melhorar Senhora
> da Hora» → first review the page with the user, then improve the Senhora da Hora surroundings (the open-data pilot of
> `levantamento-sitio.md` §5 is done here, after the page review).

## ▶ Fixes after the verdict (2026-12-11, evening, hub task 187)
- **One scene per apartment for T1/T2** (`maquete.py --montar` → `modelos/real/<var>/cena.blend`, like T3's): the room scenes with
  their built-ins (renamed `embutido_*`), the neighbours' stand-ins (incl. `contexto_luz_*`) dropped, the plan's wall boxes as the
  shell (faces behind the rooms' own walls; ends clipped to the side walls; gate `ENTERRADOS` = 0 for T1 and T2), plants kept
  inside their room. The maquette and the web 3D both read it.
- **Web 3D back** (`exportar_web.py --luz`, final: atlas 4096, textures 2048, light map 8192 px, 256 samples, denoised): the page
  has «Maquete» / «3D · entrar»; in the 3D, tap the floor to walk (eye 1,6 m, ceilings on), WASD/arrows, circles open the 360°.
  Lamp shades glow; branches/plants lit by the room's 360°; AgX «Medium High Contrast» as in the photos.
- **T3 «Estado atual» hidden** (`pagina_navegacao.py`, `--com-atual` shows it again).
- **Check method**: the web camera placed at each approved photo's camera (room camera + the room's `origem`) and compared.
- **Office PC**: its D: disk (external, the repo) disconnected 6 times between 16:43 and 17:10 with read errors; reconnected by
  the user. Commit and push often while this lasts; check the cable/port or the disk.
- **Page structure (user 2026-12-11, confirmed)**: each apartment, once entered, has its own 3D (mouse or touch; tap the floor to
  walk in) and the 360° photo of each room; the maquette is an extra view.
- **Found by putting the web camera at each approved T1 photo** (evening): the bedroom door was black from the bedroom (a
  neighbour's stand-in leaf, `contexto_anexo_*_folha` renamed `embutido_contexto_anexo_*`, 2 mm behind the real leaf: not in the
  web, but in the bake) → the assembly now drops `contexto_anexo`/`contexto_luz` under any prefix (T1 re-assembled, 914 objects;
  T2 had none); the shower glass was a white panel (Glass + Transparent node tree exported as a 55 % sheer curtain) → clear
  glass in the page; the bathroom mirror reflected the living room's TV (one 360° photo for every reflection) → each reflecting
  piece takes its own room's 360°. Kitchen, hall mirror and console, doors, bedroom and bathroom pieces all present.
- **Open**: copy back the home PC's T1/T2 maquettes and the three 3D exports, compare every room with the approved photos, send
  the page for approval, then the hub upload (replaces doc 123).

## ▶ User's verdict on the maquette page (2026-12-11, hub task 187)
Verbatim in `conhecimento/registo-conversas-2026-4.md` (entry «2026-12-11 — Maquette page: T3 best, T1/T2 bugs…»). Two screenshots (T1, T2).
- **Verdict**: T3 now looks best of all; T1 and T2 are again full of bugs (furniture missing, eaten corners, missing objects,
  missing windows and doors). The user cannot enter and move in the 3D «como antes»: it is stuck in a top view.
- **Diagnosis (confirmed by listing the scene objects)**: (1) `contexto_` named both neighbour stand-ins and the room's own built-ins
  (kitchen, window frames, door leaves/handles); the maquette assembly deleted all `contexto*` → kitchens, doors, windows missing in
  T1/T2; T3 is one whole scene so unaffected. (2) Single-plane room walls thickened outwards one by one → open outer corners; the
  plan's wall boxes were not used. (3) Process: maquettes were checked for circles/labels/lights but not piece by piece against the
  approved renders (§11 checklist); and on 2026-12-10 fixed renders were proposed in place of the interactive 3D.
- **Decisions**: T3 «Estado atual» hidden from the client page (still a grey test model; answers the open question; until it has a real
  rendered model). The user wants to enter the house in 3D and move freely, not only via the 360° photos: the interactive 3D
  comes back at render quality (the user rejected the earlier live 3D on 2026-12-10); keep T3's maquette look; the maquette stays
  as a view. **Supersedes** the 2026-12-10 decision «no live WebGL 3D» (superseded 2026-12-11, see registo).
- **Open**: fix T1/T2 (separate built-ins from stand-ins, wall boxes with corners, doors, windows, kitchens) and compare each piece
  with the approved renders; bring back the interactive 3D at render quality; **at the end of the project define with the user a
  path and an order of steps for these pages, so these errors stop** (process item, pending).

## ▶ Page test by the user and new approach (2026-12-10, later, hub task 187)
Verbatim in `conhecimento/registo-conversas-2026-4.md` (3 entries «2026-12-10 (later)»). Supersedes «Page uploaded to the hub»
as the current state: the uploaded page (doc 123) is **not client-grade** (user: «não está perto de estar com qualidade para
podermos enviar a um cliente final»); keep it internal.
- **User's 6 fixes** (8 screenshots + video): (1) other apartments visible inside the 3D being viewed (T1 shows T2);
  (2) the blue entry balls in every 3D are half eaten / inside objects: may be smaller but must be intact; (3) textures with black
  marks, metallic ones pixelated, in every room and 3D; (4) T2: black lines on edges, walls and «chanelas» flicker (textures go
  black and back to white), stutter in both 360 and 3D; (5) T3 worst: textures all wrong, quarto 3 chair without backrest;
  (6) T2 quarto 1: a vase inside the wall. Also: quality far below the interior-development images.
- **Causes (diagnosis given)**: the «360°» views showed no photo because the finals were never rendered (only previews in
  `360_previa/`, which the page builder does not embed), so it fell back to the live WebGL 3D; that 3D was simplified for the web:
  textures capped at 512 px, one lightmap per room (whole T3 in one 4096 map) at 160 samples without denoise, thin edges with
  almost no lightmap pixels (black lines), metals with only a simple environment reflection, plan walls/caps drawn over the scene
  walls (z-fighting: black/white flicker, vase seen inside the wall), `contexto*` stand-ins of neighbouring rooms exported
  (the «other apartment» in T1). In the Cycles scenes the quarto 3 chair has its backrest and the vase stands in its corner
  (export artefacts, not model errors).
- **Decisions (user)**: (1) apartment view = **Cycles renders of the cut-open model («maquete») from 24 angles**, drag turns in 15°
  steps with a smooth transition, tap a room to open its 360° photo (no live WebGL 3D; **superseded 2026-12-11**: the interactive 3D comes back, see above). (2) **Start the final 360° photos now
  (4096 × 2048, 19 photos) on the HOME PC**, not the office one (overrides the 2026-12-08 «home PC not used» and the 2026-12-09
  postponement).
- **Approach**: tools `ferramentas/apartamentos/maquete.py` + `maquete_blender.py`; room circles and names as HTML overlays always
  whole, placed on floor the camera sees, faded when that floor is mostly hidden; 360° view = the final Cycles photos
  (`fotos_360.py` / `render_360.py`) with a circle + name over each neighbouring room the photo really sees through a door
  (`fotos_360.py --vistas` → `vistas_360.py` → `modelos/navegacao/360/vistas.json`); photos embedded as the original JPEGs (q92). The WebP route
  (`para_webp.py`, `pagina_navegacao.py --webp`, ~40 % smaller) is no longer needed (superseded 2026-12-10, see registo): the user lifted the
  50 MB limit (bucket `documentos` has no per-file limit, migration 0028; hub upload no longer refuses > 50 MB; the Supabase
  project's global upload limit still applies; anexos/chat/social keep 50 MB).
- **Process**: the new page is shown to the user for approval before any hub upload. Finals on the station: ~2,5–5 min per photo at
  128 samples (see `conhecimento/posto-render.md`).
- **Open**: finals running on the home station; maquette renders and new page to approve; replace/retire doc 123 in the hub after
  approval; the earlier open items (T3 «Estado atual», 1,16 m door, downlights, end chairs, white frames) stay.

## ▶ Page uploaded to the hub (2026-12-10, hub task 187)
Verbatim in `conhecimento/registo-conversas-2026-4.md` (entry «Full navigation page sent and uploaded to the hub Páginas»).
- **Now true**: the full navigation page (building → apartment → 360°) is in the hub's Páginas: obra «Apartamentos Senhora
  da Hora» (`documentos_seccoes` id 11), page document 123. **Internal use only** (it shows the client's building). The 360°
  photos in it are **previews** (1536 × 768), not finals. The user asked for the full page, not the `--leve` one (identical
  anyway while the finals are postponed). Uploaded through the temporary one-time-key function, switched off afterwards.
- **Fixes before sending** (commit a83d1b7, `exportar_web.py`): the black wardrobe/tall-unit tops in the T1 bedroom, T2
  bedroom 1 and T3 (top fill now uses only the lit floor; `normal_update()` after `bm.transform()`).
- **Still open**: (1) final 360° renders (4096 × 2048) postponed by the user: when rendered, regenerate the page and upload
  a new version to the same obra; (2) T3 «Estado atual» content; (3) the 1,16 m double door (active leaf, swing next to the
  counter, engineer check of the widening with the pass-through); (4) bathroom downlights and end chairs; (5) optional
  white window frames for the exterior.

## ▶ Stage 5 progress (2026-12-09 evening, hub task 187)
Verbatim in `conhecimento/registo-conversas-2026-4.md` (entry «360° previews approved, finals postponed»).
- **Decisions (user)**: (1) «Sim, avança» = the 360° previews (framing, light, T2 balcony) are **approved**. (2) «as fotos
  finais podes dar skip para já»: the final 360° renders (4096 × 2048, 64 samples) are **postponed**; light bakes and the page
  go on; `fotos_360.py` and the previews stay ready to launch the finals later. (**Superseded 2026-12-10, see registo:** the user
  said to start them; they now run at 128 samples on the home station, not 64, not the office PC.)
- **Real building (Street View)**: the east-facade balconies have **solid rendered parapets ≈ 1,05 m high**. The T2 balcony scene
  had a black metal railing (wrong): replaced by the parapet (front 2,30 × 0,10 × 1,05; sides 0,10 × 1,25 × 1,05). The bedroom
  door behind it is now shown closed (glazed door, frame, sheer curtain; the 360° had seen an empty grey room).
- **T2 balcony 360°** shows the site (street, trees, neighbours), with cut boxes so the site model's own copy of our building
  does not cover our balcony and door (`render_360.py --sitio`, settings in `fotos_360.py`).
- **T3 360° look**: white balance **5000 K at exposure 2,8** (4800 K was too weak, everything read peach; supersedes the
  «4800 K test»); T3 bathrooms exposure −0,25 (washed at 2,8). T2 unchanged, fill light kept (removing it made no visible
  difference; closes the «less fill light» question). T3 entrance door: stone threshold across the wall (sky seen under it).
  T3 glazed double door (hall ↔ living) uses satin glass: milky in the page too, as in the renders.
- **Baked light done** for all 10 interiors (T2 sala, hall, WC, quarto 1, quarto 2, varanda; T1 sala, quarto, WC; T3 proposta):
  the page draws colour × light × K. T1 bathroom walls rebaked with the wall fix, mirrors reflect, and the page note says the
  interiors carry the light calculated as in the 360° images. T3 «Estado atual»: no real scene, so no baked light and no 360°.
- **Realistic exterior** (`sitio_blender.py --realista` → `modelos/esboco/exterior_real.glb`, local only; final run 2026-12-09
  21:57, structural checks passed; supersedes «results pending»): window pockets 0,16 m deep with aluminium frames, roller
  shutters, stone sills; granite kerbs; CC0 scans on the measured colours; 295 scanned trees; baked light; ground fill fixed
  (it bridged separate loops, wedges across yards; realistic mode only) and ground mostly grass as on the satellite.
  **Known gaps**: trees sparser and more olive than the real dense broadleaf canopy; east facade in shade at the chosen sun
  while references show it sunlit; Street View shows many white window frames (ours dark grey).
- **Pending**: finals 360° (postponed by the user); **T3 «Estado atual» content (question to the user)**; the 1,16 m double
  door: which leaf is active, its swing against the counter, engineer check of widening the opening (with the pass-through);
  whether the page goes to the hub's Páginas (unanswered since round 1); bathroom downlights and the two end chairs (earlier).

## ▶ Round 2 and stage 5 «ultrarealismo» started (2026-12-09, hub task 187)
Verbatim in `conhecimento/registo-conversas-2026-4.md` (entry «round 2 + stage 5»).
- **Decisions (user)**: (1) T3 bedroom 3: «No aos pés está bem» — the bedside table at the foot of the bed is confirmed
  (closes open item (a) of round 1). (2) T3 hall → living-room opening: «a abertura para a sala faz com que seja um pouco
  maior e coloca uma doubledoor de correr», then, after Claude explained a sliding double door does not fit: «não faças
  porta dupla de correr e faz apenas porta dupla» → a **double hinged door** (closes open item (b); supersedes the open
  passage of round 1 item 7). (3) T1 kitchen: «muda o chão da cozinha para o mesmo pavimento que o resto da casa»
  (closes open item (c)). (4) «Após estas mudanças avança com o ultrarealismo em tudo (todos os apartamentos e exterior)».
- **Why not sliding**: wall I9a has only 1,35 m between the facade corner and the kitchen wall, and on the living side the
  1,8 m kitchen pass-through over the counter starts right after: open leaves would have no wall to park on. Options
  offered: shorten the pass-through to 1,35 m; leaves parked over the counter; double hinged door (chosen by the user).
- **Applied**: T3 proposal wall I9ap (plantas.json, local): glazed double hinged door 1,16 m wide (plan z 1,22–2,38; the drawing's
  0,80 door at z 1,45–2,25 became an open passage in round 1, item 7), head 2,05, opens into the living room; each leaf a white-lacquer
  frame (stiles and top rail 0,10, bottom rail 0,20) round a satin-glass pane (daylight reaches the hall, no view through);
  leaves meet in the middle with a 3 mm joint and an astragal on the far side; brass lever on each leaf by the meeting edge;
  lined frame and architraves like the other doors. Tool: `ferramentas/apartamentos/apartamento_real.py` `porta(..., folhas=2,
  envidracada=True)`, from plantas.json opening keys `"folhas": 2, "vidro": true`.
- **T1 kitchen floor**: same oak-look vinyl (LVT, plank 1,22 × 0,18, matt brushed) as the rest of the T1; the 120 × 60
  travertine-look porcelain is removed (`estilos.json` t1 and `ferramentas/biblioteca/cenas_t1.py`, no more `piso_cozinha`).
  The T3 kitchen keeps its porcelain. (Answers the round-1 question «é um tapete ou alteraste o pavimento?».)
- **Flag for the engineer**: widening this inner-wall opening 0,80 → 1,16 may need a structural check if the wall is
  load-bearing (same note as the I9p kitchen pass-through, below).
- **Stage 5 — what is being built**:
  - Real **360° photos** per room (Cycles, equirectangular) from the same scenes as the review renders:
    `ferramentas/apartamentos/render_360.py` (inside Blender) + driver `fotos_360.py <projeto> [--previa]` (camera at the
    page's 360° point per room, eye 1,60, image centre along the page's longest view; previews 1536 × 768 / 24 samples
    ≈ 20–65 s each on the GTX 1050 Ti; finals 4096 × 2048 plus a 2048 copy for a light page). The page shows the photo on a
    sphere over the 3D on entering a room (fade-in), the 3D stays behind. T2 6 rooms, T1 5, T3 proposal 9.
    **Pending**: the T3 «Estado atual» has no real model yet (only grey boxes): what should the current state show?
  - **Baked light** in the page's 3D: `exportar_web.py --luz` bakes the scene's Cycles light (diffuse direct + indirect:
    lights, sun, sky, context) into a lightmap on UV 2 (`<nome>_lm.jpg`, `<nome>_luz.json` K + scene exposure); the page draws
    each baked material as colour × light × K with AgX at 2^exposure. `pagina_navegacao.py` embeds them.
  - T2 scenes now carry a **morning sun** through the east windows (`cenas_mq.sol_manha`: ~10 h, from the east-south-east,
    30° up); the balcony's sun was coming from behind the facade and now matches.
  - **Exterior** at realistic quality, built separately (`sitio_blender.py --realista`: real materials, sun at the page's
    direction, a fully baked web model `exterior_real.glb`) — results pending.
- **Also**: T3 hall 360° saw the sky under the entrance door → stone threshold (soleira, quartzite-look, wall thickness +
  3 cm each side) under every entrance door (`apartamento_real.porta()`). White balance: `render_360.py --temperatura`,
  `fotos_360.py --extra`/per-variant adjustments added because T3 previews read very amber (2700 K lamps, exposure 3.2);
  testing 4800 K.
- **Pending**: T3 current-state content; the white-balance value (4800 K test); T2 sheer curtains scatter the new morning sun (decide: open the curtains or less
  fill light); exterior result; the previews to approve before the 4096 finals/overnight render; hub-upload of the page
  (still unanswered since round 1).

## ▶ Navigation test page (2026-12-09, hub task 187)
Verbatim in `conhecimento/registo-conversas-2026-4.md` (entry 2026-12-09). The user asked for the page with the building
and the 3 apartments to try a navigation and decide changes (building → apartment → simulated 360° per room).
- **Decisions (user)**: (1) the apartment 3D must be the **real interiors exactly as in the renders** («como nas imagens
  que andamos a trabalhar»), not grey boxes and not images; («Sim, avança») export the same Blender scenes that made the
  renders: T2 and T1 from the piece-library room scenes, T3 from the assembled apartment `apartamento_real.py
  t3_proposta`; finishes baked to images, heavy pieces lightened, light done in the browser; the full light bake later.
  (2) Clicking an apartment **isolates it**: the site/building disappears and the apartment stands alone on a slab with
  a soft shadow over a warm gradient background that emphasises it. (3) The apartment **must have its exterior walls**:
  the T2/T1 room scenes carry only inner wall faces, so the outer walls come from the plans' E walls; the T3 assembled
  model has whole walls.
- **Tools** (`ferramentas/apartamentos/`): `pagina_navegacao.py` + `modelo_navegacao.html` (the page; output local only,
  `<projeto>/modelos/navegacao/`, never in Git or published: it holds the client's building); `exportar_web.py` (Blender
  scene → light GLB: object-mapped/procedural finishes baked to one diffuse atlas ≤ 2048 px, pieces decimated to ≤ 3000
  tris, joined per material, ceilings apart, plan axes); `posicoes_pecas.py` (plan coordinates of each loose piece of a
  close-up scene).
- Pending: user's feedback on the test navigation (round 1 below); full light bake later (stage 5); outer walls of T2/T1
  are derived from the plans, to check against the facade grid.

### User notes, round 1 (2026-12-09; verbatim in the registo, entry 2026-12-09 «round 1»; plan coordinates x along the building, z depth, metres)
1. **T1 bedroom — wardrobe too big, nobody could pass to the bed's east side.** It was 1,60 × 0,60 × 2,40 at x 7,00–7,60,
   z 0,15–1,75, its end 7 cm from the foot of the bed (z 1,82). Now 1,10 × 0,60 × 2,40 (2 doors), against the north wall,
   z 0,00–1,10: 0,72 free to the foot of the bed (`cenas_t1.py`; mobiliario `t1_q_roupeiro`).
2. **T3 door «brecha»** (the user asked whether it is a sliding door; if not, no gap). It is NOT sliding: the hinged leaf
   stood 10 mm short of a bare opening with no lining, so light showed down both sides. Every T3 door now has a lined
   frame (20 mm jambs and head across the wall thickness, 12 mm stop behind the leaf, overlap 12 mm, 3 mm joints, trims
   on both faces; `apartamento_real.py porta()`).
3. **T3 bedroom 3**: bed head on the north wall (z 3,315–5,375, x 5,80–6,75; the 15 mm behind it is the door trim's
   thickness); the bedside table with the ochre lamp moved to the FOOT of the bed, against the east wall, front to the
   room (x 6,35–6,75, z 5,40–5,85); the two framed watercolours re-centred over the bed (z ≈ 4,12 / 4,52).
   **To confirm with the user**: «no fundo da cama» read as «at the foot of the bed» (the other reading: beside the head,
   on the bed's free west side).
4. **T2 doors — relief frame and leaf too deep in the wall («não está clean»).** Cause: every room scene drew its door
   reveals 0,20 deep while the inner walls are 0,10, so each room's reveals stuck 10 cm into the neighbouring room. Now each
   room draws inner-wall openings only to mid-wall (0,05); the leaf is flush (face 2 mm behind the wall face, 3 mm joints,
   no trims, the minimalist flush door); the open passage hall–living gets the same. Tool: `cenas_mq.py parede()/casca()`
   (per-opening reveal depth, flush leaf, floor strip across openings). Same fix for the T1's inner doors.
5. **T2 bedroom 2**: the 3-door wardrobe 1,40 × 0,60 × 2,40 floated 0,85 short of the door wall; now in the corner against
   the door wall and the east wall (x 5,35–5,95, z 2,25–3,65). Rug 0,80 × 0,90 → 1,40 × 2,00, partly under the single bed
   (x 3,80–5,20, z 3,30–5,30).
6. **T2 balcony gap** (the one the user reported 2026-12-01, L19, came back in the real interior): the master bedroom's
   balcony door had no floor across the wall thickness (z 6,60–6,80). Now a light stone sill (#D6CEC1) fills the opening's
   depth, meeting the balcony tiles at z 6,80; every opening down to the floor (doors, passages) gets a floor strip across
   its depth, so no floor gaps between rooms.
7. **T3 hall**: the walnut wall-hung console (travertine top, 0,75 × 0,35, 0,72–0,86) and the round brass-ringed mirror
   Ø 0,70 moved to the kitchen wall (I8, hall face z 2,45), x 7,95–8,70, facing whoever enters (olive-twig vase and key bowl
   with them). The hall–living-room door (wall I9a, z 1,45–2,25) is an **open passage without a door** in the proposal (superseded 2026-12-09: a glazed double hinged door 1,16, see the top section)
   (plantas.json: I9a kept for «Estado atual», mode cur; new I9ap mode pro, k open, head 2,05). The user offered «ou então
   umas portas de correr»: we chose the open passage (cleaner, lets the living room's light into the hall); a sliding door
   that fits the house's design stays as the alternative.
8. **Question: T1 kitchen floor, rug or changed pavement?** It is the floor: style contemporâneo quente
   (`dados/estilos.json`) has travertine-look porcelain 120 × 60 in the kitchen (60 × 60 in the bathrooms) and oak-look vinyl
   elsewhere; the change at the kitchen edge reads like a rug in the dollhouse view. Offered: continuous vinyl if preferred.
9. **T3 hall rug** (missing): new `p_h_tapete`, wool-and-jute with terracotta stripes (the corridor runner's family),
   1,10 × 0,75 × 0,012, x 7,15–8,25, z 1,20–1,95, clear of the entrance wardrobe. It lies inside the entrance door's swing:
   must be a thin flat-weave rug (≤ 8 mm).
- Data edited locally (git-ignored): `dados/plantas.json` (I9a/I9ap), `dados/mobiliario.json` (the boxes above + a `_notas`
  entry «2026-12-09_navegacao»).
- **Open**: (a) bedside table «no fundo da cama» (foot vs beside the head); (b) open passage vs sliding door hall–living;
  (c) T1 kitchen floor, continuous vinyl or keep the porcelain; (d) the hub-upload of the page («link por favor», offered,
  unanswered); (e) the I9ap opening: check on site / with the engineer whether I9a is structural (see the earlier open
  item on the kitchen opening I9p, «needs an engineer»).

## ▶ Review round 1 answers applied (2026-12-08, later the same day)
The user wrote their round-1 notes on the review pages («já escrevi as minhas mudanças nos artifactos de review»); all
applied, T1 and T2 re-rendered on the local PC (home PC shut down by the user, not used; superseded 2026-12-10: the user now asks for the home PC for the 360° finals), review pages updated. Verbatim
in `conhecimento/registo-conversas-2026-4.md`. Decisions: Archiproducts lessons are **not** applied to the T1/T2 pieces
«para já» (user). Done:
- **Review pages**: the black overlay was the image-zoom layer always shown (CSS `display:grid` beat `hidden`); fixed
  (`#zoom[hidden]{display:none}`) on the T1, T2, T3 pages; room tabs no longer squash.
- **Kitchen mixers (both houses, «horríveis») and T2 appliances («super mal»)**: new `ferramentas/biblioteca/cozinha_cq.py`
  (`torneira_cozinha`, `forno_encastrar`, `placa_inducao`). T2: matt black mixer, oven 0,80–1,395 + compact oven/microwave
  1,405–1,86 in the oak column, glass ≈ flush, columns on the recessed plinth 0,10 with 3 mm gaps, 80 cm hob. T1:
  brushed-brass mixer, 60 cm oven under the hob over a walnut drawer (fronts 0,75 door / oven over drawer / 0,65 door),
  60 cm hob, fridge column on the plinth.
- **T2 notes**: hall runner 0,80 × 1,60 in front of the entrance door (from 0,12 inside it); dining bench → two chairs
  (five in all, 16 cm under the top, backs clear the curtain); the dry branch leaves through the vase mouth.
- **T1 notes**: shower side glass 1,10 (full tray depth), both glasses on the tray edge, stabiliser rail at the front at
  2,03; basin mixer on the wall centred over the bowl (answers «a torneira é suposto estar neste sítio…»), round mirror
  1,25–1,95; U profile of `casa_banho_cq.resguardo_vidro` ends at the glass end (also for T3 renders when next made).
- **Deviations from `dados/mobiliario.json` for the apartment model**: `t2_j_banco` → two chairs (same as `t2_j_cadeira`,
  ≈ x 7,06–7,54 and 7,86–8,34, z 5,94–6,46, facing the table); `t2_h_passadeira` → 0,80 × 1,60 at plan x 4,65–5,45,
  z 0,12–1,72; `t1_w_resguardo1` → 1,10 long (plan z 4,05–5,15, x ≈ 6,40); T1 WC mirror 1,25–1,95 and wall basin mixer.
  This **supersedes T1 deviation (1) below** (mirror 1,10–1,80, tall deck mixer; superseded 2026-12-08, see registo).
- Placement calls for this round: shared note `alteracoes-revisao-2026-12-08.md` (next to `pecas-t1-contemporaneo.md`).
- Pending: the user's verdict on the re-renders; T1 bedroom headboard 2,95 vs bed-width question (still open); T3 renders
  not yet re-made with the corrected glass profile.

## Where we stopped (2026-12-08, morning)
**T1 pieces built, awaiting the user's review** (user 2026-12-08: «just keep going till you have everything finished up
on all the apartments and then from the revisions pages i will tell you what changes to make»). T2 final renders and
its review page are done («Revisão interiores T2»); the library session then built all T1 loose pieces, lighting, decor
and WC fittings in the contemporâneo quente style (dark walnut, travertine, linen, terracotta and brass accents, late-
afternoon west sun): `ferramentas/biblioteca/pecas_t1.py` + `cenas_t1.py`, review page «Revisão interiores T1». The user's
changes will come from the review pages. **T1 deviations from the layout boxes, to be matched by the apartment model:**
(1) WC mirror 1,10–1,80 instead of base 1,00 — the vessel basin rim is at 1,03; the tap is a tall deck mixer instead
of a wall spout; (2) TV unit 3 cm proud of its box (3 cm ribbed panel); (3) hall mirror hung on the wall plane (the box
is 5 cm off the wall); (4) bedroom headboard panel wall to wall, 2,95 × 1,20 (differs from T3, where the user wanted
the headboard only the bed's width, 2026-12-02: the T1 style sheet, estilos.json t1, asks for the ribbed panel at
2,95, and the T1 review page asks the user which to keep); (5) bedroom curtain drawn as two open 0,55 panels on the 1,90
track (the box is one closed panel), so the late-afternoon sun reaches the bed. Placement calls for the apartment
session: shared note `pecas-t1-contemporaneo.md`. Also 2026-12-08: manufacturers'
Archiproducts models studied (`design/07-realismo-digital.md` §12.10); downloaded models are third-party, local only,
placeable only after retexturing.

## Previously (2026-12-04)
**All T3 pieces approved** (user «tudo aprovado», 2026-12-04, through the library session's review page v4: living,
dining with the round-3 chair, kitchen, master bedroom, both bathrooms with generic sanitary ware until the brands,
bedrooms 2 and 3, hall, corridor; library state 85a337c, `conhecimento/design/12-pecas-aprovadas.md`). Still the
user's to answer here: the two end chairs vs their clearances, and the bathroom downlights. Next in this session:
light calibration (exposure, white balance), the bake and the page with the 360° views.

**Stage 3 approved** (user: «Aprovo e autorizo»): the three styles as on `modelos/estilos/Quadros_estilo.html`; the two
CC0 textures downloaded into the local library (ambientCG `Travertine009` 2K, Poly Haven `hessian_230` 2k) and linked in
`dados/estilos.json`. The minimalist sheet stays a draft with its defaults (no references sent yet); the T3 ceiling stays
as it is (no drop). Spec and boards: `dados/estilos.json`, `quadro_estilos.py`.

**Decoration added to the boards** (user 2026-12-01: «faltam elementos de decoração no quadro de estilos. Faz questão
de os incluir»): `estilos.json` "decoracao" per room (T3 39, T2 19, T1 23 items; our own art; scanned CC0 plants), a
"Decoração" section on the boards. Poly Haven `wooden_bowl_01` and `wicker_basket_02`
downloaded 2026-12-01 (user: «Autorizo»), linked in the decoration. **Stage 4 split** (user: «Coordena com ela»): the session «Interiores realistas por estilos (Páginas)» makes
the T3 living room's loose pieces, lighting and decoration in the piece library (request sent 2026-12-01); this session
makes the room shell, built-in joinery, window/doors, light, bake and page, and places its pieces.

**Stage 4 under way (2026-12-01).** This session's part, the shell, is built: `ferramentas/apartamentos/apartamento_real.py`
(Blender; `-- "Apartamentos Senhora da Hora" t3_proposta --previa todas --meia --amostras 64`, ~45 s per view on this PC's
GTX 1050 Ti) makes the whole T3 shell from plantas.json with the approved finishes (library materials), skirting,
windows (sliding aluminium, quartzite sills), doors (lacquered, brass levers; walnut entrance), the pass-through sill,
the kitchen and wardrobes from the layout (walnut fronts with shadow gaps, recessed plinths, grip groove, quartzite top,
LED under the wall units), the garden view (scanned CC0 trees at the surveyed places, pushed off the facade by their
measured box), sky light with window portals; internal previews in `modelos/real/t3_proposta/`. `--pecas` places the
library's pieces at their layout boxes (BIBLIOTECA, SEGUEM, AVULSOS, POUSADOS in the script): the living room, kitchen
and master bedroom are assembled. The library session works in batch mode (the user reviews per room at the end).

**T3 bathrooms (2026-12-02; the user, through the library session: generic sanitary ware now, brands later).** Split:
the library makes the WCs, vanities, mirrors, screens, shower base, tub, rails, taps and towels; this session the
finishes and placement. Built (`revestimentos()`): sand mineral lime paint #DDD0BC on every bath wall (no skirting);
120 × 60 travertine-look porcelain, 2 mm joints, floor to ceiling on each face the shower base or the bath stands against
(wc1: back wall + both sides over the 0,90 depth; wc2: back wall above the tub + both ends over 0,70), the joint grid
centred on the fixture (no slivers); floors 60 × 60 centred; every tile (walls and the rectangular wet floors, the
kitchen too) its own piece of stone (random texture offset per tile, so no vein runs across a joint). WC pre-walls 0,18 ×
1,10 at the back of each WC box (wc1 x 4,17–4,35 z 1,10–1,65; wc2 x 4,45–4,63 z 0,85–1,40) with a porcelain shelf and
our brass flush plate 0,25 × 0,16 at 0,95 (the library's WC is called with `placa=0`). The bath: the library's tub with
its rim wall to wall (`largura=1.55, frente=False`), our tiled front up to 0,53 under the rim (tiled returns close any
gap at a fixture's end). The library's bathroom pieces (`casa_banho_cq`) are placed by `_wc_pecas()` by hand: the
library's close-up scenes are the plan's mirror, so options tied to the plan (screen's wall end, waste end, hand shower
away from the glass) are set for the plan, options tied to the piece (the vanity's ledge on the user's right) are the
library's. The wc1 screen is 0,773 (its brass profile reaches 0,016 past the glass: it sits on the tile face) and
stands on the tray (z 0,895). Downlights (`FOCOS`, `focos()`): two recessed 2700 K IP65 per bathroom, over the
shower/bath and in the middle of the dry side, 80 W spot 115° — suggested by both sessions, **the user's yes pending**.
Cameras `wc1`, `wc2` carry their own exposure (−0,25, the library's: no window); `--luz_auxiliar` is a test light only.

**Render time (risk):** with every piece in, the scene uses 3,2 of the GTX 1050 Ti's 4 GB; a half-size 64-sample
preview takes 1,5–7 min and the kitchen 15 min (memory spill). Final renders and the bake need the render station
(`conhecimento/posto-render.md`, RTX 2060) or lighter textures.

**The user's review of the T3 pieces (2026-12-02, relayed by the library session), applied here:** six dining chairs
(REF-CQ-06, 0,50 × 0,50 × 0,78), two on each side at ±0,42 along the table, centres 0,62 from its axis, one at each end
1,02 from its centre (`mobiliario.json` updated; the plan check flags the end chairs: 0,46 to the sideboard where 0,60
is needed, and the south one 5 cm from the sofa's corner — reported to the user); two herb pots on the worktop; the
headboard only the bed's width (1,66) and the bedside table back against the wall (z 0–0,40), its lamp at the back
(0,13 from the wall: the shade clears it; the library moved its scene too), two books and a glass at the front; the throw following the arm's section
(origin on the arm top, 0,636); the olive stand-in (CC0 `potted_plant_01`) at the sideboard's end.

**Dining round 2 (2026-12-04, the user with the library session):** the chair is now 0,50 × 0,52 × 0,76 (seat 0,46;
shallow-arc back, cushion seat on two crossed walnut diagonals, plush velvet) and the table top drawn walnut grain
(`M.nogueira_veios`). Here: the six chair boxes are 0,52 deep around the same centres, 0,76 high; the plan check still
flags the end chairs (north back 0,45 from the sideboard where 0,60 is needed; south 6 cm into the sofa's front zone),
the user's answer pending. `M.tabuas` now turns the grain for planks along x: this model does not use it (checked). The
kitchen globes stay at base 1,65 (user: «Leave them as they are now»).

**Built-in wardrobes (2026-12-04; joinery, this session's part — the library makes the rooms' loose pieces):**
`roupeiro()` with `ROUPEIROS` per layout piece — q1 two sliding walnut leaves on two tracks (3 cm overlap, flush brass
pulls), q2 three walnut doors, q3 two cream-lacquer doors with oak bar pulls, hall two walnut doors without handles
(push to open); 3 mm shadow gaps, recessed plinth, a finished end panel (the front's finish) on every end not against a
wall (found from the walls: rulebook 8.7, no unit ending untrimmed — q1's end was bare lacquer in its preview), and a
painted bulkhead from 2,40 to the ceiling so each reads built in. The hall and q3 wardrobes were 2 cm into the door
architraves (0,07 wide on the wall face; `plantas.py` does not check trims): now x 6,05–7,12 and 3,80–4,92. Cameras
`quarto1_roupeiro`, `quarto2`, `quarto3`, `hall` added.

**Bedrooms 2 and 3, hall, corridor (2026-12-04, library 2cde0ac, `divisoes_cq`):** placed by `divisoes_t3()` with the
library's own calls at the places its check scenes use (those scenes are this frame moved, `DIVISOES_T3`, no mirror),
so each piece stands where the library checked it; the layout boxes agree with them (checked piece by piece). One
difference: the corridor's end wall face is x 6,75 here (the library's scene has the axis, 6,80), so the arched canvas
goes on 6,75. The study chairs face their desks; the layout's «frente z−» on them is the pull-out side, the same
convention as the dining chairs (placed with `inverte`), so it stays. Cameras `quarto2_porta`, `quarto3_porta`,
`hall_consola`, `corredor` (the library's views in this frame). `--luz_teste q2,q3,hall` lights rooms whose fittings
are not in yet (previews only).

Still to do here: q2, q3, hall, corridor (the library makes their loose pieces, light and decor; the three built-in
wardrobes — q2, q3, hall — are joinery, ours, as the kitchen), the evening light with the lamps, exposure/white
balance calibration, bake, the page with the 360° view.

**Next: stage 4, the pilot room (the T3 living room + its open kitchen), at the extending-table quality** — plan:
1. The room shell from `plantas.json` (T3, "pro" walls): walls with openings, floor, ceiling, skirting, the east window
   (aluminium frame, glass, roller-shutter box), doors (white lacquer, walnut frames per the spec), the kitchen opening
   above the counter; materials from `estilos.json` with the CC0 textures at real size.
2. The pieces of the living room and kitchen at the layout's positions (`mobiliario.json` t3_proposta): sofa (PEC-CQ-18),
   oval walnut dining table 1,80 × 0,90 and chairs, travertine coffee table (PEC-CQ-31), TV wall, sideboard, lamps,
   rug, ceramics; the L kitchen (walnut fronts, quartzite top, fridge column). The warm-contemporary piece library
   (`ferramentas/biblioteca/`, PEC-CQ-xx) is being built in the session «Interiores realistas por estilos (Páginas)»
   (its `pecas_cq.py` has uncommitted work — never commit or edit it from here): reuse its pieces, coordinate who makes
   the missing ones.
3. Outside the window: the real view — the east garden trees and the neighbours from the site sketch (`sitio.json`).
4. Light per `13-pagina-3d-realista.md`: evening reference (the east facade has no late sun) with the lamps on, and day;
   bake, white balance, box-projected reflections; one 360° view; page + Cycles stills compared with numbers.
5. Review by designer-interiores before the user; the gate is «the look».

### Stage 2 decisions (user 2026-12-01: «As plantas parecem-me todas bem», then the answers)
1. T3 proposal, quarto 1: a 1,60 bed with ONE bedside table. 2. T3 WC 2 keeps the bath. 3. T3 rooms keep their uses
(no swap). 4. T1: a table for three, rectangular. 5. T3 current state: the hall shoe cabinet goes where the T3 proposal
puts the hall wardrobe. Also fixed: the T2 balcony drawn with parapets on all three open sides (it read as a gap); the
sketch's road surfaces no longer flicker when zoomed out. «prossegue» → stage 3 (style boards).
Still open: the T3 hall-to-corridor passage ~0,74 m between walls (check on site); the kitchen opening (I9p) needs an
engineer; no minimalist style sheet yet (write it in stage 3, ideally from the user's reference images).

## Site facts measured in stage 1 (satellite at known scale, Street View back-projection, Google Earth camera solved)
- **The volumetry page is stretched**: building 37,2 × 18,9 m there; real **33,6 × 18,3 m** (11 % along, 3 % across).
  The whole site plan was corrected (scale 0,968 E / 0,90 N), the neighbours redrawn on the satellite and checked against
  the road map's footprints, the page's roads replaced by the road map's; the T3 (measured on site) keeps its size; the
  **T2 now sits at the north end, N 23,15–33,6**; the **T1 at N 13,1–21,1** on the west facade (confirmed by the user).
- **7 levels, 2,9 m floor to floor** (page: 2,85), R/C floor +0,4 above the west street; a **blind band ~3 m at the top**
  (parapet top ~23,8 m above the west street): **a technical attic floor with storage** (user 2026-12-01).
- **West facade** (grey-beige render): main plane with three columns of light spandrel panels (N 7,1–9,6, 12,8–17,1,
  23,9–26,8) between window rows; both end bays recessed ~1,1 m (N 0–3,7 and 29,6–33,6). **East facade** (warm cream):
  stacked projecting balconies with solid parapets, **each centred on one door** (N 9,2–11,9 door 9,8–11,4; 15,9–19,0
  door 16,6–18,3; 24,1–26,3 door 24,4–26,0 = the T2's balcony, user-confirmed), a continuous ledge at the
  level-1 slab, the R/C in the same plane, a **basement visible** below it. South end: two window columns (E ~5,6 and
  ~11,9 — the T3's south window). North end against the red-roof neighbour except E > 12 (the T2's north windows).
- **The ground on the east side is ~1,9 m lower** than the west street: the T3's windows are ~2,3 m above the garden
  and the parking (estimated transition E 6–14 m) — an estimate; the user does not know and finds it of little relevance.
- The page's T2 windows on the east facade match Street View within ~0,3 m once the T2 sits at the north end; the
  T1's do not (real: 2,6 m and 1,5 m wide, 1,3 m apart; page: 2,4 and 1,6 m, 2,2 m apart) — adjust the T1 plan in stage 2.
- Surroundings added (not in the page): five tall brick buildings to the north (8–10 floors), terraced houses to the
  west; ~295 trees from the satellite canopy (6–10 m; the south-east garden's 12–17 m, as in Google Earth). Not yet
  modelled: the hospital complex beyond the ring road to the south-east (orange roofs) and the houses north of the
  northern streets.

## Answers to the stage 1 questions (user 2026-12-01)
1. The blind band at the top is a technical attic floor with storage. 2. East ground ~2 m lower: unknown, of little
relevance — keep the estimate. 3. The T2 has a balcony; balconies must not sit in the middle of windows (fixed: each is
centred on one door, and the sketch tool warns when a window is half behind a balcony). 4. T1 in the middle of the west
facade: yes. 5. The surroundings were too inaccurate (roads not matching, buildings on roads, a road through a
building, badly connected roads, road surfaces in the middle of nowhere) → rebuilt from the road map.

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

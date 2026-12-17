# 13 · The realistic interactive page — method and tricks (DC)
Rulebook v1.3 (2026-12-01). Not in the manual: what we learned building the extending-table page (Nov–Dec 2026), the
first page the user rated clearly above the rest — user 2026-12-01: «i liked the quality of this one a lot more !! so i
want you to teach some tips and tricks about what you just did to our agents». Tags: see `../design-interiores.md`.
The tools are table-specific today (`ferramentas/movel/`: `blender_mesa.py`, `aliviar_mesa.py`, `gerar_pagina_mesa.py`,
`modelo_mesa.html`, `mesa_extensivel.json`); the method below is general: apply it to rooms, apartments and houses.
Lessons behind it: `11-licoes.md` L1–L3, L10–L16; what was done and the numbers: `insights.md` 2026-11-30.

## 1. The look: what made the difference [REC]
- **One time of day per image, chosen on purpose**: late afternoon — a low warm sun (≈13°, #ffad62) through the
  window, an evening sky HDR, and **the lamps on even by day** (pendant diffuser, LED under the sideboard, a brass lamp,
  small table lamps). Warm pools of light against the cool daylight are what read as "photo" (L10–L14 context).
- **Styling density**: a large canvas, a tall vase with dry branches, books, a big plant, a sheer curtain, a few things
  on the table — enough to look lived in, never cluttered (`06-luz-styling.md` §10).
- **Materials with relief**: bouclé (a scanned relief + our own colour), a woven rug, limewash walls with gentle
  variation — flat colours read as CG. A scan's name is not its look: preview its colour map first (L2, L10).
- **Depth outside the window**: lawn, a clipped hedge, scanned trees at their real size. The user: «quero a envolvência
  com qualidade também» (2026-11-30). The view through a window is part of the interior.
- **Contact**: every piece sits on something; soft contact shadows (AO decals) under the table and each chair, padded
  and feathered so no frame shows on the rug (L3). Scans oriented by their real use (L11).

## 2. Light: bake what stays, render what moves [TEC]
- **Lightmaps** (Cycles, OIDN): baked irradiance = (direct + indirect) − (direct of the lights the page draws in real
  time) — the page adds the sun, the night spots and the small lamps itself, with real shadows on the moving pieces.
- **Bake with the static furniture that shadows the lamps** (the closed table and its decor): without them the room
  bounced too bright (L13). Moving pieces (chairs, table leaves) stay out and carry their own contact shadows.
- **Scanned pieces get no lightmap** (thousands of tiny UV islands → too few texels, they came out dark): light them in
  real time with the reflection panorama, the sun and the spots.
- Encoding: lightmap and panorama as sRGB JPEG of value / K (K = 99.95th percentile); the page multiplies by π·K
  (lightmap) and K (panorama). Units: Cycles sun S → three.js irradiance S; a point/spot of P W → intensity P / 4π.
- Groups and sizes that held up: room shell 4096, furniture 2048, outside 2048 (page: outside 1024).

## 3. Colour: one camera in Blender and in the page [TEC]
- **AgX in both**: three.js AgX and Blender AgX agree within ~5/255 (L14). Same exposure logic in both.
- **White balance like a photographer**, not relighting: a closed room under a low orange sun is amber in linear light.
  A linear RGB multiplier (luminance kept) before AgX, the same in the page and in the Cycles previews (EXR × balance,
  then the view transform). Half the correction toward neutral kept the warmth: cream walls, warm sun patches, green
  garden; more turned the garden teal and the room grey (L15). Night stays warm.

## 4. Reflections: one panorama is not enough on its own [TEC]
- The reflection panorama is rendered at the room centre at table height, **without** the moving furniture.
- **Box-project** the reflections of everything inside the room (follow the reflected ray to the walls, look that point
  up from the panorama's centre) — otherwise the floor reflects the window from the wrong place.
- **Normalise** rough reflections by the baked light: × (local baked irradiance / the panorama's irradiance for that
  normal, at most 1), × a room factor calibrated against Cycles. **Dielectrics only**: a metal's diffuse bake is zero and
  it went black (L16).
- Pieces missing from the panorama (the table, chairs) take only a calibrated share of its diffuse light (the panorama
  sees the floor lit where the table really shades it).
- Window glass: very little reflection by day so the garden reads through it.

## 5. The reference must be made under the same conditions [TEC]
- **Cutaway previews hide the walls toward the camera from the camera only** (Blender: `visible_camera = False`),
  never remove them: a removed wall lets the sky in and the reference becomes bluer and brighter than the real room (L15).
- **Calibrate the page against Cycles with numbers, not by eye**: same views, same vertical FOV; compare the mean colour,
  a 4×4 grid and chosen 3D points (project them in both images); read the page with `gl.readPixels`. A hidden browser tab
  does not animate: expose a one-frame function (`__passo`) and drive it.
- What was reached (page vs Cycles, mean 0–255): day 85/86, 99/98, 82/79; night 47/51, 70/67, 45/48 — colours within a
  few units. Calibrate exposure per mode, the panorama shares and the room reflection factor; record them in the config
  with the date and what they were set against.
- Diagnose by isolating one term at a time (lightmap off, reflections off, sun off). Remember the page's own switches
  can reset a value you set by hand (a mode change re-applies them).

## 6. Budgets and builds [TEC]
- Desktop page < 30 MiB (the Remote Control upload limit; the `documentos` bucket's own limit was lifted 2026-12-10, but the Supabase **Free plan caps every file at 50 MB project-wide** — the 147 MiB page of 2026-12-17 was refused, «413 EntityTooLarge»; Free also has 10 GB/month egress); a phone version with lighter maps.
- Re-encode lossy textures **from the original scan** every time, never from the previous output (L12).
- Outside textures 512–1024, small and scanned objects 512 for non-colour maps, floors and walls 2048 colour; decimate
  big scans (plants, trees).
- Phones: the same light model; give shadows to every light that needs them at night (one spot only → the close-up was
  1.4× too bright) — at night the sun is off, so the cost is like the day's.
- A roughness remap done with nodes in Blender is not exported to glTF: check the page uses the same roughness range.

## 7. Before showing the user (checklist) [REC]
1. Same view in Cycles and in the page, day and night: numbers within a few units, no colour cast.
2. Every feature of the page still works (variants, finishes, exploded view, measures, chairs, room/studio, language).
3. Nothing floats, intersects or reflects what it cannot see (metals at grazing angles, floors by the windows).
4. Size under the limit; the phone page checked on its own.
5. Say what still differs, plainly (e.g. the bronze legs' inner faces at grazing angles are paler than in Cycles).

## 8. For a larger project (apartments, houses) [REC]
- Approve in cheap stages before any heavy bake: plan + furniture layout (2D, with clearances and collision checks) →
  grey 3D sketch (massing, cameras) → light and material tests on ONE room → only then bake everything.
- Re-bakes are the cost to avoid: freeze geometry and furniture before baking; keep moving items out of the bake.

## 9. Apartment inside a building page (user 2026-12-09) [REC]
- Entering an apartment **isolates it**: hide site and building, show the apartment alone on a slab with a soft shadow,
  over a gradient background that matches and emphasises it (warm for warm interiors). Give it its **exterior walls**.
- The 3D interiors must be the **real ones from the render scenes** (same Blender scenes exported to web 3D: finishes
  baked to an atlas ≤ 2048 px, pieces ≤ 3000 tris), never grey boxes or flat images; light in the browser first, the
  full bake later. Room-scene exports carry only inner wall faces: add the outer walls from the plans.

## 10. Apartments: real 360° photos and baked light (2026-12-09) [TEC]
- **360° photos**: Cycles equirectangular per room from the same scenes as the review renders
  (`ferramentas/apartamentos/render_360.py` inside Blender; driver `fotos_360.py <projeto> [--previa]`). Camera at the page's
  360° point of the room, eye 1,60, image centre along the page's longest view. Previews 1536 × 768 / 24 samples ≈ 20–65 s
  each on a GTX 1050 Ti; finals 4096 × 2048 plus a 2048 copy for a light page. On entering a room the page fades in the
  photo on a sphere over the 3D (the 3D stays behind).
- **Baked light in the 3D**: `exportar_web.py --luz` bakes the Cycles light (diffuse direct + indirect: lights, sun, sky,
  context) into a lightmap on UV 2 (`<nome>_lm.jpg`, `<nome>_luz.json` with K and scene exposure); the page draws each baked
  material as colour × light × K with AgX at 2^exposure, so the browser shows the Cycles look. `pagina_navegacao.py` embeds them.
- **Sun**: the T2 scenes carry a morning sun through the east windows (`cenas_mq.sol_manha`, ~10 h, from the east-south-east,
  30° up), matching the balcony's sun. Sheer curtains scatter it (see L43).
- **Exterior**: `sitio_blender.py --realista` (real materials, sun at the page's direction, fully baked `exterior_real.glb`).
- **White balance**: `render_360.py --temperatura` (Blender view settings) and `fotos_360.py --extra` / per-variant adjustments:
  the T3 previews read very amber (2700 K lamps at exposure 3.2). **Result 2026-12-09: 5000 K at exposure 2,8** (4800 K was
  too weak, everything read peach); T3 bathrooms −0,25 exposure (washed at 2,8).
- **Balcony 360°**: show the site around it (`render_360.py --sitio`, `fotos_360.py`), with cut boxes so the site model's own
  copy of our building does not cover the balcony and door. Draw the real parapet (solid, ≈ 1,05 m, from Street View), not
  a guessed railing; a door seen from outside must be closed and glazed with a curtain (an open one shows an empty room).
- **Bake lessons (2026-12-09)**: (a) every wall plane must face INTO the room: Cycles renders a plane from both sides but a
  light bake reads only the normal side, so out-facing walls bake black (fixed in `cenas_mq.parede()` and
  `render_peca.wc_cq()`); (b) tops touching the ceiling (wardrobes, tall units) bake black and show as holes when the page
  hides ceilings: the exporter fills them with the median floor light (`exportar_web.py`, `_tampas`); **the reference must come from the lit floor only**
  (furniture covers most of a small bedroom floor, so the all-floor median was 0; fixed 2026-12-10) **and the fill must call
  `bm.normal_update()` after `bm.transform()`**; (c) metals and mirrors
  have no diffuse light, so colour × light reads black: keep their real reflective material; (d) the realistic exterior is
  baked through AgX already: the page must not tone-map it again (`toneMapped` false), and its GLB is Draco-compressed (the
  site loader needs the Draco decoder).
- **Realistic exterior**: result 2026-12-09, see estado.md «Stage 5 progress» (gaps: sparse olive trees, shaded east facade,
  white frames in reality).
- **Entrance thresholds**: `apartamento_real.porta()` draws a quartzite-look stone soleira under every entrance door, across
  the wall thickness + 3 cm each side (the 360° photo saw the sky through the floor gap).
- **Pitfalls** (L40–L42): a bake reads only the face's normal side (single planes hide this in renders); openings drawn by the
  neighbouring scene leave holes a panorama shows; check openings, annexes and backdrops before the overnight render.

## 11. Lessons from the user's test of the apartments page (2026-12-10) [REC]
Source: user's test, 6 bugs + «não está perto de estar com qualidade para podermos enviar a um cliente final» (registo 2026-12-10).
- **A «360°» view without a final photo silently falls back to the live 3D**: the builder embeds only final photos, not
  `360_previa/`. Never ship a page whose 360° are not the final photos; fail the build instead of falling back.
- **The web-simplified live 3D is not at the quality of the Cycles renders** and the user judges the page against the renders he
  saw while the interiors were developed: textures at 512 px, one lightmap per room (T3 whole in one 4096 map) at 160 samples
  without denoise, thin edges with almost no lightmap pixels (black lines), metals with only a simple environment reflection.
  Either keep the web 3D at that quality bar or show Cycles renders (decision of 2026-12-10 for this project: maquette renders +
  360° photos; **superseded 2026-12-11, see registo and the lessons below: the interactive 3D comes back at render quality, the
  maquette stays as one view**).
- **Do not draw plan walls/caps over scene walls** (z-fighting: black/white flicker; a vase appears inside the wall).
- **Do not export the `contexto*` stand-ins of neighbouring rooms/apartments** into a room's 3D (T1 showed T2).
- **Entry hotspots** must be whole (not clipped by or inside objects); smaller is fine. Overlays are better as HTML drawn whole
  and placed on floor the camera sees.
- **Export artefacts in a scene (chair backrest missing, vase in a corner) are not model errors**: check the Cycles scene first.
- **Checklist addition (§7)**: before showing the user, put the page's views next to the interior-development renders and compare;
  test every apartment and every room, move the camera (flicker only shows in motion), not just stills.
- **Apartment view = Cycles maquette** (`ferramentas/apartamentos/maquete.py`, `maquete_blender.py`): cut-open model from 24
  angles, 15° steps with a smooth transition; neighbouring rooms in a 360° photo get a circle + name from
  `fotos_360.py --vistas` → `vistas_360.py` → `vistas.json`; photos embedded as the original JPEGs (q92): the hub's `documentos` bucket
  has no per-file limit since 2026-12-10 (WebP via `para_webp.py` / `--webp` only as an option).

### Lessons from the user's test of the maquette page (2026-12-11) [REC]
Source: user's two screenshots (T1, T2) and verdict (registo 2026-12-11); diagnosis confirmed by listing the scene objects.
- **Never let one name prefix mean two things**: in the room scenes (`cenas_mq.py`) `contexto_` named both the neighbouring-room
  stand-ins (`contexto_anexo_*`, light boxes) and real built-ins (kitchen `contexto_bancada_*`, `_col_forno`, `_col_frigorifico`,
  `_ilha*`, `_lava_*`, `_suspenso*`; window frames `contexto_parede_*_caixilho_*`; door leaves/handles `_folha`, `_puxador`).
  The maquette assembly (`maquete_blender.py`) deleted every `contexto*` → kitchens, doors and window frames missing in T1/T2.
  Separate the names (e.g. `vizinho_*` vs built-ins) and make the assembly count what it removes.
- **Outer corners**: the room scenes' walls are single planes; thickening each outwards on its own leaves the corners open.
  Use the plan's wall boxes (with corners) for the maquette shell.
- **T3 was fine because it is one whole-apartment scene** (`apartamento_real.py`): assembling per-room scenes loses things; its
  look is the reference to keep.
- **Check piece by piece**: checking circles, labels and floating lights is not enough; put each view next to the approved interior
  renders and tick off walls, corners, doors, windows, kitchen, furniture (this is what §7 / the checklist addition above already
  asked for). Check the object count per room before and after assembly.
- **Do not replace the interactive 3D with fixed renders** (client-page standard: one interactive 3D with the 360° inside it): the
  user wants to enter the house and move freely, not only from a top view or the 360° photos. The 3D must come back at render
  quality (see the quality bar above); the maquette stays as a view.
- **Process**: at the end of this project, define with the user a path and an order of steps for these pages (open item).
- **More, from building the whole-apartment scenes (2026-12-11, evening)** — each one was found by putting the 3D camera
  where an approved photo was taken (the room scene's camera, moved by the room's `origem`) and comparing:
  - *The plan and the room scenes disagree by centimetres*: a plan wall box stood 5 cm in front of the T1 hall wall and buried
    the round mirror. The box's faces now stand behind each room's own wall plane (ray test), and a gate logs every piece left
    inside a wall box (`ENTERRADOS`).
  - *A room photo hides what crosses its walls*: the T2 bedroom plant's leaves went 37 cm into the next room; in the room's own
    photo the wall hid them. Plants are kept inside their room on assembly.
  - *A stand-in lamp is never a built-in*: the hall scene's `contexto_luz_sala` stood in the real living room and lit it twice.
  - *Curves bake black*: a curve's fill faces down after conversion (the T1 shower base); normals are recalculated before the bake,
    and a gate logs every diffuse material whose baked light came out black (`LUZ PRETA`).
  - *Thin pieces* (branches, leaves) get too few light-map texels: lit live by the room's 360° photo instead; lamp shades glow.
  - *Freshly appended objects* have no world matrices for their children until the scene is updated: measure after an update.
  - *Plan walls of different thickness meet badly*: a 25 cm front wall stuck out 5 cm past 20 cm side walls at every outer corner
    (user: «os cantos na parede da esquerda estão salientes»); wall ends are clipped to the side walls' outer faces and crossing
    tops are kept 1 mm apart.
  - *A stand-in under a new prefix is still a stand-in*: a neighbour's door leaf renamed `embutido_contexto_anexo_*` stayed in
    the bake, 2 mm behind the real leaf, while the web export dropped it → the real leaf baked black. Drop stand-ins by what the
    name contains, not by how it starts, and have the bake use exactly the objects the web shows.
  - *Glass must reach the page as glass*: a Glass + Transparent node tree was exported like a sheer curtain (55 % white) → the
    shower screen was a white panel. The page now draws any `vidro` not marked satin as clear glass.
  - *Each reflection shows its own room*: one 360° photo for every mirror put the living room's TV in the bathroom mirror; each
    reflecting piece now takes the 360° of the room it stands in.
  - *Bake with the scene's own clamp*: the light bake clamped indirect samples at 1.0, the 360° photos at 10. A room lit by
    lamps at dusk (T3) gets most of its light bounced off the inside of the shades — strong single samples — so the clamp
    cut it: furniture and floors black (median 0 of 255 in the lightmap). The exporter now uses the scene's clamp. It also
    darkened the daylight rooms (T1/T2 3D 13–37 levels below their 360°s). A first guess (lamps shut inside their fittings,
    let light through them) made T3 too bright and was dropped: the downlights sit 7 mm below their lens, the shades are open.
  - *A ceiling's face must point into the room*: the bake gathers light on the side the normal points to; the render shades
    either side, so a wrong normal never shows in the photos. The T3 ceilings (one face each, normal up) baked the sky above
    them: blown white. The exporter turns flat ceilings down and flat floors up before the bake.
  - *Compression must keep the light map's precision*: Draco quantised the UVs to 12 bits — a 2-texel grid on the 8192 light
    map — so every thin piece (bevels, desk and chair edges, frames, legs) slid off its island onto the black gaps between
    islands: black lines everywhere, zebra patches on sofas and chairs (user 2026-12-14). UVs now at 16 bits (1/8 texel).
    Test: sample the light map at each triangle's UV centre in the page — a large share of zeros on lit pieces means the UVs
    moved, not the light.
  - *The plan's wall boxes stand behind each room's own wall*, so their sides bake black too: seen from above, a black line
    along every wall top. The page draws them (`parede_plano`) white and lit live, like their tops.
  - Check: compare each room's 3D with its own 360° from the same point (`ir360`, then walk) — mean brightness and the
    ceiling — before sending.
  - *Paper lanterns*: their map carries the wire ribs; drawn glowing they read as black scratches → glow without the map.
  - *Sheer curtains*: lit live they read grey; in the photos they glow with the daylight → drawn as backlit cloth.
  - *An approved photo can be older than the scene* (the T1 hall render 12-08, the scene changed 12-10, a different vase): compare
    with the latest photos (the 360°) when the dates differ.

### One light map cannot hold a furnished apartment (T3, 2026-12-14) [TEC]
The T3 kept its black-and-white patches on chairs, sofas and walls after the UV fix: 227 000 triangles cut by the unwrap
into ~38 000 islands, most of them a few texels each. `exportar_web.py --luz` now splits the light:
- **Light map** for the faces of islands ≥ `--ilha-mapa` (0,01 m² → ~1 600 texels at 8192): walls, floors, ceilings,
  table tops, cabinet fronts — where lamp pools and shadows must be sharp.
- **Light per face corner** (`COLOR_0` = light / K, object `mob_<nome>`) for the faces of smaller islands and for the
  pieces made mostly of them (sofas, chairs, cushions, books, legs, edges). The page draws colour × corner light × K.
- Decided **per island of the light map's own unwrap**, not per piece (whole walls went to corners — openings cut them into
  small faces — and lost the lamps' light) and not per face (the oval table top, a fan of thin triangles, went to corners
  and drew in streaks).
- Cycles bakes a corner **at its vertex**, where a piece touches its neighbours (seams, a picture under its frame, tiles at
  the grout): those corners bake black (dark spots on chairs, black paintings). Each corner is baked on a copy built corner
  by corner, pulled halfway to its face's centre and 2 mm off the surface, seen by no ray; the real pieces cast the shadows.
  Then the corners of one vertex facing the same way share a mean (black outliers dropped) and two blur passes run along
  the surface, never across a hard edge.
- **No decimation of furniture** now that there is no size limit (`--tris 60000 --tris-m2 30000`): at 3000 triangles a piece
  the dining chairs melted and the pleated voile (16 000) broke into strips. T3: 7,2 M → 2,3 M triangles, GLB 23 MiB.
- Corner bake: no auto tiling (Cycles failed reading its disk tiles back for 1,5 M corners).
- Glass (Principled transmission ≥ 0,5) lets light through during the bakes (shadow rays only): the mount behind a
  picture's glass baked black.
- Page: a **dusk scene** (exposure > 1, lamps inside) draws its sheer curtains with their baked light, not the daylight
  glow (which made the T3 voile a white sheet); walking inside, **the windows show the room's own 360° photo** behind
  everything (the scene's context is not exported; the plain backdrop made every window a white panel).
- **Gate that would have caught it all**: put each room's 3D and its 360° side by side *as pictures* (user 2026-12-14:
  «basta fazeres uma comparação visual entre as duas imagens») — brightness numbers alone hid deformed chairs, broken
  curtains, streaks and dark spots.

### Why the T3 3D still read «miserável» next to its photos (2026-12-15) [TEC]
Measured with the page's own pixels (`__nav.R`, mean sRGB of matching regions, photo vs 3D at the same standpoint):
- **Colour management did not match.** The T3 photos are rendered at **5000 K, exposure 2,8** (`fotos_360.py AJUSTES`,
  bathrooms −0,25 in `EXPO_DIV`); the 3D used the scene's own 3,2 and no white balance: peach and 0,4 stop too bright,
  the bathrooms 3,45 stops too bright (washed white). Now `exportar_web.py --temperatura --exposicao` write the photos'
  exposure and Blender's white balance as a **3 × 3 matrix** («wb» in `_luz.json`, measured through `save_render`; 5000 K
  takes 12 % of green out of red, not a per-channel gain) and the page applies it before its AgX (a borrowed tone-mapping
  slot); `pagina_navegacao.py` warns when the light file and the photos disagree and gives each room its photo's own
  exposure (eased while walking; mirrors use their room's). After it, walls 210/193/173 vs photo 206/187/169.
- **Window panes lit live** read as a white sheet in front of the window photo: faded while walking (the photo already holds
  the glass as Cycles saw it). The window then matches the photo (130/109/88 vs 130/106/83).
- **The colour atlas was too coarse**: one 4096 atlas for 928 m² of baked surfaces = **70 px/m** (1,4 cm a texel): wood
  grain, velvet and the kitchen fronts read as smudges or flat colour up close. Plain wall finishes (half the area) now
  get an atlas of their own (`--atlas-liso`, `--densidade-lisa 100`); furniture, floors and fronts the big one
  (`--atlas-max 8192`).
- **OIDN blotches in the light map**: at 256 samples the denoiser leaves broad soft blotches (chairs, walls near corners):
  client pages bake the light map at 1024 samples.
- **Thin strips** (door frames, mouldings, shelf edges, a few texels wide in the light map) read as wavy mottled bands:
  islands narrower than `--largura-mapa` (3 cm, island area over its length along its main axis) take corner light.
- **Designed colours on scanned pieces were dropped**: a piece with its own UVs and an image went to the page as the bare
  image, even when the scene tints it (Mix multiply by a colour, a greyscale remap): the terracotta and sand vases and
  pots (T1 4, T2 5, T3 6 materials) came out the scan's white with its pattern. Only a bare image is passed through now;
  anything between the image and the base colour is baked into the atlas. Found by picking the odd pixel in the page
  (hide half the materials, re-render, keep the half that changed it).
- Checked and not the cause: the dining chairs' mean colour already matched the photo (velvet sheen not needed in the
  colour); the normal maps do not reach the light bake (the materials are simplified first).
- **Lamps shut in by their shades** (evening, from the 9-room gate: the hall read 166/135/109 against its photo's 206/179/156,
  0,6 of the light): the export simplifies every material to one opaque Principled *before* the light bake, so a lamp inside a
  translucent shade lit nothing. A ray probe from each lamp (600 directions, first surface hit) found the T3 hall rice-paper
  pendant 100 % enclosed, the linen shades 54–70 %, the T2 island and bedroom pendants 98 % (opal glass), the T1 hall pendant
  100 %, and window lights behind voile. `exportar_web.py` now keeps a copy of each material light goes through (Translucent or
  Transparent BSDF, thin transmission, subsurface) and puts it back in its slots only while the light is baked (`LUZ_ORIG`);
  the shade then glows in the light map as in the photo. Quick test (64 samples): hall 210/187/164, all nine rooms within ~10.
- **three's AgX is not Blender's**: the page's tone curve (Filament's polynomial) gives mid grey 128 where Blender's AgX
  gives 118, and a warm brown (0,2 / 0,12 / 0,06) 133/107/82 against 123/94/64: the 3D read paler and cooler than its photos
  (bathrooms +14–20 in blue). The page now uses Blender's own curve, measured on the grey axis through its view transform
  (65 points, Blender 4.4 and 5.2 identical), for «None» and for «AgX - Medium High Contrast» (until then faked as a 1,2× push,
  off by 0,04 in the dark mid-tones). After it the nine T3 rooms are within ~6 of their photos (whole-frame means).
- **No reflection in a light map**: lacquer, kitchen fronts, the table and the tiles lacked their sheen (the baked materials are
  unlit colour × light). `brilho_web.py` reads each glossy non-metal's real roughness, F0 and coat from the node trees
  (textured sockets on their mean; the GLB keeps 0,6 for any textured roughness) into `<nome>_brilho.json`; the page adds a
  Fresnel reflection of the room's own 360° photo, box-projected into the room's box (plan contour × floor to ceiling, looked
  up from the photo's eye: the window lands in the worktop under it). The photo is first turned back into the scene's light
  (Blender's AgX curve and the white balance undone), otherwise it went through both twice and greyed the walnut.
  Measured against the photos: the kitchen upper fronts 111/69/43 vs 110/68/37 (102/58/33 without), the column side
  136/96/67 vs 134/95,65. Two corrections from the same check: **low surfaces reflect less** (from 0,1 m up over 1 m, never
  under 0,2: one photo at eye height does not know the sofa and table a TV unit or base cabinet sees; in full they read
  +12–19 levels lighter), and the inverted photo is **capped at 2** (AgX's flat top turns a lit shade into a lamp).
- **Metals, mirrors, glass and plants reflect the same linear, box-projected photo of their own room** — split per triangle,
  because the export joins a material's pieces across the flat: one room per mesh (by its centre) put the WC brass taps in
  the corridor's box, where they reflected black. Before, the photo was used as it was, with hand factors (0,85; mirrors 1,35;
  plants 1,6): the brushed-brass pendant and candlesticks read dark and striped, the WC fittings black. Now brass reads warm
  as in the photos and the T3 bathrooms are within 1–4 levels of them (whole frame).
- **The colour bake read every procedural material in the wrong object's space.** `exportar_web.py` joins the pieces into
  one object before baking the colour atlas (one bake pass instead of one per object), and nearly every procedural
  material (57 in the T3, 51 in the T1: walnut, oak, fabrics, rugs, floors, tiles) draws on its **Object** coordinates — so
  after the join every piece was drawn as if it stood in another object's frame. The T3 dining table's planks (Object Y
  every 12 cm) ran diagonally across the top, coarse and striped, where Cycles and the photo show fine planks along it in a
  smooth reddish walnut. Fix: before the join each piece's own coordinates go with its vertices (`dc_obj`, `dc_gen`
  attributes) and the materials read them back (`coords_proprias`). Check for every new scene: a Cycles render of one
  procedural piece next to the page's atlas from the same eye.
- **T2/T1 photos come from other scenes than their 3D.** `fotos_360.py` renders the T2 and T1 360°s in the library's room
  scenes (`mq_q1.blend`, `t1_sala.blend`…), each lit on its own; `exportar_web.py` bakes the whole apartment's scene. The T3
  (photos and bake from one scene) matched room by room; the T2 bedroom 1 read −20 levels on walls, ceiling and bed
  alike (its room scene had twice the light) and the hall −10. Fix on the page: a 3D-only exposure step per room
  (`pagina_navegacao.py` `AJUSTE_3D`, measured: bedroom 1 +1 EV → 230/227/235 vs 229/227/233; hall +0,3). The balcony is not
  an exposure matter: its photo has the site around it (neighbours' shade, the site model's own facade), the bake does
  not. Better for a new project: render the 360°s and bake the 3D from the same scene.
- **Daylight voile is drawn in the photos' white** (#f6f3ee, opacity 0,9): since the procedural voile is baked into the
  colour atlas, the old «map × 1,12» drew the T2 curtains as grey sheets (185–193 vs the photos' 243–253).

### Black lines on the edges of furniture, walls and windows (T2, user 2026-12-15) [TEC]
The user saw black lines «nas arestas dos objetos e das paredes e janelas» of the T2 3D. Picking the odd pixel (hide half
the materials, then the colour map, then the light map) found three causes, now fixed after the export by two tools
(both keep the original as `<f>.orig.*` and always start from it):
- **Faces smaller than a texel of the colour atlas** (piping, cushion seams, bevels: 69 989 T2 faces) got no texel of
  their own and drew the atlas background, black. `atlas_ilhas.py <glb>` paints each such face over its texel footprint
  with the colour of the nearest baked corners of the same material in 3D (KDTree), then fills what is left of the
  background from the islands beside it. A material black on most of its faces is left alone. The GLB keeps its
  original date: `pagina_navegacao.py` embeds a light map only if it is no older than its GLB − 600 s, and a
  re-saved GLB dropped the whole light map (the T2 read flat grey).
- **Light-map texels inside a neighbouring piece** (a cushion inside the next one, a frame against a wall) bake black
  and bilinear filtering pulls them onto the visible side as a dark line. `preencher_luz.py <x_lm.jpg>` (Blender; reads
  the GLB beside it) rasterises the faces on the map (`luz_buracos.cobertura`: the empty map between islands is never
  touched) and refills the black texels (≤ 10/255) within 2 texels of a lit one or in a black patch thinner than
  7 texels, from the lit texels around them (push-pull, `luz_buracos.preencher`); then the dark specks a JPEG and the
  denoiser leave (grey closing 5 × 5, 1,6 ×).
- **Faces with no lit texel at all** (the 18 mm edge of the hall wardrobe side, packed in the map beside other dark
  strips: a 1-pixel black line down the whole wardrobe) take the light of the nearest lit corner of the same material
  in 3D (`atlas_ilhas.pintar` on the light map).
- What must stay black, stays: metals, mirrors, glass and lamps (Metallic > 0,5, transmission, emission: no diffuse
  light, their islands guarded), and a piece black as a whole (the matte black shower head: filling it from its
  neighbours in the map turned it grey, 74–98 against 48–53 baked). A first version that filled every black texel did
  exactly that: **fill only near light, never a whole island**.
- The same rules now run inside `exportar_web.py` on the raw bake, before the JPEG (checked 2026-12-16 on a CPU test
  of the T1, 8 samples: K normal, both counts logged — `luz: N texels pretos junto a texels com luz preenchidos; M faces
  sem luz nenhuma pintadas do 3D` — and the same black-light gate as before). `--alisar` stays a step after the export.

### T3 final against its photos (2026-12-16) [TEC]
Light map at 1024 samples, both passes above: the nine rooms within ±6 levels of their photos (whole frame). Three
things still read wrong next to the photos, found by picking the odd pixel:
- **Lamp shades at dusk** drawn as a fixed glow (colour × 1,6) read grey-white, 193/187/175 against the photos'
  245/232/220: when the lamps are the only light (`exposicao` > 1) the page now draws them × 12 in a warmer tone
  (1 / 0,66 / 0,34), measured on the four T3 rooms with a shade (bedrooms within 2–8, living room 13). Daylight
  scenes (T2, T1) keep the old glow.
- **Brushed brass came with anisotropy** (KHR_materials_anisotropy) but tangents from a baked unwrap: the living-room
  pendant bar read as black and gold stripes 2 px apart, the rain shower head white with black dots. Metals are drawn
  isotropic (stripes: deviation 34 → 5 levels along the bar).
- **Blotches on the corridor door frames** (plain lacquer, `AR_lacado`): the light bake's noise on narrow islands in a
  dim corridor, already in the raw bake (not the passes). `preencher_luz.py --alisar <regex>` smooths the light inside
  that material's faces only (normalised box blur that takes no texel of another piece).

### T1 with the approved files (2026-12-17) [TEC]
The T1 final at 1024 samples died twice on the home PC (switched off at night), so the page keeps the T1 of 11/12 (8192 px,
the version the user approved) with both passes run after the export: `atlas_ilhas.py` painted 12 901 faces under a
texel, `preencher_luz.py` refilled the holes and painted 23 178 unlit faces from 3D. Same frame before/after: 100–1 040
pixels per room 30+ levels lighter (the worktop seams, the slatted-wall edges), none darker, mean +0,1–0,3. The whole
frame then read 8–19 levels darker than the photos in every room; per-room steps measured on the page (`AJUSTE_3D`: sala,
cozinha, hall +0,4 EV, quarto +0,3, wc +0,2) bring it within the T3 band (−5…+1). Still off: the vase on the TV unit
reads as the scan's white with black marks (terracotta in the photo): these 11/12 files predate the exporter fix of
2026-12-15 (a tinted scan is baked, not sent as its bare image) — it comes right with the T1 final; re-measure the T1
steps on that export.

**T1 final (same evening).** Exported on the RTX 2060 at 1024 samples, 8192 px (light 2 994 s, vertex light 306 s, whole
run 58 min, K 13,68, GLB 17,4 MiB), with the black-line passes inside the exporter: «LUZ PRETA» down to 13 materials
(only pieces rightly in the dark or under others: the LVT under the bed, picture mounts, book pages, appliance frames).
The vase on the TV unit is terracotta, the slat edges and worktop seams have no black lines. At the steps set for the
11/12 files the frame read 2–8 levels lighter than the photos; the new steps (sala +0,2 EV, cozinha +0,25, hall +0,15,
quarto +0,15, wc 0) put every room within −3…+1. These files replace the 11/12 ones (kept in `_trabalho/t1_passes_1112/`).

## 12. Target UI of the 3D visit and surroundings for single houses (user 2026-12-11) [REC]
Source: two reels the user sent (verbatim in `registo-conversas-2026-4.md`, 2026-12-11; the videos stay on the PC).
- **UI target**: the user likes the flow and loves the UI of a dark, glassy house-tour page (reel «Claude killed boring house
  tours»); its house is static AI images, ours is a real 3D model, «but apart from that ours should be very similar».
  **Decision (user 2026-12-11, refines the above)**: in our houses the client keeps navigating the **real 3D model** with
  the mouse or by touch on mobile (orbit, zoom); from the reel we take **only the UI (look)** and **the way of navigating
  into and through the 360° renders** (the top-down cut-away aerial and the static-image flow are NOT the target).
  Elements to take from the reel:
  - Look: dark glassy UI; house name + place top-left; segmented views; floor switch; compass; thin uppercase labels.
  - On the interactive 3D: numbered room markers; hover (desktop) / tap (mobile) card with number, room name, one line and
    «abrir 360°».
  - Into the 360°: zoom + blur transition; compass dial with live angle; level + room name; room list; call-to-action
    button; exterior hotspots with thumbnails.
  Status: preference, not yet built or designed.
- **Surroundings ambience**: «how the ambience around it makes the house look better instantly and even more real».
  Wanted for **single houses**, like Ribamar but at better quality; **not needed for the apartments project** (user).
  Pay close attention to texture detail, colour, ambience and light so that everything matches (one grade, one time of day).
- Art-direction lessons from that reel: see `conhecimento/insights.md` 2026-12-11.

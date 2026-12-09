# 11 · Lessons from the user's verdicts (DC)
Rulebook v1.0 (2026-11-27). Format: manual §16.2; classification: §16.3 (`09-metodo-qualidade.md`). Tags: see
`../design-interiores.md`.

One entry per verdict (approval with remarks, rejection or correction). A lesson is not automatically a rule: an
**execution error** is fixed in the model or the process; a **client preference** stays with that project; a **recurring
principle** becomes a guideline (in its topic file, citing the lesson) only after it holds in several contexts; a
**technical requirement** carries its source. The user's taste for DiscoverCasa's standard pages is a company preference
and goes to the style sheet or topic file with the user's words.

Entry format:
```
### Ln — YYYY-MM-DD — <piece / room / style> — <class: execution error | client preference | recurring principle | technical requirement>
- Problem: … (the user's words in Portuguese, as written)
- Context: room, dimensions, style, users, pieces involved
- Correction: what changed and why (file / tool)
- Resulting guideline: … — Applies when: … — Exceptions: …
- Filed in: <topic file / style sheet / none (execution error)>
```

## Lessons
### L1 — 2026-11-27 — Extending table page, sideboard with vases — execution error
- Problem: «o movel no fundo da sala esta na vertical e os vasos/jarros estão a flutuar da fix nisso»
- Context: real room of the extending-table page; Poly Haven sideboard imported as 3 roots (body + 2 doors), each
  rotated about its own origin, so the parts came apart and the vases stood on air.
- Correction: one common pivot for all roots of an imported multi-part scan; verified in a new render
  (`ferramentas/movel/blender_mesa.py`).
- Resulting guideline: imported multi-part scans are placed by ONE pivot, and placement is checked in a render that
  shows them (with what stands on them) before delivering — Applies when: any scan with several roots — Exceptions: none.
- Filed in: none (execution error); also here L2–L3 below, from Claude's own checks.

### L2 — 2026-11-27 — Extending table, marble — execution error (Claude's own check)
- Problem: Poly Haven `marble_01` proposed as slab marble; it is a stone paving with joints.
- Correction: ambientCG Marble021 (CC0), accepted by the user.
- Resulting guideline: look at a scan's/texture's preview before proposing it. Filed in: none.

### L3 — 2026-11-27 — Extending table, contact shadows — execution error (Claude's own check)
- Problem: contact-shadow blur with zero padding drew a frame on the rug.
- Correction: pad with edge values and feather the edges. Filed in: none.

### L4 — 2026-11-28 — CQ sofa (PEC-CQ-18), seat and back cushions — recurring principle (to confirm)
- Problem: «não, a textura e a grossura das almofadas do sofá ainda não estão boas»
- Context: contemporâneo quente living room, low deep linen sofa, reference REF-CQ-04 (thick, plump cushions with a
  visible slubby weave). Ours: seat cushions 13 cm thick with 6 cm edge radius, back cushions 22 cm deep — they read as
  slabs; the linen weave at its real 0,27 m tile was sub-pixel and invisible at viewing distance.
- Correction: seat cushions ≈ 19 cm thick, edge radius ≈ 8–9 cm, more crown and side bulge; back cushions ≈ 26 cm deep
  and taller; deck lowered so the seat stays ≈ 0,44; fabric weave scaled up to read at 1–3 m, stronger relief and slub
  variation (`ferramentas/biblioteca/pecas_cq.py`).
- Resulting guideline: deep "contemporary warm" sofas have thick, plump cushions (seat ≥ 18 cm, round edges); fabric
  texture must read at the camera distance of the page renders, not only at its true thread size — Applies when: any
  upholstered piece in close-up or mid-shot — Exceptions: tailored, thin-cushion styles (classic Danish, mid-century).
- Filed in: `05-pecas.md` §8.2 (via L6); confirmed by the approval of 2026-12-02.

### L5 — 2026-11-28 — CQ armchair (PEC-CQ-67), seat — execution error
- Problem: «o cadeirão no sítio de sentar tem tipo um relevo que não permitiria a ninguém sentar lá de resto está bom o cadeirão»
- Context: the seat cushion was a narrow (≈ 38 cm), tall block standing between the arm rolls, on top of the body —
  a pedestal, not a seat.
- Correction: the seat fills the whole width between the rolls (its sides tucked under them), sits below the roll tops
  (seat ≈ 0,44, rolls ≈ 0,60) with a gentle crown.
- Resulting guideline: a seat must be sittable — full width between the arms, below their top, no ridges; check it in
  the front close-up before showing — Applies when: any armchair/sofa — Exceptions: none.
- Filed in: none (execution error); the check goes into the agent's review list.

### L6 — 2026-11-28 — CQ sofa (PEC-CQ-18) v2 — recurring principle (to confirm)
- Problem: «aquelas saliências que tem nas laterais e nas beiras das almofadas que não é suposto existirem … a parte de
  trás do sofá é suposto ser reta e a almofada encosta lá … As almofadas têm um aspeto muito sólido devem parecer mais
  "fluffy"» (annotated captures: arm sides, seat-cushion front/bottom edge, back cushions).
- Context: seam modelled as a groove with a puff each side (read as lips), side bulge on the arms, a low back panel with
  back cushions rising above it in a wavy line, strong linen relief (read as plaster).
- Correction: plain seam groove, top edge only on seat cushions, no bulge on the arms; a straight upholstered back panel
  as high as the back cushions, which stand upright and lean ≈ 7° on it; 'fluffy' profile (a full belly that falls near
  the edges, `perfil` 3) on seat, back and throw cushions; softer linen (less relief, more sheen).
- Resulting guideline: [EST] contemporary deep sofas: clean arms, straight back panel, upright back cushions leaning on
  it; cushions read soft — full belly, soft edges, no ridges or lips, fabric relief subtle — Applies when: upholstered
  pieces of the warm/minimal styles — Exceptions: tufted, piped or tailored designs on purpose.
- Filed in: `05-pecas.md` §8.2.

### L7 — 2026-11-28 — CQ armchair seat lost — execution error (found by Claude in the user's capture)
- Problem: a white slab floated in front of the sofa; it was the armchair's seat with no material and no parent (an edit
  turned the rest of the line into a comment).
- Correction: seat restored; `render_peca.py` prints «AVISO peça solta ou sem material» for any such part.
- Resulting guideline: before showing a render, look for objects that do not belong (the check does it). Filed in: none.

### L8 — 2026-11-28 — CQ sofa (PEC-CQ-18) v3, back view — recurring principle
- Problem: «essas saliências nas almofadas não podem existir, não é algo comum. as partes laterais do sofá e a parte de
  trás devem ser uma peça só apenas e estar interligadas não se notar as separações» (back view: cushion tops and the
  arm–back joints circled).
- Context: back cushions with a top seam and a flat-topped 'fluffy' profile → a rim along the top; arms and back built
  as separate blocks → visible joints.
- Correction: arms, back and seat deck built as ONE upholstered body (union, voxel remesh, light smoothing) — no joints;
  sofa cushions without seam grooves, smooth dome profile.
- Resulting guideline: [EST] an upholstered sofa frame (arms + back + base) reads as one continuous piece; seams are not
  modelled as grooves on these cushions (they read as ridges) — Applies when: upholstered frames and cushions of the
  warm/minimal styles — Exceptions: visible piping or tailored seams as a chosen detail, shown in the reference.
- Filed in: `05-pecas.md` §8.2.

### L9 — 2026-11-28 — CQ sofa cushions' corners — recurring principle
- Problem: «os corners das almofadas que fazem parte do sofá … estão bastante diferentes e demasiado rounded, usa a imagem
  de referência e da zoom nos detalhes»
- Correction: zoom into the reference before modelling a piece's details: REF-CQ-04's seat cushions are box cushions
  with tight edges (r ≈ 3 cm), a domed top and vertical puckers on the front; its back cushions are knife-edge cushions
  (full belly, pinched corners) — and thick: «as almofadas traseiras estão demasiado finas» (2026-11-28) → ≈ 12 cm
  boxing at the edge, ≈ 27 cm at the belly, rounded top edge. Rebuilt that way.
- Resulting guideline: [TEC] read the reference zoomed in (crops ×3–×4) before modelling, and match the cushion
  construction (box vs knife-edge), edge radius and corners to it — soft does not mean round everywhere — Applies when:
  every upholstered piece — Exceptions: none.
- Filed in: `.claude/skills/analise-referencias/SKILL.md` (zoom crops) — pending; this lesson.

### L10 — 2026-11-30 — Extending table, wool_boucle — execution error (Claude's own check)
- Problem: Poly Haven `wool_boucle` proposed as the bouclé; its colour map is a black-and-yellow check pattern.
- Correction: use only its relief (normal map) with our own cream colour.
- Resulting guideline: a scan's name is not its look — preview the colour map before using it (same lesson as L2, `marble_01`).
- Filed in: none.

### L11 — 2026-11-30 — Extending table, dry branches — execution error (Claude's own check)
- Problem: scanned branches lie along their long axis, so they lay flat in the vase.
- Correction: stand them up from the thick end.
- Resulting guideline: orient a scan by its real use (base, up axis) before placing it. Filed in: none.

### L12 — 2026-11-30 — Extending table, walnut texture — execution error (Claude's own check)
- Problem: the walnut WebP lost quality on each run of `aliviar_mesa.py` (re-encoded from its own previous output).
- Correction: always re-encode from the original scan.
- Resulting guideline: never re-encode a lossy texture from its own previous output. Filed in: none.

### L13 — 2026-11-30 — Extending table, room bake — execution error (Claude's own check)
- Problem: baked without the static furniture that blocks the lamps: the pendant's glow and the table lamps lit the cream
  rug and the room bounced orange (page walls 139/107/84 vs Cycles 136/126/113).
- Correction: bake the room with the table (closed) in place.
- Resulting guideline: bake with the static furniture that shadows the lamps. Filed in: none.
- Amended 2026-12-01 (see L15): the diagnosis was incomplete. Baking with the table in place is right (static furniture
  that shadows the lamps belongs in the bake) but it did not remove the cast: the page was still amber (136/107/79 vs
  Cycles 134/121/106) because the Cycles previews had removed the front wall (L15).

### L14 — 2026-11-30 — Tone mapping check (Claude's own check)
- Finding: three.js AgX and Blender AgX on test colours agree within ~5/255 (three slightly brighter): tone mapping is not
  a cause of colour differences between page and Cycles. Filed in: none.

### L15 — 2026-12-01 — Compare against a reference made under the same conditions (Claude's own check)
- Problem: the Cycles previews (the reference for the page's colours) removed the walls toward the camera (hide_render),
  so in «geral» and «frente» blue sky light poured in; they were bluer and brighter than the real closed room, and the page
  (baked closed, correct) looked wrongly amber next to them. Interior mean (linear): closed 0.079/0.034/0.014, open
  0.113/0.084/0.064; Cycles with the wall invisible to the camera only matched the page.
- Correction: previews hide the walls toward the camera from the camera only (visible_camera = False); the room stays
  closed for the light. Plus a camera white balance (linear RGB multiplier, luminance kept, before AgX; shared uniform
  in the page, EXR × balance in Cycles): day [0.7788, 1.0265, 1.3882] (0.5 × the correction toward the open room; 0.75
  and 1 turned the garden teal and the room grey), night [1, 1, 1] (warm lamps wanted). `mesa_extensivel.json` "luz.balanco".
- Resulting guideline: a cutaway preview that removes a wall is a different lighting situation: compare only against a
  reference made under the same conditions. A closed room under a low orange sun is amber in linear light: balance the
  camera (white balance, as a photographer would), do not relight the room. Applies when: calibrating a page against
  Cycles renders. Filed in: `07-realismo-digital.md`.
- Result (2026-12-01): "luz.pagina" recalibrated against the new previews (exposure day 1.1 / night 1.0, was 1.6 / 0.85
  — superseded); page vs Cycles means within ~4/255 (day geral 85/86, pormenor 99/98, frente 82/79).

### L16 — 2026-12-01 — One reflection panorama overstates rough reflections far from where it was taken (Claude's own check)
- Problem: the page's oak floor by the front wall showed pale grey (184/190/195 vs Cycles 92/72/61): the reflection
  panorama was taken at the room's centre (0, 0.95, 0), where the window fills a far larger angle than from the floor
  near the front wall, so rough reflections there saw the bright sunset sky.
- Correction (`ferramentas/movel/modelo_mesa.html`): (a) box-projected reflections for every piece inside the room (the
  reflected ray is followed to the room's walls, then looked up from the centre); (b) probe normalisation for surfaces
  with a lightmap: reflection × (local baked irradiance / the panorama's irradiance for that normal, at most 1) ×
  "reflexo_sala" (day 0.2 / night 1.0), dielectrics only.
- Resulting guideline: a single reflection panorama overstates rough reflections far from where it was taken: box-project
  and normalise by the baked light; never normalise metals by a diffuse bake (their baked light is zero: the brass lamp
  and the pendant bar went black). Known small difference left: bronze legs' inner faces paler than Cycles (no brushed
  anisotropy in the page). Filed in: `07-realismo-digital.md`.

### L17 — 2026-12-01 — Extending-table page, overall quality — recurring principle (user verdict)
- Verdict (user, 2026-12-01): «First i liked the quality of this one a lot more !!» — the extending-table page rates clearly
  above the earlier pages; the user asked that the method be taught to the agents.
- Resulting guideline: the method behind it (late-afternoon look with lamps on, styling density, materials with relief,
  garden depth, bake vs real-time light, AgX + white balance, box-projected and normalised reflections, references under the
  same conditions, calibration with numbers, budgets, staged approval for large projects) is in `13-pagina-3d-realista.md`;
  use it as the quality bar for new pages. Applies when: any client or showcase page.

### L18 — 2026-12-01 — Senhora da Hora site sketch, balconies half over windows — execution error (user verdict)
- Verdict (user, 2026-12-01): «algumas varandas estão no meio das janelas o que não faz sentido.» (circled in the top-view
  screenshot of the stage 1 sketch).
- Resulting guideline: a balcony is centred on one door opening and never half covers a window; build balconies from the
  door openings of the facade grid, not from the balcony column of Street View alone. Applies when: any facade or building
  model with balconies. Same verdict: roads and neighbouring buildings must match the map (see `insights.md` 2026-12-01).

### L19 — 2026-12-01 — Senhora da Hora T2 grey 3D, balcony with a gap — execution error (user verdict)
- Verdict (user, 2026-12-01): «a varanda está afastadas da parede, tem tipo um gap ou um buraco.» (circled in the T2 grey 3D).
- Cause: the model drew only the front parapet; the open sides had none, so the balcony read as detached from the wall.
- Resulting guideline: a balcony in a 3D model needs its parapets on every open side (front and both sides); a front-only
  parapet reads as a gap. Check each balcony in a close view from the side before delivering. Applies when: any building
  or apartment model with balconies or terraces.

### L20 — 2026-12-01 — Senhora da Hora style boards, decoration missing — recurring principle (to confirm)
- Verdict (user, 2026-12-01): «penso que faltam elementos de decoração no quadro de estilos. Faz questão de os incluir»
- Context: the stage 3 boards (approved the same day) covered palette, materials and furniture; decoration was not shown.
- Correction: each board got a per-room "Decoração" section (`dados/estilos.json` "decoracao": T3 39, T2 19, T1 23 items).
- Resulting guideline: a style board includes the decoration per room (art, textiles, ceramics, books, plants, lighting
  accents), not only palette, materials and furniture — Applies when: any style board or style proposal — Exceptions: none
  known (confirm in other projects). Filed in: `09-metodo-qualidade.md` (checklist).

### L21 — 2026-12-02 — CQ sofa back cushions + imperfections — recurring principle
- Problem: «ainda precisam de parecer mais almofadas, de ser mais fofos e ter mais grossura tal como na imagem, deves
  também ter algumas imperfeições para dar enhance no realismo (like creases, sun faded, …)»
- Correction: back cushions as big plump pillows (thicker belly, soft rounded top that droops forward under its own
  weight, corners pinched to points — a small edge radius ≈ 2,5 cm: «os cantos muito redondos», 2026-12-02);
  imperfections chosen for washed linen: soft creases radiating from the corners and a
  compression crease where a back cushion meets the seat, a slight sitting dent in each seat cushion (not equal),
  fabric a touch lighter on the faces the light reaches and a little warmer/darker deep in the folds.
- Resulting guideline: [EST] realism needs controlled imperfection that belongs to the material — washed linen
  creases and dents, it does not pill; leather wrinkles and patinas; bouclé compresses; wood marks at edges — never
  random noise, never mess (manual §12.7) — Applies when: every soft piece in a close-up — Exceptions: brand-new
  product shots.
- Filed in: `07-realismo-digital.md` §12.7.

### L22 — 2026-12-02 — CQ travertine coffee table proportions — company preference
- Problem: «deve ser um pouco mais baixa e o tampo da mesa com mais largura e comprimento e menos grossa»
- Correction: 1,00 × 0,55 × 0,36 → 1,20 × 0,70 × 0,32; top 6,5 → 4,5 cm; then «faz 1,20 x 1,00 m e com 3,5 cm de
  grossura» → approved at 1,20 × 1,00 × 0,32 with a 3,5 cm top; then «mudar de 1,20x1,00 para 1,50x0,90» (it left only
  0,40 to the sofa and to the TV unit in the T3) → 1,50 × 0,90 × 0,32.
- Resulting guideline: [EST] contemporâneo quente coffee tables: low (≈ 0,32) with a large, slim stone top — the
  user's taste for DiscoverCasa pages; check the clearance to the sofa (≥ 0,40) when the top grows — Applies when: CQ
  living rooms — Exceptions: small rooms where 1,20 × 0,70 blocks the passage.
- Filed in: this lesson; `pecas_cq.mesa_centro_travertino` defaults.

### L23 — 2026-12-02 — previews must show a piece where it belongs — execution error
- Problem: the dining pendant was previewed over the living-room coffee table; the user judged it there («para uma sala
  de estar não») though it is «bom para uma sala de jantar».
- Correction: approved for the dining table; the living-room scene no longer shows it.
- Resulting guideline: [TEC] an approval render shows the piece in its real context (a pendant over its table, at its
  height) — never parked in another room for convenience. Filed in: none (execution error).

### L24 — 2026-12-02 — floating and doubled parts: a solid's height set on its centre — execution error (user verdict)
- Problem: on the per-room review the user saw «duas Tv's e o livro e o vaso estão a flutuar»: `prisma_arredondado` puts
  its origin at mid-height and several pieces overwrote its location with a tuple, so the given height landed on the
  centre — the TV screen sat half below its body (read as two TVs), the TV unit hung 17,5 cm low (its decor floated),
  the book pages, sideboard doors and candlesticks were off too.
- Correction: every such placement fixed (`+= base` or `base + h/2`); a checker lists `X.location = (…)` right after a
  prism (`_trabalho` script `achar_prisma.py`, to fold into the render's loose-part check).
- Resulting guideline: [TEC] place a prism by adding to its z, never by assigning a tuple; before showing a room, look for
  anything floating or doubled in the wide view (contact = physics).

### L25 — 2026-12-02 — cloth and decor must rest on their support — recurring principle (user verdict)
- Problem: the throw on the sofa arm sat inside the arm and stood off its sides («tem de estar pousada, essa é a
  física»); one herb pot hung over the worktop's end («um deles está a flutuar»).
- Correction: the throw now follows the arm's section (flat top, the arm's corner radius, down both faces), its inner end
  lying on the seat, fringe at both ends; herbs reduced to two pots well inside the worktop.
- Resulting guideline: [OBR] a draped textile is built from the support's own section (its underside touches it); a
  decor object's whole footprint sits on its support — check the edges, not only the centre.

### L26 — 2026-12-02 — dining chair and table: follow the reference's anatomy, never pierce upholstery — execution error
- Problem: the chairs were «muito diferentes da referência» (a thin wooden back band instead of REF-CQ-06's upholstered
  curved shell) and «a madeira que suporta a parte superior está a entrar dentro da almofada»; the table read too
  smooth («a textura pode ficar mais realista e mais próxima da imagem»).
- Correction: chair rebuilt as REF-CQ-06 — an upholstered horseshoe band 0,13 × 0,06 on the rear legs, which stand behind
  the seat cushion; taupe plush; the table top in 12 cm staves with per-plank tone and figure streaks (`M.tabuas`).
- Resulting guideline: [TEC] model a reference piece's structure part by part (what carries what) and check that no
  support passes through a cushion; solid-wood tops are planks, each a little different, never one uniform veneer.

### L27 — 2026-12-04 — the dining chair, second round: plan shape, structure, edges, grain direction — execution error
- Problem: the back was «too round … not a semi circle … more like the bottom part of the circle and then they narrow on
  the tips and are rounded in the tips»; the velvet was «way off»; the seat «a rectangle»; then «the base of the chair is
  just 4 pieces of wood that cross in the middle and the pillow sits on top of that» and the reshaped cushion had «things
  on the corners». The table still looked «fake»: the photo veneer's grain (running up the image) had been mapped across
  the planks.
- Correction: back swept along a superellipse U, tapering in height and thickness to hemispherical tips; seat cushion
  lofted from a rounded-trapezoid outline (clean corners) on a walnut cross, no frame; plush velvet with sheen and pile;
  walnut grain drawn along each plank (`M.nogueira_veios`), the veneer kept for pores; a chair-only scene renders top /
  three-quarter / side / back beside the reference before the room.
- Resulting guideline: [TEC] judge a piece's outline from above and from the side against the reference before
  detailing; build what carries what exactly as the reference (here the cushion IS the seat); check a texture's grain
  direction against the piece's real grain before tuning colour.

### L28 — 2026-12-04 — a texture's grain: look at the image, not at a comment — execution error (own preview review)
- Problem: `pecas_mq._veio_horizontal` assumed the red_oak_veneer photo's grain runs up the image (as the walnut in L27);
  it runs across. Every oak front meant to read as a horizontal board (vanity drawer, bed rails, chest and bedside
  drawers, island) came out with vertical grain in the T2 preview.
- Correction: the mappings swapped — `carvalho_h` (boards, fronts, tops) is the plain box projection, `carvalho` (legs,
  uprights, tall panels) is turned 90° about y (`_veio_vertical`); the low oak headboard moved to `carvalho_h`.
- Resulting guideline: [TEC] before writing a grain mapping open the texture image and see which way the grain runs;
  then check one front and one leg in a close-up preview.

### L29 — 2026-12-04 — chairs face the table — execution error (own preview review)
- Problem: in the T2 preview every chair (dining, desk, balcony) stood with its back to the table: the rotation was
  reasoned from mobiliario.json's chair «frente», which is the pull-out side (the clearance behind the chair), as if it
  were the seat front.
- Correction: each chair turned 180°; `pecas_mq.cadeira`'s docstring now says the seat front (−y) points AT the table and
  that mobiliario's «frente» is the opposite side.
- Resulting guideline: [OBR] a chair at a table or desk has its seat front (front legs) toward the table edge; in every
  preview with chairs check that the backrest is on the far side from the table.

### L30 — 2026-12-04 — thin glass: reflect on the front face only — execution error (own preview review)
- Problem: the T2 shower screen (8 mm extra-clear) read near-black at an angle: `vidro_arquitetura` mixed a Fresnel
  reflection on both faces of the solid pane; on the back face that is total internal reflection, so the ray bounced
  between the faces until the glossy bounces ran out.
- Correction: the Fresnel factor is multiplied by (1 − Backfacing) — the back face is pure transparency.
- Resulting guideline: [TEC] a solid glass pane with a mixed transparent/glossy shader takes its reflection on front
  faces only; check glass at a grazing view, not only face-on.

## Navigation test page, round 1 (2026-12-09, Senhora da Hora; user verdicts on seven screenshots, registo 2026-12-09)

### L31 — 2026-12-09 — T1 bedroom wardrobe pinching the bed — execution error (user verdict)
- Verdict: «o armário tem de ser um pouco mais pequeno de forma a dar espaço para passar para aquele lado da cama.»
- Cause: wardrobe 1,60 wide ended 7 cm from the foot of the bed; one side of the bed unreachable.
- Guideline: [OBR] keep ≥ 0,70 clear to reach every usable side of a bed (and its foot); check wardrobe ends against the
  bed in plan. Fix: wardrobe 1,10, against the wall (0,72 free).

### L32 — 2026-12-09 — T3 door «brecha» — execution error (user verdict)
- Verdict: «a porta tem uma brecha … se não for uma porta de correr não queria essa brecha.»
- Cause: hinged leaf 10 mm short of a bare opening, no lining; light visible down both sides.
- Guideline: [OBR] a hinged door has a lined frame and a stop behind the leaf (overlap), so no visible gap round it;
  a gap is acceptable only when it is a deliberate sliding-door track.

### L33 — 2026-12-09 — T3 bedroom 3 bedside table behind the bed — client preference
- Verdict: «tem uma mesinha de cabeceira atrás da cama, coloca esta mesinha no fundo da cama e encosta a cama a parede.»
- Guideline: [PREF] the bed's head is against the wall; never a bedside table (or anything) behind the head. Applied: table
  at the foot, against the east wall (reading «fundo da cama» = foot; to confirm). Supersedes the 2026-12-02 «bedside table
  back against the wall» note only for bedroom 3's layout.

### L34 — 2026-12-09 — T2 doors with relief and set too deep — execution error (user verdict) + modelling lesson
- Verdict: «o caixilho da porta parece que tem relevo no exterior e as portas no geral que estão demasiado dentro da parede, não está clean.»
- Cause: each room scene drew reveals 0,20 deep while inner walls are 0,10: reveals stuck 10 cm into the next room.
- Guidelines: [OBR] in the minimalist style the interior door is flush (leaf face ≈ wall face, 3 mm joints, no trims, no
  relief). [TEC] when room scenes are joined, a scene's reveals must not be deeper than its half of the wall (0,05 for a
  0,10 wall); check joined scenes at the thresholds.

### L35 — 2026-12-09 — wardrobes against walls, rugs big and under the bed — client preference (user verdict)
- Verdict (T2 bedroom 2): «o armário … deve estar encostado a parede ao lado da porta e o tapete ser maior, pode ficar por baixo da cama.»
- Guideline: [OBR] a wardrobe stands against a wall (corner/next to the door), never floating short of it (0,85 gap);
  [PREF] a bedroom rug is large enough to read as anchoring the bed and may run under the bed (a 0,80 × 0,90 rug is too small).

### L36 — 2026-12-09 — T2 balcony gap again (floor at the threshold) — execution error (user verdict; second time, see L19)
- Verdict: «a varanda tem aquele gap que eu já havia mencionado, um espaço vazio entre a varanda e a janela.»
- Cause: no floor across the balcony door's wall thickness (0,20) — a different cause from L19 (missing parapets).
- Guideline: [OBR] every opening down to the floor gets a floor/sill across its depth, flush with both floors; check
  every threshold (balcony, passages) in a low close view. A user-reported defect is checked in ALL views that can show it.

### L37 — 2026-12-09 — T3 hall: console and mirror facing the entrance; open passage — client preference
- Verdict: «o espelho e aquela peça de madeira que selecionei muda para a parede da cozinha … fica de frente para quando as
  pessoas entram em casa e a porta de acesso a sala faz espaço aberto, não existir porta ou então umas portas de correr que encaixem no design da casa.»
- Guideline: [PREF] the console + mirror go on the wall that faces whoever enters; the hall–living opening is an open
  passage (or sliding doors that fit the design), not a hinged door. Supersedes the placement approved 2026-12-04.
  (The opening part superseded 2026-12-09 by L39: a double hinged door; see registo.)

### L38 — 2026-12-09 — every entrance hall gets a rug; finish changes must not read as rugs — client preference
- Verdicts: «Falta um tapete no hall de entrada do T3»; «No chão da cozinha do T1 é um tapete ou alteraste o pavimento ?»
- Guideline: [PREF] every entrance hall has a rug (thin, flat-weave when inside the door's swing, ≤ 8 mm); a floor-finish
  change (kitchen porcelain vs vinyl) that reads as a rug confuses the viewer: use a visible, deliberate threshold or a
  continuous floor (option offered to the user).

### L39 — 2026-12-09 — T3 hall–living opening is a double hinged door; T1 kitchen floor continuous — client preference (round 2; supersedes L37 on the opening, resolves L38's option)
- Verdicts: «a abertura para a sala faz com que seja um pouco maior e coloca uma doubledoor de correr»; after Claude showed a sliding pair does not fit: «não faças porta dupla de correr e faz apenas porta dupla». «No t1 muda o chão da cozinha para o mesmo pavimento que o resto da casa».
- Guideline: [PREF] hall–living: glazed double hinged door 1,16 m (satin glass, white lacquer frame), no longer an open passage. [TEC] a double sliding door needs wall to park the leaves (≈ one leaf width each side or a pocket): check that before offering it. [PREF] T1 kitchen floor = the same oak-look vinyl as the rest (no porcelain change inside the flat).

### L40 — 2026-12-09 — a light bake only sees the side a face's normal points to — execution error
- Cause: Cycles renders a single plane from both sides, hiding wrong normals in renders; the room scenes' wall planes all had the same rotation whatever side the room was on, so half the walls baked black.
- Guideline: [OBR] every wall face and reveal looks into its room/opening (`cenas_mq.parede`); check normals before any bake.

### L41 — 2026-12-09 — an opening drawn by the neighbouring room's scene leaves a hole — execution error
- Cause: openings with `fundo` 0 are drawn by the next room's scene; invisible in review stills, but a 360° photo sees the sky through it (T1 living-room door).
- Guideline: [OBR] room scenes close such doors with a context leaf and reveals (`contexto_anexo_*`, left out of the web 3D).

### L42 — 2026-12-09 — a 360° photo shows everything — checklist
- Guideline: [OBR] before the overnight render check each room scene's openings, annexes and backdrops (a still hides what a panorama shows). Example: the T3 hall 360° photo saw the sky through the floor gap under the entrance door (rooms' floors stop at the wall's inner face); `apartamento_real.porta()` now draws a stone threshold (soleira, quartzite-look, across the full wall thickness + 3 cm each side) under every entrance door.

### L43 — 2026-12-09 — sheer curtains scatter the morning sun — open
- Observation: in the T2 the new morning sun barely shows through the sheers. Pending decision: open the curtains or less fill light.

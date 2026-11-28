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
- Filed in: pending the user's verdict on the new render.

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
  (thin perimeter, full belly, pointed corners). Rebuilt that way.
- Resulting guideline: [TEC] read the reference zoomed in (crops ×3–×4) before modelling, and match the cushion
  construction (box vs knife-edge), edge radius and corners to it — soft does not mean round everywhere — Applies when:
  every upholstered piece — Exceptions: none.
- Filed in: `.claude/skills/analise-referencias/SKILL.md` (zoom crops) — pending; this lesson.

---
name: analise-referencias
description: Analyse the user's interior reference images (folders of style references in _trabalho/referencias/<style>/) like a senior interior designer and art director, and turn them into DiscoverCasa's permanent design knowledge - one analysis sheet per image (observation / interpretation / recommendation, colours with approximate HEX, materials, a lighting plan precise enough to rebuild in 3D, composition, architecture vs furniture, details, scale and budget transfer), a style sheet per folder, and technical sheets of the pieces worth modelling. Use when new reference images arrive, when a style folder must be (re)analysed, or when the agent designer-interiores is asked to learn a style. It does not model anything.
---

# Reference analysis → design knowledge (DiscoverCasa)

The user's master prompt, word for word: `conhecimento/fontes/design-interiores/prompt-analise-referencias.md`
(read it once when you start; this skill is its working form, adapted to the existing rulebook). The user: «não o
precisas de seguir rigidamente mas perceber o que está no prompt». Paths are relative to `BOB/`.

**Learn the concept, never copy the composition.** The images teach principles to apply in houses of any size; a layout is
never reproduced. **This phase does not model** (user 2026-11-27: «Não comeces de imediato a modelar elementos primeiro
faz a análise, catalogação e criação das fichas, depois eu analiso e vamos modelando peças prioritárias com controlo de
qualidade»): analysis, cataloguing and sheets only; the user reviews; then priority pieces are modelled with QC.

## Where everything lives (the rulebook's library — reuse it, do not create parallel structures)
| What (master prompt §9) | Here |
|---|---|
| Image inventory (IMAGE_CATALOG) | `conhecimento/design/referencias/catalogo.json` — ids `REF-<CODE>-NN`, file, folder, format, px, sha1, duplicates (built by the inventory script; merged summaries added after the analysis) |
| One analysis per image | `conhecimento/design/referencias/<folder>/REF-<CODE>-NN.md` |
| Per-folder summary for the catalogue | `conhecimento/design/referencias/<folder>/_resumo.json` |
| Style profile (STYLE_PROFILES) | `conhecimento/design/estilos/<folder>.md` (+ the register in `design/04-estilos.md`) |
| Object sheets (OBJECT_ASSET_LIBRARY) | `conhecimento/design/objetos/<category>/PEC-<CODE>-NN.md`; per-folder index fragment `objetos/_fragmentos/<folder>.json`, merged into `objetos/indice.json` |
| Materials, lighting, composition, adaptation libraries | `conhecimento/design/biblioteca/` (`materiais.md`, `iluminacao.md`, `composicao.md`, `adaptacao.md`) — written in the cross-style synthesis from the style sheets' extracts |
| Design rules | the topic files `design/01…10` (a new principle that holds across styles goes there, tagged, citing REF ids) |
| Learning log | `design/referencias/historico.md` (analysis history) and `design/11-licoes.md` (the user's verdicts) |
| Agent start-up | `conhecimento/design-interiores.md` (index; section «Reference library») |
Folder codes: brutalista **BR** · contemporaneo-quente **CQ** · mediterraneo-natural **MN** · nordico-claro **NC**; a new
folder gets a new two-letter code in the inventory script (`_trabalho` scratch: re-run it to refresh the catalogue).
Object categories (folder names): `sofas-poltronas`, `cadeiras-bancos`, `mesas`, `camas-texteis`, `iluminacao`,
`carpintaria-cozinha` (kitchens, wardrobes, built-ins, TV units, shelving), `casa-de-banho`, `tapetes`, `decoracao`
(vases, art, mirrors, sculptures, plants), `arquitetura` (coves, panels, niches, ceilings, integrated details).

## Hard rules
- **Images never go into Git** (copyright; public repo): describe them in words; cite them by REF id and file name.
- **Never invent certainty.** Every material, dimension, K value or brand that is not plainly visible is an estimate,
  labelled `≈` / "(est.)" with a confidence **ALTA / MÉDIA / BAIXA** (ALTA = clearly visible or confirmed by several
  images; MÉDIA = very plausible, not verifiable; BAIXA = a guess from one limited image). A BAIXA hypothesis never
  becomes a rule. HEX values are photo colours, never measurements.
- **Separate the three levels**: observation (what is visible), interpretation (`→` the design intent), recommendation
  (how to use it, tagged [TEC]/[REC]/[CTX]/[EST] as in the rulebook). Never mix them on one line.
- **Luxury and size are not design quality** (prompt §4): always split what depends on area / ceiling height / big
  openings / premium budget from the transferable concept (hierarchy, palette, material relations, proportion, light,
  continuity, detail).
- **A reflection is not an LED.** A bright line is a hidden LED only with evidence (a lit edge with falloff, a glow on the
  surface it washes); otherwise say "possible LED (or reflection) — BAIXA".
- **Recognisable designer pieces** (e.g. a famous chair or lamp): name the design only with ALTA/MÉDIA confidence; for
  modelling, prefer the maker's free 3D model or a reinterpretation of its language — never plan a replica of a
  protected design to pass as ours.
- Do not delete or change the original images; do not edit another folder's files when several analyses run in parallel.
- English with the Portuguese terms of the trade, like the other knowledge docs; the user's words in Portuguese.

## Method (prompt §8, adapted)
1. **Inventory** — read `referencias/catalogo.json` for your folder's ids. Open every image with Read (JPG, PNG and WebP
   open; images arrive downscaled — when a detail cannot be read, say so instead of guessing). Note duplicates
   (`duplicado_de`): analyse the image once and, in the duplicate's sheet, point to the first analysis and add only what
   this folder's context changes. Small images (< 500 px): analyse what is visible, confidence lower.
2. **One sheet per image, written right after looking at it** (template A) — never batch from memory. Work in small
   batches (≈ 5 images), saving each sheet before opening the next image.
3. **Objects as you go** (template B): when a piece is worth modelling, give it a `PEC-<CODE>-NN` id and add it to your
   fragment `objetos/_fragmentos/<folder>.json` at once; when the same kind of piece reappears, reuse the id and add the
   REF. Write the object sheets once the folder is done (one sheet per id, all its REFs). Not every object deserves a
   sheet: priority A = signature pieces that make the style (model first), B = strong supporting pieces, C = useful
   generics; plain books, generic vases, commodity items: no sheet.
4. **Compare** — re-read your REF sheets (not your memory): what repeats (fundamental), what appears only sometimes
   (optional), outliers (images that do not fit the folder's style — say which and why). A coincidence is not a rule.
5. **Style sheet** (template C) — built from the REF sheets, every conclusion citing its REF ids and confidence; it must
   work to design a new interior with no images at hand.
6. **Extracts for the libraries** — at the end of the style sheet: material combinations, lighting systems (rebuildable
   in 3D), composition patterns, transfer/adaptation rules — each with REF ids and confidence; the cross-style synthesis
   (`biblioteca/`) is written from these.
7. **Validate** (prompt §8 phase 8): every image of the folder has its sheet; every conclusion has REF ids;
   observation ≠ interpretation; nothing technical invented; the best objects catalogued; files saved. List what could
   not be analysed and the open questions.
8. **Update**: the register in `design/04-estilos.md` (style, status «rascunho», references count), the catalogue
   (merge the `_resumo.json` fields), `design/referencias/historico.md` (date, folders, counts), the index's «Reference
   library» counts. When a new image confirms a principle, add the REF to it instead of repeating it; when it contradicts
   one, keep both with the context.

## Template A — `referencias/<folder>/REF-<CODE>-NN.md` (aim ≈ 3–6 KB; all sections, short when little is visible)
```
# REF-<CODE>-NN — <space> · <one-line signature>
- File: `_trabalho/referencias/<folder>/<file>` (local only) · <format>, <w>×<h> px · Duplicate: <none | of REF-…>
- Space: <living room | kitchen | bedroom | bathroom | dining | hall | office | detail / product shot | exterior>
- Style: <dominant> (ALTA|MÉDIA|BAIXA) · Influences: <…> · Fits the folder: <yes | partly | no — why>
- Relevance: <1–3> — <why this image matters>

## Signature
<What would still give this space its identity with most decoration removed — 2–4 lines.>

## Aesthetic identity
- <observation> …
- → <interpretation: personality, feeling, minimal vs complex, contrasts, contemporary vs organic> …

## Colour (approximate photo colours, not measurements)
| Where | Colour | HEX≈ | Undertone | Saturation / value |
|---|---|---|---|---|
- → <how light and dark surfaces relate; continuity walls–ceiling–floor–furniture; colour in small details>

## Materials and finishes
| Element | Material (conf.) | Tone / undertone | Texture, pattern, scale | Finish, sheen, roughness≈ | With light / neighbours |
|---|---|---|---|---|---|
- Combination worth keeping: <A + B> → <why it works>

## Lighting (enough to rebuild the scene in 3D)
- Natural: <openings, size, side, direction, direct/diffuse, curtains/filters, shadows, time of day≈>
| # | Source | Where exactly | Aim | Visible / hidden | Direct / indirect / reflected | Effect | K≈ | Intensity≈ | Role in the identity |
|---|---|---|---|---|---|---|---|---|---|
- Uncertain: <bright lines that may be reflections, etc.>
- → <how light builds depth, picks out volumes, separates zones, shows materials; mixed temperatures intentional?>

## Composition
- <focal point; main / secondary elements; hierarchy; symmetry or asymmetry; axes and alignments; negative space;
  visual weight; depth; circulation vs use zones; distances and proportions (sofa–table, rug size, art–furniture,
  lamp–table, decor heights)>
- → <the logic behind it — not "the only right layout">

## Architecture vs furniture
- Architecture / integrated: <ceilings, coves, panels, niches, built-ins, hidden doors, continuous finishes, curves …>
- Free-standing furniture: <…>

## Details that lift it
- <seams, top thickness, edge radii, discreet profiles, gaps, material transitions, skirtings, trims, handles, grain
  continuity, folds, reflections, small height differences, asymmetries> — and which ones really matter

## Scale and budget
- Depends on size / height / openings / premium budget: <…>
- Transferable concept: <…>
- Adaptation (only when worth it): compact <…> · medium <…> · large <…> · cheaper alternative <…>

## Objects
- PEC-<CODE>-NN <name> — priority <A|B|C> (or: none worth a sheet)

## Recommendation
- [EST|REC|CTX|TEC] <how to use this knowledge in our houses> …
```

## Template B — `objetos/<category>/PEC-<CODE>-NN.md` (aim ≈ 2–4 KB) — a brief to model it later, not a model
```
# PEC-<CODE>-NN — <name> (<category>)
- Seen in: REF-… (main view), REF-… · Style(s): <…> · Priority: <A|B|C> — <why> · Complexity: <low|medium|high>
- Recognisable design: <no | possibly "<design>" (conf.) → maker's free 3D model or a reinterpretation>
## Visual description
## Geometry — silhouette, proportions, curves, thicknesses, edges and radii, structure, base / feet
## Components and joints — parts, separate elements, visible joints, seams, hardware, material splits
## Materials (PBR, per component) — base colour HEX≈, roughness≈, metallic, relief / texture scale; texture source:
   a set in `_trabalho/assets/polyhaven/` (name it) or "to make from a reference"
## Dimensions — status: known | estimated | unknown · values with the scale cue used (e.g. "seat ≈ 0,45 by the person /
   door") · never shown as the product's real size
## Must survive optimisation (web / AR) — the traits that make it this piece
## Unknown — to interpret when modelling (back, inside, hidden structure …)
## Build notes — parts as separate objects, origin/pivot (floor, centre, back), LOD notes, AR budget hint (`ar_tris`
   scale as in `interiores/catalogo.json`), collisions
```

## Template C — `estilos/<folder>.md` (the rulebook's Anexo B plus the master prompt §6.1)
```
# <Style> — style sheet
Status: rascunho · Folder: _trabalho/referencias/<folder>/ (<n> images: REF-<CODE>-01…NN) · Analysed: <date>
## 1. Identity and philosophy
## 2. Fundamentals (what makes it this style — with REF ids) vs optional elements
## 3. Palette — base / secondary / accents / small details: HEX≈, where applied, undertone (REF ids)
## 4. Materials (by family: woods, stone, ceramics, cementitious, metals, glass/mirror, fabrics, leather, lacquer, walls,
   ceilings) — with the free texture set that fits or "make from reference"
## 5. Finishes (sheen, roughness, edge treatment)
## 6. Language of forms
## 7. Signature furniture (→ PEC ids, priority)
## 8. Lighting (layers, hidden LED systems, temperatures, how it shapes the space)
## 9. Decoration and styling (density, objects, plants, art, textiles)
## 10. Architectural elements (what belongs to the building, not the furniture)
## 11. Compatible styles and bridges · 12. Elements to avoid (why, exceptions) · 13. Variations / sub-styles found
## 14. Small spaces · 15. Large spaces · 16. Budget adaptations
## 17. In a DiscoverCasa house (timber-frame, Pladur walls, the project's ceiling height and openings): what carries
   over as is, what needs adapting
## 18. Outliers — images that do not fit, and why
## 19. Library extracts — material combinations · lighting systems (rebuildable) · composition patterns · transfer rules
   (each line: REF ids, confidence)
## 20. Confidence and open questions
```

## `_resumo.json` (per folder) and `objetos/_fragmentos/<folder>.json`
```
{"pasta": "<folder>", "imagens": [{"id": "REF-…", "espaco": "…", "estilo": "…", "influencias": ["…"],
  "confianca": "ALTA|MÉDIA|BAIXA", "relevancia": 1-3, "assinatura": "<one line>", "encaixa": "sim|parcial|nao",
  "objetos": ["PEC-…"]}]}
{"pasta": "<folder>", "objetos": [{"id": "PEC-…", "nome": "…", "categoria": "<category folder>", "refs": ["REF-…"],
  "estilos": ["…"], "prioridade": "A|B|C", "complexidade": "baixa|media|alta", "dimensoes": "conhecidas|estimadas|desconhecidas",
  "design_reconhecivel": null | "<design> (conf.)", "ficheiro": "objetos/<category>/PEC-….md"}]}
```

## Using the knowledge later (prompt §10–12)
For a new room: read the real space → the client's needs → the style sheet → the material and lighting libraries → the
approved and catalogued pieces → adapt to the real size → compose something original → review it (agent
`designer-interiores`, task 2). Never fit a room to a reference; combine principles only when coherent. Decision order as
in the rulebook index (safety/architecture → client/function → ergonomics → coherence → materials → realism →
optimisation); the aim above all: interiors so good the client falls in love with the house.

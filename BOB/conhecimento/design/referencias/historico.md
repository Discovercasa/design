# Reference analysis — history
The learning log of the reference library (skill `.claude/skills/analise-referencias/SKILL.md`, method step 8). One entry
per analysis run, newest first. The user's verdicts on styles and pieces go to `../11-licoes.md` and `../12-pecas-aprovadas.md`.
The images stay local (`_trabalho/referencias/<folder>/`, never in Git — copyright, public repo).

## 2026-11-27/28 — first full analysis: 4 folders, 145 images
- **Request**: the user's master prompt (`../../fontes/design-interiores/prompt-analise-referencias.md`), user 2026-11-27:
  analysis, cataloguing and sheets first, no modelling («Não comeces de imediato a modelar elementos primeiro faz a análise,
  catalogação e criação das fichas, depois eu analiso e vamos modelando peças prioritárias com controlo de qualidade»).
- **Folders and images** (catalogue `catalogo.json`, all 145 analysed):
  | Folder | Code | Images | Fit (sim / parcial / não) | Rooms (≈) |
  |---|---|---|---|---|
  | brutalista | BR | 36 (REF-BR-01…36) | 27 / 8 / 1 | living & open plan 15, kitchens 8, bedrooms 7, bathrooms 6 |
  | contemporaneo-quente | CQ | 36 (REF-CQ-01…36) | 31 / 5 / 0 | living 11, kitchens 5, dining 4, bedrooms 9, bathrooms 7 |
  | mediterraneo-natural | MN | 36 (REF-MN-01…36) | 21 / 15 / 0 | living & open plan ≈ 13, kitchens 7, bathrooms 8, bedrooms 4, dining ≈ 3, hall 1 |
  | nordico-claro | NC | 37 (REF-NC-01…37) | 22 / 15 / 0 | living & open plan 9, kitchens 8, dining 7, bedrooms 7, bathrooms 6 |
  Formats: 135 JPEG, 6 WebP, 4 PNG. **One duplicate across folders: REF-NC-20 = REF-MN-22** (fluted oak vanity; analysed
  once in MN, the NC sheet points to it). Relevance: 95 images rated 3, 48 rated 2, 2 rated 1 (REF-MN-04, REF-MN-11).
- **Object sheets**: **273** (`../objetos/indice.json`) — BR 82, CQ 79, MN 66, NC 46 · priority **74 A / 146 B / 53 C** ·
  by category: iluminação 60, arquitetura 36, mesas 33, cadeiras-bancos 31, carpintaria-cozinha 28, sofás-poltronas 27,
  casa-de-banho 21, decoração 20, camas-têxteis 9, tapetes 8. Objects are per folder: the same kind of piece in two folders
  has two ids (e.g. the vanity of REF-NC-20/REF-MN-22: PEC-MN-18 and PEC-NC-01) — see `../10-discovercasa.md` §6.
- **Outputs**: one analysis sheet per image (`<folder>/REF-….md`, template A), per-folder `_resumo.json` merged into the
  catalogue, object sheets (template B), four style sheets (`../estilos/`, template C, status rascunho), the register in
  `../04-estilos.md`, and the cross-style libraries `../biblioteca/materiais.md`, `iluminacao.md`, `composicao.md`,
  `adaptacao.md` (2026-11-28).
- **Method**: the skill as written — inventory, one sheet right after looking at each image (batches of ≈ 5), objects as
  they appear, comparison from the sheets, style sheet, library extracts, validation; four folders run in parallel by
  separate sessions, then the cross-style synthesis by `designer-interiores`.
- **What could not be analysed**: nothing — every image has its sheet. Rated lower for small or unclear images:
  REF-BR-16 (236 × 354 px), REF-NC-36 (690 × 494), REF-MN-14 (736 × 736, details BAIXA), REF-MN-21 (586 × 1015; wall stone
  vs sculpted plaster BAIXA). REF-BR-32 is a phone screenshot (source unknown). REF-NC-15 is a seller's lifestyle render saved
  for its chandelier.
- **Image nature**: most images are AI-generated renders (watermarks in REF-NC-26/27; physics errors in REF-NC-01/08/17;
  in CQ only REF-CQ-06 and REF-CQ-08 are certainly real photographs, REF-CQ-10/25/26/32 probably; REF-BR-12 and REF-BR-22 are
  the most photo-like in BR). → Palettes, materials and lighting ideas are reliable; joinery, structure and exact sizes are
  hints only (each REF sheet says which).
- **Outliers per folder**:
  - BR: **REF-BR-33** does not fit (Mediterranean rustic — limewash, beams, brass, tumbled limestone); partial fits are
    bridges: REF-BR-04/25 (Mediterranean), REF-BR-09/11/26/27 (rustic), REF-BR-19 (Japandi bright), REF-BR-31 (wabi-sabi).
  - CQ: REF-CQ-20 (tropical resort, 2200 K amber, gloss floor), REF-CQ-29 (warm-brutalist bathroom), REF-CQ-36 (sculptural
    organic luxe), REF-CQ-10 (eclectic 70s), REF-CQ-13 (Japandi props).
  - MN: REF-MN-04 and REF-MN-11 (generic transitional catalogue bedrooms — weak fit); partial: REF-MN-20/29 (coastal,
    tropical plants), REF-MN-13/34 (desert / Tulum), REF-MN-12/26/31 (organic modern / Japandi).
  - NC: none outside the style; 15 partial (warmer greige, glam styling, stone/plaster dominant, cool-technical, boho);
    REF-NC-36 the furthest (almost no wood).
- **Open**: the user's review of the four style sheets (status rascunho) and of the libraries, with one consolidated list of
  questions prepared for that review (2026-11-28); cross-folder moves (REF-BR-33 → MN? REF-CQ-29 → BR?) wait for the user.

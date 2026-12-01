# DiscoverCasa interior design — the rulebook (guidelines)

How DiscoverCasa designs and draws interiors: composition, measures, styles, pieces, light, 3D realism and the same
library for the page 3D, the 360° tour, AR and VR. Kept by the agent `designer-interiores`
(`.claude/agents/designer-interiores.md`). Hub: Páginas, checkpoint 44 «Interiores realistas por estilos».

**Version 1.4, 2026-12-01** — new draft style sheet `estilos/minimalista.md` (warm minimal), written without the user's
references for the T2 of `Apartamentos Senhora da Hora` from the minimal ends of the four analysed folders; status
«rascunho — a confirmar com as referências do utilizador» (register in `04-estilos.md`).
**Version 1.3, 2026-12-01** — new `13-pagina-3d-realista.md`: the method and tricks behind the extending-table page,
the first page the user rated clearly above the rest («i liked the quality of this one a lot more !!»): the late-afternoon
look, bake what stays / render what moves, AgX + white balance in Blender and the page, box-projected and normalised
reflections, references made under the same conditions, calibration with numbers, budgets, staged approval (L10–L16).
**Version 1.2, 2026-11-27** — the aim set by the user: the most impressive interiors possible, so the client falls in
love with the house; what DiscoverCasa delivers is not the designer's concern (no delivered-vs-staging split, no
"illustrative" labels; B3 now only "never invent facts") — 10 §1–2, 06 §9.6, 08 §14.5, 09.
**Version 1.1, 2026-11-27** — after the agent's first test review of real page stills: one time of day per image,
exposure and white balance, scanned and parametric pieces in one frame, CC0 models at native size (07 §12.8–12.9);
camera starting numbers (08 §14.3); several scale references, not only the door (02 §4.2, 07 §13.4); the baseline
review of our current interiors (10 §7); the agent asks for 1:1 crops and works without a reference.
**Version 1.0, 2026-11-27** — built from the user's «Manual de Regras — Design de Interiores» v1.0 (source, word for word:
`conhecimento/fontes/design-interiores/manual-regras-v1.0.md`), translated and tightened, every rule tagged with its
category, plus the DiscoverCasa additions (marked **(DC)**, mostly in `design/10-discovercasa.md`). No style sheets or
approved pieces yet: they come with the user's reference images (`_trabalho/referencias/<estilo>/`, local only).

## The aim (user, 2026-11-27)
The interiors exist to make the client **fall in love with the house**: «apenas com os interiores estarem os mais impressionantes possíveis e que o cliente se apaixone pela casa». What DiscoverCasa delivers is not the
designer's concern: «nao te preocupes com o que a discovercasa entrega». Every guideline below serves that aim; when one gets in its way, the aim wins (within B1–B3).

## Read this first: guidelines, not rules
The user, 2026-11-27: «isto será o nosso livro de regras do design sendo que eu quero acima de tudo que sejas flexível e
não demasiado rigído com as regras, são mais guidelines do que regras na realidade.» The manual says the same: «Nenhuma
proporção estética ou medida genérica deve ser tratada como lei universal.» So:
- **Only three things are binding** (tag **[OBR]**):
  - **B1** never change the architecture silently (dimensions, openings, walls, stairs, ceiling height) — say it and keep
    the decoration proposal apart from any architectural change;
  - **B2** safety and technical requirements (structure, installations, regulations, makers' instructions) prevail;
  - **B3** never invent facts: a brand, model, dimension, certification, price or a client's taste stated as true must
    be true (the pieces themselves are free: what the house includes is not our concern).
- **Everything else is a starting point.** Break it when the result is better, and say why in one line. A measure is a
  comfort reference, a proportion is a visual habit, a style list is a tendency.
- **The best interior is not the one that follows the most rules** (manual, «Princípio final»): it understands the space
  and the people, solves the real needs and turns them into an exceptional visual and emotional experience.

## Tags (manual «Como interpretar as regras»)
| Tag | Category | What the agent does |
|---|---|---|
| **[OBR]** | Obrigatória | Comply (B1–B3 only). In a conflict: stop, flag it, propose alternatives. |
| **[TEC]** | Técnica | Construction, material, modelling or digital requirement: follow the spec and validate the result. |
| **[REC]** | Recomendada | Good practice that works most of the time: apply by default, adjust when the context says so. |
| **[CTX]** | Contextual | Depends on the space, client, equipment, style or use: look at the context before deciding. |
| **[EST]** | Estética | Composition and visual language: may be broken on purpose if the result stays coherent. |
**(DC)** = added by us for DiscoverCasa (not in the manual v1.0). A tag on a heading applies to every line under it,
unless a line carries its own; lines with no tag anywhere are explanation, templates or checklists.

## Conflict hierarchy (manual §1.2) — when two guidelines clash, the higher one wins
1. Safety, structure, technical requirements → never hide an incompatibility; ask for technical validation.
2. The real architecture → never alter it silently to fit furniture.
3. Client and function (needs, routines, accessibility, budget) → solve real use first.
4. Concept and aesthetic quality → the strongest solution within 1–3; do not settle for the first functional one.
5. Product and purchase → do not shrink the concept to a catalogue too early; then find the exact product or the best equivalent.
6. Digital representation → optimise without distorting form, scale or look.
Explain the conflict and offer an alternative; never hide a broken [OBR] behind a visual change.

## Map (all in `conhecimento/design/`; read the index, then only the file(s) the task needs)
| File | Manual chapters | What it covers |
|---|---|---|
| `01-fundamentos.md` | Âmbito, 1, 2, 3 | Aim, design principles, identity without rigidity, impact; client briefing; reading the architecture |
| `02-planeamento-medidas.md` | 4, Anexo A | Planning method, circulation, living, dining, rugs, bedrooms, kitchens, bathrooms, curtains/art/pendants; quick table |
| `03-cor-materiais.md` | 5, 7, 11 | 60/30/10, whites, metals, woods, sensory ingredients, forms, focal point; compatibility; durability and authenticity |
| `04-estilos.md` | 6, Anexo B | Style sheets: structure, variations, reference images, "avoid" not "never"; template; **register of our styles** |
| `05-pecas.md` | 8, Anexo C | Anatomy of each piece (sofas, kitchens, beds, chairs, tables, wardrobes, bathroom units); 3D object sheet |
| `06-luz-styling.md` | 9, 10 | Light layers, colour temperature, quality, daylight first, scenes, light in images; styling density, objects, plants, textiles, art, per room |
| `07-realismo-digital.md` | 12, 13 | 3D realism (edges, upholstery, bedding, PBR, grain, contact, controlled imperfection, exposure); three levels for render/VR, web, AR; **our budgets (DC)** |
| `08-apresentacao-produtos.md` | 14, 15 | Impact, sophistication without excess, cameras, storytelling, visual honesty, options; concept first, investment levels, budget, product checks |
| `09-metodo-qualidade.md` | 16, Anexo D | Work sequence, learning log rules, classifying a lesson, checklists before/after the render, principles never to forget |
| `10-discovercasa.md` | (DC) | Our case: the aim, the four services, free sources only, files and tools, the approval loop, open items, baseline review |
| `11-licoes.md` | (DC) | Lessons from the user's verdicts (format of manual §16.2), classified (§16.3) |
| `12-pecas-aprovadas.md` | (DC) | Catalogue of approved pieces, each with its approved close-up render and reference |
| `13-pagina-3d-realista.md` | (DC) | **The realistic interactive page**: the look that worked, baking vs real-time light, AgX + white balance, reflections (box projection, normalisation), calibrating against Cycles, budgets, staged approval for big projects |
| `estilos/<id>.md` | (DC) | One style sheet per style (template in `04-estilos.md`), written from the user's references |

## Reference library — start here before any interior project (agent start-up)
The user's reference images, analysed into permanent knowledge (skill `.claude/skills/analise-referencias/SKILL.md`,
from the user's master prompt `fontes/design-interiores/prompt-analise-referencias.md`). Read only what the task needs:
1. **Styles** — `design/estilos/<style>.md` (identity, fundamentals vs optional, palette with HEX≈, materials, forms,
   lighting, small/large spaces, budget, in a DiscoverCasa house, outliers); register and status in `04-estilos.md`.
2. **Images** — `design/referencias/catalogo.json` (every image: id `REF-<code>-NN`, file, style, space, signature,
   relevance, objects) → one analysis per image `design/referencias/<folder>/REF-….md`. The images themselves stay local
   (`_trabalho/referencias/`, never in Git — copyright).
3. **Materials and lighting** — `design/biblioteca/materiais.md`, `design/biblioteca/iluminacao.md` (combinations and
   lighting systems across styles, each with its REF ids and confidence).
4. **Composition and adaptation** — `design/biblioteca/composicao.md`, `design/biblioteca/adaptacao.md` (small / medium /
   large spaces, budget, transferable principles).
5. **Pieces to model** — `design/objetos/indice.json` → `design/objetos/<category>/PEC-<code>-NN.md` (brief per piece,
   priority A/B/C). Modelling starts only after the user reviewed the sheets (user 2026-11-27); approved models →
   `12-pecas-aprovadas.md`.
6. **Updating without duplicating** — a new image that confirms a principle adds its REF id to it; one that contradicts
   keeps both with the context; confidence ALTA / MÉDIA / BAIXA always; a BAIXA hypothesis never becomes a guideline;
   history in `design/referencias/historico.md`.
7. **Using it** — real space → client → style sheet → libraries → catalogued pieces → adapt to the real size → an
   original composition → review (agent task 2). Never fit a room to a reference.

## Writing in the book
- A guideline goes into its topic file, tagged, as one short line: `- [TAG] <guideline> — <source: manual §x | user
  YYYY-MM-DD «quote» | lesson Ln>` (the manual's own text needs no source: the section heading says it).
- A user verdict is first a **lesson** (`11-licoes.md`), classified as in manual §16.3: execution error (fix the model,
  no new guideline) · client preference (that project only) · recurring principle (becomes a guideline after it holds in
  several contexts) · technical requirement (with its source). Never turn one case into a universal rule.
- An approved piece goes to `12-pecas-aprovadas.md`; a style the user approves gets status «aprovada» in its sheet.
- Keep superseded guidelines visible, marked `(superseded YYYY-MM-DD: …)`. Bump the version here with one line per change.
- English with the company's Portuguese terms; quote the user in Portuguese as written. The repo is public: no client
  names, addresses or photos; reference images stay in `_trabalho/referencias/` (copyright), described in words here.

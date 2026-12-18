# DiscoverCasa — company context

- DiscoverCasa, Lda, Penafiel (Porto district), Portugal — discovercasa.pt. 15+ years building houses
  north to south of Portugal (including islands).
- Designs, licenses and builds single-family houses from scratch, delivered ready to live in ("chave na mão"). Main
  differentiator: **timber structure** on a **concrete foundation**, built with prefabricated modules (wall panels,
  floor and roof elements) assembled on site. Handles the architecture + engineering projects and the licensing.
- 10-year guarantee against construction / material defects; contractual deadlines with compensation.
- **Fully customisable houses — a company strength**: "Um dos nossos pontos positivos é sermos completamente
  personalizáveis" (2026-10-20).

## Standard system as marketed (discovercasa.pt model pages)
The build-up really used is in `sistema-construtivo.md`. Marketed: external walls of posts and beams in solid Nordic
pine and glulam; timber cladding, double-ventilated over a waterproof membrane (options thermo-treated cork, ETICS
"capoto", stone); plasterboard walls and ceilings, floating floor, ceramic tiles in kitchens / WCs (options OSB, Viroc,
cork, timber lining, solid wood floors); insulation in every cavity, energy certificates up to A++; aluminium windows
with thermal break and double glazing (PVC optional) — the current standard "para já": RAL 7016, automatic exterior
shutters, painel liso doors (`sistema-construtivo.md` §3b); certified installations (water, electricity, ITED).

## Product vision (user 2026-10-15)
Why Claude learns the method; "vamos passo a passo" — an overall idea, then an implementation plan per item.
1. **Builder** in "o nosso software": as soon as a client has a finished project, the house is ready in the builder
   (structure, layers, quantities). Pieces: `ferramentas/modelo/planta_arquitetura.py` (walls and openings from an
   architecture plan), `casa_planta.py`, the module divider `divisor_modulos.py`; first test `Construção Torres Vedras/`
   (2026-10-30, later still, on a note about the panel's coating for coastal air: "Sim já foi verificado e torres vedras
   foi um projeto usado para tu aprenderes sobre nós e nós irmos também avaliando as tuas sugestões" → TV is where
   Claude learns the company **and** where the company evaluates our suggestions — a suggestion is judged against what
   TV did and they say "já foi verificado" where they have already covered it).
   **Drawing readers and client page (user 2026-11-11):** colours are not a convention to rely on: "isso não é um facto,
   cada projeto pode ter cores diferentes ou então simplesmente não usar o vermelho, tens de conseguir ler qualquer
   documento e construir qualquer casa" → requirement: colour-independent readers (Gerador and Builder share them; today
   `planta_arquitetura.py` needs red walls, blue glazing, magenta swings, axis-parallel walls — a known limit). The user will
   supply the files of the house for this later (pending). The client 3D page has NO «como foi feito» notes; share as an
   HTML file for now (not a link). Proposed by the user: the Builder as its own app page in the hub, like the Gerador
   («Abrir aplicação», drop the documents, the result appears after some time) — Claude agreed (one reading engine for
   both apps, a short confirmation screen before the result). Scope refined: "leitura de qualquer tipo de parede e
   conseguires analisar qualquer tipo de planta" (hub task 171).
   **First version (2026-11-11):** `ferramentas/planta/analisar.py` (+ `mascara.py`, pure Python, runs in the browser)
   reads walls by their SHAPE, any colour: the drawing as a 2 cm image → wall mask (poché, hatching, layered walls, the
   empty core of two-line walls; patterns such as stairs and decking rejected) → wall faces from the drawing's own lines
   at any angle → walls, openings (door = swing arc solid or dashed, window = glazing or a texture-free span), outside
   and rooms → scale deduced (door swings, else wall bands) → the axis format for the configurator chain. In the Gerador
   (`documentos/de_desenhos.py`) it runs where the red reader finds nothing. Checked: Sobral's architecture (no red,
   hatched timber walls): both plans found at 1:50 (10,0 × 6,3 m), documents generated (also in the browser, 32 s for
   the sheet); Torres Vedras unchanged (red reader) and read by the new one too with the right region (17,5 × 10,7 m);
   synthetic tests `ferramentas/planta/test_analisar.py`. Known limits: a two-line wall touching a decking pattern
   (Torres Vedras wing south wall), site plans with house + terrain in one view, big multi-sheet sets are slow (≈ 4 min
   on the PC for Sobral's 22 sheets), windows in hatched walls ±0,2 m, oblique walls not yet built by the chain,
   scanned PDFs, DWG.
   **Gerador failure on a new house, "Vila Real" (user 2026-12-10; ARQ.8.dwfx dropped in the hub's Gerador de documentos
   `BOB/gerador/web`):** the user wants (re-stated, "já havíamos falado") several files droppable at once, and says reading
   the plans correctly is of the utmost importance: "é de extrema importância as plantas serem bem lidas, todos os vãos
   aberturas e paredes serem propriamente identificadas" → **requirement: every wall and every opening (doors, windows,
   passages) identified properly.** Diagnosis (2026-12-10): (a) the drop field took one file; (b) the reader picked an
   elevation sheet (Alçados) as the plan; (c) the real plan (sheet 4, 1:100, house rotated ~40° inside a site plan, walls
   hatched, all lines plotted as AutoCAD dashes) was not read: dashes too short for the reader, the site's terrain bands
   closed the patio, the facade's ETICS line made walls too thick, the 50 % hatch rule lost facades with big windows; (d) the
   Listagem (material list) crashed for every house with the hidden roof ("OSB 22" among the timber sections) and the error
   message came out empty. User answered «Sim, corrige tudo». **Fixes (2026-12-10):** multi-file drop/choice of DWFx/PDF
   (the engine looks in all); sheets named Alçado/Corte/Secção/Pormenor/Implantação etc. are never taken as a plan; the
   title-block scale (e.g. 1:100) is read; dashes joined; site ink far from the walls ignored; hatching says where walls are
   solid and where the windows are (≥ 25 %); opening type: glazing lines = window, a swing even faint/dotted = door, else
   passage; a gap with nothing drawn in it is not an opening; big fills (garden/terrain) touching the outside are outside (a
   small courtyard is not a room); untextured "walls" in a hatched drawing (e.g. a dimension line beside a counter) dropped;
   the builder cannot yet make a house with a courtyard on one side and a wing on another, so such a courtyard is filled with
   a clear ATENÇÃO warning (its walls become interior, its windows are listed as lost). **Still open / limits:** interior
   doors drawn only as sliding-door rectangles or pink dashed boundaries are not yet typed as doors; automatic reading can
   never be guaranteed for every architect's style → suggestion: a review step (insights.md 2026-12-10). Files for "Vila
   Real" are local, no project folder yet.
   **Second round, "Vila Real" ARQ.8 (user 2026-12-14, see registo-conversas-2026-4.md):** the Módulos PDF again had the plan
   read wrongly (areas missing, circled by the user) and interior modules longer than their walls; the user dictated five
   module corrections (rules in `sistema-construtivo.md` → «Gerador rules from 2026-12-14»). **Plan-reading fixes
   (2026-12-14):** walls found by crosshatching; door swings drawn as filled dots now read; quarter-circle swing test;
   sliding doors / glazing detected; walls that stop short of a perpendicular wall reach it through an opening; interior wall
   ends snapped to the perpendicular wall's centre line (this removed the interior modules longer than their walls). Result:
   22 walls on sheet 4 at 1:100, all openings typed (the earlier limit "interior doors as sliding rectangles" is thereby
   addressed for this house).
   **Third round, "Vila Real" ARQ.8 (user 2026-12-15, see registo-conversas-2026-4.md):** the user circled 3 areas of the
   module plan as conflicts; fixed 2026-12-15 (details in `sistema-construtivo.md` → «Plan-reading / module-overlap fixes
   2026-12-15»): room walls stop against the exterior modules they reach; a room wall continuing an outside wall's line is
   aligned with the exterior frame's inner face; collinear room walls are one wall; a module never runs past its wall's end;
   new pre-sheet check e) módulos sobrepostos (0 on Vila Real ARQ.8, Torres Vedras, Sobral). His requirement: "O nosso gerador
   tem de funcionar sem erros, isto é crucial para a obra ficar bem feita, é a base de tudo." **Still OPEN, found by us (not
   marked by the user):** the I.S. courtyard (2,58 × 1,50 m) is still filled in as house because the hidden one-slope roof
   cannot yet span a strip with two bodies; its window is lost and an exterior wall closes the courtyard's mouth. The user is
   being asked how the roof is done over that strip. **(Closed 2026-12-15, see fourth round.)**
   **Fourth round, "Vila Real" ARQ.8 (user 2026-12-15, later):** the roof was wrong — the drawing's roof plan (sheet
   "Implantação e Cobertura") gives a hidden roof in TWO slopes at 8 %, ridge along walls P07/P08, one slope to the
   bedrooms' side, one to the kitchen/living side; the generator had picked one slope itself and filled the I.S. courtyard
   in ("isso é impensável de acontecer"). User rule: number of slopes and their direction ALWAYS from the drawing's roof plan.
   Fixed: roof-plan reader `ferramentas/documentos/cobertura_desenho.py` (slope marks "N%" + arrow head, floor outline laid
   over the sheet's thick lines at any turn/scale, ridge from marks); courtyards stay open when the drawing gives the roof;
   without a readable roof plan (Torres Vedras) the generator warns "confirmar" and uses the method. Result: lameladas,
   639 pieces, 17 ring-beam clashes (accepted), 0 out of place. Details: `sistema-construtivo.md`, registo-conversas-2026-4.md.
   **Fifth round, "Vila Real" ARQ.8 (user 2026-12-15, later):** "está uma parede em falta, continua com erros aprimora mais de
   forma a não falhar nada, se for necessário revê os scripts todo" — a bedroom corner was open to the corridor: the
   drawing's courtyard side wall (exterior) runs 0,6 m past the courtyard corner into the house and the generator kept
   exterior walls as outline sides only. Fixed: any stretch of an exterior wall running past the outline into the house
   becomes an interior wall (`de_desenhos.planta_para_casa`, `_fora_do_contorno`). New checks on every generation
   (`gerar.py` `verificacao_modulos`): f) drawing walls with no module (gaps > 0,20 m), g) modules on no drawing wall
   (> 0,30 m); lists a, b, d, e, f, g now reach the web page as ATENÇÃO notes (Vila Real e=f=g=0). Module joints are moved
   onto OSB board joints when that takes a stud off (Vila Real P02, P09, P11, P23: 437 → 433 members). Lameladas split at
   13,5 m (user fact, `sistema-construtivo.md`). **The user asked how the pipeline works (DWFx dropped → which script does
   what) "de forma a eu também poder dar insights ou guiar-te"** — he wants to guide the generator: keep the explanation
   current (a short pipeline map is worth adding to the Gerador docs; ours). Details: registo-conversas-2026-4.md.
   **Decision, check lists (user 2026-12-15):** "Quando as listas f e g não estão a zero deves indicar que há falhas
   possíveis nos parâmetros que cada lista analisa e gerar na mesma os documentos" — when f (drawing walls with no module)
   or g (modules on no drawing wall), and likewise the other must-be-empty lists a, b, d, e, are not empty, the page says
   there are POSSIBLE FAULTS in what each list checks and the documents are generated anyway (never blocked). Done
   2026-12-15: each non-empty list becomes a note «POSSÍVEL FALHA x) <what the list is> (n): <what may be wrong> —
   confirmar: <first items>», shown in a red box «Possíveis falhas: os documentos foram gerados na mesma, confirma estes
   pontos antes de os usar»; status «Documentos prontos — com N possíveis falhas a confirmar». Code:
   `de_desenhos.notas_falhas`, `LISTAS_FALHAS`; page `gerador.js` mostrarDocs. Also fixed: list items lost accents on the
   Windows command line (ASCII JSON now). Ours, not done: print the possible faults on the Módulos PDF too (whoever gets the
   PDF without the page would not see them). ~~Open: how the two lamelada pieces join over the interior wall~~ **Closed
   2026-12-15 (user: "sobrepostas lado a lado as lameladas")**: option b — the two pieces lap side by side over the wall and
   are bolted. Generator: each piece runs 0,15 past the wall axis (lap 0,30 centred on the wall — OURS, to confirm), the far
   piece one lamelada width (0,10) over; JSON `estrutura.lameladas.sobreposicao_junta` 0.30; Vila Real pieces 5,91 + 8,27 m
   (were 5,75 + 8,12 butt-jointed). **New pending:** lap length and bolts (number, diameter) to confirm. Details:
   registo-conversas-2026-4.md.
   **Sixth round, plan reader on other houses (user 2026-12-17, see registo-conversas-2026-4.md):** the reader again fails
   on plans unlike the ones tried ("não está a funcionar para todas as plantas"; one failure was a house whose architecture
   came as 10 separate DWFx sheets), and on an L-shaped plan with a pergola it missed walls and openings, read part of a
   sofa and the pergola as walls ("não está a funcionar a 100 por cento ainda"). Requirement: the reader must work for ALL
   plans (reinforces 2026-12-10). On the review step, the items «por confirmar» must be confirmable as right or wrong: right
   → carry on; wrong → analyse again and see whether the script can fix it. «Nova parede interior» must show where the wall
   starts (the hand cursor was unclear). **Done 2026-12-17:** reader (`ferramentas/planta/analisar.py`): dark wall-thin
   open triangle fills closed, repeated parallel bands (deck boards, pergola slats) removed from the wall mask, 45° hatching, free-standing
   untextured pieces (island, furniture) dropped, openings split by a short unhatched piece merged, weak reading retried
   half a pixel off, short oblique pieces dropped, house inside its plot found by grouping wall pieces (`casa_na_regiao`);
   several files at once (`de_desenhos.py` `candidatos_de_varios` / `ordem_ficheiros`: plans first, elevations/sections/roof/
   accessibility/site skipped and named, 300 s shared, progress per file, files left out named); red reading without opening
   not offered; oblique houses (Caes, wings at 45°) say «Encontrei a planta, mas tem paredes oblíquas…» (chain builds square
   plans only); review (`gerador/web/revisao.js`): «Está certo» / «Está errado» per item (the drawing under the plan is looked
   at again and the reading corrected, or it says what to fix by hand), «Desfazer», and a «Relatório da revisão» download
   (walls and openings only) to send back; «Nova parede interior» with crosshair, snap point, start mark, rubber band with
   length. **Still open:** Ribamar (glazed living-room wall facing the deck not found, the outline does not close: the generator says so), Gaia (three
   stacked views Existente / Sobreposição / Proposto: the reader takes the plot's strips of 26,7 × 7,9 m instead of the
   house), oblique houses cannot be built by the configurator chain.
   **Seventh round, plan reader fine-tuning (user 2026-12-17: «eu quero que ele leia qualquer tipo de plantas e com
   precisão consegues dar ainda mais fine tuning nele?»; done 2026-12-17/18):** a control set of 7 projects (Vila Real,
   Fernão Ferro, Ribamar, Gaia, Caes, Torres Vedras, Sobral) was read before and after every change (local scratch only;
   client drawings never go to Git). Vila Real, Torres Vedras and Fernão Ferro read wall for wall the same as before.
   - Glazed sides: glazing drawn as thin pane outlines between two wall ends, with columns standing in it, is read as
     openings in a wall of the house's thickness (sliding door from 2 m, otherwise window), marked «por confirmar»; also a
     glazed side running from one corner to another (1,45 m or more). Ribamar's living-room glazing is found, so the outside
     walls close: Ribamar now gives a plan (9,0 × 14,2 m); before it said «Encontrei a planta, mas não consegui fechar o
     contorno exterior».
   - Solid walls drawn as black fills split into triangles: the triangles' inside edges are no longer read as hatching
     (false openings in a solid wall).
   - A thin glazing reading no longer replaces a real wall's thickness; an outside wall drawn as 3+ thin parallel lines
     (glazing) becomes glazing in a wall of the house's thickness.
   - A facade line drawn on past the house corner as the plot wall is cut at the corner (Gaia).
   - A wall drawn as two layers side by side (structure and insulation/cladding, each with its own hatch) is read as one
     wall: Sobral's facade went from 0,10 m to 0,25 m with its three windows.
   - Plans offered: the ground floor first by the sheet's name (Piso 0/1, R/C before Piso 2, andar, accessibility sheets);
     the same plan drawn several times on one sheet (Existente / Sobreposição / Proposto) offered once. Gaia now offers its
     ground floor first (18,2 × 5,2 m).
   - Sheets analysed one by one as they are read (plans first, house-sized views at once, bigger views last): Sobral's
     house is found in time (10,1 × 6,25 m; before, a wrong 9,1 × 6,3 m reading).
   - A house drawn inside its plot: a second way to find it when the first gives no plan (Caes again says «paredes
     oblíquas»).
   - Latent bug fixed: the sheet-name pattern for elevations/sections (names ending _AL / _CT) never matched (a control
     character where a word boundary was meant).
   - **Still open:** oblique-wall houses (Caes) cannot be built by the configurator chain; windows drawn with dashed swing
     arcs can be typed as doors; some small (~0,4 m) windows are missed (both addressed in the eighth round); reading a file of 20+ sheets takes several minutes
     (Sobral about 7 min on the PC; the browser is slower); small Ribamar oddities (a 0,46 m "door" at a corner, one door
     typed as sliding). Ribamar and Gaia are no longer open (see sixth round).
   **Eighth round, windows and doors (user 2026-12-18: «Afinar as janelas»; done 2026-12-18):** same 7-project control set,
   read before and after (local scratch only).
   - Opening edges in hatched walls are taken where the hatching really stops (before: 5 cm steps, up to 5 cm off on each
     side). Checked against the drawings' dimension ticks: Sobral's south windows now read 0,95 m (the project docs say
     0,95; before 0,90), a small Vila Real window 0,50 (before 0,40), Gaia's two windows 1,60 (before 1,55), nine Vila
     Real openings within the ticks.
   - Small windows 0,30–0,40 m in a hatched wall are kept when their glazing is drawn (a bathroom window).
   - Doors drawn with a dotted or dashed swing and a frame line along the opening are doors (Gaia's bathroom door and a
     Sobral interior door by the stair were read as windows). A window whose glazing is drawn inside the wall stays a
     window even with its sashes' swings drawn.
   - The swing search also looks at the quarter the leaf sweeps (dense hatching beside a door hid a dotted swing), and asks
     for an arc drawn all along it: lines near a stair (Ribamar) are not a swing.
   - A window read only from lines that may be the wall's faces running on gives way to a real swing arc; a straight line
     leaving a jamb (the patio paving at a Ribamar window) is not enough.
   - Sliding windows/doors drawn as two offset leaves are typed «correr»: three Fernão Ferro openings (2,00 m and two
     1,40 m, toward the deck), before «janela».
   - Plans offered: an accessibility sheet comes after the plain plans unless it reads 30 points better (Gaia: once its
     doors were recognised the accessibility copy read better than the ground floor and came first).
   - Bug caught in the control run: a wall too thin for hatching returned the wrong value and the whole Vila Real plan
     vanished without any message; fixed, with a test. Lesson: the candidate search treats a reader error as "no plan"
     (silent).
   - Results: Vila Real 82,0 (same walls and openings, widths exact), Fernão Ferro 62,7 → 63,9, Gaia 38,4 → 42,2 (ground
     floor still first), Sobral 63,2 → 68,1, Ribamar, Torres Vedras and Caes unchanged.
   - **Still open:** Ribamar's 1,25 m kitchen passage with no leaf drawn is not read as an opening (two walls in line);
     oblique-wall houses (Caes); large files slow (Sobral about 7 min on the PC); a 0,46 m "door" at a Ribamar corner.
   **Requirement (user 2026-12-18):** the plan reader is the core of the document generator and «tem de estar a funcionar na
   PERFEIÇÃO»; a fix for one plan must never break another. Plan proposed 2026-12-18 (detail in `insights.md`, 2026-12-18):
   (1) control tool + an approved reading per test project, nothing published unless all read the same or better; (2) self-check
   against the drawing's own dimension chains, opening labels and room areas; (3) doubts flagged with a confidence, review step
   mandatory for them, user corrections saved into the approved set; (4) better source files (DWG/DXF/IFC instead of DWFx, which
   carries only lines and text); (5) opening rules as evidence scoring with a margin. Order 1 → 3 → 2 → 5, 4 in parallel.
   Status: proposed, awaiting the user's go-ahead. **Open question for the company:** can the architects send DWG/IFC?
   **Roadmap of documents per project (user 2026-12-15):** now Módulos, Cobertura, Listagem de material; NEXT (announced for
   every project, "irão ser os próximos documentos que vamos gerar para cada obra"; on standby until the user sends the Torres
   Vedras examples): (1) **Mapa de quantidades** with ÁREA TETO - GESSO CARTONADO AT1, ÁREA PAREDES - GESSO CARTONADO, ÁREA
   TETO - GESSO CARTONADO HIDRÓFUGO, ÁREA PAREDES - GESSO CARTONADO HIDRÓFUGO, ÁREA PAREDES - GESSO CARTONADO IGNÍFUGO, ÁREA
   PAREDES - CERÂMICO, ÁREA CHÃO - DECK, and Montantes para teto e calhas de suspensão; (2) **Mapa de eletricidade** (2026-12-17: the user said «Sim podes criar» to our own
   electricity agent: `eletricista`, `.claude/agents/eletricista.md`, standard `conhecimento/eletricidade.md`, tool
   `ferramentas/documentos/resumo_eletricidade.py`). The user also
   announced a Torres Vedras Cobertura document to upgrade the one we generate ("podes dar upgrade no documento que geramos
   atualmente"). PENDING: the three files did not reach the computer (not in Downloads, Desktop or the Torres Vedras folder);
   the user was asked to send them again.
   **Client page (2026-11-11, Ribamar, the first real house):** the page built straight from the automatic reading was
   rejected ("péssimo", walls looked like pillars, the garage ramp buried by the terrain) — the user wants a page "digno de
   apresentar a um cliente" with a maquette view AND an ultra-realistic view. Now: a clean house description (`casa.json`:
   storey volumes, rooms/loggias/openings carved, finishes from the drawings' notes, ground reshaped around the house) →
   `ferramentas/pagina/casa_blender.py` (Blender: GLB for the interactive 3D + Cycles images) →
   `ferramentas/pagina/gerar_pagina.py` (one HTML: images, 3D Realista/Maquete, storeys, areas, finishes). DWG → DXF with
   the ODA File Converter; `ferramentas/dxf/leitor_dxf.py` reads it. Ribamar's description is measured by hand on the DXF
   for now (`_trabalho/ribamar/`, local); the automatic reading should later produce `casa.json`.
   **Documents per client page (2026-11-12):** each page is a different project and client, so each needs its own
   files. Claude's proposed list waited for Dinis's validation (hub task 182 «Validar a lista de documentos para fazer uma
   página», hub › Páginas › Estrutura da página; the Páginas tab moved from the Builder to the hub's nav-bar on 2026-11-21, user message in registo). **Validated by Dinis 2026-11-18 (changed; the text after this
   is the original proposal, superseded 2026-11-18, see registo):** A essential = only the floor plan (if it has no
   dimensions, two dimensions typed by hand so the program can estimate the scale); former A.2 elevations and sections,
   A.3 site plan + topographic survey, A.4 finishes move to B (if not submitted, DiscoverCasa's predefined defaults);
   the rest "como estava". Original proposal: essential — floor plans of every storey, elevations and sections,
   site plan + topographic survey, finishes; very useful (Claude proposes if missing) — window/door schedule,
   electrical/lighting plan, furniture plan, kitchen/bathroom design, landscaping, site photos, area table; optional —
   architect's 3D model, client's choices and references, page texts. Formats: DWG/DXF → DWFx → vector PDF → scanned.
   **Lighting:** "nós costumamos ter o esquemas elétricos das casas mas na falta deses esquemas adaptas e fazes a melhor
   iluminação possível para aquele projeto" — use the electrical plan's light points when there is one; otherwise
   design the best lighting for that house. Dropping the files in the hub comes later, "quando tivermos tudo definido e
   já criares páginas como queremos com a qualidade desejada" — not now.
   **View from inside (2026-11-12):** "nós vamos querer replicar pelo menos o exterior visível da casa do cliente" — so
   the 360° tour shows the view the client will have from inside. Method in `insights.md`: no site photos ("não vamos conseguir ter
   fotos das casas") — the surroundings are built from open data (DGT LiDAR + orthophotos, OSM, terrain model).
   Order: the visible exterior is done BEFORE the 360° renders — "quando for para fazer os renders 360 vamos precisar já
   do exterior feito para eles ficarem minimamente fidedignos"; they are two separate items of the documents list.
   **Decisions 2026-11-13:** phase 1 = the checkpoint «Do desenho à página do cliente» operational, quality up
   afterwards; every client page has the 360° tour at the house's quality (hub task 183); houses and pages are always
   reviewed before going to the client; GPU work runs on the user's home PC; pixel streaming only for the VR.
   **2026-11-18 (page for final tests):** the user wants the Builder pages completely ready for final tests, one page
   finished with maximum-quality renders, first asked on the office PC, then moved the same day to the home RTX 2060
   («podes correr os renders no PC de casa na RTX2060 quando tiver finalizado da-me o link»: the 2026-11-13 «home PC»
   rule stands). Pages built only from a floor plan are NOT marked «baseada em padrão» in the hub (user 2026-11-18,
   «nao marques as páginas»). Page details (task 181, 15 questions, concluded in the hub but unanswered by Dinis):
   defaults used — page name = house name only (no client name), PT only; sections: opening photo, facts, menu, 360°
   tour, images, 3D, plans, areas and materials, «Como construímos» (the DiscoverCasa method explained to clients),
   closing «Gostou da sua casa?» with a button to discovercasa.pt; legal line «Imagens ilustrativas: mobiliário,
   decoração e envolvente indicativos; áreas do projeto». **Pending:** Dinis's answers to task 181. Built: `ferramentas/pagina/interior.py`
   (furniture, stairs, doors, skirting, downlights, lamps as Cycles lights, kitchen, fireplace, bathrooms, plants,
   pictures), 360° tour with minimap, plans per storey with furniture, «Como construímos»; Ribamar furniture follows the
   architect's DXF furniture layers, other rooms are DiscoverCasa's proposal.
   **The tour is a mode of the 3D viewer (2026-11-18):** "o tour deve ser um modo que o cliente seleciona e de fora do
   modelo consegue anda de ponto em ponto" / "consegue clicar e entrar no panorama e depois anda de panorama em
   panorama" — «Visita 360°» shows the house from outside (roof and upper storeys cut), a circle per point; tap → fly in
   → panorama → walk point to point → «Ver de fora». No separate tour section.
   **Review of 2026-11-18 (night):** the tour never cuts the roof or storeys (every point seen from outside; tabs
   Todos / Piso 0 / Piso 1); a point at the top of the stairs links the hall to piso 1; the 3D shows only the plot and
   a few metres round it, real ground, nothing invented (no trees unless drawn); **no «Como construímos» and no
   closing «Próximo passo» on any page** ("não vamos querer isso de raiz"); no loungers on loggias, the ones on the
   ground face the garden.
   **3D viewer after a colleague's critique in the hub (2026-11-20, user: "Podes proseguir com todas as alterações …
   podes ignorar o ponto 9"):** «Início» button (everything shown, first view); «Sombras» tick (off = no baked light, no
   sun shadows); «Exterior» hides only the fences (drive and walls stay with the ground); the ground's hole under the
   house is capped while the storeys that fill it are hidden; views are timed flights (zoom works at once, «De cima»
   steady, «Rodar» turns round the house and stops on a second press); tour buttons over the panorama work, «Ecrã
   inteiro» fills the window where the browser refuses full screen; room names step aside from the tour's points in the
   plans. No added vegetation (point 9 ignored). The critique's other suggestion: test the page with people who get no
   explanation (onboarding?) — open.
   **Interiors when a 3D page already exists (user 2026-11-20, Matosinhos):** «quero que faças os interiores tal como
   estão na página... a cozinha da fração A deve ser como está na página / O resto dos interiores que não está presente
   na página faz como as plantas do projeto» — the renders use the hub page's interiors (kitchens, bathrooms, wardrobes) as
   they are; the rest of the furniture follows the architect's plans (positions, round tables, armchairs on balconies).
   Style: modern and minimalist — the rounded procedural sofa was «demasiado fake», classic CC0 sofas (chesterfield,
   tufted chair from Poly Haven) «terríveis»; «a mesa e cadeiras devem combinar com a envolvente» (oak like the floor,
   black like the window frames); the armchair beside the sofa becomes a one-seat «mini sofá» of the same style.
   Implemented in `ferramentas/pagina/interior.py`: sofa redesigned (straight, slim arms, crisp cushions, slim black legs,
   linen `tecido_sofa`); `larg` ~1.1 gives the one-seat sofa; `mesa_jantar` gained `redonda`, `mat`, `mat_base` and chair
   materials `cadeira {estrutura, assento, costas}`. (Earlier sofa/bed critique: 2026-11-18, registo.)
   **STANDARD for every page delivered to a client (user 2026-11-21, Matosinhos; he expected it already defined):** «quando
   digo o 3D digo mesmo o 3D interativo» and «a visita 360 deve estar incluida como uma feature também dentro do 3D tal como
   fizemos na nossa página de ribamar … padrão para qualquer página que seja para entregar ao cliente» — one interactive 3D at
   our quality (Blender-baked light, real materials; «tens de fazer o 3D com a nossa qualidade também»), with the 360° tour as
   a mode inside it (Modo Explorar | Visita 360°). When the project already has an interactive 3D on the hub, «the 3D» is that
   one: keep all its controls on our baked model; no separate low-quality «modelo técnico» beside it. Outside ripado is modelled
   real, covering exactly its zone. Tool: `ferramentas/pagina/gerar_pagina.py` + `modelo_pagina.html` accept a «camada» (ES module
   added to our 3D: moving parts, shutters, electrical symbols, neighbours); for Matosinhos the hub's static parts were baked
   (sun 21 Sep 10:00, live sun when moved). Consistent with the 2026-11-18 «tour is a mode of the 3D viewer» rule above.
   **360° tour in EVERY room (user 2026-11-21, Matosinhos):** «quero que tenha pontos 360 em todas as divisórias: quartos,
   sala, casas de banho, garagem, tudo, até uma vista de cada casa da parte de trás no jardim. É suposto ser um tour pela
   casa, apresentar a casa a um cliente, atenção no detalhe» — a point in every room (bedrooms, living rooms, bathrooms,
   kitchen, garage, storage, halls, balconies) plus one view of each house from its back garden; it must work as a tour
   presenting the house to a client: no camera inside furniture or walls, no black corners or black door/wall parts, no
   furniture in walls, aligned walls. Check these before delivering (Matosinhos doc 120 failed them; round 3 redid it, 24 points).
   **Logical review of the 3D before every preview (user 2026-11-23, Matosinhos):** «estes erros … são erros que se tu analisares
   o 3D de um ponto de vista lógico tu não deverias cometer» — review the model logically, not only visually: balcony/terrace
   furniture is outdoor furniture (black-metal bistro sets); check furniture against railings and walls (collision check) before
   every render; cladding in the plane of the finish it replaces and down to the ground; fix the errors found and any others.
   **Preview and approval before upload (user 2026-11-21, Matosinhos):** «quando acabares os renders e o 3D da upload ao
   link para o hub» and «antes e fazeres tudo mostra-me um preview do 3D e dos renders 360 para aprovar» — standing rule for
   client pages from now on: show the user a preview of the 3D (captures) and of the 360° renders (contact sheets) and get
   approval BEFORE uploading a client page to the hub. After approval, build the final page and upload it.
   **Real exterior always (2026-11-13):** "o exterior não deve estar só presente na tour 360 mas sim sempre em todos os
   projetos a não ser que seja mencionado que não queremos" — the surroundings are in the 3D, the images and the tour
   of every house unless told otherwise. Render stations: any PC (first the home PC, RTX 2060 6 GB — user confirmed,
   not 2080; Sebastião's PC may be another), each with its own technical account; no PC uses its GPU before the
   «Começar neste PC» order is given in the hub (user 2026-11-13) — `conhecimento/posto-render.md`.
   Settings panel wished ("Futuramente"): "um painel onde podemos definir este tipo de coisas, comprimentos dos módulos
   e a sua composição" — today in `sistema_construtivo.json` (`estrutura.divisor`) and each `config.json`.
   **Production documents for every new project** (2026-10-16 night): "quero que sejas capaz de desenvolver um
   documento igual ou do género desse dos módulos e da cobertura independemente do projeto … de forma a podermos modelar
   a casa sem erros e já como irá ficar no fim da construção"; with "um documento com a listagem de material"
   (2026-10-20) → `ferramentas/documentos/gerar.py` (Módulos, Cobertura, Listagem de material; `sistema-construtivo.md`
   §2c). The Módulos reviewed "está absolutamente correto"; the other two: his review pending.
   **Listagem (2026-11-19):** a total per timber section ("madeira total de 22x7,5, madeira total de 11x7,5 …", with m³)
   and a «Compra» for every product in the material the company buys (the Hub list) — rulebook §0a.
2. **Budgeting from the materials**: "futuramente eu vou-te fornecer e terás acesso a uma lista de materiais e
   fornecedores onde vais conseguir ter o preço de cada material" (PENDING), showing how the sums are made. The price:
   "materiais, mão de obra, fundação, caixilharia, especialidades, instalações e pré-instalações, licenciamento e IVA"
   (especialidades = the specialty projects — ours; IVA rate not said); "Isso é um passo futuro podes anotar".
   Update 2026-11-10: the company's prices and suppliers live in the Hub (separate system) and reach Design read-only
   on working days at 6:00 Lisbon (tables `hub_*`, migration 0016; see registo 2026-11-10). Whether this is the awaited list: open.
   Answered 2026-11-10: YES, the Hub list is the official materials list (Step Inside task 163 and this price list); the user will check the first send (971 materials, 1 090 prices, 54 suppliers) against the original list.
3. **Client platform instead of Enscape + Chaos Cloud**. Today SketchUp → Enscape (VR tours, AR on mobile, 360 renders)
   → Chaos Cloud Virtual Tours shared with clients. Goal: a client area on the website where each client sees their
   house or project whenever they want.
   **Named "Step Inside" (2026-11-05, our naming at the user's request: "more of a name you would give to a project
   that will be for commercial use, a service we will sell"; internal id stays `plataforma_cliente`; the user may still
   rename it; no alternatives chosen).** The user supplied a technical spec dated 2026-11-05
   (`Discovercasa_Especificacao_Tecnica_Claude_Code_v2.md` + `Discovercasa_Plano_Tecnico_Revisao_v2.pdf`, same content;
   kept locally, not in Git). Key points only: pipeline documents → Claude Code parsers → Blender → exports
   FBX/GLB/USDZ → Unreal build → Cloudflare R2 → Supabase + GPU runtime with Pixel Streaming → hub → client 3D/AR/VR;
   phases 0–9, starting with Phase 0 (audit). Rules: no paid cloud resources, GPUs, buckets, DNS or production changes
   without explicit human approval; never invent dimensions (mark NEEDS_HUMAN_REVIEW). Reference costs (to show per
   workflow component in the hub): RunPod RTX 4090 Secure 0.89 USD/h, Community 0.34 USD/h; R2 0.015 USD/GB-month, 10 GB
   free, no egress; 1 USD = 0.89131 EUR on 2026-11-05; 8–15 GB per house. VR risk: Lumen does not support VR, Pixel
   Streaming VR is experimental. Decisions for DiscoverCasa are listed in the spec's §16.1 (become "decisão" tasks in the hub).
   **Phase 0 (read-only audit) done 2026-11-07**, report `step-inside/docs/audit/current-architecture.md` (Portuguese):
   repo, Cloudflare (no account access), Supabase, PDF/DWFx → Blender pipeline, this PC's inventory (cannot serve
   Unreal 5). Findings and proposals (client drawings tracked in Git; Phase 7 before Unreal) are in `insights.md`
   (2026-11-07; drawings purged from the history the same day, phase order still awaiting the user). The user asked on
   2026-11-07 to start the project's tasks.
   **Workstation (user 2026-11-07):** he intends to test a PC outside the company, not the company PC inventoried above
   (so its "cannot serve Unreal 5" verdict does not apply to the test machine). Read-only inventory script
   `step-inside/ferramentas/inventario_workstation.ps1`; hub task 50 stays "em curso" until that PC is inventoried.
   **Home PC inventoried 2026-11-07 (hub task 50 concluded):** Ryzen 9 5900X (12 cores), 32 GB DDR4-3200 (2 of 4 slots
   free, board max 128 GB), ASUS ROG Strix X570-F, RTX 2060 6 GB, two SATA SSDs (C: 15 GB free, D: 83 GB free, no NVMe),
   Windows 11 Pro; Blender 5.2.2, Epic Games Launcher, Node 24 (no Python / Git). Below spec §6.2 on VRAM (6 vs 16 GB) and
   disk. Our assessment (no new workstation; 2 TB NVMe first; keep the GPU until the first Unreal test) is in
   `insights.md`, **approved by the user 2026-11-07** ("Sim, aprovo"; hub decision 3 decidida, task 154 in the Phase 4
   checkpoint; nothing bought before Phase 4, the user buys it). Pending from the user: PSU wattage and case, whether the home PC may
   hold client drawings, phase order (Phase 7 before Unreal); the user (2026-11-07) had them noted in hub task 154 and
   asked to proceed.
   **Storage available (user 2026-11-10):** the company has 2 TB of Google Drive; the user asked whether the heavy 3D files could
   live there instead of Cloudflare/Supabase. Our analysis (not a decision): Drive for masters, archive and backups;
   served files (hub, phones, AR) on Supabase Storage now / R2 later. Use measured 2026-11-10: storage 116 MB of 1 GB,
   database 15,7 MB of 500 MB. Details: `step-inside/docs/audit/current-architecture.md` §5 (2026-11-10 note).
   **Client link vision (user 2026-11-10):** projects are developed in the hub; then the client gets a link to a page with the 3D
   model, several views, virtual tour, other information, and AR and VR, available whenever the client wants. Our design (not
   decided by the user): unguessable token link, short-lived signed file links, revocable; heavy files are downloaded and
   rendered by the client's device, not pixel-streamed (Pixel Streaming is a separate later phase).
   **Phase 1 done 2026-11-07** (data contract and input quality; hub checkpoint 21 concluido). **Test projects decided
   (user 2026-11-07, "Sobral Tipo 1"; hub decision 17):** Torres Vedras + Sobral Tipo 1 (engineer drawings, flat lot;
   `step-inside/projetos-teste/`). Sobral Tipo 1 report is NEEDS_HUMAN_REVIEW (two open questions filed in
   `Construção Sobral/docs/estado.md`). **Still open:** PSU/case,
   client drawings on the home PC, Cloudflare panel access (task 47).
   **Phase order decided (user 2026-11-07, hub decision 18):** Phase 7 (AR on the phone) right after Phase 3, before the
   Unreal Phases 4–5 (order 0, 1, 2, 3, 7, 4, 5, 6, 8, 9). **Requirement (user):** the AR must be realistic too — "não tanto
   como nos óculos VR mas ter um nível de realismo bom e não aparentar ter materiais simples": real PBR textures from
   Phase 3, relief as normal maps, baked ambient occlusion, frames and glass modelled; approved next to photos of the built
   Torres Vedras house. **Clarified 2026-11-09 (user):** that is the WORK order only; the hub shows the phases in the
   phase-number order 0…9 (Fase 7 stays in its place, after Fase 6, marked "em curso"). AR will not reach Unreal realism (`insights.md`). Open: photos of the real materials from the user.
   (Decision 18 in the "still open" lists above is now closed.)
   **Phase 3 started 2026-11-09 (user: "sim podes começar"); product decision — common material list:** Step Inside may be
   sold to third parties (other builders), so materials use a COMMON list valid for constructions different from
   DiscoverCasa's ("se formos vender a terceiros precisamos de uma listagem comum para construções diferentes da
   Discovercasa"). Implemented as the common catalogue `step-inside/materiais/catalogo.json` (45 master IDs `MAT_<MASTER>`,
   variants `MAT_<MASTER>__<VARIANT>`, builder-agnostic, PBR values) + one mapping per builder
   `step-inside/materiais/mapeamentos/<builder>.json` (DiscoverCasa: 44 products -> 33 IDs). **Pending from the user
   (week of 2026-11-09, hub task 163):** associate DiscoverCasa's OFFICIAL materials list; the DiscoverCasa mapping is
   now INFERRED (from `ferramentas/modelo/sistema_construtivo.json`) and becomes CONFIRMED with it. To settle when it
   arrives: names the visit models use that are not in that JSON's materials list ("Betão", "OSB", "Painel sandwich
   RAL 7016", "Madeira 160x80", "Madeira 200x100" — they come from the layers / house configs), and the pergola
   "Telha" (still "cerâmica ou painel imitação telha (a confirmar)", JSON line 251). JSON not changed.
   **Textures (2026-11-09, user: "Sim, descarrega"):** 16 free CC0 ambientCG packs (2K, 359 MB, PC only, git-ignored) are
   linked to 26 catalogue materials and both visit models are textured. **Still pending from the user:** photos of the real
   DiscoverCasa materials (ripado, capoto, painel da cobertura, caixilharia); the CC0 textures stand in meanwhile (hub task 156).
   **2026-11-11:** user order «Fase 3 avança com as texturas reais ... e com a Lista oficial de materiais ... e depois para os interiores»:
   official list confirms 21 of 44 products (details `step-inside/docs/fase3/README.md`); manufacturers publish no textures, real photos still
   needed (task 156). Interiors (task 167): test with furniture, decide later; free CC0 models (Poly Haven, downloaded, local only).
   «Ver em 3D» now also on iPhone rows of the AR test. Build Your House on phones: «para já não» (deferred).
   **Phase 1 started 2026-11-07** ("Contrato de dados e qualidade de entrada", hub checkpoint 21 em curso): schema
   `step-inside/schema/fontes_projeto.schema.json`, tools `step-inside/ferramentas/fontes/`, 15 tests, report
   `step-inside/docs/fase1/`, test projects Torres Vedras (report WARNING, 202 CONFIRMED / 2 INFERRED / 10 MISSING) and
   Sobral (catalogue only); all 0 €, nothing in production changed. Open hub decisions: 17 (which two test projects;
   suggestion Torres Vedras + Sobral Tipo 2) and 18 (Phase 7 AR before Phases 4–5 Unreal; suggestion yes).
4. **Configurator** like IKEA Builder / Kreativ — "DiscovercasaBuilder" (his name, 2026-10-21): the client picks the
   shape, then the m² and the pé direito, sees the base with its price, builds with 3 m walls ("Estilo como se construía
   no jogo SIMS"), never sees "módulo", the price live; prices predefined before any launch ("não temos qualquer tipo de
   problema de transparência"). Developed since 2026-10-20 in its own session (worktree `BOB Claude - configurador`,
   branch `configurador`; brief `sessao-implementacao.md`) — current state, requests and history:
   `configurador/docs/especificacao.md`. (The 2026-10-15 wording "neste caso módulo a módulo" and "the m² first" were
   superseded 2026-10-20.) 2026-10-29: after the openings a **step 7** — his "menu de Pérgolas e Garagens e Espaços
   exteriores que seja necessário construção por exemplo um anexo" (the screen's title "Pérgolas, garagens e anexos" is
   ours): (a pergola; a garage or an annex, attached under the house's roof or separate with its own) — `sistema-construtivo.md`
   §3d; the DISCOVERCASA brand returns to the shape (step 1) — spec §2. "Online builder" is his term for it too.
- **Validation**: model houses already built and compare with the materials really used ("se os valores de materiais
  gastos estão perto do que nós realmente usamos") — Torres Vedras; its company drawings D2503 (roof, modules) received
  2026-10-16; the real materials list: pending.
- Not defined (not asked): what "o nosso software" is; the website's platform. Items 3–4 mean publishing on the web —
  the repo is private (client data). Time budget (same day): the reader reads sheets named as plans first (`PLANTA`, `_PL`), and skips the guessed scales when the title block's scale finds no plan in a view: without this the slower reader ran out of its 4 minutes on 20+-sheet sets (Sobral) before reaching the plans. Ribamar and Matosinhos are not read (nor were they before).

   **Gerador review step (user 2026-12-10, «sim, acrescenta mas isso continuar sem tocar nossos tokens e corre apenas com scripts certo?»):** step 3 «Rever paredes e vãos» — the walls and openings read, drawn over the sheet's own lines (the engine maps sheet mm → plan metres: `folha_para_planta` in each plan's `origem_desenho`, both readers; `de_desenhos.fundo_svg`). Click a wall or an opening to fix it: wall exterior/interior, delete; opening type (janela / porta / porta de correr), position, width, height and sill (exterior walls), delete, add; drag an opening along its wall; draw a new interior wall; undo (Ctrl+Z), «Repor a leitura». A list «por confirmar» names what the reader could not settle (openings neither window nor door — `duvida` —, openings off their wall, overlapping, odd widths, windows in interior walls); generating with items left asks first. Interior doors stay the standard 0,80 × 2,00 (method §3): only their position counts. Runs only as code in the browser (no AI, no tokens, nothing uploaded). Tested on "Vila Real" in the browser: plan read in ~2 min, drawing aligned, 4 openings to confirm, the 4 documents generated from the corrected plan.

## Design hub and project organisation (user 2026-11-05)
- **Goal of the hub**: a way of working where someone who knows nothing about a project can open it and see what it
  is, its goals, phase, what was done and on which day (day only), future goals and steps, and how projects connect.
  "Início" = clean, precise, some detail, not cluttered. Every page opens with a detailed step-by-step workflow to the
  next checkpoint. Anyone can add checkpoints/small tasks (on the project page or on Início); new ones are flagged as
  "added" the first time they are seen (small pop-up). Navbar: Início + one page per project; profile menu (Área
  pessoal, Definições, Novidades, Sair); Sugestões icon (anyone suggests hub changes); notifications bell ("User x task
  x is concluded": assigned, concluded, state changed). Build Your House page: describe first, then a button to the app.
- **Decisions in tasks**: a task that needs a decision shows a "decisão" pop-up with all options, pros/cons and costs;
  every decision is recorded as "we chose X instead of Y" with the other options kept.
- **App independence rule**: the apps are connected but independent, usable without each other; they help each other
  only when it saves time and tokens, shown as "Sugerido: usar <app>" (also explained on Início). Builder and Build
  Your House follow the DiscoverCasa method for now; later they should also work for non-DiscoverCasa work ("for now
  keep it as it is but have that in mind").
- **Organisation (ours)**: each project has a code folder, a published folder and a branch prefix
  (build-your-house/, builder/, gerador/, orcamentacao/, step-inside/), documented in `PROJETOS.md` (repo root).
- **Status** (2026-11-05): LIVE on design.discovercasa.pt (`hub/inicio-projetos` merged into main); migrations
  0004/0005 applied to the Design Supabase after the user's "Sim, aplica"; Playwright 28/28 (simulated database). The user asked for design inspiration from
  GSAP skills, React Bits, taste-skill and impeccable, and a final Playwright check with feedback.
- **Pending with the user**: confirm the name Step Inside (migrations applied and hub published 2026-11-05).
- **Team chat (superseded 2026-11-11, see registo)**: the general chat built the same morning (migrations 0018–0021) was
  removed; conversation now lives inside each task/checkpoint screen (table `atividade`, private bucket `chat`; migrations 0022/0023).
- **Team work in the hub (user 2026-11-11)**: the user acts as manager; collaborators help and may leave a task nearly done,
  only awaiting the user's approval (state «À espera de aprovação»; editors approve or send back). Início: each project opens a
  pop-up of tasks needing attention; each task/checkpoint has its own screen (status in topics, ask for a status, suggest,
  ask for approval, tag people, conversation with files/images/video/audio, button to the project). Tagged people get a
  notification and a pop-up on opening the hub. Critiques/comments per project (erro, não gostei, sugestão, comentário, with
  images) when someone tests an app. «Comentar» button (user 2026-11-11, «põe em todas as abas»): inside every app (Build Your
  House, Gerador, Orçamentação, Step Inside AR test page) and in the hub top bar (every hub tab); preset to the project on a
  project page, otherwise asks which; «onde» pre-filled (app, step, browser, screen size); saved in `criticas`
  (`public/js/comentar.js`). Project tabs: Workflow (with pipeline/custos and «sobre» as sub-sections) + Documentos
  (+ Teste do AR on Step Inside); everything collapsed on opening; task descriptions in an accordion; the project «ponto de
  situação» must be topics, precise and clear (Feito / Agora / Falta), not a description.
- **Notification rule (user 2026-11-11, supersedes 2026-11-06 "with a notification to the team")**: notify only what has impact
  (checkpoint concluded, task concluded, decision opened/taken, critique/error in a project, social-post approval request) plus
  personal ones (tagged, task assigned, status request, approval request). Everything else goes to the Log (hub tab next to the
  Checklist, visible to all; table `registo`, column `detalhe`), shown as side notices on opening the hub (each person can turn
  them off in Definições). Claude writes the detail in the Log.
- **Claude's questions to a person** go into the conversation of the relevant hub task, tagging the person (not a general chat).
- **Awaiting Dinis (task 169 conversation, tagged)**: answers to items 1–11 of hub task 169 (price parcels, missing Hub
  materials, tiles/capoto conversions): file them into `orcamento_parcelas` (database only) and `orcamentacao/README.md`.

## App hierarchy (user 2026-11-06)
Agreed from the user-supplied "HIERARQUIA_E_ROADMAP_INTEGRADO_DISCOVERCASA" document (see registo 2026-11-06):
- Each app works alone; each capability has one technical owner; one owner per technical task.
- Data authority: prices only in Orçamentação; quantities from the Builder; configured design from Build Your House;
  terrain belongs to Smart Land (Build Your House and Step Inside only consume it).
- "The Builder is the authority of the DiscoverCasa construction method; other products may consume it but do not
  depend on it" (replaces "the Builder is the base, everything depends on it").
- Builder defect fixing does not wait for the Torres Vedras material list; Orçamentação may start its data model with
  clearly marked test data; Gerador release policy: documents with known problems are marked "COM PROBLEMAS — NÃO
  UTILIZAR EM FÁBRICA"; every engine change is checked against the regression references (Torres Vedras, L house, U/T
  house, hidden roof, visible roof, pergola).
- Only the contracts needed now (architecture BYH → Builder; quantities Listagem → Orçamentação with stable product
  codes), not a full multi-organisation platform / 9-module contract; checkpoints stay as they are (Smart Land phases
  not merged); BYH and Step Inside phase 0 audits done jointly.
- **Orçamentação status (2026-11-11)**: the contract «quantities Listagem → Orçamentação with stable product codes» is delivered
  (44 codes, `ferramentas/documentos/codigos.py`; links to the Hub price list in `orcamentacao/ligacoes.json`, 27 of 43
  products, all inferred; page `/orcamentacao/`). Torres Vedras materials with a Hub price: 23 828,43 € without VAT
  (30 of 54 lines; labour, foundation, installations, licensing, margin and house VAT not included). Open for the user:
  how each price component is calculated (hub task 42) and the VAT rate (task 43); the team confirms the links (task 168).
- Open business decision: sell BYH / Step Inside to third parties? (Step Inside: the user's 2026-11-09 wording "se formos vender a terceiros" shows the sale is being kept open, not decided; Phase 3 materials are builder-agnostic for that reason.) (Design accounts come from the Hub.)

## Social media (user 2026-11-06)
- Instagram/Facebook posts are planned in advance in a Google Sheets workbook ("DiscoverCasa Post Mensal - publicações"):
  one post per week, each month = 4 weeks (Semana 1-4); a post = title "<Obra> - <topic>" (e.g. "Boelhe - BF",
  "Matosinhos - Estrutura", "Ribamar - Mov Terras"), up to 5 photos (Foto 1-5) and the caption with emojis and hashtags.
  Caption and photos are approved before publishing (approval comments in the sheet).
- Obras followed for content: Matosinhos, Casa dos Cães, Boelhe, Ribamar, Gaia, Oliveira de Azeméis, Lagos (plus Sobral and
  Torres Vedras in posts). Content phases per obra: Projetos, Mov (movimento de terras), BF (base de fundação), Estrutura,
  Acabamentos; Gaia "Aumento" (extension of a house DiscoverCasa built), Oliveira de Azeméis "Garantia" (client testimonial).
  Matosinhos plan: 1 terras, 3 BF, 2 estrutura, 2+ acabamento posts. Older sheets (Maio 2025?... MarçoAbril, "Geral" with a
  daily plan) exist, not imported.
- Hub tab "Redes sociais" (#/social) built and published 2026-11-06 (design.discovercasa.pt; migrations 0009/0010 applied).
- Practice (user 2026-11-06): when a planned weekly post is not done, the team moves a later post (the next one, or two ahead) into that week; the hub allows it ("Não feito", "Adiantar um post").
- Standing rule (user 2026-11-06): whenever we finish a hub task or a hub test/review note, mark it concluded/resolved in the Design hub in the same piece of work, with a notification to the team (rule also in the Design repo `CLAUDE.md`). (Notification part narrowed 2026-11-11: only for impact, detail in the hub Log; see "Notification rule" above.)
- Hub notifications (user 2026-11-06): per-person seen state (hover 0.6 s, open, or tap the dot marks seen; own actions never unread; phones: tap, no hover). Details: Design repo `supabase/migrations/0014_notificacoes_lidas.sql`, `public/dados/novidades.json`. The Início page must show current data (e.g. a post published in Redes sociais shows "Publicado").
- Import assumptions (past weeks with caption = Publicado; Nov with caption+photos = Por aprovar; no caption = Ideia, or "Não feito" for past weeks) not objected to by the user 2026-11-06.

## Working with the user
**Language and words**
- Talk in **Portuguese (PT-PT)** since 2026-10-09 ("from now on lets try to talk always in portuguese"); docs stay in
  English with the Portuguese terms exactly as he writes them. A Brazilian-style "Atingi meu limite de uso … continue de
  onde parou" (2026-10-20) is the app's text — keep PT-PT. He sometimes mixes English ("dont worry", "keep going").
- He does not know English trade terms ("the terms sill and header i have no idea", 2026-10-09) → peitoril, padieira,
  verga, ombreira (glossary `construcao-madeira.md` §7) and plain words. He may not know a technical term ("explica-me o
  que é um ladrao mas penso que não", 2026-10-20) → say what the thing is and does; an answer given before the
  explanation is tentative.
- The company's own names win: "Os Rufos da platibanda na realidade nós chamamos de Chapéus" → **chapéu**; janela de
  correr (not "sliding door"); "roof" in his early English also meant the ceiling ("fake roof" = teto falso).
- "de encontro a" in his writing = "ao encontro de" (in line with): "os modulos vão de encontro ao tamanho da casa".
- "o builder" = the configurator ("O testo falso ainda não aparece no builder", 2026-10-28; "testo" = teto); "online
  builder" too (2026-10-29).
- **Client-facing names are chosen for a professional look**: "Oculta" instead of "escondida" on the screen ("sendo que
  ambas são a mesma coisa mas é para ficar mais profissional no online builder", 2026-10-29) — same thing, only the
  label changes; the engine keys stay. Ask him for the client-facing word when a screen label is new.
- **Client-facing screen text: short, and the first visit explained** (configurator, 2026-10-29): "Otimiza também as
  descrições da secção de interiores e pavimentos, estão demasiado extensas"; "Para ser mais user friendly no início de
  tudo adiciona um pop-up no meio de ecrã que explica como o cliente navega pela casa" (left button rotates, wheel zoom,
  pan …) → write every new screen text short; a first-time hint where a control is not obvious. The camera must stay
  where the client left it ("quero que continue na câmara que o cliente estava anteriormente"). Spec §11.
- "ele" / "o outro chat" = the other Claude session (2026-10-20) — say which session is meant in a log.

**What he wants from us**
- **Every detail matters** — logged verbatim in `registo-conversas.md` and filed (agent `guardiao-detalhes`): "what i
  want truly is for you to understand how we built and every detail we use or do" (2026-10-09). "Não te esqueças de ir
  aprendendo e evoluindo com cada chat que temos porque muitos insights que te vou dando devem ser relembrados"
  (2026-10-15).
- **Always say what looks off or could be improved** — the issue, why, the better option, even when he knows it
  (2026-09-24). He wants our opinion ("mas diz-me também a tua opinião", 2026-10-21) and our insights kept ("Obrigado
  pelo insight depois grava junto com uma lista de insights que tenhas por favor" → `insights.md`); note even what he
  does not worry about ("Isso é tranquilo, don´t worry mas anota na mesma").
- **The reason behind every detail**, not only the geometry: "analisa este documento ao detalhe guardando exatamente como
  é feito de forma a perceberes o porquê de cada pormenor !!" (2026-10-16). Explain "precisely what happens and why"
  (2026-10-09); visual explanations of hard choices ("Faz-me um esboço…", "volta-me a dar este problema que surgiu com
  uma demonstração visual"); "demonstra-me isso por favor" → a section drawing.
- **Always the DiscoverCasa method** — "o que o arquiteto muitas vezes escreve não significa que tenha de ser seguido
  restritamente, nós usamos o nosso método construtivo sempre portanto segue o nosso" (2026-10-15; Sobral 2026-10-09).
  Still say when it touches the licensed projects (Sobral `revisao-tecnica.md` #26, TV #1).
- Rules he gives hold for every house unless he says otherwise ("those are the rules", "always follow this logic unless
  told otherwise", 2026-10-09). His defaults come with conditions ("por defeito … desde que sejam duas janelas",
  "depende da situação") → record the condition; ask the case it leaves out when it comes.
- **Design choices left to us**: "dependendo da casa vê o que se enquadra melhor, nesta casa por exemplo terias desenhado
  os módulos de forma diferente ?" (2026-10-19); "Vai com a opção que achares melhor, força nisso confiança" (2026-10-20)
  → choose, and say what was chosen and why. He leaves the order of work to us ("Preferes fazer já as alterações …?").
  **No fixed pattern — the best solution per case**: "Não quero que assumas um padrão mas sim a solução mais eficaz e
  inteligente para cada caso" (2026-10-28, on roof shapes) → decide each house on its own geometry and say why.
- **No shortcuts**: "são bastantes tarefas não vás por shortcuts, capricha em cada uma delas" (2026-10-21).
- **Per-project questions**: "Para cada obra aquelas anotações que te fui dizendo que depende de obra para obra anota e
  faz-me essas perguntas" (2026-10-20) → `perguntas-por-obra.md`, asked at the start of each new project; unanswered →
  the default he gave. Add to it whenever he says "depende da obra", "neste caso", "nesta obra", "nem sempre", "para já".
- He asks our opinion on the company's own choices ("nós achamos que por dentro é mais correto e fica melhor, qual a tua
  opinião já agora?") → pros, cons, the conditions that make it work; "achamos" = a preference, kept as the method.
- He pushes back with evidence when our concern looks disproven ("não estou a perceber o teu ponto … está absolutamente
  correto", with the PDF) → state a concern with the concrete case where it fails, naming both documents and numbers.

**How to ask the user**
- **Research first, ask only company decisions** (2026-12-17, on whether C2503's «Tomada RJ45» are power sockets: «Tomada
  RJ45 são tomadas de rede mas basta pesquisares no browser e descobres») → general technical facts (terms, regulations,
  standards) are looked up in the browser, and what the company's own documents say is read in the local PDFs, before
  asking; ask only what is a DiscoverCasa decision or is not in any document.
- Grep the log and the docs before asking; quote his earlier words and ask only the new part — re-asking irritates him
  ("Sim como já te tinha explicado nos chats anteriores …", "lá está eu expliquei em cima", 2026-10-21); read the whole
  message before taking a numbered answer alone.
- Questions on our own terms get lost (2026-10-19: "não percebi a questão podes-me exemplificar o que queres dizer?",
  "Com entalhes queres dizer o que especificamente ?") → ask with the drawing image and its own label, his words, a plain
  description, one point per question; name the house and the sheet ("A quais lameladas te referes?", 2026-10-21 — the
  re-ask with D2503 sheet 1 was answered at once). Show a photo again when asking about it ("recorda-me da imagem outra
  vez por favor"); a module named only by its size is not enough ("não estou a ver qual é o módulo 2,21").
- He answers by number, attaches evidence (a print, a site photo, a photo marked in blue — "percebeste a lógica?") and
  expects the work to go on ("continua já te respondi as questões") — open points do not block it.
- **How sure he is**: "acho que", "diria que sim", "não sei ao certo", "não me relembro do nome" → tentative; confirm with
  a document before it becomes a rule. He may change his mind inside one message ("Mas pensando bem faz mais sentido …
  3 metros", then "pelo menos 2 metros" two paragraphs later, 2026-10-30) → record both figures, do not pick the later
  silently, ask. He defers whole questions ("esta pergunta depois eu respondo-te quando abordar as questões todas das
  coberturas", 2026-10-30) and promises material ("vou-te fornecer uma imagem") → pending items, nothing modelled before.
  A figure said from memory ("acredita que o máximo de comprimento seja 25 metros") can be corrected a message later
  ("afinal o máximo do painel é 15 metros", 2026-10-30 later) → log both, use the last, never the first; he hands over
  the data sheet itself (a PDF) and the detail drawing (an image) → save both in the repo (`conhecimento/fontes/`,
  `configurador/docs/revisao/`) the moment they arrive.
- **Promises and reminders**: "Posso te responder a isso depois", "isso depois eu digo", "lembra-me mais tarde para te
  confirmar o que leva" → a pending item (`sistema-construtivo.md` Pending, the project's `estado.md` ▶); raise it in the
  next message that fits; do not model the answer before he gives it.
- **"Faz todas as questões que precisares"** (2026-10-29 night, on the roofs: "pareces ter muitas dúvidas de momento faz
  todas as questões que precisares para começarmos a fazer as coberturas sem falhas algumas!!") → when he sees many
  doubts, he wants **every** question in one go, not drip by drip: one numbered questionnaire (codes A1…E8, each with
  its sketch and the current default), no re-asking of what he settled ("estribos.", 2026-10-28). Sent 2026-10-29 night,
  unanswered; he may answer by code. Spec §13 Roofs.

**How he reviews**
- **The screen must look like a real finished house**: "O teto falso dá para ver as linhas, numa obra real isso não se
  vê portanto faz com que seja liso também" (2026-10-30; also "não corresponde à realidade", 2026-10-22) → no
  construction lines, joints or profiles drawn where a real building shows none; he also tests behaviour by using it ("aconteceu-me
  adicionar uma garagem e as paredes interiores algumas desapareceram") → after each new element, check that what was
  already drawn is unchanged.
- **Visually**: Blender / configurator screenshots with the problem circled in red, hand sketches with named views,
  site photos of how it was built; he opens the `.blend` in his own Blender before answering ("dá-me o ficheiro e eu mal
  consiga abrir no meu blender eu respondo-te às questões") → send the file with a guide. He catches what a DiscoverCasa
  house never has (open corners where rain gets in, a bare frame, a gap, members through one another) and missing
  functional details ("nas caleiras nao existem os buracos par agua escoar para os tubos de queda") → check every face
  clad, every water path connected, before showing; each error becomes a lesson in `metodo-construtivo.md`. Repeated
  basic faults annoy him: "Estas a cometer erros que não fazem sentido" (2026-10-28 — roof gaps, downpipes not joined
  to the gutters, chapéus not round the whole roof, caps floating over the panels, a façade finish not on the whole
  house) → before showing a roof: every m² covered, every downpipe joined, every cap / flashing on the panels, one
  façade finish all round, and things he already said ("como eu já te havia dito") checked against the docs.
  Again 2026-10-29: the gutter's outlet holes (asked 2026-10-20, now "estão em falta os buracos para os tubos de queda"),
  the roof colour ("Mais uma vez quero a cor original … e não cinzenta"), "Revê isso mais uma vez", a chapéu not
  covering the whole parapet → before showing: grep his earlier words on the thing, and look at the model from above and
  from the side (a hole in a face seen edge-on is a hole nobody can see). Again 2026-10-29 night: "as caleiras na parte
  mais alta da cobertura oculta continuam lá" (the high-side fault of the same day, still seen — we had only recoloured
  the top flashing), flashings "que têm de ser da cor da cobertura", two roofs "desalinhados" → when he reports a fault,
  look at what he can see on the screen (a flicker between two faces, a shape that reads as a gutter), not only at the
  engine's parts; and after a fix, re-check the same screenshot's view.
- **Company drawings win over descriptions from memory**: "arranjei o documento exato … eu disse-te mal como seriam as
  aguas" (2026-10-16) → for a built house ask first for the company's production drawings.
- **Finished-house photos** win over construction-stage photos and the licensed plan, but a stage photo is not wrong —
  ask what was added later. "nós nesta obra fizemos de forma diferente mas a forma como modelaste … é a forma correta" →
  record both the method and what that house has. Site photos can show modules changed on site ("este módulo sofreu uma
  alteração em obra") → ask before turning a photo detail into a rule.
- He shares documents of other DiscoverCasa houses to teach the method (Casa CL modules 2026-09-30; "3_Vigamento"
  2026-10-15 — "este não é o mesmo projeto mas é para perceberes como operamos") → company standard
  (`sistema-construtivo.md`), files in `fontes/`. **Casa CL = Ribamar's modules as built** (found 2026-11-19: the same
  files sit in the hub's «Ribamar Módulos» folder; to confirm) and the draft's foundation list is "Copiado de Ribamar"
  → a shared document can be a real house's: its project features stay that house's (`Construção Ribamar/docs/estado.md`).
- He audits the knowledge agents ("diz-me se o nosso agente de detalhes … anotou tudo o que era importante e percebeu a
  lógica") → answer with a comparison of what was filed against the source. 2026-10-29, on token cost: "perguntar sobre
  otimização dos nossos tokens, se o guardião,mestre estão a anotar toda a informação ou a filtrar aquilo que apontam"
  → asked in the reply; **his decision on any change: pending**. How they work (the keeper's own account): the log
  keeps his words verbatim, in full; the topic docs get each fact in short form; the keeper sees only what the caller
  passes, so a summarised message reaches it already filtered; the rulebook keeps the current rule + source, not the
  history. Where tokens went: reading `metodo-construtivo.md` (≈ 1 800 lines) and the 700-line log on every run.
  **Decided 2026-10-29** ("Sim, divide o livro do método por temas"): the rulebook is an index + topic files in
  `conhecimento/metodo/` — each run reads the index and only the topic it needs.

**Keepers of the knowledge** (2026-10-15: "Quero que cries um agente que a função dele é guardar pontos chave e toda a
informação de como construir uma casa como nós"): `guardiao-detalhes` logs his words and files each fact in the topic
docs; then `mestre-construtor` folds the method facts into `metodo-construtivo.md` and checks models against it.
**Clean-ups allowed** (2026-10-28): "Se estiveres com informação a mais e começas a confundir informações realiza uma
limpeza aos nossos ficheiros sintetizando tudo e resumindo aquilo que conseguires resumir, para além disto qualquer tipo
de conversa ou informação que consideres inútil podes remover" → condense the docs when they grow confusing (done
2026-10-28: the knowledge base condensed, the log in one file, the rulebook v8.0); his words verbatim and the
decisions stay (the history is in git).

**Practical**
- He works from more than one PC (2026-10-21, a PC whose user folder is "PC"; this one "DiscoverCasa1") → run
  instructions say how to get the code there (a clone of the branch), the folder to run from, and that `localhost` is
  only the PC where the server runs; push first.
- 2026-10-30: "antes de mais fornece-me acesso ao local host e os comandos necessários para dar git pull se necessário" →
  start the reply with the exact commands for his PC (`git pull origin configurador`, `npm install --prefix
  configurador/web`, `npm run dev --prefix configurador/web`, open http://localhost:5173; spec §9) and say that
  `localhost` is only the PC where the server runs — a cloud session cannot expose it to him; push first.
- 2026-10-30 (later still): `npm run dev` failed with "Port 5173 is already in use" (screenshot; he wrote "está-me a
  dar erro e aproveito e já te respondo a isso") — a dev server was already running on his PC (another window or an
  earlier start); `package.json` starts vite with `--strictPort` on purpose, so it never moves to another port. He may
  run it from more than one window → the run instructions say: close the old window (Ctrl+C) or end its node process,
  then start again (spec §9). He answered our numbered points in the same message as the error report.
- Tokens: the 2026-10-09 "stop with enough tokens … to push" was that moment's wish, "not a rule"; leave a restart point
  ("▶ Where we stopped" in the project's `estado.md`).
- 2026-10-29: "A outra sessão estava pesado, vamos recomeçar aqui já que na outra sessão disse que guardou os
  screenshots enviados" → a heavy session is restarted from the repo, and he expects the screenshots he sent to be saved;
  `_trabalho/` is git-ignored, so a new session (another device, the cloud) never sees them — they were lost this time.
  Save review screenshots in the repo (configurator: `configurador/docs/revisao/`, generic designs, no client data; TV:
  `revisao-modelo/` does it already) and say in the log where (our suggestion, 2026-10-29 — to put to him; no reply yet).
- 2026-10-29: the agents `guardiao-detalhes` and `mestre-construtor` run on the Sonnet model (`model: sonnet` in
  `.claude/agents/`, was `inherit`) to spend fewer tokens — "Sim passa" to our "Passo o guardião e o mestre para o
  modelo Sonnet, que gasta muito menos?".
- 2026-10-13: moving to an enterprise Claude account — everything to continue is in the repo (`migracao/LEIA-ME.md`).
- GitHub: `VascoCoelho/DiscoverCasa-Claude-BOB` (private; moved from `VascoDiscovercasa` 2026-09-26, which keeps write
  access). "you can push to VascoCoelho i prefer there since i use more that github account than the other"
  (2026-09-30); this PC's `origin` points there but commits / pushes as `VascoDiscovercasa` (switching not decided).
  Tools run locally (Python + Blender); no cloud services needed. (Partly superseded 2026-10-30, see below and registo.)
- 2026-10-30 — new GitHub + Supabase: "pretendo colocar o BOB(e os pushes todos deste PC) lá dentro". GitHub account
  `DinisDiscover` (logged into `gh` on this PC, now gh's active account). Repo `Discovercasa/design` — **PUBLIC**, org
  `Discovercasa`; DinisDiscover has push, not admin/maintain (outside collaborator, not an org member; cannot see the private BOB repo; checked 2026-11-05). BOB lives in its folder `BOB/`, published with a fresh history
  WITHOUT `*.dwfx` / `*.pdf` (client drawings stay on this PC only); the old history stays private at
  `VascoCoelho/DiscoverCasa-Claude-BOB` (still the git `origin`; consider archiving). Site `design.discovercasa.pt` =
  Cloudflare Pages publishing only `public/` on push to `main`, behind the Hub login; the Design repo has its own
  `CLAUDE.md` rules (Supabase publishable key only, RLS, do not touch the Hub login). Only visible part: the configurator
  build at `public/configurador/` → https://design.discovercasa.pt/configurador/ (verified live 2026-10-30; behind the Design/Hub login since 2026-10-30, "Para já atrás do login" — gate public/js/porta.js; configurator shown as "Build Your House" at /build-your-house/ (2026-10-30); home page = panel of 5 tool cards + Sugestões (table sugestoes) with status (2026-10-30); Sugestões: delete, comments, Checklist coloured by status (2026-11-03; migration 0003 applied; page pushed 2026-11-05 (053ebe0), live); document generator at /gerador/ (drop a DWFx or vector PDF → documents, in the browser; ferramentas/documentos/de_desenhos.py + dwfx/leitor_pdf.py; checks (modelo/verificar.py) + 3D view of the timber; DWG not yet); worker
  paths follow Vite `BASE_URL`). ~~Publish with `python ferramentas/publicar_design.py` (clone in `_trabalho/design`;
  `--sem-push` = dry run), run from branch `configurador`~~ (superseded 2026-11-05, see registo: the script was removed
  from Design; new flow: work in Design and run `python BOB/ferramentas/construir_site.py [--so configurador|gerador]`,
  then commit and push; see the 2026-11-05 "Sim, prepara" note below). (A/B below superseded 2026-11-05, see the DECISION after them
  and registo.) 2026-11-05 — pending the user's choice, how cloud sessions
  (claude.ai/code, phone) can push to `Discovercasa/design`: a cloud session uses ONE GitHub connection per claude.ai
  account; `/web-setup` (in a `claude` terminal) sends the local gh token and replaces the browser connection.
  (A) VascoCoelho invites DinisDiscover on the private BOB repo, then `/login` + `/web-setup` on this PC; sessions with
  both repos attached push to both. (B) a Discovercasa org owner gives the GitHub account connected to Claude write
  access on `Discovercasa/design` (maybe approve the Claude GitHub App on the org). On this PC pushing already works
  (gh as DinisDiscover). Supabase: connector (MCP) connected to project "Design", ref
  `uuofvywhouhffmfqojoc`, eu-west-1, Postgres 17.
- 2026-11-05 — **DECISION (user): `Discovercasa/design` is now the repo where changes to ALL applications in development
  are made** (configurator / Build Your House, document generator, budgeting, client platform, builder); the private BOB
  (`VascoCoelho/DiscoverCasa-Claude-BOB`) is no longer their working repo. Goal: cloud sessions (claude.ai/code) on the
  user's Claude account can push to Design. Route (supersedes A/B above): in a `claude` terminal on this PC (gh active =
  DinisDiscover) `/login` if asked, then `/web-setup` (replaces the GitHub connection; any repo the gh token reaches; no
  Claude GitHub App needed), then start cloud sessions on `Discovercasa/design`. If `/web-setup` is missing
  (Team/Enterprise) an Owner enables "Quick setup" (Organization settings > Claude Code). Alternative: reconnect in the
  browser as DinisDiscover (likely needs the Claude GitHub App approved on the org). Cloud sessions can no longer open
  the private BOB repo (accepted). **Pending: user runs `/web-setup`** (not confirmed) — **RESOLVED 2026-11-05, see registo: `/web-setup` and Quick setup are NOT needed.** The cloud push to `Discovercasa/design` worked with the GitHub connection the Claude account already has (test: branch `teste-push` exists on Design, pushed from a cloud session, environment "Discovercasa Nest"). The plan is Claude Team with Quick setup off (`/web-setup` = "Unknown command"); what decides the push is the GitHub account connected to the Claude account, not the Claude login. Next time: in claude.ai/code pick the repo with the "Repositório" button → `Discovercasa/design`. Pending: delete test branch `teste-push`. Open points flagged 2026-11-05 (status after the user's go-ahead "Sim, prepara", same day):
  (1) `ferramentas/publicar_design.py` would erase work done in Design: DONE, removed from Design (blocked in the private BOB);
  (2) client drawings (`*.dwfx` / `*.pdf`) never go to Design (public): DONE via `.gitignore` (`BOB/.gitignore` ignores
  `*.dwfx`, `*.pdf`; root ignores `_trabalho/`, `*.dwfx`, `.claude/settings.local.json`); work needing drawings stays on
  this PC; (3) build step inside Design: DONE, `BOB/ferramentas/construir_site.py` (see below); (4) skills and agents in
  `BOB/.claude/`: skills OK (found as directory-scoped skills under `BOB/`), agents NOT VERIFIED from Design's root
  (fallback written in root `CLAUDE.md`); (5) reconcile `BOB/CLAUDE.md` with Design's `CLAUDE.md`: DONE (root section
  "Aplicações e BOB"; BOB/CLAUDE.md, `sessao-implementacao.md` §1/§5/git line and `configurador/CLAUDE.md` updated);
  (6) this PC works in a Design clone: PENDING (being done 2026-11-05).
- 2026-11-05 — user "Sim, prepara" (to "Preparo o Design para ser o repositório de trabalho?"). Done: final sync of the
  private BOB (a095e7b) into Design with the old script (Design commit "BOB: sync from a095e7b"; it also dropped the stale
  debug pages `public/build-your-house/motor/_cobertura.html` and `_telhados.html`). New `BOB/ferramentas/construir_site.py`
  builds in place `public/build-your-house/` (Vite build of `BOB/configurador/web` + Design login gate) and
  `public/gerador/` (page, engine files, three.js): `python BOB/ferramentas/construir_site.py [--so configurador|gerador]`,
  then commit and push (tested: same output as the old script apart from line endings). Root `.claude/launch.json` added
  (`npm run dev --prefix BOB/configurador/web`, port 5173). The old private BOB is kept as history only. Still pending:
  user runs `/web-setup` (cloud sessions push as DinisDiscover); this PC moves to a Design clone. (`/web-setup` item
  RESOLVED 2026-11-05: not needed, see the note above and registo.)
- 2026-11-05 — how pushes work now (answer to the user): local sessions opened in the folder "Discovercasa Design" push
  as DinisDiscover (git configured so); cloud sessions started on `Discovercasa/design` push too. Pushing to `main`
  publishes the site at once (Cloudflare Pages): use a branch for work in progress, `main` when the user wants it live.
  After app changes run `BOB/ferramentas/construir_site.py`; not yet verified that the cloud environment has Node/npm for
  it. The old "BOB Claude" folder still pushes to the private BOB (history only).
- 2026-10-30 — **the repo is public: never write NIF, addresses, phones, engineer IDs or personal names in it.** Personal
  data were removed from the records that day (company NIF, engineer OET ID, site addresses, licensing process number,
  architects' / client's names, a personal email) — "Tudo o que seja esse tipo de informações podes eliminar dos nossos
  registos visto que são fúteis para nós".
- 2026-11-08 — **Tool: ODA File Converter 27.10** (free, signed by Open Design Alliance), installed at the user's request
  ("Instala o conversor ODA", answering how to get the survey DXF): extracted with `msiexec /a` (no system install, no
  admin) to `%LOCALAPPDATA%\Programs\ODAFileConverter` on the company PC. Command:
  `ODAFileConverter.exe <DWG folder> <DXF folder> ACAD2018 DXF 0 1 "*.DWG"`. Converted DXF stay next to the DWG in
  `desenhos/`; `*.dxf` is in `.gitignore` (client drawings). DWG TrueView was not needed.
- 2026-11-09 — test material (AR models) can be open to everyone with Design hub access (user; same as the private
  'documentos' storage). The one-time key only protected the temporary upload function, not who can view.
- 2026-11-08 — The user may supply more documents on Sobral and Torres Vedras ("em principio eu consigo te arranjar mais
  documentos sobre ambas as obras"): pending, Claude says which are most useful (see the two projects' `estado.md`).

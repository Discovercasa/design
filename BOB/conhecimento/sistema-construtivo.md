# DiscoverCasa build system (sistema construtivo)

How DiscoverCasa builds a house, layer by layer — **the company standard**. Sources: the user (from 2026-09-24) and the
company draft "Execução Técnica OBRA" (`fontes/execucao-tecnica-obra_2026-09-24.md`, still being developed — merge new
versions here). Tool numbers live in `ferramentas/modelo/sistema_construtivo.json` (keep in sync); the current rules,
rule by rule, in `metodo-construtivo.md`; the user's words in `registo-conversas.md`.
- **Always the DiscoverCasa method** (user 2026-10-09 for Sobral, 2026-10-15): "o que o arquiteto muitas vezes escreve
  não significa que tenha de ser seguido restritamente, nós usamos o nosso método construtivo sempre portanto segue o
  nosso". The drawings fix the geometry (plans, levels, openings, heights); this standard fixes how it is built; the
  licensed specialty projects (thermal, acoustic, stability) must follow these build-ups (Sobral `revisao-tecnica.md`
  #26, Torres Vedras `revisao-tecnica.md` #1).
- Status words: **confirmed** = the user said it · **draft** = company document · **ours** = our reading / assumption ·
  **OPEN** = to ask. **TV** = Torres Vedras as built (one house): the company standard only where the user said so.
  Open items and promises: "Pending" at the end.

## 1. Sequence on site
1. Concrete foundation (§8). Modules (wall panels) fixed to the base with M10 bolts, 2–3 per module.
2. Timber structure: prefabricated wall modules + site timber (§2).
3. Outside of the exterior walls: OSB 9 → Traspir 95 membrane → finish chosen by the client (§3).
4. Inside: mineral wool between the studs → OSB 15 → finish (§4).
5. Floors, ceilings and roof covering (§5–§6).

## 2. Structure — the DiscoverCasa skeleton
- Timber: **casquinha branca** = *Picea abies* (Norway spruce / European whitewood); casquinha vermelha = *Pinus
  sylvestris* (pinho nórdico). Screws Turbosharp 6×70, 6×140, 6×160 (torx).
- **Sections** (confirmed 2026-09-24, 09-30, 10-09): **exterior walls 110×35**; **interior walls 75×35** (draft 80×35 —
  which: OPEN); **110×75 at the house corners and at every opening (vão)** — at a corner two 110×75 side by side, one
  per wall; **220×75 "22×7,5"** (not 22,5×7,5 — "they are 22x7,5", 2026-10-09) for the ceiling beams, the floor joists
  and the verga of wide openings. Draft purchase mix: 110×35 40 %, 110×75 40 %, 80×35 20 %.
- **Verga 22×7,5 over wide openings** (confirmed): "a partir de 2,8 m-3m mais o menos entre esses valores" (2026-10-13);
  "lembra-te mais de 3 metros usamos 22x7,5" (2026-10-22); draft "> 3 m". Narrower openings: the 110×75 header. Model:
  2,8 (JSON `verga_grande.vao_min`). Exact threshold (2,8 / 3,0 / over 3,0; rough opening or frame): OPEN.
  **Position (user 2026-11-06, "Sim, baixa a verga")**: the verga sits on the opening head (underside = min(head, top
  plate underside − 0,22)); posts stop under it, short studs above it up to the top plate. Jamb pieces 110×75 over the
  verga's ends up to the top plate / module top: CONFIRMED (user 2026-11-07, "Sim, confirmo"; earlier our derived choice).
  TV exception: the 3,00 garage door has an 11×7,5 lintel in a 3,50 full-height module — "exatamente neste caso o nosso
  engenheiro confirmou que poderia ser a de 11x7,5 mas por norma é 22x7,5" (2026-10-19) → engineer-approved for TV
  only (TV `revisao-tecnica.md` #17).
- **Module ends** (confirmed 2026-10-09, "leave them as they are now and those are the rules"): at a mid-wall joint
  each module keeps its own 35 end stud (two 35 studs side by side, Casa CL M005); 110×75 only at the house corners and
  at openings (incl. a module end beside a doorway). (Was "11x7,5m nos vãos e fins de módulos", 2026-09-24.)
- **Module framing** (Casa CL module sheets, `fontes/estrutura-exemplo-casa-cl/`; colours inferred, no legend: red
  110×75, orange 220×75, white 110×35 / 75×35):
  - studs 35 wide, **40 cm clear** (≈ 0,435 centre to centre), laid out from one end; the last bay takes the rest;
  - **single bottom and top plates**; no noggings except the **escadas** where another wall meets (§2b item 5);
  - openings: 110×75 jambs full height both sides, 110×75 header, 110×75 sill under windows; **doors have no bottom
    plate**; wide openings: two 110×75 posts under a 220×75 lintel at the module top (Casa CL M007 4,52, M010 3,06,
    M011 4,14, also M014 2,92 and M132 2,96 — lintel at 2,12 with short studs above);
  - **short pieces 7,5×3,5 at openings — vertical only** (confirmed 2026-10-15, photo
    `fontes/fotos-teto-cobertura/1b_pecas_7,5x3,5_nos_vaos_azul.webp`): above the opening up to the top plate and below
    a window down to the bottom plate, "para dar estabilidade ao vão"; "por nroma só tem as 7,5x3,5 verticais"; "os
    nossos módulos base não possuem esse vigamento de 7,5x3,5 na horizontal nos vão mas sim vigamento vertical". The
    horizontal pieces in photo 1 were a site change: "este módulo sofreu uma alteração em obra e foi necessário
    acrescentar as vigas horizontais". Spacing = the stud spacing (model). Their section in the 110 exterior walls (model
    110×35) and against which face: OPEN (asked 2026-10-15);
  - in 75 interior walls the 110×75 is turned (75 = wall depth, 110 along the wall);
  - Casa CL heights: ground floor modules 2,97 exterior / 2,80 interior; upper floor 3,52 exterior (rising above the
    ceiling — ours) / 2,68 interior; interior doors 2,10 high.
- **Interior doors** (confirmed 2026-10-09): "usually we use 2mx0,8m doors and we leabe 3cm on top and 3,5 cm on each
  side of the door for the door to go in easily" → door 2,00 × 0,80, rough opening **0,87 × 2,03** above the finished
  floor (JSON `porta_interior`); the same at TV (D2503). Exterior doors and windows: §3b. Interior walls take doors
  only, no windows — "Só portas por norma ninguém usa janelas nas paredes interiores" (2026-10-29).
  Drawn in the configurator since 2026-10-29 (ours, to confirm — he saw "um gap dos lados e na parte de cima … apenas um
  retângulo"): the 3 / 3,5 cm clearance is taken by the door frame (jambs 3,5 cm, head 3 cm) with architraves 7 cm on
  both faces, the 80 × 200 leaf and a lever handle each side — no visible gap; frame product / depth not said.

### Module size — length
- **DiscoverCasa sets it** ("Nós definimos o tamanho maximo de cada módulo", 2026-10-15). **Factory modules normally
  ≤ 3 m** — "o tamanho que normalmente fazemos em fábrica não ultrpassa os 3 metros mas dependendo da casa vê o que se
  enquadra melhor" (2026-10-19); "os módulos exteriores podem ir até 3 m" (2026-10-20 night — a maximum, not a target;
  interior not asked, TV ≤ 2,72). "já fizemos módulos de 5 metros por exemplo" (2026-10-15 — an exception, ours).
- **Bigger modules are built on site**: "esses módulos maiores são montados em obra" (2026-10-19; D2503 "* Painel a
  executar em obra"), at the length the wall / opening needs.
- **How a wall is split** (confirmed 2026-10-20 night: "consigas dividir a casa nesse diferentes módulos que falas
  dependendo dos vãos que o cliente escolher e paredes interiores"; "os módulos também vão ajustando consoante os vãos"):
  by its openings and interior walls, ours to work out → the **module divider** `ferramentas/modelo/divisor_modulos.py`
  (built 2026-10-20 night — "Avança com a fase 1: o divisor de módulos, testado contra o D2503 de Torres Vedras."):
  plain modules in whole bays (exterior 5 = 2,21; interior 4 / 6), every opening inside one module, no joint where
  another wall meets, factory ≤ 3,0, longer only round an opening that needs it (site-built). Answers 2026-10-20 night:
  - where a wall's remainder goes — "Vai com a opção que achares melhor, força nisso confiança" → **ours** (the cheapest
    split by the JSON `estrutura.divisor` costs);
  - two openings closer than a pier — "por defeito podes assumir que sim quando esta situação acontece desde que sejam
    duas janelas como neste caso" → **moved apart, half each, to a 0,32 pier, when both are windows** (TV P18, D2503
    M13; ⚠ changes the approved façade — telas finais, TV `revisao-tecnica.md` #24). With a door: OPEN (the divider
    keeps them in one module);
  - a site-built module — "depende da situação mas neste caso sim usa o tamanho que o vão precisa" → **as short as the
    opening needs** by default (TV garage 3,39, not D2503's 3,82); which situations want it longer: OPEN.
  Checked on TV: the rules hold, 19 of 50 modules identical, every difference = where a remainder goes (TV
  `docs/modulos-D2503.md`, `divisor-vs-D2503.svg`). The configurator's 3 m walls are the client's blocks, not modules.
- **Gerador rules from 2026-12-14** (user, Vila Real ARQ.8, "MÓDULOS – CORREÇÕES A FAZER"; confirmed, implemented in the
  Gerador de documentos; **supersedes the ≤ 3 m / preferred-length figures above for the documents the Gerador makes** —
  superseded 2026-12-14, see registo-conversas-2026-4.md; JSON `estrutura.divisor` still to be aligned):
  1. **No module, exterior or interior, longer than 2,55 m.** Exception: an opening + its jambs that does not fit in 2,55
     (Vila Real: 2,5 m openings in P02.1 and P04.2, a 2,7 m window in P07.4) is **built on site**, drawn as a **YELLOW
     module** (only to show how it is built), marked «construído em obra» in the dimensions table (Obs. column) and in the
     legend. Divider: max 2,55, site-built stretch kept to the opening + jambs.
  2. **OSB 2500×1250 laid horizontally in courses**, exterior 9 mm and interior 15 mm alike; the board grid counts over the
     **whole wall**, not per module; courses **alternate the starting end** (1st from one wall end, 2nd from the other…);
     each course starts as tight to the wall end as possible; **a stud centred on every vertical board joint** (every
     2,50 m, joints of both course directions counted); the **cut course (remaining height) is on TOP**; the board grid is
     drawn in the elevations.
  3. **Plates over the whole module length**: bottom and top **11×3,5 exterior, 7,5×3,5 interior**; the module height
     (2,853 exterior / 2,543 interior) **includes both plates**; **studs = height − 0,035 − 0,035**; cut list and
     listagem updated. The bottom plate now also runs across door openings (see open question). Under the bottom plate an
     **informative black, diagonally hatched piece** (for heights / dimensions): **not in the cut list**; a separate table
     (total linear metres only, same section as the bottom plate) in the Módulos document and an informative annex line in
     the Listagem de material.
  4. **Stud spacing**: mandatory studs at the module ends, at the OSB joints and at the opening jambs; between mandatory
     studs the intermediates are **equally spaced with a clear gap (face to face) of 0,40–0,50 m**; a clear-gap dimension
     chain on every elevation. (Replaces "studs at 40 cm clear from one end, last bay taking the rest" for the Gerador.)
  5. **All 11×7,5 pieces (corners, jambs, lintels, sills) have the same orientation: the 7,5 face visible in elevation**
     (P07.4's left jamb was turned, 11 face visible — fixed).
  6. **Pre-sheet checks** (printed by the generator and as the table «VERIFICAÇÃO ANTES DE GERAR AS FOLHAS» in the Módulos
     document): (a) non-yellow modules > 2,55; (b) OSB joints without a stud; (c) clear gaps outside 0,40–0,50, forced cases
     marked; (d) 11×7,5 pieces not showing the 7,5 face. Vila Real ARQ.8: a = 0, b = 0, d = 0, c = 131, all forced by
     mandatory pieces (110 under 0,40, e.g. between an end stud and a jamb; 21 over 0,50 where no stud count fits).
  (i) ANSWERED 2026-12-15 (user): "essa viga em baixo é uma viga onde os módulos assentam e passa por baixo das portas
  também" → the bottom plate is the beam the modules sit on and it **runs across door openings (not cut)**; this
  supersedes the Casa CL rule "doors without bottom plate" for the Gerador (see registo-conversas-2026-4.md 2026-12-15).
  (ii) OPEN: interior walls are 7,5 thick, so their 11×7,5 pieces show the 11 face; turning them to show 7,5 would
  protrude 3,5 cm — the user (2026-12-15) asked for a demonstration ("explica-me melhor ... demonstra-me"); one was given
  (plan section: exterior 11 wall → piece shows 7,5 in elevation; interior 7,5 wall → piece 7,5 across, 11 along, shows 11;
  turned → protrudes 3,5 cm). Still awaiting his decision.
  **Plan-reading / module-overlap fixes 2026-12-15** (user circled 3 conflicts in the ARQ.8 module plan): (a) a room wall
  continuing an outside wall's line from its corner ran 26 cm into the corner module (P16/P02) → interior wall ends now stop
  against the exterior modules they reach; (b) a room wall continuing an outside wall's line stood half off the corner
  module (P13, P02/P03 corner) → aligned with the exterior frame's inner face, standing on the corner module's end;
  (c) two room walls on one line read 3 cm apart (P17/P18), each running through the wall that met them (P10) → collinear
  room walls end to end are now one straight wall; (d) a module never runs past its wall's end (a door 0,7 cm from the
  end moved instead). New pre-sheet check **e) módulos sobrepostos em planta** (must be empty): Vila Real ARQ.8, Torres
  Vedras and Sobral all give 0.
  **Roof from the drawing (2026-12-15, user: number of slopes and their direction ALWAYS from the roof plan; filling a
  courtyard / creating walls not in the plan is "impensável")**: `ferramentas/documentos/cobertura_desenho.py` reads the
  roof plan (slope marks "N%" + filled isosceles arrow head, falling base→apex; floor outline laid over the sheet's thickest
  lines at any turn/scale; ridge between marks falling away from it; % from the drawing). The house is turned so the slopes
  fall along the builder's Y; each strip piece falls away from the ridge (a piece short of it rises to its own high wall);
  courtyards stay open with their own gutter. No readable roof plan (Torres Vedras) → warning "confirmar" + the method.
  Vila Real ARQ.8: two slopes, 8 %, ridge on P07/P08; lameladas (14,10 m along the slope > 8 m), 639 pieces, 17 ring-beam
  clashes (accepted), lists a=b=d=e=0, c=118 (forced), 30 interior 11x7,5 pieces show the 11 face (open). Ridge madre pair
  at 0,115 between axes (not 0,10) when the ridge stands on prumos, each madre with its own 11-deep prumo.
  **Lamelada maximum length 13,5 m (user 2026-12-15, "As lameladas o comprimento máximo é de 13,5 metros portanto não vamos
  conseguir manter inteiras")**: glulam beams are made at most 13,5 m long; longer spans are split. JSON
  `estrutura.lameladas.comprimento_max` 13.5. Vila Real ARQ.8: 13,88 m → split over the interior wall under the ridge
  (P17 line, y = 5,87) into 5,75 + 8,12 m, butt-jointed over the wall's axis (each piece bears half the wall top)
  (superseded 2026-12-15, see registo). **Joint decided 2026-12-15 (user: "sobrepostas lado a lado as lameladas")**: the two
  pieces lap SIDE BY SIDE over the wall and are bolted. Generator: each piece runs 0,15 past the wall axis (lap 0,30
  centred on the wall — OURS, to confirm), the far piece one lamelada width (0,10) over; JSON
  `estrutura.lameladas.sobreposicao_junta` 0.30; Vila Real pieces 5,91 + 8,27 m (left zone; the right one since 2026-12-15 7,37 + 6,81, below). Open: lap length, bolts (number, diameter).
  **Where to split a zone over 13,5 m (changed 2026-12-15, ours)**: the configurator no longer takes "the wall nearest the
  ridge" (ours, "to confirm"); over all long zones together it picks the interior walls that buy the least lamelada from
  the 8 / 13,5 bars, then, on a tie, the one nearest the ridge. Vila Real: both zones on the ridge's wall (y 5,87) bought
  143 m in 11 bars (22,7 m waste); now the left zone (x 3,73–5,08) stays on y 5,87 (5,90 + 8,27; y 2,17 ties, the ridge
  wins) and the right zone goes on y 7,33 (7,37 + 6,81; its strip x 7,66–8,32, which that wall does not span, stays on
  y 5,87): 129,5 m in 10 bars, 9,2 m waste (one 13,5 m bar less, −13,5 m of 200×100). Code: `para_construtor.
  partir_lameladas`, cutting plan `ferramentas/modelo/corte.py`.
  The courtyard strip stays whole (12,38 m).
  **Fifth round fixes (2026-12-15)**: (1) an exterior wall's stretch running past the outline into the house becomes an
  interior wall (the 0,6 m beside the Vila Real bedroom had been lost; `de_desenhos.planta_para_casa`, `_fora_do_contorno`);
  (2) new checks per generation (`gerar.py` `verificacao_modulos`, ATENÇÃO notes on the page): f) drawing walls with no
  module (> 0,20 m), g) modules on no drawing wall (> 0,30 m); lists a, b, d, e, f, g all shown on the web page; Vila Real
  e=f=g=0 — on Torres Vedras f) at once found a room wall moved 14 cm off its drawn line (pulled into the façade step's
  band though drawn beyond its outer face; fixed, `alinhar_continuacoes`); (3) module joint on the OSB board joint: the board grid is counted over the whole wall (user 2026-12-14) and every
  board joint needs a stud, so a joint between two plain modules is moved onto a board joint when that takes a stud off
  (P02: 0,67 / 2,21 → 0,60 / 2,275: 9 → 8 vertical pieces; lengthening P02.2 alone to 2,55 / 0,33 saves nothing). Vila Real
  P02, P09, P11, P23 one stud less each (437 → 433 module members).
- **Transport is not a design constraint** (confirmed 2026-10-21): "A questão do transporte não precisas de te
  preocupar, podemos sempre arranjar uma empresa especializada para transportar os módulos ou fazer os módulos em obra"
  → no limit on module height or the 2,55 road width in our designs. ⚠ A special load or site-built modules cost more —
  the price should carry them per house (ours; OPEN with the price list).
- Wish: a settings panel for "comprimentos dos módulos e a sua composição" ("Futuramente"; `discovercasa.md` Product
  vision 1).

### Module size — height and the clear height (pé direito)
- The modules follow the house ("os modulos vão de encontro ao tamanho da casa", 2026-10-15).
- **No fixed clear height — the client chooses** (confirmed 2026-10-21): "A altura não temos fixa o cliente pode
  escolher a vontade o que preferir"; "O cliente pode escolher qualquer valor mas podemos deixar sugestões por exemplo
  essas 3 sugestões que falaste que por norma são o habitual" → any value; suggestions **2,40 / 2,50 / 2,60**. In the
  configurator chosen with the total area: "quando o cliente escolhe a área total da casa deve também escolher o pé
  direito que deseja e assim já ajustamos a estrutura para isso". Our default 2,50 (= TV as built; TV architecture 2,60).
  Precedents: Casa CL modules 2,97 / 2,80, Sobral 2,58 / 2,40 (upper 2,40 kept, 2026-10-09).
- **The house may end taller than the architecture**: "sim isso é natural e também não tem qualquer tipo de problema"
  (2026-10-15); "eu sei que isto altera a altura total da casa mas não tem mal é o suposto nestas coberturas escondidas"
  (2026-10-16). ⚠ The licensed cércea / PDM (TV `revisao-tecnica.md` #7).
- **Module heights**: hidden roof — exterior = clear + ≈ 1,0 (TV 2,50 → 3,50, two slopes), more on a one-água roof (the
  rise grows with the whole run: his U 18,95 × 12,65 → parapet 3,82, 2026-10-28 — engine's arithmetic, §6), interior =
  ceiling-beam underside − 0,11 (TV 2,543; rule below); exposed roof — module ≈ clear − 0,05 under afinação 35 + amarração 75 (TV v1–v3 2,60 → 2,552;
  the builder's rule — ours).
- **Estore head at a 2,40 pé direito** (confirmed 2026-10-22): "Apenas precisamos de 20 cm portanto seria 2,40 de pé
  direito" → the estore box takes **0,20**; the **2,20 janela de correr** to the floor (rough 2,40) fits a 2,40 clear.
  (Doors take no estore — 2026-10-27, §3b; a 2,20 door's rough top is 2,225.) **When the head over the highest opening
  does not fit under the module top on an exposed roof — "opção a" (2026-10-28): the exterior modules are made taller**
  (confirmed); the false ceiling stays at the pé direito on a longer suspension (ours). **Same rule from a plan since
  2026-11-07** (user: "altera isso e faz com que os módulos subam"; `casa_planta`, commit a760ce8: before, the engine
  lowered the head to fit under the structure; under a hidden roof the head is no longer capped, the lintel sits on the
  opening up to the module top — our extension). Still capping: the engineer-drawing path (Sobral) and interior walls. At 2,40 (ours, arithmetic): the
  1,20 window with estore ≈ + 0,089, a garage door ≥ 2,75 wide ≈ + 0,134, the 4-leaf window ≈ + 0,31; the beams sit
  level on the ring, so the whole house rises; the ceiling drop grows up to ≈ 0,34 → check the réguas' length. OPEN: a
  2,5 cm clearance over the box (2,425 vs 2,40).
- ⚠ Limits (ours, general practice; the client's range was not given): (1) RGEU art. 65.º — pé-direito livre ≥ 2,40 in
  dwellings, ≥ 2,20 in vestíbulos, corredores, instalações sanitárias, despensas, arrecadações (check the current text);
  the configurator's 3,00 cap is ours. (2) Studs: exterior 110×35 = module − 0,07 (TV 3,43); at 3,00 clear ≈ 3,93 →
  stock length and buckling / wind at 0,435 → engineer per house. (3) Tremolo boards are 4,0 m (JSON
  `exterior.opcoes.A.forro`) → past ≈ 2,9–3,0 clear on a TV-like roof a horizontal joint with a drip / flashing.
  (4) Boards: OSB 2500×1250, Pladur 1200×2600 (assumed); above 2,60 longer Pladur (check the supplier) or a joint backed
  by the OSB 15 — waste, not a hard limit. (5) House height = clear + ≈ 1,0 on a hidden roof → cércea / PDM. (6) The
  price grows with the clear height. The ceiling drop (suspension 0,1185 below the ring, §5) does not depend on it.

### Hidden roof — the walls (confirmed for every hidden roof, 2026-10-21)
As built at TV (DiscoverCasa roof drawing D2503, 2026-10-16, `Construção Torres Vedras/docs/cobertura-D2503.md`) and
confirmed for every hidden roof, also over 22×7,5 beams: "sim exatamente os módulos vao inteiros ate ao topo da
platibanda" (2026-10-21).
- (1) The modules' outer face is the foundation line ("Dimensão da fundação e módulos" — the foundation is cast to the
  modules); the cladding lies outside it ("linha de pronto" ≈ 9 cm out) — TV reading.
- (2) Exterior modules run **in one piece from the base to the parapet top** (TV 3,50; roof sections Z 3,4915): no
  separate parapet module, no afinação exterior.
- (3) The **amarração 11×7,5 is a ring on the inner face** of the modules (TV Z 2,543–2,653), not on top.
- **(4b) The ceiling beams never cross the exterior modules** (confirmed 2026-10-21): "essas vigas ficam por dentro e
  encostadas as da estrutura não atravessam ou fazem com que as da estrutura sejas separadas em dois pedaços, não é
  realista"; "isso não acontece quanto muito é feito o entalhe nas vigas de 22x7,5 de forma a ficarem do comprimento
  perfeito para encaixar de um lado e do outro sem atravessar a estrutura do módulo" → lameladas and 22×7,5 alike end
  **inside, against the modules' inner face, on the ring**; the module studs are never cut; at most **the beam** is
  notched to the exact length. (Was, 2026-10-19: "sim há um entalhe feito e a viga fica por dentro" / "O entalhe é feito
  em obra", read then as a notch in the module.) Form and place of the notch, and whether lameladas get it: OPEN, low
  priority. **Beams cut to fit each house**: "Sim normalmente cortamos para "encaixar" no tipo de obra que temos, há
  casas com mais comprimento outras com menos" (2026-10-21) — D2503's 8,50 / 11,00 are the outer depths (nominal), the
  pieces the inside length (8,28 / 10,78), cut from stock (on site — ours).
- ⚠ Each beam end bears on the 75 mm ring only: the ring works as a ledger, its screws into the studs carry the whole
  reaction → engineer per house (TV `revisao-tecnica.md` #6); a notch on the underside of a beam end weakens it in shear
  (`construcao-madeira.md` §1); the cladding past the foundation edge needs the cavity bottom meshed and the Tremolo foot
  clear of the ground (TV #16).

### Exposed roof — top of the walls; interior modules
- Draft: on top of the (upper) modules **afinação exterior 110×35 + amarração 110×75** on the exterior walls (= 110) and
  **afinação interior 110×75 upright** on the interior walls (= 110), so the ceiling beams sit level on both. The
  exterior part is for exposed roofs only.
- **Interior module height — the rule** (confirmed 2026-10-19, 18:12): "Nós fazemos os módulos de forma a ficarem à
  medida certa das vigas amarração" → interior module = ceiling-beam underside − 0,11, **no packing** (TV 2,653 − 0,11 =
  **2,543**, studs 2,473). ⚠ D2503 Módulos draws **2,53** (studs 2,46, cut list 109 × 2,46) — 13 mm less: OPEN (TV
  `revisao-tecnica.md` #6). TV model v6.1 follows the rule and names the piece "Viga de amarração interior".
- **The base is checked with a laser** (confirmed 2026-10-20): "nós usamos um laser para verificar isso, exatamente como
  sugeriste" (hard shims where needed, each beam fixed to the interior piece — covered by "exatamente", ours).
- **Ceiling beams bear on the interior walls they cross** (confirmed 2026-10-19): "Por norma as vigas de apoio ao teto
  apoiam-se nas paredes dos módulos interiores também".
- Engineers' drawings may give other sections (Sobral 160×80 / 100×80); Sobral is modelled with the DiscoverCasa
  skeleton since 2026-09-30 — the engineer must re-check it.

### Site timber ("madeira obra"; pieces as long as possible)
| Piece | Section | Where |
|---|---|---|
| Vigas de amarração (tie beams) | 110×75 | on the exterior walls all round (hidden roof: a ring on the inner face, above); 3_Vigamento: on both floors, the ground-floor ones under the upper floor joists (ours, OPEN — §2a) |
| Vigas de afinação interior | 110×75 upright | on the interior modules, which are made so it meets the ceiling beams exactly |
| Vigas de afinação exterior | 110×35 | on the exterior modules — exposed roofs only (not in 3_Vigamento) |
| Vigas de apoio ao teto | 22×7,5 at ≈ 1 m (3_Vigamento 0,989) | down the slope (§6 item 2); **free span up to 8 m — the company limit** (2026-10-15); bear on interior walls too; hidden roof: on the ring, inside, against the modules (4b); the false ceiling hangs below (§5) |
| Ceiling beams past 8 m (TV D2503) | glulam 200×100 "lameladas 20x10" at 0,915 (19 bays over 17,39 between the end walls' axes) | TV main block 8,50 / wing 11,00, cut from stock bars (the supplier's bars are only 8 and 13,5 m — user 2026-12-15, CONFIRMED by «a) só há 8 e 13,5 m»; the D2503 drawing cuts the 11 m from a 12 m bar: a past project's bar, not pursued); ceiling ≈ 0,15 under them; rev. C 2025-07-29 "Cobertura - Vigas de 16x8 para 20x10"; glulam because > 8 m (ours) |
| Exposed ceiling beams (à vista) | glulam 200×100 at 1,02 | 3_Vigamento single-storey part (§2a) |
| Floor joists | 22×7,5 at ≈ 0,61 (0,614); 0,50 over ≈ 4,8 m free; 0,466 beside the stair | §2a, §5 |
| Vigas de apoio à cobertura (madres, purlins) | 110×75 | exposed roofs ≤ 1,2 m apart (3_Vigamento 0,89); hidden roof (TV): **standing on edge**, ≈ 1,26 apart from each gutter, ridge pair ("madres de cumeeira") 0,10 apart, pieces ≤ 3,66 (4 bays) jointed on a lamelada that runs under that madre line, no piece under 1,0 m (on two prumos at least; ours 2026-12-15, JSON `madres.peca_min`) |
| Ridge madres over the TV wing | 22×7,5 | "então é como estão no desenho com 22x7,5" (2026-10-16, night); when the company uses them: promise (7); the builder's trigger "lamelada > 9 m" is ours (JSON `estrutura.madres.cumeeira_vao_longo.lamelada_min` 9,0) |
| Porch beam and pillars (3_Vigamento) | glulam 200×100 | beam 6,00 m; "Pilares 20x10 lameladas", 2,52 high |
| Verga of wide openings | 22×7,5 | from ≈ 2,8–3 m (above) |
| Caleira oculta (hidden gutter) | 2 × 110×75 (one upright, one flat) + OSB 22, 30 cm wide + 10 cm on the roof side (draft) | §6 Hidden roof |

### 2a. Base framing sheet "3_Vigamento" (user 2026-10-15)
`fontes/vigamento-base/3_Vigamento.pdf`, another DiscoverCasa house ("tens aqui um documento que representa bem o nosso
vigamento base !! este não é o mesmo projeto mas é para perceberes como operamos"). House: ground floor 4,75 × ≈ 24 m
(one side 4×5,10 + 2,68 + 0,90, the other 2,68 + 3×5,10 — an open porch), Piso 1 4,75 × (2×5,10 + 1,505) over the last
≈ 11,7 m. Readings are ours unless quoted.
- **Floor joists** ("vigas de apoio ao teto Piso R.C (0,22x0,075) maciças"): solid 22×7,5 at **0,614–0,615**
  (continuous over a lengthwise interior wall — two spans of ≈ 2,4 m); **0,50** (last bay 0,55) over **≈ 4,8 m free**
  (porch, from the wall to a glulam beam); **0,466** beside the stair. No central / main beam ("vigamento normal").
- **Stair opening** ("ZONA ESCADAS" 3,478 × 2,605): a trimmer 1 × 2,163 across the joists + 3 short joists × 1,273 at
  0,466.
- **Vigas de amarração 11×7,5** on the exterior walls of **both** floors; the ground-floor ones also under Piso 1 → the
  Piso 1 joists sit on an amarração on the ground-floor walls (ours; OPEN, asked 2026-10-15 for Sobral). None on the
  interior walls; no afinação in the table.
- **Exposed ceiling** of the single-storey part: "vigas de apoio ao teto Piso R.C (0,20x0,10) lameladas", "Vigamento à
  vista", glulam 20×10 at **1,02** (11 × 4,90 + 1 × 6,00 + "lameladas (rés chão até ao Piso 1) = 5x7,00").
- **Ceiling beams of Piso 1**: 22×7,5 maciças, 10 × 4,90 at **0,989** (= the "1 m" of §6).
- **Purlins** ("vigas de apoio à cobertura … (0,11x0,075) maciças") lengthwise at **0,89**, 4 lines per roof in 2 pieces.
- **Porch**: glulam beam 20×10, 6,00 m, on "Pilares 20x10 lameladas" (5 × 2,52).
- **"Caleira interior com 2 tubos de queda"**, 20 cm, along one long side of each roof (draft caleira oculta: 30 + 10 cm
  — width per project? OPEN).
- OPEN: "Total Vigas lameladas 16x8 com 7,00m do Piso R.C até ao Piso 1 = 10 un" and the 5 × 7,00 "lameladas (rés chão
  até ao Piso 1)" — what they are (16x8 glulam is a company section: TV had it before revision C).
- ⚠ (keeper 2026-10-15): (1) joists over ≈ 4,8 m at 0,50 and the wall-to-wall joisting rough-checked only (Sobral
  `revisao-tecnica.md` #6) — engineer per house; (2) exterior glulam pillars (use class 3) on steel post bases keeping the
  end grain off the slab, ≥ ≈ 15 cm above the outside ground (termites, `construcao-madeira.md` §2, §4), beam ends
  protected from rain; (3) under an exposed ceiling the boards, vapour control and wool go on top of the beams (warm side
  down), sealed at the walls — how they do it: OPEN; (4) an interior gutter over the house needs an overflow and a
  membrane under it; (5) Piso 1 over an open porch is an exterior floor: thermal-project insulation, airtightness and a
  closed, ventilated soffit with insect mesh.

### 2b. Wall modules as built — D2503 Módulos (TV, user 2026-10-16)
`Construção Torres Vedras/desenhos/250828_D2503_Modulos.dwfx` ("o ficheiro original de como os módulos foram feitos …
quero que percebas o porquê do tamanho de cada módulo"); full reading in TV `docs/modulos-D2503.md` (27 exterior, 23
interior modules). Read as the company's module standard (one house — ours, unless marked confirmed):
1. **Height**: exterior **3,50** in one piece base → parapet top (studs 3,43 + plates; the rule for every hidden roof,
   §2); interior **2,53** (studs 2,46) vs the rule 2,543 — OPEN. The roof set gives the parapet top 3,4915 (8,5 mm
   less than 3,50) — which is right: OPEN.
2. **Stud grid**: plain modules are whole bays + the last stud: exterior **2,21 = 5 bays**, interior **1,78 = 4** and
   **2,65 = 6**. Why (ours): every stud on the grid, predictable OSB / Pladur joints and services, the same jigs. Why 5
   outside and 4 / 6 inside: OPEN (the tentative "transport width" answer of 2026-10-19 — "não estou a ver qual é o
   módulo 2,21 mas diria que sim" — lost its ground when exterior modules may reach 3 m, 2026-10-20).
3. **Length**: factory ≤ 2,64 exterior / 2,72 interior at TV; longer = built on site (M1 3,82 with the garage door);
   two wide openings side by side split at the pier (2,15 + 0,32 + 2,15). Rules now: §2 Module size — length.
4. **Openings**: each inside **one** module, sized round it (opening + two 11×7,5 jambs + margins; 2,15 = 2,00 + two
   11×7,5); jambs full height, lintel 11×7,5 (sill for windows), cripples on the grid. TV rough openings (bigger than
   the architect's): **janelas de correr 2,00 × 2,40** (with the estore box); **garage 3,00 × 2,20** (11×7,5 lintel —
   the engineer's exception, §2); **entrance M5 on P03 1,04 × 2,20**; **despensa door M23 on P11 0,94 × 2,20**; kitchen
   1,50 × 0,95; WC 0,75 × 0,75; P12 0,75 × 0,95; window sills ≈ 1,03–1,04; **interior doors 0,87 × 2,03**. Confirmed:
   the entrance "é uma porta maior e mais robusta que cabe naquele espaço" (fills 1,04, not the table's 0,90 — 2026-10-19);
   M23 "sim coloca a encher o vão como na principal" (fills 0,94 — 2026-10-20); the basculantes "está ótimo como
   fizeste" (0,73, D2503's 0,75 wins over the table's 0,80). Rough-opening rule: §3b.
5. **Escadas**: where another wall meets, **4 noggings** (11×3,5 / 7,5×3,5) **at 0,66** between two studs of the
   receiving module (fixing for the abutting module — ours).
6. **Corners**: one wall runs through (11×7,5 at its end), the other abuts on its own 11×7,5 — confirmed "sim e é suposto
   ser assim a lógica sempre, não temos uma regra específica para isso" (2026-10-19) → which one: per house (ours). TV:
   P11 at both its corners, P03 at the west and re-entrant corners, P01 at SE, but P14 at the wing's SW (stops 0,035
   short of P03's inner face). Suggestion (ours): a generator default the user can override — the walls carrying the
   ceiling beams run through, the gables abut, or whichever keeps whole-bay modules; draw the choice.
7. **Interior walls** run between the exterior walls' inner faces, on the plan's centre lines (± 1 cm).
8. **Sections**: exterior 11×3,5 (studs, plates, cripples, noggings) and 11×7,5 (corners, jambs, lintels, sills);
   interior 7,5×3,5 and 7,5×11 (the 11×7,5 turned). Cut lists ("COMPRIMENTO DAS VIGAS") in `modulos-D2503.md`.
- D2503 replaced the builder's v4 assumptions (2026-10-16): 3 m modules filling the walls, long modules over two
  openings, "X walls through" at every corner, the architect's opening sizes, a 22×7,5 garage lintel, no escadas, a
  separate parapet module (TV `docs/modulos-D2503.md`).

### 2c. Production drawings — the D2503 set (the format for every new project)
User 2026-10-16: "quero que sejas capaz de desenvolver um documento igual ou do género desse dos módulos e da cobertura
independemente do projeto … de forma a podermos modelar a casa sem erros e já como irá ficar no fim da construção"
(`discovercasa.md` Product vision 1). Format as TV D2503 (title block DISCOVERCASA, obra, Moradia / Habitação,
revisions A "Dimensões para execução" … E "Cobertura e Módulos - Correção para produção"):
- **Módulos** — 2 A1 sheets "Módulos Exteriores" / "Módulos Interiores", "Sem Escala": the plan with every module in
  section (black rectangle = length × 0,11 / 0,075), labelled M1, M2 … in blue; each module's elevation beside the plan
  (N and S upright, W and E turned 90°), total width dimensioned; black outline = 11×3,5 / 7,5×3,5, red hatched =
  11×7,5 / 7,5×11; "CONSIDERAÇÕES GERAIS" (40 cm clear not dimensioned, irregular spacings dimensioned, corner detail);
  "QUADRO DE DIMENSÕES E QUANTIDADES" (L × A, reference, V = door/window, P = door, "* Painel a executar em obra");
  "COMPRIMENTO DAS VIGAS" (cut list).
- **Cobertura** — 5 A3 sheets: 1 "Lameladas horizontais e amarração"; 2 "Madres (Pendentes) - Esquema geral" (gutter
  falls); 3 "Madres (Pendente) - Posicionamento"; 4 the panels ("telhas", ridge caps to order); 5 "Secções tipo" 1:50 +
  "pormenor caleira/algeroz". Legend: "Dimensão da fundação e módulos", "Dimensões ao eixo", "Dimensões de espaçamento",
  "Linhas de pronto", Módulos, Amarrações (TV `docs/cobertura-D2503.md`). Sheet 1 also has the cutting plan of the
  lameladas from the bars ("Lamelada (16x8) 13,5 m": 8,5 m + "Desperdício = 5 m"; "12 m": 11 m + "Desperdício = 1 m"); sheet
  4 the counts as "28 ou 29 unidades (27 unidades + 1 ou 2 para corte)". The generator draws all of it since 2026-12-15.
  **Stock bars (user 2026-12-15, "lameladas penso que exitsem por causa do fornecedor dois tamanhos 8 metros e 13,5
  metros" — "penso que"; CONFIRMED later the same day: «a) só há 8 e 13,5 m»)**: two sizes only, 8 and 13,5 m; the generator uses these
  (`estrutura.lameladas.comprimentos_stock` [8.0, 13.5]). It explains the 8,5 m A cut from 13,5 (8,5 does not fit an 8 m
  bar). The D2503 drawing cuts the B of 11 m from a "12 m" bar (waste 1 m), a size that does not exist (user 2026-12-15:
  «a) só há 8 e 13,5 m», with «não te preocupes com as obras passadas»): a past project's bar, not pursued; with 8 / 13,5
  the 11 m comes from 13,5 (waste 2,5 m). Closed.
- **The generator** (built 2026-10-20 — "começa a preparar o método de geração dos documentos que falamos e gera-os,
  quero também que incluas um documento com a listagem de material"): `ferramentas/documentos/gerar.py` writes from the
  model `<obra>_Modulos.pdf`, `<obra>_Cobertura.pdf` and `<obra>_Listagem_Material.pdf` + `.csv` (by chapter, purchase
  units, caixilharia, cut list); `ferramentas/modelo/modulos_dc.py` reads a module drawing. First run: TV
  (`Construção Torres Vedras/documentos/D2503_*`; v6.4 = the members drawn in D2503, 228 / 207, D2503's own table 220 /
  199). **The user's review (2026-10-20 night): the Módulos "está absolutamente correto"**; the Cobertura and the
  Listagem: not reviewed ("ok assim o farei"); the list's format, units, suppliers and prices: not said ("Isso é um
  passo futuro").
- ⚠ (keeper): (1) the caixilharia lines must say which size they give — the approved table's (nominal) or the frame to
  order (opening − 2 × 0,025) (§3b, TV #20); (2) the hidden-gutter outlets and downpipe crossings through the parapet
  modules should appear on the module elevations, so the studs are set clear of them; (3) assumed items (pergola
  sections, remates, tiles) marked "a confirmar".

## 3. Exterior walls, outside (from the structure outwards)
1. **OSB3 9 mm** all round (sheets 2500×1250), 45 mm drywall screws.
2. **Rothoblaas TRASPIR 95** (code T95): 3-layer PP breathable membrane, 95 g/m², 0,4 mm, Sd 0,02 m, W1 (EN 1928), 3
   months UV; roll 1,5 × 50 m (75 m²); walls only. Laps ≥ 15 cm (DiscoverCasa: 20 cm), tapes Flexy / Speedy / Easy Band;
   galvanised staples. TV site photos (2026-10-16, 2026-10-19): a **HOLZ TECHNIC** membrane printed "TRASPIR HOUSE 95",
   "CE EN 13859-1/2" on the walls and rothoblaas on the top band — read as a Traspir-family membrane under a
   distributor's logo (ours); its data sheet and why two: OPEN (TV `revisao-tecnica.md` #18).
3. **Finish — the client's choice** (the three done most):
   - **A. Wood (Tremolo) — the standard** (confirmed 2026-10-15/16): "Tremolo fica na vertical como é o nosso padrão e o
     ripado na horizontal"; "o 3,75x3,5 é o nosso padrão" → **Tremolo vertical** on **horizontal battens 37,5×35** ripped
     from 75×35 (≈ 36 × 35 after the cut; TV: "dividimos essas vigas em duas pela vertical"); **every 35 cm from the
     bottom up** — "O ripado deve ser aplicado de 35 em 35 cm. Como podes ver na foto real da obra o ripado é aplicado de
     baixo para cima e depois de 35 em 35 cm" (2026-10-16; was 50 cm 2026-10-15; draft 35 cm). Centres or clear: OPEN.
     Cladding **Piveteau TREMOLO Douglas** (French Douglas fir, autoclave class 3.2, "marron"), tongue and groove 22 mm ×
     135 mm useful × 4 m; fixing Turbosharp 4×50 torx; finish wax nº 55 + Velatura Nogueira (Froschemie). Battens' wood
     and treatment: OPEN.
     - **Look of the real Tremolo (user 2026-11-09, after the AR test):** vertical, **finer (narrower boards) and
       lighter** than the dark horizontal wood texture first used in the AR models. Real board width, tone and colour:
       OPEN — the user offered to send a photo of the real Tremolo (pending). Provisional in the AR catalogue: texture
       rotated to vertical, narrower boards (tile 1 m), lighter colour #8E6A48. ⚠ "finer" vs the recorded 135 mm useful
       width: to be settled with the photo (a photo may show a narrower profile or a visual impression only).
       (superseded 2026-11-09 for colour and width, see registo-2026-3 "photo of the built house")
     - **Colour and joints from the photo of the built TV house (user 2026-11-09):** the photo (not stored in Git) shows a
       warm reddish-brown, cedar-like tone, sampled ≈ #C0935C in sun and ≈ #895332 in shade (AR version 3 uses #A0653C):
       lighter and more orange than the dark brown first used, which settles "mais claro" vs "marron". Board width kept at
       135 mm useful (Piveteau 22×135, from records), read as "mais fino" relative to the first wide texture.
       **Model texture (2026-11-19, "gosto mais do forro anterior mas a cor tem de ser mais próxima da cor correta"):**
       the procedural board texture (135 mm vertical boards, per-board tone variation, dark joint line; the cedar photo
       of 2026-11-18 is no longer used for it), base #754115 = texture mean #673912, matched to two photos of built
       façades (lit ≈ #7a4a12–#875527, side ≈ #5e300c): the web 3D shows it as ≈ #7d4a1a. A weakly saturated base
       (#7a5639) reads as grey tan under AgX tone mapping — `casa_blender.py` default.
       (colour superseded for the model 2026-11-20, see below and registo-2026-3; history kept)
       **Catalogue facts (user 2026-11-20; source: Piveteaubois catalogue, TREMOLO, p. 29):** Douglas fir (French), 22 mm
       thick, 135 mm cover width, guarantee up to 10 years; planed (brushed if stained); fixing 2 visible stainless screws
       or annular ring-shank nails; vertical and horizontal installation ("idéal en pose verticale"); board ends tongue and
       groove; use class up to 3.2 (natural sapwood-free and coloured pressure treated), 3.1 with stain. Finishes: coloured
       pressure treatment «Pré-grisée» or «Marron» (10-year colour guarantee), natural Douglas, semi-transparent stain
       range (Gris nacré, Gris patiné, Gris carbone, Noir réglisse, Brun badiane, Topaze, Tonka, Orange cannelle).
       **The user circled «Imprégnation colorée — MARRON / Brown»** ("a cor é a que eu fiz um círculo"). Profile per 135 mm
       board: wide face, narrower recessed strip, one groove (the "vibration" that names the product).
       **Model texture (2026-11-20, "queria que aproximasses o forro exterior de ribamar ao nosso forro"):** the Marron
       swatch measures ≈ #856d4c (muted, slightly olive brown). `ferramentas/pagina/casa_blender.py` now draws the Tremolo
       with `tremolo()` (135 mm vertical boards with the profile: joint, recessed strip, wide face, one groove, lower
       face; the relief is also shaded into the colour because the web viewer shows baked light with a basic material
       that ignores normal maps); default base colour #7f5d3a for `ripado` and `porta_garagem`. Measured on the web 3D
       canvas: sunlit façade ≈ #846e51 at 26 m, board faces ≈ #876f52 at 15 m, shaded façades ≈ #58503a (before ≈ #7c4a1a,
       more orange). **Supersedes the 2026-11-19 colour (base #754115) for the model** — kept above as history.
       ⚠ OPEN (2026-11-20): the finish recorded above is "wax nº 55 + Velatura Nogueira (Froschemie)" (TV), and the earlier
       photos of built houses looked warm orange-brown (≈ #C0935C sun / #895332 shade). The Marron swatch is the raw
       coloured-pressure-treated board; a walnut ("nogueira") stain over it would make the finished façade warmer and
       darker, which may explain why the built-house photos looked more orange. Does the house get wax + Velatura Nogueira
       over the Marron (then the finished colour is darker / warmer than the swatch), and is that per house? The user's
       latest instruction (2026-11-20): the model must look like the Marron swatch.
       **Model look, update (2026-11-20, later; user: "too much tones on the wood it looks like the wood has 4 different
       colors of wood in it, just make slight adjustments to the color and make it look like it was envernizada that kind
       of gloss on wood finish"):** the model must show ONE even tone (four wood colours read wrong) with a varnished,
       glossy look. `tremolo()` now: board variation ±3 % (garage door ±4 %), tint ±1 %, softer grain and profile shading
       (strip 0.94, groove 0.66, joint 0.45); base colour #795936 (was #7f5d3a, superseded 2026-11-20, see registo) plus
       `VERNIZ` (clearcoat weight 1.0, roughness 0.15) on `ripado` and `porta_garagem`; the web viewer (`modelo_pagina.html`)
       renders the clearcoat with the baked light as the whole diffuse and a capped grazing reflection (F90 0.4). Measured:
       sunlit façade ≈ #856f51 at 26 m (swatch ≈ #856d4c), shaded ≈ #59523b. This is how the model must LOOK; whether the
       real façade is varnished is a separate point, still OPEN above (wax nº 55 + Velatura Nogueira is the recorded
       finish): the user's "envernizada" request suggests a finish coat over the Marron with a glossy look is expected,
       but nothing is decided. Images and the 360° tour still show the earlier, more orange cladding.
       The gaps the user reported ("havia pequenos gaps no tremolo ...") were an AR-model bug (gaps between the model's
       cladding pieces), not a fact about the real façade: the Piveteau tongue and groove profile above stands.
     - **Contra-ripado**: the user's rule of 2026-09-24 — "we do a slatted against slatted with 30x20mm … so the zone
       between tgem is a breathable zone" (draft: 30×20 casquinha, 35 cm). TV: "Nesta casa só levou ripado na horizontal
       e não levou o contra-ripado" (TV's config has none). The standard keeps the vertical contra-ripado (tools: 30×20
       at 0,35 — assumed); when a house gets it, its section and spacing: OPEN. ⚠ Vertical boards on horizontal battens
       alone close the cavity into horizontal bays (no air rising, water resting on the batten tops) → contra-ripado or
       gapped / notched battens (`construcao-madeira.md` §2; TV `revisao-tecnica.md` #3).
     - **Battens round every opening and at corners** (confirmed 2026-10-16): "o ripado nos vãos tem sempre de contornar
       os vãos"; "quando a janela não vai até ao chão leva em cima e em baixo"; "todos os vão são rodeados por ripado
       tirando quando estao em contacto com o chão"; "os cantos exteriores também levam um ripado na vertical em todos os
       cantos de ambos os lados" → every opening framed on all sides except the side on the floor; a vertical batten at
       every exterior corner on both faces. ⚠ Leave 10–20 mm gaps where horizontal battens meet vertical ones and at the
       ends of head battens (drainage, air) (TV #3, #14: a head flashing with a drip over every opening).
     - TV as built: "paredes exteriores são em tremolo no revestimento exterior", the rest the standard build-up.
   - **Ripado cladding on an ETICS facade (detail areas; user 2026-11-22 and 2026-11-23, Matosinhos):** the timber cladding
     *replaces* the ETICS zone: its face ends in the plane of the render (flush, at most a few mm proud), never a board
     laid over the render and projecting or recessed behind it; it runs corner to corner of the facade it belongs to (not out
     over a balcony or neighbouring volume); cladding of a pier/pillar goes down to the ground, side returns too.
   - **B. ETICS ("capoto")**: insulation boards (DiscoverCasa uses XPS; thickness from the thermal project — Sobral
     section ≈ 60 mm), plate fixings, reinforcing mesh, corner beads, base coat, paint; usually **white**.
     ⚠ (2026-09-24) XPS (μ ≈ 80–250; 60 mm → Sd ≈ 6–9 m) on the cold side of the frame, with a more open inside
     (OSB 15 + Pladur Sd ≈ 1–3 m), reverses "tighter inside than outside" → condensation risk at the outer OSB: an
     EN ISO 13788 (Glaser) check by the thermal engineer, or a vapour-open ETICS board for timber frames (EAD
     040089-00-0404: wood fibre, mineral wool, cork ICB) with the same white render, and/or the OSB 15 as the inner
     vapour control (taped joints, airtight boxes). XPS or a vapour-open board: OPEN.
   - **C. Cork**: expanded cork agglomerate **60 mm, 1000×500** (e.g. Amorim MDFachada: 140 kg/m³, λ 0,043, 40–200 mm)
     on 30×20 battens + counter-battens (ventilated); Amorim glues the boards directly, DiscoverCasa uses the ventilated
     battens. Whether cork keeps the 30×20 + contra-ripado: OPEN.
   - Other finishes on request (stone, …).

### 3b. Windows, exterior doors, garage door (caixilharia)
- Company (website): aluminium with thermal break and double glazing, PVC optional (`discovercasa.md`).
- **The standard "para já"** (confirmed 2026-10-19, 18:12): "São o nosso padrão para já mas estamos a pensar mudar quando
  o fizermos eu aviso-te" → **RAL 7016 cinza rato**, **automatic exterior shutters** (where an item has one), **painel
  liso doors** — may change, he will say (promise (1)). The sectional garage door was not in the question.
- **TV approved table** ("PROJETO APROVADO", 2026-10-19, `Construção Torres Vedras/docs/revisao-modelo/2026-10-19_projeto_aprovado_vaos.png`;
  per module in TV `docs/materiais.md`): "alumínio lacado … e rotura térmica" + "vidro duplo térmico transparente"
  (fosco in the WCs); "Basculante" (despensa, WCs, 0,8 × 0,8), "Vidro fixo" (cozinha 1,5 × 0,8), "Janela de correr 2
  folhas" (quartos, sala, 2 × 2,2); exterior doors "Painel liso em alumínio lacado de cor cinza rato com rotura térmica.
  (a escolher de acordo com o catálogo)" 0,8 / 0,9 × 2,2, "Abertura para a direita"; "Portão de garagem seccionado
  automatico" 3 × 2,2, "Abertura para cima"; "Estore exterior automático" on 6 of 11 (the windows and janelas de correr
  of quartos, sala and cozinha, the despensa basculante); 11 items, 31,06 m². In D2503 the box sits inside the rough
  opening above the window (+ 0,15 / + 0,20).
- **Doors never take an estore — only windows** (confirmed 2026-10-27): "Prtas não tem estore apenas as janelas" → no
  shutter on any porta nor the portão; a box only over windows (janelas, janelas de correr, vidro fixo, basculantes) —
  not on every window (TV WC basculantes: none; which ones per project, PO Q12). Say **janela de correr / sliding
  window**, his and the table's word (our docs said "sliding doors" until 2026-10-27). OPEN, low priority: a hinged glazed
  door to a terrace (porta-janela de batente) — window (estore) or door?
- **Sliding windows of 3 and 4 leaves** (confirmed 2026-10-22): "quero que cries opções de janelas de correr mas 3
  janelas e 4 janelas" (read as leaves — ours); over 3 m the 22×7,5 verga. Sizes, heights, estore, which leaves slide:
  OPEN.
- **Rough opening = frame + clearance** (confirmed): "acho que é apenas a medida do caixilho sem folga mas normalmente
  contamos com a folga" (2026-10-19, on the approved table); "Depende do caixilho mas normalmente 2 ,5 cm de cada lado,
  mas isto são pormenores que depois te posso dar dependendo da obra senão vai com o default de 2,5 cm" (2026-10-20);
  in height too — "Sim mas nem sempre é essa a folga lá está depende da caixilharia..." (2026-10-20, 13:25) → **2,5 cm
  each side, the company default** (JSON `caixilharia.folga` 0,025), per project when it differs (promise (3)). New
  project: width = the frame from the maker's order + 0,05; height = frame + 0,025 head + 0,025 under a window (none
  under a door to the floor — ours) + the estore box where there is one. Interior doors differ (+ 3 cm top, + 3,5 cm each
  side, §2). ⚠ TV: with the default clearance the approved table fits D2503's openings only for the two doors in width
  (janelas de correr, vidro fixo, garage: no room; basculantes 5 cm too wide / tall; doors and garage: no head room) →
  at TV the frames were made to the openings or there was no clearance (TV `revisao-tecnica.md` #20); the user's reply:
  pending.
- **Remates round every opening — the rule** (confirmed 2026-10-20, 13:25): "Todos os vão levam remates a volta da
  caixilharia de forma as diferentes camadas das nossas paredes não ficarem expostas, anota isto também". Material,
  colour, profile, sill / threshold, inside too: OPEN (per project). Model (TV v6.3, assumed; JSON
  `caixilharia.remates`): outside folded aluminium RAL 7016 (reveal to the Tremolo face, return over the clearance, 3 cm
  flange, a sill with a 3 cm drip under windows not reaching the floor); inside a 13 mm reveal lining (Pladur). TV photos
  (2026-10-20): dark surrounds on the windows, a light one on the garage door, light pieces under the east janelas de
  correr (thresholds — ours).
  ⚠ (keeper, general practice, `construcao-madeira.md` §4; TV #23): (1) the remate is the trim, not the seal — the gap
  sealed in three planes (pre-compressed tape outside, foam, airtight tape to the OSB 15 inside), the Traspir turned into
  the reveal and taped; (2) a head flashing with a drip over the head remate, lapped under the Traspir above; jamb
  remates over the sill's ends; (3) sills with an upstand, end dams at both jambs, a fall outward, drip ≥ ≈ 30 mm off the
  cladding; (4) every opening to the floor needs a threshold (soleira) with a fall and a tray (TV deck 2 cm under the
  floor, #5); (5) aluminium against copper-treated battens: separating tape, compatible screws; (6) flanges must not close
  the cavity vents; (7) H1 board or tiles in wet rooms' reveals; keep the shutter box's service access.
- ⚠ (keeper 2026-10-19): (1) the shutter box is the façade's weak point — insulated monobloco / compacto box, taped
  airtight to the OSB 15, the Traspir lapped over its head, a head flashing with a drip (TV #14, #20); (2) an outward
  basculante cannot open with the estore down (TV despensa); (3) with an accessibility plan the entrance "0,9" should be
  the clear passage (DL 163/2006: ≥ 0,77 doors, ≥ 0,87 building entrances — which applies: to check); (4) a sectional
  garage door needs headroom for shaft and springs (TV 2,20 → ceiling 2,50, ≈ 0,30) and fixings into jambs and lintel
  (**confirmed 2026-10-30 later, "sim exatamente": the garage gate's cap = pé direito − 0,30**).

### 3c. Pergolas (TV as built, user 2026-10-19 / 2026-10-20)
Whether a house has a pergola, its extent, covering, gutter and fixing: **per project** (`perguntas-por-obra.md`). TV
(TV `revisao-tecnica.md` #21, #22; photos `Construção Torres Vedras/docs/revisao-modelo/2026-10-19_obra_pergola_*.webp`,
`…/2026-10-20_final_1…4_*.webp`):
- **Separate structure**: "neste caso a pérgola foi feita independentemente" — its own beams on posts at the front and,
  at the house, on a ledger fixed to the façade over the horizontal battens (photo; Tremolo cut round it).
- **Fixing varies**: "neste caso acho que foi aparafusado … mas nem sempre usamos esse método"; "quando for relevante nas
  pérgolas eu dou-te essa informação" (promise (2)).
- **Wood**: lameladas (glulam), autoclave treatment; "como estão no exterior levam um tratamento especial não me relembro
  do nome" (name: OPEN — the supplier's invoice would give it); pale timber in the photos (colourless treatment — ours).
- **As finished**: "a pérgola vai até ao comprimento total da casa e leva telha e uma caleira à vista em todo o
  comprimento" (2026-10-20); "É cerâmica" (ceramic tiles); "Um no lado oposto ao que se vê na foto" (2 downpipes: down the
  post at the wing's west face and, ours, the east corner post). From the photos (ours): from just east of the garage
  (the garage door not covered) to the east end (model v6.3 x 3,63 … 17,57), 6 posts, a timber deck under it. Model
  height "ótima"; its sections (posts 16×16, beams 16×16, ledger 7,5×16, slats 7×3 at 0,15) "não sei ao certo mas
  parecem estar ótimas" — unconfirmed. Slope (model 15 %), what is under the tiles, tile battens, gutter section, the
  downpipes' feet: OPEN.
- ⚠ (keeper, `construcao-madeira.md` §4): ceramic tiles usually want ≥ ≈ 30 %; the façade leaves ≈ 18 % in front of P03
  → a continuous waterproof sub-roof (subtelha / boards + membrane) or another slope — ask; tile battens at the tile's
  gauge (≈ 0,3–0,4), not slats at 0,15; clay ≈ 0,4–0,6 kN/m² plus wind uplift on a structure open on three sides →
  sections, ledger screws and post hold-downs by the engineer; an abutment flashing (rufo de encosto) up behind the
  Traspir, Tremolo ≈ 50 mm clear with sealed end grain, beam ends 10–20 mm off the façade, every screw through the
  Traspir sealed, structural screws into studs or the ring (sized for bending across the batten gap); post bases keeping
  the end grain ≥ ≈ 150 mm off the deck (termites); the gutter with a fall (≈ 23 m² per downpipe → ø80 enough, ≈ 1 cm²
  per m²; DR 23/95, EN 12056-3), the downpipe feet into a drain or gully, not onto the deck by the wall; a tiled roof
  along the house is covered area (telas finais / municipal limits; less daylight); a glulam treated after gluing with a
  water-borne product can check — ask the supplier.

### 3d. Pergolas, garages and annexes in the configurator (user 2026-10-29; step 7 after the openings)
His words: "Acrescentar depois do menu de portas e janelas um menu de Pérgolas e Garagens e Espaços exteriores que seja
necessário construção por exemplo um anexo. Pérgolas o cliente deve poder escolher a largura e onde quer colocar a
pérgola dando snap para o sítio no forro exterior, a altura tem de ter um máximo como sabes. Garagens deve indicar os
metros quadrados, cobertura, se quer junto à casa ou separado, se for junto neste caso com ligação para a casa deves
juntar a nossa estrutura o espaço a mais e a cobertura tem de ser a mesma que escolheu para a casa, se for separado pode
escolher a cobertura que quiser. Mesma lógica das garagens para anexos." (details, defaults and price: spec §11 step 7.)
- **Pergola**: the client picks the width and the place, snapped to the exterior cladding ("forro exterior"); the height
  has a maximum. **Answered 2026-10-30**: "A pérgola pode ir até há altura máxima do PISO 0 ou seja do PISO TÉRREO, se
  existirem casas de dois andares o ponto mais alto da pérgola pode ficar alinhado com a altura máxima desse piso
  térreo" → the pergola's highest point up to the ground floor's maximum height (a two-storey house: aligned with the top
  of the ground floor) — built as the top of the ground floor's ceiling beams (`pergola.maximo`, ours: which line —
  ring top / ceiling-beam top / parapet top — and whether "ponto mais alto" is the top of the highest member, not
  the beams' underside, to confirm). (Superseded 2026-10-30, see registo: our 2026-10-29 reading, the beams' underside at
  the façade ≤ ring top + 0,10 — TV: ring top 2,653, ledger top 2,75, "a altura está ótima", 2026-10-19 — kept for the
  exposed roof's eave: lower under it.) The ledger is bolted to the wall's solid framing (the ring,
  `construcao-madeira.md` §4); a pergola against a two-storey house's ground floor ends at the upper floor's
  joist / amarração level (the structure that carries the ledger, ours). Built by the engine like TV's (`ferramentas/modelo/pergola.py`, JSON `pergola`): posts 160×160
  ≤ 3,5 apart, front beam 160×160, ledger 160×75 over the battens, beams 160×160 ≤ 1,40, slats 70×30 at 0,15 (TV's
  tentative sections, "parecem estar ótimas"), slope 5 % to the front (ours), projection 1,50–5,00, height min 2,20;
  **slatted only** for now — TV's was tiled with an exposed gutter (§3c), so covered pergolas (telha / sandwich panel):
  OPEN. Priced 160 €/m² (placeholder).
- **Garage / annex "junto à casa"**: area (m²) + front width; "com ligação para a casa" → our structure grows by the extra
  space (one structure, one outline) and **the roof is the house's** ("a cobertura tem de ser a mesma que escolheu para a
  casa"); the old wall between becomes an interior wall with a door (now a Porta interior — ours; OPEN, see ⚠). The garage
  gets the 3,00 sectional gate (TV's table) on its front, an annex a door. Defaults (ours): garage 3,70 × 6,00 = 22,2 m²,
  annex 3,00 × 4,00 = 12 m².
- **Garage / annex "separado"**: "pode escolher a cobertura que quiser" (the engine offers Oculta / Duas águas); a
  building of its own on the ground, the house's cladding and pé direito (ours); computed as a configured house of its
  own. **Distance (2026-10-30, a conflict in his own message)**: "O objetivo é o cliente poder escolher se quer adicionar
  uma garagem ou um anexo a qualquer sítio da casa. Mas pensando bem faz mais sentido ficar separado da casa, dá um
  espaçamento de 3 metros pelo menos." and, for the menu, "Se o cliente desejar que seja um compartimento independente …
  poderia colocar onde quisesse … menos se colidir com algo que já está placed ou seja com a casa ou uma pérgola etc e
  deve ter pelo menos 2 metros de distância da casa" → **closed 2026-10-30 (later): "pode ficar 2 metros"** (our question 3 m
  or 2 m; built 2,00; was ≥ 1,00 ours, superseded 2026-10-30); another separate building ≥ 1,00 (ours); never over a
  pergola or the house. ⚠ (ours) A minimum between
  buildings usually comes from fire spread (RT-SCIE), the PDM and the plot's setbacks, not from the product → the screen's
  figure is a default; check per lot.
- **Attached block, 2026-10-30 (his rules; built)**: "a parede interior destas divisões que fica partilhada com a casa em si
  tem de ficar alinha com as paredes ao seu lado porque agora está a ficar mais dentro das paredes" → the shared wall's
  faces flush with the walls beside it (built 0,095 in from the old outline, as the step-4 corner rule); **adding a
  garage / annex must not touch the interior walls already drawn** ("aconteceu-me adicionar uma garagem e as paredes
  interiores algumas desapareceram" — a fault: an attached block never moves or removes interior walls; an end it can't
  keep becomes free); the walls inside the garage / annex are drawn by the client in step 4 (step 7 says so);
  a separate building's inside walls: **answered 2026-10-30 (later): "Não deixa apenas ficar ser possível ficar com paredes
  quando são junto a casa" (our reading: interior walls only in blocks attached to the house; a separate one has none)** —
  step 7 says so on a separate block. He calls the shared wall "interior"; the insulated / fire-rated
  question below stays open. **The garage gate adjustable** in width and height "respeitando as nossas regras
  estruturais (tal como no menu de portas e janelas)" — step 6's limits (§3b; verga rule §2); **2026-10-30 (later): the
  sectional door's headroom — cap the gate's height at pé direito − 0,30 — "sim exatamente"** (§3b ⚠ (4)).
- ⚠ (ours, OPEN — ask; 2026-10-30: he calls it "a parede interior … partilhada com a casa" but did not answer the thermal /
  fire question) **Attached garage: the wall to the house.** A garage is an unheated space next to a heated one and
  a fire-risk neighbour (cars, fuel) → usually an insulated exterior-type wall (thermal project, REH) and a fire
  separation with a fire-rated door (RT-SCIE) rather than a plain interior wall with an ordinary door (general
  knowledge — `construcao-madeira.md` §4; check with the thermal and fire engineers). Attached **annex**: a heated room
  (an interior wall is fine) or an unheated store (as the garage)? Also ask the garage's use (the gate suggests a car;
  the "m²" suggests a size).

## 4. Walls, inside
1. **Mineral wool** between the studs: **Volcalis COMFORT**, **80 mm in exterior walls, 60 mm in interior walls**
   (confirmed 2026-10-09; glass wool roll, λ 0,037, A1, widths 400 / 600; plain 50/60/70/90/100 → R 1,35/1,60/1,85/2,40/
   2,70 m²K/W; black-veil 50–120). Pushed against the outer OSB, leaving a service gap inside (30 mm in 110 walls,
   15 mm in 75 walls) — enough: "our walls serve perfectly for our pipes and connections we have been doing it this
   way", pipes "can go tuck in the mineral wool" (2026-10-09). Boxes in exterior walls pierce the OSB 15 → airtight
   boxes. **Ceilings / roofs: 100 mm Volcalis** ("we use 100mm mineral wool volcalis on the roofs aswell"), laid on the
   top-floor false ceiling between the ceiling beams — "like you modelled" (2026-10-09). Between floors: §5.
2. **OSB3 15 mm** all round: inner face of exterior walls and both faces of interior walls.
3. **Finish — the client's choice, every inner face, exterior walls included** (confirmed 2026-10-22): "Sim até porque
   como já sabes o nosso acabamento padrão nessas faces interiores é gesso cartonado mas também inclui opções de madeira,
   cerâmica etc." → standard **Pladur (gesso cartonado)** 12,5 mm "13": N standard, **H1 hidrófugo** in wet rooms, **F
   ignífugo** near heat; options wood (vertical boards on battens + counter-battens, horizontal boards on battens only —
   ventilated: "slatted against slatted if it it vertical wood or just slatted if it is horizontal wood to create the
   breathable box", 2026-09-24), ceramic, others. Joint compound per 100 m² ≈ 2 bags 1H + 1,5 bags 24H, paper tape,
   corner beads. **Look (user 2026-11-09, TV): "o gesso cartonado do interior é plano não tem relevo nem imperfeições"**
   — smooth painted plasterboard, no relief or visible joints (Q3/Q4 skim finish; model and AR with a plain flat
   material, no bump texture). Promise (8): "Mias tarde vou ter fornecer uma lista de materiais para acabamentos interiores".
   ⚠ (ours) On an exterior wall the OSB 15 is the airtight / vapour layer: battens, boxes and fixings through it sealed.
   - **Finish per room type, as in the company quantities map C2503 (Torres Vedras, measured 2026-12-15)**: codes AT1
     ceiling gypsum board, AT2 ceiling hydrophobic, AP1 walls gypsum board, AP2 walls hydrophobic, AP3 walls
     fire-resistant, AP4 walls ceramic, AC1 floor deck. I.S. → AT2 + AP4; garagem, lavandaria, cozinha → AT2 + AP2 (garagem, lavandaria superseded 2026-12-17: AT1 + AP1; cozinha see below);
     sala, quartos, hall → AT1 + AP1; AP3 (6,25 m²) only in the sala, by the heat source; closet counted with quarto 1.
     Wall area = perimeter × 2,50, no deduction for openings (except the sala). TV totals: AT1 97,27; AT2 54,62; AP1
     226,31; AP2 99,65; AP3 6,25; AP4 47,81; AC1 45,92 m²; perimeter 148,50 m. In an open sala/cozinha the whole room
     is taken hydrophobic in the Vila Real v1 (kitchen zone to confirm). Consistent with the H1 / F rule above.
     (superseded 2026-12-17, see registo: the "whole open room hydrophobic" v1 and "cozinha → AT2 + AP2" are replaced by
     the rule below.)
   - **Where hydrophobic goes (user 2026-12-17)**: "o pladur hidrófugo é utilizado nas paredes das cozinhas onde tem
     instalações hidráulicas e nas casas de banho". Engine (commit 96b1cc6): the worktop is read from the drawing
     (`de_desenhos.bancadas_do_desenho`: stroke 0,50–0,70 m in front of a wall face, ≥ 1 m, appliance edges — sink,
     hob — in the band; dimension lines ignored); in a COZINHA the worktop's whole wall takes AP2, the other walls AP1,
     the ceiling AT1 (C2503 had the kitchen AT2 + AP2); no worktop read → every kitchen wall AP2 + note to confirm. Map
     sheet 1 draws the plumbing wall in green. JSON `mapa_quantidades.regras`: I.S. AT2 + AP4; COZINHA teto AT1, paredes
     AP1, paredes_hidraulicas AP2; LAVANDARIA|GARAGEM AT2 + AP2 (superseded 2026-12-17, see registo: now AT1 + AP1); the rest AT1 + AP1 (pantry / ironing / technical
     rooms no longer hydrophobic — that was our own extension). Vila Real: worktop with sink and hob on the 4,55 m wall
     next to the lavandaria → SALA/COZINHA AT1 36,40 m², AP1 51,04 m², AP2 11,38 m²; house AT2 + AP2 145,81 → 58,37 m².
     OUR readings: (a) bathrooms = hydrophobic ceiling and walls, walls finished in ceramic (AP4, as C2503) — confirmed 2026-12-17 «Sim, hidrófuga» (see below);
     (b) only kitchen WALLS, not its ceiling (user said "paredes") — confirmed 2026-12-17 «Sim, AT1»; (c) ~~lavandaria and garagem kept AT2 + AP2 as C2503~~
     (closed 2026-12-17, see below).
   - **Lavandaria and garagem (user 2026-12-17)**: asked «Lavandaria e garagem ficam todas em hidrófugo, ou só nas
     paredes com água?», the user answered "Para já mantem só nas casas de banho e na cozinha nas paredes com àgua
     apenas". So hydrophobic board ONLY in the bathrooms and on the kitchen walls with water; lavandaria and garagem are
     normal board **AT1 + AP1** (C2503's AT2 + AP2 for them superseded 2026-12-17, see registo). "Para já" = for now, may
     change later. Engine commit 52c956e: `regras` I.S. AT2 + AP4; COZINHA AT1 / AP1 / paredes_hidraulicas AP2; the rest
     AT1 + AP1. Vila Real: AT1 103,30, AT2 9,80, AP1 281,12, AP2 11,38, AP4 43,63 m²; hydrophobic AT2 + AP2 = 21,18 m²
     (was 58,37 earlier on 2026-12-17, 145,81 before). Still open (ours): (a) and (b) above.
   - **Kitchen ceiling (user 2026-12-17)**: asked «O teto da cozinha fica em gesso cartonado normal (AT1), ou também em
     hidrófugo?», the user answered "Sim, AT1": reading (b) is **confirmed**, the kitchen ceiling is normal board AT1
     (C2503's AT2 superseded, see registo). Still open (ours): (a) bathroom walls hydrophobic board under the ceramic
     (AP4) (closed 2026-12-17, see next); which kitchen walls have water (read from the worktop).
   - **Bathroom walls (user 2026-12-17)**: asked «As paredes das casas de banho levam placa hidrófuga por baixo do
     cerâmico, ou outra base (por exemplo, placa cimentícia)?», the user answered "Sim, hidrófuga": reading (a) is
     **confirmed**, ceramic (AP4) on hydrophobic gypsum board; ceiling AT2 hydrophobic. Quantities map (engine commit
     c65b419): AP4 per bathroom as C2503, plus a TOTAL «HIDRÓFUGO PAREDES» = AP2 + AP4 (Vila Real 11,38 + 43,63 =
     55,02 m²; AT2 9,80 m²). Only still open: which kitchen walls have water (read from the worktop).
   - **Wall board: order value vs value really used (user 2026-12-17)**: «há um valor de encomenda […] mas retirando os
     vãos (janelas e portas) passar a ser menor ou seja o valor que realmente vamos gastar na construção». Two values:
     the **order value** (encomenda) = perimeter × pé direito, openings NOT deducted (as C2503) — what is bought; and the
     value **really used** = the same less the doors and windows. Engine (commit ebe18b0): each room's wall codes also
     show «<code> SEM VÃOS» (order area less the model's rough openings, finished floor to pé direito; an interior wall's
     opening comes off the rooms on both sides; a kitchen opening on the worktop's wall comes off AP2), totals per code and
     «HIDRÓFUGO SEM VÃOS»; opening reveals (remates) not included. Vila Real: AP1 281,12 → 226,59; AP2 11,38 → 7,74;
     AP4 43,63 → 37,13; hydrophobic wall board 55,02 → 44,87 m². Order from the first value, cost and use from the second.

## 5. Floors and ceilings
- **Floor finish per room** (confirmed 2026-10-22): "a pessoa pode aplicar pavimento que desejar na divisão que desejar e
  não ter que aplicar ou cerâmico ou vinil na casa toda" — usually **vinyl plank**.
  - **Interior doors**: the floor is **continuous under the door** ("Sim, contínuo", 2026-11-09); where the finish
    changes between rooms, the change under the door leaf is our inference (not stated). Exterior threshold: open (Q23).
- **Ground floor** (2026-10-09, "when is just one floor"): **vinyl straight on the foundation base** — the DiscoverCasa
  base (TV: "Pavimento sobre a nossa base de fundação", 2026-10-15 — not the architect's slab on void formers). The base
  itself: "base de fundação eu explicarei mais tarde" (2026-10-13, promise); "uma laje representativa para já não tem
  mal" (2026-10-20 night). (The Sobral drawings' build-up — microcimento, betonilha, XPS 6 cm, geotêxtil, massame 15 cm,
  filme, betão de limpeza 5 cm, brita 30 cm — is not the method, Sobral `revisao-tecnica.md` #24.) ⚠ Level of the base vs
  the outside ground / deck (TV deck 117,48, floor 117,50; rule ≥ 150 mm, `construcao-madeira.md` §2) — TV #5.
- **Two storeys**: "emtermos de paredes nada muda" (2026-10-20 night) — wall modules the same on both storeys.
- **Floor between storeys** (confirmed 2026-10-09 / 10-13 / 10-15): joists **22×7,5** on edge at **≈ 0,61** (0,50 over
  ≈ 4,8 m free spans, 0,466 beside the stair — 3_Vigamento, §2a) → **11×7,5 laid flat, perpendicular, at 60 cm centre
  to centre** ("vai com 11x7,5 a 60 cm de distância"; "sao medidos em eixo"; ≈ 1,7 m per m²) → **100 mm mineral wool
  between the joists** ("fica entre as vigas e sim já o tinhamos definido") → **OSB 22** → vinyl. Depth ≈ 220 + 75 + 22
  + vinyl. Sometimes glulam joists, sometimes exposed ("you can see them on the roof"). The wool's height in the bay:
  OPEN (model: on the false ceiling below). A board / layer under the vinyl on the OSB: not said.
  - **Large rooms with no wall below**: "leva o teto falso e o vigamento normal de 22x7,5 e 11x7,5 nada muda"
    (2026-10-15, Sobral living room) — no special beam. ⚠ Long free spans (Sobral Tipo 1 ≈ 4,7 m) at ≈ 0,61 are marginal
    in deflection → 0,50 as in §2a (asked for Sobral) — engineer (Sobral `revisao-tecnica.md` #6).
  - **Upper walls stand on the floor OSB 22** ("sim", 2026-10-15) — platform framing; check a joist or batten under
    every loaded upper wall (engineer).
  - **No rim joist** at the joist ends ("não", 2026-10-15); what closes the joist bays at the façade: OPEN (Sobral #24).
- **Ceilings — teto falso** (confirmed 2026-09-30 / 10-09, photos `fontes/fotos-teto-cobertura/2_…`, products
  `fontes/produtos-teto/`): flat at the level of the amarração (it does not follow the roof); **steel** ("steel those are
  the ones we use" — was "aluminium" earlier, 2026-10-09):
  1. **Cantoneiras 3 × 3 cm** screwed round the perimeter of each room, fixed 3 m bars (Leroy Merlin ref. 15953000
     "Perfil cantoneira 30x30x0,5 mm 3 mm Pertecno", 1,39 € on 2026-10-09);
  2. **Calhas / réguas de suspensão** — notched strips fixed **vertically** to the ceiling beams (under a floor: to the
     joists);
  3. **Perfis de teto** hung on the réguas, resting on the cantoneira at the walls; Pladur (or wood) below;
  4. **Perforated angle** "only on hard corners" = outside corners ("yes that is what i mean"); what it does (hanger or
     corner bead): OPEN.
  Assumed: perfil 47×17 (~~at 0,40~~ superseded 2026-12-15, see registo: 0,50 from C2503, below), régua model and
  length, bar lengths.
  - **Profile spacing and rows (source: company quantities map C2503, Torres Vedras, measured 2026-12-15)**: rows of
    perfis de teto (MT) **0,50 apart**, the first by the wall, then every 0,50 to the far wall (garage 11 rows, quarto 3
    8, quarto 2 7, hall 5, I.S. 5). **CS (calhas de suspensão) = one per profile at every ceiling beam it crosses**
    (each CS 0,16 m; TV 347 units, 55,52 m). Check: TV model with 0,50 gives 321,37 m of profiles vs 321,35 m in the map
    (MT 112 units + margin 6 = 321,35 m); CS 342 vs 347. Standard `tetos.perfis.espacamento` 0,40 → 0,50 (assumption
    replaced by evidence). ~~OPEN: bar length bought — the sala/cozinha counts 50 MT units for 17 rows of 7,19 m (≈ 3
    per row) while the bedrooms count 1 unit per row of 3,68 m: 3 m? 4 m bars?~~ (answered 2026-12-17, see registo)
  - **Profile bars are 3 m (user 2026-12-17: «Barras de 3 m»)** — the same length as the 30×30 cantoneira bars. So the
    C2503 MT "UNID." are rows, not bars: a 3,38–3,70 m row needs more than one 3 m bar, and C2503 under-counts bars for
    rows over 3 m (ours, from the answer). **Engine (2026-12-17, commit 2443724)**: the quantities map buys the profiles
    as "barra 3 m" from a cutting plan of the whole house: per row, whole 3 m bars + the rest; the rests are packed into
    bars (offcuts reused in any room); margin 5 % on the bars; the Listagem de material buys the same number; a third
    sheet of the map shows the bar patterns, each room's pieces and the joints on the plan. Code:
    `ferramentas/documentos/gerar.py` `plano_perfis`, `ferramentas/modelo/corte.py` `pecas_fiada`,
    `sistema_construtivo.json` `tetos.perfis` (`unidade` "barra 3 m", `comprimento_unidade_m` 3.0, `peca_min_m` 0.30).
    **Our assumptions, to confirm with the user**: shortest end piece at a joint 0,30 m (a shorter rest takes length from
    the last whole bar: 3,10 m → 2,80 + 0,30); neighbouring rows alternate the side of the short piece so joints do not
    line up; the 0,30 m shortest end piece and the 5 % margin on the bars are still ours, to confirm.
    **Joint method — ANSWERED 2026-12-17 (user: «Com peça de união»)**: the profiles of one row are joined with a union
    piece (peça de união), not overlapped, so a joint uses no extra profile length. Built from it (commit 0c84bbe): the
    cutting plan's joints are counted as union pieces — quantities map sheet 2 total «UNIÕES MT», sheet 3 legend
    «Emenda com peça de união»; the Listagem de material has a line «Peças de união de perfis de teto» (one per joint;
    Vila Real 45) with product code TETO-UNIAO (`ferramentas/documentos/codigos.py`, `orcamentacao/ligacoes.json`; NOT yet
    linked to a Hub material, so no price in the Orçamentação yet); `sistema_construtivo.json` `tetos.perfis.uniao`.
    The Orçamentação now prices the profiles (TETO-PERFIL) from the 3 m bars bought (cutting plan + 5 %) × 3 m, like the
    perimeter angle, instead of metres + 5 % (Vila Real: 91 bars = 273 m instead of 235,65 × 1,05 ≈ 247 m). Open (ours):
    the union piece's model/product (Hub material to link).
  - **Hidden roof on 22×7,5 — the ceiling below the ring** (confirmed 2026-10-21): "Sim como já te tinha explicado nos
    chats anteriores os tetos falsos ficam presos as vigas de 22x7,5 através dos perfis de teto e das calhas de suspensão
    que até cheguei a mandar foto delas" (model suspension 0,1185 under the beams, `tetos.suspensao.folga`).
  - The false ceiling comes with the roof (§6).
  - **On the screen the false ceiling is smooth** (2026-10-30): "O teto falso dá para ver as linhas, numa obra real isso
    não se vê portanto faz com que seja liso também" → the boards' faces only, no joint lines or profiles drawn (a real
    ceiling's joints are taped and filled). ⚠ (ours) A continuous Pladur ceiling still wants movement / control joints
    on long runs and at changes of the structure (maker's rule, general practice) — not shown; per house.

## 6. Roof — structure and sandwich panels
Structure (confirmed 2026-09-30 / 10-09; photos `fontes/fotos-teto-cobertura/1_`, `3_`, `4_`):
1. **Vigas de amarração** 110×75 on the exterior walls all round (hidden roof: the inner ring, §2).
2. **Vigas de apoio ao teto 22×7,5** of casquinha branca, **1 m apart** (3_Vigamento 0,989; glulam 20×10 at 1,02 where
   the ceiling is à vista), "sempre inseridos no sentido da cobertura" = down the slope, eave wall to eave wall, on the
   amarração and the afinação interior — "always follow this logic unless told otherwise" (2026-10-09). Loads on
   interior walls: "if there is a decharge or a high load it is discharged on the wall entirely and not only on one
   structural beam"; they bear on the interior walls they cross (2026-10-19, §2). **Maximum free span 8 m**: "O nosso
   limite é precisamente 8 metros portanto tranquilo, nós sabemos que assim não irá ceder" (2026-10-15); past 8 m TV used
   glulam 20×10 at 0,915 (§2 table). ⚠ A rough EC5 check puts 8 m with the roof on prumos at the bending limit and the
   long-term sag over the usual limits → engineer per house (TV `revisao-tecnica.md` #6).
3. **Prumos** (vertical posts) standing on the ceiling beams, screwed to the purlins, "para dar a inclinação pretendida
   ao teto" (the roof slope; the ceiling is flat); one on every ceiling beam under every purlin ("the prumos are right").
   Section: assumed 110×75 — OPEN.
4. **Vigas de apoio à cobertura** (purlins / madres) 110×75 parallel to the ridge on the prumos, "que dão a inclinação
   da cobertura"; the panels are fixed to them; ≤ 1,2 m apart (Sobral 4 per slope; 3_Vigamento 0,89). Hidden roof (TV):
   on edge at ≈ 1,26 (§2 table).
5. **Gable ends (empenas)**: a framed triangle standing on the tie beam ("its fine like that", Sobral).

### Covering — always a sandwich panel
- **Always sandwich panel; telha only at a client's request** (confirmed 2026-10-21): "Nós usamos sempre painel sandwich
  a não ser que seja um pedido do cliente não usar painel sandwich e usar telha por exemplo mas para já vamos deixar no
  DiscovercasaBuilder apenas o painel sandwich como opção". A tiled house roof (later) needs its own build-up: tile
  battens + counter-battens, a sub-roof, the tile's slope (clay ≥ ≈ 30 % without a continuous sub-roof), its weight on
  the structure — OPEN.
- **Exposed roof (cobertura à vista)**:
  - **No trim along the gables (user 2026-11-06, BYH team test)**: on exposed (not hidden) roofs there is no metal or
    roof-coloured piece along the gable ends ("testeiras dos triângulos") — "isso não acontece"; the user said it could
    be removed at once ("podes já tirar"), before the rest of the roof information. The configurator and the engine
    (`camadas.py` "Remate lateral") placed one; removed 2026-11-06. Supersedes the 2026-10-29 wording in
    `sistema_construtivo.json` `cobertura.remates._doc` ("remates laterais (empenas)" in the roof colour; JSON already
    corrected 2026-11-06) and the "remate lateral of the gables" in the roof-colour rule below.
  - **Panel = Munditelha® (Mundiperfil)** (confirmed 2026-10-22): "Sim exatamente, utilizamos o munditelha da mundiperfil
    tal como no segundo screenshot" — "PAINEL COBERTURA EM POLIURETANO (PUR ou PIR) — PAINEL MUNDITELHA® (Com chapa de Aço
    ou Alumínio lacada) — ESPESSURAS MÉDIAS: 40 - 60 mm", useful width **1000**, wave pitch **200**, relief **45** (mm),
    CE. **Colour: the maker's original** — "Mais uma vez quero a cor original do painel de sandwich(mundiperfil painel
    sandwich) e não cinzenta a cobertura" (2026-10-29; the dark grey / RAL 7016 default superseded 2026-10-29, see
    registo; **RAL 8004 confirmed 2026-10-30**: "é o ral 8004 … o cinzento foi apenas para sobral" — the screen uses
    #8F4E35 (was #9A4F33, ours); the Mundiperfil's own reference name / the exact shade of a "cor telha" panel: not
    said; **Sobral Tipo 1 keeps its own "dark grey"**, user 2026-09-24 — a project fact, `Construção Sobral/CLAUDE.md`).
    Panels are 1 m wide, any length ("Comprimento do painel é váriavel a largura é de um metro"), and interlock side to side
    ("nós encaixamos um painel no outro, eles já são produzidos de forma a isto ser possível") — 2026-10-30.
    Thickness (40 provisional), PUR / PIR, steel / aluminium: OPEN — **2026-10-30 (later still) "usamos os de 80mm"** (said
    of the 5-ondas hidden panel, §6): whether it also covers the Munditelha is AMBIGUOUS and **asked** (the sheet quotes
    "espessuras médias 40 - 60 mm", so 80 would be outside it; JSON `cobertura.painel.nucleo` 0,04 left as it is, "a
    confirmar"); from
    the data sheet still to read: minimum slope, purlin span, overhang. Model change: JSON `cobertura.painel` relief
    0,035 → 0,045, pitch 0,35 → 0,20. (Draft list "Cobertura à vista": tile-effect panel, ridge piece, sealing tape,
    remates, Turbosharp 6×160, external gutter and downpipes. TV's architect also named Mundiperfil.)
  - **Minimum slope 15 %** (≈ 8,5°; confirmed 2026-10-21): "A inclinação mínima da cobertura à vista é 15 %." — exposed
    roofs only; above it the client's choice by the look ("Depende do aspeto que o cliente queira"). A laró / rincão at a
    90° corner falls at 15 ÷ √2 ≈ 10,6 % (≈ 6,1°) — the panel's minimum on its face and the laró pieces at ≈ 10,6 % are
    the maker's to confirm (ours). A design at exactly the minimum keeps no margin (ours). Configurator: slope in % (15 %
    default, up to 100 %), degrees shown beside.
  - **Rectangle: 2 águas with empenas** — "por regra geral definir o de 2 águas" (2026-10-21). **L / T / U: "várias
    águas"** usually — "nas casas em T,L ou U normalmente usamos várias águas penso que seja a forma mais fácil de ajustar
    os nossos telhados aos diferentes shapes" (2026-10-21); "Nas casas com cobertura á vista é que normalmente fazemos
    duas ou mais águas pelo aspeto tradicional" (2026-10-28) — exposed roofs are the less common case (Hidden roof below).
    Configurator options now (2026-10-28, "Deixa duas águas e
    várias águas apenas com empenas á vista"): rectangle — Escondida · "Duas águas, com empenas à vista"; L / T / U —
    Escondida · "Duas águas, com empenas à vista" ("Quero também com duas águas e depois várias águas", 2026-10-27) ·
    "Várias águas, com empenas à vista" (= the engine's **misto**: main body hipped, wings' ends gables — ours, not
    objected). Removed 2026-10-28: "Quatro águas, sem empenas à vista" (4 águas was offered as an option 2026-10-21 —
    "podemos dar a opção de escolha … sendo que 4 águas fica mais dispendioso não?") and "Várias águas, sem empenas à
    vista"; the engine keeps `quatro_aguas`, not offered. **Misto kept** — told that on his U it is asymmetric (one arm
    hipped as a pyramid, the other gabled): "Tranquilo depois se necessário removemos essa opção" (2026-10-28) — confirmed
    for now. Still OPEN (ours, not asked): "duas águas" on an L as one ridge / two planes (his "Sim é de duas águas" for
    TV's L hidden roof) and a cross-gabled "várias águas" without rincões → ask with the cards' images if misto is
    removed; the default card on an L / T / U (the configurator opens on Escondida). Sobral = his
    exposed-roof example (Tipo 1, two águas with empenas at 26,4°, `Construção Sobral/CLAUDE.md`).
  - Our opinion given 2026-10-21 (hip roof on L / T / U, with cautions: laró slope ÷ √2, bias-cut panels ≈ +10–15 %, the
    ridge rising with the width) → "Obrigado pelo insight depois grava junto com uma lista de insights" (`insights.md`);
    on the ridge height: "Isso é tranquilo, don´t worry mas anota na mesma" (check the cércea per house — ours).
  - **Beirado (eaves overhang)**: 0,25 (as Sobral) = the default — "Sim pode ficar mas lá está isso vai depender de
    outras condicionantes e do que o cliente desejar mas podes usar isso como default" (2026-10-21); **range 0,20–0,50** —
    minimum "O mínimo de beirado possível é 20 cm" (2026-10-22); **maximum 0,50** (confirmed 2026-10-28, after our point
    that at 0,55 a rincão's tail runs ≈ 0,8 m free): "Beirado vamos definir um máximo de 50 cm se vires que é problemático
    em algum dos modelos podemos dimnuir nesse modelo" → a lower maximum per house / model allowed when a model shows a
    problem (the 0,55 of 2026-10-22 "o máximo é 55cm" superseded 2026-10-28, see registo). At 0,50 the rincão / laró tail
    ≈ 0,50 × √2 ≈ 0,71 (ours, arithmetic). Verge overhang 0,12 (Sobral, as drawn; JSON `cobertura.empena` kept for older models)
    **superseded 2026-10-29 night for the configurator: verges overhang as much as the eaves** (ours — his rule: "o beirado
    do triângulo nao coincide com o beirado da outra cobertura... não vais ter dois telhados desalinhados um com o outro
    ainda por cima quando a água de um deles é escoada pela caleira do outro" — where a gable meets a wing's eave both
    edges end in one corner at one height; asked as B3); measured from the frame or the façade: OPEN; 0,50 = a panel
    cantilever → Munditelha's table.
  - **Where a wing opens into the body**: "normalmente nós utilizamos um estribo de asa externa que é neste caso onde as
    vigas da cobertura realizam a sua descarga" (2026-10-22) → **external-flange joist hangers** (as Esteba "estribo alas
    exteriores tipo B", galvanised, U seat, two outward flanges); fixed to **the header along the open side, wall to
    wall** — "Prendem-se as vigas laranja" (2026-10-28, on the sketch `configurador/docs/juncao_ala_estribos.svg`, glulam
    20×10 "viga de bordadura") — confirmed. Header section and end bearings: ours, per house. ⚠ Under 22×7,5 beams a
    200-deep header is shallower than what it carries (≥ the beam depth and the hanger height, `construcao-madeira.md`
    §6); each end is a point load on the module → posts to the base, no module joint there; past ≈ 4 m of opening the
    200×100 looks over-stressed → engineer. Hangers: every hole nailed, seat = beam width, height ≥ ≈ 0,6 × beam.
    Told 2026-10-28; he asked "Porque razão? Explica-me melhor por favor" → explained in the reply the same day; his
    answer: OPEN. The rule stays ours: at least as deep as the beams it carries, posts to the base under its ends, sized
    per span (engineer).
  - **The false ceiling comes with the roof**: "Quando se aplica a cobertura automaticamente o teto falso já entra também"
    (2026-10-22) — flat, under an exposed roof too.
  - **No gap between roof and walls**: "há um gap que fica visível entre o telhado e as paredes que não quero que esteja
    assim porque não corresponde à realidade" (2026-10-22). How the eaves line is closed (cladding to the panel, a comb
    filler, a vent with mesh): OPEN.
  - **Gutters, downpipes and trims must show**: "faltam calheiras, tubos de queda e esses elementos" (2026-10-28) →
    exterior gutter on every eave, 2 downpipes per run 0,30 from its ends (2026-10-30: one on a run ≤ 4,0 m — ours, from
    his "dois tubos por caleira a não ser que a caleira seja pequena", said of the hidden gutter), ridge and rincão caps, caleiras de laró, verge
    trims, abutment flashings; gutter 125×90 and downpipes 80 mm assumed; on the façade outside or inside the cladding on
    exposed roofs: OPEN. **Every downpipe joined to its gutter** — "os tubos de queda não estão conectados as caldeiras"
    (2026-10-28, a fault; "caldeiras" read as the gutters) → fixed: a piece from the outlet in the gutter's bottom down and
    back to the pipe (a swan-neck — ours).
  - **Ridge caps lie on the panels — "coladas"** (confirmed 2026-10-28): "As cumeeiras qaundo estão a vista estão pousada
    na cobertura e tem um gap entre elas e a cobertura, outro erro que não faz sentido tu sabes que elas estão "coladas" à
    cobertura" → folded down both slopes, lying on the panels; the same for the rincão caps, the hidden roof's ridge cap
    and the abutment flashings (ours). ⚠ "Coladas" to the eye, but under the cap a profile closure / filler on the ribs,
    sealed (CM §4) — the gap he saw was a drawing fault, the filler is not a gap.
  - ⚠ Hip / multi-água framing (ours): "beams down the slope, eave wall to eave wall" cannot hold on every face of a hip
    roof, and on an L / T / U the beams turn in each wing — the engine's answers (2026-10-28, after his U review: "parecem
    haver vigas em falta e nas junções umas vigas +assam em cima das outras" — faults confirmed): under a wing crossing its
    parent the beams run down the wing's slopes, a header on the open side; where purlins run with the beams below (hip
    end, a narrower wing's end, a crossed body's slope) they lie on the beam lines, prumos ≤ 1 m along the beam, joints
    over a prumo, a ceiling beam right under the top purlin; every purlin stops against the side of the rincão / laró
    member, **fixed with estribos** (hangers) — "estribos." (2026-10-28, answering how the purlin ends are fixed) —
    confirmed (the product, skewed / sloped or square with a bevelled end: OPEN, ours — `construcao-madeira.md` §6);
    rincões / larós meeting at a point are mitred on the bisector, the purlins cut on the skew against their side
    (2026-10-29 night — "no máximo podemos cortar a vigas com a diagonal necessária"); a rincão / laró foot sits on the
    ceiling beams and runs free over the overhang (≈ beirado × √2); a beam just past a rincão's top carries it, a prumo
    under the apex; one prumo per place. Also: bias-cut panels leave the PUR core exposed (sealed, closures); a downpipe
    at every laró foot. How the company frames these: OPEN (with a sketch).
  - **Review 4 (2026-10-29, on "duas águas" and "várias águas"; faults confirmed, his words in the registo)**: "junto as
    cumeeiras as vigas não encaixam nas cumeeiras estão simplesmente retas e próximas das cumeeiras o que não é
    suposto"; "as vigas que dão a inclinação que se encontram na vertical apenas tem uma viga pousada a metade da sua
    largura e a viga nem encaixa totalmente nessa peça vertical"; "vigas a sobreporem-se umas as outras nos cantos do
    triângulo da empena"; "Revê isso mais uma vez". The engine's answers (ours): **the two top purlins of a ridge run up
    to the ridge line and meet there** (the pair is the ridge, 1 mm apart; was 0,05 off it — the "0,10 gap"
    superseded 2026-10-29 for exposed roofs, see registo); **every prumo turned with the beam it stands on** (75 across
    the beam, 110 along it) and its top cut to the underside of the member above (purlin plane / hip-valley line); none
    past a beam's end; a beam each under the two top purlins of a body's zone; **an empena starts past the eave purlin**
    and any hip / valley member at its foot, framed only where a plate and a top plate fit, a wedge packing ("Calço da
    empena") on the edge beam, the panel at its full width (the cladding runs to the corner); a lower wing's purlins run
    on over the first beam under the higher body's gable (they hung 0,86 free). Audit `auditar_cobertura.py` now checks
    the empenas' members and prumos past a beam's edge: 0 clashes. ⚠ (ours, OPEN) What he means by "encaixam" as a
    joint — two purlins butted and screwed, bevelled, lapped, or a ridge piece — is not said (the rulebook E5 says no
    ridge beam; TV D2503's hidden roof keeps its ridge pair 0,10 apart, as built — a different roof) → ask with a
    sketch before detailing it.
  - **Review 6 (2026-10-29 night, an L in the three roofs; his words in the registo)**: (a) **Flashings and caps in the
    roof colour — a rule**: "aquelas proteções das cumeeiras que têm de ser da cor da cobertura"; the dark grey round the
    gable "não é suposto" → cumeeira, rincão, laró, remate lateral of the gables (superseded 2026-11-06, see registo: no gable trim), encosto and remate de topo in the
    panel's colour (JSON material "Remate cor da cobertura" #8F4E35 since 2026-10-30, was #9A4F33; were RAL 7016); the RAL
    = the Munditelha's: **RAL 8004, confirmed 2026-10-30** ("é o ral 8004"); the flashing pieces Mundiperfil makes: OPEN, B2. Two caps meeting at an angle overlap (0,20 over the node) — "não unida a outra proteção" (a fault,
    the circled zone). (b) **Eave edges coincide**: a gable's verge and the neighbouring wing's eave end in one corner at
    one height (verges = eaves, ours — see Beirado above). (c) **Eave gutters: one per straight run, mitred at the
    corners** (each eave piece had been its own gutter — "umas caleiras todas bugadas"); gutter model / size / colour
    (125 × 90, dark grey: ours) → C1. (d) **Gaps between timber members cannot stay** — "no máximo podemos cortar a vigas
    com a diagonal necessária para encaixar as vigas umas na outras mas desta forma não pode ficar" → purlins cut on the
    skew against the side of a hip / valley member (still fixed with estribos, "estribos.", 2026-10-28 — the hanger's
    geometry, skewed or square on a bevelled end, is the open part), hip / valley members mitred where they meet (ours:
    A2); `auditar_cobertura.py --formas`: 0 clashes. All other roof questions: the questionnaire A1–E8 (spec §13 Roofs,
    log 2026-10-29 night) — asked, **unanswered**.
- **Hidden roof (cobertura escondida)** — "Cobertura é escondida pelas paredes da casa"; on the DiscoverCasa timber
  structure ("Cobertura sem estar a vista sobre a nossa estrutura de madeira", 2026-10-15 — not the architect's steel
  "madres ómega"). Draft list: 5-rib panel 80 mm (1 m useful), ridge, sealing tape, Turbosharp 6×160; hidden gutter in
  aluminium tile-colour panel 80 cm + self-tapping screws, sealing tape, liquid membrane, Flexiband, rivets, outlets;
  flashings + downpipe. Which panel TV used (maker, minimum slope): OPEN.
  - **Hidden roofs are the usual roof, in ONE água where it works — the best solution per house, not a pattern**
    (confirmed 2026-10-28): "Aqui depende do caso, nós tentamos sempre só fazer uma água e sempre coberturas ocultas até
    porque hoje em dia já não se usa tanto telhados"; on his U (a short middle part between the arms) "fariamos apenas uma
    água para a cobertura toda"; "Não quero que assumas um padrão mas sim a solução mais eficaz e inteligente para cada
    caso". How the engine chooses (ours, built 2026-10-28, `para_construtor.cobertura_escondida`): ONE slope falling across
    the ceiling beams to the side where every strip ends on one straight line (one straight gutter), each strip's panels in
    one length up to its own high wall, a top flashing ("remate de topo") against the high parapet instead of a ridge; TWO
    slopes (ridge mid main block, every slope ≥ 1 m) only when one slope's panels would be longer than the panel's maximum
    (JSON `cobertura.painel_oculto.comprimento_max` **15,0 — his, 2026-10-30 later: "afinal o máximo do painel é 15
    metros"** (first "acredita que o máximo de comprimento seja 25 metros", corrected minutes later); was 13,5, ours, a
    truck's length — superseded; 2026-10-30 earlier "Comprimento do painel é váriavel", 1 m wide, panels interlock) or no side
    is straight; the house still turned so the beams span the shorter depth. His U 18,95 × 12,65: one slope, parapet
    3,82; 9 shapes audited: 8 in one slope, a 14 × 14 square in two. Which façade takes the gutter when both are
    straight (a rectangle): south by default (ours) — the client chooses ("Podes deixar o cliente escolher",
    2026-10-29; configurator step 5, `cobertura.lado_caleira`, spec §8), per project **PO Q14**. This supersedes, for every configured house, the
    2026-10-28 morning reading below. ⚠ (ours) One água puts the whole roof's water in ONE gutter → downpipes sized for the
    whole area (≈ 1 cm² per m²: two 80×35 cavity pipes ≈ 26 cm² each serve ≈ 50 m², far less than his U — superseded 2026-10-30 later still: the pipe is 100 × 50, see below) — more pipes
    or a deeper recess, and the overflow matters more (one blocked outlet floods the whole gutter); the parapet grows
    with the whole run (U 3,82 vs TV 3,49: longer studs, a taller cantilever above the ring, the cércea, more cladding,
    price); at the high wall only a few cm of parapet stand above the panels (TV at the ridge ≈ 7 cm; the engine's
    `platibanda.folga` 0,05) along its whole length → the remate de topo runs up the parapet and
    under the chapéu's inner leg, a closure under it; panels up to 15 m (13,5 until 2026-10-30): steel-skin expansion
    (≈ 10–12 mm on a dark 12 m panel, ≈ 13–15 mm on 15 m) and the maker's fixing rules (data sheet below).
  - **Name on the client's screen: "Oculta"** (2026-10-29): "muda o nome para este termo "Oculta" em vez de escondida,
    sendo que ambas são a mesma coisa mas é para ficar mais profissional no online builder" → the screen says "Oculta"
    (roof cards, texts); the engine, the JSON and saved designs keep `escondida` (ours); the docs may say either — same
    roof. Docs of 2026-10-28 and earlier say "escondida" (not rewritten).
  - **Gutter only on the low side of a one-água roof** (2026-10-29, a fault: a "caleira" drawn on the high side): "como
    neste caso só tem uma água nós apenas precisamos de ter caleiras no lado para o qual o painel fica inclinado, não faz
    sentido ter no lado que fica mais alta a cobertura" (**again 2026-10-29 night, screenshot 1: "as caleiras na parte
    mais alta da cobertura oculta continuam lá"** — a repeat; our fix was only to recolour the remate de topo to the
    panel's colour, so it may still read as a gutter → E3) → the high side has none; there (ours) the "remate de topo" lies
    on the panels down the slope (10 cm) with a short leg up the parapet under the chapéu, as a flashing, not a gutter
    (**how DiscoverCasa closes the panels' top end — 2026-10-30: "vou-te fornecer uma imagem que demonstra como fechamos
    a ponta dos painéis, mas leva uma placa impermeável basicamente que drobra e leva o remate em metal"** = a waterproof
    sheet / board that folds and a metal flashing over it. **Image received 2026-10-30 (later)** —
    `configurador/docs/revisao/2026-10-30_remate_topo_paineis.png`, "Já te mandei foto do pormenor que fica no topo dos
    painéis e sim está bem": a CAD section of the covering on battens rising to the parapet, a magenta metal flashing
    running from the parapet's face (under the chapéu) down onto the covering; built (JSON `cobertura.remate_topo`,
    sizes read from the detail, ours: ≈ 0,12 up, ≈ 0,20 over the panels): a waterproof sheet folded from the panels up
    the parapet face, the metal flashing over it, the chapéu on top. Not shown / not said: the "placa" as board vs
    membrane (JSON "Membrana de topo" — ours), the fold's exact height, the fixing of the flashing, the sealant at its
    lower edge, a drip; the image shows no labelled sheet — "OPEN: product, not geometry"; the old flat 12 cm shelf + 10
    cm upstand is superseded 2026-10-30 later); the two sides along the slope: no gutter, the parapet's roof
    side clad (ours — confirm). **One continuous gutter along a straight low wall** for strips side by side (one fall,
    outlets at its ends as D2503 — no end caps, lining plate or paired downpipes in the middle: "uma peça aleatória no
    meio das caleiras", 2026-10-29); **downpipes: two per gutter unless the gutter is small** — his answer 2026-10-30:
    "Normalmente 10cm de bocal mas pode ser maior dependendo da zona, isso depende da inclinação e da dimensão da cobertura
    mas vamos com dois tubos por caleira a nao ser que a caleira seja pequena" (built: bocal 0,10, 2 per gutter, 1 on a
    gutter ≤ 4,0 m — "pequena" ours; JSON `caleira_oculta.tubo` / `caleira_pequena`; **the 37 m² per pipe rule is dropped**
    — it was TV as built, 2 for the ≈ 74 m² north gutter, at the ends, JSON `area_max_m2` 37, was 50 the same day,
    superseded 2026-10-30, see registo). What the 10 cm measures (the hole's / bocal's diameter? its length?), the type and
    what "maior" depends on (zone, slope, roof size): OPEN (the size part superseded 2026-10-30 later, below). ⚠ (ours, `insights.md` 2026-10-30) a one-água gutter takes
    the whole roof: 2 pipes on 175 m² is ≈ 87 m² each, while the cavity pipe is 80 mm × the ripado's depth (≈ 80×35 ≈
    28 cm² → ≈ 28 m² at 1 cm² per m²; `construcao-madeira.md` §4: "a 35 mm cavity rarely gives enough without a local
    recess") and a bocal of 10 cm is wider than the 80 mm pipe it feeds → the pipe, not the bocal, limits.
    **Answered 2026-10-30 (later)** to that point: "então usa o bocal ideal para esse tubo e distribui como achares melhor"
    → the outlet = the pipe's section (80 × 35 then; **100 × 50 since 2026-10-30 later still**, below — the 10 cm is
    "normally", not for a cavity pipe); the number and places
    of the downpipes are ours to decide: 2 per gutter, one on a gutter ≤ 4,0 m ("sim está bem" — "caleira pequena" is
    now his OK, 4,0 m ours), more than 2 on a long / big gutter, evenly spaced, for ≈ 1 cm² of pipe per m² drained
    (general practice, ours — JSON `tubo.m2_por_cm2` 1,0; his L's hidden roof 196 m² → 7 pipes on the hidden gutter
    with the 80 × 35 pipe, **4 with the 100 × 50**).
  - **Downpipe section 100 × 50 (inside the cladding) — his answer 2026-10-30 (later still)** to our suggestion of a
    bigger pipe: "1. Sim usa de 100x50" (our point 1: the 80 × 35 pipe drains only ≈ 28 m², 7 pipes on his L's hidden
    gutter, 3 at TV against the 2 built; a 100 × 50 in a local recess instead of many pipes or fixing 2). **Built
    (commit 0528d1b; JSON `cobertura.caleira_oculta.tubo` `largura` 0,10, `profundidade` 0,05; `camadas.py`
    `tubos_queda` and the façade layer loop)**: ≈ 50 cm² → ≈ 50 m² per pipe at 1 cm² per m² (ours, general practice);
    still ≥ 2 per gutter, 1 on a gutter ≤ 4,0 m, more evenly spaced by area; his L now 4 pipes (was 7). The outlet
    (bocal) stays the pipe's own section → 100 × 50. **Recess rule (ours, built)**: where the façade's cavity is deep
    enough the pipe lies in it — the standard Tremolo cavity, contra-ripado 20 + ripado 35 = 55 mm; for **cork**
    (cavity 40 mm: contra-ripado 20 + ripado 20) and **ETICS** (no cavity) the cork / XPS boards get a **local recess
    round the pipe**; the **visible boards (Tremolo) never get a hole**; where the cavity behind them is too shallow
    (TV as built: ripado 35 only, no contra-ripado — "Nesta casa só levou ripado na horizontal e não levou o
    contra-ripado") the engine prints a **warning** and limits the pipe to the cavity (33 mm). Exposed roofs keep their
    80 × 80 pipe (≈ 64 cm², assumed; his answer concerned the hidden gutter). ⚠ (ours, `insights.md` 2026-10-30 later
    still) the count uses the nominal 50 cm²; the clear section of a 100 × 50 pipe is ≈ 44 cm² (≈ 0,9 cm² per m² on
    4 pipes for his L — acceptable, said); in ETICS the recess is the pipe's whole depth (no cavity): XPS 60 − 50 =
    ≈ 10 mm of board left behind the pipe (a thermal bridge the height of the wall), and a pipe plastered over has no
    cleaning access (`construcao-madeira.md` §4 asks for one) — to be shown to him; in cork the recess is only ≈ 10 mm
    (cavity 40 + 10, cork 60).
  - **The hidden roof's panel — Mundiperfil "MC 1000/5" data sheet** (given by him 2026-10-30 later, "Tens aí a ficha
    técnica do painel"; `conhecimento/fontes/ficha_MC_1000-5_PUR_PIR.pdf`, Jan 2025; read by the caller): painel cobertura
    5 ondas PUR / PIR; thicknesses 30–40–50–60–80–100 mm; useful width 1000, 5 ribs at 250, rib 35 mm; faces steel
    0,30–0,60 (top) / 0,30–0,50 (bottom) S250GD+Z, polyester 25 µm; PUR λ 0,0224, reaction to fire F; PIR λ 0,0218,
    B-s2,d0 (optional); U 0,60 / 0,46 / 0,37 / 0,32 / 0,25 / 0,20 W/m²K (30 … 100 mm; **80 mm = 0,25**); 12,45 kg/m² at 80 mm
    with 0,5 / 0,5 sheets; **minimum slope 6 % without longitudinal laps** (= TV's 6 %; with a lap the maker may ask more
    — the sheet's value for lapped panels: not read); **recommended longitudinal lap 300 mm over a support**; **supports ≤
    1,50 m** (TV's madres ≈ 1,26 fit); **cut cold, no grinder; treat cut ends against corrosion**; not for marine /
    aggressive environments with the standard polyester; annual inspection; length tolerance ± 10 mm. **Maximum
    length 15 m — his word, not the sheet's** (2026-10-30 later, after a first "25"). Which panel the company uses
    for the hidden roof: the sheet he handed over for "o painel" — the MC 1000/5 5-ondas, 80 mm (our hidden-panel entry
    in the JSON) — taken as the company's (the PUR / PIR choice per house: OPEN; **the thickness: 80 mm — his, 2026-10-30
    later still**, in answer to our 15 m point: "2. Sim tranquilo já agora usamos os de 80mm" — our reading: the
    company's sandwich panels are 80 mm thick = the JSON's `painel_oculto.espessura` 0,08, now confirmed). Consequences (ours):
    panels over 15 m → two slopes (§ above); laps (300 mm) only where a slope is longer than a panel; a panel's cut ends
    (a corner panel cut in an L, as TV) are cut cold and sealed; a PIR core (B-s2,d0) is the fire-safer choice near
    a neighbour / a garage; coastal houses (TV lies near the Atlantic coast — distance to check) need a coating suited to the environment — the
    standard polyester is not for marine / aggressive air (ask per house, `perguntas-por-obra.md` Q15); an annual
    inspection is a client instruction to hand over; a 15 m panel is longer than a standard 13,6 m trailer — transport
    and crane to confirm with the maker. **His answers 2026-10-30 (later still)** to our points 2–4: **15 m transport /
    thermal movement (≈ 13–15 mm)** — "2. Sim tranquilo …" (accepted, no objection; whether Mundiperfil was consulted is not
    said — keep the per-house note); **aggressive air / coastal coating** — "3. Sim já foi verificado e torres vedras foi
    um projeto usado para tu aprenderes sobre nós e nós irmos também avaliando as tuas sugestões" (the check was done for
    TV; what it found — the coating, the distance to the sea — is not said; the coating stays a per-house question, Q15;
    on TV's purpose: `discovercasa.md`); **PUR vs PIR** (PIR B-s2,d0 reacts better to fire near neighbours / a garage) —
    "4. Ok tranquilo" (noted; the choice per house, not decided).
  - **The lowest slope the panel allows**: "faz com uma inclinação do mínimo que é permitido sendo que se a cumeeira tiver
    de subir pode subir, eu sei que isto altera a altura total da casa mas não tem mal é o suposto nestas coberturas
    escondidas" (2026-10-16). TV: 6 % (D2503; the architect's section showed 1,3 %) — **the MC 1000/5 data sheet's minimum
    is 6 % without longitudinal laps (2026-10-30 later)**, so 6 % is the engine's floor. **TV is two slopes** — "Sim é de duas
    águas" (2026-10-15), D2503 — a project fact (TV keeps its own config); why TV took two when one would have fitted
    (8,50 / 11,00 runs < 13,5 — and < 15) — the cércea, the look, the parapet height? — OPEN (ours, worth asking: it tells when "uma
    água" gives way). Configurator, 2026-10-28 morning: "a escondida que já deve ter inclinações e deve estar a altura
    correta … deves usar a forma que seria mais efeciente para a cobertura ser montada" → shown at its real height with its
    slopes; most efficient (ours): one ridge along the house through every strip, the ridge in the middle of the main
    block (every slope ≥ 1 m) (superseded 2026-10-28 by one água — kept only as the two-slope fallback, see registo).
  - **No gaps — the roof covers the whole house** (2026-10-28, a fault: "a cobertura nao está a cobrir a casa toda esta com
    gaps", circled at the U's courtyard corners and on an L): where two strips met at a re-entrant wall a strip of the
    frame's width had no panel → fixed (`casa_planta.fechar_aguas`: the open strip's slope runs on to the wall's inner
    face) — 0 gaps on 9 shapes, one and two slopes (ours, how).
  - **The same height on every side**: "a casa é suposto ter a mesma altura em todos as arestas da mesma ou lados da
    mesma" (2026-10-16) — a parapet on the low sides too, the gutter inside it. TV: parapet top ≈ 3 cm above the ridge cap
    (3,4915 vs 3,465), ≈ 0,30 above the panels at the gutters.
  - **The gutter is inside — the caleira oculta**: "sim é por dentro mas na zona que eu dei highlight no primeiro
    screenshot. fica por dentro e ao nível daparte de baixo dos rufus" (2026-10-16; 2026-10-15: "as caleiras têm de
    ficar ao nível dos rufus de forma à água escoar através da inclinação dos rufus para as caleiras e depois para os
    tubos de queda") → at the low edge of each slope, inside the parapet, under the panel ends. Build: §2 table + the
    draft's lining. The exterior gutter is for exposed roofs only.
  - **Gutter walls are lined, not clad**: "revestimento da caleira até ao topo que depois se encontra com os chapéus da
    platibanda" (2026-10-20) → on a wall with a gutter the roof-side face is the gutter lining up to the chapéu.
    ⚠ The chapéu's inner leg laps over the lining's top edge; a membrane over the wall top (ours).
    **2026-10-29 night — a deviation (ours, to confirm — E4 / E7)**: his review of an ETICS L, "a parte de dentro da
    platibanda fica co a cor do painel sandwich" (a "bug visual"): the parapet face and the lining shared one plane
    (z-fight, fixed) and the lining ran to the parapet's top. Now lined to the top only where the parapet stands ≤ 0,50
    over the panels' ends (TV 0,32 / 0,47 as built); taller (one água: the low side ≈ 0,7) the sheet laps 0,10 behind the
    parapet's cladding and the façade finish goes above (JSON `caleira_oculta.forro_ate_topo` 0,50, `forro_sobre` 0,10).
    ⚠ It departs from his 2026-10-20 words above ("até ao topo") and rests on his 2026-10-28 "o capoto tem que ficar na
    casa toda" (§6, parapets without a gutter): the two rules clash on an ETICS house, and he has not said which wins on a
    gutter wall taller than 0,50. **2026-11-06 (BYH team test, user)**: on a hidden roof the parapet's inner face that
    stays visible must follow the exterior cladding when it is changed ("se a casa for de capoto o revestimento do
    interior da platibanda que fica à mostra também é de capoto") — the configurator did not update it (bug, to fix);
    consistent with the 2026-10-28 rule below; which lining/cladding applies on a gutter wall > 0,50 is still open. The D2503 sheet (0,80: 0,30 bottom + 0,30 parapet side + 0,10 + 0,10) gives only 0,30 up
    the parapet side — a lining to the top of a 0,47 parapet is not that sheet either (check against the section).
  - **Parapets without a gutter — roof side clad, never a bare frame, in the house's own façade finish**: said for TV, a
    Tremolo house (2026-10-15): "lã mineral, osb 15, membrana transpir, ripado horizontal e tremolo vertical"; **the
    façade finish runs on the whole house, the parapets' roof side included** (confirmed 2026-10-28, on an ETICS house
    drawn with a Tremolo roof side: "o capoto tem que ficar na casa toda a cobertura não tem um revestimento ou
    isolamento diferente") → wool in the frame, OSB 15, Traspir, then the house's façade build-up (A ripado + Tremolo, B
    capoto, C cork) — the OSB 15 + Traspir under it from the TV list (ours for B / C); the ripado + Tremolo is TV's
    (option A), never every house's (the reading "Tremolo on every house" superseded 2026-10-28, see registo) — JSON
    `cobertura.platibanda_interior` (_doc), `camadas.camadas_platibanda`. ⚠ (ours) With capoto both faces of the parapet
    are XPS (Sd ≈ 6–9 m each, §3 B) under a metal chapéu: the frame and its wool cannot dry → a vapour-open board (wood
    fibre / cork) on the roof side or no wool there (it has no thermal role above the insulated ceiling); the capoto's foot
    over the panels / flashing on a starter track with a drip, its lowest band a splash zone (reinforced). **Gable
    parapets**: "o forro é suposto ir ate ao final do painel sanduiche" (2026-10-19) — to the panels' end over the
    gutter; beyond, the gutter's end plate up to the top (ours). **Every parapet end over a roof closed** — clad / lined and capped on every face (2026-10-16,
    TV v3 "algo no canto do primeiro screenshot está errado"). ⚠ A trim where the cladding meets the gutter end plate, the
    Tremolo foot ≈ 50 mm clear of the panel with sealed end grain (ours).
  - **Chapéus** (the parapet copings; confirmed 2026-10-16): "Os Rufos da platibanda na realidade nós chamamos de Chapéus e
    eles envolvem a parede ou seja cobrem toda a largura e ficam junto da parede do lado de dentro e de foram cerca de 3 cm
    para baixo como se encaixassem na parede"; "Na vista de lado eles cobrem um pouco da parede esses tais 2 a 3 cm tanto da
    parte de dentro como da parte de fora" → wrap the whole wall top, legs ≈ 2–3 cm down both faces (sketch
    `Construção Torres Vedras/docs/revisao-modelo/2026-10-16_v3_3_chapeu_esboco.png`). **Round the whole perimeter of the
    hidden roof, legs ≈ 2 cm** (confirmed 2026-10-28, a fault — they did not fit on the screen): "os chapéus como eu já te
    havia dito cobrem/envolvem o perímetro todo da cobertura escondida ficando do lado com 2 cm aproximadamente para baixo
    tal como no projeto de torres vedras" → JSON `cobertura.chapeu.descida` 0,03 → 0,02 ("cerca de 3 cm" of 2026-10-16
    superseded 2026-10-28, see registo; "do lado" read as each side — ours); on the screen they now fit because the
    parapets' roof-side cladding is drawn from the engine. **Full width — a fault again 2026-10-29**: "Há um dos lados na
    cobertura oculta em que o chapéu não esta a cobrir a largura toda" → the screen drew every parapet 0,16 deep inside
    and 0,09 outside, the engine builds frame + the gutter's lining inside (≈ 0,112 on a gutter wall) and each cladding's
    own depth outside (A 0,0865, B 0,0755, C 0,1095) — fixed: the screen takes the widths from the engine (ours, how). **Flat** — "Como está feito no modelo mais recente, está
    ótimo" (2026-10-16 night; D2503 flat). **Closed at the corners** (2026-10-15: gaps let rain
    "para dentro do revestimento"); "eles não podem deixar o topo destapado e segundo eles não dão overlap uns aos outros
    senão criaria folgas entre camadas" (2026-10-20) → every top covered, no overlaps: at a corner one chapéu folds over
    it, the other butts. In the TV photos they look continuous ("verifica também os chapéus, eles parecem ser contínuos").
    **What goes under them: promise (5)** — "Por baixo dos chapéus lembra-me mais tarde para te confirmar o que leva".
    ⚠ (ours) A fall towards the roof, legs kicked into a drip ≈ 10 mm off the cladding, a membrane over the top, a vent gap
    with insect mesh at the cavity top (TV #13); butt joints over a joint strip with a small movement gap (dark aluminium
    ≈ 5–6 mm on a 3 m piece), not a rigid sealed butt.
  - **Downpipes inside the cladding, never inside rooms**: "Os tubos de queda alguns estão diretamente dentro das divisões
    o que não é suposto mas é suposto estarem por dentro do revestimento exterior mas escondidos pelo tremolo"
    (2026-10-16); "a forma como modelaste no blender por dentro do revestimento é a forma correta" (2026-10-20) → from the
    gutter through the parapet into the batten cavity, down behind the cladding. TV itself was different: "eu sei que na
    foto os tubos de queda da cobertura estão por fora do revestimento mas nós achamos que por dentro é mais correto e
    fica melhor" (2026-10-20, 13:25; photos `…/2026-10-20_final_2_sudeste.webp`, `…_final_3_garagem.webp`). **The pipe
    ends slightly above the base**: "o fim do tubo de queda não pode estar tapado pela base de fundação tem de estar
    ligeiramente acima para a água poder sair" (2026-10-16; model 5 cm). Pipe section: **100 × 50** (2026-10-30 later
    still, §6 Hidden roof); where the water goes at the foot: OPEN.
  - **Outlet holes at every downpipe**: "nas caleiras nao existem os buracos par agua escoar para os tubos de queda"
    (2026-10-20, a model error). Which outlet the method uses (side outlet through the parapet — the tools — or a round
    outlet in the bottom — TV as built) and its bocal: promise — "isso depois eu digo a informação não sei neste momento"
    (2026-10-20 night). **Asked again 2026-10-29** (a repeated fault, the holes were invisible from above): "estão em
    falta os buracos para os tubos de queda" → now a visible hole in the gutter's bottom against the parapet over each
    downpipe, the outlet (bocal) under it, its stub through the parapet to the pipe in the cladding — a mix of the two
    types (ours); type still OPEN; **size, 2026-10-30: "Normalmente 10cm de bocal mas pode ser maior dependendo da zona"**
    (slope and roof size) — the promise is partly kept: the 10 cm, what it measures and the type still to ask.
    **2026-10-30 (later)**: "usa o bocal ideal para esse tubo e distribui como achares melhor" → the size is settled
    (the outlet = the pipe's section, 80 × 35 then, **100 × 50 since 2026-10-30 later still**, ours to size); the TYPE
    (side / bottom) stays the mix above, OPEN.
  - **Overflow (ladrão)**: "explica-me o que é um ladrao mas penso que não" (2026-10-20 night) — tentatively none (D2503
    and TV photos show none); explained and recommended; his answer after it: OPEN.
  - ⚠ (keeper, `construcao-madeira.md` §4; TV #4, #9): an overflow through the parapet at each gutter (a blocked bocal
    otherwise spills over the madre side, only 4–5 cm, into the roof void); the lining continuous up the parapet face and
    under the panel ends; a cavity pipe sized for its roof area (≈ 1 cm² per m²: an 80×35 pipe ≈ 26 cm² is small for
    ≈ 37–46 m² → deepen the cavity locally or two pipes — done 2026-10-30 later still: 100 × 50 in a local recess, see
    §6; never through the Traspir / OSB 9), sealed or jointless, a leaf
    guard and a cleaning access, the foot into a drain / gully or a shoe onto a splash block away from the wall; a side
    outlet as a pre-formed spigot sealed to the lining, a sealed sleeve falling outwards, the studs set clear of it.
  - **As built at TV — D2503 Cobertura** ("arranjei o documento exato sobre a cobertura de torres vedra e eu disse-te mal
    como seriam as aguas analisa este documento ao detalhe guardando exatamente como é feito de forma a perceberes o
    porquê de cada pormenor !!", 2026-10-16; full reading `Construção Torres Vedras/docs/cobertura-D2503.md`):
    1. Walls: full height, ring inside (§2).
    2. Ceiling beams: lameladas 20×10 at 0,915, wall to wall, inside (4b); ceiling ≈ 0,15 under them, at 2,50.
    3. Ridge along the house in the middle of the main block (TV y ≈ 6,75, 4,25 from the north face), two slopes at 6 %;
       over the wing the south slope runs on to the wing's gutter (panels 6,44 instead of 3,94).
    4. Madres 11×7,5 on edge on prumos on every lamelada, ≈ 1,26 apart from each gutter, ridge pair 0,10 apart, pieces
       ≤ 3,66 jointed on a lamelada; the ridge as low as possible: the longest slope's gutter madre directly on the
       lameladas, the shorter slopes' raised by the difference (6 % × 2,5 = 0,15).
    5. Caleira oculta 0,31 clear between the parapet frame and the gutter madre, on calços (0,50 long: 0,31 under the
       gutter + 0,19 under the madre), **fall ≈ 2 %** to outlets at the ends (a long gutter high in the middle), never
       closer than ≈ 4–5 cm to the madre top; lining 0,30 bottom + 0,30 parapet side + 0,10 madre side + 0,10 flange =
       **0,80** (the draft's 80 cm sheet); panels ≈ 0,10 past the madre into the gutter. Site photos 2026-10-19
       (`…/2026-10-19_obra_caleira_*.webp`): an OSB box, a red (tile-colour) sheet lining, end plate turned up, corners and
       outlet sealed, a round outlet in the bottom near the end, no overflow.
    6. Panels 5-rib, 1,00 useful, laid from one end, one length per slope (3,94 / 6,44), a strip at the far end, the
       corner panel cut in an L; ridge caps ordered by count ("ENCOMENDAR 18 CUMEEIRAS" for 17,5 m); called "telhas".
    7. Parapet top ≈ 3 cm above the ridge cap. 8. Chapéu flat.
    ⚠ (keeper 2026-10-16): madres at ≈ 1,26 vs "≤ 1,2" (check the panel's span table — **2026-10-30 later: the MC 1000/5
    sheet allows supports ≤ 1,50, so 1,26 fits; the "≤ 1,2" has no source in the sheet — check the load table per
    thickness**); 20×10 over ≈ 8,2 m — long-term
    sag ≈ 45 mm (slope near the gutters ≈ 4 % in time, TV #6); 6 % vs the 4° (≈ 7 %) some makers give (TV #8 — **the MC
    1000/5 sheet says 6 % without laps, 2026-10-30 later**); 8,50 cut from 13,5 m stock wastes 5 m each (TV #12; this is
    glulam stock, not the panel).
- **Interior gutter** (3_Vigamento, §2a): "Caleira interior com 2 tubos de queda", 20 cm, along one long side of each
  roof.

## 7. Start of construction — consumables
M10 bolts (panels to base, 2–3 per module) · 45 mm drywall screws (inner and outer OSB) · Turbosharp 70/160/200 ·
Traspir 95 = exterior wall area (20 cm laps) · galvanised staples · tar (alcatrão) · drills, auger bits, jigsaw and
reciprocating-saw blades · T25 bits.

## 8. Foundation (materials usually used — the list must be updated per foundation type)
Formwork boards 25 cm × 2,60 m, Doka 3,90 / 4,90 m + ties, spacers, wedges · rebar 8/10/12 mm × 6 m, A400 ø16, mesh
(malha sol, CQ30), wire · vigotas V2/V3 + abobadilha Leca 38×23×16 · XPS 40 mm · geotextile, dimpled membrane (tela
pitonada), black plastic, chicken wire · concrete C25/30 (waterproof version), pumping, self-levelling screed · brita
nº1, meia-areia, areão, cement · PVC pipes ø50/75/90/125 × 3 m, drain pipe ø125 with sleeve, siphon · Tricapa Lana
2,00 / 2,50 m. How the base is built: promised ("base de fundação eu explicarei mais tarde", 2026-10-13).

## 9. Services pre-installation
| A/C power | Room area | Copper pipes |
|---|---|---|
| 9 000 BTU | up to 12 m² | 1/4 + 3/8 |
| 12 000 BTU | up to 20 m² | 1/4 + 3/8 |
| 18 000 BTU | up to 30 m² | 1/2 + 1/4 |
| 24 000 BTU | > 30 m² | 1/4 + 5/8 |
A/C: power point and copper 40 cm below the false-ceiling level; above doors leave 40 cm free (50 cm for living-room
units). Heat pump: cold water pipe 40 cm above the floor, hot water 80 cm, drain and return (if any) between them.

## Pending from the user (current list; answered items are in the sections above and in the registo)
**Promises by the user**
- (1) The caixilharia standard may change — "estamos a pensar mudar quando o fizermos eu aviso-te" (2026-10-19) (§3b).
- (2) Pergola fixing per project — "quando for relevante nas pérgolas eu dou-te essa informação" (2026-10-19) (§3c).
- (3) The caixilharia clearance per project when it differs from 2,5 cm (2026-10-20) (§3b).
- (4) Ask, for every project, what varies from house to house — "Para cada obra aquelas anotações que te fui dizendo que
  depende de obra para obra anota e faz-me essas perguntas" (2026-10-20) → `perguntas-por-obra.md`.
- (5) **Remind him** to confirm what goes under the chapéus — "Por baixo dos chapéus lembra-me mais tarde para te
  confirmar o que leva" (2026-10-20, 13:25) (§6).
- (6) "Vou te mandar alguns prints da casa terminada" (2026-10-20) — read as the 4 photos sent then (closed).
- (7) When the ridge madres become 22×7,5 — "Posso te responder a isso depois" (2026-10-21; asked again by him on a U
  11,60 × 18,50: "voltaste a usar vigas laranjas e vermelhas na cumeeira, alguma razão em específico?") — until then our
  > 9 m trigger (§2 table).
- (8) A list of interior finish materials — "Mias tarde vou ter fornecer uma lista de materiais para acabamentos
  interiores" (2026-10-22) (§4).
- (9) His answers to the open questions of our 2026-10-29 reply (configurator) — "Vai trabalhando nestes pontos enquanto
  eu preparo a resposta as outras perguntas" (2026-10-29): **answered 2026-10-30** — RAL 8004 / hidden panel "imitação
  cor telha", the remate de topo (described), outlet 10 cm and 2 pipes per gutter, the pergola's maximum height, garage /
  annex placement and distance (3 m vs 2 m: **2 m**, 2026-10-30 later), Sobral grey = Sobral's own; the ridge joint deferred to the roof
  questionnaire; **not answered**: covered pergolas, the attached garage's wall + door, pé direito of separate buildings,
  licensing (spec §13).
- (10) ~~The image of how the panels' top end is closed~~ — "vou-te fornecer uma imagem que demonstra como fechamos a
  ponta dos painéis" (2026-10-30): **received and kept 2026-10-30 later** (`configurador/docs/revisao/
  2026-10-30_remate_topo_paineis.png`; "sim está bem"); the remate de topo is redone from it (§6 Hidden roof). Closed.
- (11) **The whole roof questionnaire A1–E8** — "em relação ás perguntas das coberturas eu irei responder a tudo
  direitinho e fornecer-te esta informação" (2026-10-30).
- (12) **Interior walls only in attached garage / annex blocks** — our reading of his garbled "Não deixa apenas ficar ser
  possível ficar com paredes quando são junto a casa" (2026-10-30 later); 2026-10-30 (later still): "5. Depois quando
  abrir o configurador e testar digo-te mas parece-me bem" → **expected from him: his word, after testing the
  configurator, that a separate block keeps no inside walls is what he meant** (configurator, step 4 / step 7; our
  reading stands until then, spec §13).
- (13) **Does "usamos os de 80mm" cover the Munditelha too** (the exposed roof's panel; ours 40 mm, "a confirmar")?
  Asked 2026-10-30 (later still); his answer expected (every project with an exposed roof; PO Q15).
- Also promised: the foundation base, step by step ("base de fundação eu explicarei mais tarde", 2026-10-13; an
  indicative slab meanwhile); the **materials and suppliers price list** ("futuramente eu vou-te fornecer e terás acesso a
  uma lista de materiais e fornecedores onde vais conseguir ter o preço de cada material", 2026-10-15; "Isso é um passo
  futuro", 2026-10-20 night — price from materials, labour, foundation, caixilharia, especialidades, installations,
  licensing, IVA); the hidden-gutter outlet type and bocal ("isso depois eu digo", 2026-10-20 night); his review of the
  generated Cobertura and Listagem de material ("ok assim o farei").

**OPEN — to ask when it fits**
- Structure: interior studs 75×35 or 80×35; the 7,5×3,5 pieces' section in 110 walls and the face; the verga threshold
  (2,8 / 3,0 / over 3,0; rough opening or frame); D2503 interior 2,53 vs the rule 2,543, and 3,50 vs 3,4915; why 5 bays
  outside / 4 / 6 inside; two close openings when one is a door; when a site-built module is longer than the opening;
  the form of the "entalhe nas vigas" (low priority); the amarração under the upper floor joists (asked for Sobral
  2026-10-15); the 3_Vigamento "lameladas 16x8 … 7,00" and 5 × 7,00 glulam, and TV's "16x8" labels after revision C;
  the exposed-ceiling build-up; the interior gutter width (20 / 30 cm) per project; transport / site assembly in the
  price.
- Walls outside: when a house gets the contra-ripado (section, spacing); the 35 cm — centres or clear; the battens' wood
  and treatment; cork's battens; the TV membrane's data sheet; ETICS — XPS or a vapour-open board.
- Caixilharia: the clearance over an estore box and under a door to the floor; 3- / 4-leaf sizes; the remates'
  material, colour, sill / threshold, inside; the porta-janela de batente; his reply on the TV frames vs the openings.
  Closed 2026-10-29: interior walls take **only interior doors** (0,80 × 2,00) — "Só portas por norma ninguém usa
  janelas nas paredes interiores".
- Pergola (TV): slope, what is under the tiles, tile battens, gutter section, downpipe feet, the treatment's name.
- Step 7 (configurator, 2026-10-29, §3d): slatted only or also covered, the 5 % slope; the attached garage's wall to
  the house (he calls it interior, 2026-10-30; interior with a normal door, or insulated with a fire-rated door), an
  annex heated or not; the house's pé direito for separate buildings; the post bases (≥ 150 mm above ground, §3c);
  ~~the separation of a separate building: 3 m or 2 m~~ (closed 2026-10-30 later: "pode ficar 2 metros"); which line is the
  pergola's "altura máxima do PISO 0" (ring top /
  ceiling-beam top / parapet top; built: ceiling-beam top). Closed 2026-10-30: the pergola's maximum height (answered);
  2026-10-30 later: the separation (2 m), interior walls only in attached blocks, the garage gate's cap pé direito − 0,30.
- Interior walls (configurator, 2026-10-29): at an inner corner of an L / T / U the wall is flush with the outside
  wall's finished inner face (ours, 0,095 from the outline) or centred on its line?; a free room in the middle (four
  walls touching no outside wall) is held by its corners, floor and ceiling beams — does any of those walls carry
  anything (ceiling beams crossing it bear on it, §2)? the door frame's product and depth.
- Floors / ceilings: the wool's height in the joist bay; what closes the joist bays at the façade; 0,50 joists for the
  Sobral living room; a layer under the vinyl on the OSB 22; what the perforated angle does; perfil / régua sizes.
- Roof — **asked 2026-10-29 night as one questionnaire A1–E8 (spec §13 Roofs; his "faz todas as questões que precisares"),
  unanswered; it supersedes the scattered items below where they are the same**: ridge joint (A1), purlin to hip / valley
  and its fixing (A2), purlins / prumos / glulam / ceiling beams (A3–A6), Munditelha data (B1), flashings (B2), verge =
  eave (B3), eave line closure (B4), maximum slope (B5), eave gutter and exposed downpipes (C1–C3), "duas águas" on an
  L / misto / defaults (D1–D4). Earlier list: the prumo section; Munditelha thickness / core / skin and data sheet (minimum slope, purlin span, overhang), its
  exact colour reference (**RAL 8004 and the hidden 5-rib panel "imitação cor telha": closed 2026-10-30**); how the two top purlins join at the ridge ("encaixam", 2026-10-29); the verge overhang (0,12) vs the 0,20 minimum (ours 2026-10-29 night: verges = eaves, B3 to confirm); beirado measured from frame or façade; how the eaves line is
  closed; exposed-roof gutters and downpipes outside or inside the cladding; "duas águas" on an L (one ridge?) — with the
  cards' images, if misto is removed (misto kept for now, 2026-10-28); the default card on an L / T / U; how the
  company frames hip ends, wings, rincões / larós (the engine's answers are ours); the estribo product for purlin ends
  at a rincão / laró (skewed?); the header — his reply to our explanation (2026-10-28), its section and end bearings
  (engineer, ours); "Num L quase quadrado em 2 águas, que direção de cumeeira preferes?" (our 2026-10-22 question,
  `insights.md`); a tiled house roof (later). Closed 2026-10-28: misto kept ("Tranquilo depois se necessário removemos
  essa opção"); the purlin-end fixing (estribos); the beirado maximum (0,50).
- Hidden roof — **asked 2026-10-29 night as questionnaire E1–E8 (spec §13; supersedes the same items below)**: 5-ondas
  colour, the panel's maximum length, the top end at the high side, the lining's height rule and colour (the deviation,
  §6), outlet / 37 m² / overflow, under the chapéus, the parapet's roof side, a minimum parapet height. **Answered in part
  2026-10-30**: E1 colour (closed); E2 length "variável" (**closed 2026-10-30 later: 15 m**, "afinal o máximo do painel é
  15 metros"); E3 a waterproof sheet that folds + a metal flashing (**closed 2026-10-30 later: the image received, "sim
  está bem"** — only the sheet's product and the fold's height stay ours); E5 bocal normally 10 cm, 2 pipes per gutter
  unless small (the 37 m² rule dropped; **2026-10-30 later: the outlet = the pipe's section, the number and spacing
  ours; "pequena" ≤ 4,0 m**; the overflow and the outlet type still open). Earlier list: the overflow after the explanation; ~~the downpipe section inside the cladding~~ (**closed 2026-10-30 later still: 100 × 50**) and its foot (more pressing
  with one água: one gutter for the whole roof; ~~the engine's 37 m² per pipe (TV)~~ 2 pipes per gutter (2026-10-30) vs ~~an 80×35 pipe ≈ 28 m²~~ the 100 × 50 ≈ 50 m²); the outlet type
  and bocal (asked again 2026-10-29; the 10 cm answered 2026-10-30; the outlet = the pipe, 2026-10-30 later); ~~how the top end of the panels is closed at the high parapet~~ (closed 2026-10-30 later: his image, §6); the hidden gutter's lining colour (tile colour at TV); the chapéu joints and what goes under (promise (5)); a drip / vent gap at
  the cavity top; ~~that panel's maximum length (the engine assumed 13,5 m)~~ (15 m, 2026-10-30 later; the panel TV used: still not said — the company's hidden panel = the MC 1000/5 sheet, taken so); PUR or PIR and the coating for aggressive air per house (the hidden panel's thickness: **80 mm, 2026-10-30 later still**; the aggressive-air check "já foi verificado" for TV; PIR "Ok tranquilo"; the Munditelha's thickness: asked); why TV took two
  slopes when one would have fitted; which façade takes the one-água gutter (per house, PO Q14); how TV's bottom outlet
  reached its outside pipes (optional); under the capoto / cork on the parapet's roof side — OSB 15 + Traspir as the TV
  list (the engine) or a vapour-open board (ours); the flashing where a hidden ridge falls on a parapet line (two-slope
  case only, spec §13). Closed 2026-10-28: the parapet's roof side = the house's façade finish ("o capoto tem que ficar
  na casa toda").

Sources: rothoblaas.pt (TRASPIR 95) · volcalis.pt (COMFORT) · facadebois.com (TREMOLO) · amorimcorkinsulation.com
(MDFachada) · pladur.com · obras360.pt (tile-effect sandwich panel) · pineforest.pt / somapil.com (casquinha branca) ·
Leroy Merlin page of the 30×30 cantoneira (`fontes/produtos-teto/`) · mundiperfil (Munditelha sheet, user 2026-10-22) ·
base framing sheet of another DiscoverCasa house (`fontes/vigamento-base/3_Vigamento.pdf`).

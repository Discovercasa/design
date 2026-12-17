# Electrical standard — points per room (company) and the Portuguese rules (RTIEBT, ITED)

Kept by the agent `eletricista` (`.claude/agents/eletricista.md`), created 2026-12-17 at the user's request («Sim
podes criar», after our review of a generic US «electrical-engineer» agent that did not fit). It checks each house's
**Mapa de Eletricidade** (generator: `ferramentas/documentos/gerar.py` `doc_eletricidade`; data as text:
`python -m ferramentas.documentos.resumo_eletricidade <house>/config.json`, run from `BOB`).

Scope: the points DiscoverCasa installs and prices per room (light points, switches, sockets, dedicated sockets,
telecom outlets, general items). Circuits, cable sections and the switchboard belong to the licensed electrician's
project (§6); they are here only so a check can flag a map that could not be wired legally.

Line format: `- <item> — <source> — <status> — <where applied>`. Status: confirmed (user) · company document (C2503) ·
proposed (by us, to confirm) · rule [C] certain / [L] likely / [U] unsure (the official texts were not read in full:
see §4–§5 sources).

## 1. Status (2026-12-17)
- The per-room standard in §2 is **proposed by us from the company's Torres Vedras plan C2503** (2026-12-15).
  **Confirmed by the user 2026-12-17 (§3): the number of sockets and other fixed items is fixed per room type, not
  scaled with area.** **Also confirmed 2026-12-17 (§3): the socket counts per room type in §2 are right as they are**
  (escritório = quarto rule, garagem 2). Still a proposal: focos grid (m² per foco), switch counts, positions on the
  plan. `sistema_construtivo.json` `mapa_eletricidade._doc` says the same.
- 2026-12-17 (user request, §3): the map's sheet now draws every counted point on the plan in the C2503 style (commit
  93ec650). Positions are a **proposal from the standard**, to confirm with the electrical project (a note on the
  sheet says so). CAM, ES and PAT were in the legend but not placed (no rule yet; ~~superseded 2026-12-17, see
  registo~~: the user fixed a rule in the standard the same day, commit 794abd9, §2 «ITED items»).
- Open questions to the user: §7.

## 2. Company standard per room (JSON `mapa_eletricidade.regras`; first rule whose name matches wins)
Focos = a grid over the room: round(W / √m²-per-foco) × round(D / √m²-per-foco), W × D the room's sides, at least 1
(changed 2026-12-17 with the plan drawing, commit 93ec650; before: round(area ÷ m² per foco); ~~old rule~~ superseded
2026-12-17, see registo — counts can differ by one or two per room, so older totals, e.g. Vila Real 2026-12-17 first
check, may change). Source of every row: C2503 «MAPA DE QUANTIDADES POR
COMPARTIMENTO» (Torres Vedras, measured 2026-12-15, `Construção Torres Vedras/docs/desenhos.md` § C2503) — status
proposed — applied in `mapa_eletricidade.regras`. The principle «fixed number per room type, not scaled with area» is
confirmed by the user (2026-12-17, §3), and so are the **socket counts** in the table (Tomada, p/AC, coaxial, RJ45,
fibra, toalheiro: «Estão certos», 2026-12-17). Still proposed: the m² per foco column, the switch / comutador /
other fixed items, and the positions.

| Room names (regex) | m² per foco | Fixed items |
|---|---|---|
| I.S. / IS / WC / BANH / SANIT / DUCHE | 3,0 | Ponto de luz na parede (interior) 1; Interruptor duplo (p/ext) 1; Interruptor simples 1; Tomada 1; Tomada (p/ toalheiro elétrico) 1 |
| SALA…COZINHA (open room) | 4,2 | Pontos de luz no teto 3; Interruptor simples 1; Comutador de escada 3; Comutador de escada duplo 8; Caixa de aparelhagem (p/forno e placa) 2; Tomada 18; Tomada (p/AC) 1; Tomada coaxial 3; Tomada RJ45 3; Tomada de fibra óptica 2 |
| COZINHA | 4,0 | Comutador de escada 2; Caixa de aparelhagem (p/forno e placa) 2; Tomada 10; Tomada coaxial 1; Tomada RJ45 1 |
| SALA / ESTAR / JANTAR | 4,2 | Pontos de luz no teto 2; Comutador de escada 2; Comutador de escada duplo 4; Tomada 8; Tomada (p/AC) 1; Tomada coaxial 2; Tomada RJ45 2; Tomada de fibra óptica 1 |
| QUARTO / SUITE / ESCRIT(ório) | 2,3 | Comutador de escada duplo 2; Tomada 4; Tomada (p/AC) 1; Tomada coaxial 1; Tomada RJ45 1 |
| LAVANDARIA / ENGOMAR / DESPENSA / TÉCNICA | 5,0 | Interruptor simples 1; Tomada 5 |
| GARAGEM | 8,7 | Comutador de escada 1; Comutador de escada duplo 1; Tomada 2; PCVE 1 |
| HALL / ENTRADA / CIRCULAÇÃO / CORREDOR / VESTÍBULO | 1,5 | Comutador de escada 2; Tomada 1 |
| ROUPEIRO / CLOSET / ARRUMOS | 3,0 | Interruptor simples 1 |
| any other room | 3,0 | Interruptor simples 1; Tomada 2 |

Sockets (user 2026-12-17: «Tomada RJ45 são tomadas de rede»): «Tomada» = power socket, «Tomada RJ45» = network
(data) outlet — confirmed. C2503 calls its POWER sockets «Tomada RJ45» (a naming error in the company document: its
legend gives them heights 30 / 60 / 110 / 160 / 180 / 200 cm, «saliente» and estanque (T.E.) versions, and uses them for
AC, heat pump, towel rail, washing machines); its network outlet is the copper-pair symbol «Px. Caixa de aparelhagem p/
tomada dupla de par de cobre», not counted in its table. The rules above use «Tomada» for power and add «Tomada RJ45» =
«Tomada coaxial» in salas, quartos / escritório and cozinha (ITED §4.2.2 mixed outlet, §5; the cozinha rule takes one
of each, C2503 had none) — status: rule (ITED [L]), applied in `mapa_eletricidade.regras`.
C2503 counts the appliance sockets inside each room's sockets (lavandaria 5 by M.L.R., M.L.L., TQ; kitchen by FORNO,
PLACA, MICROONDAS, EXAUSTOR, FRIGORÍFICO) and lists at house level «Tomada RJ45 (p/TE)» 2, «(p/BC)» 1 (bomba de calor)
and «saliente (alpendre)» 2 — company document, not in the tools yet.

House level (same source and status):
- Interruptor para estore: one per window with a roller shutter in the room (from the model) — `mapa_eletricidade.estore`.
- Ponto de luz na parede (exterior): one per outside door + one per 6,0 m of facade — `mapa_eletricidade.exterior`.
  ⚠ The map counts openings by the plan's type: a sliding door to the garden is a «janela» and gets no light by it.
- General: Quadro elétrico 1; ATI (armário de telecomunicações individual) 1; VP (videoporteiro) 1 — `mapa_eletricidade.gerais`.
- Notes on every map (C2503 notes 1–4): mechanical ventilation in the I.S. on its own switch; electrical installation
  at windows with estore; photovoltaic pre-installation per house (TV: none); gates (garage / entrance) per house
  (TV: yes) — `mapa_eletricidade.notas`.
- C2503 legend: socket heights 30 / 60 / 110 / 160 / 180 / 200 cm and boxes at 60 / 110 cm; symbols VP, ATI, quadro
  elétrico, AC pre-installation, ES (entrada subterrânea), PCVE (EV charging point), CAM, PAT. Since 2026-12-17 the
  legend is on the map sheet (all items) — CAM, ES, PAT placed by the rule below (from commit 794abd9).
- **ITED items CAM, ES, PAT — fixed rule in the standard (user 2026-12-17: «Regra fixa no padrão», §3), changeable
  per house** (`mapa_eletricidade.gerais` one each per house: «CAM (caixa de acesso multioperador)», «ES (entrada
  subterrânea, tubo 1xØ50)», «PAT (passagem aérea de topo, tubo 1xØ40)»; rule and defaults in `mapa_eletricidade.ited`).
  The rule is read from how the company's C2503 plan draws them (measured by Claude; CAM is only in the C2503 legend,
  not drawn there) — status: the user's fixed rule, positions are our reading of C2503, to confirm per house:
  - ES: from the ATI straight out through the nearest exterior wall, 1,5 m beyond its outside face (shortened to stay on
    the sheet), ending at the CAM (C2503: «ES / 1XØ50», long-dashed conduit).
  - CAM: at the outer end of the ES (on site: at the lot boundary — to confirm per house).
  - PAT: from the ATI to the middle of the far wall of the largest room, not the kitchen worktop wall because of the
    hood duct (C2503: «PAT / 1XØ40», dashed conduit across the sala) — where the antennas go, to confirm per house.
  - Per-house change (user 2026-12-17: «mas depois pode estar sujeita a alterações se assim foi decidi ou indicado»):
    the house's `config.json` `camadas` → `mapa_eletricidade`: `ited` {`cam`: {`em`: [x, y]}, `pat`: {`ate`: [x, y]},
    `es`: {`fora_m`: m}} (model metres), or `gerais` {item: null} to leave one out. Tested.
  - Regulatory note (research 2026-12-17): ITED 4 manual §3.3.1.4 has the CAM as an alternative to the CVM, on walls
    inside or outside, with a lock when it has public-road access — source a trade-association page (apcmc.pt) citing
    the manual; the ITED 4 text itself was not read [U]. Forum posts (not authoritative) say the CAM / CVM feed must be
    underground.
- Plan drawing rules (user request 2026-12-17, §3; `gerar.py` «Mapa de eletricidade»; positions proposed, to confirm
  with the electrical project): style as C2503 — walls hatched at 45° between dark outlines, windows thin lines, doors
  with leaf and arc. Focos ⊗ on the grid above, joined per room by grey dotted circuit lines; switches at the doors;
  sockets coloured by height (30 yellow, 60 olive, 110 orange, 160 dark red, 180 magenta, 200 purple; T.E. estanque
  110; saliente 30). Kitchen appliances along the worktop, labelled: frigorífico socket 30; forno box 110 +
  micro-ondas socket 160; placa box 60 + exaustor socket 200; M.L.L. 60; worktop sockets 110. AC box with a socket at
  200. Telecom boxes Cx / Px / Fx beside the 30 cm sockets, dashed Ø25 conduits from the ATI. Exterior wall lights
  (cyan) on the facades, magenta dotted circuits to the outside-door switches. VP, Quadro and ATI at the entrance.
  Rule of the sheet: every room's placed points must equal its table (tested on Vila Real).

## 3. The user's words on electricity
- Lighting (2026-11-12, client pages / 3D): «nós costumamos ter o esquemas elétricos das casas mas na falta deses esquemas adaptas
  e fazes a melhor iluminação possível para aquele projeto» — use the house's electrical plan when there is one.
- 2026-12-15: the quantities map and the electricity map «irão ser os próximos documentos que vamos gerar para cada
  obra»; 2026-12-17 Vila Real started from C2503.
- 2026-12-17: a dedicated agent for the electricity page — «Sim podes criar».
- 2026-12-17 (sent with the C2503 «Esquema elétrico» PDF): «imagina eu no documento de eltricidade quero que mostres a
  distribuição de todos os elementos e os identifiques na planta tal como nesse PDF que te enviei anexado nas legendas
  encontras todas as informações que quero ter no nosso mapa de eltricidade e a imagem da planta quero que esteja
  exatamente no mesmo estilo que essa do PDF está» — the map shows each element placed and identified on the plan, in
  the C2503 style, with the C2503 legend items as the information the map carries (§1, §2).
- 2026-12-17 (to our question how to decide CAM, ES and PAT, per house or a fixed rule): «Regra fixa no padrão» / «mas
  depois pode estar sujeita a alterações se assim foi decidi ou indicado» — a fixed rule in the standard, a house may
  change it when decided or indicated (§2 «ITED items»).
- 2026-12-17 (to our question whether the sockets of each room stay fixed as in Torres Vedras or adjust to the area):
  «número fixo dependendo da divisão» — fixed count per room type, not scaled with area (§2; focos keep their own
  m² grid rule).
- 2026-12-17 (to our question whether the socket numbers per room are right, or to correct some; shown with our two
  remarks: escritório may need more sockets by the desk, garagem 2 may be few with a workbench): «Estão certos» — the
  socket counts per room type in §2 are confirmed as they are; escritório stays on the quarto rule and garagem stays at
  2 (our two suggestions not taken).

## 4. RTIEBT — Regras Técnicas das Instalações Elétricas de Baixa Tensão
Portaria 949-A/2006 (https://diariodarepublica.pt/dr/detalhe/portaria/949-a-2006-303262), amended by Portaria 252/2015
(new section 722, EV charging) [C]. Facts below from secondary pages that quote it (research 2026-12-17).
- **No minimum number of light points or sockets per room** and no list of compulsory circuits: the designer decides
  [L] (circuia.com/pt/normas/rtiebt). So the company standard (§2) is what sets the count; the rules set how it is wired.
- Training values often quoted (guidance, not law) [L]: sala 1 socket per 5 m of wall, 1–2 light points; quarto 3
  sockets, 1 light point; cozinha 5 sockets + 1 dishwasher, 1–2 light points; casa de banho 2 light points, 2 sockets;
  corredor 1 socket per 6 m. Useful as a sanity check of §2, not as a rule.
- §801.5.3: at most **8 points of use per final circuit** (a multiple socket = 1 point); fixed AC units on their own
  circuits, at most 5 per circuit [L].
- §801.5.8 minimum sections [C]: lighting 1,5 mm²; sockets, water heater, washing machine / dryer / dishwasher, AC
  2,5 mm²; cooker 4 mm². Breakers by IB ≤ In ≤ Iz (§433.2); usual 10 A lighting, 16 A sockets, 25 A cooker [L].
- §801.5.2.2 minimum power for the design: 3,45 kVA (1 room), 6,9 kVA (2–6 rooms), 10,35 kVA (more than 6) [L].
- Residual current: outdoor sockets up to 20 A → 30 mA [L]; each EV point its own 30 mA RCD, type A at least
  (§722.531.2.101) [L]; bathroom volume 3 sockets / switches → 30 mA, SELV or separation transformer (§701.53.06) [L];
  30 mA on every socket circuit is common practice, its scope in the 2006 text unconfirmed [U].
- Bathrooms (§701) [L, wording to check in the official text]: volume 0 (bath / shower tray) IPX7, SELV 12 V only;
  volume 1 (above it up to 2,25 m) IPX5, no sockets or switches except SELV, water heater with 30 mA; volume 2
  (0,60 m beyond volume 1) IPX4, no sockets except a shaver socket with separation transformer; volume 3 (a further
  2,40 m) IPX1, sockets and switches under the volume-3 condition above.
  → check: the I.S. socket and the towel-rail supply must sit outside volumes 0–2 (or be of the allowed kind).
- Heights: none set for general sockets / switches [L]; EV sockets 0,50–1,50 m (§722) [L]. Exterior points: IP44 is
  the market standard (splashing water, AD4) [U].

## 5. ITED — Manual ITED 4.ª edição (ANACOM)
Official manual: https://www.atec.pt/images/Manual-ITED4-vfinal-atec.pdf (PDF, not read in full).
- **ZAP** (zona de acesso privilegiado), in every dwelling including a moradia: **2 copper (RJ45) + 2 coaxial + 2
  fibre** outlets, all cabled, adjacent outlets < 20 cm apart, place chosen by the designer (§4.2.1) [L].
- **Salas, quartos and cozinha** (except the room with the ZAP): each **1 mixed outlet copper + coaxial** (or 2 outlets
  < 20 cm apart) (§4.2.2) [L]. Bathrooms, halls, balconies: not required [U].
  → check: every quarto / escritório, sala and cozinha needs a data RJ45 and a coaxial; one room holds the ZAP.
- Cat 6 copper at least; single-mode fibre, SC/APC connectors [L]. ATI: one per dwelling, sized for all outlets, with
  earthing bar (≥ 6 points) and power strip [L/U].

## 6. Project, statements, inspection (for context; not checked on the map)
- Electrical (DL 96/2017, amended by Lei 61/2018): a dwelling is a type C installation; a project by a qualified
  designer is required above 10,35 kVA [C]; below, a ficha eletrotécnica by the técnico responsável [L]; before
  connection, an inspection by an EIIEL, replaced by the installer's termo de responsabilidade at ≤ 6,9 kVA [L].
- Telecom (DL 123/2009 as amended): ITED project and installation by qualified people, each with a termo de
  responsabilidade [L].

## 7. Open questions (to the user)
- Is §2 the company standard as it is, or what changes (per room type)? (proposed from C2503 2026-12-15). Socket counts
  answered 2026-12-17 («Estão certos»); still open: m² per foco, switch / comutador counts, positions.
- ~~«Tomada RJ45» is a data connector: in C2503 every socket is called that. Power sockets «Tomada» and data outlets
  «Tomada RJ45»?~~ Answered 2026-12-17: «Tomada RJ45 são tomadas de rede» — power sockets are «Tomada» (§2).
- Per house: photovoltaic pre-installation; gates; AC pre-installation; EV charging point (PCVE) in houses with a
  garage or parking — DL 93/2025 + Portaria 128/2026/1 (in force 2026-03-27) require ≥ 3 680 VA per point in new
  buildings with parking; single-family houses not explicitly addressed [L/U].
- ~~The C2503 socket heights (30/60/160/180/200 cm): which item at which height?~~ Read from the C2503 plan and legend
  2026-12-17 (colour per height, appliance labels; see `Construção Torres Vedras/docs/desenhos.md`) and applied on the
  map sheet — still proposed, not confirmed.
- Plan positions (focos grid, switches at doors, sockets along walls, appliance order on the worktop) are our proposal:
  confirm with the electrical project.
- ~~CAM, ES, PAT: when does a house get them (rule)?~~ Answered 2026-12-17: «Regra fixa no padrão», changeable per
  house when decided or indicated (§2 «ITED items»). Still to confirm per house (perguntas-por-obra Q24): the CAM
  position at the lot boundary, and the PAT antenna place.

- ~~The open sala/cozinha's fixed counts come from a larger room (TV) and do not scale with area (36,4 m² gets 18
  sockets, 12 switch positions) — scale by m²?~~ Answered 2026-12-17: «número fixo dependendo da divisão» — no
  scaling (§3).
- ~~Escritório takes the quarto rule (4 sockets + 1 RJ45 + 1 coaxial): own rule? Garagem 2 sockets enough?~~ Answered
  2026-12-17: «Estão certos» — no own escritório rule, garagem stays 2 (§3). The socket values per room type are closed.
- From the first check (Vila Real, 2026-12-17), still to ask: dedicated points (dishwasher, fridge, hood; washing machine, dryer;
  hot-water unit) — count them apart? · roupeiros with no socket · exterior sockets (garden, terrace) · AC system and
  hot-water system per house · where the quadro and the ATI / ZAP go.

## 9. Checks run
- 2026-12-17 Vila Real (first check, report only): every room matched its §2 rule. Findings: ITED copper outlets
  cannot be shown while every power socket is called «Tomada RJ45» (§7); I.S. sockets / towel rail vs volumes 0–2 need
  the bathroom layout (§4); a 2,50 × 2,40 sliding door from the sala to the garden is counted as a window, so no
  exterior light by it (§2 ⚠); the open room's 18 sockets need ≥ 3 socket circuits (§4, 8 points per circuit) and the
  house will likely pass 10,35 kVA (electrician's project, §6). Proposed JSON changes (rename «Tomada RJ45» → «Tomada»
  for power — done 2026-12-17, escritório rule, dedicated points, sockets per m², floor-level openings counting as doors for exterior
  lights, I.S. volume note) wait for the user's answers. The tool now lists each room's openings (size, sill, to the
  floor) so the next check sees them.

## 8. Recent changes worth knowing (2015–2026)
- Portaria 252/2015: RTIEBT §722, EV charging [C].
- DL 93/2025 and Portaria 128/2026/1 (2026-03-27): EV infrastructure in new buildings with parking, ≥ 3 680 VA per
  connection point, to §722 [L]; existing installations to adapt by 2026-12-31 [L].
- DL 15/2022 self-consumption: no prior control up to 700 W without export (800 W from 2026-08-28, per DECO); simple
  prior notice above, up to 30 kW [L].

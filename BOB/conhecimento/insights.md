# Insights — our technical insights and suggestions to the user

Asked for 2026-10-21: "Obrigado pelo insight depois grava junto com uma lista de insights que tenhas por favor"
(`registo-conversas.md`). One entry per insight: **date** — the insight (why → what we suggest) — where detailed —
**status** (told + his reaction / accepted / their practice / open / closed / not yet told). Kept by
`guardiao-detalhes`; add every new insight, newest at the end of its section. Not the rulebook: a rule changes only when
he answers (`metodo-construtivo.md`). Condensed 2026-10-28 (history in git).

## Told to the user
- **2026-12-15** — **Madre joints must sit on a lamelada under that madre line; no madre piece under 1,0 m (the user said «Sim,
  investiga» to our question about 0,25 m madres in Vila Real).** Found: two 0,28 m stubs by the courtyard (run 1,05-4,97 =
  3,92 m > peca_max 3,67, joint on the farthest lamelada); and a real error: joints were picked among ALL lameladas of the
  house, also ones not under that madre line, so with lameladas split and lapped side by side Vila Real had 9 madre joints
  with no lamelada under them; the ridge was also cut 0,96 + 0,81 for no reason (the section-change rule added a joint on
  the last short lamelada). Fix in `casa_planta.py`: joints only on lameladas crossing the madre line; new
  `estrutura.madres.peca_min` 1,0 m; ridge changes section only on the first and last long lamelada. Vila Real now: 0
  pieces under 1 m, 0 unsupported joints, ridge 1,77 | 1,81 (22x7,5) | 3,57; regression test added. Suggestion: whenever a
  lamelada layout changes (lap, courtyard, wing), check the "Madres (pendentes) - Posicionamento" sheet for stubs: it is
  what exposed this. Status: fixed in the generator 2026-12-15 (told in chat); rulebook entry by `mestre-construtor`.
- **2026-12-15** — **Lamelada lap length (the user's question: "que diferença faz 0,30 ou menos ou mais compriemnto ?").** The wall
  carries the load; the lap only ties the two pieces together and keeps them in line. EC5 minimum bolt distances: end ≥
  max(7d, 80 mm), spacing along the grain 5d → 2 × M12 need ≈ 0,23 m, 2 × M16 ≈ 0,30 m, so 0,30 fits two bolts with margin.
  Shorter (≈ 0,15): one bolt only, the pieces can turn or twist; bearing is full only if each piece passes the far edge of
  the 7,5 cm amarração. Longer: no structural gain (still two beams on the wall), more timber, each piece closer to the
  13,5 m maximum. Suggestion: keep 0,30 and confirm the bolts with the engineer. Status: answered 2026-12-15; bolts to
  confirm with the engineer (reaction awaited). Also asked (open): D2503 cuts the 8,5 m piece from a 13,5 m bar (waste 5 m)
  though a 12 m bar would do (waste 3,5 m) — supplier, price, other? (TV: 18 bars of 12 m, 49,5 m offcuts, vs ≈ 57 m).
- **2026-12-15** — **Next documents per project (standby, the user's words "irão ser os próximos documentos que vamos gerar para
  cada obra"):** mapa de quantidades (ÁREA TETO/PAREDES - GESSO CARTONADO AT1 / hidrófugo / ignífugo, ÁREA PAREDES -
  CERÂMICO, ÁREA CHÃO - DECK, montantes para teto e calhas de suspensão, from the Torres Vedras example) and mapa/planta de
  eletricidade. Not started; tracked in Torres Vedras `docs/estado.md` and the generator roadmap in `discovercasa.md`.
  Status: standby by the user's decision.
- **2026-12-15** — **Module joints on OSB board joints; faithfulness checks; lamelada joint.** (1) Asked "lengthen P02.2,
  shorten P02.1 to save studs?": by itself no (2,55 / 0,33 still 9 vertical pieces) because every board joint (grid over
  the whole wall) needs a stud; moving the module joint ONTO the board joint (0,60 / 2,275) saves one stud and removes two
  studs 1,2 cm apart. The generator does it on every wall (Vila Real 437 → 433 members). (2) A plan-reading check that only
  looks at overlaps (list e) cannot see a lost wall: added f) drawing walls with no module and g) modules on no wall —
  generation compares the output with the drawing in both directions (the missing 0,6 m wall beside the bedroom was found
  that way). (3) Lameladas max 13,5 m (his): Vila Real's 13,88 m split over the interior wall under the ridge (5,75 + 8,12);
  ours: butt joint over the wall axis — ask how he joins them (steel plate / overlap), and prefer a joint where the beam
  bears on a wall, never at mid-span. Status: told in chat 2026-12-15; the lamelada joint DECIDED 2026-12-15 (his words:
  "sobrepostas lado a lado as lameladas" = option b, side by side, bolted; generator laps 0,30 centred on the wall, Vila Real
  5,91 + 8,27 m; ours to confirm: lap length, bolts number/diameter). The f/g item:
  DECIDED 2026-12-15 (his words) — non-empty lists f/g (and a, b, d, e) → warn «POSSÍVEL FALHA …», generate the documents
  anyway, never block (implemented, `notas_falhas`). Ours, not done: print the possible faults on the Módulos PDF too.
- **2026-12-15** — **Roof geometry (number of slopes, direction, % ) is a drawing fact, not a method choice.** The generator
  applied "uma água" to Vila Real ARQ.8 whose roof plan shows two slopes at 8 % with a ridge on the P07/P08 line, and filled
  the I.S. courtyard in → user: "impensável". Now read from the roof plan (`cobertura_desenho.py`); the method only fills in
  when there is no readable roof plan (then "confirmar"). Ours, to tell: (1) ridge madre pair at 0,115 between axes, each
  madre with its own 11-deep prumo (ridge 0,6 m above the lameladas at 8 %); (2) lameladas 13,88 m (measured; answered 2026-12-15: max 13,5 → split over a wall, entry above) — suggested bearing them on
  the interior wall line under the ridge to shorten them (user decides). The 7,5x11 question is unchanged by the roof.
  Status: user's reply to the question 2 still to be given by the caller.
- **2026-12-15** — The Gerador's plan reading must not be trusted by "no errors on the drawings tried": module overlaps in
  plan (walls on one line, walls continuing an outside wall) went unseen until the user circled them → a geometric check
  "módulos sobrepostos em planta" is now a pre-sheet list (e). Still open: the Vila Real I.S. courtyard (2,58 × 1,50 m) is
  filled in as house (hidden one-slope roof cannot span a strip with two bodies) → needs the user's roof answer; until then
  that sheet should be flagged "COM PROBLEMAS" per the release policy. Status: told; superseded the same day — the drawing's roof plan answers it, the courtyard stays open (entry above).
- **2026-12-14** — Rules that force the stud layout can contradict each other (131 clear gaps outside 0,40–0,50 on Vila Real
  ARQ.8, all forced by mandatory studs at ends / jambs / OSB joints) → treat 0,40–0,50 as a target and report forced cases
  (done), and decide whether a short gap < 0,40 next to a jamb is acceptable or should be solved by moving the OSB start /
  using a nogging; also the 2,55 m module cap makes 2,5 m openings site-built (yellow) → check cost per house. Detail:
  `sistema-construtivo.md` «Gerador rules from 2026-12-14». Status: **not yet told** (to include in the reply).
- **2026-09-24** — ETICS with XPS is vapour-tight on the cold side of a timber wall (outer OSB ≈ 99 % RH vs ≈ 70 % with
  wood fibre) → a vapour-open ETICS board and / or a sealed OSB 15 inside; XPS only after an EN ISO 13788 check —
  `sistema-construtivo.md` §3 B, Sobral #19 — **told** (explained again on request); XPS or vapour-open: **open**.
- **2026-10-15** — 22×7,5 at 1 m over ≈ 8 m free is at the bending limit with high long-term sag → engineer per house —
  `sistema-construtivo.md` §6, TV #6 — **told**; "O nosso limite é precisamente 8 metros portanto tranquilo, nós sabemos
  que assim não irá ceder"; the engineer check stays our advice.
- **2026-10-15** — the architect's 1,3 % hidden-roof slope is below a 5-rib panel's minimum — TV #8 — **closed** (built
  at 6 %, D2503).
- **2026-10-16** — a hidden gutter behind a timber parapet needs an **overflow (ladrão)** through the parapet, the lining
  continuous up under the chapéu — §6, TV #4 — **told**, explained 2026-10-20 ("explica-me o que é um ladrao mas penso
  que não"); his answer after it: **open**.
- **2026-10-16** — 6 % on ≈ 8,2 m glulam loses slope to creep near the gutters (≈ 4 % in time), and 6 % is under the
  ≈ 7 % (4°) some makers ask → the panel's data decides — TV #6, #8 — **told in part** (panel asked, deferred); **open**.
- **2026-10-19** — 2,21 = 5 bays = the longest whole-bay module under the 2,55 road width — §2b — **closed** (transport is
  theirs to solve, 2026-10-21; exterior modules up to 3 m).
- **2026-10-19** — with no packing, laser-check the base under the interior walls before the beams — TV #6 (f) —
  **already their practice** ("nós usamos um laser para verificar isso, exatamente como sugeriste").
- **2026-10-20** — downpipes inside the cladding work if sized (≈ 1 cm² per m²; the 35 mm cavity is too shallow for
  ≈ 37–46 m²), jointless or sealed, inspectable, with an overflow at every hidden gutter and the foot into a drain;
  outside is easier to maintain — §6, TV #9 — **told** (he asked "qual a tua opinião já agora?"); reaction not recorded.
- **2026-10-20** — the chapéus look continuous but a 17,5 m wall cannot be one sheet (3–6 m folders): tight butt joints
  of the same colour — §6 — **told**; what goes under them: he will confirm (reminder).
- **2026-10-20** — two windows closer than a 0,32 pier moved apart to make it (as D2503 on P18) — **accepted** for two
  windows ("desde que sejam duas janelas"); with a door: **open**.
- **2026-10-20** — corrected answer: with 2,5 cm clearance the TV table's frames fit D2503's openings only for the doors in
  width — TV #20 — **told**; his reply: **open**.
- **2026-10-21** — on 22×7,5 beams hang the false ceiling below the ring, as at TV — §5 — **told**; "Sim" (already
  explained by him).
- **2026-10-21** — D2503's lameladas 8,50 / 11,00 = the outer depth, the beams now stop at ≈ 8,28 / 10,78 — TV
  `cobertura-D2503.md` — **closed**: "Sim normalmente cortamos para "encaixar"".
- **2026-10-21** — hips and valleys: a laró at 90° falls at the face slope ÷ √2; bias-cut panels (≈ +10–15 %, the laró is
  where leaks happen); the ridge rises with the width (9 m at 26° → ≈ 2,2 m) — §6, `construcao-madeira.md` §4 —
  **told**; minimum 15 % on the faces ("A inclinação mínima da cobertura à vista é 15 %." → larós ≈ 10,6 %); "Obrigado
  pelo insight" (this list); ridge height: "Isso é tranquilo, don´t worry mas anota na mesma".
- **2026-10-21** — a 4-água roof costs more than 2 águas with empenas (hips, caps, gutters on four sides), partly offset
  by no gables — **told**; moot for the configurator since 2026-10-28 (only roofs with empenas).
- **2026-10-21** — where a wing opens into the body the beams there lose their wall → a glulam header wall to wall
  carries them — spec §11 — **accepted 2026-10-28**: hangers "estribo de asa externa" (2026-10-22), "Prendem-se as vigas
  laranja" (the header); its section and bearings ours (below).
- **2026-10-21** — under an exposed roof a 2,40 rough top (the 2,20 janela de correr + estore — doors take no estore)
  needs ≈ 2,56 of pé direito → **closed 2026-10-28**: "Apenas precisamos de 20 cm portanto seria 2,40" and "opção a"
  (the exterior modules made taller).
- **2026-10-21** — a squarish main body of an L takes its ridge along the junction, so the wing meets its slope in larós;
  a wing wider than the body runs across it — `telhado.py` — **told**.
- **2026-10-21** — the U's hidden ridge sat off-centre over the arms (one ridge through every strip) — **told**; the
  2026-10-28 morning answer (ridge mid main block, every slope ≥ 1 m) told as our point (5) → **closed 2026-10-28**: "nós
  tentamos sempre só fazer uma água … nesse caso fariamos apenas uma água para a cobertura toda"; two slopes only as the
  fallback (`sistema-construtivo.md` §6).
- **2026-10-22** — on a squarish L in 2 águas the ridge direction is a trade-off (along the junction: larós, beams the
  long way — glulams + a header; along the long side: 22×7,5 on the walls, the wing abutting the gable) — rulebook §7,
  L49 — **told**; "Num L quase quadrado em 2 águas, que direção de cumeeira preferes?": **open** (not answered).
- **2026-10-27** — "Várias águas, com empenas à vista" built as **misto**; on his U it is asymmetric (one arm hipped as a
  pyramid, the other gabled) — **told 2026-10-28**: "Tranquilo depois se necessário removemos essa opção" (kept).
- **2026-10-28** — the glulam header (200 deep) is shallower than the 22×7,5 beams it carries; its ends are point loads on
  the modules → a header ≥ the beam depth, posts under each end, no module joint there, sized per span (past ≈ 4 m:
  engineer) — §6 — **told**; he asked "Porque razão? Explica-me melhor por favor" → explained in the reply the same day;
  his reaction: **open**.
- **2026-10-28** — at the 0,55 beirado a rincão / laró tail runs ≈ 0,78 m free (past the audit's 0,75) — **told** →
  "Beirado vamos definir um máximo de 50 cm se vires que é problemático em algum dos modelos podemos dimnuir nesse
  modelo" (tail ≈ 0,71 at 0,50) — **closed**.
- **2026-10-28** — how purlin ends are fixed against a rincão / laró — **asked** → "estribos." — **closed** (the product:
  below).
- **2026-11-07** — Step Inside Phase 0 audit: five client drawings are tracked in the public repo since 2026-10-30
  (4 `.dwg` under `Construção Torres Vedras/desenhos/`, one of them the topographic survey, and 1 `.skp` under
  `Construção Sobral/modelos/tipo1/`); `.gitignore` covers `*.dwfx` and `*.pdf` but not `*.dwg` / `*.skp` → this breaks
  his rule of 2026-10-30 ("client drawings stay local, not in Git") and exposes client data publicly → untrack them
  (`git rm --cached`) and add `*.dwg` / `*.skp` to `.gitignore`; purging the history is a separate decision (it rewrites
  the public history) — `step-inside/docs/audit/current-architecture.md` — ~~proposed, awaiting the user~~
  **done 2026-11-07** (user: "não os apagues apenas faz com que não exista acesso público", "Tirar do Histórico"): the
  5 files were purged from the whole history of Discovercasa/design (`main`, `hub/inicio-projetos` force-pushed),
  `.gitignore` now has `*.dwg` / `*.skp`; files kept locally and the 4 DWG in the hub's private storage; backup bundle
  of the old history local only. **Open:** (a) GitHub serves the old commits by SHA until GitHub Support purges them
  (only the user / an org owner can ask; add also the Sobral-coordinates commits bc09b0d, 04d198a, history rewritten 2026-11-09); (b) old clones must be re-cloned, else a push brings the files back; (c) the
  Sobral `.skp` is not in the hub's documents — the user can upload it there.
- **2026-11-07** — Step Inside phase order: the spec runs Unreal (Phases 4–5) before AR (Phase 7), but this PC (i7-4790K,
  16 GB DDR3, GTX 1050 Ti 4 GB, Z97 board) cannot serve Unreal 5 and a GPU alone is not advised → do Phase 7 (AR, GLB /
  USDZ) right after Phase 3, before Unreal; the client already gets a 3D / AR view, and the Unreal / GPU spend (needs his
  approval anyway) can wait — same audit report — **proposed, awaiting the user**.
  **Accepted 2026-11-07** (user: "ok podemos avançar por essa rota", hub decision 18 decidida; checkpoints reordered (hub display order reverted to the phase numbers 2026-11-09, see registo; the work order stands) 0, 1,
  2, 3, 7, 4, 5, 6, 8, 9) **with a condition:** the AR must be realistic too, not flat-coloured materials (see next entry).
- **2026-11-07** — Step Inside realistic AR on phones: reached with real PBR textures (colour, relief, gloss, 2K) made in
  Phase 3; battens and other relief as normal maps instead of geometry (phone limits ≈ 100k triangles, 2048 textures,
  ≈ 10 MB); ambient occlusion baked into the textures but no baked ground shadows (the phone draws them); frames, glass
  with reflection, sills, flashings and gutters modelled. **Limit:** AR will not reach the Unreal level (spec §8); the
  Unreal visit stays the photorealistic one. AR files of ≈ 10 MB fit Supabase private storage with temporary links, so
  the first tests do not need all of Phase 6. Approval: AR next to photos of the built Torres Vedras house (one iPhone,
  one Android). **Request to the user (open):** photos of the real materials (ripado, capoto, painel sandwich,
  caixilharia) so the textures match what DiscoverCasa builds; otherwise photos / free CC0 libraries (nothing paid
  without approval) — `step-inside/docs/audit/current-architecture.md` §14, hub Phase 3 and 7 tasks.
- **2026-11-07** — Step Inside workstation = his home PC (Ryzen 9 5900X, 32 GB DDR4, RTX 2060 6 GB, 2 SATA SSDs with
  15 GB / 83 GB free, no NVMe): a good base, no new workstation needed. Disk is the first limit, VRAM the second →
  (a) buy a 2 TB NVMe before installing Unreal; (b) keep the RTX 2060 until the first Unreal test (Phase 4) and decide
  the GPU with numbers (temporary deviation from spec §6.2, RTX 5070 Ti 16 GB; if replaced: RTX 5060 Ti 16 GB cheapest,
  5070 Ti per spec; check PSU and case first); (c) 64 GB RAM (2 × 16 GB DDR4-3200) only when needed; (d) at Phase 4
  install Unreal 5.8, Git, Python (BOB tools used with Blender 4.4, untested with the 5.2.2 there), Visual Studio only
  for C++; (e) purchases can wait for Phase 4 (Phases 1–3 and maybe 7 do not need this PC); none without approval —
  `step-inside/docs/audit/current-architecture.md` §8.1, hub decision 3 — **status: approved 2026-11-07** (user: "Sim, aprovo"
  to "disco NVMe agora, placa gráfica só depois do primeiro teste"; hub decision 3 decidida, task 154 in the Phase 4
  checkpoint). Nothing is bought before Phase 4; the user buys it. **Still pending:** PSU wattage and case (needed only if
  the GPU is replaced), whether the home PC may hold client drawings, phase order (Phase 7 before Unreal).
  **2026-11-07 update:** the user asked to note these open items in the description of hub task 154 and to go on with
  the next tasks (they remain open; also the Cloudflare panel access, task 47).
- **2026-11-07** — Step Inside Phase 1, second test project: Torres Vedras (flat, built, as-built D2503 available) plus
  **Sobral Tipo 2** (sloped site, legible survey) → the pair covers both extremes (flat as-built house; sloped site with
  terrain) with the data we already hold — `step-inside/docs/fase1/README.md`, hub decision 17 — **proposed, awaiting
  the user**. (Superseded 2026-11-07, see registo: the user chose **Sobral Tipo 1**, flat lot, same engineer drawings.
  The "sloped site" case of the spec is now covered only by Torres Vedras' real survey, if it has a slope — it has a
  retaining-walls drawing "muros"; to confirm. Hub decision 17 decidida.)
- **2026-11-07** — Terrain sources for Phase 2: in Torres Vedras the survey DWFx / PDF has the heights drawn as outlines
  (no text) → export the DWG to DXF (a DXF carries the points as data); in Sobral the architecture set (sheet 2 survey
  1:500, sheet 4 terrain modelling) has the heights as readable text → best candidate for the first real terrain. No CRS,
  datum, survey date or precision found in either (recorded as MISSING in the provenance) → ask for them with the survey
  — `step-inside/projetos-teste/`, hub decision 17 — **told in the Phase 1 report; open**.
- **2026-11-07** — The differences between the as-built D2503 modules and the architecture plan (sliding doors 2,40 vs
  2,20, entrance 1,04 vs 0,91, service door 0,94 vs 0,80, windows sill 1,035 / tops 1,785–1,985, interior doors 0,87 vs
  0,80, pé direito 2,50 vs 2,60, roof 6 % vs 1,3 %) are now reported automatically by the Phase 1 provenance tool, D2503
  prevailing → useful input for the Torres Vedras "telas finais" (as-built drawings) — `step-inside/projetos-teste/
  torres-vedras/relatorio.md` — **recorded; raise when the telas finais are done**.
- **2026-11-07** — Step Inside Phase 1 limitation: only the "planta de arquitetura" input has provenance; the engineer-drawings
  input (Sobral, `estrutura_dc.py`) needs its own adapter (new hub task); opening positions stay those of the plan —
  **open (hub task)**. **Done 2026-11-07** (hub task 155): the engineer-drawings input now has provenance (panels,
  openings, walls/doorways from the architecture, removed panels). Opening sizes stay INFERRED (the engineer draws
  openings as gaps; Sobral revisao-tecnica #5); a door under 1,90 m clear is flagged for review.
- **2026-11-08** — PT survey sheets: the decimal point of a spot height marks the surveyed point; reading the label origin
  instead shifts points by metres at 1:500 and biases heights on slopes (0.28 m median here vs 0.04 m) — **applied** in
  Step Inside's reader.
- **2026-11-08** — Two independent drawings of the same ground (spot heights and contours) let us check a survey without
  the surveyor: points vs contours median 0.04 m on Sobral; points that disagree with both neighbours and contours
  (beyond what the slope explains) are set aside for a person to look at — **applied**.
- **2026-11-08** — Placing a house: written corner coordinates + the outline on the implantation sheet give a dimension
  check of the finished model (Sobral house P: model 10.011 × 6.261 m vs drawing 10.02 × 6.255 m) — **applied**.
- **2026-11-09** — CAD survey files may hold several shifted copies of the survey in model space (one per sheet; Torres
  Vedras: 3 copies ≈ 100 m apart): pick the copy whose written GNSS coordinates match the drawn points — **applied**.
- **2026-11-09** — When the architect's proposal is drawn over the survey in real coordinates, fitting the model's walls
  to the walls' hatches places the house exactly, with no corner labels needed (Torres Vedras: 154 of 163 points on the
  walls, median 1 mm) — **applied**.
- **2026-11-09** — Contours exported as "3D" polylines at z = 0 carry no heights: never use them as heights (use the
  3D points / height texts) — **applied**.
- **2026-11-09** — A stable technical material ID independent of the builder and of the client-facing name (spec §3.4)
  lets the same visit pipeline serve third parties: each builder only adds a mapping file
  (`step-inside/materiais/mapeamentos/<builder>.json`) to the common catalogue — `discovercasa.md` Step Inside —
  **applied** (Phase 3).
- **2026-11-10** — Scene Viewer (Android AR) rejects any glTF extension it does not support (UNSUPPORTED_GLTF_EXTENSION_USED;
  supported: KHR_materials_pbrSpecularGlossiness, KHR_materials_unlit, KHR_texture_transform), even one only in
  `extensionsUsed`, and silently falls back to the web page (the hub). Blender's glTF exporter adds KHR_materials_*
  extensions automatically when a Principled BSDF has non-default values (e.g. specular 0 on the occlusion film
  AR_OCLUSAO) → every GLB meant for Android must pass `step-inside/ferramentas/ar/scene_viewer.py` — `step-inside/docs/fase7/README.md`
  «Versão 7.3» — **applied 2026-11-10**, waiting for the phone test. Update 2026-11-10: server logs proved the Google
  app never fetched the model, so the extension was not the cause of the symptom (still a real Scene Viewer rule).
- **2026-11-10** — To debug a phone-only failure without the device, read the Supabase edge logs (user agent per
  request): they show which app actually fetched the file — **applied 2026-11-10**.
- **2026-11-10** — Android AR needs an ARCore-supported phone with «Serviços Google Play para RA»; on phones without it
  neither Scene Viewer AR nor WebXR AR opens (the page just reloads), so the client page must detect it and offer the
  3D view («Ver em 3D») — **applied in the hub 2026-11-10**. **Updated 2026-11-10 (round 1 of the test page):** WebXR AR
  was reported as supported on a recent Xiaomi phone (Android 15, Chrome 152) and AR still failed, Google's own sample
  too; so «supported» is not enough. The client page must fall back to the in-page 3D view automatically when AR does
  not open, not only when AR is reported missing.
  **Confirmed 2026-11-10 (round 2):** the Redmi Note 14 Pro 5G is NOT on Google's ARCore supported-devices list; Chrome
  said AR supported (only a «maybe»), yet the session failed with NotSupportedError, and Scene Viewer flashed a Google
  app window and opened nothing. The hub now falls back to the in-page 3D view automatically if the page is not hidden
  within 3 s after «Ver em AR · Android», with a «Ver na Play Store» button — **applied 2026-11-10**.
  **Superseded in part 2026-11-11:** «no ARCore» explains only the Xiaomi; the Scene Viewer failure on the other phone
  (Pixel 6, ARCore works, Chrome's AR opens) is a Google app bug, see the next insight.
- **2026-11-11** — Do not depend on Google Scene Viewer for Android AR on the web: a Google app update can break it for
  everyone (regression in Google app 17.66–17.72 since about 2026-10-23: Scene Viewer closes ~90 ms after launch, also
  with Google's own sample; github.com/google-ar/arcore-android-sdk issues 1795 and 1797, open on 2026-11-11). Chrome's
  own AR (WebXR via model-viewer, ar-modes "webxr quick-look") is the primary Android path; Scene Viewer only as an
  extra. Phones without ARCore stay in 3D — **applied 2026-11-11** (version 7.5), `step-inside/docs/fase7/README.md`.
  Added 2026-11-11 (user asked «é possível instalar o ARCore?»): ARCore installs from the Play Store only on phones on
  Google's list; on the others the Store refuses it; sideloaded APKs are not an option (no calibration, security,
  cannot be asked of a client). Client rule: iPhone AR; Android on the list Chrome AR; Android off the list 3D.
- **2026-11-11** — Cost of materials: for each linked product take, among the Hub prices in the link's unit, each
  supplier's latest price (the Hub keeps older prices of the same supplier as separate rows), then the cheapest with
  discount; without this, April prices would compete with November ones. Torres Vedras: 30 of 54 lines priced, 23 828,43 €
  without VAT (materials only). All links are inferred until the team confirms them (hub task 168) — **applied
  2026-11-11** (`public/js/orcamento.js`, `orcamentacao/ligacoes.json`).
- **2026-11-11** — Data quality of the Hub price list (to raise with the Hub side): «Pladur Verde» is an electrical box;
  some Mundimat rows have length/width/thickness swapped; «Tela Traspir House HT 95» width 0.05 instead of 50 m;
  «XPS PAREDE - 60MM» categorised «Cobertura»; the Tremolo supplier (Spain) has VAT 0 (reverse charge: Portuguese VAT paid
  separately, so «with VAT» totals understate it); older prices of one supplier kept as separate rows. Suggest an
  automatic sanity check on import (dimension plausibility, VAT by supplier country) — **open**, to tell the user.
- **2026-11-11** — Price composition: the user's own list of price parts (2026-10-20) has no margin; the «margem» parcel in
  `orcamento_parcelas` (migration 0017) is Claude's addition. Without it the final price would equal cost + VAT: ask
  whether a margin exists, its %, and on what base (or whether it is already inside the other parcels, e.g. mão de obra)
  — **open**, hub task 169 note 7.
- **2026-11-11** — VAT: 23 % is the normal rate, but a 6 % rate may apply to construction contracts (empreitadas) of
  housing for own permanent residence or for rent (DL 97/2026, verba 2.42 of list I of the CIVA; works started
  23/09/2025–31/12/2029; value cap 648 000 € or 660 982 €, sources disagree: check the decree). It changes the final
  price by about 15 %. Decide with the accountant; the configurator may need to ask the client if the house is their
  permanent home — **open**, hub task 43 / 169 note 8. Researched on the web, not yet checked against the decree text.
- **2026-11-19** — **"Casa CL" = Ribamar's modules as built**: the 2026-09-30 sheets are byte-identical to the hub's
  «Ribamar Módulos» and their plans match Ribamar's architecture; the company draft's foundation list is also "Copiado de
  Ribamar". Why it matters: rules cited "Casa CL" (company document) came from one real house, so its project features
  (RAL 8017 roof, gable-end modules below the parapet, 1,69 interior openings) must not become company rules without
  asking → Ribamar's facts kept in `Construção Ribamar/docs/` — **raised in the 2026-11-19 reply with the Listagem's open
  questions; confirmation pending**.
- **2026-11-19** — brand colours: real estate leans on blue (trust) or black/gold (luxury), but no good evidence that a
  colour sells; what works is fit and being recognisable, and an all-blue market does not tell anyone apart → a palette
  from the product itself (Tremolo brown, anthracite RAL 7016, warm whites, the plot's green, the logo's yellow only as
  accent), neutral backgrounds on client pages — **told; declined** ("vamos manter como estão então"): colours stay.
- **2026-11-26** — Unreal VR (forward renderer, baked light): three traps that look like modelling or lighting faults.
  (1) **Nanite**: glTF imports come with Nanite on; the forward renderer has no Nanite, so it draws — and Lightmass
  bakes — each mesh's simplified fallback (relative error 1.0). Thin build-up boards move: the hidden OSB pokes through
  the plasterboard (dark wedges at wall/ceiling joints), gaps open at corners, lightmap UVs warp. Turn Nanite off for VR
  (`vr_preparar.json` `"nanite": false`). Found by casting camera rays at the triangles (the first hit was the OSB, 1.5–3°
  off), while Blender and the GLB had the boards exactly parallel. (2) A **stationary sun** lights translucent surfaces
  live without its baked shadow: glass indoors turns into a white sheet and windows go hazy from inside → glass on its
  own lighting channel. (3) **Mirrors** reflect only the reflection captures (grey) unless they get a planar reflection,
  and in the forward renderer the material itself must have "Planar Reflections" on (plus `r.AllowGlobalClipPlane`).
  Hidden build-up layers get the smallest lightmap (4 texels): almost no bake time. (4) The **volumetric lightmap's first
  sample layer is bright**: start the Lightmass importance volume well below the floor (−1.5 m), or every volumetric-lit
  object blends with it up to the next layer (the lower 30 cm of all furniture glowed white). (5) **Volumetric-lit
  objects bounce no light in the bake**: big light pieces (white kitchen units) must keep lightmaps or the walls and
  ceiling round them go dark; only dense scanned meshes stay volumetric. Found with 2-minute preview bakes as the test
  loop, switching one thing off at a time.
  Status: applied in `step-inside/ferramentas/unreal/` 2026-11-26; told the user 2026-11-26.
- **2026-11-26** — Realism of the VR/pages vs Twinmotion: same engine, the gap is content. (1) **Furniture**: the 16
  Poly Haven scans are already real; the 11 parametric boxes (kitchen, island, fridge column, wardrobe, vanity, beds,
  dining table, toilet, shower, TV) are what looks fake, and Poly Haven has no modern beds, toilets or kitchens. So:
  made-to-measure pieces (kitchen, wardrobes, vanity) stay parametric (they must fit each house) but get real detail
  (door and drawer gaps, handles or gola, plinth, worktop thickness, sink, tap, hob, oven, hood) and library textures;
  sanitary ware, taps and appliances from the manufacturers' free 3D/BIM models of what DiscoverCasa installs (the client
  sees the real product); loose furniture and textiles (beds, sofa, table, rugs, curtains, bedding) from an Unreal-ready
  pack (Fab, with LODs: needed for 90 Hz on the RTX 2060) for the real project — paid, so only with the user's OK.
  (2) **Surroundings**: Twinmotion-style examples use a library (trees, people, cars), a map context (OpenStreetMap
  massing or Google photorealistic 3D tiles) and a photo sky. Closer to the real site: a **360° photo taken on the plot
  at window height** as the backdrop of the window views (VR and 360 tour) and a **drone photogrammetry flight** of the
  plot and neighbours (RealityScan/RealityCapture) for the page's aerial view and the near surroundings in VR; open
  data (terrain + orthophoto + OSM buildings) when there is no site visit; Google 3D tiles only streamed in a web view
  (key with billing, attribution, no storing; blurry at ground level and outside cities). (3) **VR at the client's
  home** needs a PC with a graphics card and the headset; for the paid VR level: a session at DiscoverCasa with our PC,
  a standalone Quest build (far less realistic) or cloud streaming (cost per hour).
  Status: told the user 2026-11-26; photo sky downloaded and prepared (`ue/ceu_hdri.py`). **Declined**: a paid library
  («Pagar uma libraria está fora de questão»); drone/site photos not viable for every house (simulate instead).
- **2026-11-26** — The 3D is the base service: build ONE Blender scene per house and derive the rest from it. Today
  there are two pipelines (the page's `ferramentas/pagina/casa_blender.py` + `interior.py`, and Step Inside's visit
  model + `interiores/`) with two furniture sets. One scene → web 3D (Cycles light baked into lightmaps), 360° tour
  (Cycles renders at the tour points), AR (the same GLB reduced: ≤ 50k triangles, few materials), VR (the same GLB, full
  detail, to Unreal; the tour points as start/teleport points). Shared once: the furniture library (by style, each piece
  with LODs: high for renders/VR, medium for the web, low for AR), the material catalogue, the sky file, the
  surroundings, the points. To test: the Cycles light bake reused in VR instead of Lightmass (2 h 17 min).
  **Furniture without a paid library**: interior styles as style sheets (palette of 3–4 CC0 photo materials, colours,
  shape language: legs, edges, proportions) built from the user's reference images; every piece of a room from one
  style (no clashes); pieces remodelled with real detail (rounded edges, seams and piping, cushions and bedding shaped by
  Blender's cloth simulation, door gaps, handles) and approved one by one against the reference (close-up Cycles render
  beside it); free makers' models for sanitary ware and appliances; Poly Haven pieces only where they fit a style.
  **Sky**: a photo sky (HDRI, chosen per house by time of day and weather) with our own sun aligned to it beats a drawn
  sky wherever the sky shows (windows, exteriors, reflections); the drawn (Nishita) sky stays for exact sun studies (a
  movable sun). Use sky-only HDRIs and our open-data surroundings (`envolvente.py`) for the ground, so the photo never
  fights the real site. Status: told the user 2026-11-26.
- **2026-11-26** — Consistent realism across 3D, tour, AR and VR. (1) **AR**: 50k triangles is Google Scene Viewer's
  guidance (ideal ≤ 50k, warning above 100k, ~10 MB, ≤ 2048 px textures, ≤ 10 materials), not a wall — go to 100k
  where furniture shows it. What limits AR realism more is the phone viewer: it lights the model itself and ignores our
  baked light. Keep the look by baking the full model's detail into normal maps of the light one and our light (at
  least ambient occlusion) into its textures; later, on Android, our own viewer (WebXR, the web 3D with its baked light);
  on the iPhone, today, only Quick Look. (2) **A material with no exact texture** (the Ribamar Tremolo): drawn in code
  from the maker's catalogue (board 22 × 135, profile, the swatch circled by the user), colour tuned until the sunlit
  façade measured like the swatch on the web 3D, then the user's notes (fewer tones, varnish). Best for the products on
  every house (Tremolo, vinyl floor, tiles, sandwich panel): photograph the real sample flat in shade with a grey card
  and make the texture ourselves (colour, relief, gloss) — free and exact; belongs to hub task 156. (3) **Vegetation**:
  photo-scanned CC0 trees and shrubs (Poly Haven: island trees, jacaranda, searsia, shrubs — already in the library)
  reduced to levels of detail (full for renders, reduced for the web and VR, cards far away), never procedural crowns.
  Status: told the user 2026-11-26.
- **2026-11-26** — Materials made from a reference (user rule: when no free library has it, Claude develops it from
  a reference, ultra-realistic, in Blender and Unreal). One PBR texture set per material, at real size, tileable,
  2k–4k: colour, normal (+ height), roughness, ambient occlusion, and coat/sheen where the product has it — the same
  files in Cycles (3D, tour), the web 3D, AR and Unreal. What makes it read as real: the product's own geometry in the
  relief (profile, joints, pores), roughness that varies (never one value), slight colour variation at two scales (no
  visible tiling), edge wear only where real. Calibrate in a neutral "light booth" scene (grey card, daylight) against
  the reference, side by side, before it goes into any house. A photo of the real sample (grey card, shade) beats any
  reference image: use it for the products DiscoverCasa installs. Status: told the user 2026-11-26.
- **2026-12-01** — A client's volumetry / site page can be off in scale. The Senhora da Hora volumetry page drew the
  building 37,2 × 18,9 m; the satellite at known zoom scale gives 33,6 × 18,3 m (stretched 11 % along one axis, 3 % across).
  Always measure the existing building on the satellite (known zoom scale) and cross-check with Street View (floor pitch
  2,9 m, not the page's 2,85) and a solved Google Earth camera before modelling; method in `levantamento-sitio.md`.
  Consequence: the page's apartment drawings (T1, T2) may carry similar errors — the T2's east windows matched Street View
  within 0,3 m once moved to the north end; the T1's did not (check each against the facade grid before stage 5;
  `Apartamentos Senhora da Hora/docs/estado.md`). Supersedes "about 37 × 19 m" in the project item below. Status: **aplicado**
  (stage 1 site plan corrected; the user said «Sim, avança» to stage 1, see registo).
- **2026-12-01** — The road map layer of Google Maps (basemap=roadmap) gives roads and building footprints at a known
  scale: better than a client's volumetry page or tracing by eye. Roads are extracted by colour and footpaths separated
  from roads by width; lawns come from the satellite. A user-visible check (a top view of the sketch next to the map)
  caught what the satellite comparison hid (buildings in the middle of roads, a road through a building, badly connected
  roads, road textures in the middle of nowhere: 2 buildings removed, 4 corrected). Do this check before showing a site
  sketch. Status: **aplicado** (stage 1 sketch rebuilt; the user answered «podes prosseguir», see registo).
- **2026-12-15** — Lamelada bars 8 / 13,5 m: the cutting plan now looks for the least waste. The user thinks the supplier
  has two bar sizes, 8 and 13,5 m ("penso que", to confirm). With an 8 m bar, packing the 13,5 m bars first wasted 8 m
  bars (6,5 + 1,5 fill one 8 m bar exactly; the old plan put 6,5 + 6,5 in a 13,5 and 1,5 + 1,5 in an 8: 5,5 m waste). The
  generator now keeps the plan with the least waste of four (the old first-fit plus three bar-by-bar best-fill plans):
  never worse than before, better in 163 of 2000 random sets (about 4,7 m less when better), exact optimum in 295 of 300
  small sets. Former open point (closed): a 12 m bar does not exist (user 2026-12-15: «a) só há 8 e 13,5 m»); D2503's 11 m B from a
  "12 m" bar is a past project's bar, not pursued (with 8 / 13,5 it wastes 2,5 m).
  On the houses generated from their drawings both plans are already the best possible (checked by hand on VR), so
  only the bar sizes change the result: TV 18 bars, 216 m bought with 12 / 13,5 → 243 m with 8 / 13,5 (waste 49,5 →
  76,5 m); VR 139,5 → 143 m (19,2 → 22,7 m). Suggestion told to the user: TV's 11 main-block lameladas of 8,28 m
  (D2503 8,50) miss the 8 m bar by 0,28 m and waste 5,2 m each (≈ 57 m, ≈ 1,1 m³ of 200×100 glulam per house):
  ask the supplier whether lameladas can be ordered cut to length (glulam is usually made to length; stock bars are
  a reseller's), or use the offcuts for other 200×100 pieces of the house.
  Status: bar sizes CONFIRMED by the user 2026-12-15 (only 8 and 13,5 m). The user asked whether DiscoverCasa can cut
  them itself: yes (the Cobertura plan assumes it), but the offcut is still paid, and a TV lamelada cannot be cut to
  8 m (8,28 m is the clear width between the modules' inner faces on the 7,5 cm amarração). Offcut reuse stays open.
- **2026-12-15** — Vila Real: lamelada joints chosen for the least lamelada bought (−13,5 m, one bar less). Two zones of
  13,88 m must be split. Over all combinations with the full pipeline: on the ridge's wall (y 5,87) both zones = 143 m
  bought in 11 bars, 22,7 m waste; the right zone on the wall at y 7,33 (pieces 7,37 + 6,81) = 129,5 m in 10 bars, 9,2 m
  waste: one 13,5 m bar less (−13,5 m of 200×100). The configurator now picks, over all long zones together, the walls
  that buy the least lamelada from the 8 / 13,5 bars, then the one nearest the ridge (the old "nearest the ridge" was
  ours, to confirm). Checked after: 644 pieces, 18 clashes, 0 out (as before), 39 madres, none < 1 m, no joint without a
  lamelada. Cutting-plan code now in `ferramentas/modelo/corte.py` (shared by documents and configurator). Follows the
  user's way: do not rework past projects, compare with the data generated before and optimise the project in hand.
  Status: **done in the generator 2026-12-15**.
- **2026-12-17** — **A generic «electrical-engineer» agent from a public GitHub repo is not usable as is; we built our own
  `eletricista`.** Review: role-only (no data), US basis (NEC, ASHRAE), nothing on RTIEBT, ITED or the DiscoverCasa
  points per room → it would give confident answers on the wrong rulebook. Our agent carries the company standard
  (`conhecimento/eletricidade.md`: points per room proposed from C2503, the user's words, RTIEBT and ITED minimums with
  confidence marks, open questions) and a tool that prints the map's data (`ferramentas/documentos/resumo_eletricidade.py`,
  which rebuilds the model first so another house of the same name cannot feed it). Asked «Crio um agente de eletricidade
  nosso, com as RTIEBT, o ITED e o padrão DiscoverCasa?» → the user: «Sim podes criar». Status: **done 2026-12-17**.
- **2026-12-17** — **Two suggestions on socket counts: more sockets in the escritório (desk), and more than 2 in a
  garagem (workbench).** Why: the escritório follows the quarto rule (4 sockets) and the garagem has 2, which may be
  few for a desk or a workbench. Shown with the counts table; the user answered «Estão certos» → status: **declined
  2026-12-17** (counts stay as in the standard; a house may still change them when decided or indicated, as for CAM/ES/PAT).

## Recorded, not yet told (raise when it fits)
- **2026-12-10** — Review / correction step in the Gerador before generating documents. Why: the user says reading the plans
  exactly is of the utmost importance (every wall, door, window, passage), but automatic reading cannot be guaranteed for
  every architect's style (known gaps: interior doors drawn as sliding rectangles or dashed boundaries; "Vila Real" needed
  seven fixes) → show the walls and openings read, overlaid on the drawing, to confirm or correct (type, position, delete,
  add) before the documents are made; also an ATENÇÃO list of what was not understood. Detail: `discovercasa.md`
  (Gerador failure "Vila Real", 2026-12-10). Status: **feito** — user 2026-12-10 «sim, acrescenta mas isso continuar sem
  tocar nossos tokens e corre apenas com scripts certo?» (yes: plain JS + the Python engine in the browser, no AI);
  step 3 «Rever paredes e vãos» (`BOB/gerador/web/revisao.js`). **Follow-up 2026-12-17:** the user found the step could
  not confirm the «por confirmar» items (right → carry on; wrong → analyse again and try to fix); done 2026-12-17:
  «Está certo» / «Está errado» per item with re-reading of the drawing, «Desfazer», and a «Relatório da revisão»
  download to send back so the reader improves. Status: done 2026-12-17, to be tested by the user on real houses.
- **2026-12-17** — **Plan-reader coverage is still open: every fix so far came from a failure on a new house.** The user
  reports (2026-12-17) it does not work for all plans: sofa and pergola read as walls, walls/openings missed, 10 DWFx
  sheets of one house unreadable, «Não encontrei nenhuma planta». Fixed 2026-12-17 (see `discovercasa.md`, sixth round).
  Open (updated 2026-12-18, seventh round): Ribamar and Gaia are now read (superseded 2026-12-18, see registo);
  still open: Caes (oblique, not buildable by the chain), dashed window swings typed as doors, small (~0,4 m) windows
  missed, time on many-sheet files (Sobral ~7 min). The regression set was used locally this round (7 projects; it
  caught regressions twice: Fernão Ferro bedroom doors and Ribamar's box). Why it matters: "é de extrema importância as plantas serem bem lidas"
  (2026-12-10). Suggestion: keep a regression set of every plan that ever failed (Vila Real, Ribamar, Gaia, Caes,
  Fernão Ferro, Torres Vedras, Sobral, the 10-sheet house) with expected wall/opening counts, run it after every reader
  change (changes tuned on one plan have broken others, e.g. 2026-12-10), and use the «Relatório da revisão» files as
  new test cases. Update 2026-12-18: make it a committed tool that reads a LOCAL, git-ignored list of drawings with
  expected sizes and counts (no client data in Git). Status: suggestion still to tell the user.
  Update 2026-12-18 (eighth round, windows and doors, see `discovercasa.md`): dashed-swing doors typed as windows and
  small (~0,4 m) windows are addressed (opening edges now exact); still open: Caes, a 1,25 m passage with no leaf drawn
  (Ribamar), time on many-sheet files, a 0,46 m "door" at a Ribamar corner. The «Ferramenta de controlo» (committed tool
  above) is still offered to the user. New suggestion 2026-12-18: the control tool should report reader errors per
  project instead of letting them pass as "no plan" — a coding bug made Vila Real's plan vanish silently in this round
  (the candidate search treats a reader error as "no plan"); it was only caught because the control set was compared
  before/after. Status: proposed.
- **2026-12-18** — **Plan reader: from heuristics to a guaranteed result.** The user (2026-12-18) asked how to stop
  fixing one plan and breaking another, and stressed the reader «tem de estar a funcionar na PERFEIÇÃO». Builds on the
  2026-12-17 plan-reader entry above (regression set / «Ferramenta de controlo», and per-project error reporting: not
  repeated here). Five points: (1) the control tool plus an approved reading per test project (every wall and opening,
  type and width, confirmed once); nothing is published unless every approved project reads the same or better; every
  plan that fails in the hub joins the set. (2) Self-check against the drawing's own numbers (dimension chains, opening
  labels, room areas): disagreement corrected or flagged. (3) Doubts flagged with a confidence; the hub's review step
  mandatory for them; the user's corrections saved into the approved set. (4) Better source files: the DWFx files checked
  (Vila Real, Gaia, Sobral) carry only lines and text, no layers or objects; DWG/DXF or IFC keep layers and often
  door/window objects with sizes (reading near exact; Torres Vedras has DWG locally). Needs: whether the architects can
  send DWG/IFC (company decision) and a converter program (needs the user's permission). (5) Replace the fixed order of
  opening rules by evidence scoring (glazing lines, swing, sliding leaves, dimension text, label), type by score with a
  margin, a small margin flagged as doubt; only after (1) exists. Recommended order 1 → 3 → 2 → 5, with 4 asked in
  parallel. Limit stated: 100 % automatic reading of any drawing cannot be guaranteed; the target is that no wrong
  reading passes unnoticed. Status: proposed, awaiting the user's go-ahead.
  Sub-point (2026-12-18): a cheap vision model (Claude Haiku 5.5, about 2 US cents per house for ~30 zoomed crops;
  about 30 cents with Sonnet 5.5) as a second opinion, never the reader: it classifies doubtful openings
  (door/window/sliding/passage), reads vector-outline labels and helps pick the ground-floor sheet; disagreement with the
  reader becomes a «dúvida» in the hub, no silent override. After point 1 (accuracy measured on the control set). Needs:
  server-side key (Edge Function secret, never in code), drawings leaving the PC, paid account, internet, new
  dependency (ask first). Status: idea — user only asking, not to implement yet (2026-12-18).
- **2026-12-01** — NEW PROJECT, «the Senhora da Hora apartments project» (not a DiscoverCasa house build; name for the repo
  still to be agreed, no address in the public repo). Source: the attached volumetry page (rev4, 27.11.2026, made outside the
  repo). Building: existing residential block, ground floor + 6 storeys, about 37 × 19 m (superseded 2026-12-01, see registo: real 33,6 × 18,3 m), cream render, machine room on the
  roof, among 6–8-storey brick and rendered blocks; red-tile-roof neighbour to the north, mature trees and parking to the
  east (rev4 volumes ±10 %). Three apartments: T3 ground floor (measured from robot-vacuum map + video, ±5 %, ceiling 2.50 m
  stated by the owner; current state + renovation proposal; 9 rooms, ~74 m²); T2 on the 2nd floor (~66 m²) and T1 on the 5th
  (~50 m²), both INVENTED as examples in rev4. User's requirements (2026-12-01): surroundings as close to reality as possible
  from Google Earth screenshots as references, plus Street View (drop the pegman where wanted); the three interiors designed
  by us (external models/textures allowed if they fit); every piece respects its room's dimensions; no overlapping or
  colliding objects; bigger project, so no renders that need redoing; the user suggests sketch first, then the heavy work, and
  asks for Claude's recommendation. Done: Google Earth web has photogrammetric 3D; first references saved locally (not in
  Git: Google imagery) in `Apartamentos Senhora da Hora/referencias/google_earth/`; a hidden browser pane made Google Earth very slow, so the full
  set (all sides + Street View) is pending. Recommendation (the staged plan from `design/13-pagina-3d-realista.md`, staged
  approval for large projects): sketch/massing + room schedule with dimensions first (cheap, approve), then collision-checked
  layouts per apartment, then materials/lighting calibrated on ONE room against references, and only then the heavy renders
  once. Open (asked of the user): repo project name; deliverables (pages, how many); T2/T1 real (plans to come) or
  illustrative; style per apartment; T3 current state + proposal or proposal only; table leaf 500 mm still unanswered. Status:
  plan delivered (7 stages) and answered 2026-12-01 (see registo): name «Apartamentos Senhora da Hora» approved; T2/T1 are
  REAL but without plans, so rev4's positions/plans are the working data (accuracy unknown: state this risk; supersedes
  "invented as examples" above); T3 current state + proposal; deliverable ONE page + ONE 3D (building view, enter each of the
  3 apartments, 360° inside, back to the building to choose another); styles warm contemporary + minimalist, for a potential
  buyer. Street View: 6 west-side prints saved locally (`Apartamentos Senhora da Hora/referencias/street_view/`; shown to the user 2026-12-01); east side, entrance and
  south end missing. Observed: cream/beige render, aluminium windows with white shutters, 7 levels; neighbours light beige brick
  with concrete balcony boxes, green frames, some dark grey stone base: the rev4 plain-grey neighbours to be corrected in
  stage 1. Still open: both styles per apartment (switch) or one each; hosting (single file would far exceed 30 MiB and
  burden phones; recommended: load each apartment on entry, hosted behind a private link); how to get the missing street views.
  **Update 2026-12-01 (later):** styles and hosting ANSWERED (see registo): one style per apartment, no switch; Claude's
  assignment (user may change): T3 warm contemporary (family flat, 3 bedrooms), T2 minimalist, T1 warm contemporary (the style
  proven on the extending-table page). Hosting: the hub's Páginas (an obra «Apartamentos Senhora da Hora»), maximum
  super-realistic quality, renders must not come out with errors. Project folder now `Apartamentos Senhora da Hora/` (own
  `CLAUDE.md`, `docs/estado.md`; tool `ferramentas/apartamentos/extrair_volumetria.py` writes `dados/volumetria.json` in metres).
  **Suggestion (technical):** the hub opens a page as one HTML from memory (`public/js/hub/dados.js` `urlPagina`), so a page
  that loads each apartment only when entered needs a small hub extension (the page asks the hub for short-lived links to its
  other files) — stage 6; check the storage per-file limit. **Quality gates before any bake** (automatic): pieces inside
  their rooms by real mesh, no overlaps (BVH, 2 mm), nothing floating, door swings / windows / passages free (≥ 0,90 / 0,80 m),
  scale and texture checks; after the bake: lightmap islands, page vs Cycles numbers, 360° cameras; then a designer-interiores
  review before the user (written in the project's `docs/estado.md`). Still open: table leaf 500 mm; T2/T1 measures to confirm
  with the owner before stage 5; missing street views (east side, entrance, south end).
- **2026-11-27** — Extending-table page (ultra-realistic, file for the user only). Technical: (a) Cycles light units,
  verified by a test render: sun strength S = irradiance S; point/spot power P → intensity P/(4π); so three.js (physical
  units) takes the same numbers (sun intensity = S, spot = P/4π) and lightmaps ×π·K. (b) Baking split for interactive
  pieces: room lightmap = (direct+indirect) − (direct of the real-time lights), so the moving table/chairs get real-time
  sun/spot shadows. (c) Panoramas as sRGB JPEG over K instead of HDR: same look, 12 MB → ~1 MB. (d) Every pendant spot
  must cast shadows in the page, or light passes through the table (night was 1.6× too bright). (e) Scanned pieces
  (Poly Haven sideboard, vases, plant) get NO lightmap: thousands of faces become thousands of tiny atlas islands and
  the vases came out dark; they are lit in real time (room panorama, sun, spots). (f) Page calibrated against the
  Cycles references by mean brightness (views geral/pormenor): day matches with exposure 1.2; the panorama (no table)
  over-lights the table's ambient, so its diffuse share is 0.55 by day and 0.35 at night (0 made the chairs black, shaded
  by the top), night exposure 1.3 instead of 1.9 (`mesa_extensivel.json` "pagina"). Page 33 MB (phone 24 MB). Table facts (source
  `MESA_EXTENSIVEL.stp`, 30-01-2025, via the source page): 4 variants A Oval, B Rectangular (corner radius ≈190 mm),
  C Cushion (sides bow in: 1196 wide mid, ≈1060 near ends) with blade legs, D Cushion with sculpted legs (6 inclined
  blades per end, to ≈990 mm from centre); 2700 × 1200 × 750 closed; top 50 mm = base 20 + middle layer 10 (protrudes
  1.5 mm: a fine line) + upper top 20 in two halves; apron frame 2357 × 857 × 15 (clearance 685); 3 runners
  1500 × 40 × 60 (D: 2×1764 + 1456); blade legs 50 (20+10+20) × 710 × 685 at ±775 mm; 1 mm round edges; seats 8 closed,
  10 with leaves. The 500 mm extension leaf is a PROPOSAL of the source page, not in the STEP: to confirm. Status: not
  yet told (the user approved the home PC for this table's bakes only; the 2026-11-18 item below is still open).
- **2026-11-18** — Client pages look "modelled" mainly because every texture, piece of furniture and tree is generated
  by code; photo-scanned CC0 textures (wood, fabric, plaster, grass) and CC0 furniture/plant/tree models (Poly Haven,
  ambientCG: public domain, commercial use free) are the big step to photo-real interiors and a more real 3D — **told**,
  **accepted** («Sim, podes»), in use (`ativos.py`). Also told: a browser 3D (real-time) never equals the Cycles images; the images
  and the 360° tour carry the realism, the 3D carries the space.
- **2026-11-18** — the office GTX 1050 Ti (CUDA) makes a full client page (11 images 2560x1600 + 11 panoramas 4096x2048) an overnight job (about 8 h); the home RTX 2060 with OptiX would be several times faster → run full pages on the home station once the user agrees; keep the office for tests. The 50 MB limit of the hub's «documentos» bucket is not a problem: a 2048 px panorama is ~160 KB as JPEG, a 4096 px one ~0.6 MB, so 11 of them add ~7 MB. Status: not yet told.
- **2026-11-11** — the plan readers depend on drawing colours (red walls, blue glazing, magenta swings) and on
  axis-parallel walls: any other drawing fails (the user's correction: "tens de conseguir ler qualquer documento").
  Colour-independent reading (line weight/pairs, hatch, layers/names, text, rasters via vision) needs the user's sample
  files of the next house; until then reading is only reliable for drawings like Torres Vedras'.
- **2026-10-16** — lameladas cut from stock waste a lot (8,50 from 13,5 m: ≈ 1,1 m³ at TV) → order to length or a 17 m
  stock in two (2 × 8,28 = 16,56); the material list to give cut and purchase lengths — TV #12.
- **2026-10-16** — the cladding past the foundation edge needs the cavity bottom meshed and the Tremolo foot clear of the
  ground — TV #16.
- **2026-10-20** — a dark aluminium chapéu moves ≈ 2 mm per metre → butt joints with a small gap over a joint strip, the
  membrane under them as the real water line — §6 (his answer on what goes under them is promised).
- **2026-10-20** — the TV pergola's ceramic tiles at ≈ 18 % are below the usual clay minimum → a continuous sub-roof —
  §3c, TV #22.
- **2026-10-21** — a notch on the underside of a beam end weakens it in shear → shallow, top edge, or checked —
  `construcao-madeira.md` §1, spec §7 q.11 (ask the notch's form with a sketch, low priority).
- **2026-10-21** — each ceiling-beam end bears only on the 75 mm ring → the ring's screws carry the whole reaction →
  engineer check per house — TV #6.
- **2026-10-21** — the pé direito's limits: RGEU ≥ 2,40 (2,20 in WC / corridors / storage); past ≈ 3,0 the studs
  (≈ pé direito + 0,93) want the engineer, the 4,0 m Tremolo a horizontal joint, Pladur longer boards or a joint; the
  cércea and the price grow — §2 Height.
- **2026-10-21** — hip ends and wings: "ceiling beams down the slope" cannot hold on every face; madres parallel to the
  beams on a hip end; rincão / laró members and covers; a downpipe at each laró foot — §6 (the engine's answers of
  2026-10-28 are ours) — ask with a sketch.
- **2026-10-21** — special transport or site-built modules cost more → a transport / site-assembly line in the price —
  §2 (raise with the price list).
- **2026-10-21** — at 15 %: the panel's minimum is checked on its face, the laró / rincão pieces at ≈ 10,6 %; a roof at
  exactly 15 % has no margin for tolerance and sag → a little above the minimum where the look allows (the configurator's
  default is 15 %) — §6.
- **2026-10-22** — read Mundiperfil's Munditelha data sheet before fixing the defaults: minimum slope, purlin span (TV
  1,26 > 1,2), the cantilever at the 0,55 beirado (0,50 since 2026-10-28), the ridge / rincão / laró pieces — §6.
- **2026-10-22** — the 0,20–0,55 beirado range (0,20–0,50 since 2026-10-28) vs the 0,12 verge (Sobral, JSON
  `cobertura.empena`) → ask — §6.
- **2026-10-22** — at 2,40 the estore box top meets the ceiling line: box insulated and taped to the OSB 15, the false
  ceiling meeting it; "opção a" solves the head height — the detail still worth telling — §2 Height, §3b.
- **2026-10-27** — the 4-leaf sliding window (3,60 × 2,20 with an estore, ours) is over 3 m → the 22×7,5 verga lifts the
  module ≈ 0,145 more than the 11×7,5 heads → offer a lower or shutter-less 4-leaf under an exposed roof at 2,40 — §2, §3b.
- **2026-10-28** — the beams must follow the roof above: under a wing crossing its parent the beams run down the wing's
  slopes, a header on the open side (his U had 3 m of purlin bare) — spec §12 (record whether told).
- **2026-10-28** — purlins running with the beams below lie on the beam lines, prumos ≤ 1 m, and need a ceiling beam right
  under the top purlin — `telhado_estrutura.py` (record whether told).
- **2026-10-28** — a "0 issues" Blender validation missed 160 members inside one another → run
  `ferramentas/configurador/auditar_cobertura.py` after every roof change — rulebook X16.
- **2026-10-28** — "duas águas" on an L may mean one ridge, two planes (his "Sim é de duas águas" for TV's L), and
  "várias águas com empenas" the cross-gabled roof — no rincões, fitting "apenas com empenas" better than misto — ask
  with the cards' images.
- **2026-10-28** — "opção a" lifts the whole house for the highest head (a 4-leaf window ≈ 0,31) → name the opening on
  the screen, offer the alternative; the false ceiling's drop (up to ≈ 0,34) needs longer réguas — §2 Height.
- **2026-10-28** — a hidden ridge on a parapet line (his U at 3,0) is a single slope rising to the parapet → fixed the same
  day (every slope ≥ 1 m) — never reached him; moot since one água (two-slope fallback only).
- **2026-10-28** — one água puts the whole roof's water in one hidden gutter → downpipes sized for the whole area (two
  80×35 cavity pipes serve ≈ 50 m²), an overflow even more needed; the parapet grows with the whole run (his U 3,82 vs
  TV 3,49: studs, cantilever above the ring, cércea, price); at the high wall the remate de topo has only a few cm of
  upstand (≈ 5–7) → run it under the chapéu's inner leg — §6 Hidden roof.
- **2026-10-28** — TV is two slopes though one would have fitted (runs 8,50 / 11,00 < 13,5) → ask why (cércea? look?):
  it tells when "uma água" gives way — §6.
- **2026-10-28** — capoto on both faces of a parapet + a metal chapéu = a frame wrapped in XPS (Sd ≈ 6–9 m a side) that
  cannot dry → a vapour-open board (wood fibre / cork) on the roof side, or no wool in the parapet; the capoto's foot on a
  starter track with a drip, a reinforced splash band over the panels — §6 Parapets, §3 B.
- **2026-10-28** — the estribos at purlin ends meet a rincão / laró at 45° in plan and on the slope → skewed / sloped
  hangers (or square hangers with bevelled purlin ends and packing); a square face-mount hanger does not seat — CM §6.
- **2026-10-28** — the interior-wall distances measure from the base corner to the wall's centre line; a client (or the
  site) measures from the finished inner corner to the wall's face, ≈ 0,2 m less → show that, or both — spec §11.
- **2026-10-28** — windows in interior walls: the exterior RAL 7016 thermal-break aluminium makes no sense inside → ask
  the product (interior glazed partition, timber or aluminium frame without break), sizes, sills; safety glass where low
  (ours) — spec §13. **Closed 2026-10-29**: doors only ("Só portas por norma ninguém usa janelas nas paredes
  interiores").
- **2026-10-29** — the client chooses a rectangle's hidden-roof gutter side ("Podes deixar o cliente escolher"): the
  gutter side sets where the parapet is tallest (the high wall = cércea, neighbours' light) and where the downpipes
  land (drainage at the base) → show both in step 5 and check the cércea per lot (ours) — spec §8, §11.
- **2026-10-29** — the engine sizes one hidden-roof downpipe per 50 m² (JSON `caleira_oculta.tubo.area_max_m2`, "≈ 1 cm²
  per m²") but the pipe in the cladding is 80 mm × the ripado's depth ≈ 80×35 ≈ 28 cm² (`construcao-madeira.md` §4:
  "a 35 mm cavity rarely gives enough"; `sistema-construtivo.md` §6: two such pipes serve ≈ 50 m²) → a one-água U of
  175 m² gets 4 pipes where 7 are needed, or each pipe needs ≈ 50 cm² (a local recess, or a round ø80) → set
  `area_max_m2` to ≈ 28, or deepen the cavity at the pipe — not yet told. Update 2026-10-29, later: set to 37 m² per
  pipe from Torres Vedras as built (2 for ≈ 74 m²; the U → 5); still above the 80×35 pipe's ≈ 28 m² — to ask.
  **Update 2026-10-30: he dropped the 37 m² rule** ("dois tubos por caleira a nao ser que a caleira seja pequena",
  "Normalmente 10cm de bocal mas pode ser maior") → see the 2026-10-30 entry below (2 pipes per gutter on a big roof).
- **2026-10-29** — an attached garage (step 7) is built with an ordinary interior wall and door; a garage is an unheated
  space and a fire-risk neighbour → an insulated airtight wall (REH, "espaço não útil") and a fire-rated door (RT-SCIE)
  — `construcao-madeira.md` §4, `sistema-construtivo.md` §3d — **open**, to ask; not yet told. (2026-10-30: he calls
  the shared wall "a parede interior … partilhada com a casa" — not an answer to the thermal / fire question.)
- **2026-10-29** — the engine's pergola posts start at `z_base` 0,0 (`ferramentas/modelo/pergola.py`) — if z = 0 is the
  ground / deck, the end grain touches it, against our own rule (steel post bases, end grain ≥ ≈ 150 mm above, a
  pergola on the ground bolted to the house is a termite bridge — `construcao-madeira.md` §4) → check what z = 0 is in
  the house model and lift the posts onto bases (≈ 0,15) — not yet told.
- **2026-10-29** — the hidden gutter's lining is drawn dark grey (JSON material "Caleira" #3A3F43) but the company's is
  "painel de alumínio cor telha de 80 cm" (`fontes/execucao-tecnica-obra_2026-09-24.md` line 120) and at TV a red sheet
  (`cobertura-D2503.md` line 89) → draw it in the tile colour (Munditelha's) now that the roof is; the exposed gutter
  colour is not said — not yet told. (2026-10-30: the panel is RAL 8004; the lining's colour still not answered —
  assumed = the panel's.)
- **2026-10-29** — step 7 grows the outline under the house's roof; the sweep checked a rectangle + garage (L, T) only
  → add a U + garage, a garage on a re-entrant wall, two annexes, and a garage that makes the shape something other
  than L / T / U (a roof, gutter side and parapet height still choose one slope per case) — ours, to run; not yet told.
- **2026-10-29** — separate garages / annexes and pergolas have licensing and distance limits (RJUE, PDM, fire spread) →
  a short note beside the price ("licenciamento não incluído / a confirmar"); his answer on which to show: pending.
- **2026-10-29** — the review screenshots lived in `_trabalho/` (git-ignored) and were lost to the new session → save
  them (generic designs, no client data) in `configurador/docs/revisao/` — `discovercasa.md` Working with the user —
  not yet told. Again 2026-10-29, later still: his step-4 screenshot (a wall run too long past a T) is only in the chat.
- **2026-10-29** — step 4 now allows a room standing free in the middle of the house (four walls touching no outside
  wall): they are held only by their corners, the floor and the ceiling beams — fine for partitions, but ceiling beams
  that cross an interior wall bear on it (`sistema-construtivo.md` §2, 2026-10-19) and the base under it must be level
  (laser, `metodo/02`), so a free room under a beam makes its walls (and the concrete under them) load-bearing →
  tell him; ask whether any must carry anything; engineer per house — spec §11, §13.
- **2026-10-29** — a wall from an inner corner is flush with the outside wall's finished inner face (0,095 from the
  outline — ours), while D2503 puts interior walls on the plan's centre lines (± 1 cm, `sistema-construtivo.md` §2b item
  7) → two placement rules; ask which he expects at corners (flush, to keep the room faces in plane, or centred) —
  spec §13; not yet told.
- **2026-10-29 (night)** — hidden roof, gutter wall taller than ≈ 0,50 over the panels (one água: ≈ 0,7): his 2026-10-20
  "revestimento da caleira até ao topo" (red lining to the chapéu) and his 2026-10-28 "o capoto tem que ficar na casa toda"
  clash on an ETICS house — he reported the lined face as a bug (screenshot 1) → we now line to 0,50 and clad above
  (ours); the D2503 sheet is 0,80 with only 0,30 up the parapet side, so a lining to the top of a 0,47 parapet is not
  that sheet either → ask which rule wins (E4 / E7) and show a section of the junction (lining lap behind the Traspir,
  façade finish over it, chapéu leg over both) — spec §12 / §13; asked, not answered.
- **2026-10-29 (night)** — the high-side "caleiras" were reported twice (2026-10-29 and again on screenshot 1); we only
  recoloured the remate de topo (a 12 cm flat shelf + a 10 cm upstand, taller than the parapet's ≈ 5 cm over the panels —
  `metodo/06` line 94) → a flat shelf reads as a gutter; better: a folded flashing that follows the panel's profile
  and tucks under the chapéu, with no horizontal shelf wider than the lap — to be shown with E3 (the way they close the
  panels' top end); not yet told.
- **2026-10-29 (night)** — verges = eaves (up to 0,50): the purlins then cantilever up to 0,50 past each gable and the
  roof's edge zone takes the highest wind suction (EN 1991-1-4, zones F / G) → the maker's rules for the panel's side
  overhang and the edge fixings (closer Turbosharp spacing) belong in B1 / B3 before the 0,50 verge is built; the 0,12
  verge was safe by default — not yet told.
- **2026-10-30** — "dois tubos por caleira a não ser que a caleira seja pequena", bocal "normalmente 10cm … pode ser maior
  dependendo da zona": on a one-água roof the whole roof drains into ONE gutter (his U 175 m²: ≈ 87 m² per pipe) while
  the pipe in the cladding is 80 mm × the ripado's depth ≈ 28 cm² ≈ 28 m² at ≈ 1 cm² per m² (`construcao-madeira.md` §4;
  EN 12056-3 / DR 23/95), and a 10 cm bocal is wider than the pipe it feeds → the pipe (and the outlet's flow) limits,
  not the bocal; the 37 m² rule we had was safer. Better: keep "2 pipes, 1 on a small gutter" as the default, but size
  the pipe by the area each drains (a local recess in the ripado or a round ø100 where the roof is large) and add a pipe
  — or ask him what "maior" means (bocal and pipe together?); a one-água hidden roof is where it bites — spec §13 (E5);
  not yet told. **Told and accepted 2026-10-30 (later)**: "então usa o bocal ideal para esse tubo e distribui como
  achares melhor" → the outlet = the pipe's section, more pipes evenly spaced for ≈ 1 cm² per m² (his L's hidden
  gutter: 7); closed — the pipe's depth in the cladding (35 mm) stays the thing to check per house. **2026-10-30
  (later still) — the pipe's section: our suggestion** (a 100 × 50 pipe in a local recess rather than many 80 × 35 pipes
  or fixing 2: his L 7 pipes, TV 3 against 2 built) **accepted: "1. Sim usa de 100x50"** → built (hidden pipe 100 × 50
  ≈ 50 m² per pipe, his L 4 pipes; the recess in cork / ETICS boards, none in the Tremolo boards, a warning where the
  cavity is too shallow, as TV) — closed. **New (ours, not yet told)**: the count uses the nominal 50 cm², the clear
  section is ≈ 44 cm² (≈ 0,9 cm² per m² on 4 pipes for his L — still within the usual rule of thumb); in ETICS the
  recess is the pipe's whole depth (XPS 60 − 50 ≈ 10 mm left: a thermal bridge the wall's height) and a pipe
  plastered over has no cleaning access (EN 12056-3; `construcao-madeira.md` §4) → on an ETICS house prefer a vertical
  channel closed by a removable cover strip (or a cleaning point at the foot), not a pipe plastered over; the
  horizontal ripado every 35 cm is cut 100 mm at every crossing → short blocking each side so the Tremolo boards stay
  supported; show it on the screen and ask him per house — not yet told.
- **2026-10-30** — garage gate "respeitando as nossas regras estruturais": step 6's cap is the rough top ≤ pé direito −
  0,10, but a sectional door needs ≈ 0,30 above the opening for its track and springs (TV 2,20 gate under a 2,50
  ceiling, `sistema-construtivo.md` §3b ⚠ (4)) and a gate wider than ≈ 3,0 m is a verga exception (TV's 11×7,5 over
  3,00 was engineer-approved, `metodo/03`; the usual 22×7,5 from 2,8 m, threshold OPEN) → cap the gate's height at the
  pé direito − ≈ 0,30 (or warn) and its width by the verga rule (glulam / engineer beyond it); say so on the screen —
  not yet told. **Told and accepted 2026-10-30 (later)**: "sim exatamente" (the 0,30 cap); the width by the verga rule
  stays ours (not asked).
- **2026-10-30** — two figures for the separation of a separate garage / annex in one message (3 m "pelo menos" and 2 m
  "pelo menos"); the minimum between buildings on a real lot comes from fire spread (RT-SCIE), the PDM and the plot's
  setbacks, not from the product → whichever he picks is a default; show "a confirmar com o PDM / licenciamento" beside it
  (the 2026-10-29 licensing note) and ask which — spec §13; asked, **answered 2026-10-30 (later): "pode ficar 2
  metros"** — the "a confirmar com o PDM / licenciamento" note beside it stays (not told that yet).
- **2026-10-30** — the pergola "até há altura máxima do PISO 0": if that line is the parapet's top (TV 3,49) the ledger
  would be bolted into the parapet frame — OSB + studs cantilevered above the ring, not the ring (`construcao-madeira.md`
  §4) → a pergola's top may reach the ground floor's top, but its **fixing line** (ledger) should stay on the ring
  (ring top + ≈ 0,10) or at the upper floor's joists on a two-storey house; ask which line he means before raising the
  limit; on a two-storey house also an abutment flashing under the upper floor's cladding (rufo de encosto, behind the
  Traspir) and a window sill above the pergola's top — not yet told.
- **2026-10-30** — adding a garage / annex made interior walls vanish ("algumas desapareceram") and an interior wall inside
  a SEPARATE block cannot be drawn (step 4 edits the house's outline) → either step 4 learns to edit a separate
  building (a second outline) or a separate garage / annex keeps no inside walls until then (the note must not send
  the client back to step 4 for it); test: every interior wall before and after each add / remove / move of a block, same
  walls, same ends — ours, to run; not yet told. **2026-10-30 (later)**: he chose the second option — "Não deixa apenas
  ficar ser possível ficar com paredes quando são junto a casa" (a separate block keeps no inside walls); the
  before / after test for attached blocks stays. **2026-10-30 (later still)**: our reading ("interior walls only in
  blocks attached to the house") put back to him as our point 5 → "5. Depois quando abrir o configurador e testar
  digo-te mas parece-me bem" — not confirmed yet: he will say after testing (pending, `sistema-construtivo.md` (12)).
- **2026-10-30** — a smooth false ceiling is right for the look (taped joints), but continuous Pladur needs movement joints
  on long runs (maker's rule, ≈ every 10–15 m, general practice) and over structural changes (a wing / glulam change) — not
  shown on the screen; per house — not yet told.
- **2026-10-30** — his image of the panels' top end (promised) will be a photo / drawing sent in the chat → save it in
  `configurador/docs/revisao/` the moment it arrives (the same loss as 2026-10-29's screenshots), then redo the remate de
  topo from it — `sistema-construtivo.md` §6 Hidden roof. **Done 2026-10-30 (later)**: the image arrived and was saved
  at `configurador/docs/revisao/2026-10-30_remate_topo_paineis.png`; the remate de topo was redone from it.
- **2026-10-30 (later)** — the hidden panel's maximum length 15 m (his "afinal … 15 metros", after "25"): a 15 m
  panel is longer than a standard 13,6 m trailer and a 15 m steel-skin panel moves ≈ 13–15 mm with temperature (dark
  colour) → before a house relies on 15 m, confirm with Mundiperfil how it is delivered (special transport, crane,
  lifting beams, no sag) and how the fixings allow for the expansion; keep 13,5 as the "easy" length if the lot's
  access is tight (per house; PO Q14). **Told 2026-10-30 (later still), accepted**: "2. Sim tranquilo já agora usamos
  os de 80mm" — no objection to the transport / ≈ 13–15 mm movement points; nothing said about asking Mundiperfil
  (keep the per-house note); "usamos os de 80mm" = the sandwich panels are 80 mm (our reading; the hidden panel's
  80 mm confirmed — whether the Munditelha too: asked, the sheet's "médias 40 - 60 mm" suggests not).
- **2026-10-30 (later)** — the MC 1000/5 data sheet: PUR is reaction-to-fire F, PIR B-s2,d0 (optional) → for a roof
  near a neighbour / a garage / a lot boundary prefer PIR (check RT-SCIE's roof rules); the standard polyester is "not
  for marine / aggressive environments" (TV lies near the Atlantic coast; any coastal house) → ask per house and use the
  maker's coating for the air (PO Q15); minimum slope 6 % is only "without longitudinal laps" and cut ends must be cut
  cold and treated (a corner panel cut in an L, as TV, is a corrosion risk if cut with a grinder); an annual inspection
  is a maintenance instruction to hand to the client (manual). **Told 2026-10-30 (later still)**: aggressive air —
  "3. Sim já foi verificado e torres vedras foi um projeto usado para tu aprenderes sobre nós e nós irmos também
  avaliando as tuas sugestões" (the coastal check was done for TV — what it found is not said; TV is where we learn the
  company and where the company evaluates our suggestions, `discovercasa.md`; the coating stays per house, PO Q15);
  PUR vs PIR — "4. Ok tranquilo" (noted: PIR near a neighbour / garage, per house, no decision); the minimum slope with
  laps, the cold cut and the annual inspection: not answered (not asked).
- **2026-11-06** — **status: accepted and done 2026-11-06** (user: "Sim, baixa a verga"; engine commit 0e4902a,
  `estrutura_dc.emoldurar`: verga on the opening head, posts under it, short studs above up to the top plate; the 110×75
  jamb pieces above the verga's ends were our derived choice, CONFIRMED by the user 2026-11-07: "Sim, confirmo"). Original insight: When a wide opening is lower than the verga's underside, a strip
  between the opening head and the verga has no framing: TV P03.1 (builder, without the real modules) door head 2,205,
  verga underside 2,398 → 19 cm; in Build Your House a 3,00 garage door (head ≈ 2,225) beside a taller opening whose
  head sets the modules (e.g. a sliding window with estore at 2,40) → ≈ 17–18 cm. The rulebook puts the verga "under the
  top plate" (Casa CL, `metodo/03-vaos-topo-paredes.md` line 18) while the lintels of full-height modules "sit directly
  over the opening" (D2503, same file line 150) and the padieira also sits over the opening (line 13). Suggestion:
  lower the verga onto the opening head, as the padieira and the D2503 lintels do, with cripples above it up to the top
  plate (a 22×7,5 piece lower also means a longer bearing path for the loads above — fine, the posts stay under it).
  (Was "not changed until the user answers"; now changed, see status above.)
- **2026-11-07** — **status: done 2026-11-07 (X1 from a plan); one question open.** The old point "from a plan the engine
  lowers an opening head to fit under the structure instead of raising the modules" is closed: user "altera isso e faz com
  que os módulos subam"; `casa_planta.construir` now raises the whole house like the configurator (commit a760ce8;
  config without the raise gives the same geometry and layers as the raised one; before, at 2,40 exposed, the 3,60 window
  head was 30,9 cm lower). Hidden roof: heads not capped (lintel up to the module top). **Open question:** the
  engineer-drawing path (`estrutura_dc.py`, Sobral, module heights fixed by the drawings) still lowers heads ≈ 3 cm
  (Sobral `revisao-tecnica.md` #21) and interior doors stay under the interior module: should that path also raise?
  **Answered 2026-11-07 (user "Sim, ficam"): no.** Sobral keeps the drawings' module heights and the ≈ 3 cm lower heads;
  the raise applies only to houses built from a plan. Interior doors: no decision (normal heights fit).
  Suggestion: ask the user; since the heights come from the engineer's drawings, 3 cm is probably acceptable.
- **2026-11-09** — **status: done in AR version 6 (ours); to be judged on the phone, not yet told.** Ambient occlusion in a
  USDZ for iPhone cannot go in a second UV map (Quick Look reads one UV set) nor in the house textures (they tile on the
  primary UV) → bake it into a thin black film `AR_OCLUSAO` 5 mm off each shaded surface, with its own UVs and transparency
  from the AO; kept only on faces that have shade (on the roof covering only underneath: on top it showed a hard broken line
  at each tile row). Same version: a clean rectangular maquete and a terrain baked with a 2,3× rotated copy so the 2–3 m
  repetition no longer shows — `step-inside/docs/fase7/README.md` «Versão 6». Risk to check on the phone: a film 5 mm off
  the surface may flicker (z-fighting) or show a dark edge at oblique views.
- **2026-11-10** — **status: confirmed on the phone test of version 6 (task 84), fixed in AR version 7; not yet told.** A film
  offset must skip covered faces: a hidden face under a layer as thick as the offset ends up ON the visible surface (the
  slab top under the 5 mm vinyl floor got its film exactly on the floor: 153 m² at Torres Vedras → glitching textures when
  rotating) → no film on faces covered within 12 mm; film image 1024 px also in the GLB. The risk noted on 2026-11-09 (z-fighting)
  was real. Also: a terrain survey that predates the works leaves built elements (pergola posts) hanging above the old
  ground → the flat platform must include them (INFERRED; real graded ground = photos) — `step-inside/docs/fase7/README.md`
  «Versão 7».
- **2026-11-11** — **status: applied (Ribamar client page, second version); told to the user.** A client page cannot be built
  straight from the automatic plan reading: doubled walls (analyser walls + outline stubs) read as pillars and the survey
  terrain buries anything below grade (the garage ramp). The page is now made from a clean house description
  (`ferramentas/pagina/casa_blender.py`: storey volumes with rooms, loggias and openings carved by booleans, frames and glass
  per opening, finishes from the drawings' notes, the ground reshaped: ramp trench with retaining walls, platform at the
  house, gravel drive, boundary fence) → one Blender scene gives the interactive GLB (Realista/Maquete) and the Cycles images.
  The Builder's automatic reading should aim to produce that description (casa.json), not the page directly.
- **2026-11-12** — **status: applied (Ribamar page), told to the user.** To make an interactive 3D look like its Cycles
  images: bake the light (diffuse direct + indirect, no colour) into lightmaps on a second UV and show colour x light
  unlit in three.js (MeshBasicMaterial lightMap, intensity π·K); render the sky panorama with the images' own view
  transform and draw it outside the tone mapping; clamp indirect light in the bake (light through glass made specks) and
  blur dark areas harder (rooms seen through the glass). Baked light is only right for the whole house: cut-away views
  go back to dynamic light. `ferramentas/pagina/casa_blender.py --luz`, `modelo_pagina.html`.
- **2026-11-12** — **status: proposed to the user (not built); site photos ruled out by the user.** The view from
  inside the house in the 360° tour, built only from open data (the user: "no ponto 11 não vamos conseguir ter fotos das
  casas"): near field (lot, terrain, walls, garden, road) in 3D from the topographic survey, as for Ribamar; middle field
  (neighbouring houses and trees up to ~500 m) from the DGT LiDAR (MDT/MDS 50 cm, CC-BY 4.0: MDS − MDT gives real building
  and tree heights) with OpenStreetMap footprints, roads and land use (scrub, fields, sea), ground colours from the
  orthophotos; far field (hills, sea, skyline up to ~20 km) from a coarser terrain model (DGT MDT 2 m or Copernicus DEM).
  Neighbours as simple volumes with typical finishes: distances, heights and what each window sees are right, the look
  is illustrative, not photographic. Needs only the survey in official coordinates (PT-TM06) and what will change by
  handover; helpful: the licensing project's location plan, street elevations and site photos. Google Street View /
  Earth / 3D Tiles only as reference, never in the page (terms of use). Built BEFORE the 360° renders.
  **Tested on Ribamar 2026-11-12 (status: works, internal test):** `ferramentas/pagina/envolvente.py` (PT-TM06 <-> lat/lon,
  a stdlib GeoTIFF reader, OSM buildings/roads/land use/vegetation) + `casa_blender.py` (`envolvente` in the house
  description: terrain to 18 km with the earth's curve, the sea, buildings with hipped roofs and windows, roads, trees
  as instances, haze in the sky's own colour; `panorama` views for 360°). Lessons: GLO-30 matched the survey within
  ~0.3 m after a 2,6 m shift (also proves the drawing is in PT-TM06); a physical flat sea mirrors the pale horizon
  and reads as sky — cap the reflection (~55 % x Fresnel) and tint it blue; strong wave bump spreads the sun's glitter
  over the whole sea (silver); only build the buildings the house sees (user: all within 300 m + farther ones whose
  roof shows over the ground from a window — 44 of 148 in 1,5 km); clear balustrade glass for views from inside.
  Still crude: OSM road ribbons near the lot, blob trees up close, neighbours as plain volumes (as asked).
  **What the neighbours look like:** OSM had only "house"/"yes" (no storeys, roof or colour) and missed 6 buildings
  within 300 m (recent ones). Method used: the satellite view as reference only (never in the page) — each OSM
  footprint's centroid is projected to the screenshot (Web Mercator, known centre and zoom) to read its roof (hipped
  orange tile vs flat white/grey, colour, pool/solar panels), and missing buildings are picked by their corners on the
  screenshot and converted back to the house frame. Ribamar: a mix — traditional tile-roofed houses to the west and
  south, modern flat-roofed villas next to the lot. Storeys are guessed (2, or 1 for small ones); Street View or the
  DGT LiDAR would confirm them.
- **2026-11-13** — **status: told to the user.** The quality ceiling of the client page's 3D. Ribamar's 3D (three.js, light
  baked in Cycles: lightmaps 2048/1024, GLB textures 512 px, ~7 MB, opens offline on a phone) is a balance, not the
  maximum. Same technology, higher: 1–2K textures (KTX2 needs the Basis transcoder — a new dependency, ask first),
  4K lightmaps and a baked interior, the furnished interior and the real surroundings inside the 3D (with LOD), baked
  reflection probes; costs file size (15–30 MB) and older phones. Beyond, other technologies: Cycles 360° panoramas
  (render quality, no free walking — the tour), path tracing in the browser (three-gpu-pathtracer: converges to
  render quality when still; heavy on phones), Gaussian splats trained from many Cycles renders (near-photo, real
  time; hours to make, 50–200 MB, experimental), cloud streaming (Unreal pixel streaming: top quality, a GPU server
  per viewer, monthly cost, not a file). The renders themselves are limited by the GTX 1050 Ti (4 GB, ~2–5 min per
  image, ~10 min bake); an RTX-class card cuts that 5–10×. The Builder app (task 178) needs a worker with Blender
  (company PC or cloud GPU) — the hub only queues the job and shows the result.
- **2026-11-13** — **status: proposed to the user.** (1) **Unreal and the client page:** Unreal 5 has no web export
  (HTML5 was dropped in 4.24): outside pixel streaming, an Unreal scene cannot be the 3D of a page that opens from a
  file on a phone. Interactive quality: Unreal (Lumen/Nanite, VR) > browser; stills and 360°: Cycles and Unreal's
  path tracer are equivalent (Cycles is easier to run headless and already automated). Proposal: one house model
  (`casa.json` → Blender scene) feeding three outputs — the page (three.js + light baked in Cycles), the images and
  360° tour (Cycles), and Unreal for the Step Inside VR (export by USD/glTF/FBX), so the VR and the page show the same
  house; pixel streaming only for VR, as the user wants. Licence: Epic charges non-game companies above US$1M yearly
  revenue per seat since 2024 — confirm before Phase 4. (2) **Home PC as the render station** (task 178's worker):
  same Blender (5.2), Python, Git, the ODA converter and the Claude app there; phase 1 = run the heavy jobs in a Claude
  session on that PC; later = a small worker that takes the hub's queued requests and returns the page for review (a
  technical account for it, to settle with Sebastião: no keys in the code). Turing RTX cards use OptiX in Cycles:
  roughly 4–6x the GTX 1050 Ti. Disk (15 GB / 83 GB free) is still the first limit — the 2 TB NVMe planned for Phase 4
  also serves this. (3) **Tour:** points per room from the house description, 4096 x 2048 Cycles panoramas, ~8–12 per
  house, furnished and lit, the real exterior first (open data), reviewed with the page.
- **2026-11-19** — **status: not yet told.** Ribamar is a second as-built test case, like Torres Vedras with D2503:
  its module sheets give the real modules and now a Listagem made from them (`ferramentas/documentos/listagem_modulos.py`)
  → run the builder / configurator on Ribamar's architecture and compare modules, heights and quantities with it (the
  first two-storey check). From the same sheets (`Construção Ribamar/docs/estado.md`, open 7–11): (1) M014 has a 22×7,5
  verga over a 2,77 clear rough opening (2,92 over the posts) — as-built evidence for the verga threshold at or below
  2,8 on the rough opening (rulebook §3, OPEN); (2) on Piso 1 the exterior modules reach the parapet only on the gutter
  sides (3,52), not on the gable ends (2,97 / 2,94) — against "modules full height to the parapet top on every hidden
  roof" (§2): ask how the gable-end parapet / roof edge is built; (3) Piso 0 exterior 2,97 vs interior 2,80 means the
  floor joists cannot simply sit on top of both (our arithmetic: hung inside the exterior modules on a ring?) — the
  answer closes the OPEN amarração-under-the-joists rule (§4); (4) the Listagem has 19 joists of 8,89 m in one piece:
  likely past the stock length (longest 22×7,5 bought: OPEN) → joints over an interior wall, cut list.
- **2026-11-20** — **status: open (not yet told).** (1) The catalogue colour the user circled, Tremolo «Marron» (coloured
  pressure treatment, swatch ≈ #856d4c), against the recorded finish «wax nº 55 + Velatura Nogueira» (TV list): a walnut
  stain over the Marron makes the finished façade warmer and darker than the swatch, probably why the photos of built
  houses looked more orange (≈ #C0935C sun) → ask whether the wax + Velatura goes on every house; if yes, model and client
  page should show the finished colour (a sample board with the finish), not the raw swatch. (2) Coloured pressure
  treatment (and any unmaintained finish) on exterior Douglas tends to grey with sun and rain over the years, so the
  swatch is the new board, not the façade after some years → tell the client the maintenance (wax / stain every few years)
  and show the "Pré-grisée" option as the honest long-term look. Detail: `sistema-construtivo.md` §3.A; registo-2026-3
  2026-11-20.
  Update 2026-11-20 (later): the user asked for the model to look "envernizada … gloss on wood finish" (varnished,
  even tone): supports a finish coat over the Marron being expected; status unchanged (open).
- **2026-11-20** — **status: open (not yet told).** The 3D of a hub page made outside this repo (Matosinhos, doc 112) can
  feed our renders directly: export its three.js scene (geometry by material, the ground split by the zone painted on its
  texture) and load it with `casa_blender.py`'s new `malhas` key (new materials `reboco`, `mosaico`, `cubos`, `lajes`).
  This saved writing a house description by hand and keeps the page's features and the renders identical → if more pages
  come from that source, keep its exporter in `ferramentas/pagina/` so it is repeatable. Detail: `Construção
  Matosinhos/docs/estado.md`; registo-2026-3 2026-11-20 (evening).
- **2026-11-21** — **status: told (2026-11-21).** Matosinhos, fração A as a T4: the 4th bedroom is the 17 m² «Arrumos» of
  Piso 1 (user's choice for the client page), which opens straight into the garage and has a glazed door to the street.
  If it is really sold and built as a bedroom: a fire-rated, self-closing door between garage and bedroom (to confirm in
  the fire-safety rules, RT-SCIE), the habitable-room checks of the RGEU (glazing ≥ 1/10 of the floor: the 1,46 × 2,40 m
  glazed door is enough; minimum area: 17 m² is enough) and the same for the 14 m² «Closet» of Piso 2 if the licensing
  project files it as a closet → raise it with the architect before construction; the page itself only names and
  furnishes the rooms. Detail: `Construção Matosinhos/docs/estado.md`; registo-2026-3 2026-11-21 (13:40).
- **2026-11-21** — **status: applied (Matosinhos round 3); not yet told as an insight.** A 3D exported from the hub must be
  checked for hidden helper geometry before baking: black backing boxes behind the ripado (stuck out of our 77 mm cladding),
  single-face soffits, inverted extrusion faces (parapet invisible from inside), open L corners, plasterboard and skirting
  running into perpendicular walls. Unlit they pass unnoticed; once lit they show as black stains, holes and black corners →
  run a check (face orientation, zero-thickness faces, objects inside walls, camera points inside furniture) on every
  imported scene and fix it in the exporter so it is repeatable. Detail: `Construção Matosinhos/docs/estado.md` (Round 3);
  registo-2026-3 2026-11-21 (16:40).
  **Two more checks (added 2026-11-21 evening):** (a) coplanar overlapping faces render black lines in Cycles (two slabs
  overlapping 2,4 cm in the same plane; the bottom of a wall in the plane of the slab underside): remove the overlap or lift
  the wall (6 mm) — check for overlapping coplanar faces; (b) check lamp heights (a ceiling height given relative to the floor
  where the tool expects it absolute hung every Piso 2 lamp 65 cm under the floor): a room without light in a 360° render is
  the symptom, so also check that every toured room has a light source.
  **Update 2026-11-22:** the coplanar-overlap check is now automatic in the Matosinhos pipeline (`gerar_casa.py`
  `_sem_sobrepostas`: same-facing overlapping coplanar faces are layered 1,5 mm apart; none remain afterwards). The same
  causes recurred in the frames (uprights and head/sill in one plane) and in wall corners closed flush (now 2 mm short).
  **Suggestion:** move the check into the general tool (`ferramentas/pagina/casa_blender.py`) so every exported 3D gets it, not
  only Matosinhos. Detail: `Construção Matosinhos/docs/estado.md` (Round 4); registo-2026-3 2026-11-22.
- **2026-11-23** — **status: applied in part (Matosinhos round 5: `forro()`, pier to the ground, `_colisoes`); not yet told as
  an insight.** Logical review checklist of a 3D before showing it (user: the errors found were ones «um ponto de vista lógico»
  should catch): (1) cladding planes flush with the finish they replace (no recessed or projecting boards), width limited to
  the facade it belongs to; (2) finishes that must reach the ground do (piers, returns); (3) furniture type by space (outdoor
  on balconies/terraces, indoor inside); (4) collisions furniture vs railings/walls/other furniture (automatic `_colisoes`);
  (5) floor finish per room as decided; (6) black zones from coplanar faces (`_sem_sobrepostas`). **Suggestion:** move
  `_colisoes` and the checklist into the general tool (`ferramentas/pagina/casa_blender.py`) and make it a gate before every
  preview. Detail: `Construção Matosinhos/docs/estado.md` (Round 5); registo-2026-3 2026-11-23.
- **2026-11-23** — **status: done 2026-11-23 in Matosinhos (`_caixas_sem_coplanares` in `gerar_casa.py`); proposed: move into
  the shared tool as a gate; not yet told.** Coplanar cladding boxes render black in Cycles: the faces of our own boxes
  (ripado, pier, lintel bands) lay in the plane of a hub wall/slab face and showed as black strips beside the pier's ripado
  (user screenshot 2026-11-24). The earlier check (`_sem_sobrepostas`) covers the hub's own faces only → check every new box
  against the hub geometry automatically (each coplanar face moved 2 mm out before every render). **Suggestion:** put it in
  `ferramentas/pagina/casa_blender.py` as a gate with the other checks. Detail: `Construção Matosinhos/docs/estado.md`
  (Round 5); registo-2026-3 2026-11-24.

- **2026-11-24** — Step Inside Phase 4 (Unreal 5.8 on the RTX 2060): (1) ray tracing needs the project's shaders in SM6
  (`+D3D12TargetedShaderFormats=PCD3D_SM6`); with SM5 only, Unreal silently turns it off and Lumen runs in software,
  which leaks sky and wall light through our thin plasterboard walls — the "washed, blue, silver" look of the first test.
  (2) The glTF materials were right all along (checked with the MRQ Unlit pass): judge looks with diagnosis passes and
  rendered variants, not by guessing. (3) Stills for approval: Unreal's Path Tracer (≈ 100 s per 1080p image), Cycles-like;
  real time: hardware Lumen, 31–40 FPS at 1080p on the RTX 2060 — below 60, the data the audit wanted for the GPU
  decision (user's call). Status: suggested to the user 2026-11-24.

- **2026-11-25** — Step Inside Phase 8 (VR, baked light in Unreal 5.8, forward renderer): (1) in the forward renderer the
  `SkyAtmosphere` draws a black sky and the engine sky sphere no longer loads in 5.8 → our own gradient sky dome
  (`M_SI_Ceu`, real luminance), **movable** (a static dome blocks every Lightmass sky ray). (2) A white ceiling came out lime,
  then mustard: Lightmass bounced the orange floor and the green grass at full saturation. The fix is the `LightmassReplace`
  node in the master material — Lightmass bounces a desaturated colour (0.9; at 0.6 still olive) while what you see does not change; diffuse
  boost per piece and a black lower sky hemisphere did not fix it. Diagnose baked light with show flags
  (`ShowFlag.GlobalIllumination 0`, `SkyLighting 0`, `ReflectionEnvironment 0`), not by guessing. (3) Dense furniture
  meshes get triangle facets from per-face lightmaps → light them with the volumetric lightmap (`FORCE_VOLUMETRIC`, 50 cm
  cells). (4) Wall blotches = indirect-light noise: static lighting scale 1.0 (not 0.5: more noise and far longer), indirect
  quality 4, smoothness 0.9, uncompressed lightmaps; the production bake at 0.5/quality 2 took 99 min and still blotched.
  Settle the look with preview bakes (≈ 2.5 min) and post-process camera variants (no rebake), bake production once.
  (5) Interiors need ≈ +2 EV more than the garden: a bounded post-process volume over the house (the eye adapts on
  entering) plus local exposure, so the windows do not darken the rooms. The production bake (2 h 17 min) is darker than
  the preview (the preview overestimates indirect light): pick the exposure on the production bake. Histogram auto
  exposure darkens the room that sees big windows; raising +EV burns the others — lifting shadows with local exposure
  (shadows 0.45, highlights 0.5, +2.2 EV, 7500 K inside) brightens the living room and kitchen and leaves the bedrooms as
  they were; clamping `auto_exposure_max_brightness` changed nothing.
  Status: applied in `step-inside/ferramentas/unreal/` 2026-11-25; told the user with the VR results 2026-11-25.

- **2026-11-27** — Interior design rulebook and a design agent (checkpoint 44 «Interiores realistas por estilos»).
  (1) The user's «Manual de Regras — Design de Interiores» v1.0 (16 chapters + annexes; a .docx, not in the repo
  yet) is our design rulebook — **guidelines, not rules** (user: «quero acima de tudo que sejas flexível e não demasiado
  rigído com as regras, são mais guidelines do que regras na realidade»). Treat as binding only: never change the
  architecture without saying so, safety/technical requirements, and never show as delivered what is only illustrative;
  everything else is a starting point that may be broken when the result is better, saying why. (2) Gaps for DiscoverCasa,
  suggested to the user: our case (turnkey houses, client page often made before any interior briefing → chosen style +
  a few interior questions in `perguntas-por-obra.md`); the split between what we deliver (kitchen, sanitary ware, taps,
  floors, doors, fixed lighting = real product, brand and model) and staging decoration (illustrative); real numbers for
  Web/AR/VR (our measured budgets: VR ≥ 90 Hz, AR model sizes, textures per level); free sources only (CC0, makers' free
  models; «Pagar uma libraria está fora de questão»); tag each rule with its category (the manual defines them but tags
  only 3.2). (3) A design agent: the agent does not learn, its files do — rulebook in Markdown, one file per chapter with
  an index (as the method), plus style sheets, approved-piece catalogue and lessons; it advises before modelling, reviews
  renders against the references, folds approvals/rejections; modelling stays in the main session.
  Status: suggested to the user 2026-11-27; user «Sim, os dois» → done 2026-11-27: rulebook
  `conhecimento/design-interiores.md` + `conhecimento/design/` (gaps (2) written into `design/10-discovercasa.md`),
  source `fontes/design-interiores/manual-regras-v1.0.md`, agent `.claude/agents/designer-interiores.md`.
  Update 2026-11-27: the delivered-vs-staging split in (2) dropped by the user — «nao te preocupes com o que a
  discovercasa entrega»; the aim is «apenas com os interiores estarem os mais impressionantes possíveis e que o
  cliente se apaixone pela casa» (rulebook v1.2).

- **2026-11-30** — Extending-table page: why our 3D did not match a photographic reference, and what was done (user:
  «porque é que não conseguimos dar achieve a este tipo de qualidade no 3d?»; then «Sim, avança tudo e quero a
  envolvência com qualidade também, o interior tem de ter qualidade»). (1) Answer: not the technology but late-afternoon
  light with the lamps on, styling density, materials with relief, a deep garden, photographic framing; the reference is a
  still (likely AI-generated: garbled book title), our page is interactive (table/finish change in real time, ~30 MB) →
  close, not identical (approximate soft shadows/bounce on moving parts; bouclé relief is a normal map). (2) Done: light
  (sun 13°, warm #ffad62, evening sky; lamps on in both modes: pendant diffuser, sideboard LED, brass dome lamp, two
  mushroom lamps on the table); styling (large abstract canvas generated by us, tall vase with two dry branches, vases,
  books, brass lamp, big terracotta plant, sheer linen curtain; on the table a round vase with a branch, two books, two
  mushroom lamps riding on the table halves and rising in the exploded view); materials (bouclé = wool_boucle relief +
  our cream; woven diamond rug by us; limewash walls from plastered_wall_04); chairs refined (thicker cushion, padded
  curved back); garden (lawn, clipped hedge 13 m away from the scan's own leaf cards, 7 scanned trees of two species,
  island_tree_01 light version via `ferramentas/pagina/vegetacao.py`). Pages: desktop 29.4 MiB, phone 24.7 MiB (under the
  30 MiB Remote Control limit). (3) Calibration (`mesa_extensivel.json` "pagina"): exposure day 1.6 / night 0.85; table's
  diffuse share of the panorama 0.55/0.35, chairs and table things 0.5/0.4 — to re-check after the re-bake with the table
  in place. **Re-check done 2026-12-01:** the orange cast was not (mainly) the missing table: the Cycles previews had
  removed the front walls (blue sky light in), so they were bluer than the real closed room; the page was right. Fixed:
  previews hide walls from the camera only, plus a camera white balance (day [0.7788, 1.0265, 1.3882] = half the
  correction, night [1, 1, 1], `mesa_extensivel.json` "luz.balanco"); lesson L15 (L13 amended). The final bake ran after the render PC was turned on (63 min).
  **Final calibration 2026-12-01** (`mesa_extensivel.json` "luz.pagina", set against the NEW Cycles previews: closed
  room, walls hidden from the camera only, with the white balance): exposure day 1.1 / night 1.0 (were 1.6 / 0.85, set
  against the old open-room previews — superseded 2026-12-01, see registo); difusa_ibl unchanged (0.55/0.35; chairs
  0.5/0.4); new "reflexo_sala" day 0.2 / night 1.0. Page vs Cycles means: day geral 85/86, pormenor 99/98, frente 82/79
  (within ~4/255 on the means; table-top points within ~10/255, the page's oak a little less saturated); night geral
  47/51, pormenor 70/67, frente 45/48. Phone page within ~2 of the desktop. Two more page fixes (front view: oak floor
  by the front wall pale grey 184/190/195 vs Cycles 92/72/61, because the reflection panorama was taken at the room's
  centre (0, 0.95, 0) where the window fills a far larger angle): in `ferramentas/movel/modelo_mesa.html` (a)
  box-projected reflections for every piece inside the room, (b) reflection-probe normalisation for lightmapped
  surfaces (reflection × local baked irradiance / the panorama's irradiance for that normal, max 1, × reflexo_sala),
  dielectrics only (a metal's baked diffuse light is zero: brass lamp and pendant bar went black). Lesson L16. Phone
  page: all three night spots now cast shadows (before only the middle one: close-up 97 vs Cycles 67; night sun is off,
  so the cost is about the day's). **Open, low:** in the front view the bronze legs' inner faces look paler than in
  Cycles (grazing reflections of the sunlit floor by the window; Cycles' brushed anisotropy is not in the page); an
  "occlusion under the top" attempt changed nothing (≤1/255) and was removed. **Delivered 2026-12-01:** desktop page
  29.44 MiB, phone 24.76 MiB, plus a Cycles × page comparison sheet, sent to the user as files (not hub, not Git) —
  closes «dá-me as paginas quando concluido» / «quando tiver done avisa». **Still pending:** the user's unanswered
  question on the extension leaf size (LEAF_W 0.5 m is a proposal: «A tábua de extensão fica com 500 mm?»). Supersedes the 2026-11-27 item's (f) values (exposure 1.2 day / 1.3 night; page 33 MB) (superseded
  2026-11-30, see registo). Lessons: `design/11-licoes.md` L10–L14. Sources: `design/10-discovercasa.md` §3.
  Pending: user asked «dá-me as paginas quando concluido» (2026-11-27) and «quando tiver done avisa» → deliver/notify;
  re-check the calibration after the re-bake. Status: told the user (answer given 2026-11-27/30).

- **2026-12-02** — Two 3D research repos the user found, assessed for the interior library (nothing installed).
  (1) **ShaderAgent** (VAST, SIGGRAPH Asia 2026; code MIT, preview scenes CC BY-NC-SA): a reference photo → an *editable*
  Blender procedural node material, via an LLM designer writing a shader DSL, Cycles renders on canonical views, a
  fine-tuned VLM scorer (Qwen3-VL-Reranker-8B + LoRA) for parameter search, and a critic. It is exactly our «material made
  from a reference» rule (user 2026-11-26), but it needs a paid vision-LLM API (OpenAI/Gemini key, images sent out) and an
  8B scorer that does not fit our GPUs (GTX 1050 Ti 4 GB here, RTX 2060 6 GB at home). Take the METHOD, not the stack:
  canonical preview views (plane + light/dark ball) beside the reference crop, numeric tuning, a critic pass — Claude
  plays designer and critic in our own Blender loop. Its lightweight MCP server (validate/render a DSL) could be tried
  later — a new dependency, ask first.
  (2) **TRELLIS.2** (Microsoft, MIT, 4B model): one image → a textured PBR mesh in seconds; needs Linux and ≥ 24 GB
  VRAM — not runnable on our PCs. Useful only for small decor objects (ceramics, vases, sculptural pieces) as drafts,
  via its free Hugging Face demo (images leave our machines — never client data) or rented cloud GPU (cents per object
  — a cost decision for the user). Not for the main furniture: its meshes are dense, not dimensionally exact, with baked
  textures; our parametric pieces keep exact sizes, clean topology, LODs and the approval loop. Copyright: generating a
  replica of a photographed designer object is the same issue as modelling it by hand.
  Status: told the user 2026-12-02; no action unless they want to try the TRELLIS.2 demo on decor objects.
- **2026-12-02** — Senhora da Hora T3, batch review of the master bedroom and dining room (shown on the per-room review
  page). (1) The tonal greige canvas (0,80 × 0,60) almost vanishes on the greige wall under the headboard LED: a darker
  clay tone or a thin rust line would make it read. (2) A Ø 0,25 lamp in the middle of the 0,45 bedside table leaves no
  room for the books and glass the decor list puts «ao lado do candeeiro»: lamp moved to the back on the bed side;
  alternative a wall lamp. (3) Only one bedside table (the bed is against the window wall): the wall side has nowhere to
  put a glass or phone — a narrow shelf on the headboard would solve it. (4) Six chairs at a 1,80 oval table give
  0,55 per place (0,60 is the norm): four on the sides and two at the ends, or a 2,00 table. (5) The washed-linen rust
  read salmon-pink under 2700 K light: `linho_ferrugem` darkened to #8A4224 with less sheen (also changes the T3 sofa
  pillows). Status: on the review page for the user's answer.
- **2026-12-04** — Senhora da Hora T2 (minimalista quente), batch review. (1) A 1,60 TV unit under a 65″ TV leaves 8 cm
  each side: 1,80, or a 55″ TV. (2) In a minimal room one LED line is enough: the TV-unit and headboard LEDs are off, the
  kitchen keeps its line. (3) The hall bench 0,85 fills the 0,95 wall between two doors (5 cm to each frame): 0,75 would
  breathe. (4) The CC0 plant scans come with classic rimmed pots: a plain cone in pale cement fits the style better (can
  be modelled). (5) Floating pieces (vanity, WC, towel rail, bench, bedside drawers) fix into the existing building's
  masonry: check for pipes before drilling. (6) The balcony railing is invented: confirm the building's.
  Status: on the review page for the user's answer.
- **2026-12-08** — Manufacturers' BIM models (Archiproducts, 8 studied with `radiografia_modelo.py`) are geometry-first:
  they ship one grey material per part and no bitmaps, class (a) pieces are all-quad, evenly dense by part (upholstery
  7–21 mm faces) with every edge held by loops and seams modelled as geometry. Our pieces should copy their density and
  held edges (e.g. `G.almofada` res high enough for ≈ 15–20 mm faces; 1–2 mm felt glides under free legs), and a
  downloaded class-(a) model is a valid placement once retextured with our materials. Status: **aplicado** in the
  method doc `design/07-realismo-digital.md` §12.10.
- **2026-12-08** — (i) A vessel basin on a 0,50-deep top leaves no room for a deck mixer centred behind it (Ø 0,40
  bowl): use a wall spout centred over the bowl and keep the mirror bottom ≥ ~8 cm above the spout rosette (T1 WC: spout
  axis 1,165, mirror raised to 1,25–1,95). Source: user's question on the T1 basin tap. Status: **aplicado** (T1 render,
  `Apartamentos Senhora da Hora/docs/estado.md`).
- **2026-12-08** — (ii) A walk-in shower's side glass should run the tray's full depth, and both panels stand on the tray
  edge (not on the floor beside it, not hanging); the stabiliser bar crosses at the front over the entry, never at
  mid-depth beside the rain head (it reads as the shower arm). Source: user's note «uma parte do vidro … não está bem
  placed». Status: **aplicado** (T1; T3 when next rendered).
- **2026-12-08** — (iii) Appliances shown as context in renders must be real fronts (control strip, handle, window, frame
  print): flat black slabs read as holes. Build them from a maker's published size (oven 595 × 594 × 548, compact 455
  high). Source: user's «fornos ou eletrodomésticos estão super mal». Status: **aplicado** (`cozinha_cq.py`, T1 and T2).
- **2026-12-11** — Surroundings from open data, not hand-traced Google captures. Why: our site accuracy is imperfect; the
  reel's plugin gets its look from Google photogrammetry tiles, which Google's policies forbid exporting, caching or
  deriving content from (a legal risk on published pages). Better: DGT national LiDAR (MDS and MDT, 50 cm, CC-BY 4.0,
  ~10 cm vertical accuracy, 1 km² tiles) for terrain and the height of every building and tree, plus OpenStreetMap
  (footprints, roads, lamp posts, trees where mapped; ODbL, attribution); Google 3D tiles stay reference only. Detail in
  `levantamento-sitio.md` §5. Source: user's two reels, 2026-12-11. Status: **proposed**, not tested.
- **2026-12-11** — Art direction of the surroundings and tour (from the «boring house tours» reel). Why: the ambience makes the
  house look better and more real instantly. Rules: one time of day (blue hour: deep blue sky), one colour grade for
  everything; warm interior and exterior lights against the cool blue outside; planting appropriate to the region (not
  generic trees); context fading into darkness at the edges so the model does not have to be perfect far away. Target UI in
  `design/13-pagina-3d-realista.md` §12. Status: **proposed**, for single houses (not the apartments).
- **2026-12-11** — SamGeo (segment-geospatial, MIT, Meta's Segment Anything) for the 2-D surroundings. Why: text prompts
  («building», «tree», «road», «swimming pool») on an orthophoto give vector polygons (footprints, crowns, roads, pools,
  lawns); heights must still come from the DGT LiDAR (MDS − MDT), and lamp posts are invisible from above (OSM or manual).
  Risks: heavy install (PyTorch + CUDA, weights 0.2 to several GB) needs the user's OK; its tile downloader usually pulls
  Google satellite tiles, which we must not use: feed DGT orthophotos. Better: pilot on Senhora da Hora after the page
  review, in its own environment or on the render station (RTX 2060). Detail in `levantamento-sitio.md` §5. Source: user's
  question about the repo, 2026-12-11. Status: **proposed**, not installed, not tested.
- **2026-12-11** — Process: compare every new view piece by piece with the approved renders, and do not replace the interactive 3D
  with fixed renders. Why: the T1/T2 maquettes lost kitchens, doors and window frames (`contexto_` prefix deleted real built-ins) and
  had open outer corners; T3, built whole, was fine; the user wants to enter the house in 3D. Better: (1) never encode «neighbour
  stand-in» and «built-in» in one prefix; (2) build the maquette from the plan's wall boxes; (3) checklist §11 of
  `design/13-pagina-3d-realista.md` (piece-by-piece comparison, bring back the interactive 3D at render quality); (4) at the end of
  the project define with the user a path and an order of steps for these pages. Source: user 2026-12-11 (registo). Status:
  **proposed**, step (4) pending.
- **2026-12-11** — Automatic gates in the tools, not only eyes: `maquete_blender.py --montar` logs pieces buried in a wall box
  (`ENTERRADOS`) and plants moved off a wall; `exportar_web.py --luz` logs diffuse materials whose baked light is black
  (`LUZ PRETA`: faces turned down, buried, sub-pixel islands). Why: each of the T1/T2 errors of 2026-12-11 (hidden mirror, plant
  through a wall, black shower base) was invisible in the room photos and found only by walking the whole 3D. Better: a render
  or upload does not go ahead while a gate is not 0, and the web camera is put at each approved photo's camera for a side-by-side
  check. Status: **in use** (Senhora da Hora).
- **2026-12-11** — Check every apartment's 3D against its own 360° photos from the same point (the page's `ir360(id)`, then walk
  from there: same eye, same direction), not only against older stills. Why: it found the T3 bake's two faults (indirect light
  clamped at 1.0, ceilings facing up) and the T1/T2 3Ds 13–37 levels darker than their photos, and works for any apartment whatever its scene history. Better: make it a
  gate before every send — one pair of screenshots per room. Status: **in use** (Senhora da Hora).
- **2026-12-14** — **Why the Ribamar page went well and the apartments did not** (user: «porque é que na casa de ribamar tudo
  correu super bem e agora estamos cheios de bugs»). Ribamar: one scene built from a clean description (`casa_blender.py`),
  simple pieces, daylight, four 4096 light maps, the GLB uncompressed. Apartments: a new exporter (`exportar_web.py`) on harder
  content — room scenes made one by one for their photos and assembled afterwards (stand-ins, doubled walls, plants through
  walls, cm mismatches only visible once you can walk everywhere); thousands of small pieces in one 8192 light map with Draco
  UVs at 12 bits (black lines, zebra patches); a dusk scene lit by lamps on settings copied from a daylight tool (clamp 1.0);
  ceilings modelled facing up. The Cycles 360°s were right all along: every fault was in the conversion. Process faults
  (mine): results shown before a room-by-room check against the 360°, one symptom fixed at a time, low-quality tests that
  hid the full-resolution faults, a guess before measuring. Better: a new tool or new kind of scene is proven on one room at
  final settings first, and four gates run before anything is shown — (1) each room's 3D vs its 360° from the same point
  (brightness, ceiling); (2) the light map sampled at every triangle (share of black on lit pieces); (3) close views of thin
  pieces; (4) a top view of the wall tops. Status: **gates being added; the full order of steps to agree with the user at the
  end of the project** (user 2026-12-11).
- **2026-12-15** — **Match the photos' colour management and texture density before judging the light** (follow-up of «estas
  texturas e aspeto estão miseráveis»). Measured on the page's own pixels, room by room: the T3 3D was drawn at the scene's
  exposure 3,2 without white balance while its photos are 5000 K at 2,8 (bathrooms −0,25): peach and too bright, bathrooms
  washed white; the window panes lit live read as white sheets in front of the window photo; the half-metal window frames
  read grey (photos: white); and one 4096 colour atlas for 928 m² gave 70 px/m, so wood grain, velvet and the kitchen
  fronts were smudges up close. The light map's soft blotches come from OIDN at 256 samples, and the mottled door frames
  from strips a few texels wide. Fixes: the photos' exposure and Blender's white-balance matrix travel with the light file
  and the page applies them (each room its own exposure); panes faded while walking; half metals drawn with their baked
  light; plain walls in an atlas of their own so furniture, floors and fronts get an 8192 one; light map at 1024 samples;
  strips under 3 cm take corner light. Why it matters: the walls, ceilings and windows now measure within 2–5 levels of the
  photos — the remaining gap is detail, not colour. Better: for every new project, (1) copy the photos' colour settings
  into the 3D first, (2) size the colour atlas from the baked area (target ≥ 200 px/m for furniture and floors), (3) then
  compare picture by picture. Status: **in use** (Senhora da Hora; T3 final export on the home PC).
- **2026-12-15** — **Before baking light for the web, check what each lamp can see; and draw the 3D with the photos' own
  tone curve.** The T3 hall read at 0,6 of its photo: the export made every material opaque before the light bake, so the
  rice-paper pendant (and the T1 hall pendant, the T2 opal-glass pendants, half of every linen-shade lamp, the window light
  behind voile) lit nothing. A ray probe from each lamp found them in minutes; the export now bakes the light with those
  materials as drawn. Separately, three.js's AgX is not Blender's (mid grey 128 vs 118, warm colours paler): the page now
  uses Blender's curve measured through its view transform. Why it matters: both errors read as «the 3D looks dull/grey next
  to the photo» and no amount of texture work would fix them. Better: for every new scene, run the lamp probe before the
  export (`exportar_web.py` logs `luz passa como desenhada`), and never trust a web tone-mapping approximation without
  passing known colours through both. Status: **in use** (T3/T2/T1 final exports relaunched 2026-12-15 18:11).
- **2026-12-15** — **A bake that joins objects first must carry each object's own texture coordinates.** The web export
  joined the pieces before baking their colours, and nearly every procedural material (walnut, oak, fabrics, rugs, floors,
  tiles: 57 in the T3) is drawn on Object coordinates: after the join each was drawn in another object's frame (the T3
  dining table's planks ran across it, coarse and striped). Found by rendering the table in Blender from the photo's eye
  next to the page's atlas. The export now stores each piece's coordinates on its vertices before the join. Why it matters:
  this, not the texture resolution, is much of why the textures read «miseráveis» next to the 360°s. Better: whenever a
  tool joins, applies transforms or re-parents before a bake, check one object-mapped piece against Cycles first. Status:
  **in use** (T3/T2/T1 final exports relaunched 2026-12-15 18:48).
- **2026-12-15** — **Bake the 3D in the scene the 360° photos were rendered in.** The T2/T1 photos come from per-room
  library scenes, the 3D from the whole apartment's scene: the T2 bedroom 1 read a uniform 1 EV darker than its photo,
  the hall 0,3 EV, the balcony lighter (its photo has the neighbours' shade). The T3, photos and bake from one scene,
  matched room by room. Now corrected per room on the page (measured exposure steps). Better for every new project: one
  scene for both, or re-render the photos from the bake scene. Status: **in use** (T2 steps; T1 to measure on its final).

- **2026-12-16** — **Fill a light map's black texels only near light, never a whole island; paint faces with no light from
  their own material in 3D.** The T2 black lines on edges had three causes: colour-atlas faces smaller than a texel (they
  drew the atlas background), light-map texels inside the next piece (pulled onto the visible side by filtering), and thin
  faces with no lit texel at all (a 1-pixel black line down the hall wardrobe). A first fix that refilled every black texel
  from its neighbours in the map also turned the matte black shower head grey: in a packed map the neighbours are other
  pieces. Now: near light or a thin strip → from the map around it; no light at all → the nearest lit corner of the same
  material in 3D; a material black on most faces, metals, glass and lamps → left as baked; the empty map → never touched.
  Why it matters: «linhas pretas nas arestas» is what makes a 3D read dirty next to its photos. Better: run both passes on
  every export (`atlas_ilhas.py`, `preencher_luz.py`, now also inside `exportar_web.py`) and check one black-by-design piece
  after. Status: **in use** (T2 and T3 final, 2026-12-16).
- **2026-12-17** — **The Listagem de material and the budget count hydrophobic board as normal board.** Both have ONE
  line, PLADUR-13 «Placa de gesso cartonado 13 mm (Pladur N; H1 e F nas zonas próprias)», linked to one Hub product, so
  the hydrophobic board (Vila Real: walls AP2 + AP4 = 55,02 m², ceiling AT2 9,80 m²) is bought and priced as normal board.
  Why it matters: hydrophobic board costs more and must not be mixed up on site in the wet rooms. Suggest: split the line
  (normal / hydrophobic, fire-resistant too if wanted), each with its own Hub product. The quantities map already has the
  total «HIDRÓFUGO PAREDES» = AP2 + AP4 (engine commit c65b419). Status: **open**, not yet told, not decided.

# Registo das conversas (continuação, desde 2026-12-08) — what the user said, verbatim

Continues `registo-conversas-2026-3.md`, which passed ~1 500 lines (1 876 on 2026-12-08). Same rules: every message in
which the user gives information, verbatim (typos included), dated, with what it answered and where each fact was
filed. Oldest first. Kept by the agent `guardiao-detalhes`. Grep all logs for the user's exact words
(`registo-conversas*.md`). When this file passes about 1 500 lines, continue in `registo-conversas-2026-5.md`
(or `<year>-<n>`) and link it here.

### 2026-12-08 — Review pages: black overlay on top, and which models were learnt from the website [Apartamentos Senhora da Hora]
> why are the review pages with this kinda of black screen on the top of it ?? And what models did you download and leanr from the website i gave you?
- Context: the user opened the T1/T2/T3 review pages (artifacts) and saw a black layer over them; also asks about the Archiproducts download (entry «Archiproducts manufacturers' models», earlier the same day).
- Filed in: nothing new about the models (already in `conhecimento/design/07-realismo-digital.md` §12.10 and the 8-model list in `registo-conversas-2026-3.md`); the bug fix is recorded in `Apartamentos Senhora da Hora/docs/estado.md` → «Review round 1 (2026-12-08)».
- Done: the image-zoom overlay of the review pages was always shown (CSS `display:grid` beat the `hidden` attribute); fixed with `#zoom[hidden]{display:none}` on the T1, T2 and T3 review artifacts; room tabs no longer squash (`flex:0 0 auto`). Answered with the 8 Archiproducts models studied.

### 2026-12-08 — Do not apply the Archiproducts lessons yet; kitchen taps and T2 ovens must be fixed [Apartamentos Senhora da Hora]
> para já não, já escrevi as minhas mudanças nos artifactos de review. Em ambas as casas as torneiras das bancas da cozinha estão horríveis, dá fix nisso. No T2 os fornos ou eletrodomésticos estão super mal, podes usar referências online ou fazer download do que necessitares para ficarem direitos.
- Context: answer to «apply the Archiproducts lessons to the T1/T2 pieces now?».
- Filed in: `Apartamentos Senhora da Hora/docs/estado.md` → «Review round 1 (2026-12-08)» (decision: Archiproducts lessons not applied to the T1/T2 pieces for now; the user's changes are in the review pages; kitchen mixers fixed in both houses, T2 oven/appliances rebuilt from the published size of a real product); `conhecimento/insights.md` → 2026-12-08 entry (iii); `conhecimento/design/05-pecas.md` → §8.3 (kitchen mixer and built-in oven anatomy).

### 2026-12-08 — Work stays on the local PC [Apartamentos Senhora da Hora]
> Ah vou encerrar o PC de casa usa o PC local
- Context: the user shuts down the home PC (render station); tells Claude to use the local PC.
- Filed in: nothing new beyond this entry (re-renders of round 1 done on the local PC; the home render PC was not used; relates to `conhecimento/posto-render.md`).

### 2026-12-08 — Notes written on the review pages (artifact database), round 1 [Apartamentos Senhora da Hora]
> T2 hall-passadeira (alterar): da place a passadeira mais em  frente a porta e aumenta a largura dela
>
> T2 jantar-banco (alterar): não quero um banco, quero cadeiras, elas até podem ficar por baixo da mesa mas quero cadeiras e não um banco
>
> T2 jantar-jarra (alterar): o ramo está a entrar pelo meio da jarra e não pela abertura
>
> T1 wc-duche (alterar): acho que tem uma parte do vidro que não está bem placed
>
> T1 wc-lavatorio (alterar): a torneira é suposto estar neste sítio ou há um placement um pouco mais aesthetic?
- Context: the user's change notes on the review pages, read from the artifacts' database by the caller (the user said «já escrevi as minhas mudanças nos artifactos de review»). The wc-lavatorio note is also a question, answered by the change below.
- Filed in: `Apartamentos Senhora da Hora/docs/estado.md` → «Review round 1 (2026-12-08)» (each note with what was done and the deviations from `dados/mobiliario.json`); `conhecimento/insights.md` → 2026-12-08 entries (i) basin mixer, (ii) walk-in shower glass.
- Done, T2: hall runner now 0,80 × 1,60 in front of the entrance door, leading in from 0,12 inside it (was 2,00 × 0,50 along the hall: laid along the hall it could not come nearer than 0,65 to the door because of the wardrobe); bench replaced by two chairs like the others (five chairs), pushed 16 cm under the top so their backs clear the curtain; the dry branch now leaves through the vase mouth (`pecas_mq.jarra_ramo` shifts it onto the axis at the mouth).
- Done, T1: shower side glass runs the tray's full depth 1,10 (was 0,80, leaving a 30 cm slot at the corner by the vanity); both glasses stand on the tray edge (they hung 2 cm above the floor just outside it); the stabiliser rail now crosses at the front over the 0,60 entry at 2,03, capping the front glass (it ran at mid-depth beside the rain head and read as the shower arm); basin mixer moved from the worktop to the wall, centred over the vessel bowl (spout axis 1,165, spout 0,20, lever right); round mirror raised from 1,10–1,80 to 1,25–1,95; `casa_banho_cq.resguardo_vidro`: the U profile now ends at the glass end on the wall (it stood 1,6 cm into the wall; also affects T3 renders when next made).

### 2026-12-08 — What was built for the taps and appliances (same round, kitchens) [Apartamentos Senhora da Hora]
(Not a user message: a work record attached to the entry «torneiras … fornos», so it is not lost.)
- New shared module `ferramentas/biblioteca/cozinha_cq.py`: `torneira_cozinha` (single-lever gooseneck, foot Ø 0,058, body Ø 0,048 × 0,15 with side lever, Ø 24 mm spout in one 40-step arc, spray head with aerator; 0,058 × ≈0,26 × 0,40, outlet ≈ 0,23 above the top); `forno_encastrar` (black-glass built-in oven front after the Bosch Serie 8 HBG7741B1 published size 595 × 594 × 548, cavity 357 × 480, TFT display + control ring: 95 mm control strip with lit clock digits, touch icons, steel ring; door = coated glass with a grey frame print round a deeper black window; Ø 19 mm steel bar handle 3,8 cm off the glass; compact oven/microwave of the same line 455 high); `placa_inducao` (frameless black glass, printed zone rings, touch slider; 0,75 or 0,60 × 0,50 × 0,006).
- T2 (`cenas_mq.py`): matt black mixer on the island; oven 0,80–1,395 + compact oven/microwave 1,405–1,86 set in the oak column with the glass ≈ flush; both columns on the recessed plinth (0,10) with 3 mm shadow gaps; 80 cm hob printed.
- T1 (`cenas_t1.py`): brushed-brass gooseneck mixer; a 60 cm oven under the hob over a walnut drawer (mobiliario `t1_k_bancada_a` lists «placa, forno e máquina de lavar loiça» but the first renders had three plain fronts; fronts now 0,75 door / oven over drawer / 0,65 door); 60 cm hob printed; fridge column on the plinth with gaps.
- Deviations from `Apartamentos Senhora da Hora/dados/mobiliario.json` for the apartment model: `t2_j_banco` → two chairs (same chair as `t2_j_cadeira`, ≈ x 7,06–7,54 and 7,86–8,34, z 5,94–6,46 in plan, facing the table); `t2_h_passadeira` → 0,80 × 1,60 at plan x 4,65–5,45, z 0,12–1,72; `t1_w_resguardo1` → 1,10 long (plan z 4,05–5,15, x ≈ 6,40); T1 WC mirror 1,25–1,95 and a wall basin mixer (supersedes the 2026-12-08 T1 deviation «WC mirror 1,10–1,80 / tall deck mixer»).
- Filed in: `Apartamentos Senhora da Hora/docs/estado.md` → «Review round 1 (2026-12-08)»; `conhecimento/design/05-pecas.md` §8.3, §8.8.

### 2026-12-09 — navigation test page (building → apartment → 360°) with the real interiors [Apartamentos Senhora da Hora]
(hub task 187; six messages, in order)
> ok podes me fornecer a página com o prédio e com os 3 apartamentos já incluídos?

> sim junta já para fazer uma navegação teste e ver se quero fazer alguma alteração

> calma os 3d dos diferentes apartamentos não está como nos prints que fizemos até agora porquê?

> como assim as imagens ? eu quero os 3D dos interiores como nas imagens que andamos a trabalhar durantes este tempo todo

> Sim, avança

> quando clicamos num dos apartamentos deve isolar o exterior e aparecer apenas o apartamento com um background que combine e que dê enfase ao apartamenmto no background. Não te esqueças de fazer as paredes exteriores do apartamento
- Context: the user asks for the page with the building and the 3 apartments to try a navigation; sees the first version's apartment 3D (grey boxes / images) not matching the renders; message 5 answers the proposal «export the same Blender scenes that made the renders to web 3D: T2 and T1 from the piece-library room scenes, T3 from the assembled apartment `apartamento_real.py t3_proposta`; finishes baked to images, heavy pieces lightened, light done in the browser; the full light bake later»; message 6 adds the isolation behaviour and the exterior walls.
- Filed in: `Apartamentos Senhora da Hora/docs/estado.md` → «Navigation test page (2026-12-09)» (decisions and tools); `conhecimento/design/13-pagina-3d-realista.md` §9 (apartment isolated on its own background; real interiors from the render scenes).

### 2026-12-09 — navigation test page, round 1 of the user's notes (seven screenshots) [Apartamentos Senhora da Hora]
(hub task 187; the screenshots are kept locally, not in Git. Earlier in the session the user had asked «link por favor»: answered that the page is only on this PC at http://localhost:8765/navegacao/, no public link because it holds the client's building; Claude offered to upload it to the hub's Páginas, no answer yet.)
> ok no primeiro print no T1 no quarto o armário tem de ser um pouco mais pequeno de forma a dar espaço para passar para aquele lado da cama.
> No segundo print no T3 a porta tem uma brecha não sei se é propositado por ser uma porta de correr e se for abre mais a brecha mas se não for uma porta de correr não queria essa brecha. 
> No terceiro print também no T3 tem uma mesinha de cabeceira atrás da cama, coloca esta mesinha no fundo da cama e encosta a cama a parede.
> No quarto print no T2 o caixilho da porta parece que tem relevo no exterior e as portas no geral que estão demasiado dentro da parede, não está clean
> No quinto print no T2 o armário deste quarto deve estar encostado a parede ao lado da porta e o tapete ser maior, pode ficar por baixo da cama o tapete/carpete.
> No sexto print também no T2 a varanda tem aquele gap que eu já havia mencionado, um espaço vazio entre a varanda e a janela.
> No sétimo print no Hall de entrada o espelho e aquela peça de madeira que selecionei muda para a parede da cozinha (que desenhei um retângulo) que assim fica de frente para quando as pessoas entram em casa e a porta de acesso a sala faz espaço aberto, não existir porta ou então umas portas de correr que encaixem no design da casa.
> No chão da cozinha do T1 é um tapete ou alteraste o pavimento ?
> Falta um tapete no hall de entrada do T3
- Context: the user's feedback on the navigation test page (building → apartment → 360°), one note per screenshot, plus two questions. The earlier «link por favor» is recorded above in this entry's header.
- Filed in: `Apartamentos Senhora da Hora/docs/estado.md` → «Navigation test page» → «User notes, round 1 (2026-12-09)» (the nine items, numbers, the open passage, two points to confirm); `conhecimento/design/11-licoes.md` L31–L38 (verdicts as lessons) and `conhecimento/design/12-pecas-aprovadas.md` → «Changes to approved pieces (2026-12-09)»; local data (git-ignored) `dados/plantas.json`, `dados/mobiliario.json` and the tools `cenas_t1.py`, `cenas_mq.py`, `apartamento_real.py` edited by the caller.

### 2026-12-09 — navigation test page, round 2 + stage 5 (ultrarealism) started [Apartamentos Senhora da Hora]
(hub task 187; follows the «round 1» entry above.)
> No aos pés está bem e a abertura para a sala faz com que seja um pouco maior e coloca uma doubledoor de correr
> No t1 muda o chão da cozinha para o mesmo pavimento que o resto da casa
> Após estas mudanças avança com o ultrarealismo em tudo (todos os apartamentos e exterior)
- Context: answers the round-1 points to confirm. «No aos pés está bem» = T3 bedroom 3 bedside table at the foot of the bed confirmed. Claude then asked about the «doubledoor de correr»: a double SLIDING door does not fit (wall I9a has only 1,35 m between the facade corner and the kitchen wall; on the living side the 1,8 m kitchen pass-through over the counter starts right after, so open leaves would have no wall to park on); options offered: shorten the pass-through to 1,35 m, leaves parked over the counter, or a double hinged door. The user's answer (a second message, same day):
> não faças porta dupla de correr e faz apenas porta dupla
- Filed in: `Apartamentos Senhora da Hora/docs/estado.md` → «Round 2 and stage 5 (2026-12-09)» (decisions, tools, pending); `conhecimento/design/11-licoes.md` L39 (supersedes L37 on the hall–living opening), L40–L43; `conhecimento/design/12-pecas-aprovadas.md` → «Changes to approved pieces (2026-12-09, round 2)»; `conhecimento/design/13-pagina-3d-realista.md` §10.

### 2026-12-09 (evening) — 360° previews approved, finals postponed [Apartamentos Senhora da Hora]
(hub task 187; four messages, in order; the first message came after a usage limit.)
> continue where you left off

> Sim, avança

> status update?

> as fotos finais podes dar skip para já
- Context: message 2 answers «Do the 360° previews (framing, light, T2 balcony) look right to you?», asked after the contact sheets of the T3 previews (new white balance) and the T2/T1 previews (new balcony) = previews approved. Message 4: the final 360° renders (4096 × 2048, 64 samples) are postponed; the light bakes and the page go on; tools and previews stay ready to launch the finals later. Messages 1 and 3 carry no new fact.
- Filed in: `Apartamentos Senhora da Hora/docs/estado.md` → «Stage 5 progress (2026-12-09 evening)» (decisions, facts, pending; supersedes the «4800 K test» and «exterior pending» lines of «Round 2 and stage 5»); `conhecimento/design/13-pagina-3d-realista.md` §10 (lessons a–d, balcony, white balance); `conhecimento/insights.md` → nothing new.

### 2026-12-10 — Full navigation page sent and uploaded to the hub Páginas [Apartamentos Senhora da Hora]
(hub task 187; two messages, in order.)
> quero a página completa e não só a leve

> Sim, carrega
- Context: message 1: the user wanted the full page, not only the light one. The `--leve` page only swaps in 2048 copies of the FINAL 360° photos; the finals were postponed (2026-12-09), so the light page would be the same as the full one. Sent: the full page (36.4 MiB; Remote Control's limit is 30 MiB, so it went as a 26.9 MiB zip). Before sending: the last black wardrobe/tall-unit tops were fixed (T1 bedroom, T2 bedroom 1, T3). The bake's top fill used the floor median, which was 0 in small bedrooms where the bed, rug and wardrobe cover more than half the floor; it now uses only the lit floor. Also bmesh.transform() leaves face normals stale, so normal_update() is called. Commit a83d1b7 (`ferramentas/apartamentos/exportar_web.py`); current lightmaps patched in place. Message 2 answers «Should the page go to the hub's Páginas now?» = yes. Done: new obra «Apartamentos Senhora da Hora» in the Páginas tab (documentos_seccoes id 11); page document 123 «Apartamentos Senhora da Hora · prédio → apartamento → 360°» (internal use: it shows the client's building; 360° photos are previews 1536 × 768). Uploaded with the temporary one-time-key function `carregar-pagina` (signed upload link), switched off again right after (410 body, 401 without JWT) and the key deleted. Hub Log rows 160 (stage 5) and 161 (upload).
- Filed in: `Apartamentos Senhora da Hora/docs/estado.md` → «Page uploaded to the hub (2026-12-10)» (state + open items); `conhecimento/design/13-pagina-3d-realista.md` §10 (bake lesson b extended: lit-floor reference, normal_update); `conhecimento/insights.md` → nothing new.
### 2026-12-10 — Gerador de documentos failed on a new house; several files; plans must be read exactly [Vila Real]
(three messages, in order; message 1 came with the drop of the architecture DWFx «ARQ.8.dwfx» in the hub's Gerador de documentos.)
> No nosso gerador de documentos do hub dropei este documento e para além de não conseguir dropar mais do que um documento o que já havíamos falado que queria que fosse possível, ele não analisou bem nem consegiui gerar nada daquilo que era suposto e deu erro. Porquê ?

> Sim, corrige tudo

> é de extrema importância as plantas serem bem lidas, todos os vãos aberturas e paredes serem propriamente identificadas
- Context: message 1 asks why the Gerador failed; message 2 answers the diagnosis (drop field one file; Alçados picked as plan; real plan not read; Listagem crash) with «fix everything»; message 3 adds the priority.
- Filed in: `conhecimento/discovercasa.md` → «Gerador failure on a new house, "Vila Real" (2026-12-10)» (requirement: several files at once, now done; every wall/opening identified; diagnosis; fixes; open limits); `conhecimento/insights.md` → 2026-12-10 review step (proposto).

### 2026-12-10 (later) — fix it and publish; generator working through the scripts [Vila Real]
(sent with a screenshot of the live Gerador still showing «ValueError: could not convert string to float: 'osb 22'» and the old reading «Folha 6 · 1:150 · 16,15 × 3,30 m · 0 vãos»)
> quero que corrijas e apliques o que aprendeste agora e quero que o gerador de documentos fique funcional através dos scripts.
- Context: the screenshot is the published version from before the fixes (they were not pushed yet). Done: fixes published; plus sheets named as plans read first and no guessed scales where the title block scale finds no plan (the slower reader had lost Sobral on files of 20+ sheets). Regression: Torres Vedras unchanged, Sobral found (sheets 20 and 17), Vila Real read (sheet 4, 1:100, 21 walls, 16 openings), Ribamar/Matosinhos not read before nor now.
- Filed in: `conhecimento/discovercasa.md` → «Gerador failure on a new house, "Vila Real"» (same entry).

### 2026-12-10 (later) — add the review step; no tokens, scripts only [Gerador]
(answer to «Acrescento ao gerador um passo de revisão das paredes e vãos antes de gerar?»)
> sim, acrescenta mas isso continuar sem tocar nossos  tokens e corre apenas com scripts certo?
- Context: confirmed yes — the review step is plain JavaScript plus the Python engine run in the browser (Pyodide); no AI calls.
- Filed in: `conhecimento/discovercasa.md` → «Gerador review step»; `conhecimento/insights.md` 2026-12-10 → status feito.

### 2026-12-10 (later) — The user tests the uploaded page: many bugs, quality not close to the interior previews; list of 6 fixes [Apartamentos Senhora da Hora]
(hub task 187; message 1 of 3; sent with 8 screenshots and a screen video of the stutter, T1 and T2 and T3 prints; the three messages are in order.)
> Ok imensos mas muitos bugs mesmo, primeiro a qualidade não está perto daquelas que apresentaste nas imagens quando estávamos a desenvolver os interiores, porquê ? Lista de coisas a dar fix : 1. Nas vistas dos 3D aparecem os outros apartamentos no 3D em que estamos como podes ver no primeiro print estamos no T1 e conseguimos ver o T2. 2. As bolas azuis para entrar nas vistas 3D em todos os 3D estão meias comidas ou dentro de objetos etc, podes faze-las mais pequenas mas têm de estar intactas. 3. No segundo print tens um exemplo de falhas que não consigo perceber, as texturas com marcas pretas e as que são mais metálicas todas pixelizadas. Estas falhas tem por todas as divisões e por todos os 3D. Parece que sacrificaste qualidade para alguma coisa porque os prints enquanto estavas a desenvolver os interiores tinham uma qualidade muito melhor!! 4. No T2 no terceiro print também apenas selecionei algumas das zonas porque os sintomas são os mesmos linhas pretas principalmente nas extremidades e no T2 tem muitas zonas de paredes e chanelas a bugar e a ter interferência nas textura enquanto mexemos as texturas ficam preta e voltam para o branco, completamente em stutter. No quarto print também podes ver algumas das falhas mais de perto... vou anexar um vídeo para veres o stutter que há tanto nos 360 como no 3D. 5. O t3 é o que está pior de todos, nem sei o que aconteceu as texturas estão todas erradas, tudo super estranho. Até no quarto 3 a cadeira está sem encosto. 6. Esqueci-me que no T2 no Quarto 1 tem um vaso que está dentro da parede da fix nisso também.
- Context: the user's test of the page uploaded earlier on 2026-12-10 (doc 123). Diagnosis given to the user: see the Filed-in line.
- Filed in: `Apartamentos Senhora da Hora/docs/estado.md` → «Page test by the user and new approach (2026-12-10)» (the 6 bugs, causes, decision); `conhecimento/design/13-pagina-3d-realista.md` §11 (lessons: web 3D simplifications, z-fighting, contexto exports, Cycles maquette); `conhecimento/insights.md` → nothing new.

### 2026-12-10 (later) — Not fit for a final client [Apartamentos Senhora da Hora]
(message 2 of 3.)
> No fundo isto não está perto de estar com qualidade para podermos enviar a um cliente final
- Context: verdict on the uploaded page, same test. Matches the project aim «qualidade máxima e super-realista» (2026-12-01).
- Filed in: `Apartamentos Senhora da Hora/docs/estado.md` → «Page test by the user…» (the uploaded doc 123 is NOT client-grade; stays internal); `conhecimento/design/13-pagina-3d-realista.md` §11 (checklist: compare the page against the interior previews before showing).

### 2026-12-10 (later) — Answers: apartment view as Cycles renders; start the final 360° photos on the home PC [Apartamentos Senhora da Hora]
(message 3 of 3: two answers to AskUserQuestion; the options' wording is the caller's.)
> «Renders (Recomendado)» — option text: Cycles renders of the cut-open apartment model («maquete») from 24 angles; drag to turn in 15° steps with a smooth transition; tap a room to open its 360° photo (instead of the live WebGL 3D).
> «Sim, começa já mas usa o PC de casa não este» — to «start the final 360° photos (4096×2048, 19 photos) now?»
- Context: answers to (1) how to show each apartment, (2) whether to start the finals now. The second overrides the earlier note that the home PC is not used for this project's renders (2026-12-08, estado.md «home PC shut down by the user, not used») and reverses the 2026-12-09 postponement of the finals («as fotos finais podes dar skip para já»).
- Filed in: `Apartamentos Senhora da Hora/docs/estado.md` → «Page test by the user and new approach (2026-12-10)» (decisions, finals started on the home station via `ssh posto-casa`); `conhecimento/posto-render.md` → «Working on it» (360° finals on the station; jobs outside SSH; timings); `conhecimento/design/13-pagina-3d-realista.md` §11.

### 2026-12-10 (later) — The 50 MB limit: go above it, then remove it [Apartamentos Senhora da Hora · Páginas]
(two messages, a minute apart; the first replies to the caller saying the page had to stay under the hub storage's 50 MB per-file limit, so WebP copies of the 360° photos were being made.)
> dont worry about the 50MB limit you can go above it no worries

> aliás remove esse limite
- Context: done by the caller: private bucket `documentos` of the Supabase Design project has no per-file limit (was 52428800), recorded in `supabase/migrations/0028_documentos_sem_limite.sql` (repo root); hub Documents upload no longer refuses > 50 MB (`public/js/hub/app.js`, `LIMITE_DOCUMENTOS = Infinity`). Buckets anexos, chat, social keep 50 MB. The Supabase project's global upload limit still applies (not visible from SQL). The page embeds the original 360° JPEGs (q92); `para_webp.py` / `pagina_navegacao.py --webp` stay as an option only.
- Filed in: `Apartamentos Senhora da Hora/docs/estado.md` → «Page test by the user and new approach» (WebP line superseded); `conhecimento/design/13-pagina-3d-realista.md` §6 and §11 (budget note); `Construção Matosinhos/docs/estado.md` (50 MiB note marked lifted); `conhecimento/insights.md` → nothing new.

### 2026-12-11 — Two reels: a tool for the surroundings, and the UI of a 3D house tour [Apartamentos Senhora da Hora (main session fork); applies to single houses]
(typed to the main session fork of the apartments project; two WhatsApp videos from Instagram reels attached, files kept only on the PC, not in Git)
> I want you to watch these 2 videos and understand what their content is. One of them shows a tool or a way for us to make the surroundings of everything better since our accuracy is not perfect. (I do not know how it fully works but my hunch tells me it make the floor plan of everything and by everything i mean the streets the lamp posts the trees everything then it starts building based on height i do not know but i want to find a solution for these). The other video shows you how to make a good ui interface for our 3D visits, i like the flow of that one and love the UI of the one on the video. It seems the house is static and not a 3D model like ours but apart from that ours should be very similiar to that one. One more thing that i love is how the ambience around it makes the house look better instantly and even more real, for our project on apartments we don´t need that but on singular houses it would be good to have those surroundings just like we did on Ribamar house but better quality on them, I want you to pay close attention to the detail in the textures, color, ambience, lights, everything looks like it matches.
- Context: a new request, not a reply. Our reading of the videos: **Video 1** (reel by a 3D studio account): paid plugin «Concept Studio OSM» (Blender and 8 other programs, «no API key»): pick an area on a map (address + radius / rectangle / path, quality, «quality by ring»), «Send to Blender»; imports Google-style photogrammetry 3D tiles (textured terrain and buildings; Shibuya 198 tiles in 21.6 s) plus OpenStreetMap and terrain options, «make buildings react to light», sun and shadow study. Not footprint extrusion: the main output is photogrammetry (Google Photorealistic 3D Tiles); Google's Map Tiles API policies forbid exporting, caching or deriving content, so a «no API key» mirror is a legal risk for published client pages. **Video 2** (reel «Claude killed boring house tours», Opus 5.5 + Higgsfield, AI-generated images): dark, glassy house-tour page: house name + place top-left; segmented views Residence / Rooftop / Arrival; top-down cut-away dusk aerial with numbered room circles, floor switch (Roof / Upper / Ground) and compass; hover card «01 · Primary suite — one-line description — click to open · 360° view»; click zooms (blur) into a 360° modal with compass dial and live angle, level + room name, «Book a viewing» button; «← Room list»; an Arrival eye-level exterior with numbered hotspots and thumbnails (motor court, wine gallery, entrance). Everything at blue hour: deep blue sky, warm interior and exterior lighting, one colour grade, site-specific planting.
- Filed in: `conhecimento/design/13-pagina-3d-realista.md` → §12 (UI target and surroundings ambience preference); `conhecimento/levantamento-sitio.md` → «Next: open data» (proposed, untested); `conhecimento/insights.md` → 2026-12-11 entries (status proposed); `Apartamentos Senhora da Hora/docs/estado.md` → one line (surroundings ambience not needed for the apartments).

### 2026-12-11 — Order: page review first, then Senhora da Hora surroundings; SamGeo to evaluate; houses keep the real 3D, reel gives only UI and 360° navigation [Apartamentos Senhora da Hora; applies to single houses]
> calma para já vamos ver a página e depois avançamos com melhorar Senhora da Hora. 
> https://github.com/opengeos/segment-geospatial vê se este repo te poderá ajudar em alguma coisa
> Nas nossas casa quero que o cliente consiga navegar na mesma com o rato ou com o toque no mobile pelo modelo 3D. Apenas o UI e a forma de navegação para os renders 360 que gostei bastante.
- Context: reply to the previous entry (two reels: surroundings tool and 3D house-tour UI). Our assessment of the repo (segment-geospatial, «SamGeo», MIT, Python, Meta's SAM models, text prompts, vector output, QGIS plugin) is in `levantamento-sitio.md` §5.
- Filed in: `conhecimento/design/13-pagina-3d-realista.md` → §12 (decision: interactive 3D stays the main view; the reel gives only UI and 360° navigation; element list rewritten); `Apartamentos Senhora da Hora/docs/estado.md` → note at the top (order: page review, then surroundings); `conhecimento/levantamento-sitio.md` → §5 (pilot site Senhora da Hora after the page review; SamGeo evaluation); `conhecimento/insights.md` → 2026-12-11 SamGeo entry (proposed).

### 2026-12-11 — Maquette page: T3 best, T1/T2 bugs again; wants the interactive 3D back; define a path at the end [Apartamentos Senhora da Hora · hub task 187]
(two screenshots attached, red circles: T1 maquette — doorway to the bedroom with no door, kitchen run missing (only shelves with objects), the two front outer corners of the walls; T2 maquette — a grey rectangle on a back wall, the hall doorway, the kitchen (only the oven column, hob and tap floating; no cabinets), a door/window at the front left with a white blind and a black void, the front right outer corner)
> Sim,esconde
> O T3 AGORA PARECE ESTAR COM O MELHOR ASPETO DE TODOS.
> O T2 e o T1 estão outra vez cheios de BUGS mobilia a desaparecer os cantos comidos e objetos em falta.
> Janelas e portas em falta.
> Não consigo entrar e mexer e ver o 3D como antes como se fosse mesmo um modelo 3D ta preso numa vista de cima. Eu quero que seja possível entrar na casa e mexer sem ser pelas vistas 360º.
> Quero que aprendas com os erros que estas a cometer agora e no fim quando este projeto estiver finalizado vamos definir um caminho e uma ordem para as coisas de forma a evitar estes erros que estão a acontecer.
- Context: reply to the rebuilt apartments page (apartment view = Cycles renders of a cut-open maquette from 24 angles, 360° photos per room) and the question «Escondo o "Estado atual" do T3 na página do cliente?» (the T3 current-state variant is still a grey test model with furniture boxes). Diagnosis confirmed by listing the scene objects: (1) `contexto_` named both neighbour stand-ins and the room's own built-ins (kitchen, window frames, door leaves/handles) in the `mq_*`/`t1_*` scenes (`cenas_mq.py`); `maquete_blender.py` deleted all `contexto*`; T3 is one whole scene (`apartamento_real.py`) so unaffected; (2) single-plane walls thickened one by one → open outer corners, plan wall boxes not used; (3) process errors: no piece-by-piece comparison with the approved renders (§11 checklist), and fixed renders were recommended on 2026-12-10 against the client-page standard.
- Filed in: `Apartamentos Senhora da Hora/docs/estado.md` → new section «User's verdict on the maquette page (2026-12-11)» (verdict, diagnosis, decisions, open items; 2026-12-10 «no live WebGL 3D» marked superseded); `conhecimento/design/13-pagina-3d-realista.md` → §11 (decision line marked superseded; new sub-section of lessons); `conhecimento/insights.md` → 2026-12-11 process entry (proposed). Pending: define a path and order of steps at the end of the project (estado.md, insights).

### 2026-12-11 — Walk-mode test: lamp and walls «não estão clean»; T3?; the D: disk; corners stick out [Apartamentos Senhora da Hora · hub task 187]
(screenshot attached: the T1 walk view from the living room toward the hall — the rice-paper pendant striped black, blotchy walls)
> o candeeiro e as paredes não estão clean

> e o T3 ?

(after being told the office PC's D: disk had dropped out and asked to reconnect it)
> Já está ligado

(screenshot attached: the new T1 maquette, two views — the front wall's ends stand out past the left and right walls at each outer corner)
> os cantos na parede da esquerda estão salientes
- Context: the T1 whole-apartment 3D, a local test export (light map 2048 px, 32 samples), walked in the browser; then the new
  T1/T2 maquettes from the home PC. Answers given: the lamp shades are now drawn glowing (lit from inside, as in the photos); the
  wall blotches come from the 32-sample office test, the final bake is 8192 px, 256 samples, denoised; T3 keeps the maquette the
  user liked and gets the same new 3D. The corners: the plan's front wall is 25 cm against 20 cm side walls and stuck out 5 cm.
- Filed in: `Apartamentos Senhora da Hora/docs/estado.md` → «Fixes after the verdict (2026-12-11, evening)»;
  `conhecimento/design/13-pagina-3d-realista.md` → §11 lessons (more); `conhecimento/insights.md` → automatic gates.

### 2026-12-11 — Corner preview: «parece estar bem» [Apartamentos Senhora da Hora · hub task 187]
> parece estar bem
- Context: reply to the quick T1 maquette preview (640×360) sent after clipping the plan walls' ends to the side walls. Taken as
  the corners fix looking right; the final maquettes are still being rendered on the home PC.
- Filed in: `Apartamentos Senhora da Hora/docs/estado.md` (the corners fix is already listed under «Fixes after the verdict»).

### 2026-12-11 — Each apartment its own 3D, then the 360° of each room [Apartamentos Senhora da Hora · hub task 187]
> o que queres dizer o 3D que se entra nos 3 apartamentos ? cada apartamento quando se entra neles deve ter o 3D disponivel para o cliente navegar com o rato ou com o toque em mobile e depois as vistas 360 de cada respetiva divisão de cada apartamento
- Context: reply to my status line «o 3D em que se entra nos três apartamentos». Answered: yes, that is what is being built — on
  entering T1, T2 or T3 the client gets that apartment's own 3D (orbit/zoom with the mouse or touch; tap the floor to walk in at
  eye height) and the circles of each room open that room's 360° photo; the maquette is one extra view.
- Filed in: confirms the client-page standard already recorded (`conhecimento/design/13-pagina-3d-realista.md` §12 decision; memory
  «Página de cliente: padrão»); `Apartamentos Senhora da Hora/docs/estado.md` → «Fixes after the verdict» (page structure line).

### 2026-12-14 — «podes usar o PC de casa, qual é o status?» / «status?» [Apartamentos Senhora da Hora · hub task 187]
> podes usar o PC de casa, qual é o status?

> status?
- Context: the T3 web 3D was being fixed. Taken as leave to run the final exports on the home PC (render station). Answered with
  the status: T1/T2 fixed but darker than their 360°s, T3 furniture black from the bake's clamp, home PC free.
- Filed in: no new fact (the station use was already agreed, `conhecimento/posto-render.md`).

### 2026-12-14 — «o T3 está com péssimo aspeto ainda» [Apartamentos Senhora da Hora · hub task 187]
> o T3 está com péssimo aspeto ainda
- Context: the page then held a quick low-sample T3 test (grain, smears, white ceiling). Two causes found: the light bake clamped
  indirect samples at 1.0 (the scene's 360°s use 10) and the T3 ceilings face up, so the bake took the sky above them. Both fixed
  in `exportar_web.py`; the three 3Ds re-exported on the home PC; nothing is sent before each room matches its 360°.
- Filed in: `conhecimento/design/13-pagina-3d-realista.md` §11 (two lessons and the check), `conhecimento/insights.md`.

### 2026-12-14 — «já corrigiste no T2 o vaso que estava dentro das paredes num quarto ?» [Apartamentos Senhora da Hora · hub task 187]
> já corrigiste no T2 o vaso que estava dentro das paredes num quarto ?
- Context: the T2 bedroom plant whose leaves went 37 cm through the wall into the next bedroom (fixed in assembly, 2026-12-11:
  `maquete_blender.py` keeps plants inside their room). Checked in the T2 web 3D now on the page: every vertex of every plant and
  vase lies inside its own room (q1 plant: q1 only; none in a wall or another room); top-view picture sent. The T2 re-export now
  running uses the same assembled scene, so the fix stays.
- Filed in: no new fact (lesson already in `conhecimento/design/13-pagina-3d-realista.md` §11).

### 2026-12-14 — «as imagens que mandaste ainda estão com linhas pretas» / «e não só nessa zona que deste zoom, por exemplo na secretária continua com linhas pretas» [Apartamentos Senhora da Hora · hub task 187]
> as imagens que mandaste ainda estão com linhas pretas

> e não só nessa zona que deste zoom, por exemplo na secretária continua com linhas pretas
- Context: the T2 top-view picture (bedroom plant). Two causes found: (1) the plan wall boxes' sides (`parede_plano`) stand behind
  each room's wall and bake black — a black line along every wall top seen from above; the page now draws them white and lit live;
  (2) the general one: Draco quantised the UVs to 12 bits, a 2-texel grid on the 8192 light map, so thin pieces (desk and chair
  edges, bevels, legs, frames) sampled the black gaps between islands — the black lines and the zebra patches on the T3 sofa and
  chairs. UVs now at 16 bits; the three 3Ds re-exported on the home PC.
- Filed in: `conhecimento/design/13-pagina-3d-realista.md` §11 (two lessons); `exportar_web.py`, `modelo_navegacao.html`.

### 2026-12-14 — Módulos: planta mal lida outra vez + correções a fazer (2,55 m, OSB, vigas, montantes, 11x7,5) [Vila Real ARQ.8 · Gerador de documentos]
> [anexo: OBRA_Modulos.pdf gerado pelo gerador] [anexo: ARQ.8.dwfx de Vila Real]
> Esse ficheiro DWFX anexado gerou este documento PDF dos Módulos e há bastante coisa que correu mal. A planta ficou uma vez mais mal lida e com bastantes diferenças em relação ao documento dwfx, circulei algumas àreas do que estava em falta ou erradas, há módulos interiores que estão mais compridos que as paredes.
>
> [2 imagens anexas: a planta e a planta dos Módulos com círculos vermelhos nas áreas em falta ou erradas]
>
> MÓDULOS – CORREÇÕES A FAZER
>
> 1. LARGURA MÁXIMA DOS MÓDULOS
> - Nenhum módulo, exterior ou interior, pode ter mais de 2,55 m de comprimento.
> - Exceção: quando um vão + as suas ombreiras não cabe num módulo de 2,55 m
>   (ex.: vãos de 2,5 m em P02.1 e P04.2; janela de 2,7 m em P07.4), esse troço
>   é construído no local. Desenha-o como módulo a AMARELO, apenas para mostrar
>   como se constrói em obra, e identifica-o como "construído em obra" no quadro
>   de dimensões e na legenda.
> - Verificação final: no quadro de dimensões nenhum módulo (exceto os amarelos)
>   pode ter "Comp." superior a 2,55 m.
>
> 2. MONTANTES NAS JUNTAS DAS PLACAS OSB (TRAVAMENTO)
> - Placas OSB 2500x1250 colocadas deitadas, em fiadas.
> - Aplica-se igual ao OSB exterior (9 mm) e ao interior (15 mm).
> - A grelha das placas conta-se pela PAREDE INTEIRA, não por módulo.
> - As fiadas alternam o ponto de partida: 1.ª fiada começa numa extremidade da
>   parede, a 2.ª na extremidade oposta, a 3.ª de novo na primeira, e assim por
>   diante, para as juntas verticais ficarem desencontradas (travamento).
> - Cada fiada começa no ponto mais encostado possível à extremidade da parede
>   onde a placa inteira assenta.
> - Obrigatório um montante centrado em CADA junta vertical de placa (a cada
>   2,50 m ao eixo), considerando as juntas das fiadas que partem dos dois lados.
> - A fiada cortada (restante da altura) fica EM CIMA.
> - Desenhar nos alçados a quadrícula das placas (com as fiadas) para se ver que
>   todas as juntas verticais caem sobre um montante.
>
> 3. VIGAS HORIZONTAIS DOS MÓDULOS
> - Viga inferior em todo o comprimento do módulo: 11x3,5 nos exteriores,
>   7,5x3,5 nos interiores.
> - Viga superior em todo o comprimento do módulo: mesma secção da inferior
>   (11x3,5 exteriores, 7,5x3,5 interiores).
> - A altura do módulo (2,853 m exteriores / 2,543 m interiores) INCLUI as vigas
>   inferior e superior. Os montantes passam a medir:
>   altura do módulo − 0,035 − 0,035. Atualizar a lista de corte e a listagem.
> - Por baixo da viga inferior desenha-se uma peça preta riscada na diagonal,
>   apenas informativa (para cotas e alturas). Esta peça NÃO entra na lista de
>   corte; vai para uma tabela à parte nas contabilizações, só com o total em
>   metros lineares, na mesma secção da viga inferior (11x3,5 exteriores,
>   7,5x3,5 interiores).
>
> 4. ESPAÇAMENTO DOS MONTANTES
> - Montantes obrigatórios: extremidades do módulo, juntas das placas OSB (ponto
>   2), ombreiras dos vãos.
> - Entre montantes obrigatórios, os intermédios ficam equidistantes, com vão
>   livre (face a face) entre 0,40 e 0,50 m.
> - Pôr nos alçados a cota do vão livre entre todos os montantes.
>
> 5. ORIENTAÇÃO DAS PEÇAS 11x7,5
> - Todas as peças 11x7,5 (cantos, ombreiras, padieiras, peitoris) ficam com a
>   mesma orientação em todos os módulos: em alçado vê-se a face de 7,5.
> - Corrigir o P07.4 (ombreira esquerda está rodada, vê-se a face de 11).
>
> VERIFICAÇÃO ANTES DE GERAR AS FOLHAS
> Antes de gerar os desenhos, lista e confirma que estão VAZIAS estas listas:
> a) módulos (não amarelos) com comprimento > 2,55 m;
> b) juntas verticais de OSB (de qualquer fiada, exterior ou interior) sem
>    montante por baixo;
> c) vãos livres entre montantes fora de 0,40–0,50 m (indicando os casos
>    forçados por montantes obrigatórios, ver nota);
> d) peças 11x7,5 com orientação diferente de "face 7,5 em alçado".
- Context: a Gerador de documentos run on the Vila Real ARQ.8 drawing (same house as the 2026-12-10 failure); the user circled missing / wrong areas in the plan read and interior modules longer than their walls, and dictated the five module corrections plus the pre-sheet check lists (a–d). (The message also carried a linked-sessions status block, dropped here.)
- Filed in: `sistema-construtivo.md` → «Module size — length» (new sub-block «Gerador rules from 2026-12-14»: max 2,55, yellow site-built module, OSB grid, plates, studs, 11x7,5 orientation, checks; the old 3 m rule marked superseded for the Gerador); `discovercasa.md` → Gerador failure «Vila Real» (second round + plan-reading fixes); `insights.md` → 2026-12-14 entry. Open questions to the user: bottom plate across doors; 11x7,5 orientation in 7,5-thick interior walls.

### 2026-12-14 — «porque é que isto está a acontecer com os renders? Porque é que na casa de ribamar tudo correu super bem…» [Apartamentos Senhora da Hora · hub task 187]
> porque é que isto está a acontecer com os renders? Porque é que na casa de ribamar tudo correu super bem e agora estamos cheios de bugs e renders falhados?
- Context: with a screenshot of the T3 kitchen web 3D (the 12-bit-UV export: black patches on the cabinets). Answered: the
  360° renders are right; every fault is in turning the scenes into a walkable web 3D, with a new tool (`exportar_web.py`) on
  much harder content than Ribamar (room scenes assembled afterwards, far more small pieces in one 8192 light map with
  12-bit compression, a dusk scene lit by lamps on settings tuned for daylight, ceilings modelled facing up), and my own
  process errors (no room-by-room check against the 360° before showing, one symptom at a time, a guess before measuring).
- Filed in: `conhecimento/insights.md` 2026-12-14 (why Ribamar went well; the checks that become gates).

### 2026-12-14 — «o importante é aprenderes com essas falhas e usares as estratégias mais adequadas para cada obra» [all projects]
> ok o importante é aprenderes com essas falhas e usares as estratégias mais dequadas para cada obra
- Context: reply to the explanation of why Ribamar went well and the apartments failed. A standing instruction: at the start
  of each project choose the pipeline, settings and checks that fit that kind of scene, prove new tools on one room at final
  settings, and run the gates before showing.
- Filed in: `conhecimento/insights.md` 2026-12-14 (Ribamar vs apartments entry, status line); assistant memory.

### 2026-12-14 — «estas texturas e aspeto estão miseráveis» [Senhora da Hora, T3 3D]
> estas texturas e easpeto estão miseráveis, basta fazeres uma comparação visual entre as duas imagens
- Context: two of my screenshots side by side — the T3 living room in the web 3D (quick test 2: light per vertex for whole
  pieces, low-quality settings) and its 360° photo from the same point. Differences found when put side by side: walls
  brown without the floor lamp's light (whole walls moved to per-vertex light), chairs deformed and the sheer curtain broken
  into strips (the exporter cut every piece to 3000 triangles), streaks on the oval table (per-vertex light on a fan of thin
  triangles), dark floor, noisy pendant, test-quality textures.
- Lesson: compare each room's 3D with its 360° side by side, as pictures, before anything else — numbers alone (brightness)
  hid all of this. Never cut furniture geometry now that there is no size limit.
- Filed in: `conhecimento/design/13-pagina-3d-realista.md` §11 and `conhecimento/insights.md` (with the final fix).

### 2026-12-15 — «continue where you left off» [Senhora da Hora, T3 3D]
> continue where you left off
- Context: the session resumed after the side-by-side check of the T3 rooms. Work done on it: the 3D now uses its photos'
  white balance and exposures, window panes and frames fixed, two colour atlases, light map at 1024 samples, thin strips
  to corner light (details in `conhecimento/design/13-pagina-3d-realista.md` §11, 2026-12-15).
- Filed in: `conhecimento/insights.md` 2026-12-15.

### 2026-12-15 — Bottom beam under doors confirmed; asks for a demonstration of the 11 face; plan still wrong, circled areas [Vila Real ARQ.8 · Gerador de documentos]
> 1-essa viga em baixo é uma viga onde os módulos assentam e passa por baixo das portas também
> 2- explica-me melhor por favor como assim as peças de 7,5x11 mostram essa face ? demonstra-me
>
> No documento que geraste a planta ainda não me parece estar bem vou assinalar as áreas onde acho que existe conflito. O nosso gerador tem de funcionar sem erros, isto é crucial para a obra ficar bem feita, é a base de tudo

[imagem anexa: planta dos módulos de Vila Real ARQ.8 com 3 zonas circuladas]
- Context: answers the two questions of 2026-12-14: (1) the bottom plate now runs across door openings — cut on site after placing, or doors without bottom plate as before (Casa CL)? (2) interior walls are 7,5 thick so their 7,5x11 pieces show the 11 face in elevation; keep, or turn them (protrude 3,5 cm)? Plus the 3 circled areas on the module plan.
- Filed in: `sistema-construtivo.md` → «Gerador rules from 2026-12-14» (answer 1 confirmed, open question closed; question 2 kept open with the demonstration given; the three circled conflicts and fixes a–d, new check e); `discovercasa.md` → Gerador failure «Vila Real» (third round, plus the open I.S. courtyard problem); `insights.md` → 2026-12-15 entry.
- Fixes made 2026-12-15 for the three circled areas: (a) P16/P02: a room wall continuing an outside wall's line ran 26 cm into the corner module → interior wall ends now stop against the exterior modules they reach; (b) P13 at the P02/P03 corner: stood half off the corner module → aligned with the exterior frame's inner face, standing on the corner module's end; (c) P17/P18: two room walls on one line read 3 cm apart, each running through the wall that met them (P10) → collinear room walls end to end are one straight wall; (d) a module never runs past its wall's end (a door 0,7 cm from the end moved instead); (e) new pre-sheet check list "e) módulos sobrepostos em planta" (must be empty): Vila Real ARQ.8, Torres Vedras, Sobral = 0.
- Still open, found by us (not marked by the user): the I.S. courtyard (2,58 × 1,50 m) is still filled in as house because the hidden one-slope roof cannot yet span a strip with two bodies; its window is lost and an exterior wall closes the courtyard's mouth. The user is being asked how the roof is done over that strip.

### 2026-12-15 — Roof wrong: number of slopes and direction must come from the DWFx roof plan; courtyard filled in is "impensável" [Vila Real ARQ.8 · Gerador de documentos]
> ok isso era outro ponto que ia falar contigo, a cobertura ficou mal feita porque no ficheiro DWFX a orientação da cobertura não é a que utilizaste!! e são apenas duas àguas, revê o documento dwfx na página da cobertur e faz com que o nosso gerador tenha sempre esses detalhes que são importantissimos, numero de aguas e orientação das mesmas!! Depois disso dá fix na planta na zona que fechaste com uma parede exterior onde na planta isso não aparece. Como podes ver no print aquela zona que criaste na planta não existe na planta original, isso é impensável de acontecer.
> quanto a pergunta 2 quando deres fix a cobertura isso fica diferente ou continuas com a mesma questão?

[anexos: OBRA_Cobertura.pdf gerado; print da planta de Módulos gerada com a zona do pátio da I.S. circulada]
- Context: answers our question of the previous entry (how to roof the strip by the I.S. courtyard). The drawing's roof plan (sheet "Implantação e Cobertura", Vila Real ARQ.8) shows a hidden roof in TWO slopes at 8 %, ridge along the line of walls P07/P08 (over the entrance recess's inner wall line); one slope falls to the bedrooms' side (P01/P02, courtyard side), the other to the kitchen/living side (P12); section Bb confirms the ridge, both slopes falling to the parapets. The generator had ignored the roof plan, chosen one slope its own way and filled the courtyard in. "Pergunta 2" = the 11 face of the 7,5x11 pieces (previous entry).
- Filed in: `sistema-construtivo.md` → «Gerador rules from 2026-12-14» (roof from the drawing; courtyard kept open; Vila Real result); `discovercasa.md` → Gerador «Vila Real» (fourth round); `perguntas-por-obra.md` → Q14 (roof plan first); `insights.md` → 2026-12-15 (user rule + ours to tell).
- User rule (2026-12-15): the number of slopes and the direction of each are ALWAYS taken from the drawing's roof plan (important); filling in a courtyard / creating walls not in the original plan is unacceptable ("impensável").
- Done (generator, 2026-12-15): roof-plan reader `ferramentas/documentos/cobertura_desenho.py` — finds slope marks (a "N%" text next to a filled isosceles arrow head; the slope falls from the triangle's base to its apex); lays the floor plan's outline over the sheet's thickest lines (any turn and scale; Vila Real 1:200, turned 40°, 97 % of the outline on the parapet lines); reads the ridge line between marks falling away from it; slope % from the drawing (8 % at Vila Real, not our 6 %). The roof goes to the builder; the house is turned so the slopes fall along the builder's Y; each piece of a strip falls away from the ridge (a piece short of it rises to its own high wall). Courtyards are no longer filled in when the drawing gives the roof (I.S. courtyard stays open with its own gutter; its window is back). Without a readable roof plan (Torres Vedras' set has none) the generator warns "confirmar" and uses the method.
- Vila Real result: lameladas (depth along the slope 14,10 m > 8 m), 639 pieces, 17 clashes all ring-beam (amarração) crossings at corners/T's (accepted kind), 0 out of place, lists a=b=d=e=0, c=118 (forced), 30 interior 11x7,5 pieces show the 11 face (open question, unchanged by the roof).
- Answer to his question 2: the 7,5x11 question does NOT change with the roof (it concerns 7,5-thick interior walls); still open.
- To tell the user (ours): the ridge madre pair sits at 0,115 between axes (not 0,10) because the drawn ridge stands on prumos (0,6 m above the lameladas at 8 %), so each madre has its own 11-deep prumo; lameladas now ~13,8 m long — suggestion: bear them on the interior wall line under the ridge to shorten them (user to decide).

### 2026-12-15 — Missing wall (bedroom corner), explain the pipeline, lameladas max 13,5 m, P02.1/P02.2 question [Vila Real ARQ.8 · Gerador de documentos]
> está uma parede em falta, continua com erros aprimora mais de forma a não falhar nada, se for necessário revê os scripts todo e encontra as falhas ou otimiza-o. Explica-me neste momento como funciona, a pessoa dropa o ficheiro dwfx e depois o que acontece ? que script faz o que etc de forma a eu também poder dar insights ou guiar-te.
> As lameladas o comprimento máximo é de 13,5 metros portanto não vamos conseguir manter inteiras.
> No módulo P02.2 o comprimento é 2,21 e o módulo P02.1 o comprimento é 0,67, ao ver a composição de ambos os módulos se aumentasses o P02.2 e diminuísses o P02.1 poupávamos vigas, correto ?

[anexo: print da planta de Módulos gerada (Vila Real ARQ.8) com um círculo vermelho no canto entre a parede do quarto P13.2 / parede interior P20.1 e os módulos do pátio da I.S. P07.1 / P06.1]
- Context: next message after the roof fix (previous entry). Three points: (1) a wall is missing at the circled corner and "continua com erros" — he wants the generator reviewed as a whole, failures found, optimised; (2) he asks for an explanation of how the Gerador works (DWFx dropped → what happens, which script does what) so that he can give insights and guide it; (3) lameladas max length 13,5 m, so they cannot stay whole; (4) question: lengthen P02.2 (2,21) and shorten P02.1 (0,67) to save studs ("vigas" = the studs/pieces of the module composition)?
- Filed in: `sistema-construtivo.md` → lamelada maximum length 13,5 m (user fact) and the Vila Real fifth-round fixes/checks; `discovercasa.md` → Gerador «Vila Real» (fifth round; the user wants to be able to guide the generator); `insights.md` → 2026-12-15 (module joints on board joints; faithfulness checks f/g; lamelada joint over a wall to confirm).
- USER FACT (method/product): glulam beams (lameladas) are made at most 13,5 m long (user 2026-12-15). Longer spans must be split. JSON `estrutura.lameladas.comprimento_max` = 13.5 (generator side, set 2026-12-15).
- Cause of the missing wall (generator, fixed 2026-12-15): the drawing's courtyard side wall (exterior) runs on 0,6 m past the courtyard corner into the house up to the bedroom wall; the generator turned exterior walls into outline sides only, so that 0,6 m stretch was lost and the bedroom was left open to the corridor. Fix: any stretch of an exterior wall that runs past the outline into the house becomes an interior wall (`de_desenhos.planta_para_casa`, `_fora_do_contorno`).
- New automatic checks on every generation (`gerar.py` `verificacao_modulos`), shown on the web page as ATENÇÃO notes and printed with lists a–e: f) walls of the drawing with no module on them (gaps > 0,20 m); g) modules on no wall of the drawing (> 0,30 m). Vila Real now e=f=g=0 (before the fix f) reported the 0,46 m gap). All the lists (a, b, d, e, f, g) now reach the web page; before they were only printed.
- Lameladas at Vila Real: 13,88 m long (> 13,5) → split over the interior wall under the ridge (P17 line, y = 5,87): pieces 5,75 m + 8,12 m; the courtyard strip stays whole at 12,38 m. OUR choice, to confirm: the two pieces butt-jointed over the wall's axis (each bears half the wall top). How they join/connect (steel plate? overlap side by side?) is to ask the user.
- Answer to the P02 question (given in chat): making P02.2 longer (2,55) and P02.1 shorter (0,33) does NOT by itself save studs (both 9 vertical pieces), because the OSB board grid (counted over the whole wall, user 2026-12-14) puts a board joint 0,60 m from the corner and every board joint needs a stud. What saves is putting the module joint ON the board joint: P02.1 = 0,60, P02.2 = 2,275 → 8 vertical pieces (one stud less, and no more two studs 1,2 cm apart). The generator now does this on every wall (moves a joint between two plain modules onto a board joint when it takes a stud off): Vila Real P02, P09, P11, P23 each one stud less (437 → 433 module members). The user's intuition was right in spirit.
- The explanation of the pipeline (DWFx dropped → scripts) was given in the chat; not a fact to file, but it records that the user wants to be able to give insights and guide the generator.

### 2026-12-15 — Asks to see the lamelada joint question; check lists f/g: warn "possible faults", generate anyway [Vila Real ARQ.8 · Gerador de documentos]
> demonstra-me a tua pergunta por favor
> Quando as listas f e g não estão a zero deves indicar que há falhas possíveis nos parâmetros que cada lista analisa e gerar na mesma os documentos

- Context: answers our two closing questions: (1) how the two lamelada pieces join over the interior wall (a: butt joint on the wall axis + steel plate; b: side by side overlapping over the wall, bolted; c: other) — "demonstra-me a tua pergunta" = he wants to see it (a drawing of a) and b) was shown; his choice is still awaited); (2) what to do when check lists f/g are not empty — answered: warn, do not block.
- Filed in: `discovercasa.md` → Gerador «Vila Real» (decision on the check lists; pending lamelada joint); `insights.md` → 2026-12-15 (f/g item decided).
- USER DECISION (generator): when f (drawing walls with no module) or g (modules on no drawing wall), and likewise a, b, d, e, are not empty, the page says there are POSSIBLE FAULTS in what each list checks and the documents are generated anyway (never blocked). Done 2026-12-15: each non-empty list becomes a note «POSSÍVEL FALHA x) <what the list is> (n): <what may be wrong> — confirmar: <first items>», shown in a red box «Possíveis falhas: os documentos foram gerados na mesma, confirma estes pontos antes de os usar»; status «Documentos prontos — com N possíveis falhas a confirmar». Code: `de_desenhos.notas_falhas`, `LISTAS_FALHAS`; page `gerador.js` mostrarDocs. Also fixed: list items lost accents on the Windows command line (ASCII JSON now).
- PENDING: lamelada joint over the interior wall (a/b/c) — user's choice awaited (Vila Real, lameladas 5,75 + 8,12 m over the P17 line).
- Suggestion (ours, not done): print the possible faults on the Módulos PDF too.

### 2026-12-15 — Lameladas side by side; three Torres Vedras documents announced (Cobertura upgrade, quantities map, electricity map) [Vila Real ARQ.8 · Torres Vedras · Gerador de documentos]
> sobrepostas lado a lado as lameladas
> Vou-te deixar aqui 3 documentos sobre torres vedras um em relação a cobertura(podes dar upgrade no documento que geramos atualmente), mapa de quantidades de ÁREA TETO - GESSO CARTONADO AT1, ÁREA PAREDES - GESSO CARTONADO, ÁREA TETO - GESSO CARTONADO HIDRÓFUGO, ÁREA PAREDES - GESSO CARTONADO HIDRÓFUGO, ÁREA PAREDES - GESSO CARTONADO IGNÍFUGO, ÁREA PAREDES - CERÂMICO, ÁREA CHÃO - DECK e Montantes para teto e calhas de suspensão e mapa de eletricidade. Para já o mapa de quantidades e de eletricidade deixa em standby mas irão ser os próximos documentos que vamos gerar para cada obra.

- Context: (1) first line answers our question on how the two lamelada pieces join over the interior wall (a: butt joint + steel plate / b: side by side, bolted) — he chose b; (2) announces three Torres Vedras documents. The files did NOT reach the computer (not in Downloads, Desktop or the Torres Vedras folder); the user was asked to send them again.
- Filed in: `discovercasa.md` → Gerador «Vila Real» (lamelada joint closed; new pending lap length/bolts) and Gerador roadmap of documents; `insights.md` → 2026-12-15 (lamelada item decided); `sistema-construtivo.md` → lamelada maximum length paragraph (side-by-side lap, bolted); Torres Vedras `docs/estado.md` → pending documents.
- USER DECISION (method): a lamelada split on an interior wall (> 13,5 m): the two pieces LAP SIDE BY SIDE over the wall and are bolted ("sobrepostas lado a lado as lameladas"). Generator (2026-12-15): each piece runs 0,15 past the wall axis (lap 0,30 centred on the wall — OURS, to confirm), the far piece one lamelada width (0,10) over; JSON `estrutura.lameladas.sobreposicao_junta` 0.30. Vila Real: pieces 5,91 + 8,27 m (were 5,75 + 8,12 butt-jointed).
- PENDING (ours to confirm): lap length (0,30 m centred on the wall?) and the bolts (number, diameter).
- USER INFO (documents): three Torres Vedras documents announced: (1) ROOF document (Cobertura) — "podes dar upgrade no documento que geramos atualmente": use it to improve the generated Cobertura sheet; (2) QUANTITIES MAP with ÁREA TETO - GESSO CARTONADO AT1, ÁREA PAREDES - GESSO CARTONADO, ÁREA TETO - GESSO CARTONADO HIDRÓFUGO, ÁREA PAREDES - GESSO CARTONADO HIDRÓFUGO, ÁREA PAREDES - GESSO CARTONADO IGNÍFUGO, ÁREA PAREDES - CERÂMICO, ÁREA CHÃO - DECK, and Montantes para teto e calhas de suspensão; (3) ELECTRICITY MAP (mapa de eletricidade). Quantities map and electricity map: STANDBY for now, but "irão ser os próximos documentos que vamos gerar para cada obra" (roadmap).
- PENDING: the three files (Cobertura, mapa de quantidades, mapa de eletricidade of Torres Vedras) have not arrived; the user was asked to send them again. Cobertura upgrade is the only one to act on when they arrive. (Resolved 2026-12-15, see the entry «estão ai os 3 ficheiros».)
### 2026-12-15 — «status?» / «continue where you left off» [Senhora da Hora, T3 3D]
> status?

> continue where you left off
- Context: the final T3/T2/T1 export on the home PC had stopped after the T3 colour atlases (its console window closed
  while someone used the PC; no crash). Relaunched at 14:22 without any window (`pythonw` + `CREATE_NO_WINDOW`).
- Filed in: `conhecimento/posto-render.md` (no window on the desktop).

### 2026-12-15 — «não quero tudo na qualidade que o cliente supostamente irá ver» [Senhora da Hora, 3D exports]
> não quero tudo na qualidade que o cliente supostamente irá ver
- Context: reply to my offer to halve the light samples of the T2 and T1 to finish sooner. Read as «Não, quero tudo na
  qualidade que o cliente irá ver»: no shortcuts, everything at the client's final quality (1024 / 4096 samples kept).
- Filed in: this log (export left unchanged).

### 2026-12-15 — The 3 Torres Vedras files arrived; what a lamelada lap length changes [Torres Vedras · Gerador de documentos · Vila Real ARQ.8]
> estão ai os 3 ficheiros
> que diferença faz 0,30 ou menos ou mais compriemnto ?

- Context: (1) answers our request to send again the three Torres Vedras documents announced in the «sobrepostas lado a lado» entry; (2) asks about the lap length we proposed for the side-by-side lameladas (0,30 centred on the wall, "OURS, to confirm" in the «sobrepostas lado a lado» entry): what difference 0,30, less or more makes.
- Filed in: Torres Vedras `docs/estado.md` → Open questions (pending files resolved; what was done with each file; standby documents; open question 13,5 vs 12 m bar); `insights.md` → 2026-12-15 (lap length answer; standby documents roadmap; stock bars question).
- USER INFO (files): received 2026-12-15 and kept on the PC only, not in Git: (1) the roof structure D2503 as PDF (5 pages, the same set as the D2503 roof DWFx already had); (2) the "Mapa de quantidades" (2 pages); (3) the "Planta de Eletricidade" (1 page). The roof one was used to upgrade the generator's Cobertura document; the quantities map and the electricity map stay on STANDBY (the user's decision in the «sobrepostas lado a lado» entry).
- Quantities map categories, exactly as the user listed them: ÁREA TETO - GESSO CARTONADO AT1 · ÁREA PAREDES - GESSO CARTONADO · ÁREA TETO - GESSO CARTONADO HIDRÓFUGO · ÁREA PAREDES - GESSO CARTONADO HIDRÓFUGO · ÁREA PAREDES - GESSO CARTONADO IGNÍFUGO · ÁREA PAREDES - CERÂMICO · ÁREA CHÃO - DECK · Montantes para teto e calhas de suspensão.
- Roadmap (user 2026-12-15, «sobrepostas lado a lado» entry): mapa de quantidades and mapa/planta de eletricidade "irão ser os próximos documentos que vamos gerar para cada obra".
- Cobertura upgrade (ours, done 2026-12-15, now 5 sheets like D2503): lamelada cutting plan from the bars with the waste; madre pieces and joints under the madres plan; new sheet "Madres (pendentes) - Posicionamento" with one small plan per madre length; panels written "N ou M un. (inteiros + para corte)"; gutter lining detail 0,30 + 0,30 + 0,10 + 0,10 on the sections sheet.
- New standard values (ours, read from D2503): lamelada bar lengths 12 m and 13,5 m (JSON `estrutura.lameladas.comprimentos_stock`; D2503 sheet 1: "Lamelada (16x8) 13,5 m" → 8,5 m piece + "Desperdício = 5 m"; "12 m" → 11 m + "Desperdício = 1 m"); the generator packs pieces longest first and buys each bar in the shortest stock that holds them. Gutter lining profile `cobertura.caleira_oculta.perfil` [0.30, 0.30, 0.10, 0.10] (D2503 sheet 5, PORMENOR CALEIRA/ALGEROZ: parapet side, bottom, madre side, flange; development 0,80), already in the product text, now drawn on the sections sheet.
- OPEN QUESTION (for the user): D2503 cuts the 8,5 m piece from a 13,5 m bar (waste 5 m) though a 12 m bar would do (waste 3,5 m): supplier availability, price, or something else? For TV with our lengths (A 8,28 × 11, B 10,78 × 7): 18 bars of 12 m, 49,5 m of offcuts, against ≈ 57 m if A came from 13,5 m bars.
- ANSWER given (ours, bolts to confirm with the engineer): the wall carries the load; the lap only ties the two pieces together and keeps them in line. EC5 minimum bolt distances: end ≥ max(7d, 80 mm), spacing along the grain 5d → 2 × M12 need ≈ 0,23 m, 2 × M16 ≈ 0,30 m, so 0,30 fits two bolts with margin. Shorter (≈ 0,15): room for one bolt only, the pieces can turn or twist; bearing is still full only if each piece passes the far edge of the 7,5 cm amarração. Longer: no structural gain (still two beams resting on the wall), more timber, and each piece gets closer to the 13,5 m maximum. Suggestion: keep 0,30, confirm the bolts with the engineer.

### 2026-12-15 — «Sim, investiga» (madres of 0,25 m in Vila Real) [Vila Real ARQ.8 · Gerador de documentos]
> Sim, investiga

- Context: the user's answer to our question «Investigo as madres de 0,25 m que apareceram em Vila Real?» (the new "Madres (pendentes) - Posicionamento" sheet of the Cobertura document showed two very short madres by the courtyard of the Vila Real house, generated from its architecture drawing).
- Filed in: `insights.md` → Told to the user (2026-12-15, madre joints on a lamelada; no piece under 1,0 m); rulebook (madres rule + lesson) by `mestre-construtor`.
- What we found and did (ours, 2026-12-15):
  - Two madre pieces of 0,28 m (lines y 0,46 and 1,21, x 4,69-4,97, south arm by the courtyard): the madre run 1,05-4,97 is 3,92 m > peca_max 3,67, and the joint went to the farthest lamelada within reach, leaving a stub.
  - Worse, a real construction error: madre joints were chosen among ALL lameladas of the house, also ones not under that madre line. With the lameladas split on a wall and lapped side by side (the far piece stands 0,10 aside), Vila Real had 9 madre joints with no lamelada under them (x 4,69 and 8,32 on the lines south of the wall, and one on the ridge).
  - The ridge was cut 0,96 + 0,81 for no reason (1,77 fits one piece): the section-change rule (22x7,5 over the long lameladas) also added a joint on the last SHORT lamelada.
  - Fix in `ferramentas/modelo/casa_planta.py`: joints only on lameladas crossing that madre line; new `estrutura.madres.peca_min` 1,0 m (ours: with lameladas <= 0,92 apart every piece rests on at least two prumos; when the longest piece would leave a shorter end the joint moves back one lamelada); the ridge changes section only on the first and the last long lamelada. Vila Real now: 0 pieces under 1 m, 0 unsupported joints, ridge 1,77 | 1,81 (22x7,5) | 3,57. A synthetic regression test (15,0 x 14,1 m house with an interior wall) fails on the old code and passes on the new.

### 2026-12-15 — «continue where you left off» (evening) [Senhora da Hora, T3 3D]
> continue where you left off
- Context: the session resumed after a context break while the station ran the quick T3 test with the coordinates fix
  (the colour bake read every Object-mapped procedural material in the joined object's space). Test checked: the table's
  planks now run along it, the baked colours are clean; T3/T2/T1 final exports running since 18:48 (log_web10).
- Filed in: `conhecimento/design/13-pagina-3d-realista.md` §11; `insights.md` 2026-12-15 (bake that joins objects).

### 2026-12-15 — Lamelada bars: two sizes, 8 and 13,5 m [Torres Vedras · Gerador de documentos]
> lameladas penso que exitsem por causa do fornecedor dois tamanhos 8 metros e 13,5 metros

- Context: the user's answer to our question on the lamelada bars (D2503 sheet 1 cut the 8,5 m lamelada A from a 13,5 m bar, 5 m waste, though a 12 m bar would do; the generator used bars of 12 and 13,5 m and took the shortest that fits). "penso que" = the user thinks so: to confirm with the supplier.
- Filed in: JSON `estrutura.lameladas.comprimentos_stock` (by us); `sistema-construtivo.md` → ceiling beams past 8 m table row and the D2503 cutting-plan note; `insights.md` → Told to the user (2026-12-15, lamelada bars); rulebook by `mestre-construtor`.
- What we did (ours, 2026-12-15):
  - Generator bars now 8 and 13,5 m (`estrutura.lameladas.comprimentos_stock` [8.0, 13.5]). This explains D2503's A: 8,5 m does not fit an 8 m bar.
  - CONFLICT, asked to the user: D2503 sheet 1 also shows lameladas B 11 m from a "Lamelada (16x8) 12 m" bar, "Desperdício = 1 m" (company drawing), a 12 m bar the two sizes do not have. With 8 / 13,5 the 11 m piece comes from 13,5 (2,5 m waste).
  - The cutting plan: with an 8 m bar, packing the 13,5 m bars first wasted 8 m bars (6,5 + 1,5 fill one 8 m bar exactly; the old plan put 6,5 + 6,5 in a 13,5 and 1,5 + 1,5 in an 8: 5,5 m waste). Now the plan with the least waste of four (the old first-fit plus three bar-by-bar best-fill plans), never worse than before: on 2000 random sets better in 163 (about 4,7 m less waste when better), on small sets the exact optimum in 295 of 300.

### 2026-12-15 — Can we cut the lameladas ourselves? [Torres Vedras · Gerador de documentos]
> isso do corte nos podemos cortar não?

- Context: after we suggested asking the supplier to make the lameladas to length (Torres Vedras' 8,28 m lameladas miss the 8 m bar by 0,28 m and leave 5,22 m offcuts from 13,5 m bars). Our answer: yes, DiscoverCasa cuts them (the Cobertura cutting plan assumes it, as D2503 sheet 1); cutting ourselves does not remove the offcut, which is paid; and a TV lamelada cannot be cut to 8 m: it runs between the modules' inner faces on the 7,5 cm amarração, 8,28 m is that clear width.
- Filed in: nothing new as a rule (confirms DiscoverCasa cuts the bars; the offcut is paid); `insights.md` → 2026-12-15 lamelada bars entry (supplier suggestion answered).

### 2026-12-15 (later) — Lamelada bars are only 8 and 13,5 m; do not rework past projects [Gerador de documentos · Vila Real ARQ.8]
> a) só há 8 e 13,5 m mas nao te preocupes com as obras passadas esta que estamos a preparar é a mais importante quero apenas que vas comparando e aprendendo com os dados passados que geraste de forma a optimizares

- Context: the user's answer to our question whether a 12 m bar also exists (D2503 shows the 11 m B from a 12 m bar). Facts: (1) lamelada bars are only 8 and 13,5 m, CONFIRMED (closes the "penso que" of the entry above and the D2503 12 m conflict: a past project's bar, not to chase); (2) working preference: past projects are not to be reworked; the project being prepared now is the priority; compare with and learn from the data we generated before, to optimise it.
- Filed in: JSON `estrutura.lameladas.comprimentos_stock` note (by us); `sistema-construtivo.md` → ceiling beams past 8 m row, D2503 stock-bars note, Vila Real lamelada split; `insights.md` → 2026-12-15 lamelada bars (12 m closed) and new entry on the joints; rulebook by `mestre-construtor`; memory (by us).
- What we did (ours, 2026-12-15): compared Vila Real's split walls for its two 13,88 m lamelada zones over all combinations, full pipeline. On the ridge's wall (y 5,87) both options = 143 m bought in 11 bars, 22,7 m waste; right zone on the wall at y 7,33 (pieces 7,37 + 6,81) = 129,5 m in 10 bars, 9,2 m waste (one 13,5 m bar less, −13,5 m of 200×100). The configurator now picks, over all long zones together, the walls that buy the least lamelada from the 8 / 13,5 bars, then the one nearest the ridge (the old rule "nearest the ridge" was ours, "to confirm" in the log). Vila Real checked after: 644 pieces, 18 clashes, 0 out (as before), 39 madres, none < 1 m, no joint without a lamelada. Cutting plan code moved to `ferramentas/modelo/corte.py` (shared by documents and configurator).

### 2026-12-15 (later) — Send the Vila Real PDFs; start the quantities map and the electricity map [Vila Real ARQ.8 · Torres Vedras · Gerador de documentos]
> manda-me os PDFs de Vila Real e começa a trabalhar no mapa de quantidades e no da eletricidade de vila real

- Context: after the three Torres Vedras documents arrived (entry "The 3 Torres Vedras files arrived"): the user asks for the Vila Real PDFs and for the two maps (quantities, electricity) to be started for Vila Real.
- Filed in: `sistema-construtivo.md` → §4 finish (room-type finish rules, C2503) and §5 ceilings (profile spacing 0,50, row rule, CS per beam); `Construção Torres Vedras/docs/desenhos.md` → C2503 sheets (quantities map, electrical plan); `perguntas-por-obra.md` → Q19 / Q22 additions; pending items in the report.
- What we did (ours, 2026-12-15; Claude measured the company's Torres Vedras documents C2503 «Mapa de quantidades» (2 sheets) and «Esquema elétrico» (1 sheet), local PDFs):
  - Quantities map conventions (codes AT1/AT2/AP1/AP2/AP3/AP4/AC1/MT/CS, per-room finish, totals) and ceiling profile rule 0,50: see the files above. The standard `tetos.perfis.espacamento` was 0,40 (assumed) and is now 0,50 from this evidence (JSON edited by the caller, commit d91c6b7). TV model with the new rule: 321,37 m of profiles vs 321,35 m real; CS 342 vs 347.
  - Electrical plan conventions (per-room «MAPA DE QUANTIDADES POR COMPARTIMENTO», legend, notes 1–4): filed in the TV `desenhos.md`. Possible naming issue: every socket is called «Tomada RJ45» (RJ45 is a data connector).
  - Tools (commit d91c6b7): room names read from the plan drawing; new documents `<obra>_Mapa_Quantidades.pdf` (2 sheets) and `<obra>_Mapa_Eletricidade.pdf` (v1: per-room counts by a standard PROPOSED from C2503, JSON `mapa_eletricidade`, to be confirmed by the user; point positions not drawn yet). Vila Real: SALA/COZINHA is one open room, taken whole as hydrophobic (AT2/AP2), kitchen zone to confirm.

### 2026-12-15 — «deixa-me ver o estado atual dos 360 e das vistas 360» [Senhora da Hora, 3D vs 360°]
> deixa-me ver o estado atual dos 360 e das vistas 360 para perceber o que se está a passar
- Context: reply to our question whether to re-render the T2/T1 360° photos from the whole apartment's scene (their photos
  come from per-room library scenes, the 3D from the whole apartment). Sent: each room's 360° photo next to the 3D from the
  same point (T3 quick test with today's fixes, T2 final, T1 current files).
- Filed in: this log (decision pending on the re-render).

### 2026-12-15 — «o T1 parece-me bem, o T2 continua com algumas linhas pretas…» [Senhora da Hora, 3D vs 360°]
> o T1 parece-me bem, o T2 continua com algumas linhas pretas nas arestas dos objetos e das paredes e janelas, o T3 lá está estou a espera do 3D final porque das imagens que mandaste parece estar todo manchado todo sujo nem sei explicar bem
- Context: verdict on the 11 side-by-side images (T3 quick test, T2 final, T1 files of 11/12). T1 approved as it looks;
  T2: black lines along the edges of objects, walls and windows; T3: the quick test reads stained and dirty (its light
  is the low-quality test bake; the final was running).
- Filed in: this log; the T2 edge lines (three causes, two after-export passes) → `conhecimento/design/13-pagina-3d-realista.md`
  §11 «Black lines on the edges…»; insight 2026-12-16 in `conhecimento/insights.md`.

### 2026-12-16 — «continue where you left off» [Senhora da Hora, 3D vs 360°]
> continue where you left off
- Context: the session resumed ~22 h later. The browser pane had closed, so the 9-room T3 capture was redone. The new T3
  pictures were sent (whole-frame difference to the photos within ±6 levels in all 9 rooms; lamp shades, brass pendant and
  rain head, corridor frames fixed). The home PC had been switched off at 00:27 during the T1 final (log_web12, code
  1073807364), so the T1 final was relaunched (log_web13).
- Filed in: `conhecimento/posto-render.md` («Switched off mid-run»).

### 2026-12-16 — «Sim, apaga» [Render station]
> Sim, apaga
- Context: the user's answer to our question whether to delete the leftover Blender temp folders (`blender_a*`, ~4,5 GB)
  on the home PC's C: drive (0,2 GB free when measured). Done: 24 folders deleted, none of a running Blender; C: free
  10,0 → 14,4 GB.
- Filed in: `conhecimento/posto-render.md` («Switched off mid-run»).

### 2026-12-17 — «Espera pelo T1 final» [Senhora da Hora, hub upload]
> Espera pelo T1 final
- Context: the user's answer to our question whether to upload the page to the hub now (with the T1 of 11/12 plus the
  black-line passes and the per-room exposure steps) or wait for the T1 final export (the vase on the TV unit is only
  right with the new exporter). Decision: wait. The home PC came back on 17/12 at 14:06 and the T1 final started
  automatically at 14:08 (log_web14); after it: fetch, rebuild, re-check the 5 T1 rooms against the photos, show the
  user, then upload replacing doc 123.
- Filed in: this log.

### 2026-12-17 — Ceiling profile bars: 3 m [Torres Vedras · Gerador de documentos (mapa de quantidades)]
> Barras de 3 m
- Context: the user's answer to our question «De que comprimento são as barras de perfis de teto que compram?» (choices
  «Barras de 3 m» / «Barras de 4 m»). Why we asked: the Torres Vedras quantities map C2503 counts the MT (perfis de
  teto) as 1 unit per row in the bedrooms/garage (rows 3,38–3,70 m) but 50 units for 17 rows of 7,19 m in the living room.
- Filed in: `conhecimento/sistema-construtivo.md` → ceilings, «Profile spacing and rows» (open question closed; «Profile
  bars are 3 m»: same as the cantoneira; C2503 MT units are rows, so C2503 under-counts bars over 3 m); same place: the
  engine built from it (3 m bars from a cutting plan of the whole house, offcuts reused, 5 % margin, Listagem buys the
  same, third map sheet with the cutting) and OUR assumptions to confirm (end piece min 0,30 m; alternating sides; joints
  as "emendas", joint method unknown). Rulebook v8.29: `metodo/04-pisos-tetos.md` §6 (the rule) and
  `metodo/10-pontos-abertos.md` §15 (bar length closed; joint method, 0,30 m minimum, 5 % margin open). Engine: commit 2443724.

### 2026-12-17 — Ceiling profile joints: union piece [Torres Vedras · Gerador de documentos (mapa de quantidades)]
> Com peça de união
- Context: the user's answer to our question «Como emendam dois perfis de teto na mesma fiada?» (choices «Com peça de
  união» / «Sobrepostos»). Why we asked: the 3 m bar cutting plan (entry above) has joints; an overlap would use extra
  length.
- Filed in: `conhecimento/sistema-construtivo.md` → ceilings, «Profile bars are 3 m» (joint method closed: union piece,
  no overlap, no extra length; engine built from it, commit 0c84bbe: map sheet 2 «UNIÕES MT», sheet 3 «Emenda com peça
  de união», Listagem line «Peças de união de perfis de teto» (Vila Real 45), code TETO-UNIAO, `tetos.perfis.uniao`;
  Orçamentação prices TETO-PERFIL from the bars bought × 3 m: Vila Real 91 bars = 273 m, was ≈ 247 m). Still open (ours):
  union piece's Hub material (no price yet), 0,30 m shortest end piece, 5 % margin on the bars. Rulebook v8.30:
  `metodo/04-pisos-tetos.md` §6 and `metodo/10-pontos-abertos.md` §15 (joint method closed).

### 2026-12-17 — Hydrophobic Pladur: kitchen walls with plumbing and bathrooms [Vila Real · Gerador de documentos (mapa de quantidades)]
> o pladur hidrófugo é utilizado nas paredes das cozinhas onde tem instalações hidráulicas e nas casas de banho
- Context: the user's answer to our question «Na sala/cozinha de Vila Real, o hidrófugo vai em tudo ou só na cozinha?»
  (choices «Toda em hidrófugo» / «Só a cozinha»). Why we asked: the quantities map took Vila Real's open SALA/COZINHA
  wholly as hydrophobic (AT2 + AP2), following the Torres Vedras company map C2503 (cozinha, lavandaria, garagem AT2 +
  AP2; I.S. AT2 + AP4).
- Filed in: `conhecimento/sistema-construtivo.md` → §4 «Finish per room type» (hydrophobic rule: kitchen walls with
  plumbing + bathrooms; engine built from it, commit 96b1cc6; OUR readings to confirm listed there);
  `conhecimento/perguntas-por-obra.md` → Q19 (added questions: which kitchen walls have plumbing; lavandaria / garagem).
  Engine (commit 96b1cc6): worktop read from the drawing (stroke 0,50–0,70 m in front of a wall face, ≥ 1 m, with
  appliance edges such as sink / hob; dimension lines ignored); in a COZINHA the worktop's whole wall takes AP2, other
  walls AP1, ceiling AT1; no worktop read → every kitchen wall AP2 + note to confirm. Vila Real: SALA/COZINHA AT1 36,40
  m², AP1 51,04 m², AP2 11,38 m²; whole-house AT2 + AP2 down from 145,81 to 58,37 m². Rulebook v8.31: `metodo/07-paredes-exterior-interior.md`
  §9 (the rule) and `metodo/10-pontos-abertos.md` §15 (lavandaria / garagem, kitchen ceiling, bathroom board: to ask).

### 2026-12-17 — Hydrophobic Pladur: lavandaria and garagem normal board, "para já" [Vila Real · Gerador de documentos (mapa de quantidades)]
> Para já mantem só nas casas de banho e na cozinha nas paredes com àgua apenas
- Context: the user's answer to our question «Lavandaria e garagem ficam todas em hidrófugo, ou só nas paredes com água?»
  (choices «Manter AT2 + AP2» / «Só paredes com água»), following the entry above. "Para já" = for now: may change later.
- Filed in: `conhecimento/sistema-construtivo.md` → §4 «Finish per room type» (reading (c) closed: lavandaria and garagem
  AT1 + AP1; C2503's AT2 + AP2 for them marked superseded);
  `conhecimento/perguntas-por-obra.md` → Q19 (lavandaria / garagem answered: normal board; still ask which kitchen walls
  have water). Engine (commit 52c956e): JSON `mapa_quantidades.regras` I.S. AT2 + AP4; COZINHA AT1 / AP1 /
  paredes_hidraulicas AP2; everything else AT1 + AP1. Map note: «Hidrófugo só nas casas de banho e nas paredes da cozinha
  com instalações hidráulicas (utilizador 2026-12-17); lavandaria e garagem em gesso cartonado normal.» Vila Real totals:
  AT1 103,30, AT2 9,80, AP1 281,12, AP2 11,38, AP4 43,63 m²; hydrophobic AT2 + AP2 = 21,18 m² (58,37 earlier today,
  145,81 before). Still open (our readings): kitchen ceiling AT1; bathroom walls hydrophobic board under the ceramic. Rulebook
  v8.32: `metodo/07-paredes-exterior-interior.md` §9, `metodo/10-pontos-abertos.md` §15 (a) closed.

### 2026-12-17 — Kitchen ceiling: normal gypsum board (AT1), confirmed [Vila Real · Gerador de documentos (mapa de quantidades)]
> Sim, AT1
- Context: the user's answer to our question «O teto da cozinha fica em gesso cartonado normal (AT1), ou também em
  hidrófugo?» (choices «Sim, AT1» / «Não, hidrófugo»), following the entry above. Confirms our earlier reading "kitchen
  ceiling AT1, to confirm"; the company map C2503 (Torres Vedras) had the kitchen ceiling AT2.
- Filed in: `conhecimento/sistema-construtivo.md` → §4 «Finish per room type» (reading (b) kitchen ceiling AT1 marked
  confirmed); `conhecimento/perguntas-por-obra.md` → Q19 (kitchen ceiling confirmed, nothing more to ask on it). Engine
  already did this (commit 96b1cc6); JSON `mapa_quantidades._doc` now cites «Sim, AT1». Rulebook v8.33:
  `metodo/07-paredes-exterior-interior.md` §9, `metodo/10-pontos-abertos.md` §15 (b) closed. Still open (ours): bathroom
  walls hydrophobic board under the ceramic (AP4); which kitchen walls have water (read from the worktop).

### 2026-12-17 — Bathroom walls: ceramic on hydrophobic gypsum board, confirmed [Vila Real · Gerador de documentos (mapa de quantidades)]
> Sim, hidrófuga
- Context: the user's answer to our question «As paredes das casas de banho levam placa hidrófuga por baixo do cerâmico,
  ou outra base (por exemplo, placa cimentícia)?» (choices «Sim, hidrófuga» / «Não, outra base»), following the entry
  above. Confirms our reading (a): bathroom walls = ceramic (AP4) on hydrophobic gypsum board; bathroom ceiling AT2
  (hydrophobic) as before.
- Filed in: `conhecimento/sistema-construtivo.md` → §4 «Finish per room type» (reading (a) marked confirmed, both
  lines); `conhecimento/perguntas-por-obra.md` → Q19 (bathroom board confirmed, dropped from what to ask);
  `conhecimento/insights.md` → open suggestion: split the PLADUR-13 line (normal / hydrophobic) in the Listagem and the
  budget. Engine (commit c65b419): the quantities map keeps C2503's convention (AP4 per bathroom) and adds a TOTAL line
  «HIDRÓFUGO PAREDES» = AP2 + AP4 (JSON `mapa_quantidades.placa_hidrofuga_paredes` = ["AP2","AP4"]) plus a note; Vila
  Real: AP2 11,38 + AP4 43,63 → hydrophobic wall board 55,02 m², hydrophobic ceiling AT2 9,80 m². Rulebook v8.34:
  `metodo/07-paredes-exterior-interior.md` §9, `metodo/10-pontos-abertos.md` §15 (c) closed. Still open (ours): which
  kitchen walls have water (read from the worktop).

### 2026-12-17 — Wall board: order value vs value really used; yes to our own electricity agent [Vila Real · Gerador de documentos (mapa de quantidades)]
> Ok o valor de metros quadrados de hidrófugo parece-me bem mas quero que percebas uma coisa há um valor de encomenda que parece ser esse mas retirando os vãos (janelas e portas) passar a ser menor ou seja o valor que realmente vamos gastar na construção
> Sim podes criar
- Context: one message, two parts. Part 1 answers our report of the hydrophobic wall board total (AP2 + AP4 = 55,02 m²
  in Vila Real, entry above). Part 2 answers «Crio um agente de eletricidade nosso, com as RTIEBT, o ITED e o padrão
  DiscoverCasa?», asked after we reviewed a generic US «electrical-engineer» agent from a public GitHub repo (role only,
  NEC / ASHRAE, not useful as is).
- Filed in: `conhecimento/sistema-construtivo.md` → §4 «Finish per room type» (order value vs value really used: the
  order value = perimeter × pé direito with the openings not deducted, as C2503 — what is bought; the value really used
  in construction = less the doors and windows); `conhecimento/discovercasa.md` → document roadmap (pointer to the
  agent and standard below); `conhecimento/insights.md` → the generic agent review and why we built our own. Engine
  commit ebe18b0: each room's wall codes also show «<code> SEM VÃOS» (order area less the model's rough openings, from
  finished floor to pé direito; an interior wall's opening comes off the rooms on both sides; a kitchen opening on the
  worktop's wall comes off AP2), totals per code and «HIDRÓFUGO SEM VÃOS»; opening reveals (remates) not included. Vila
  Real: AP1 281,12 → 226,59; AP2 11,38 → 7,74 (a 2,70 × 1,36 window over the worktop); AP4 43,63 → 37,13; hydrophobic
  wall board 55,02 → 44,87 m². New agent `eletricista` (`.claude/agents/eletricista.md`) with its standard
  `conhecimento/eletricidade.md` (company points per room proposed from C2503, the user's words, RTIEBT and ITED minimums
  with confidence marks, open questions) and tool `ferramentas/documentos/resumo_eletricidade.py` (the map's data as
  text; it rebuilds the model first because model files live in a work folder named after the obra and another house
  with the same name can overwrite them); `CLAUDE.md` map row added; `guardiao-detalhes.md` rule «The repo is private»
  corrected to PUBLIC. Rulebook update v8.35 by `mestre-construtor` (`metodo/`).

### 2026-12-17 — «Tomada RJ45» = network outlet; research before asking [Vila Real · Torres Vedras · eletricidade]
> Tomada RJ45 são tomadas de rede mas basta pesquisares no browser e descobres
- Context: answers our question «As «Tomada RJ45» do C2503 são tomadas de energia? Separo «Tomada» (energia) de «Tomada
  RJ45» (dados)?». The second half is feedback on how to work: general technical facts, and what the company's own
  documents already say, are to be researched (web browser, local PDFs) before asking; ask only about company decisions.
- Filed in: `conhecimento/eletricidade.md` → §2 and §7 (RJ45 = data outlet, confirmed; C2503 calls its power sockets
  «Tomada RJ45», a naming error in the company document; the network outlet in C2503 is the symbol «Px. Caixa de
  aparelhagem p/ tomada dupla de par de cobre», not counted in its table; the open question closed); engine commit
  7b64940 (JSON `mapa_eletricidade`: power sockets named «Tomada», «Tomada (p/AC)», «Tomada (p/ toalheiro elétrico)»; one
  «Tomada RJ45» added per «Tomada coaxial» in salas, quartos/escritório and cozinha — ITED 4 §4.2.2 mixed outlet,
  likely; the cozinha rule gets one coaxial + one RJ45, C2503 had none; the map's room labels show «Tomadas» and
  «Telecomunicações» apart; Vila Real totals: 39 Tomada, 4 Tomada (p/AC), 2 Tomada (p/ toalheiro), 6 Tomada RJ45, 6
  coaxial, 2 fibre); `Construção Torres Vedras/docs/desenhos.md` → C2503 (⚠ line answered; appliance labels and
  house-level socket items); `conhecimento/discovercasa.md` → Working with the user (research-first rule).

### 2026-12-17 — «ok, avisa quando acabar» / «já acabou o T1?» / «O PC de casa foi abaixo ?» / «porque é que nao vê a placa gráfica?» [Render station]
> ok, avisa quando acabar

> já acabou o T1?

> O PC de casa foi abaixo ?

> porque é que nao vê a placa gráfica?
- Context: the T1 final had not ended at 16:05. The home PC was up (since 14:01) but Windows no longer sees the
  graphics card (all its functions missing from the PCI bus since that boot; last seen 16/12 16:57, after two sudden
  power losses and a GPU fault that day), so Blender baked the T1 on the CPU (estimate 19:00–22:00). The night
  shutdowns are made from the Start menu. Suggested: let the CPU run finish, leave the PC on tonight, then check the
  card's seating and power cable / the power supply.
- Filed in: `conhecimento/posto-render.md` («Graphics card gone»).

### 2026-12-17 — Electricity map: show the distribution of every element on the plan, in the C2503 style [Torres Vedras · Gerador de documentos (mapa de eletricidade)]
> imagina eu no documento de eltricidade quero que mostres a distribuição de todos os elementos e os identifiques na planta tal como nesse PDF que te enviei anexado nas legendas encontras todas as informações que quero ter no nosso mapa de eltricidade e a imagem da planta quero que esteja exatamente no mesmo estilo que essa do PDF está
- Context: sent with the company's C2503 «Esquema elétrico» PDF attached. Asks that the «Mapa de eletricidade» sheet
  draws every counted point on the plan, identified, in the same drawing style, and that the C2503 legend items are the
  information the map must carry. Done in commit 93ec650 (`ferramentas/documentos/gerar.py`): walls hatched at 45°
  between dark outlines, windows thin lines, doors with leaf and arc; focos on a grid per room joined by grey dotted
  circuit lines; switches at the doors; sockets coloured by height; kitchen appliances along the worktop, labelled; AC
  boxes with a socket at 200; telecom boxes Cx/Px/Fx beside the 30 cm sockets with dashed Ø25 conduits from the ATI;
  exterior wall lights with dotted circuits to the outside-door switches; VP, Quadro and ATI at the entrance; legend
  strip with the NOTAs and every C2503 legend item. CAM, ES and PAT are in the legend but not placed (no rule yet).
  Tested on the Vila Real house: every room's placed points equal its table.
- Filed in: `conhecimento/eletricidade.md` → §1 (status: positions are a proposal), §2 (focos rule changed to a grid;
  plan drawing rules), §3 (the user's words), §7 (open: positions to confirm; socket-height question answered by the
  C2503 legend); `Construção Torres Vedras/docs/desenhos.md` → C2503 (legend colours per height, style elements,
  measured by Claude from the PDF).

### 2026-12-17 — «Deixa acabar» [Render station]
> Deixa acabar
- Context: the user's answer to our question whether to let the T1 final finish on the CPU (graphics card missing since
  the 14:01 boot) or restart the PC to try to get the card back. Decision: let it finish on the CPU; check the card
  afterwards.
- Filed in: this log.

### 2026-12-17 — «how much longer ?» / «e se usasses a placa deste PC da empresa? o resultado é o mesmo ?» / «vamos esperar então até eu chegar a casa e perceber o que se passa com a placa gráfica de casa» [Render station]
> how much longer ?

> e se usasses a placa deste PC da empresa? o resultado é o mesmo ?

> vamos esperar então até eu chegar a casa e perceber o que se passa com a placa gráfica de casa
- Context: the T1 final baked its light on the home PC's CPU in ~2 h 40 min, then Blender crashed in the OIDN step,
  which needs a graphics card (OpenGL); the bake was lost and the automatic retry was stopped. Our answer: the office
  GTX 1050 Ti gives the same result but is ~6× slower than the RTX 2060 and its 4 GB do not fit the bake. Decision:
  wait until the user checks the home card in person; then the T1 final on the RTX 2060 (~1,5 h).
- Filed in: `conhecimento/posto-render.md` («Graphics card gone»).

### 2026-12-17 — «Não, eu aviso» [Render station]
> Não, eu aviso
- Context: the user's answer to our offer to leave a watcher that starts the T1 final by itself once the home PC's
  graphics card is back. Decision: no watcher; the user will tell us when the card works.
- Filed in: this log.

### 2026-12-17 — CAM, ES and PAT: fixed rule in the standard, changeable per house [geral · eletricidade]
> Regra fixa no padrão

> mas depois pode estar sujeita a alterações se assim foi decidi ou indicado
- Context: our question «Como queres decidir a CAM, a ES e a PAT: pergunto em cada obra, ou fica uma regra fixa no
  padrão?» (these three C2503 legend items were in the legend but never placed on the electricity plan). Decision: a
  fixed rule in the standard (not asked house by house), which a house may override when decided or indicated.
  Done in commit 794abd9 (`ferramentas/modelo/sistema_construtivo.json` `mapa_eletricidade`: `gerais` has one CAM, one
  ES, one PAT per house; new block `ited` with the rule and defaults; per-house change in `config.json` `camadas` →
  `mapa_eletricidade`: `ited` {`cam`.`em` [x, y], `pat`.`ate` [x, y], `es`.`fora_m`} in model metres, or `gerais`
  {item: null} to leave one out; tested). The rule is as the company's Torres Vedras C2503 plan draws it (measured by
  Claude: «ES / 1XØ50» a long-dashed conduit from the ATI straight out of the house; «PAT / 1XØ40» a dashed conduit
  from the ATI across the sala to its far wall; CAM only in the legend, not drawn).
- Filed in: `conhecimento/eletricidade.md` → §1 (status), §2 (ES / CAM / PAT rule, per-house change), §3 (the user's
  words), §7 (open item closed; per-house confirmations kept); `conhecimento/perguntas-por-obra.md` → new Q24 (CAM
  and PAT positions).

### 2026-12-17 — Socket counts: fixed per room type, not scaled with area [geral · eletricidade]
> número fixo dependendo da divisão
- Context: our question «O número de tomadas de cada divisão fica fixo como em Torres Vedras, ou ajusta-se à área?».
  Decision: the number of sockets (and the other fixed items) is fixed per room type, as the standard already has it
  (`sistema_construtivo.json` `mapa_eletricidade.regras`, first matching room name); not scaled with area. Focos stay
  a separate rule (grid by m² per foco), unchanged. The rest of the §2 standard stays a proposal.
- Filed in: `conhecimento/eletricidade.md` → §1 (status: per-room fixed counts confirmed), §3 (the user's words),
  §7 (scaling question closed); `ferramentas/modelo/sistema_construtivo.json` → `mapa_eletricidade._doc` (updated
  by the caller).

### 2026-12-17 — Socket counts per room type: «Estão certos» [geral · eletricidade]
> Estão certos
- Context: our question «Os números de tomadas por divisão estão certos, ou queres corrigir alguns?», asked after
  showing the standard's counts per room type (`sistema_construtivo.json` `mapa_eletricidade.regras`): sala/cozinha 18
  Tomada + 1 p/AC, 3 coaxial, 3 RJ45, 2 fibra; cozinha 10 + 1 coaxial, 1 RJ45; sala 8 + 1 p/AC, 2 coaxial, 2 RJ45,
  1 fibra; quarto/escritório 4 + 1 p/AC, 1 coaxial, 1 RJ45; lavandaria/despensa/técnica 5; garagem 2; hall/entrada/
  circulação 1; I.S. 1 + 1 toalheiro; roupeiro/closet 0; other rooms 2. We had also flagged two points: an escritório
  may need more sockets by the desk, and a garagem with 2 may be few with a workbench. Decision: the counts are
  confirmed as they are, escritório stays on the quarto rule and garagem stays at 2 (both suggestions not taken).
  Still proposed: focos per m², switch counts, positions on the plan.
- Filed in: `conhecimento/eletricidade.md` → §1 (status), §2 (counts confirmed, what stays proposed), §3 (the user's
  words), §7 (escritório question closed; value questions closed); `conhecimento/insights.md` → electricity entry
  (the two suggestions declined); `ferramentas/modelo/sistema_construtivo.json` → `mapa_eletricidade._doc` (updated by
  the caller).

### 2026-12-17 — «continue where you left off» [Render station, Senhora da Hora T1]
> continue where you left off
- Context: at 19:50 the home PC (booted 19:33) saw its RTX 2060 again; the T1 final was relaunched on it at 19:51
  (`log_web15`), with the exporter now saving the raw bake to disk right after baking.
- Filed in: `conhecimento/posto-render.md` («Graphics card gone»).

### 2026-12-17 — «vais carregar a página toda com os novos 3d certo?» / «ok podes dar upload» [Senhora da Hora, hub upload]
> vais carregar a página toda com os novos 3d certo?

> ok podes dar upload
- Context: approval to upload the whole page (building, T3/T2/T1 final 3Ds, every 360° photo; 147 MiB) in place of
  doc 123. The one-time-key function gave the signed link, but Supabase refused the file: «413 EntityTooLarge» — the
  Design organisation is on the Free plan, whose project-wide limit is 50 MB per file (the bucket limit lifted on 10/12
  does not override it). Function switched off again (410 behind JWT) and the key deleted; doc 123 unchanged (10/12).
  Options put to the user: Pro plan (500 GB per file, 250 GB egress), split the page in parts joined by the hub, or a
  page under 50 MB with lighter textures.
- Filed in: `conhecimento/design/13-pagina-3d-realista.md` (performance targets).

### 2026-12-17 — «o nosso plano da supabase já é pro e o nosso Hub está lá alojado, verifica again» [Hub upload]
> o nosso plano da supabase já é pro e o nosso Hub está lá alojado, verifica again
- Context: rechecked — the Design project (`Design`, eu-west-1) belongs to the organisation «Design», whose plan the
  Supabase API reports as `free` (tier_free). The Hub is another project in another organisation (repo `CLAUDE.md`);
  Supabase plans are per organisation, so the Hub's Pro plan does not reach the Design project. Even on Pro the global
  file limit starts at 50 MB and has to be raised in Storage settings.
- Filed in: this log.

### 2026-12-17 — Plan reader fails again on other plans; review step cannot confirm items; «Nova parede interior» unclear [Gerador de documentos · Ribamar · Gaia · Caes · Vila Real]
> Atualmente o leitor não esta a ler algumas plantas outra vez !! Ou melhor plantas diferentes daquelas que ja tenhamos experimentado enquanto outras já lê, o importante a reter é que não está a funcionar para todas as plantas. Pode ser relevante dizer que uma das vezes que não consegiui ler foi numa obra em que anexei 10 ficheiros dwfx visto que a arquitetura dessa obra veio com folhas separadas.
>
> Outro problema por exemplo esta planta ele leu mal, primeiro não identificou algumas paredes e vãos, identificou uma parte do sofá como parede, identificou a pérgola como parede. Não está a funcionar a 100 por cento ainda.
>
> Dizes 5 coisas por confirmar e elas aparecem em baixo mas tem que dar para confirmar se estão bem ou mal de forma a tu saberes e se tiverem bem prosseguir ou se tiverem mal analisar novamente ver se o script consegue dar fix. A função de nova parede interior o mouse fica em formato de mão e não se consegue perceber onde esta a comerçar a parede ou não ... Não faz sentido.
- Context: sent with 4 screenshots (not stored in the repo): the error «Não encontrei nenhuma planta neste ficheiro…»; an
  L-shaped plan with a pergola, the misreadings circled (part of a sofa read as a wall, the pergola read as a wall,
  walls and openings missed); the review step showing «5 por confirmar». Unprompted report on the Gerador de documentos.
  One of the failures was a house whose architecture came as separate sheets, 10 DWFx files dropped together.
- Done 2026-12-17 (the same session; code by the caller):
  - Reader (`ferramentas/planta/analisar.py`): dark, wall-thin fills closed even when drawn as open 3-4 point triangles (one project's
    black wall poché was lost; light or wide open fills stay open: closing them hid Vila Real's south facade); repeated parallel bands (deck boards, pergola slats: >= 5 bands each < 46 cm, <= 30 cm
    apart) removed from the wall mask, keeping the band at each end, and a deck's outer band no longer read as a facade;
    single-direction 45° hatching accepted as wall texture; free-standing untextured «walls» with no openings that touch
    no other wall (kitchen island, furniture) dropped; two openings with a short unhatched piece between them in a
    hatched wall merged (a 4 m sliding door had been read as two windows); a weak reading (score < 40) retried half a
    pixel off; short oblique pieces dropped instead of failing; a house drawn inside its plot (boundary, contour lines)
    found by grouping the wall pieces (`casa_na_regiao`; before, such sheets gave «Não encontrei nenhuma planta»).
  - Several files at once (`ferramentas/documentos/de_desenhos.py`, `candidatos_de_varios` / `ordem_ficheiros`): files
    named as plans read first; files named elevations, sections, roof, accessibility, site... skipped (said on screen,
    with their names); 300 s shared among the rest; progress shown («A ler <ficheiro> (2 de 7)…»); files left out for
    lack of time named.
  - A red-convention reading with no door or window is no longer offered (it hid the sheet's real plan); a weak red
    reading (score < 15) no longer comes before a plan read by shape.
  - A house with walls in more than two directions (Caes: wings at 45°) is reported as «Encontrei a planta, mas tem
    paredes oblíquas…» instead of «nenhuma planta»: the configurator chain builds square plans only.
  - Review step (`gerador/web/revisao.js`): each «por confirmar» item has «Está certo» (reading stands, warning goes; a
    window in an interior wall makes the wall exterior) and «Está errado» (the drawing under the plan is looked at again:
    door swing arc = door, glazing lines inside the wall = window, or sliding door from 2 m; doubtful type switched to
    the evidence or the likeliest type for its width; unusual width deleted (< 0,40 m), split where the drawing shows a
    wall piece, or turned into a standard 0,80 m interior door; overlapping openings merged; an opening outside its wall
    clamped; otherwise it says what to correct by hand). Each change shows a message with «Desfazer». The answers are
    kept and a «Relatório da revisão» button downloads them (what the reading got right and wrong, walls and openings
    only) to send back so the reader improves.
  - «Nova parede interior»: crosshair cursor (was the hand), a point that follows the pointer and turns green when it
    snaps to a wall, the start marked after the first click, a rubber band with its length, the end snapped onto a wall
    across its way, step-by-step text in the side panel.
  - Still open: Ribamar (glazed living-room wall facing the deck not found, so the outside walls do not close; an earlier
    "success" closed it only through a paving strip read as a wall; the generator now says «Encontrei a planta, mas não
    consegui fechar o contorno exterior da casa…» instead of «nenhuma planta»); Gaia (plan sheet has three stacked views Existente / Sobreposição / Proposto of a long plot;
    the reader takes the plot's walls, strips of 26,7 × 7,9 m, instead of the house); oblique-wall houses (Caes) cannot
    be built by the configurator chain yet.
- Filed in: `conhecimento/discovercasa.md` → Gerador de documentos paragraph (sixth round 2026-12-17: the user's
  requirements, what was done, what is open); `conhecimento/insights.md` → 2026-12-10 review-step entry (follow-up) and
  a new open entry on reader coverage; no change to `ferramentas/modelo/sistema_construtivo.json`.

### 2026-12-17 — Plan reader: read any plan, more fine tuning [Gerador de documentos · Vila Real · Fernão Ferro · Ribamar · Gaia · Caes · Torres Vedras · Sobral]
> eu quero que ele leia qualquer tipo de plantas e com precisão consegues dar ainda mais fine tuning nele?
- Context: the hub's «Gerador de documentos» plan reader, right after the sixth round was published the same day (entry above). Work done 2026-12-17/18.
- Done: a control set of 7 projects (Vila Real, Fernão Ferro, Ribamar, Gaia, Caes, Torres Vedras, Sobral) read before and after every change (local scratch only; no client data in Git); Vila Real, Torres Vedras and Fernão Ferro read wall for wall as before. Glazed sides (thin pane outlines between two wall ends, columns in them; corner-to-corner glazing from 1,45 m) read as openings in a wall of the house's thickness, «por confirmar»; Ribamar's outside walls now close (plan 9,0 × 14,2 m). Black fills split into triangles no longer give false openings. Thin glazing no longer replaces a real wall's thickness; 3+ thin parallel outside lines = glazing. Facade line running past the corner cut at the corner (Gaia). Two-layer walls read as one (Sobral facade 0,10 → 0,25 m, three windows). Plan offering: ground floor first by sheet name; the same plan drawn several times on a sheet offered once (Gaia: 18,2 × 5,2 m). Sheets analysed one by one as read (Sobral house 10,1 × 6,25 m found in time). Second way to find a house drawn inside its plot. Latent bug: sheet-name pattern for elevations/sections (_AL / _CT) never matched.
- Still open: oblique-wall houses (Caes); windows with dashed swing arcs typed as doors; some ~0,4 m windows missed; 20+ sheet files take several minutes (Sobral ~7 min on the PC, slower in the browser); small Ribamar oddities (0,46 m «door» at a corner, one door typed as sliding).
- Filed in: `conhecimento/discovercasa.md` → Gerador de documentos paragraph (seventh round); `conhecimento/insights.md` → 2026-12-17 entry «Plan-reader coverage is still open…» (status updated, regression-tool suggestion); no change to `ferramentas/modelo/sistema_construtivo.json`.

### 2026-12-18 — «Afinar as janelas» [Gerador de documentos · Vila Real · Fernão Ferro · Ribamar · Gaia · Caes · Torres Vedras · Sobral]
> Afinar as janelas
- Context: a button reply choosing, of the two follow-ups offered at the end of the seventh round («Afinar as janelas» — windows drawn with dashed swing arcs typed as doors, small ~0,4 m windows missed; «Ferramenta de controlo» — turn the 7-project control set into a committed tool), the window fine-tuning. Done 2026-12-18 (summary in `conhecimento/discovercasa.md`, eighth round); «Ferramenta de controlo» still offered.
- Filed in: `conhecimento/discovercasa.md` → Gerador de documentos paragraph (eighth round); `conhecimento/insights.md` → plan-reader entry (status updated; new 2026-12-18 suggestion: report reader errors per project).

### 2026-12-18 — Plan reader must work to perfection; how to stop fixes breaking other plans [Gerador de documentos]
> a ferramenta vai ajudar em que ?

> como é que podemos fazer com que não existam mais erros na leitura das plantas ? ou sejam se corriges o script de uma forma estragas outra? quais as soluções para isso ? Mais uma vez quero deixar claro que este ponto fulcral do gerador de documentos tem de estar a funcionar na PERFEIÇÃO
- Context: after the eighth round. Claude explained the «Ferramenta de controlo» (one command that reads every test project's plan, compares wall by wall and opening by opening with the last good reading, reports changes, time and reader errors; drawings stay local) and then proposed how to reach a reading without errors:
  (1) safety net: control tool + an approved reading per test project (every wall and opening, type and width, confirmed once); nothing is published unless every approved project reads the same or better; every plan that fails in the hub joins the set;
  (2) self-check against the drawing's own numbers: dimension chains, opening labels and room areas read and compared with the reading; disagreement corrected or flagged;
  (3) doubts flagged with a confidence and the hub's review step mandatory for them; the user's corrections saved into the approved set;
  (4) better source files: the DWFx files checked (Vila Real, Gaia, Sobral) carry only lines and text, no layers or objects; DWG/DXF or IFC keep layers and often door/window objects with sizes, which would make reading near exact (Torres Vedras has DWG files locally); needs to know whether the architects can send DWG/IFC (company decision) and a converter program (would need the user's permission);
  (5) rework the reader's opening rules from a fixed order into evidence scoring (glazing lines, swing, sliding leaves, dimension text, label), the type chosen by score with a margin, a small margin flagged as doubt — after (1) exists.
  Recommended order: 1 → 3 → 2 → 5, with 4 asked in parallel. Honest limit stated: fully automatic reading of any architect's drawing cannot be guaranteed 100 %; the target is that no wrong reading passes unnoticed.
- Filed in: `conhecimento/discovercasa.md` (Gerador de documentos: requirement + plan), `conhecimento/insights.md` (new entry).

### 2026-12-18 — Cheap vision model as a helper for the plan reader (question only, not to implement) [Gerador de documentos]
> e colocassemos um modelo barato apenas para ajudar na leitura da planta ?

> nao coloques ja esotu apenas a questionar?
- Context: follow-up to the five-point plan of the entry above. The second message says the user is only asking: nothing is to be implemented now.
- Answer given: a cheap vision model can be a "second opinion", not the reader: the geometric reader keeps the exact measurements (models are weak at cm-precise geometry). The model would classify each doubtful opening from a zoomed crop (door / window / sliding / passage), read room names and labels drawn as vector outlines, and help choose the ground-floor sheet. Agreement = confident; disagreement = a "dúvida" for review in the hub; it never silently overrides the reader. Its accuracy must first be measured on the control set (point 1 of the plan), so it comes after point 1, not instead of it.
- Facts checked 2026-12-18: cheapest current Anthropic model with vision is Claude Haiku 5.5 (`claude-haiku-5-5`), USD 0.10 / 0.50 per million input/output tokens (prompts up to 100K tokens); images cost about one token per 28×28 px patch (a 1280×720 crop ≈ 1,200 tokens). Estimate about 2 US cents per house with Haiku (~30 crops), about 30 cents with Claude Sonnet 5.5 (USD 2 / 10 per MTok). API data not used for training by default; inputs/outputs deleted within 30 days (Anthropic privacy centre).
- Constraints: the API key must stay server-side (e.g. a secret in a Supabase Edge Function of the Design project), never in the public repo or browser code, never the hub; client drawings would leave the PC (company decision); results are not deterministic, so cached verdicts + control set; needs an Anthropic account/key and paid usage (user's decision); new dependency (ask first); the reader works offline in the browser today, the model call needs internet.
- Status: idea only, not decided, not to be implemented now.
- Filed in: `conhecimento/insights.md` → entry «Plan reader: from heuristics to a guaranteed result» (sub-point, status idea); nothing else new.

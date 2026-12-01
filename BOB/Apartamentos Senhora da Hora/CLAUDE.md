# Apartamentos Senhora da Hora — three apartments in an existing building

**Not a DiscoverCasa build.** Interior design and an interactive presentation of three real apartments for sale (target:
a potential buyer) in an existing residential building in Senhora da Hora (ground floor + 6 storeys, 33,6 × 18,3 m
measured on the satellite — the volumetry page's 37 × 19 m was stretched, cream render). Started 2026-12-01 from a volumetry page (rev4) the user attached.

**The aim** (user 2026-12-01): «Quero qualidade máxima e super-realista. Daí ser importante os renders não saírem com
erros»; the project is big, so no renders that need redoing — approve in cheap stages first (`docs/estado.md`).

## Privacy (public repo)
Never write the street, the door number, nearby businesses, coordinates or the owner — here, in `docs/` or anywhere in
the repo. Local only (git-ignored): `desenhos/` (the client's volumetry page), `dados/` (the measured apartments,
extracted), `referencias/` (Google Earth and Street View captures: Google's copyright), `modelos/`.

## Decisions (user 2026-12-01, verbatim in `conhecimento/registo-conversas-2026-3.md`)
- **One page, one 3D**, like the volumetry page: the building from outside with the available apartments; enter one,
  see it in 3D, walk through its **360° views**, go back to the building to choose another. **Hosted in the hub's
  Páginas** (an obra «Apartamentos Senhora da Hora»).
- **T3** (ground floor, south end, east facade; measured ±5 %, ceiling 2,50 m): **current state and proposal**.
- **T2** (2nd floor, north end, east facade) and **T1** (5th floor, middle of the west facade — assumed N 13–21 m from the south end, to confirm): **real apartments**; no
  plans — follow the volumetry page's measurements (accuracy unknown: a risk, see `docs/estado.md`).
- **Styles**: «aplica um estilo a um e um estilo a outra e depois o que te sentires mais confiante usa no T1» →
  Claude's assignment (2026-12-01, the user may change it): **T3 warm contemporary** (the family flat), **T2 minimalist**,
  **T1 warm contemporary** (the style proven on the extending-table page).
- References: Google Earth (3D) and Street View (the pegman) — «se precisares de mais referências sabes onde ir buscar».

## Map
| Path | Contents |
|---|---|
| `docs/estado.md` | **start here**: stages, approval gates, quality gates, risks, where we stopped |
| `desenhos/volumetria_rev4.html` | the source page (building, surroundings in volumes, the 3 apartments embedded) |
| `dados/volumetria.json`, `dados/t1.html`… | its data in metres (`ferramentas/apartamentos/extrair_volumetria.py`) and each apartment page decoded — **its site plan is stretched 11 %: use `sitio.json`** |
| `dados/sitio.json` | **the site as measured** (stage 1): building, facade grids, terrain, neighbours, roads, trees, cameras of the references |
| `referencias/google_earth/`, `street_view/`, `street_view_zoom/`, `satelite/` | captures, one file per view (name says where from; satellite names carry the scale) |
| `dados/plantas.json`, `dados/mobiliario.json` | stage 2: the apartments' plans corrected by the facade; the furniture per variant (t3_atual, t3_proposta, t2, t1) |
| `modelos/plantas/` | stage 2: `Plantas.html` (plans, grey 3D, checks), SVGs, GLBs (`plantas.py`, `apartamento_blender.py`) |
| `dados/estilos.json`, `modelos/estilos/` | stage 3: the style spec per apartment (palette, materials, hero pieces, light) and the boards page (`quadro_estilos.py`) |
| `modelos/esboco/` | the site sketch: `esboco.glb`, renders, comparisons, `Esboco_sitio.html` (`sitio_blender.py`, `pagina_esboco.py`) |

## Method
`conhecimento/levantamento-sitio.md` (measuring the site from the satellite, Street View and Google Earth);
`conhecimento/design/13-pagina-3d-realista.md` (the realistic page: look, bake vs real-time light, white balance,
reflections, calibration against Cycles, budgets) and the design rulebook `conhecimento/design-interiores.md`; the
agent `designer-interiores` briefs and reviews every room before the user sees it.

"""Production documents straight from an architecture drawing (DWFx, or a vector PDF plotted from AutoCAD). Pure Python, runs in the browser too (Pyodide).

    python ferramentas/documentos/de_desenhos.py "<plan>.dwfx|.pdf" [--candidato N] [--escolhas escolhas.json] --saida DIR

1. candidatos(): finds the floor plans on every sheet by themselves, whatever their colours (user 2026-11-11): walls
   are recognised by their shape (ferramentas/planta/analisar.py: poché, hatching, layers, two lines, any colour), the
   scale deduced from them; the licensing convention (walls to build as red lines, planta_arquitetura.py) is kept as
   a second reader for the drawings it reads well. The sheets often carry their texts as lines, so the scale is not
   read from the title block: it is deduced.
2. planta_para_casa(): the walls found -> a configured house (the configurator's format, para_construtor.py): the
   outline of the outside faces, its sides in 3 m walls, the openings with the DiscoverCasa defaults (heights of
   conhecimento/perguntas-por-obra.md), the interior walls with their doors.
3. gerar(): the same chain as a configured house — para_construtor.converter -> casa_planta.py -> camadas.py ->
   gerar.py: Módulos, Cobertura, Listagem de material (PDF + CSV). How it is built is always the DiscoverCasa method;
   what the drawing does not say comes from the choices (roof, clear height, exterior finish) or their defaults.
"""
import argparse
import io
import json
import math
import re
import runpy
import subprocess
import sys
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from ferramentas.configurador.para_construtor import Erro as ErroForma, converter, faixas  # noqa: E402
from ferramentas.dwfx.leitor import Dwfx, linhas as linhas_texto  # noqa: E402
from ferramentas.dwfx.leitor_pdf import Pdf  # noqa: E402
from ferramentas.modelo.camadas import fundir, teto_sob_anel  # noqa: E402
from ferramentas.modelo.casa_planta import construir  # noqa: E402
from ferramentas.modelo.planta_arquitetura import ler_planta  # noqa: E402
from ferramentas.modelo.verificar import pecas_madeira, verificar  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
RAIZ = Path(__file__).resolve().parents[2]
VERMELHO = "#FF0000"
ESCALAS = (50, 100, 200)
JUNTAR_MM = 6.0      # red lines closer than this on the sheet belong to the same drawing
MIN_SEGMENTOS = 16   # fewer red lines than this: not a floor plan
# what the plan does not say (DiscoverCasa defaults, perguntas-por-obra.md: windows 1,20 high at 1,00, doors 2,20)
ESCOLHAS = {"cobertura": "escondida", "pe_direito": 2.5, "exterior": "A", "obra": "", "projeto": "", "local": ""}
JANELA_ALTURA, JANELA_PEITORIL, PORTA_ALTURA = 1.2, 1.0, 2.2
PORTA_LARGA = 1.6    # an opening at least this wide drawn as a door: a sliding glass door to the floor


# ============================================================================ 1. find the floor plans
def _segmentos_folha(paths):
    """Red axis-parallel strokes of a sheet: [(x0, y0, x1, y1)] in sheet mm."""
    out = []
    for p in paths:
        if (p.get("stroke") or "").upper() != VERMELHO:
            continue
        for sp, _cl in p["subs"]:
            for (ax, ay), (bx, by) in zip(sp, sp[1:]):
                if abs(ax - bx) < 0.05 or abs(ay - by) < 0.05:
                    out.append((min(ax, bx), min(ay, by), max(ax, bx), max(ay, by)))
    return out


def _grupos(segs):
    """Clusters of red strokes (boxes closer than JUNTAR_MM), biggest first: [(x0, y0, x1, y1, n)]."""
    caixas = [[s[0], s[1], s[2], s[3], 1] for s in segs]
    junta = True
    while junta:
        junta = False
        caixas.sort()
        res = []
        for c in caixas:
            for r in res:
                if c[0] <= r[2] + JUNTAR_MM and r[0] <= c[2] + JUNTAR_MM and c[1] <= r[3] + JUNTAR_MM and r[1] <= c[3] + JUNTAR_MM:
                    r[0], r[1], r[2], r[3], r[4] = min(r[0], c[0]), min(r[1], c[1]), max(r[2], c[2]), max(r[3], c[3]), r[4] + c[4]
                    junta = True
                    break
            else:
                res.append(c)
        caixas = res
    return sorted((tuple(c) for c in caixas if c[4] >= MIN_SEGMENTOS), key=lambda c: -c[4])


def _nota(doc):
    """How plausible a walls document is as a house plan (higher is better; 0 = not a house)."""
    if not doc:
        return 0.0
    ps = doc["paredes"]
    ext = [p for p in ps if p["exterior"]]
    L, D = doc["contorno"][1], doc["contorno"][3]
    if len(ext) < 4 or not (4.0 <= max(L, D) <= 40.0) or min(L, D) < 3.0:
        return 0.0
    tipicas = sum(0.18 <= p["espessura"] <= 0.40 for p in ext) / len(ext)  # outside walls of a licensing plan
    return len(ps) * (0.3 + tipicas) + sum(len(p["aberturas"]) for p in ps)


NAO_PLANTA = re.compile(r"ALÇAD|ALCAD|CORTE|SECÇ|SECC|PERFI|PORMEN|IMPLANT|LOCALIZ|ORTOFOTO|ÍNDICE|INDICE|CAPA|MURO|"
                        r"3D|PERSPET|RENDER|MAPA")


def escalas_carimbo(d, folha):
    """The standard scales the sheet writes («1:100», «ESC. 1/50»), most frequent first; [] when it writes none or its
    texts are drawn as lines."""
    from ferramentas.planta.analisar import ESCALAS as PADRAO
    try:
        if hasattr(d, "textos"):
            txt = [t[0] for t in d.textos(folha)]
        else:
            txt = [l["text"] for l in linhas_texto(d.glyphs(folha))]
    except (ValueError, KeyError, IndexError, AttributeError):
        return []
    conta = {}
    for t in txt:
        for m in re.finditer(r"(?<![\d.,])1\s*[:/]\s*(\d{2,3})(?![\d.,])", t):
            e = int(m.group(1))
            if e in PADRAO:
                conta[e] = conta.get(e, 0) + 1
    return sorted(conta, key=lambda e: -conta[e])


def _pode_ser_planta(nome):
    """False for a sheet named as anything but a floor plan (elevation, section, detail, site, cover, boundary wall)."""
    n = nome.upper()
    return "PLANTA" in n or not NAO_PLANTA.search(n)


# file names of a set dropped together that are no floor plan (an architecture project in separate sheets)
FICHEIRO_NAO_PLANTA = re.compile(r"ALÇAD|ALCAD|CORTE|SECÇ|SECC|PERFI|PORMEN|ACESSIB|IMPLANT|LOCALIZ|COBERT|ORTOFOTO|"
                                 r"MAPA|RENDER|PERSPET|MURO", re.I)


def ordem_ficheiros(caminhos):
    """The files of a set dropped together, floor plans first: [(caminho, prioridade)] — 0 named as a plan («planta
    piso 0», not the roof's), 1 unnamed, 2 named as elevations, sections, details, roof, accessibility or site. An
    architecture project in separate files (Ribamar 2026-12-17: 13 files) is read plans first."""
    def prio(c):
        n = Path(c).name.upper()
        if FICHEIRO_NAO_PLANTA.search(n):
            return 2
        return 0 if re.search(r"PLANTA|[_\-\s]PL[_\-\s.]|PISO|CAVE|R/?C\b|ANDAR", n) else 1
    return sorted(((c, prio(c)) for c in caminhos), key=lambda t: t[1])


def candidatos_de_varios(caminhos, tempo_total=300.0, motivos=None, progresso=None):
    """candidatos() over several files, best first, each with "caminho": plans first (ordem_ficheiros), the files named
    as elevations, sections, roof… only when nothing else was dropped, the time shared out among the files left.
    `motivos` also gets the files left out ({"ficheiro", "motivo": "nao_planta" | "sem_tempo"}); `progresso(i, n,
    caminho)` is called before each file is read (the generator shows it)."""
    import time
    t0 = time.time()
    ordem = ordem_ficheiros(caminhos)
    so_outros = all(p == 2 for _, p in ordem)
    lidos = [(c, p) for c, p in ordem if p < 2 or so_outros]
    if motivos is not None:
        motivos += [{"ficheiro": c, "motivo": "nao_planta"} for c, p in ordem if (c, p) not in lidos]
    out = []
    for i, (c, _p) in enumerate(lidos):
        resto = tempo_total - (time.time() - t0)
        if resto <= 5:
            if motivos is not None:
                motivos += [{"ficheiro": c_, "motivo": "sem_tempo"} for c_, _ in lidos[i:]]
            break
        if progresso:
            progresso(i + 1, len(lidos), c)
        tempo = max(20.0, resto / (len(lidos) - i))
        try:
            achados = candidatos(c, tempo_max=tempo, motivos=motivos)
        except (ValueError, KeyError, IndexError, OSError):
            continue
        for cand in achados:
            cand["caminho"] = c
            out.append(cand)
    return sem_repetidos(sorted(out, key=ordem_candidato))


def _piso(nome):
    """Points for the floor a sheet's name says: the ground floor first (the house's footprint), upper floors and the
    accessibility copies of a plan after (Gaia 2026-12-17: the upper floor's accessibility sheet came before the ground
    floor). An accessibility copy is a plan with routes drawn over it: it comes after the plain plans unless they read
    30 points less (Gaia 2026-12-18: its doors read better, 53,7 against the ground floor's 42,2, and it came first
    again)."""
    n = (nome or "").upper()
    m = re.search(r"PISO\s*(-?\d)", n)
    if m:
        p = 5 - 5 * int(m.group(1))
    elif re.search(r"R/?C\b|R[EÉ]S[\s\-]*DO[\s\-]*CH|T[EÉ]RREO", n):
        p = 5
    elif re.search(r"ANDAR|SUPERIOR|S[OÓ]T[AÃ]O", n):
        p = -5
    else:
        p = 0
    return p - 30 if re.search(r"ACESSIB", n) else p


def ordem_candidato(c):
    """Sort key of the plans offered: a red reading (the licensing convention) first when it reads a house (score 15+:
    some ten walls with their openings), then by score — a weak red reading (a few red walls of an extension) no longer
    comes before a full plan read by shape (Gaia 2026-12-17) — with the floor the sheet's name says (_piso)."""
    return (not (c["leitor"] == "vermelho" and c["nota"] >= 15.0), -(c["nota"] + _piso(c.get("nome"))))


def sem_repetidos(cs):
    """The same plan read twice on one sheet (the «Existente», «Sobreposição» and «Proposto» views of a licensing
    sheet, Gaia 2026-12-17) offered once: same sheet, same size within 5 cm, same walls and openings counted."""
    out = []
    for c in cs:
        k = c["planta"]
        n = (len(k["paredes"]), sum(len(p["aberturas"]) for p in k["paredes"]))
        if any(o["folha"] == c["folha"] and o.get("caminho") == c.get("caminho") and
               abs(o["planta"]["contorno"][1] - k["contorno"][1]) <= 0.05 and
               abs(o["planta"]["contorno"][3] - k["contorno"][3]) <= 0.05 and
               (len(o["planta"]["paredes"]), sum(len(p["aberturas"]) for p in o["planta"]["paredes"])) == n for o in out):
            continue
        out.append(c)
    return out


def candidatos(caminho, tempo_max=240.0, motivos=None):
    """The floor plans found in the drawing, best first: [{folha, nome, regiao, escala, nota, planta, leitor}].

    Two readers (user 2026-11-11: «cada projeto pode ter cores diferentes ou então simplesmente não usar o vermelho»,
    «leitura de qualquer tipo de parede e conseguires analisar qualquer tipo de planta»):
      - "forma": ferramentas/planta/analisar.py — walls recognised by their shape, any colour, any style (poché,
        hatching, layers, two lines), the scale deduced; plans whose walls follow two perpendicular directions;
      - "vermelho": the licensing convention (walls to build as red face lines), kept for the drawings it reads well.
    The shape reader runs on the sheets where the red one found nothing, within `tempo_max` seconds. `motivos`, when
    given, gets why a plan read was not offered ({"folha", "motivo": "obliquas" | "aberta"}), for the generator to say so."""
    import time
    from ferramentas.planta import analisar as AP
    d = Pdf(caminho) if str(caminho).lower().endswith(".pdf") else Dwfx(caminho)
    info = {i["folha"]: i for i in d.info()}
    # sheets the file names as elevations, sections, details, site or cover are never offered as the plan (an
    # elevation's facade read as a 16 x 3 m "house", Vila Real 2026-12-10) — unless the name also says PLANTA
    fora = {f for f in range(1, len(d.pages) + 1) if not _pode_ser_planta(info.get(f, {}).get("nome") or "")}
    # a red reading with no door or window is hatching or a terrain, not a house: its sheet goes to the shape reader
    # (Gaia 2026-12-17: 108 red "walls" and no opening came first and hid the sheet's plan)
    out = [c for c in _candidatos_vermelho(caminho, d, info)
           if c["folha"] not in fora and any(p["aberturas"] for p in c["planta"]["paredes"])]
    com_vermelho = {c["folha"] for c in out}
    t0 = time.time()
    paths_de = {}
    # sheets named as site, survey, sections, elevations or details last (when the file names its sheets)
    nao_planta = re.compile(r"IMPLANT|LEVANT|LEV[_\-]|GER[_\-]|GERAL|INF[_\-]|INFRA|MOD[_\-]|MODELA|LOCALIZ|SITUA|"
                            r"CORTE|[_\-]CT\b|_CT$|ALÇAD|ALCAD|[_\-]AL\b|_AL$|PORMEN|INDICE|ÍNDICE|CAPA")
    # and sheets named as plans first (…-16-CS1_PL, "Planta Piso 1"): the time runs out on files of 20+ sheets
    e_planta = re.compile(r"PLANTA|[_\-]PL\b|[_\-]PL$")

    def _nome(f):
        return (info.get(f, {}).get("nome") or "").upper()
    ordem = sorted(range(1, len(d.pages) + 1),
                   key=lambda f: (bool(nao_planta.search(_nome(f))), not e_planta.search(_nome(f)), f))

    def analisar_vista(folha, r, alvo, carimbo):
        try:
            # the scale the sheet writes (1:100 in the title block) first; the deduced ones only when it reads nothing
            # (Vila Real 2026-12-10: a site drawn around the house made the walls suggest 1:53 and the plan was lost)
            doc = None
            for e_ in carimbo[:2]:
                doc = AP.melhor(paths_de[folha], r[:4], escalas=[e_])
                if doc and doc.get("eixos"):
                    break
            # the deduced scales only when the title block reads none, or its scale gave walls but no square plan: a
            # view that is no plan at the written scale is no plan at a guessed one either (and the time is short)
            if not carimbo or (doc and not doc.get("eixos")):
                doc = AP.melhor(paths_de[folha], r[:4], esp_mm=r[4]) or doc
        except (ValueError, ZeroDivisionError, KeyError, IndexError, MemoryError):
            return
        if not doc:
            return
        e = doc.get("eixos")
        if not e:              # oblique walls: the configurator chain builds square plans only (for now)
            if motivos is not None and doc["nota"] >= 15:
                motivos.append({"folha": folha, "nome": info.get(folha, {}).get("nome", ""), "motivo": "obliquas"})
            return
        planta = {"origem_desenho": {"dwfx": Path(caminho).name, "folha": folha, "regiao": doc["regiao"],
                                     "escala": doc["escala"], "rotacao_graus": e["rotacao_graus"], "leitor": "forma",
                                     **({"folha_para_planta": e["folha_para_planta"]} if e.get("folha_para_planta") else {})},
                  "contorno": e["contorno"], "paredes": e["paredes"]}
        L, D = e["contorno"][1], e["contorno"][3]
        if min(L, D) < 4.0 or not any(p["aberturas"] for p in e["paredes"]):
            return             # a strip with no door or window is a facade, a wall or a terrain line, not a house
        try:                   # only plans that give a house's closed outline are offered
            contorno_exterior(planta["paredes"])
        except ValueError:
            # a plan was read but its outside walls do not close (a glazed wall not found: Ribamar 2026-12-17)
            if motivos is not None and doc["nota"] >= 15:
                motivos.append({"folha": folha, "nome": info.get(folha, {}).get("nome", ""), "motivo": "aberta"})
            return
        out.append({"folha": folha, "nome": info.get(folha, {}).get("nome", ""), "regiao": doc["regiao"],
                    "escala": doc["escala"], "nota": doc["nota"], "planta": planta, "leitor": "forma"})

    # 1. sheet by sheet, plans first: its views (the three most solid), each with the scale its walls suggest; the
    # views of a house's size (5–25 m) analysed at once; 2. the bigger ones (25–40 m: a warehouse, a terrace block)
    # last. Reading every sheet before analysing any lost Sobral's house to the time (2026-12-17: 22 sheets, 250 s
    # to read them, then the warehouse first)
    grandes = []
    feitas = 0
    for folha in ordem:
        if folha in com_vermelho or folha in fora or time.time() - t0 > tempo_max or feitas >= 16:
            continue
        try:
            paths = d.paths(folha, curvas=True)
        except (ValueError, KeyError, IndexError):
            continue
        carimbo = escalas_carimbo(d, folha)
        paths_de[folha] = paths
        for r in AP.regioes(paths)[:3]:          # the three most solid views of each sheet
            alvo = carimbo[0] if carimbo else AP.escala_alvo(paths, r[:4], r[4])
            if not alvo:
                continue
            lado = max(r[2] - r[0], r[3] - r[1]) * alvo / 1000
            if 40.0 < lado <= 90.0:
                # too big for a house: a house drawn inside its plot (terrain, contours, boundary); the house's own
                # walls are found in it, each likely box read (Ribamar, Caes 2026-12-17: «Não encontrei nenhuma planta»),
                # a second way when the first gives no plan (casas_na_regiao)
                ja = []
                for internas in (False, True):
                    antes = (len(out), len(motivos or ()))
                    try:
                        caixas = [c for c in AP.casas_na_regiao(paths, r[:4], alvo, internas=internas)
                                  if not any(max(abs(u - v) for u, v in zip(c, j)) < 5.0 for j in ja)]
                    except (ValueError, ZeroDivisionError, IndexError, MemoryError):
                        caixas = []
                    ja += caixas
                    for caixa in caixas:
                        if time.time() - t0 > tempo_max or feitas >= 16:
                            break
                        feitas += 1
                        analisar_vista(folha, (*caixa, r[4]), alvo, carimbo)
                    if (len(out), len(motivos or ())) != antes or time.time() - t0 > tempo_max:
                        break
            elif 25.0 < lado <= 40.0:
                grandes.append((folha, r, alvo, carimbo))
                continue
            elif 5.0 <= lado <= 25.0 and time.time() - t0 <= tempo_max and feitas < 16:
                feitas += 1
                analisar_vista(folha, r, alvo, carimbo)
        if not any(g[0] == folha for g in grandes):
            del paths_de[folha]         # the sheet's drawing is not needed any more (memory, in the browser)
    for v in grandes:
        if time.time() - t0 > tempo_max or feitas >= 16:
            break
        feitas += 1
        analisar_vista(*v)
    out = sorted(out, key=ordem_candidato)
    _ler_coberturas(d, info, out)
    for c in out:  # the rooms' names (the quantities map: which finish each room takes)
        af = c["planta"].get("origem_desenho", {}).get("folha_para_planta")
        if af:
            try:
                c["planta"]["divisoes"] = divisoes_do_desenho(d, c["folha"], af)
            except (ValueError, KeyError, IndexError):
                pass
            try:  # the worktops (the quantities map: a kitchen's walls with plumbing take hydrophobic board)
                c["planta"]["bancadas"] = bancadas_do_desenho(d.paths(c["folha"], curvas=True), af, c["planta"]["paredes"])
            except (ValueError, KeyError, IndexError):
                pass
    return out


def _ler_coberturas(d, info, cands):
    """The roof plan of the drawing (cobertura_desenho), laid over each plan offered: its slopes, their fall and the
    ridge (user 2026-12-15: «número de águas e orientação das mesmas» always from the drawing)."""
    from ferramentas.documentos import cobertura_desenho as CD
    cache = {}
    for c in cands[:6]:
        try:
            r = CD.ler(d, [f for f in range(1, len(d.pages) + 1)], contorno_exterior(c["planta"]["paredes"]),
                       {f: i.get("nome", "") for f, i in info.items()}, cache)
        except Exception:
            r = None
        if r:
            c["planta"]["cobertura_desenho"] = r


def _candidatos_vermelho(caminho, d, info):
    """Plans drawn with the licensing colour convention (walls to build as red face lines)."""
    out = []
    for folha in range(1, len(d.pages) + 1):
        paths = d.paths(folha)
        for x0, y0, x1, y1, _n in _grupos(_segmentos_folha(paths)):
            regiao = (x0 - 1, y0 - 1, x1 + 1, y1 + 1)
            melhor = None
            for esc in ESCALAS:
                try:
                    doc = ler_planta(paths, regiao, esc, VERMELHO, {"dwfx": Path(caminho).name, "folha": folha})
                    if doc:     # sheet mm -> plan metres (the red reader: X k, -Y k, less its origin)
                        ox, oy = doc["origem_desenho"]["origem_m"]
                        k = esc / 1000.0
                        doc["origem_desenho"]["folha_para_planta"] = [k, 0.0, -ox, 0.0, -k, -oy]
                except (ValueError, ZeroDivisionError, KeyError, IndexError):
                    continue
                n = _nota(doc)
                if n and (melhor is None or n > melhor["nota"]):
                    melhor = {"folha": folha, "nome": info.get(folha, {}).get("nome", ""), "regiao": [round(v, 1) for v in regiao],
                              "escala": esc, "nota": round(n, 1), "planta": doc, "leitor": "vermelho"}
            if melhor:
                out.append(melhor)
    return sorted(out, key=lambda c: -c["nota"])


def svg_planta(doc, largura=520):
    """A small SVG of the walls found (outside red, inside orange, windows blue, doors green) for the check."""
    L, D = doc["contorno"][1], doc["contorno"][3]
    s = (largura - 20) / max(L, D, 1)
    W, H = L * s + 20, D * s + 20
    el = []
    for w in doc["paredes"]:
        t = w["espessura"]
        r = (w["s0"], w["c"] - t / 2, w["s1"] - w["s0"], t) if w["eixo"] == "x" else (w["c"] - t / 2, w["s0"], t, w["s1"] - w["s0"])
        el.append(_ret(r, s, H, "#c0392b" if w["exterior"] else "#e67e22"))
        for o in w["aberturas"]:
            ro = (o["s0"], r[1], o["s1"] - o["s0"], r[3]) if w["eixo"] == "x" else (r[0], o["s0"], r[2], o["s1"] - o["s0"])
            el.append(_ret(ro, s, H, "#2e86de" if o["tipo"] == "janela" else "#27ae60"))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" width="{W:.0f}" height="{H:.0f}">'
            + "".join(el) + "</svg>")


def fundo_svg(planta, caminho, margem=1.5, maximo=120000):
    """The sheet's lines around the plan, in the plan's metres (y up), as one SVG path "d" in centimetres with y down
    (y_svg = contorno height - y): drawn under the walls in the generator's review step so each wall and opening can be
    checked against the drawing (user 2026-12-10: «todos os vãos aberturas e paredes serem propriamente
    identificadas»). None when the plan does not say where it comes from."""
    o = planta.get("origem_desenho") or {}
    af, folha = o.get("folha_para_planta"), o.get("folha")
    if not af or not folha:
        return None
    a, b, c, d, e, f = af
    L, D = planta["contorno"][1], planta["contorno"][3]
    x0, x1, y0, y1 = -margem, L + margem, -margem, D + margem
    doc = Pdf(caminho) if str(caminho).lower().endswith(".pdf") else Dwfx(caminho)
    partes, n = [], 0
    for p in doc.paths(folha, curvas=True):
        if not (p.get("stroke") or p.get("fill")):
            continue
        for sp, fechado in p["subs"]:
            if len(sp) < 2:
                continue
            pts = [(a * X + b * Y + c, d * X + e * Y + f) for X, Y in sp]
            if fechado and pts[0] != pts[-1]:
                pts.append(pts[0])
            seg = []
            for x, y in pts:
                if x0 <= x <= x1 and y0 <= y <= y1:
                    seg.append(f"{x * 100:.0f} {(D - y) * 100:.0f}")
                    continue
                if len(seg) > 1:
                    partes.append("M" + "L".join(seg))
                    n += len(seg)
                seg = []
            if len(seg) > 1:
                partes.append("M" + "L".join(seg))
                n += len(seg)
            if n > maximo:
                break
        if n > maximo:
            break
    return {"d": "".join(partes), "margem": margem} if partes else None


def _ret(r, s, H, cor):
    return (f'<rect x="{10 + r[0] * s:.1f}" y="{H - 10 - (r[1] + r[3]) * s:.1f}" width="{max(r[2] * s, 1):.1f}" '
            f'height="{max(r[3] * s, 1):.1f}" fill="{cor}"/>')


# ============================================================================ 2. walls -> configured house
def _face_fora(w):
    """(axis, line) of an outside wall's outer face."""
    return w["c"] + w["lado_exterior"] * w["espessura"] / 2


def contorno_exterior(paredes):
    """The outline of the outside faces, counter-clockwise, right angles: the union of the grid cells that lie inside
    the outside faces (a ray from the cell's centre crosses them an odd number of times), traced around."""
    ext = [w for w in paredes if w["exterior"] and w["lado_exterior"]]
    hs = [(_face_fora(w), w["s0"] - w["espessura"], w["s1"] + w["espessura"]) for w in ext if w["eixo"] == "x"]
    vs = [(_face_fora(w), w["s0"] - w["espessura"], w["s1"] + w["espessura"]) for w in ext if w["eixo"] == "y"]
    xs = sorted({round(v[0], 3) for v in vs})
    ys = sorted({round(h[0], 3) for h in hs})
    if len(xs) < 2 or len(ys) < 2:
        raise ValueError("não encontrei as faces exteriores da casa")

    def dentro(x, y):
        return sum(1 for c, a, b in vs if c > x and a <= y <= b) % 2 == 1 and \
            sum(1 for c, a, b in hs if c > y and a <= x <= b) % 2 == 1

    cel = {(i, j) for i in range(len(xs) - 1) for j in range(len(ys) - 1)
           if dentro((xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2)}
    if not cel:
        raise ValueError("não consegui fechar o contorno da casa")
    # boundary edges with the inside on the left (counter-clockwise), then chained
    arestas = {}
    for i, j in cel:
        for (a, b), viz in ((((i, j), (i + 1, j)), (i, j - 1)), (((i + 1, j), (i + 1, j + 1)), (i + 1, j)),
                            (((i + 1, j + 1), (i, j + 1)), (i, j + 1)), (((i, j + 1), (i, j)), (i - 1, j))):
            if viz not in cel:
                arestas[a] = b
    ini = min(arestas)
    pts, p = [ini], arestas[ini]
    while p != ini:
        pts.append(p)
        p = arestas[p]
        if len(pts) > 4 * len(arestas):
            raise ValueError("contorno da casa com mais de um corpo")
    # drop collinear points
    res = []
    for k, q in enumerate(pts):
        a, c = pts[k - 1], pts[(k + 1) % len(pts)]
        if not ((a[0] == q[0] == c[0]) or (a[1] == q[1] == c[1])):
            res.append([xs[q[0]], ys[q[1]]])
    return res


def _suportada(cont):
    """The builder makes houses whose every strip across X, or across Y, holds one body (para_construtor.faixas)."""
    for c in (cont, [[-y, x] for x, y in cont]):
        try:
            faixas(c)
            return True
        except ErroForma:
            pass
    return False


def _sem_recortes(cont, maximo=3):
    """A courtyard cut into a side (two inner corners in a row, its mouth on one line) filled in, smallest first,
    until the builder can make the shape: (outline, [(width, depth)]). The builder cannot yet make a house with a
    courtyard on one side and a wing on another (Vila Real 2026-12-10: the bathroom's 1,5 m courtyard)."""
    cheios = []
    if not _suportada(cont):            # coordinates a few mm apart are one line (faces read to the mm)
        for k in (0, 1):
            mapa, base = {}, None
            for v in sorted({q[k] for q in cont}):
                if base is None or v - base > 0.02:
                    base = v
                mapa[v] = base
            cont = [[mapa[q[0]], q[1]] if k == 0 else [q[0], mapa[q[1]]] for q in cont]
    while not _suportada(cont) and len(cheios) < maximo:
        n = len(cont)
        cands = []
        for i in range(n):
            a, b, c, d = (cont[(i + k) % n] for k in range(4))
            def vira(p, q, r):
                return (q[0] - p[0]) * (r[1] - q[1]) - (q[1] - p[1]) * (r[0] - q[0])
            if vira(a, b, c) < 0 and vira(b, c, d) < 0 and (a[0] == d[0] or a[1] == d[1]):
                larg, fundo = math.dist(b, c), math.dist(a, b)
                cands.append((larg * fundo, i, larg, fundo))
        if not cands:
            break
        _, i, larg, fundo = min(cands)
        tira = {(i + 1) % n, (i + 2) % n}
        novo = [q for k, q in enumerate(cont) if k not in tira]
        cont = [q for k, q in enumerate(novo)                     # points left in the middle of a straight side
                if not (novo[k - 1][0] == q[0] == novo[(k + 1) % len(novo)][0]
                        or novo[k - 1][1] == q[1] == novo[(k + 1) % len(novo)][1])]
        cheios.append((round(larg, 2), round(fundo, 2)))
    return cont, cheios


def _dentro_poligono(x, y, cont):
    """Point inside a polygon (ray casting)."""
    d = False
    for i in range(len(cont)):
        (x0, y0), (x1, y1) = cont[i - 1], cont[i]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            d = not d
    return d


def _fora_do_contorno(w, lados, ox, oy, folga=0.30):
    """The stretches (in the drawing's frame along the wall) of an outside wall that no side of the outline holds:
    longer than its thickness at a corner (a wall drawn to the other wall's outer face is not one)."""
    linha = _face_fora(w) - (oy if w["eixo"] == "x" else ox)
    d0 = ox if w["eixo"] == "x" else oy
    ivs = sorted((min(l["a"], l["b"]) + d0, max(l["a"], l["b"]) + d0) for l in lados
                 if l["eixo"] == w["eixo"] and abs(l["c"] - linha) < 0.05)
    res, s = [], w["s0"]
    for a, b in ivs:
        if a > s and a < w["s1"]:
            res.append((s, min(a, w["s1"])))
        s = max(s, b)
    if s < w["s1"]:
        res.append((s, w["s1"]))
    return [(a, b) for a, b in res if b - a > max(folga, w["espessura"] + 0.10)]


AREA_SALA = re.compile(r"^\s*(\d+(?:[.,]\d+)?)\s*m\s*(?:2|²)\s*$", re.I)


def divisoes_do_desenho(d, folha, af):
    """The rooms' names on the plan sheet: a name with its area just under it («LAVANDARIA» / «7.43 m2», Vila Real
    ARQ.8), at the plan's metres (af = folha_para_planta: x = a X + b Y + c, y = d X + e Y + f, sheet mm X, Y down):
    [{"nome", "area", "ponto": [x, y]}]. Drawings whose room names are drawn as outlines (not text) give none."""
    if hasattr(d, "glyphs"):
        ls = [l for l in linhas_texto(d.glyphs(folha)) if l["ang"] == 0]
    else:
        ls = [{"x": x, "y": y, "h": h, "ang": ang, "text": t, "xend": x + len(t) * h * 0.55}
              for t, x, y, h, ang in d.textos(folha) if abs(ang) < 1]
    out = []
    for la in ls:
        m = AREA_SALA.match(la["text"])
        if not m:
            continue
        acima = [l for l in ls if l is not la and 0 < la["y"] - l["y"] < 3.5 * la["h"]
                 and abs((l["x"] + l["xend"]) / 2 - (la["x"] + la["xend"]) / 2) < 12
                 and len(re.findall(r"[A-Za-zÀ-ÿ]", l["text"])) >= 2 and not AREA_SALA.match(l["text"])]  # «I.S.» too
        if not acima:
            continue
        nome = min(acima, key=lambda l: la["y"] - l["y"])
        X = (nome["x"] + nome["xend"] + la["x"] + la["xend"]) / 4
        Y = (nome["y"] + la["y"]) / 2
        a_, b_, c_, d_, e_, f_ = af
        out.append({"nome": nome["text"].strip(), "area": float(m.group(1).replace(",", ".")),
                    "ponto": [round(a_ * X + b_ * Y + c_, 3), round(d_ * X + e_ * Y + f_, 3)]})
    return out


def bancadas_do_desenho(paths, af, paredes, prof=(0.50, 0.70), comp_min=1.0):
    """The worktops drawn against walls (the kitchen's walls with plumbing: user 2026-12-17 «o pladur hidrófugo é
    utilizado nas paredes das cozinhas onde tem instalações hidráulicas e nas casas de banho»): a stroke parallel to a
    wall face 0,50-0,70 m in front of it (the worktop's front, ≥ 1 m, strokes in line joined) with appliances drawn in
    the band between (sink, hob: short strokes both ways - a dimension line has none). Vila Real ARQ.8: the worktop
    0,60 deep along the 4,46 m kitchen wall, sink 0,42 x 0,40 and hob 0,60 x 0,52 in it. Wardrobes and bathroom
    counters are found too: the map keeps only those in a kitchen. At the plan's metres (af as divisoes_do_desenho):
    [{"de", "ate": the wall face along the worktop, "dentro": a point in the band}]."""
    a, b, c, d, e, f = af
    H, V = [], []  # strokes along x (x0, x1, y) and along y (y0, y1, x)
    for p in paths:
        for sp, _cl in p["subs"]:
            for (X0, Y0), (X1, Y1) in zip(sp, sp[1:]):
                u0, v0 = a * X0 + b * Y0 + c, d * X0 + e * Y0 + f
                u1, v1 = a * X1 + b * Y1 + c, d * X1 + e * Y1 + f
                if abs(v1 - v0) < 0.02 and abs(u1 - u0) >= 0.25:
                    H.append((min(u0, u1), max(u0, u1), (v0 + v1) / 2))
                elif abs(u1 - u0) < 0.02 and abs(v1 - v0) >= 0.25:
                    V.append((min(v0, v1), max(v0, v1), (u0 + u1) / 2))
    out = []
    for w in paredes:
        par, perp = (H, V) if w["eixo"] == "x" else (V, H)
        for lado in (-1, 1):
            face = w["c"] + lado * w["espessura"] / 2
            fr = [(s0, s1, (k - face) * lado) for s0, s1, k in par
                  if prof[0] <= (k - face) * lado <= prof[1] and s1 > w["s0"] and s0 < w["s1"]]
            for dl in sorted({round(x[2], 2) for x in fr}):
                runs = []
                for s0, s1, _k in sorted(x for x in fr if abs(x[2] - dl) <= 0.03):
                    if runs and s0 <= runs[-1][1] + 0.05:
                        runs[-1][1] = max(runs[-1][1], s1)
                    else:
                        runs.append([s0, s1])
                for s0, s1 in runs:
                    if s1 - s0 < comp_min:
                        continue
                    pa = [x for x in par if 0.02 < (x[2] - face) * lado < dl - 0.02 and 0.25 <= x[1] - x[0] <= 0.95
                          and x[0] >= s0 - 0.02 and x[1] <= s1 + 0.02]
                    pp = [x for x in perp if x[1] - x[0] <= dl - 0.02 and s0 < x[2] < s1
                          and min((x[0] - face) * lado, (x[1] - face) * lado) > 0.01
                          and max((x[0] - face) * lado, (x[1] - face) * lado) < dl - 0.01]
                    if len(pa) < 2 or len(pp) < 2:
                        continue
                    s0, s1 = max(s0, w["s0"]), min(s1, w["s1"])
                    m = (s0 + s1) / 2
                    if w["eixo"] == "x":
                        de, ate, dentro = [s0, face], [s1, face], [m, face + lado * dl / 2]
                    else:
                        de, ate, dentro = [face, s0], [face, s1], [face + lado * dl / 2, m]
                    out.append({"de": [round(v, 3) for v in de], "ate": [round(v, 3) for v in ate],
                                "dentro": [round(v, 3) for v in dentro]})
    return out


def planta_para_casa(doc, escolhas=None):
    """The walls document -> a configured house ("discovercasa-configurador/1")."""
    E = dict(ESCOLHAS, **(escolhas or {}))
    cont = contorno_exterior(doc["paredes"])
    # the roof plan of the drawing (hidden roof): its slopes as drawn — then every strip of the house is one slope's
    # piece and a courtyard stays a courtyard (user 2026-12-15: «aquela zona que criaste na planta não existe na planta
    # original, isso é impensável de acontecer»)
    cobd = doc.get("cobertura_desenho") if E["cobertura"] == "escondida" else None
    if cobd:
        cheios = []
    else:
        cont, cheios = _sem_recortes(cont)
    avisos_forma = [f"ATENÇÃO: recorte de {l:.2f} × {f:.2f} m (pátio) tratado como casa — o construtor ainda não faz "
                    f"esta forma; as paredes do recorte entram como interiores e as quantidades têm essa área a mais"
                    for l, f in cheios]
    ox, oy = min(p[0] for p in cont), min(p[1] for p in cont)
    cont = [[round(x - ox, 3), round(y - oy, 3)] for x, y in cont]
    n = len(cont)
    lados = []
    for i in range(n):
        (x0, y0), (x1, y1) = cont[i], cont[(i + 1) % n]
        eixo = "x" if abs(y1 - y0) < 1e-6 else "y"
        lados.append({"i": i, "eixo": eixo, "c": y0 if eixo == "x" else x0, "a": x0 if eixo == "x" else y0,
                      "b": x1 if eixo == "x" else y1})
    paredes_ext = []
    for l in lados:
        comp = abs(l["b"] - l["a"])
        s = 0.0
        while comp - s > 1e-6:
            paredes_ext.append({"lado": l["i"], "s0": round(s, 3), "s1": round(min(s + 3.0, comp), 3)})
            s += 3.0
    vaos, avisos = [], avisos_forma
    dentro = set()                      # outside walls of a filled courtyard: inside walls now
    for w in doc["paredes"]:
        if not w["exterior"] or not w["lado_exterior"]:
            continue
        linha = _face_fora(w) - (oy if w["eixo"] == "x" else ox)
        d0 = ox if w["eixo"] == "x" else oy
        if cheios and not any(l["eixo"] == w["eixo"] and abs(l["c"] - linha) < 0.05
                              and min(l["a"], l["b"]) - 0.05 <= (w["s0"] + w["s1"]) / 2 - d0 <= max(l["a"], l["b"]) + 0.05
                              for l in lados):
            dentro.add(w["id"])
            continue
        for o in w["aberturas"]:
            m = (o["s0"] + o["s1"]) / 2 - d0
            lado = next((l for l in lados if l["eixo"] == w["eixo"] and abs(l["c"] - linha) < 0.05
                         and min(l["a"], l["b"]) - 1e-3 <= m <= max(l["a"], l["b"]) + 1e-3), None)
            if lado is None:
                avisos.append(f"vão de {o['s1'] - o['s0']:.2f} m na parede {w['id']} fora do contorno: ignorado")
                continue
            larg = round(o["s1"] - o["s0"], 3)
            centro = round(abs(m - lado["a"]), 3)
            # "correr" = a sliding glass door to the floor; a door at least PORTA_LARGA wide is one too; the review
            # step may give a height and a sill of its own
            if o["tipo"] in ("porta", "correr"):
                tipo = "janela_correr" if o["tipo"] == "correr" or larg >= PORTA_LARGA else "porta"
                vaos.append({"lado": lado["i"], "tipo": tipo, "centro": centro, "largura": larg,
                             "altura": float(o.get("altura") or PORTA_ALTURA),
                             **({"estore": True} if tipo != "porta" else {})})
            else:
                vaos.append({"lado": lado["i"], "tipo": "janela", "centro": centro, "largura": larg,
                             "altura": float(o.get("altura") or JANELA_ALTURA),
                             "peitoril": float(o.get("peitoril") if o.get("peitoril") is not None else JANELA_PEITORIL),
                             "estore": True})
    interiores = []
    # an outside wall that runs on past a corner of the outline into the house (Vila Real 2026-12-15: the courtyard's
    # side wall carried on 0,6 m to the bedroom wall — lost, a room left open): that stretch is an inside wall
    for w in doc["paredes"]:
        if not w["exterior"] or not w["lado_exterior"] or w["id"] in dentro:
            continue
        for a, b in _fora_do_contorno(w, lados, ox, oy):
            m = (a + b) / 2
            px, py = ((m - ox, w["c"] - oy) if w["eixo"] == "x" else (w["c"] - ox, m - oy))
            if not _dentro_poligono(px, py, cont):
                continue
            if w["eixo"] == "x":
                de, ate = [a - ox, w["c"] - oy], [b - ox, w["c"] - oy]
            else:
                de, ate = [w["c"] - ox, a - oy], [w["c"] - ox, b - oy]
            interiores.append({"de": [round(v, 3) for v in de], "ate": [round(v, 3) for v in ate]})
            avisos.append(f"parede {w['id']} continua {b - a:.2f} m para dentro da casa: entra como parede interior")
    for w in doc["paredes"]:
        if w["exterior"] and w["id"] not in dentro:
            continue
        if w["id"] in dentro and any(o["tipo"] == "janela" for o in w["aberturas"]):
            avisos.append(f"parede {w['id']} do recorte: {sum(o['tipo'] == 'janela' for o in w['aberturas'])} janela(s) "
                          f"perdida(s) ao tratar o pátio como casa")
        if w["eixo"] == "x":
            de, ate = [w["s0"] - ox, w["c"] - oy], [w["s1"] - ox, w["c"] - oy]
        else:
            de, ate = [w["c"] - ox, w["s0"] - oy], [w["c"] - ox, w["s1"] - oy]
        # interior doors are the standard 0,80 x 2,00 (method §3, "not a second standard size"): only their centre
        portas = [{"centro": round((o["s0"] + o["s1"]) / 2 - w["s0"], 3)} for o in w["aberturas"] if o["tipo"] in ("porta", "correr")]
        interiores.append({"de": [round(v, 3) for v in de], "ate": [round(v, 3) for v in ate], **({"portas": portas} if portas else {})})
    cob = {"tipo": "escondida"} if E["cobertura"] == "escondida" else {"tipo": E["cobertura"]}
    if cobd:
        cob["desenho"] = {"aguas": [{"ponto": [round(a["ponto"][0] - ox, 3), round(a["ponto"][1] - oy, 3)],
                                     "cai": a["cai"], "pct": a["pct"]} for a in cobd["aguas"]],
                          "inclinacao_pct": cobd["inclinacao_pct"], "folha": cobd.get("folha")}
        if cobd.get("cumeeira"):
            cm = dict(cobd["cumeeira"])
            cm["pos"] = round(cm["pos"] - (oy if cm["eixo"] == "x" else ox), 3)
            cob["desenho"]["cumeeira"] = cm
        avisos.append(f"cobertura lida do desenho (folha {cobd.get('folha')}): {cobd['resumo']}")
    elif E["cobertura"] == "escondida":
        avisos.append("ATENÇÃO: o desenho não tem planta de cobertura legível (setas de pendente): número de águas e "
                      "orientação escolhidos pelo método — confirmar")
    # every wall as read (axis, thickness), in the house's frame: the module plan is checked against them (gerar.py
    # lists f/g — user 2026-12-15: a wall missing, a wall invented, «isso é impensável de acontecer»)
    desenho = []
    for w in doc["paredes"]:
        a, b = (w["s0"] - ox, w["s1"] - ox) if w["eixo"] == "x" else (w["s0"] - oy, w["s1"] - oy)
        c = w["c"] - (oy if w["eixo"] == "x" else ox)
        de, ate = ([a, c], [b, c]) if w["eixo"] == "x" else ([c, a], [c, b])
        desenho.append({"id": w["id"], "de": [round(v, 3) for v in de], "ate": [round(v, 3) for v in ate],
                        "esp": round(w["espessura"], 3), "ext": bool(w["exterior"])})
    casa = {"formato": "discovercasa-configurador/1", "nome": E.get("projeto") or "Casa a partir da planta",
            "obra": E.get("obra") or "OBRA", "base": {"forma": "planta", "contorno": cont},
            "paredes_exteriores": paredes_ext, "vaos": vaos, "paredes_interiores": interiores, "cobertura": cob,
            "acabamentos": {"exterior": E["exterior"], "contra_ripado": True}, "pe_direito": float(E["pe_direito"]),
            "paredes_desenho": desenho}
    divs = [{"nome": v["nome"], "area": v["area"], "ponto": [round(v["ponto"][0] - ox, 3), round(v["ponto"][1] - oy, 3)]}
            for v in doc.get("divisoes", [])]
    divs = [v for v in divs if _dentro_poligono(v["ponto"][0], v["ponto"][1], cont)]
    if divs:
        casa["divisoes"] = divs
    banc = [{k: [round(v[k][0] - ox, 3), round(v[k][1] - oy, 3)] for k in ("de", "ate", "dentro")}
            for v in doc.get("bancadas", [])]
    banc = [v for v in banc if _dentro_poligono(v["dentro"][0], v["dentro"][1], cont)]
    if banc:
        casa["bancadas"] = banc
    return casa, avisos


# ============================================================================ 3. the documents
def _correr_aqui(cmd, capture_output=False, text=False, **_kw):
    """subprocess.run for the repo's own scripts, run in this interpreter (the browser has no processes)."""
    script, args = cmd[1], [str(a) for a in cmd[2:]]
    antigo, sys.argv = sys.argv, [script] + args
    buf, codigo = io.StringIO(), 0
    try:
        with redirect_stdout(buf):
            runpy.run_path(script, run_name="__main__")
    except SystemExit as e:
        codigo = e.code if isinstance(e.code, int) else (1 if e.code else 0)
        if e.code and not isinstance(e.code, int):
            buf.write(str(e.code))
    finally:
        sys.argv = antigo
    return subprocess.CompletedProcess(cmd, codigo, buf.getvalue() if capture_output else None, "")


def verificacao(cfg, planta, S0):
    """The checks (modelo/verificar.py) and the timber pieces for the 3D view: {"verificacao", "pecas"}."""
    S = teto_sob_anel(fundir(json.loads(json.dumps(S0)), cfg.get("camadas") or {}), cfg)
    E = fundir(S["estrutura"], {k: v for k, v in (cfg.get("estrutura") or {}).items() if k != "sistema"})
    buf = io.StringIO()
    with redirect_stdout(buf):
        G, _ = construir(json.loads(json.dumps(cfg)), S, E, planta)
    r = verificar(G)
    marcadas = {c["a"] for c in r["choques"]} | {c["b"] for c in r["choques"]} | {f["peca"] for f in r["fora"]}
    pecas = []
    for s in pecas_madeira(G):
        n = len(s["V"]) // 2
        pecas.append({"b": [[round(v, 4) for v in p] for p in s["V"][:n]], "t": [[round(v, 4) for v in p] for p in s["V"][n:]],
                      "tipo": s["tipo"], "nome": s["nome"], "erro": s["nome"] in marcadas})
    return {"verificacao": r, "pecas": pecas, "contorno": G.get("contorno_estrutura") or cfg["fundacao"]["contorno"]}


FALHA = "POSSÍVEL FALHA"
# list (gerar.py verificacao_modulos), what it is, what may be wrong when it is not empty
LISTAS_FALHAS = (
    ("f", "paredes do desenho sem módulo", "a planta dos módulos pode não ter uma parede que o desenho tem (parede mal "
     "lida, cortada num encontro ou fora do sítio)"),
    ("g", "módulos sem parede no desenho", "pode haver uma parede que o desenho não tem (zona fechada a mais ou parede "
     "fora do sítio)"),
    ("e", "módulos sobrepostos em planta", "dois módulos ocupam o mesmo sítio (encontro de paredes mal resolvido)"),
    ("a", "módulos com mais de 2,55 m", "acima do comprimento máximo de um módulo"),
    ("b", "juntas de OSB sem montante", "a junta das placas fica sem montante por baixo"),
    ("d", "peças 11x7,5 sem a face de 7,5 em alçado", "peça rodada em relação à regra"),
)


def notas_falhas(L):
    """One page note per non-empty check list: what it checks, what may be wrong, the first items."""
    return [f"{FALHA} {k}) {nome} ({len(L[k])}): {porque} — confirmar: " + "; ".join(L[k][:6])
            + (" …" if len(L[k]) > 6 else "") for k, nome, porque in LISTAS_FALHAS if L.get(k)]


def gerar(casa, saida, escolhas=None):
    """Writes planta_paredes.json, config.json and the documents (documentos/) to `saida`; returns (files, notes, checks)."""
    E = dict(ESCOLHAS, **(escolhas or {}))
    S = json.load(open(RAIZ / "ferramentas" / "modelo" / "sistema_construtivo.json", encoding="utf-8"))
    planta, cfg, notas = converter(casa, S)
    cfg["documentos"] = {"obra": E.get("obra") or casa.get("obra") or "OBRA", "projeto": E.get("projeto") or casa["nome"],
                         "local": E.get("local", "")}
    saida = Path(saida)
    saida.mkdir(parents=True, exist_ok=True)
    (saida / "planta_paredes.json").write_text(json.dumps(planta, ensure_ascii=False), encoding="utf-8")
    (saida / "config.json").write_text(json.dumps(cfg, ensure_ascii=False), encoding="utf-8")
    real = subprocess.run
    subprocess.run = _correr_aqui if sys.platform == "emscripten" else real
    try:
        r = subprocess.run([sys.executable, str(RAIZ / "ferramentas" / "documentos" / "gerar.py"), str(saida / "config.json"),
                            "--saida", str(saida / "documentos")], capture_output=True, text=True)
    finally:
        subprocess.run = real
    if r.returncode:
        porque = "\n".join(x for x in ((r.stderr or "").strip()[-1200:], (r.stdout or "").strip()[-600:]) if x)
        raise RuntimeError(f"gerar.py falhou: {porque or f'código {r.returncode}, sem mensagem'}")
    ver = verificacao(cfg, planta, S)
    # the lists that must be empty (gerar.py): a non-empty one is a POSSIBLE FAULT in what it checks, said on the page,
    # and the documents are generated anyway (user 2026-12-15: «deves indicar que há falhas possíveis nos parâmetros
    # que cada lista analisa e gerar na mesma os documentos»)
    linha = next((l for l in (r.stdout or "").splitlines() if l.startswith("LISTAS_JSON ")), None)
    if linha:
        L = json.loads(linha[len("LISTAS_JSON "):])
        ver["listas"] = L
        notas[:0] = notas_falhas(L)
    return sorted(str(p) for p in (saida / "documentos").iterdir()), notas, ver


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("dwfx")
    ap.add_argument("--candidato", type=int, default=0, help="which plan found (0 = the best)")
    ap.add_argument("--escolhas", help="JSON with cobertura, pe_direito, exterior, obra, projeto, local")
    ap.add_argument("--saida", required=True)
    a = ap.parse_args()
    cs = candidatos(a.dwfx)
    if not cs:
        raise SystemExit("nenhuma planta encontrada (um PDF digitalizado, uma imagem, ainda não tem linhas que se leiam)")
    for k, c in enumerate(cs):
        ps = c["planta"]["paredes"]
        print(f"[{k}] folha {c['folha']} {c['nome']}  1:{c['escala']}  {c['planta']['contorno'][1]:.2f} x "
              f"{c['planta']['contorno'][3]:.2f} m  {len(ps)} paredes  nota {c['nota']}")
    esc = json.load(open(a.escolhas, encoding="utf-8")) if a.escolhas else {}
    k = a.candidato
    while True:   # the first plan (from the chosen one on) that gives a closed outline
        try:
            casa, avisos = planta_para_casa(cs[k]["planta"], esc)
            break
        except ValueError as e:
            print(f"  [{k}] não dá uma casa ({e})")
            k += 1
            if k >= len(cs):
                raise SystemExit("nenhuma das plantas encontradas dá o contorno de uma casa")
    print(f"  usada a planta [{k}]")
    Path(a.saida).mkdir(parents=True, exist_ok=True)
    (Path(a.saida) / "casa.json").write_text(json.dumps(casa, ensure_ascii=False, indent=1), encoding="utf-8")
    for t in avisos:
        print("  aviso:", t)
    fich, notas, ver = gerar(casa, a.saida, esc)
    for t in notas:
        print("  nota:", t)
    v = ver["verificacao"]
    print(f"  verificação: {v['pecas']} peças, {len(v['choques'])} choques, {len(v['fora'])} fora do sítio")
    for c in v["choques"][:10]:
        print(f"    {c['cm']} cm  {c['a']}  <>  {c['b']}")
    for f in fich:
        print(" ", f)


if __name__ == "__main__":
    main()

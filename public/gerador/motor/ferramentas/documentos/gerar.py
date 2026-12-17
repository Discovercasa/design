"""Production documents of a DiscoverCasa house, in the company's D2503 standard, generated from the model:

    python ferramentas/documentos/gerar.py "<project>/modelos/casa/config.json" [--saida DIR] [--sem-reconstruir]

Rebuilds the model data (casa_planta.py + camadas.py, no Blender) and writes to <project>/documentos/:
  <obra>_Modulos.pdf            plan of the modules, elevations of every module (members by section: black
                                11x3,5 / 7,5x3,5, red 11x7,5 / 7,5x11; openings), dimensions and quantities table,
                                cut list ("Comprimento das vigas")
  <obra>_Cobertura.pdf          hidden roof: lameladas and amarração, madres / prumos / caleiras with their falls and
                                outlets, sandwich panels, typical sections through the lameladas; exposed roof: slopes
                                and their lines, ceiling beams / glulams / headers, purlins / hips / valleys / prumos,
                                panels and flashings, sections across the ridges
  <obra>_Listagem_Material.pdf  material list by chapter (structure, walls, insulation, floors, ceilings, roof,
  <obra>_Listagem_Material.csv  windows and doors, pergola), purchase units, cut list
Config "documentos" (optional): obra (code, e.g. D2503), projeto, local, revisoes [[rev, data, texto]].
"""
import argparse
import csv
import datetime
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from ferramentas.documentos.dados import (Casa, caixa_planta, comprimento_membro, contorno_planta, corte,  # noqa: E402
                                          corte_x)
from ferramentas.documentos.folha import (A4, AMARELO_DC, AZUL, CASTANHO, CINZA, CINZA_CLARO, CORES_TIPO, ESCURO_DC, MAGENTA,  # noqa: E402
                                          PRETO, VERDE, VERMELHO, Tabela, Vista, cota_h, cota_v, escala_para, fmt,
                                          folha, logo, seccao)
from ferramentas.documentos.pdf import PDF, hexcor, largura  # noqa: E402
from ferramentas.modelo.corte import barras_corte, pecas_fiada  # noqa: E402,F401  (Cobertura, ceiling profiles)
from ferramentas.documentos.codigos import areas, codigo  # noqa: E402
from ferramentas.documentos import compra as compra_hub  # noqa: E402
from ferramentas.documentos import planta_eletrica as PE  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

AZUL_CLARO = hexcor("#CFE3F5")
SVG = None  # folder for SVG previews of every sheet (--svg)
VERMELHO_CLARO = hexcor("#FBD3D3")


def clarear(cor, f=0.7):
    return tuple(c + (1 - c) * f for c in cor)


def ordem_secoes(s):
    try:
        a, b = s.lower().split("x")
        return (-float(a), -float(b))
    except ValueError:
        return (0, 0)


class Documento:
    """Sheets drawn in two passes (the total count goes in every title block)."""

    def __init__(self, info, titulo_pdf):
        self.info, self.pdf, self.folhas = info, PDF(titulo=titulo_pdf), []

    def add(self, titulo, escala, legenda, desenho, notas=()):
        self.folhas.append((titulo, escala, legenda, desenho, notas))

    def gravar(self, caminho):
        n = len(self.folhas)
        for i, (titulo, escala, legenda, desenho, notas) in enumerate(self.folhas, 1):
            pg = folha(self.pdf, self.info, titulo, i, n, escala, legenda, notas)
            desenho(pg)
        self.pdf.gravar(caminho)
        if SVG:
            self.pdf.gravar_svg(SVG, Path(caminho).stem)
        return n


# ============================================================================ MÓDULOS
def membro_cor(mb):
    us, vs = [q[0] for q in mb["poly"]], [q[1] for q in mb["poly"]]
    fino = min(max(us) - min(us), max(vs) - min(vs))
    if mb["section"].startswith("220"):
        return hexcor("#E07B00"), clarear(hexcor("#E07B00"), 0.75)
    return (PRETO, None) if fino < 0.05 else (VERMELHO, VERMELHO_CLARO)


# ============================================================================ module checks (user 2026-12-14)
COMP_MAX_MODULO = 2.55      # m: no module longer, except the ones built on site (yellow)
PLACA = 0.035               # bottom / top plate height (and the informative base piece under the module)


def _caixa_mb(mb):
    us, vs = [q[0] for q in mb["poly"]], [q[1] for q in mb["poly"]]
    return min(us), max(us), min(vs), max(vs)


def vaos_livres(m):
    """Clear gaps (face to face) between the vertical members of a module, just under its top plate (cripples over
    openings included; the stretch under a 220 lintel that reaches there is not a gap): [(u0, u1)]."""
    nivel = m.H - PLACA - 0.03
    cx = [_caixa_mb(mb) for mb in m.membros]
    vert = sorted((u0, u1) for u0, u1, v0, v1 in cx if v1 - v0 > u1 - u0 and v0 <= nivel <= v1)
    hor = [(u0, u1) for u0, u1, v0, v1 in cx if v1 - v0 <= u1 - u0 and v0 <= nivel <= v1]
    out = []
    for (a0, a1), (b0, b1) in zip(vert, vert[1:]):
        if b0 - a1 <= 0.002:
            continue
        if any(h0 < b0 - 1e-3 and h1 > a1 + 1e-3 for h0, h1 in hor):
            continue
        out.append((a1, b0))
    return out


def verificacao_modulos(casa):
    """The four lists that must be empty before the sheets are drawn (user 2026-12-14, MÓDULOS – CORREÇÕES):
    a) modules (not built on site) longer than 2,55 m; b) OSB joints with no stud under them; c) clear gaps between
    studs outside 0,40-0,50 (those forced by the studs that must be where they are, marked); d) 11x7,5 pieces not
    showing their 7,5 face in elevation. Plus "interior": the 7,5x11 of the 7,5 interior walls (11 along the wall)."""
    a, b, c, d, interior = [], [], [], [], []
    for m in sorted(casa.modulos, key=lambda m: (not m.exterior, m.rotulo)):
        if m.W > COMP_MAX_MODULO + 1e-4 and not m.em_obra:
            a.append(f"{m.rotulo}: {fmt(m.W, 3)} m")
        cx = [(_caixa_mb(mb), mb) for mb in m.membros]
        for i, f in enumerate(m.alcado.get("osb", []), 1):
            for u in f["juntas"]:
                if not 0.02 < u < m.W - 0.02:
                    continue           # on the module joint: the two end studs
                falha = False
                v = max(f["v0"], PLACA) + 0.01
                while v <= min(f["v1"], m.H - PLACA) - 0.01 and not falha:
                    vazio = any(ab[0] - 1e-3 <= u <= ab[1] + 1e-3 and ab[2] < v < ab[3] for ab in m.aberturas)
                    if not vazio:
                        ivs = sorted((u0, u1) for (u0, u1, v0, v1), _mb in cx if v0 - 1e-6 <= v <= v1 + 1e-6)
                        lo, ok = u - 0.01, False
                        for u0, u1 in ivs:
                            if u0 <= lo + 1e-4 and u1 > lo:
                                lo = u1
                            if lo >= u + 0.01 - 1e-4:
                                ok = True
                                break
                        falha = not ok
                    v += 0.05
                if falha:
                    b.append(f"{m.rotulo} fiada {i}: junta a {fmt(u, 3)} m do início do módulo")
        for g0, g1 in vaos_livres(m):
            g = g1 - g0
            if g < 0.40 - 1e-3 or g > 0.50 + 1e-3:
                motivo = ("forçado: entre peças obrigatórias (extremidade, ombreira, junta OSB), sem lugar para outro "
                          "montante" if g < 0.40 else "forçado: nenhum número de montantes dá 0,40-0,50 entre as peças "
                          "obrigatórias")
                c.append(f"{m.rotulo}: {fmt(g, 3)} m a {fmt(g0, 3)} m ({motivo})")
        for (u0, u1, v0, v1), mb in cx:
            if not mb["section"].startswith("110x75"):
                continue
            vert = v1 - v0 > u1 - u0
            face = (u1 - u0) if vert else (v1 - v0)
            if abs(face - 0.075) > 0.002:
                (d if m.exterior else interior).append(f"{m.rotulo}: {mb['tipo']} com {fmt(face * 100, 1)} cm em alçado")
    # e) modules over each other in plan (user 2026-12-14: an interior wall run into the corner module, two interior
    # lines 3 cm apart each running through the wall that met them — "O nosso gerador tem de funcionar sem erros")
    e = []
    pg = [(m.rotulo, m.pegada()) for m in casa.modulos]
    for i, (n1, p1) in enumerate(pg):
        for n2, p2 in pg[i + 1:]:
            ox, oy = min(p1[1], p2[1]) - max(p1[0], p2[0]), min(p1[3], p2[3]) - max(p1[2], p2[2])
            if ox > 0.002 and oy > 0.002:
                e.append(f"{n1} e {n2}: {fmt(ox * 100, 1)} x {fmt(oy * 100, 1)} cm")
    f, g = fiel_ao_desenho(casa)
    return {"a": a, "b": b, "c": c, "d": d, "e": e, "f": f, "g": g, "interior": interior}


def _troços(pontos, ok, passo):
    """Runs of consecutive points failing `ok`: [(first, last)]."""
    res, ini = [], None
    for i, t in enumerate(pontos):
        if not ok(t):
            ini = t if ini is None else ini
        elif ini is not None:
            res.append((ini, pontos[i - 1]))
            ini = None
    if ini is not None:
        res.append((ini, pontos[-1]))
    return [(a, b + passo) for a, b in res]


def fiel_ao_desenho(casa, passo=0.05):
    """f) stretches of the drawing's walls with no module on them; g) stretches of modules on no wall of the drawing
    (user 2026-12-15: a room wall missing at the I.S. courtyard, the courtyard closed with a wall the plan does not
    have — «isso é impensável de acontecer»). Only for houses read from a drawing (config "paredes_desenho")."""
    ds = casa.cfg.get("paredes_desenho") or []
    if not ds:
        return [], []
    pg = [(m.rotulo, m.pegada()) for m in casa.modulos]
    cont = casa.cfg.get("fundacao", {}).get("contorno") or []

    def dentro_cont(x, y):
        r = False
        for i in range(len(cont)):
            (x0, y0), (x1, y1) = cont[i - 1], cont[i]
            if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
                r = not r
        return r

    def num_modulo(x, y, t=0.03):
        return any(p[0] - t <= x <= p[1] + t and p[2] - t <= y <= p[3] + t for _n, p in pg)

    f = []
    for w in ds:
        (x0, y0), (x1, y1) = w["de"], w["ate"]
        ex = abs(y1 - y0) < 1e-6
        a, b = (min(x0, x1), max(x0, x1)) if ex else (min(y0, y1), max(y0, y1))
        c = y0 if ex else x0
        n = max(1, int((b - a) / passo))
        ts = [a + (k + 0.5) * (b - a) / n for k in range(n)]
        for t0, t1 in _troços(ts, lambda t: num_modulo(*((t, c) if ex else (c, t))), (b - a) / n):
            nas_pontas = t0 - a < 0.35 or b - t1 < 0.35
            if t1 - t0 < 0.20 or (nas_pontas and t1 - t0 < 0.35):
                continue  # a wall drawn on to the other wall's outer face, a jamb read a few cm long
            mx, my = ((t0 + t1) / 2, c) if ex else (c, (t0 + t1) / 2)
            onde = "" if dentro_cont(mx, my) else " (fora da casa: muro? confirmar)"
            f.append(f"parede {w['id']} do desenho: {fmt(t1 - t0, 2)} m sem módulo ({'x' if ex else 'y'} de "
                     f"{fmt(t0, 2)} a {fmt(t1, 2)}){onde}")

    def numa_parede(x, y):
        for w in ds:
            (x0, y0), (x1, y1) = w["de"], w["ate"]
            folga = w["esp"] / 2 + 0.15
            if abs(y1 - y0) < 1e-6:
                if abs(y - y0) <= folga and min(x0, x1) - 0.3 <= x <= max(x0, x1) + 0.3:
                    return True
            elif abs(x - x0) <= folga and min(y0, y1) - 0.3 <= y <= max(y0, y1) + 0.3:
                return True
        return False

    g = []
    for nome, (x0, x1, y0, y1) in pg:
        ex = (x1 - x0) >= (y1 - y0)
        a, b = (x0, x1) if ex else (y0, y1)
        c = (y0 + y1) / 2 if ex else (x0 + x1) / 2
        n = max(1, int((b - a) / passo))
        ts = [a + (k + 0.5) * (b - a) / n for k in range(n)]
        for t0, t1 in _troços(ts, lambda t: numa_parede(*((t, c) if ex else (c, t))), (b - a) / n):
            if t1 - t0 >= 0.30:
                g.append(f"{nome}: {fmt(t1 - t0, 2)} m sem parede no desenho ({'x' if ex else 'y'} de {fmt(t0, 2)} a "
                         f"{fmt(t1, 2)})")
    return f, g


def base_modulos(casa):
    """The informative base piece under every module's bottom plate, total metres by (exterior, section): drawn for
    the levels only, not in the cut list (user 2026-12-14)."""
    base = defaultdict(float)
    for m in casa.modulos:
        sec = next((mb["section"] for mb in m.membros if mb["tipo"] == "Travessa inferior"), "110x35" if m.exterior else "75x35")
        base[(m.exterior, sec)] += m.W
    return sorted(base.items(), key=lambda t: not t[0][0])


def planta_modulos(casa):
    xs = [v for m in casa.modulos for v in m.pegada()[:2]]
    ys = [v for m in casa.modulos for v in m.pegada()[2:]]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    e = escala_para(x1 - x0, y1 - y0, 280, 205)
    k = 1000 / e
    px0 = 10 + (340 - (x1 - x0) * k) / 2
    py0 = 12 + (275 - (y1 - y0) * k) / 2
    V = Vista(px0, py0, e, x0, y0)

    def desenho(pg):
        for m in sorted(casa.modulos, key=lambda m: m.exterior):
            a, b, c, d = m.pegada()
            (pa, pc), (pb, pd) = V.p(a, c), V.p(b, d)
            cor = AMARELO_DC if m.em_obra else (PRETO if m.exterior else VERDE)
            pg.ret(pa, pc, pb - pa, pd - pc, esp=0.3 if m.exterior else 0.22, cor=cor,
                   preench=clarear(AMARELO_DC, 0.55) if m.em_obra else (0.9, 0.9, 0.9) if m.exterior else (0.94, 0.97, 0.94))
            cx, cy = (pa + pb) / 2, (pc + pd) / 2
            ang = 90 if m.eixo == "y" else 0
            off = (-1.6 if m.exterior else -1.4) if ang == 0 else 0
            lado = 3.2 if m.exterior else 2.4
            if m.eixo == "x":
                ty = cy + (lado if (m.fora > 0) else -lado - 1.6) if m.exterior else cy + 1.6
                pg.texto(cx, ty, m.rotulo, 2.0 if m.exterior else 1.7, AZUL if m.exterior else VERDE, negrito=m.exterior, alinh="c")
            else:
                tx = cx + (-lado if (m.fora > 0) else lado + 1.6) if m.exterior else cx - 1.6
                pg.texto(tx, cy, m.rotulo, 2.0 if m.exterior else 1.7, AZUL if m.exterior else VERDE, negrito=m.exterior,
                         alinh="c", ang=90)
            del off
        # module lengths along every exterior wall, outside it
        for pid, mods in casa.paredes(True).items():
            m0 = mods[0]
            if m0.eixo == "x":
                a, b, c, d = m0.pegada()
                yf = d if m0.fora > 0 else c
                pts = [V.p(m.pegada()[0], yf)[0] for m in mods] + [V.p(mods[-1].pegada()[1], yf)[0]]
                yo = V.p(0, yf)[1]
                cota_h(pg, pts, yo + (1 if m0.fora > 0 else -1) * 7.0, yo + (1 if m0.fora > 0 else -1) * 9.0,
                       [fmt(m.W) for m in mods], 1.8)
            else:
                a, b, c, d = m0.pegada()
                xf = a if m0.fora > 0 else b
                pts = [V.p(xf, m.pegada()[2])[1] for m in mods] + [V.p(xf, mods[-1].pegada()[3])[1]]
                xo = V.p(xf, 0)[0]
                cota_v(pg, pts, xo + (-1 if m0.fora > 0 else 1) * 7.0, xo + (-1 if m0.fora > 0 else 1) * 9.0,
                       [fmt(m.W) for m in mods], 1.8)
        # overall
        if casa.contorno:
            cx_ = sorted({round(p[0], 3) for p in casa.contorno})
            cy_ = sorted({round(p[1], 3) for p in casa.contorno})
            ytop = V.p(0, max(cy_))[1]
            cota_h(pg, [V.p(x, 0)[0] for x in cx_], ytop + 16, ytop + 18, [fmt(b - a) for a, b in zip(cx_, cx_[1:])], 2.2)
            cota_h(pg, [V.p(cx_[0], 0)[0], V.p(cx_[-1], 0)[0]], ytop + 22, ytop + 24, [fmt(cx_[-1] - cx_[0])], 2.4)
            xl = V.p(min(cx_), 0)[0]
            cota_v(pg, [V.p(0, y)[1] for y in cy_], xl - 16, xl - 18, [fmt(b - a) for a, b in zip(cy_, cy_[1:])], 2.2)
            cota_v(pg, [V.p(0, cy_[0])[1], V.p(0, cy_[-1])[1]], xl - 22, xl - 24, [fmt(cy_[-1] - cy_[0])], 2.4)
        pg.texto(V.p(x0, 0)[0], 14, "PLANTA DOS MÓDULOS (exteriores a negro, interiores a verde)", 2.6, PRETO, negrito=True)
    return e, desenho


def layout_alcados(casa, exterior):
    paredes = casa.paredes(exterior)
    ordem = {"Norte": 0, "Poente": 1, "Sul": 2, "Nascente": 3, "": 4}
    ids = sorted(paredes, key=lambda p: (ordem[paredes[p][0].orientacao()], p))
    larg = {}
    for p in ids:
        ms = paredes[p]
        s = [m.o[0] if m.eixo == "x" else m.o[1] for m in ms]
        larg[p] = (min(s), max(si + m.W for si, m in zip(s, ms)))
    Lmax = max(b - a for a, b in larg.values())
    Hmax = max(m.H for ms in paredes.values() for m in ms)
    e = 50
    for cand in (50, 60, 75, 100):
        e = cand
        if Lmax * 1000 / cand <= 330:
            break
    k = 1000 / e
    alt_linha = Hmax * k + 30
    linhas, cur, w = [], [], 0.0
    for p in ids:
        wp = (larg[p][1] - larg[p][0]) * k + 16
        if cur and w + wp > 335:
            linhas.append(cur)
            cur, w = [], 0.0
        cur.append(p)
        w += wp
    if cur:
        linhas.append(cur)
    por_folha = max(1, int(262 // alt_linha))
    folhas = [linhas[i:i + por_folha] for i in range(0, len(linhas), por_folha)]
    return paredes, larg, e, k, alt_linha, folhas


def desenhar_parede(pg, mods, s_min, s_max, x_esq, y_base, k, mirror, exterior, caixa=True):
    def px(s):
        return x_esq + ((s_max - s) if mirror else (s - s_min)) * k

    H = max(m.H for m in mods)
    for m in mods:
        s0 = m.o[0] if m.eixo == "x" else m.o[1]
        a, b = sorted((px(s0), px(s0 + m.W)))
        if caixa:  # the module's outline (not round a gable triangle); built on site: yellow (user 2026-12-14)
            if m.em_obra:
                pg.ret(a, y_base, b - a, m.H * k, esp=0.5, cor=AMARELO_DC, preench=clarear(AMARELO_DC, 0.7))
            else:
                pg.ret(a, y_base, b - a, m.H * k, esp=0.15, cor=CINZA)
            # the base piece under the bottom plate, informative only (levels; not in the cut list)
            hb = PLACA * k
            pg.ret(a, y_base - hb, b - a, hb, esp=0.12, cor=PRETO)
            pg.tracejar([(a, y_base - hb), (b, y_base - hb), (b, y_base), (a, y_base)], 0.6, 45, 0.08, PRETO)
            # the OSB boards: courses, and the vertical joints of each course
            for f in m.alcado.get("osb", []):
                if f["v1"] < m.H - 1e-3:
                    pg.linha(a, y_base + f["v1"] * k, b, y_base + f["v1"] * k, 0.12, MAGENTA, tracejado=(1.2, 0.6))
                for u in f["juntas"]:
                    xj = px(s0 + u)
                    pg.linha(xj, y_base + f["v0"] * k, xj, y_base + f["v1"] * k, 0.18, MAGENTA, tracejado=(1.2, 0.6))
        for mb in m.membros:
            cor, fill = membro_cor(mb)
            pts = [(px(s0 + u), y_base + v * k) for u, v in mb["poly"]]
            pg.poli(pts, True, esp=0.12 if fill is None else 0.18, cor=cor, preench=fill)
        for u0, u1, v0, v1 in m.entalhes:  # lamelada notch, cut on site
            pa, pb = sorted((px(s0 + u0), px(s0 + u1)))
            pg.ret(pa - 0.3, y_base + v0 * k, pb - pa + 0.6, (v1 - v0) * k, esp=0.15, cor=AZUL, tracejado=(0.6, 0.4))
        for ab in m.aberturas:
            u0, u1, v0, v1 = ab[:4]
            pa, pb = sorted((px(s0 + u0), px(s0 + u1)))
            qa, qb = y_base + v0 * k, y_base + v1 * k
            pg.ret(pa, qa, pb - pa, qb - qa, esp=0.12, cor=CINZA, tracejado=(1.0, 0.8))
            pg.linha(pa, qa, pb, qb, 0.08, CINZA_CLARO)
            pg.linha(pa, qb, pb, qa, 0.08, CINZA_CLARO)
            pg.texto((pa + pb) / 2, (qa + qb) / 2 - 0.8, f"{fmt(u1 - u0)}x{fmt(v1 - v0)}", 1.7, ESCURO_DC, alinh="c")
            if v0 > 0.05:
                pg.texto((pa + pb) / 2, qa + 0.8, f"peitoril {fmt(v0)}", 1.4, CINZA, alinh="c")
        pg.texto((a + b) / 2, y_base + m.H * k + 7.6, m.rotulo, 2.0, AZUL if exterior else VERDE, negrito=True, alinh="c")
        if caixa:  # the clear gap between every two studs (user 2026-12-14)
            vl = vaos_livres(m)
            for g0, g1 in vl:
                xa, xb = sorted((px(s0 + g0), px(s0 + g1)))
                yl = y_base - PLACA * k - 3.0
                pg.linha(xa, yl, xb, yl, 0.08, ESCURO_DC)
                for xx in (xa, xb):
                    pg.linha(xx, yl - 0.5, xx, yl + 0.5, 0.08, ESCURO_DC)
                pg.texto((xa + xb) / 2, yl + 0.5, fmt(g1 - g0), 1.0, ESCURO_DC, alinh="c")
    ordem = sorted(mods, key=lambda m: px(m.o[0] if m.eixo == "x" else m.o[1]))
    xs = []
    for m in ordem:
        s0 = m.o[0] if m.eixo == "x" else m.o[1]
        xs += sorted((px(s0), px(s0 + m.W)))
    xs0, xs = sorted(xs), []
    for v in xs0:  # module joints closer than 0,3 mm are one point
        if not xs or v - xs[-1] > 0.3:
            xs.append(v)
    cota_h(pg, xs, y_base + H * k + 1.0, y_base + H * k + 3.5, [fmt(abs(b - a) / k) for a, b in zip(xs, xs[1:])], 1.7)
    cota_v(pg, [y_base, y_base + H * k], xs[0] - 1.0, xs[0] - 3.5, [fmt(H)], 1.8)


def doc_modulos(casa, info, caminho):
    D = Documento(info, f"{info['obra']} - Módulos")
    # the lists that must be empty before the sheets are drawn (user 2026-12-14; e: overlaps, same day)
    V = verificacao_modulos(casa)
    print("Verificação dos módulos (listas que têm de estar vazias):")
    for chave, nome in (("a", "a) módulos (não amarelos) com mais de 2,55 m"), ("b", "b) juntas de OSB sem montante"),
                        ("c", "c) vãos livres fora de 0,40-0,50"), ("d", "d) peças 11x7,5 sem a face de 7,5 em alçado"),
                        ("e", "e) módulos sobrepostos em planta"),
                        ("f", "f) paredes do desenho sem módulo"), ("g", "g) módulos sem parede no desenho")):
        print(f"  {nome}: {len(V[chave])}" + "".join(f"\n    {x}" for x in V[chave][:40]))
    if V["interior"]:
        print(f"  (interiores: {len(V['interior'])} peças 7,5x11 com a face de 11 em alçado — parede de 7,5, a confirmar)")
    import json  # the lists for the web page (de_desenhos.gerar shows them as warnings)
    print("LISTAS_JSON " + json.dumps({k: v for k, v in V.items()}))  # ASCII: survives any console code page (Windows cp1252)
    amarelos = [m for m in casa.modulos if m.em_obra]
    leg_planta = [("ret", PRETO, "Módulos exteriores (Mn a azul)"), ("ret", VERDE, "Módulos interiores (Mn a verde)"),
                  ("ret", AMARELO_DC, "Construído em obra: o vão + ombreiras não cabe num módulo de 2,55 m"),
                  ("cota", VERMELHO, "Comprimento dos módulos / dimensões da fundação e módulos")]
    e, des = planta_modulos(casa)
    D.add("Módulos - Planta", e, leg_planta, des,
          [f"{sum(1 for m in casa.modulos if m.exterior)} módulos exteriores, "
           f"{sum(1 for m in casa.modulos if not m.exterior)} interiores"
           + (f" ({len(amarelos)} construídos em obra, a amarelo)." if amarelos else "."),
           "Nenhum módulo com mais de 2,55 m, exceto os construídos em obra.",
           "Gerado a partir do modelo (método DiscoverCasa)."])
    leg_alc = [("linha", PRETO, "Madeira 11x3,5 / 7,5x3,5 (montantes, vigas inferior e superior)"),
               ("ret", VERMELHO, "Madeira 11x7,5 / 7,5x11 (cantos, ombreiras, padieiras, peitoris; face de 7,5 em alçado)"),
               ("ret", hexcor("#E07B00"), "Madeira 22x7,5"), ("linha", CINZA, "Vão em bruto (L x A)"),
               ("ret", AMARELO_DC, "Construído em obra (vão + ombreiras > 2,55 m)"),
               ("trac", PRETO, "Peça de base sob a viga inferior: informativa (cotas), fora da lista de corte"),
               ("linha", MAGENTA, "Placas OSB 2500x1250 deitadas: fiadas desencontradas, cada junta sobre um montante"),
               ("cota", ESCURO_DC, "Vão livre entre montantes (0,40-0,50)"),
               ("cota", VERMELHO, "Dimensões dos módulos")]
    for exterior in (True, False):
        if not casa.paredes(exterior):
            continue  # a house without interior walls (open plan)
        paredes, larg, e, k, alt_linha, folhas = layout_alcados(casa, exterior)
        for nf, linhas in enumerate(folhas, 1):
            def des(pg, linhas=linhas, paredes=paredes, larg=larg, k=k, alt_linha=alt_linha, exterior=exterior):
                y = 287 - alt_linha + 14
                for linha in linhas:
                    x = 18.0
                    for pid in linha:
                        mods = paredes[pid]
                        s_min, s_max = larg[pid]
                        m0 = mods[0]
                        mirror = exterior and m0.fora > 0
                        desenhar_parede(pg, mods, s_min, s_max, x, y, k, mirror, exterior)
                        rot = f"Parede {pid}" + (f" - {m0.orientacao()} (vista do exterior)" if exterior else " (interior)")
                        pg.texto(x, y - 7.5, rot, 2.2, PRETO, negrito=True)
                        x += (s_max - s_min) * k + 16
                    y -= alt_linha
            tit = f"Módulos {'exteriores' if exterior else 'interiores'} - Alçados" + (f" ({nf}/{len(folhas)})" if len(folhas) > 1 else "")
            D.add(tit, e, leg_alc, des)
        if exterior and casa.empenas:  # the gable triangles of an exposed roof, on the edge beams over the walls
            e_emp = next((c for c in (50, 60, 75, 100) if max(m.W for m in casa.empenas) * 1000 / c <= 330), 100)
            k_e = 1000 / e_emp
            alt_e = max(m.H for m in casa.empenas) * k_e + 30
            filas, cur, w = [], [], 0.0
            for m in casa.empenas:
                wp = m.W * k_e + 16
                if cur and w + wp > 335:
                    filas.append(cur)
                    cur, w = [], 0.0
                cur.append(m)
                w += wp
            if cur:
                filas.append(cur)
            por_f = max(1, int(262 // alt_e))
            grupos = [filas[i:i + por_f] for i in range(0, len(filas), por_f)]
            for nf, fs in enumerate(grupos, 1):
                def des_e(pg, fs=fs):
                    y = 287 - alt_e + 14
                    for fila in fs:
                        x = 18.0
                        for m in fila:
                            s0 = m.o[0] if m.eixo == "x" else m.o[1]
                            desenhar_parede(pg, [m], s0, s0 + m.W, x, y, k_e, m.fora > 0, True, caixa=False)
                            pg.texto(x, y - 5.0, f"Empena {m.parede} - {m.orientacao()} (vista do exterior)", 2.2, PRETO, negrito=True)
                            x += m.W * k_e + 16
                        y -= alt_e
                D.add("Empenas - Alçados" + (f" ({nf}/{len(grupos)})" if len(grupos) > 1 else ""), e_emp, leg_alc, des_e,
                      ["Triângulos da empena sobre a viga de bordo (cobertura à vista): fabricados como os módulos; "
                       "a travessa superior segue a inclinação da cobertura (comprimento real na lista de corte)."])
    # tables
    linhas_q = []
    for exterior in (True, False):
        linhas_q.append("# Módulos exteriores" if exterior else "# Módulos interiores")
        ms = sorted([m for m in casa.modulos if m.exterior == exterior], key=lambda m: int("".join(c for c in m.rotulo if c.isdigit()) or 0))
        for m in ms:
            vaos = ", ".join(f"{fmt(a[1] - a[0])}x{fmt(a[3] - a[2])}" for a in m.aberturas)
            linhas_q.append([m.rotulo, m.parede, fmt(m.W, 3), fmt(m.H, 3), fmt(m.t, 2),
                             str(len(m.membros)), vaos, "construído em obra" if m.em_obra else ""])
        linhas_q.append([f"Total {len(ms)}", "", fmt(sum(m.W for m in ms), 2), "", "", str(sum(len(m.membros) for m in ms)), "", ""])
    if casa.empenas:
        linhas_q.append("# Empenas (cobertura à vista)")
        for m in casa.empenas:
            linhas_q.append([m.parede, m.orientacao(), fmt(m.W, 3), fmt(m.H, 3), fmt(m.t, 2), str(len(m.membros)), "", ""])
        linhas_q.append([f"Total {len(casa.empenas)}", "", fmt(sum(m.W for m in casa.empenas), 2), "", "",
                         str(sum(len(m.membros) for m in casa.empenas)), "", ""])
    tq = Tabela("QUADRO DE DIMENSÕES E QUANTIDADES", [("Módulo", 14, "e"), ("Parede", 13, "e"), ("Comp. (m)", 17, "d"),
                                                       ("Alt. (m)", 15, "d"), ("Esp. (m)", 15, "d"), ("Peças", 12, "d"),
                                                       ("Vãos em bruto (L x A)", 40, "e"), ("Obs.", 27, "e")], linhas_q, 1.8, 3.2)
    corte = casa.lista_corte(True)
    linhas_c = []
    for sec in sorted(corte, key=ordem_secoes):
        linhas_c.append(f"# Madeira {seccao(sec)}")
        n = tot = 0
        for cm, q in sorted(corte[sec].items(), reverse=True):
            linhas_c.append([seccao(sec), fmt(cm / 100), str(q), fmt(q * cm / 100, 2)])
            n += q
            tot += q * cm / 100
        a, b = (float(v) / 1000 for v in sec.lower().split("x"))
        linhas_c.append([f"Total {seccao(sec)}", "", str(n), f"{fmt(tot, 1)} m / {fmt(tot * a * b, 3)} m³"])
    tc = Tabela("COMPRIMENTO DAS VIGAS (lista de corte dos módulos)", [("Secção", 18, "e"), ("Comp. (m)", 18, "d"),
                                                                       ("Quant.", 14, "d"), ("Total", 32, "d")], linhas_c, 1.8, 3.2)
    # the base piece under every module: informative, its own table (total metres, the bottom plate's section)
    linhas_b = [[("Exteriores " if ext else "Interiores ") + seccao(sec), f"{fmt(L, 2)} m"] for (ext, sec), L in base_modulos(casa)]
    tb = Tabela("PEÇA DE BASE SOB A VIGA INFERIOR (informativa, fora da lista de corte)", [("Secção", 40, "e"), ("Total", 26, "d")],
                linhas_b, 1.8, 3.2)
    linhas_v = []
    for chave, nome in (("a", "a) Módulos (não amarelos) > 2,55 m"), ("b", "b) Juntas de OSB sem montante"),
                        ("c", "c) Vãos livres fora de 0,40-0,50"), ("d", "d) 11x7,5 sem a face de 7,5 em alçado"),
                        ("e", "e) Módulos sobrepostos em planta")):
        linhas_v.append([nome, "vazia" if not V[chave] else str(len(V[chave]))])
        linhas_v += [["   " + x, ""] for x in V[chave][:30]]
    if V["interior"]:
        linhas_v.append([f"Interiores: {len(V['interior'])} peças 7,5x11 com 11 em alçado (parede de 7,5) — a confirmar", ""])
    tv = Tabela("VERIFICAÇÃO ANTES DE GERAR AS FOLHAS", [("Lista", 100, "e"), ("", 14, "d")], linhas_v, 1.6, 2.9)
    blocos = [(tq, 0), (tc, 0), (tb, 0), (tv, 0)]

    def des_tabelas(pg, estado):
        x = 14.0
        for idx in range(len(blocos)):
            t, ini = blocos[idx]
            while ini < len(t.linhas) and x + t.largura() <= 352:
                ini = t.desenhar(pg, x, 282, 14, ini)
                x += t.largura() + 8
            blocos[idx] = (t, ini)
        del estado

    # how many sheets the tables need
    n_folhas = 1
    while True:
        prova = [(t, 0) for t, _ in blocos]
        ok = _simular(prova, n_folhas)
        if ok or n_folhas > 6:
            break
        n_folhas += 1
    for i in range(n_folhas):
        D.add("Módulos - Quadro de dimensões e quantidades / comprimento das vigas" + (f" ({i + 1}/{n_folhas})" if n_folhas > 1 else ""),
              None, [], lambda pg, i=i: des_tabelas(pg, i))
    return D.gravar(caminho)


def _simular(blocos, n_folhas):
    """True if the tables fit in n_folhas sheets (same flow as des_tabelas)."""
    for _ in range(n_folhas):
        x = 14.0
        for idx in range(len(blocos)):
            t, ini = blocos[idx]
            while ini < len(t.linhas) and x + t.largura() <= 352:
                y = 282 - 5.0 - t.alt - 0.6
                while ini < len(t.linhas) and y > 14:
                    y -= t.alt + (0.8 if isinstance(t.linhas[ini], str) else 0)
                    ini += 1
                x += t.largura() + 8
            blocos[idx] = (t, ini)
    return all(ini >= len(t.linhas) for t, ini in blocos)


# ============================================================================ COBERTURA
def tipos_lameladas(casa):
    lams = [e for e in casa.extra if e["colecao"] == "1.7"]
    comps = sorted({round(e["props"]["comprimento_m"], 2) for e in lams})
    letra = {c: chr(65 + i) for i, c in enumerate(comps)}
    return lams, comps, letra


def vista_planta(casa, larg_mm=290, alt_mm=225):
    xs = [p[0] for p in casa.contorno] or [v for m in casa.modulos for v in m.pegada()[:2]]
    ys = [p[1] for p in casa.contorno] or [v for m in casa.modulos for v in m.pegada()[2:]]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    e = escala_para(x1 - x0, y1 - y0, larg_mm, alt_mm)
    k = 1000 / e
    px0 = 14 + (300 - (x1 - x0) * k) / 2
    py0 = 22 + (215 - (y1 - y0) * k) / 2
    return Vista(px0, py0, e, x0, y0), e, (x0, x1, y0, y1)


def vista_caixa(casa, px, py, larg_mm, alt_mm, escalas=(20, 25, 50, 75, 100, 125, 150, 200, 250, 300, 400)):
    """Plan view of the house centred in the paper box (px, py, larg_mm, alt_mm): (Vista, escala)."""
    xs = [p[0] for p in casa.contorno] or [v for m in casa.modulos for v in m.pegada()[:2]]
    ys = [p[1] for p in casa.contorno] or [v for m in casa.modulos for v in m.pegada()[2:]]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    e = escala_para(x1 - x0, y1 - y0, larg_mm, alt_mm, escalas)
    k = 1000 / e
    return Vista(px + (larg_mm - (x1 - x0) * k) / 2, py + (alt_mm - (y1 - y0) * k) / 2, e, x0, y0), e


def faixas_corte(faixas, largura):
    """Narrow panel strips packed into whole panels (first fit decreasing): the panels to cut, each a list of strips."""
    caixas = []
    for f in sorted(faixas, reverse=True):
        for cx in caixas:
            if sum(cx) + f <= largura + 1e-6:
                cx.append(f)
                break
        else:
            caixas.append([f])
    return caixas


def fundo_planta(pg, casa, V, cor=CINZA_CLARO):
    for m in casa.modulos:
        a, b, c, d = m.pegada()
        (pa, pc), (pb, pd) = V.p(a, c), V.p(b, d)
        pg.ret(pa, pc, pb - pa, pd - pc, esp=0.12, cor=cor, preench=(0.97, 0.95, 0.92) if m.exterior else None)
    if casa.contorno:
        pg.poli([V.p(*p) for p in casa.contorno], True, esp=0.25, cor=CASTANHO)


def ret_planta(pg, V, pc, **kw):
    a, b, c, d, _z0, _z1 = caixa_planta(pc)
    (pa, pc_), (pb, pd) = V.p(a, c), V.p(b, d)
    pts = [(pa, pc_), (pb, pc_), (pb, pd), (pa, pd)]
    pg.poli(pts, True, **kw)
    return pts


def doc_cobertura(casa, info, caminho):
    D = Documento(info, f"{info['obra']} - Cobertura")
    V, e, (x0, x1, y0, y1) = vista_planta(casa)
    lams, comps, letra = tipos_lameladas(casa)
    sec_l = lams[0]["props"]["seccao"] if lams else ""
    a_l, b_l = ((float(v) for v in sec_l.lower().split("x")) if sec_l else (0, 0))
    cores = {c: CORES_TIPO[i % len(CORES_TIPO)] for i, c in enumerate(comps)}
    telh = casa.G["cobertura"].get("telhados", [])
    t_ext = max((m.t for m in casa.modulos if m.exterior), default=0.11)

    # ---------------------------------------------------------------- sheet 1: lameladas and amarração
    # the cutting plan from the bars under the plan (D2503 sheet 1): the plan in a shorter box
    L_ = casa.S["estrutura"].get("lameladas", {})
    stocks = L_.get("comprimentos_stock") or [13.5]
    barras = barras_corte([round(l["props"]["comprimento_m"], 2) for l in lams], stocks) if lams else []
    V1, e1 = (vista_caixa(casa, 14, 62, 290, 160) if barras else (V, e))

    def des1(pg):
        V = V1
        fundo_planta(pg, casa, V)
        for p in casa.extra:
            if p["colecao"] == "1.6":
                for pc in p["pecas"]:
                    ret_planta(pg, V, pc, esp=0.25, cor=MAGENTA)
        eixos = []
        for l in lams:
            c = round(l["props"]["comprimento_m"], 2)
            pts = ret_planta(pg, V, l["pecas"][0], esp=0.3, cor=cores[c], preench=None)
            pg.tracejar(pts, 0.9, 60, 0.1, cores[c])
            a, b, *_ = caixa_planta(l["pecas"][0])
            eixos.append(((a + b) / 2, a, b))
        # a lamelada split on a wall (> 13,5 m) is two pieces on one axis: one dimension each
        eixos = sorted({(round(c_, 3), round(a_, 3), round(b_, 3)) for c_, a_, b_ in eixos})
        for t in telh:  # ridge
            yc = t["y_cume"]
            pg.linha(V.p(x0, yc)[0], V.p(0, yc)[1], V.p(x1, yc)[0], V.p(0, yc)[1], 0.15, CINZA, (3, 1.5))
        if telh:
            yc = telh[0]["y_cume"]
            pg.texto(V.p(x1, 0)[0] + 3, V.p(0, yc)[1] - 0.8, "Linha de cumeeira", 2.0, CINZA)
        if eixos:
            ytop = V.p(0, y1)[1]
            xa, xb = x0 + t_ext / 2, x1 - t_ext / 2
            ax = [xa] + [c for c, _, _ in eixos] + [xb]
            cota_h(pg, [V.p(x, 0)[0] for x in ax], ytop + 2, ytop + 11, [fmt(b - a) for a, b in zip(ax, ax[1:])], 1.9)
            livres = [x0 + t_ext] + [v for _c, a, b in eixos for v in (a, b)] + [x1 - t_ext]
            vals = []
            for i in range(0, len(livres) - 1, 2):
                vals += [fmt(livres[i + 1] - livres[i]), ""]
            cota_h(pg, [V.p(x, 0)[0] for x in livres], ytop + 2, ytop + 5, vals[:len(livres) - 1], 1.7)
            cota_h(pg, [V.p(x0, 0)[0], V.p(x1, 0)[0]], ytop + 2, ytop + 18, [fmt(x1 - x0)], 2.4)
            pg.texto(V.p(x1, 0)[0] + 3, ytop + 18, "Dimensão da fundação e módulos", 1.8, VERMELHO)
            pg.texto(V.p(x1, 0)[0] + 3, ytop + 11, "Dimensões ao eixo", 1.8, VERMELHO)
            pg.texto(V.p(x1, 0)[0] + 3, ytop + 5, "Dimensões de espaçamento", 1.8, VERMELHO)
        # list
        y = 16.0
        for c in comps:
            n = sum(1 for l in lams if round(l["props"]["comprimento_m"], 2) == c)
            pg.ret(18, y - 0.4, 8, 2.4, esp=0.3, cor=cores[c])
            pg.texto(29, y, f"Lameladas {letra[c]} ({seccao(sec_l)}x{fmt(c * 100, 0)}): {n} un. x {fmt(c)} m", 2.2, cores[c], negrito=True)
            y += 4.2
        tot = sum(l["props"]["comprimento_m"] for l in lams)
        pg.texto(18, y + 0.6, f"Total: {len(lams)} lameladas, {fmt(tot, 1)} m, {fmt(tot * a_l * b_l / 1e6, 2)} m³", 2.2, PRETO)
        # cutting plan: one row per bar pattern (how many bars, the pieces cut from each, the waste)
        if barras:
            grupos_b = defaultdict(int)
            for st, pcs, _sb in barras:
                grupos_b[(st, tuple(pcs))] += 1
            kb = 120.0 / max(st for st, _p, _s in barras)
            xb, yb_ = 196.0, 50.0
            pg.texto(150, yb_ + 4.5, f"CORTE DAS LAMELADAS ({seccao(sec_l)}) A PARTIR DAS BARRAS", 2.2, PRETO, negrito=True)
            linhas_b = sorted(grupos_b.items(), key=lambda kv: (-kv[0][0], kv[0][1]))
            for (st, pcs), n in linhas_b[:6]:
                pg.texto(150, yb_ - 0.4, f"{n} x barra de {fmt(st, 1)} m", 2.0, PRETO)
                pg.ret(xb, yb_ - 0.9, st * kb, 2.6, esp=0.15, cor=CINZA)
                x_ = xb
                for c in pcs:
                    cor_ = cores.get(round(c, 2), AZUL)
                    pg.ret(x_, yb_ - 0.9, c * kb, 2.6, esp=0.25, cor=cor_, preench=clarear(cor_, 0.7))
                    pg.texto(x_ + c * kb / 2, yb_ - 0.2, f"{letra.get(round(c, 2), '')} {fmt(c)}", 1.6, cor_, alinh="c")
                    x_ += c * kb
                sob = st - sum(pcs)
                if sob > 0.01:
                    pg.tracejar([(x_, yb_ - 0.9), (xb + st * kb, yb_ - 0.9), (xb + st * kb, yb_ + 1.7), (x_, yb_ + 1.7)],
                                0.8, 45, 0.06, CINZA)
                    pg.texto(xb + st * kb + 1.5, yb_ - 0.2, f"sobra {fmt(sob)} m", 1.7, CINZA)
                yb_ -= 4.6
            if len(linhas_b) > 6:
                pg.texto(150, yb_, f"… e mais {len(linhas_b) - 6} combinações", 1.8, CINZA)
                yb_ -= 4.6
            por_st = " + ".join(f"{sum(1 for b in barras if b[0] == s_)} x {fmt(s_, 1)} m" for s_ in sorted({b[0] for b in barras}, reverse=True))
            pg.texto(150, yb_ + 0.6, f"{len(barras)} barras ({por_st}), sobra {fmt(sum(sb for _st, _p, sb in barras), 1)} m. "
                     f"Barras de {' / '.join(fmt(s_, 1) for s_ in sorted(stocks))} m (a confirmar com o fornecedor).", 1.9, ESCURO_DC)
    leg1 = [("linha", CASTANHO, "Dimensão da fundação e módulos"), ("ret", (0.85, 0.8, 0.7), "Módulos"),
            ("linha", MAGENTA, "Amarrações (11x7,5)")] + \
           [("trac", cores[c], f"Lameladas {letra[c]} ({seccao(sec_l)}x{fmt(c * 100, 0)})") for c in comps] + \
           [("linha", CINZA, "Linha de cumeeira"), ("cota", VERMELHO, "Dimensões")]
    D.add("Cobertura - Lameladas horizontais e amarração", e1, leg1, des1)

    # ---------------------------------------------------------------- sheet 2: madres, prumos, caleiras
    # madres; on a small house (no lameladas) the vigas de apoio à cobertura do the same job
    madres = [p for p in casa.extra if p["colecao"] == "1.9" and (p["props"]["tipo"].startswith("Madre")
                                                                   or p["props"]["tipo"] == "Viga de apoio à cobertura")]
    prumos = [p for p in casa.extra if p["colecao"] == "1.9" and p["props"]["tipo"] == "Prumo"]
    calcos = [p for p in casa.extra if p["colecao"] == "1.9" and p["props"]["tipo"].startswith("Calço")]

    def des2(pg):
        fundo_planta(pg, casa, V)
        for l in lams:
            ret_planta(pg, V, l["pecas"][0], esp=0.1, cor=clarear(cores[round(l["props"]["comprimento_m"], 2)], 0.5))
        for t in telh:
            if "canal" not in t or "caleira_de" in t:
                continue  # (strips side by side on one wall share the first one's gutter)
            ya, yb = t["canal"]
            xa_t, xb_t = t.get("caleira_x", (t["x0"], t["x1"]))
            (pa, qa), (pb, qb) = V.p(xa_t, ya), V.p(xb_t, yb)
            pg.ret(pa, qa, pb - pa, qb - qa, esp=0.15, cor=AZUL, preench=AZUL_CLARO)
            fd = t.get("fundo") or []
            if fd:
                zmin = min(z for _x, z in fd)
                ym = V.p(0, (ya + yb) / 2)[1]
                for (xa, za), (xb, zb) in zip(fd, fd[1:]):
                    pxa, pxb = V.p(xa, 0)[0], V.p(xb, 0)[0]
                    if abs(za - zb) > 0.002:  # arrow to the low end
                        hi, lo = (pxa, pxb) if za > zb else (pxb, pxa)
                        pg.linha(hi, ym, lo, ym, 0.25, AZUL)
                        d = 1 if lo > hi else -1
                        pg.poli([(lo, ym), (lo - d * 2.0, ym + 0.9), (lo - d * 2.0, ym - 0.9)], True, esp=0.1, cor=AZUL, preench=AZUL)
                for xp, zp in fd:
                    pg.texto(V.p(xp, 0)[0], ym + (2.2 if t["lado"] == "N" else -3.6), fmt(zp - zmin), 1.8, AZUL, alinh="c")
            for xs_ in t.get("saidas", []):
                cx, cy = V.p(xs_, (ya + yb) / 2)
                pg.poli([(cx + 1.4 * math.cos(a / 8 * math.pi), cy + 1.4 * math.sin(a / 8 * math.pi)) for a in range(16)],
                        True, esp=0.3, cor=AZUL, preench=(1, 1, 1))
        for p in calcos:
            for pc in p["pecas"]:
                pts = ret_planta(pg, V, pc, esp=0.1, cor=CINZA)
                pg.tracejar(pts, 0.6, 45, 0.06, CINZA)
        linhas_m = defaultdict(list)
        for p in madres:
            for pc in p["pecas"]:
                ret_planta(pg, V, pc, esp=0.2, cor=MAGENTA, preench=clarear(MAGENTA, 0.75))
                a, b, c, d, _z0, _z1 = caixa_planta(pc)
                linhas_m[round((c + d) / 2, 2)].append((a, b, p["props"]["seccao"], p["props"]["tipo"]))
        for p in prumos:
            for pc in p["pecas"]:
                ret_planta(pg, V, pc, esp=0.1, cor=MAGENTA, preench=MAGENTA)
        # labels per madre line: section and the prumo heights
        y_ult = -1e9
        for y in sorted(linhas_m):
            if V.p(0, y)[1] - y_ult < 3.0:  # ridge pair: one label
                continue
            y_ult = V.p(0, y)[1]
            segs = linhas_m[y]
            secs = sorted({s for *_r, s, _t in segs})
            hs = sorted({round(p["props"]["comprimento_m"], 2) for p in prumos
                         if abs((caixa_planta(p["pecas"][0])[2] + caixa_planta(p["pecas"][0])[3]) / 2 - y) < 0.08})
            tipo = segs[0][3]
            nome_ = "Cumeeira" if "cumeeira" in tipo else ("Viga de apoio" if tipo.startswith("Viga") else "Madre")
            txt = f"{nome_} {'/'.join(seccao(s) for s in secs)}"
            txt += f" - prumos {', '.join(fmt(h) for h in hs)}" if hs else " - sobre as lameladas"
            pg.texto(V.p(x1, 0)[0] + 3, V.p(0, y)[1] - 0.7, txt, 1.6, MAGENTA)
        ys_m = sorted(linhas_m)
        if ys_m:
            xl = V.p(x0, 0)[0]
            ys = [y0] + ys_m + [y1]
            cota_v(pg, [V.p(0, y)[1] for y in ys], xl - 2, xl - 8, [fmt(b - a) for a, b in zip(ys, ys[1:])], 1.7)
        # the madre pieces and their joints (D2503 sheet 2: 3,6 | 3,66 | 3,66 | 2,75), one chain per pattern
        padroes = []
        for y in sorted(linhas_m):
            pc_ = tuple(sorted((round(a, 3), round(b, 3)) for a, b, *_r in linhas_m[y]))
            if pc_ and pc_ not in padroes:
                padroes.append(pc_)
        yb0 = V.p(0, y0)[1]
        cabem = max(0, int((yb0 - 26) // 6))
        for i, pc_ in enumerate(padroes[:min(3, cabem)]):
            pts_j = sorted({v for a, b in pc_ for v in (a, b)})
            vals = [fmt(q - p_) if any(abs(a - p_) < 0.01 and abs(b - q) < 0.01 for a, b in pc_) else ""
                    for p_, q in zip(pts_j, pts_j[1:])]
            cota_h(pg, [V.p(x, 0)[0] for x in pts_j], yb0, yb0 - 5 - 6 * i, vals, 1.7)
        if padroes and cabem:
            pg.texto(V.p(x1, 0)[0] + 3, yb0 - 5.6, "Peças das madres (juntas sobre as lameladas)", 1.6, VERMELHO)
        tot = defaultdict(lambda: [0, 0.0])
        for p in madres + prumos + calcos:
            k_ = (p["props"]["tipo"], p["props"]["seccao"])
            tot[k_][0] += 1
            tot[k_][1] += p["props"]["comprimento_m"]
        y = 16.0
        for (tp, sec), (n, L) in sorted(tot.items()):
            pg.texto(18, y, f"{tp} {seccao(sec)}: {n} peças, {fmt(L, 1)} m", 2.0, MAGENTA)
            y += 3.4
    leg2 = [("ret", (0.85, 0.8, 0.7), "Módulos"), ("ret", MAGENTA, "Madres (11x7,5) e cumeeiras"),
            ("ret", MAGENTA, "Prumos verticais (altura indicada à direita)"), ("trac", CINZA, "Calços da caleira"),
            ("ret", AZUL, "Caleira oculta: pendente (seta para a saída), cotas do fundo, saídas (círculo)"),
            ("cota", VERMELHO, "Dimensões ao eixo das madres")]
    D.add("Cobertura - Madres (pendentes), prumos e caleiras", e, leg2, des2)

    # ---------------------------------------------------------------- madre positioning (D2503 sheet 3)
    grupos_m = defaultdict(list)
    for p in madres:
        grupos_m[round(p["props"]["comprimento_m"], 2)].append(p)
    ordem_m = sorted(grupos_m, key=lambda L: (-len(grupos_m[L]), -L))
    if len(ordem_m) > 1:  # one length only: sheet 2 already shows where every piece goes
        por = 4 if len(ordem_m) <= 4 else 6
        ncol = 2 if por == 4 else 3
        cw, ch = (336 - (ncol - 1) * 5) / ncol, (268 - 5) / 2
        _vp, e_p = vista_caixa(casa, 0, 0, cw - 10, ch - 30)
        folhas_m = [ordem_m[i:i + por] for i in range(0, len(ordem_m), por)]

        def des_pos(pg, grupo):
            for i, L in enumerate(grupo):
                cx0 = 12 + (i % ncol) * (cw + 5)
                cy0 = 284 - (i // ncol + 1) * ch - (i // ncol) * 5
                pg.ret(cx0, cy0, cw, ch, esp=0.12, cor=CINZA_CLARO)
                Vg, _e = vista_caixa(casa, cx0 + 5, cy0 + 26, cw - 10, ch - 30)
                fundo_planta(pg, casa, Vg)
                for l in lams:
                    ret_planta(pg, Vg, l["pecas"][0], esp=0.06, cor=CINZA_CLARO)
                ids = {id(p) for p in grupos_m[L]}
                for p in madres:
                    if id(p) not in ids:
                        for pc in p["pecas"]:
                            ret_planta(pg, Vg, pc, esp=0.08, cor=clarear(MAGENTA, 0.6))
                vaos_x, vaos_y = [], []
                for p in grupos_m[L]:
                    for pc in p["pecas"]:
                        ret_planta(pg, Vg, pc, esp=0.3, cor=MAGENTA, preench=MAGENTA)
                        a, b, c, d, *_r = caixa_planta(pc)
                        for t_ in ((a, b) if b - a >= d - c else (c, d)):  # the piece ends (joints) as ticks
                            if b - a >= d - c:
                                (xa, ya), (_xb, yb2) = Vg.p(t_, c - 0.25), Vg.p(t_, d + 0.25)
                                pg.linha(xa, ya, xa, yb2, 0.25, PRETO)
                            else:
                                (xa, ya), (xb2, _yb) = Vg.p(a - 0.25, t_), Vg.p(b + 0.25, t_)
                                pg.linha(xa, ya, xb2, ya, 0.25, PRETO)
                        lst, v = (vaos_x, (a, b)) if b - a >= d - c else (vaos_y, (c, d))
                        if not any(abs(v[0] - u0) < 0.02 and abs(v[1] - u1) < 0.02 for u0, u1 in lst):
                            lst.append(v)
                yb_, xl_ = Vg.p(0, y0)[1], Vg.p(x0, 0)[0]
                for j, (a, b) in enumerate(sorted(vaos_x)):
                    cota_h(pg, [Vg.p(a, 0)[0], Vg.p(b, 0)[0]], yb_, yb_ - 4 - 4 * (j % 3), [fmt(L)], 1.8)
                for j, (c, d) in enumerate(sorted(vaos_y)):
                    cota_v(pg, [Vg.p(0, c)[1], Vg.p(0, d)[1]], xl_, xl_ - 4 - 4 * (j % 3), [fmt(L)], 1.8)
                secs = "/".join(sorted({seccao(p["props"]["seccao"]) for p in grupos_m[L]}))
                nome_ = "VIGAS DE APOIO" if all(p["props"]["tipo"].startswith("Viga") for p in grupos_m[L]) else "MADRES"
                pg.texto(cx0 + cw / 2, cy0 + 5, f"{nome_} {secs} DE {fmt(L)} m: {len(grupos_m[L])} UN.",
                         2.4, PRETO, negrito=True, alinh="c")
        leg_p = [("ret", MAGENTA, "Madres desta medida (a colocar)"), ("linha", clarear(MAGENTA, 0.6), "Outras madres"),
                 ("linha", CINZA_CLARO, "Lameladas"), ("linha", PRETO, "Juntas (pontas das peças)"),
                 ("cota", VERMELHO, "Comprimento da peça")]
        for k_f, grupo in enumerate(folhas_m, 1):
            D.add("Cobertura - Madres (pendentes) - Posicionamento" + (f" ({k_f}/{len(folhas_m)})" if len(folhas_m) > 1 else ""),
                  e_p, leg_p, lambda pg, grupo=grupo: des_pos(pg, grupo),
                  ["Uma planta por medida de madre: onde vai cada peça (juntas sobre as lameladas)."])

    # ---------------------------------------------------------------- sheet 3: sandwich panels
    paineis = [o for o in casa.objetos if o["colecao"] == "6.2"]
    cumes = [o for o in casa.objetos if o["props"].get("camada") == "Cumeeira"]
    comp_p = sorted({round(o["props"].get("comprimento_m", 0), 2) for o in paineis})
    cor_p = {c: CORES_TIPO[i % len(CORES_TIPO)] for i, c in enumerate(comp_p)}

    def des3(pg):
        fundo_planta(pg, casa, V)
        for o in paineis:
            c = round(o["props"].get("comprimento_m", 0), 2)
            pts = ret_planta(pg, V, o["pecas"][0], esp=0.2, cor=cor_p[c], preench=clarear(cor_p[c], 0.82))
            xs_, ys_ = [p[0] for p in pts], [p[1] for p in pts]
            lg_ = o["props"].get("largura_m", pn.get("largura", 1.0))
            faixa = lg_ < pn.get("largura", 1.0) - 0.01
            if max(xs_) - min(xs_) > 3 or faixa:
                pg.texto((min(xs_) + max(xs_)) / 2, (min(ys_) + max(ys_)) / 2, f"{fmt(c)} x {fmt(lg_)}" if faixa else fmt(c),
                         1.7, cor_p[c], alinh="c", ang=90)
        for o in cumes:
            for pc in o["pecas"]:
                ret_planta(pg, V, pc, esp=0.4, cor=ESCURO_DC)
        y = 16.0
        tot_a, n_min, n_max = 0.0, 0, 0
        lu = pn.get("largura", 1.0)
        for c in comp_p:
            sel = [o for o in paineis if round(o["props"].get("comprimento_m", 0), 2) == c]
            a = sum(o["props"].get("area_m2", 0) for o in sel)
            tot_a += a
            inteiros = sum(1 for o in sel if o["props"].get("largura_m", lu) >= lu - 0.01)
            faixas = sorted((o["props"]["largura_m"] for o in sel if o["props"].get("largura_m", lu) < lu - 0.01), reverse=True)
            c_min, c_max = len(faixas_corte(faixas, lu)), len(faixas)
            n_min, n_max = n_min + inteiros + c_min, n_max + inteiros + c_max
            txt = f"Painel {fmt(c)} x {fmt(lu)} m: "
            if faixas:
                ou = (lambda u, v: f"{u}" if u == v else f"{u} ou {v}")
                txt += (f"{ou(inteiros + c_min, inteiros + c_max)} un. ({inteiros} + {ou(c_min, c_max)} para corte: "
                        f"faixas de {' / '.join(fmt(f) for f in faixas)} m)")
            else:
                txt += f"{inteiros} un."
            pg.ret(18, y - 0.4, 8, 2.4, esp=0.3, cor=cor_p[c], preench=clarear(cor_p[c], 0.82))
            pg.texto(29, y, txt + f", {fmt(a, 1)} m²", 2.2, cor_p[c], negrito=True)
            y += 4.2
        n_txt = f"{n_min}" if n_min == n_max else f"{n_min} ou {n_max}"
        l_cume = sum(o["props"].get("comprimento_m", 0) for o in cumes)
        pg.texto(18, y + 0.6, f"Total: {n_txt} painéis a encomendar, {fmt(tot_a, 1)} m²"
                 + (f"; cumeeira {fmt(l_cume, 1)} m" if l_cume > 0.01 else ""), 2.2, PRETO)
        if any("grelha_x" in t for t in telh):
            pg.texto(18, y + 4.8, "Colocação a partir de nascente (faixa de acerto a poente).", 2.0, ESCURO_DC)
    pn = casa.S["cobertura"].get("painel_oculto", {})
    leg3 = [("ret", CORES_TIPO[i % len(CORES_TIPO)], f"Painel {fmt(c)} m") for i, c in enumerate(comp_p)] + \
           [("linha", ESCURO_DC, "Cumeeira")]
    D.add(f"Cobertura - Painéis ({pn.get('nome', 'painel sandwich')})", e, leg3, des3,
          [f"Largura útil {fmt(pn.get('largura', 1.0))} m; pendente {fmt(casa.G['cobertura'].get('pendente_pct', 0), 1)} %."])

    # ---------------------------------------------------------------- sheet 4: typical sections
    cortes = []
    for c in comps:
        sel = sorted((caixa_planta(l["pecas"][0]) for l in lams if round(l["props"]["comprimento_m"], 2) == c), key=lambda b: b[0])
        bmid = sel[len(sel) // 2]
        cortes.append((c, (bmid[0] + bmid[1]) / 2))
    cortes = cortes[:2]

    def pecas_corte(xs):
        res = []
        for m in casa.modulos:
            a, b, *_ = m.pegada()
            if a - 1e-6 <= xs <= b + 1e-6:
                for pc in m.prismas():
                    res.append(("mod", pc["seccao"], pc))
        for p in casa.extra:
            if p["colecao"] in ("1.6", "1.7", "1.8", "1.9"):
                for pc in p["pecas"]:
                    res.append((p["colecao"], p["props"].get("tipo", ""), pc))
        for o in casa.objetos:
            g = o["colecao"]
            if g.split(".")[0] in ("2", "3", "5", "6"):
                for pc in o["pecas"]:
                    res.append(("c" + g, o["props"].get("camada", ""), pc))
        return res

    nv = casa.G["niveis"]
    pe = casa.cfg.get("niveis", {}).get("pe_direito")

    def des4(pg):
        alt = 128.0
        for i, (c, xs) in enumerate(cortes):
            yb = 287 - alt * (i + 1) + 30
            Vs = Vista(40, yb, 50, y0, 0.0)
            for kind, tp, pc in pecas_corte(xs):
                poly = corte_x(pc, xs)
                if not poly or len(poly) < 2:
                    continue
                pts = [Vs.p(y, z) for y, z in poly]
                if kind == "mod":
                    pg.poli(pts, True, esp=0.12, cor=CASTANHO, preench=(0.96, 0.92, 0.86))
                elif kind == "1.7":
                    pg.poli(pts, True, esp=0.25, cor=cores[c])
                    pg.tracejar(pts, 0.7, 60, 0.08, cores[c])
                elif kind in ("1.6", "1.9", "1.8"):
                    pg.poli(pts, True, esp=0.2, cor=MAGENTA)
                    pg.tracejar(pts, 0.6, 45, 0.06, MAGENTA)
                elif kind.startswith("c6.3"):
                    pg.poli(pts, True, esp=0.25, cor=AZUL if "aleira" in tp else ESCURO_DC, preench=AZUL if "aleira" in tp else ESCURO_DC)
                elif kind.startswith("c6.2"):
                    pg.poli(pts, True, esp=0.1, cor=CINZA, preench=(0.88, 0.88, 0.9))
                else:
                    pg.poli(pts, True, esp=0.06, cor=CINZA, preench=(0.95, 0.95, 0.95))
            # levels
            xr = Vs.p(y1, 0)[0] + 10
            niveis = [(0.0, "0,00")]
            if pe:
                niveis.append((pe, f"{fmt(pe)} teto"))
            for kz, lbl in (("topo_forro_piso0", "amarração"), ("teto_piso0", "lameladas"), ("topo_vigas_teto", "topo lameladas"),
                            ("platibanda", "platibanda")):
                if nv.get(kz) is not None:
                    niveis.append((nv[kz], f"{fmt(nv[kz], 3)} {lbl}"))
            y_txt = -1e9
            for z, lbl in sorted(niveis):
                yy = Vs.p(0, z)[1]
                pg.linha(xr - 3, yy, xr + 1, yy, 0.15, VERMELHO)
                pg.poli([(xr - 1, yy), (xr - 1.8, yy + 1.2), (xr - 0.2, yy + 1.2)], True, esp=0.1, cor=VERMELHO, preench=VERMELHO)
                yt = max(yy - 0.7, y_txt + 2.4)  # close levels: the labels step up
                if yt > yy - 0.7 + 0.1:
                    pg.linha(xr + 1, yy, xr + 1.8, yt + 0.6, 0.08, VERMELHO)
                pg.texto(xr + 2, yt, lbl, 1.7, VERMELHO)
                y_txt = yt
            # madre heights over the lamelada
            for p in prumos:
                a, b, cc, d, z0, z1 = caixa_planta(p["pecas"][0])
                if a - 0.01 <= xs <= b + 0.01:
                    xp, yp = Vs.p((cc + d) / 2, z1)
                    pg.texto(xp, yp + 3.5, fmt(z1 - z0), 1.6, VERMELHO, alinh="c", ang=90)
            pg.texto(40, yb - 12, f"SECÇÃO TIPO PARA AS LAMELADAS {letra[c]} DE {fmt(c)} m  (x = {fmt(xs)})", 2.4, PRETO, negrito=True)
        cl_ = casa.S["cobertura"].get("caleira_oculta", {})
        pf = cl_.get("perfil")
        if pf and len(pf) == 4:
            k10 = 100.0  # 1:10, paper mm per metre
            ox, oy = 300.0, 17.0
            h_p, fu, h_m, ab = pf
            pg.poli([(ox, oy + h_p * k10), (ox, oy), (ox + fu * k10, oy), (ox + fu * k10, oy + h_m * k10),
                     (ox + (fu + ab) * k10, oy + h_m * k10)], False, esp=0.6, cor=AZUL)
            cota_v(pg, [oy, oy + h_p * k10], ox, ox - 4, [fmt(h_p)], 1.8)
            cota_h(pg, [ox, ox + fu * k10], oy, oy - 4, [fmt(fu)], 1.8)
            cota_v(pg, [oy, oy + h_m * k10], ox + fu * k10, ox + fu * k10 + 4, [fmt(h_m)], 1.8)
            cota_h(pg, [ox + fu * k10, ox + (fu + ab) * k10], oy + h_m * k10, oy + h_m * k10 + 4, [fmt(ab)], 1.8)
            pg.texto(232, 40, "PORMENOR CALEIRA/ALGEROZ (1:10)", 2.0, PRETO, negrito=True)
            pg.texto(232, 36.5, f"{cl_.get('material', 'Chapa')}, desenvolvimento {fmt(sum(pf))} m", 1.7, ESCURO_DC)
            pg.texto(232, 33.6, "lado da platibanda, fundo, lado da madre, aba", 1.6, CINZA)
    leg4 = [("ret", CASTANHO, "Módulos"), ("trac", MAGENTA, "Amarrações, madres, prumos e calços (11x7,5)")] + \
           [("trac", cores[c], f"Lameladas {letra[c]}") for c, _ in cortes] + \
           [("ret", CINZA, "Painel sandwich / camadas"), ("ret", AZUL, "Caleira oculta"), ("ret", ESCURO_DC, "Chapéu"),
            ("linha", VERMELHO, "Cotas de nível (m)")]
    D.add("Cobertura - Secções tipo pelas lameladas", 50, leg4, des4,
          ["Alturas dos prumos (vermelho, vertical) acima das lameladas."])
    return D.gravar(caminho)


# ============================================================================ COBERTURA À VISTA
LINHAS_AV = {"cumeeira": (ESCURO_DC, 0.6, None, "Cumeeira"), "rincao": (VERMELHO, 0.45, None, "Rincão"),
             "laro": (AZUL, 0.45, None, "Laró"), "beirado": (CASTANHO, 0.3, None, "Beirado (caleira exterior)"),
             "empena": (CINZA, 0.3, (2.0, 1.0), "Empena (remate lateral)"),
             "encosto": (MAGENTA, 0.45, (1.2, 0.8), "Encosto (empena sobre a cobertura mais baixa)")}
NOME_VERTENTE = {"N": "norte", "S": "sul", "E": "nascente", "O": "poente"}


def vista_avista(casa, pts, larg_mm=290, alt_mm=200):
    """Plan view of an exposed roof (the slopes with their overhangs and the structure) in the drawing area, with
    room for the dimension chains round it and the lists under it."""
    pts = list(pts) + list(casa.contorno)
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    e = escala_para(x1 - x0, y1 - y0, larg_mm, alt_mm)
    k = 1000 / e
    return Vista(34 + (296 - (x1 - x0) * k) / 2, 50 + (205 - (y1 - y0) * k) / 2, e, x0, y0), e, (x0, x1, y0, y1)


def _centro(pts):
    """Area centroid of a plan polygon."""
    pts = [tuple(p) for p in pts]
    a = cx = cy = 0.0
    for (xa, ya), (xb, yb) in zip(pts, pts[1:] + pts[:1]):
        c = xa * yb - xb * ya
        a += c
        cx += (xa + xb) * c
        cy += (ya + yb) * c
    if abs(a) < 1e-9:
        return sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    return cx / (3 * a), cy / (3 * a)


def _corda(pts, u, a_val):
    """The parts inside the plan polygon pts of the line {-u_y x + u_x y = a_val} (u: its unit direction)."""
    ux, uy = u
    ts = []
    pts = [tuple(p) for p in pts]
    for (xa, ya), (xb, yb) in zip(pts, pts[1:] + pts[:1]):
        da, db = -uy * xa + ux * ya - a_val, -uy * xb + ux * yb - a_val
        if (da < 0) != (db < 0) and abs(da - db) > 1e-12:
            k = da / (da - db)
            ts.append(ux * (xa + k * (xb - xa)) + uy * (ya + k * (yb - ya)))
    ts.sort()
    bx, by = -uy * a_val, ux * a_val
    return [((bx + ux * ta, by + uy * ta), (bx + ux * tb, by + uy * tb)) for ta, tb in zip(ts[::2], ts[1::2])]


def _unir_linhas(linhas):
    """The roof's lines joined where a run is split between face pieces: [(tipo, p0, p1)] (3D points)."""
    res = [[ln["tipo"], list(ln["p0"]), list(ln["p1"])] for ln in linhas]

    def juntar():
        for i, r in enumerate(res):
            a, b = r[1], r[2]
            L = math.dist(a[:2], b[:2])
            if L < 1e-6:
                continue
            for j in range(i + 1, len(res)):
                q = res[j]
                if q[0] != r[0] or max(abs((p[0] - a[0]) * (b[1] - a[1]) - (p[1] - a[1]) * (b[0] - a[0])) / L
                                       for p in q[1:]) > 1e-3:
                    continue  # another kind, or not on the same line
                for fim_r, fim_q, novo in ((b, q[1], (a, q[2])), (b, q[2], (a, q[1])), (a, q[2], (q[1], b)), (a, q[1], (q[2], b))):
                    if math.dist(fim_r[:2], fim_q[:2]) < 2e-3:  # end to end: one longer run
                        r[1], r[2] = novo
                        del res[j]
                        return True
        return False

    while juntar():
        pass
    return [tuple(r) for r in res]


def _seta(pg, V, c, u, comp=0.9, cor=ESCURO_DC, txt=""):
    """A slope arrow at the plan point c pointing down the slope (u: the uphill unit vector)."""
    (xa, ya), (xb, yb) = V.p(c[0] + u[0] * comp / 2, c[1] + u[1] * comp / 2), V.p(c[0] - u[0] * comp / 2, c[1] - u[1] * comp / 2)
    pg.linha(xa, ya, xb, yb, 0.25, cor)
    L = math.hypot(xb - xa, yb - ya) or 1.0
    dx, dy = (xb - xa) / L, (yb - ya) / L
    pg.poli([(xb, yb), (xb - dx * 2.0 - dy * 0.9, yb - dy * 2.0 + dx * 0.9), (xb - dx * 2.0 + dy * 0.9, yb - dy * 2.0 - dx * 0.9)],
            True, esp=0.1, cor=cor, preench=cor)
    if txt:
        pg.texto((xa + xb) / 2 + dy * 2.2, (ya + yb) / 2 - dx * 2.2 - 0.7, txt, 1.8, cor, alinh="c")


def _rotulo(pg, x, y, txt, tam, cor, ang=0.0):
    """Text on a white box (over the drawing), centred on (x, y)."""
    w = largura(txt, tam)
    if abs(ang) < 1:
        pg.ret(x - w / 2 - 0.6, y - 0.6 * tam, w + 1.2, 1.25 * tam, esp=0.05, cor=(1, 1, 1), preench=(1, 1, 1))
    pg.texto(x, y - 0.35 * tam, txt, tam, cor, alinh="c", ang=ang)


def lista_rodape(pg, itens, n_lin=5, col=84.0):
    """Lines (text, colour[, bold]) in up to four columns in the band under the drawing."""
    for i, it in enumerate(itens[:4 * n_lin]):
        c, l = divmod(i, n_lin)
        pg.texto(16 + c * col, 33 - l * 4.4, it[0], 1.9, it[1], negrito=len(it) > 2 and it[2])


def doc_cobertura_avista(casa, info, caminho):
    """The exposed sandwich-panel roof (casa_planta "a_vista": 2 águas the rule, 4 águas an option, várias águas on
    L / T / U — user 2026-10-21) in five sheets: the slopes and their lines, the ceiling beams / glulams / headers,
    the purlins / hips / valleys / prumos, the panels and flashings, sections across the ridges."""
    C = casa.G["cobertura"]
    D = Documento(info, f"{info['obra']} - Cobertura")
    faces = C["faces"]
    linhas = _unir_linhas(C["linhas"])
    # one slope = one plane (two rectangles on one plane are one slope, named after the first: R1 N …), as the
    # purlins and the panels of the model (telhado_estrutura, camadas)
    por_plano = defaultdict(list)
    for f in faces:
        por_plano[tuple(round(v, 6) for v in f["plano"])].append(f)
    aguas = {(min(f["ret"] for f in fs), fs[0]["nome"]): fs for fs in por_plano.values()}

    def faces_agua(k_r, nome_a):
        return next((fs for fs in por_plano.values() if any(f["ret"] == k_r and f["nome"] == nome_a for f in fs)), [])
    V, e, (x0, x1, y0, y1) = vista_avista(casa, [tuple(p) for f in faces for p in f["pts"]])
    pct = C.get("pendente_pct", 0.0)
    graus = math.degrees(math.atan(pct / 100))
    vertentes = sorted({f["nome"] for f in faces})
    cor_v = {n: clarear(CORES_TIPO[i % len(CORES_TIPO)], 0.84) for i, n in enumerate(vertentes)}
    cxs, cys = [p[0] for p in casa.contorno], [p[1] for p in casa.contorno]
    sx0, sx1, sy0, sy1 = min(cxs), max(cxs), min(cys), max(cys)
    nota_inc = f"Inclinação {fmt(pct, 1)} % ({fmt(graus, 1)}°), painel sandwich (mínimo 15 % à vista)."

    def modulos_traco(pg, cor=CINZA_CLARO, preench=None):
        for m in casa.modulos:
            a, b, c, d = m.pegada()
            (pa, pc), (pb, pd) = V.p(a, c), V.p(b, d)
            pg.ret(pa, pc, pb - pa, pd - pc, esp=0.1, cor=cor, preench=preench if m.exterior else None)
        if casa.contorno:
            pg.poli([V.p(*p) for p in casa.contorno], True, esp=0.25, cor=CASTANHO, tracejado=(1.5, 0.8))

    def cotas_gerais(pg):
        """The roof (with its overhangs) and the structure, bottom and left."""
        yb, xl = V.p(0, y0)[1], V.p(x0, 0)[0]
        xs = sorted({round(v, 4) for v in (x0, sx0, sx1, x1)})
        cota_h(pg, [V.p(x, 0)[0] for x in xs], yb - 1.5, yb - 6, [fmt(b - a) for a, b in zip(xs, xs[1:])], 1.8)
        cota_h(pg, [V.p(x0, 0)[0], V.p(x1, 0)[0]], yb - 1.5, yb - 12, [fmt(x1 - x0)], 2.2)
        ys = sorted({round(v, 4) for v in (y0, sy0, sy1, y1)})
        cota_v(pg, [V.p(0, y)[1] for y in ys], xl - 1.5, xl - 6, [fmt(b - a) for a, b in zip(ys, ys[1:])], 1.8)
        cota_v(pg, [V.p(0, y0)[1], V.p(0, y1)[1]], xl - 1.5, xl - 12, [fmt(y1 - y0)], 2.2)

    # ---------------------------------------------------------------- sheet 1: slopes and lines
    def des1(pg):
        for f in faces:
            pg.poli([V.p(*p) for p in f["pts"]], True, esp=0.05, cor=cor_v[f["nome"]], preench=cor_v[f["nome"]])
        modulos_traco(pg)
        tot = defaultdict(float)
        for tipo, p0, p1 in linhas:
            cor, esp, tr, _n = LINHAS_AV[tipo]
            (xa, ya), (xb, yb) = V.p(p0[0], p0[1]), V.p(p1[0], p1[1])
            pg.linha(xa, ya, xb, yb, esp, cor, tr)
            L = math.hypot(math.dist(p0[:2], p1[:2]), p1[2] - p0[2])
            tot[tipo] += L
            if tipo in ("cumeeira", "rincao", "laro", "encosto") and L > 0.8:
                ang = math.degrees(math.atan2(yb - ya, xb - xa))
                ang = ang - 180 if ang > 90 else (ang + 180 if ang < -90 else ang)
                txt = fmt(L)
                if tipo == "cumeeira":
                    txt = f"Cumeeira {fmt(L)} (+{fmt(p0[2], 2)})"
                nx_, ny_ = -math.sin(math.radians(ang)), math.cos(math.radians(ang))
                pg.texto((xa + xb) / 2 + nx_ * 1.6, (ya + yb) / 2 + ny_ * 1.6 - 0.3, txt, 1.7, cor, alinh="c", ang=ang)
        for f in faces:
            if f.get("area_planta", 0) < 2.0:
                continue
            _seta(pg, V, _centro(f["pts"]), f["subida"], 1.2, ESCURO_DC, f"{fmt(pct, 0)} %")
        cotas_gerais(pg)
        itens = [(nota_inc, PRETO, True),
                 (f"Beirado {fmt(C.get('beirado', 0.25))} m; empena {fmt(C.get('empena', 0.12))} m (além da face da estrutura)", ESCURO_DC),
                 (f"Cota do beirado (topo das madres na linha da parede) +{fmt(C.get('z_beirado', 0), 3)}", ESCURO_DC),
                 (f"Cota da cumeeira +{fmt(C.get('cumeeira_z', 0), 3)}", ESCURO_DC)]
        n_lin = {t: sum(1 for l in linhas if l[0] == t) for t in tot}
        for t in ("cumeeira", "rincao", "laro", "encosto", "beirado", "empena"):
            if tot.get(t):
                itens.append((f"{LINHAS_AV[t][3].split(' (')[0]}: {n_lin[t]} troço{'s' if n_lin[t] > 1 else ''}, "
                              f"{fmt(tot[t], 1)} m (comprimento real)", LINHAS_AV[t][0]))
        area_p = sum(f.get("area_planta", 0) for f in faces)
        itens.append((f"Área da cobertura: {fmt(area_p, 1)} m² em planta, {fmt(area_p / math.cos(math.radians(graus)), 1)} m² inclinada",
                      PRETO))
        lista_rodape(pg, itens)
    leg1 = [("ret", CORES_TIPO[i % len(CORES_TIPO)], f"Vertente {NOME_VERTENTE.get(n, n)} (desce para {NOME_VERTENTE.get(n, n)})")
            for i, n in enumerate(vertentes)] + \
           [("linha", LINHAS_AV[t][0], LINHAS_AV[t][3]) for t in ("cumeeira", "rincao", "laro", "encosto", "beirado", "empena")
            if any(l[0] == t for l in linhas)] + \
           [("linha", CASTANHO, "Face exterior da estrutura (módulos)"), ("linha", ESCURO_DC, "Seta: desce a vertente"),
            ("cota", VERMELHO, "Dimensões (m)")]
    D.add("Cobertura - Águas, cumeeiras, rincões e larós", e, leg1, des1,
          ["Comprimentos de rincões e larós em verdadeira grandeza (inclinados); cotas a partir do 0,00 (pavimento acabado)."])

    # ---------------------------------------------------------------- sheet 2: ceiling beams, glulams, headers
    p17 = [p for p in casa.extra if p["colecao"] == "1.7"]
    p16 = [p for p in casa.extra if p["colecao"] == "1.6"]
    correntes = [p for p in p17 if p["props"]["tipo"] in ("Viga de apoio ao teto", "Lamelada")]
    comps = sorted({round(p["props"]["comprimento_m"], 2) for p in correntes})
    letra = {c: chr(65 + i) if i < 26 else f"A{i - 25}" for i, c in enumerate(comps)}
    cor_c = {c: CORES_TIPO[i % len(CORES_TIPO)] for i, c in enumerate(comps)}

    def des2(pg):
        for _t, p0, p1 in linhas:  # the roof's outline and lines, faint
            pg.linha(*V.p(p0[0], p0[1]), *V.p(p1[0], p1[1]), 0.12, CINZA_CLARO)
        modulos_traco(pg, CINZA_CLARO, (0.97, 0.95, 0.92))
        for p in p16:
            for pc in p["pecas"]:
                ret_planta(pg, V, pc, esp=0.2, cor=MAGENTA)
        zonas = defaultdict(list)
        for p in p17:
            tp = p["props"]["tipo"]
            for pc in p["pecas"]:
                if tp in ("Viga de apoio ao teto", "Lamelada"):
                    c = round(p["props"]["comprimento_m"], 2)
                    pts = ret_planta(pg, V, pc, esp=0.25, cor=cor_c[c], preench=clarear(cor_c[c], 0.7))
                    if tp == "Lamelada":
                        pg.tracejar(pts, 0.9, 60, 0.1, cor_c[c])
                    a, b, cc, d, *_ = caixa_planta(pc)
                    vert = (d - cc) > (b - a)
                    pg.texto(*V.p((a + b) / 2, (cc + d) / 2), letra[c], 1.5, cor_c[c], alinh="c", ang=90 if vert else 0)
                    zonas[p["nome"].split()[-1].split(".")[0]].append((p, (a, b, cc, d)))
                elif tp.startswith("Viga de bordadura"):
                    pts = ret_planta(pg, V, pc, esp=0.35, cor=hexcor("#E07B00"), preench=clarear(hexcor("#E07B00"), 0.6))
                    pg.tracejar(pts, 0.7, 60, 0.1, hexcor("#E07B00"))
                else:  # edge beams on the walls
                    ret_planta(pg, V, pc, esp=0.2, cor=CASTANHO, preench=clarear(CASTANHO, 0.6))
        for z, sel in sorted(zonas.items()):
            vert = (sel[0][1][3] - sel[0][1][2]) > (sel[0][1][1] - sel[0][1][0])
            pos = sorted(((a + b) / 2 if vert else (c + d) / 2) for _p, (a, b, c, d) in sel)
            passo = max((q - p for p, q in zip(pos, pos[1:])), default=0.0)
            xs_ = [v for _p, bb in sel for v in bb[:2]]
            ys_ = [v for _p, bb in sel for v in bb[2:]]
            sec = sel[0][0]["props"]["seccao"]
            vao = sel[0][0]["props"].get("vao_m", 0.0)
            _rotulo(pg, *V.p((min(xs_) + max(xs_)) / 2, (min(ys_) + max(ys_)) / 2),
                    f"{z}: {len(sel)} x {seccao(sec)} a {fmt(passo)} (vão {fmt(vao)})", 1.8, PRETO)
        cotas_gerais(pg)
        itens = []
        for c in comps:
            sel = [p for p in correntes if round(p["props"]["comprimento_m"], 2) == c]
            itens.append((f"{letra[c]}: {len(sel)} x {sel[0]['props']['tipo'].lower()} {seccao(sel[0]['props']['seccao'])} x {fmt(c)} m",
                          cor_c[c], True))
        outros = defaultdict(lambda: [0, 0.0])
        for p in p17 + p16:
            tp = p["props"]["tipo"]
            if tp in ("Viga de apoio ao teto", "Lamelada"):
                continue
            k_ = (tp.split(" (")[0], p["props"]["seccao"])
            outros[k_][0] += 1
            outros[k_][1] += p["props"]["comprimento_m"]
        for (tp, sec), (n, L) in sorted(outros.items()):
            itens.append((f"{tp} {seccao(sec)}: {n} peça{'s' if n != 1 else ''}, {fmt(L, 1)} m", ESCURO_DC))
        lista_rodape(pg, itens)
    leg2 = [("ret", cor_c[c], f"{letra[c]}: vigas de {fmt(c)} m") for c in comps[:8]] + \
           [("trac", hexcor("#E07B00"), "Viga de bordadura (lamelada): apoio das vigas onde a ala abre / sob a empena"),
            ("ret", CASTANHO, "Viga de bordo sobre a parede (empena / testeira)"), ("linha", MAGENTA, "Afinação e amarração"),
            ("ret", (0.85, 0.8, 0.7), "Módulos"), ("cota", VERMELHO, "Dimensões (m)")]
    D.add("Cobertura - Vigas de apoio ao teto, lameladas e vigas de bordo", e, leg2, des2,
          ["Z1, Z2, ...: zonas da cobertura (corpo principal e alas); vigas a descer a vertente, apoiadas nas paredes.",
           "22x7,5 até 8 m de vão livre; acima, lameladas (método DiscoverCasa §6)."])

    # ---------------------------------------------------------------- sheet 3: purlins, hips, valleys, prumos
    p19 = [p for p in casa.extra if p["colecao"] == "1.9"]
    madres = [p for p in p19 if p["props"]["tipo"] == "Viga de apoio à cobertura"]
    vincos = [p for p in p19 if p["props"]["tipo"].startswith(("Rincão", "Laró"))]
    prumos = [p for p in p19 if p["props"]["tipo"] == "Prumo"]
    calcos = [p for p in p19 if p["props"]["tipo"] == "Calço"]
    subida = {(f["ret"], f["nome"]): f["subida"] for f in faces}

    def des3(pg):
        for f in faces:
            pg.poli([V.p(*p) for p in f["pts"]], True, esp=0.05, cor=clarear(cor_v[f["nome"]], 0.5),
                    preench=clarear(cor_v[f["nome"]], 0.5))
        modulos_traco(pg)
        for p in p17:
            for pc in p["pecas"]:
                ret_planta(pg, V, pc, esp=0.08, cor=CINZA)
        por_agua = defaultdict(set)
        for p in madres:
            for pc in p["pecas"]:
                pg.poli([V.p(*q) for q in contorno_planta(pc)], True, esp=0.15, cor=MAGENTA, preench=clarear(MAGENTA, 0.6))
            nm = p["nome"].split()
            agua, linha_ = nm[-2], nm[-1].split(".")[0]
            por_agua[agua].add(linha_)
        for p in vincos:
            cor = VERMELHO if p["props"]["tipo"].startswith("Rincão") else AZUL
            for pc in p["pecas"]:
                pg.poli([V.p(*q) for q in contorno_planta(pc)], True, esp=0.25, cor=cor, preench=clarear(cor, 0.5))
        for p in prumos:
            for pc in p["pecas"]:
                ret_planta(pg, V, pc, esp=0.1, cor=ESCURO_DC, preench=ESCURO_DC)
        for p in calcos:
            for pc in p["pecas"]:
                ret_planta(pg, V, pc, esp=0.1, cor=CINZA, preench=CINZA)
        # one label per slope: its purlin lines and their spacing up the slope
        for agua, lns in sorted(por_agua.items()):
            k_r, nome_a = int(agua[1:-1]) - 1, agua[-1]
            fs = faces_agua(k_r, nome_a)
            if not fs:
                continue
            u = subida[(k_r, nome_a)]
            ds = sorted({round(sum(u[0] * q[0] + u[1] * q[1] for q in contorno_planta(pc)) / len(contorno_planta(pc)), 2)
                         for p in madres if p["nome"].split()[-2] == agua for pc in p["pecas"]})
            passo = max((b - a for a, b in zip(ds, ds[1:]) if b - a > 0.05), default=0.0)
            maior = max(fs, key=lambda f: f.get("area_planta", 0))
            cx, cy = _centro(maior["pts"])
            _rotulo(pg, *V.p(cx, cy), f"{agua}: {len(lns)} madres{f' a {fmt(passo)}' if passo else ''}", 1.7, PRETO)
        cotas_gerais(pg)
        tot = defaultdict(lambda: [0, 0.0])
        for p in madres + vincos + prumos + calcos:
            k_ = (p["props"]["tipo"].split(" (")[0], p["props"]["seccao"])
            tot[k_][0] += 1
            tot[k_][1] += p["props"]["comprimento_m"]
        itens = [(f"{tp} {seccao(sec)}: {n} peça{'s' if n != 1 else ''}, {fmt(L, 1)} m", MAGENTA if tp.startswith("Viga") else ESCURO_DC)
                 for (tp, sec), (n, L) in sorted(tot.items())]
        if prumos:
            hs = [p["props"]["comprimento_m"] for p in prumos]
            itens.append((f"Prumos de {fmt(min(hs))} a {fmt(max(hs))} m (sobre as vigas de apoio ao teto)", ESCURO_DC))
        peca_max = max((p["props"]["comprimento_m"] for p in madres), default=0)
        itens.append((f"Madres em peças até {fmt(peca_max)} m, emendadas sobre as vigas", ESCURO_DC))
        lista_rodape(pg, itens)
    leg3 = [("ret", MAGENTA, "Vigas de apoio à cobertura (madres 11x7,5 deitadas, na inclinação)"),
            ("ret", VERMELHO, "Rincão (11x7,5 ao alto)"), ("ret", AZUL, "Laró (11x7,5 ao alto)"),
            ("ret", ESCURO_DC, "Prumos"), ("ret", CINZA, "Calços (apoio < 3 cm)"),
            ("linha", CINZA, "Vigas de apoio ao teto (folha 2)"), ("linha", CASTANHO, "Face exterior da estrutura"),
            ("cota", VERMELHO, "Dimensões (m)")]
    D.add("Cobertura - Vigas de apoio à cobertura, rincões, larós e prumos", e, leg3, des3,
          ["R1 N = retângulo 1 da cobertura, vertente que desce para norte (folha 1).", nota_inc])

    # ---------------------------------------------------------------- sheet 4: panels and flashings
    paineis = [o for o in casa.objetos if o["colecao"] == "6.2"]
    remates = [o for o in casa.objetos if o["colecao"] == "6.3"]
    pn = casa.S["cobertura"].get("painel", {})
    lg = pn.get("largura", 1.0)

    def des4(pg):
        for f in faces:
            pg.poli([V.p(*p) for p in f["pts"]], True, esp=0.05, cor=cor_v[f["nome"]], preench=cor_v[f["nome"]])
        modulos_traco(pg, CINZA_CLARO)
        for (k_r, nome_a), fs in sorted(aguas.items()):
            ex, ey = fs[0]["subida"]
            acr = [(-ey * x + ex * y) for f in fs for x, y in f["pts"]]
            a0, a1 = min(acr), max(acr)
            n_p = max(1, math.ceil((a1 - a0) / lg - 1e-6))
            for i in range(1, n_p):
                for f in fs:
                    for q0, q1 in _corda(f["pts"], (ex, ey), a0 + i * lg):
                        (xa, ya), (xb, yb) = V.p(*q0), V.p(*q1)
                        pg.linha(xa, ya, xb, yb, 0.1, ESCURO_DC)
        for tipo, p0, p1 in linhas:
            cor, esp, tr, _n = LINHAS_AV[tipo]
            if tipo == "beirado":
                cor, esp = AZUL, 0.6
            (xa, ya), (xb, yb) = V.p(p0[0], p0[1]), V.p(p1[0], p1[1])
            pg.linha(xa, ya, xb, yb, esp, cor, tr)
        for o in remates:
            if o["props"].get("camada") != "Tubo de queda":
                continue
            a, b, c, d, *_ = caixa_planta(o["pecas"][0])
            cx, cy = V.p((a + b) / 2, (c + d) / 2)
            pg.poli([(cx + 1.3 * math.cos(t / 8 * math.pi), cy + 1.3 * math.sin(t / 8 * math.pi)) for t in range(16)],
                    True, esp=0.3, cor=AZUL, preench=(1, 1, 1))
        for o in paineis:
            nome_a = o["props"].get("vertente")
            k_r = int(o["nome"].split()[-1][1:-1]) - 1
            fs = aguas.get((k_r, nome_a)) or []
            if not fs:
                continue
            maior = max(fs, key=lambda f: f.get("area_planta", 0))
            _rotulo(pg, *V.p(*_centro(maior["pts"])), f"R{k_r + 1}{nome_a}: {o['props'].get('pecas')} x {fmt(o['props'].get('comprimento_m', 0))}",
                    1.8, PRETO)
        cotas_gerais(pg)
        itens = []
        tot_a, tot_n = 0.0, 0
        for o in paineis:
            itens.append((f"{o['nome'].split()[-1]}: {o['props'].get('pecas')} painéis x {fmt(o['props'].get('comprimento_m', 0))} m "
                          f"({fmt(o['props'].get('area_m2', 0), 1)} m²)", ESCURO_DC))
            tot_a += o["props"].get("area_m2", 0)
            tot_n += o["props"].get("pecas", 0)
        itens.insert(0, (f"Painéis: {tot_n} un., {fmt(tot_a, 1)} m² (largura útil {fmt(lg)} m)", PRETO, True))
        rem = defaultdict(lambda: [0, 0.0])
        for o in remates:
            rem[o["props"].get("camada", "")][0] += 1
            rem[o["props"].get("camada", "")][1] += o["props"].get("comprimento_m", 0)
        for nm, (n, L) in sorted(rem.items()):
            itens.append((f"{nm}: {fmt(L, 1)} m" if nm != "Tubo de queda" else f"Tubos de queda: {n} un., {fmt(L, 1)} m", AZUL
                          if "aleira" in nm or "Tubo" in nm else ESCURO_DC))
        lista_rodape(pg, itens)
    leg4 = [("ret", CORES_TIPO[i % len(CORES_TIPO)], f"Vertente {NOME_VERTENTE.get(n, n)}") for i, n in enumerate(vertentes)] + \
           [("linha", ESCURO_DC, f"Juntas dos painéis (largura útil {fmt(lg)} m, a descer a vertente)"),
            ("linha", AZUL, "Caleira exterior (beirado) e caleira de laró"), ("linha", ESCURO_DC, "Cumeeira / remate de rincão"),
            ("linha", CINZA, "Remate lateral (empena)"), ("linha", MAGENTA, "Remate de encosto"),
            ("texto", AZUL, "Círculo: tubo de queda (2 por caleira, a 0,30 das pontas)")]
    D.add(f"Cobertura - Painéis ({pn.get('nome', 'painel sandwich')}) e remates", e, leg4, des4,
          ["R1 N: 12 x 5,40 = número de painéis x comprimento do maior; os painéis cortam-se em obra nos rincões e larós.",
           nota_inc])

    # ---------------------------------------------------------------- sheet 5: sections across the ridges
    cortes = []
    for k_r, r in enumerate(C["retangulos"][:2]):
        eixo_c = "x" if r["eixo"] == "x" else "y"  # the ridge along x: the section is a plane x = const
        px0, px1, py0, py1 = r["proprio"]
        meio = (px0 + px1) / 2 if eixo_c == "x" else (py0 + py1) / 2
        z_ = f"Z{k_r + 1}."
        cand = []
        for p in p17:
            if p["props"]["tipo"] in ("Viga de apoio ao teto", "Lamelada") and f" {z_}" in f" {p['nome'].split()[-1]}":
                a, b, c, d, *_ = caixa_planta(p["pecas"][0])
                cand.append((abs(((a + b) / 2 if eixo_c == "x" else (c + d) / 2) - meio), (a + b) / 2 if eixo_c == "x" else (c + d) / 2,
                             p["nome"]))
        if cand:
            _d, s, nome_v = min(cand)
            cortes.append((k_r, eixo_c, s, nome_v))
    nv = casa.G["niveis"]
    pe = casa.cfg.get("niveis", {}).get("pe_direito")
    janelas = []  # each section's window across (w0, w1) and one scale for all
    for k_r, eixo_c, s, nome_v in cortes:
        r = C["retangulos"][k_r]
        w0, w1 = (r["y0"], r["y1"]) if eixo_c == "x" else (r["x0"], r["x1"])
        janelas.append((w0 - C.get("beirado", 0.25) - 0.4, w1 + C.get("beirado", 0.25) + 0.4))
    es = max((escala_para(w1 - w0, 5.0, 280, 110, (50, 75, 100)) for w0, w1 in janelas), default=50)

    def recortar(poly, lo, hi):
        """A section polygon (across, z) clipped to lo <= across <= hi."""
        for lim, sg in ((lo, 1), (hi, -1)):
            out_ = []
            for i, p in enumerate(poly):
                q = poly[(i + 1) % len(poly)]
                dp, dq = sg * (p[0] - lim), sg * (q[0] - lim)
                if dp >= 0:
                    out_.append(p)
                if (dp >= 0) != (dq >= 0):
                    k = dp / (dp - dq)
                    out_.append((p[0] + k * (q[0] - p[0]), p[1] + k * (q[1] - p[1])))
            poly = out_
            if len(poly) < 2:
                return []
        return poly

    def pecas_corte(s, eixo_c):
        res = []
        for m in casa.modulos:
            a, b, c, d = m.pegada()
            lo, hi = (a, b) if eixo_c == "x" else (c, d)
            if lo - 1e-6 <= s <= hi + 1e-6:
                for pc in m.prismas():
                    res.append(("mod", pc["seccao"], pc))
        for p in casa.extra:
            if p["colecao"] in ("1.6", "1.7", "1.8", "1.9"):
                for pc in p["pecas"]:
                    res.append((p["colecao"], p["props"].get("tipo", ""), pc))
        for o in casa.objetos:
            g = o["colecao"]
            if g.split(".")[0] in ("2", "3", "4", "5", "6"):
                for pc in o["pecas"]:
                    res.append(("c" + g, o["props"].get("camada", ""), pc))
        return res

    def des5(pg):
        alt = 128.0
        for i, (k_r, eixo_c, s, nome_v) in enumerate(cortes):
            w0, w1 = janelas[i]
            yb = 287 - alt * (i + 1) + 30
            Vs = Vista(40 + (290 - (w1 - w0) * 1000 / es) / 2, yb, es, w0, 0.0)
            for kind, tp, pc in pecas_corte(s, eixo_c):
                poly = corte(pc, s, eixo_c)
                if not poly or len(poly) < 2:
                    continue
                poly = recortar(poly, w0, w1) if len(poly) > 2 else poly
                if len(poly) < 2 or any(q[0] < w0 - 1e-6 or q[0] > w1 + 1e-6 for q in poly):
                    continue
                pts = [Vs.p(a, z) for a, z in poly]
                if kind == "mod":
                    pg.poli(pts, True, esp=0.12, cor=CASTANHO, preench=(0.96, 0.92, 0.86))
                elif kind == "1.7":
                    cor = hexcor("#E07B00") if tp.startswith("Viga de bordadura") else AZUL
                    pg.poli(pts, True, esp=0.25, cor=cor, preench=clarear(cor, 0.75))
                elif kind in ("1.6", "1.9", "1.8"):
                    pg.poli(pts, True, esp=0.2, cor=MAGENTA)
                    pg.tracejar(pts, 0.6, 45, 0.06, MAGENTA)
                elif kind.startswith("c6.3"):
                    pg.poli(pts, True, esp=0.25, cor=AZUL if "aleira" in tp or "Tubo" in tp else ESCURO_DC,
                            preench=AZUL if "aleira" in tp or "Tubo" in tp else ESCURO_DC)
                elif kind.startswith("c6.2"):
                    pg.poli(pts, True, esp=0.1, cor=CINZA, preench=(0.88, 0.88, 0.9))
                else:
                    pg.poli(pts, True, esp=0.06, cor=CINZA, preench=(0.95, 0.95, 0.95))
            # levels
            xr = Vs.p(w1, 0)[0] + 6
            niveis = [(0.0, "0,00")]
            if pe:
                niveis.append((pe, f"{fmt(pe)} teto"))
            for kz, lbl in (("teto_piso0", "vigas de apoio ao teto"), ("topo_vigas_teto", "topo das vigas")):
                if nv.get(kz) is not None:
                    niveis.append((nv[kz], f"{fmt(nv[kz], 3)} {lbl}"))
            niveis.append((C["z_beirado"], f"{fmt(C['z_beirado'], 3)} beirado (madres)"))
            z_c = max((f["z0"] + f["gx"] * x + f["gy"] * y for f in faces if f["ret"] == k_r for x, y in f["pts"]),
                      default=C["cumeeira_z"])  # this roof's own ridge (a wing's is lower)
            niveis.append((z_c, f"{fmt(z_c, 3)} cumeeira (madres)"))
            y_txt = -1e9
            for z, lbl in sorted(niveis):
                yy = Vs.p(0, z)[1]
                pg.linha(xr - 3, yy, xr + 1, yy, 0.15, VERMELHO)
                pg.poli([(xr - 1, yy), (xr - 1.8, yy + 1.2), (xr - 0.2, yy + 1.2)], True, esp=0.1, cor=VERMELHO, preench=VERMELHO)
                yt = max(yy - 0.7, y_txt + 2.4)
                if yt > yy - 0.7 + 0.1:
                    pg.linha(xr + 1, yy, xr + 1.8, yt + 0.6, 0.08, VERMELHO)
                pg.texto(xr + 2, yt, lbl, 1.7, VERMELHO)
                y_txt = yt
            for p in prumos:
                a, b, cc, d, z0, z1 = caixa_planta(p["pecas"][0])
                lo, hi, mid = (a, b, (cc + d) / 2) if eixo_c == "x" else (cc, d, (a + b) / 2)
                if lo - 0.01 <= s <= hi + 0.01:
                    xp, yp = Vs.p(mid, z1)
                    pg.texto(xp, yp + 3.5, fmt(z1 - z0), 1.5, VERMELHO, alinh="c", ang=90)
            plano = "x" if eixo_c == "x" else "y"
            pg.texto(40, yb - 12, f"SECÇÃO R{k_r + 1} PERPENDICULAR À CUMEEIRA, PELA {nome_v.upper()} ({plano} = {fmt(s)})",
                     2.4, PRETO, negrito=True)
    leg5 = [("ret", CASTANHO, "Módulos"), ("ret", AZUL, "Vigas de apoio ao teto / lameladas"),
            ("ret", hexcor("#E07B00"), "Viga de bordadura (lamelada)"),
            ("trac", MAGENTA, "Afinação, amarração, madres, rincões, larós, prumos"),
            ("ret", CINZA, "Painel sandwich / camadas"), ("ret", AZUL, "Caleira, tubo de queda"), ("ret", ESCURO_DC, "Remates"),
            ("linha", VERMELHO, "Cotas de nível (m)")]
    if cortes:
        D.add("Cobertura - Secções perpendiculares à cumeeira", es, leg5, des5,
              ["Alturas dos prumos (vermelho, vertical) acima das vigas de apoio ao teto.", nota_inc])
    return D.gravar(caminho)


# ============================================================================ LISTAGEM DE MATERIAL
CAPITULOS = {"1": "Estrutura de madeira", "2": "Paredes - camadas exteriores", "3": "Paredes - isolamento e camadas interiores",
             "4": "Pavimentos", "5": "Tetos", "6": "Cobertura", "7": "Caixilharia e remates", "8": "Pérgola - cobertura"}


def linhas_material(casa):
    """[(chapter, description, product, pieces, length, area, volume, purchase qty, purchase unit)]"""
    out = []
    madeira = defaultdict(lambda: [0, 0.0, 0.0])
    for g, sec, L, vol, _tp in casa.pecas_madeira():
        t = madeira[(g, sec)]
        t[0] += 1
        t[1] += L
        t[2] += vol
    for (g, sec), (n, L, vol) in sorted(madeira.items(), key=lambda kv: (kv[0][0], ordem_secoes(kv[0][1]))):
        cap = "8" if "érgola" in g else "1"
        out.append((cap if cap == "1" else "8m", g, f"Madeira {seccao(sec)}", n, L, 0.0, vol, "", ""))
    ferr = defaultdict(int)
    for g, tp, prod, n in casa.ferragens():
        ferr[(g, tp, prod)] += n
    for (g, tp, prod), n in sorted(ferr.items()):
        out.append(("8" if "érgola" in g else "1", tp, prod, n, 0.0, 0.0, 0.0, n, "un"))
    for (col, cam), t in sorted(casa.camadas_totais().items(), key=lambda kv: [int(x) if x.isdigit() else 0 for x in kv[0][0].split(".")]):
        cap = col.split(".")[0]
        if cap == "9":
            continue
        desc = cam if cam not in ("Caixilharia",) else t["colecao"].split(" ", 1)[-1]
        if cam == (casa.S.get("tetos", {}).get("perfis", {}) or {}).get("nome") and t["compra"] != "":
            # bars from the cutting plan (offcuts used again) plus the map's margin, not length / 3 (user 2026-12-17)
            pp = plano_perfis(casa)
            t = dict(t, compra=pp["compra"], un=pp["unidade"])
            out.append((cap, desc, t["produto"], t["n"], t["comp"], t["area"], t["vol"], t["compra"], t["un"]))
            if pp["emendas"] and pp["uniao"]:  # one union piece per joint (user 2026-12-17 «Com peça de união»)
                u_ = pp["uniao"]
                out.append((cap, u_.get("nome", "Peças de união de perfis de teto"), u_.get("produto", ""), pp["emendas"],
                            0.0, 0.0, 0.0, pp["emendas"], "un"))
            continue
        out.append((cap, desc, t["produto"], t["n"], t["comp"], t["area"], t["vol"], t["compra"], t["un"] if t["compra"] != "" else ""))
    return out


def doc_listagem(casa, info, caminho_pdf, caminho_csv):
    linhas = linhas_material(casa)
    itens = (casa.S.get("caixilharia") or {}).get("itens", [])
    # «Compra» of every line in the unit the company buys it in, from the Hub material it is linked to (compra.py;
    # user 2026-11-19); without the local copy of the Hub's materials the standard's purchase units stay
    lig, mat = compra_hub.carregar()
    refs = []
    if lig:
        novas = []
        for cap, d, p, n, L, A, Vv, q, u in linhas:
            q2, u2, ref = compra_hub.compra(codigo(cap, d, p), d, p, n, L, A, Vv, q, u, lig, mat)
            novas.append((cap, d, p, n, L, A, Vv, q2, u2))
            refs.append(ref)
        linhas = novas
    else:
        refs = [""] * len(linhas)
    ref_de = {id(l): r for l, r in zip(linhas, refs)}
    # timber totals by section (user 2026-11-19: "madeira total de 22x7,5, madeira total de 11x7,5 …")
    tot_sec = sorted(compra_hub.totais_madeira([x for x in casa.pecas_madeira() if "érgola" not in x[0]]),
                     key=lambda r: ordem_secoes(r[0]))
    def casq(sec):  # the Hub timber a section is bought as (22x7,5: the long boards)
        c = "MAD-CASQ-22" if sec.lower() in ("220x75", "75x220") else "MAD-CASQ"
        return (mat.get((lig.get(c) or {}).get("hub", ""), {}) or {}).get("nome", "")
    # CSV (for budgeting): the stable product code of each line is what the Orçamentação prices (codigos.py)
    with open(caminho_csv, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["capitulo", "codigo", "descricao", "produto", "pecas", "comprimento_m", "area_m2", "volume_m3", "quantidade_compra",
                    "unidade_compra", "referencia_compra"])
        for (cap, d, p, n, L, A, Vv, q, u), ref in zip(linhas, refs):
            w.writerow([CAPITULOS.get(cap[0], cap) + (" (madeira)" if cap == "8m" else ""), codigo(cap, d, p), d, p, n or "", round(L, 2) or "",
                        round(A, 2) or "", round(Vv, 3) or "", q, u, ref])
        for sec, n, L, Vv, tb, longas in tot_sec:  # summary lines: never priced (RESUMO)
            w.writerow([CAPITULOS["1"] + " (totais por secção)", "RESUMO", f"Total madeira {seccao(sec)}"
                        + (f" ({longas} peças > {fmt(compra_hub.TABUA_MAX)} m)" if longas else ""), f"Madeira {seccao(sec)}", n,
                        round(L, 2), "", round(Vv, 3), round(tb, 2) if tb else math.ceil(Vv * 100) / 100, "m3 tábua 230x78" if tb else "m3", casq(sec) if tb else ""])
        for it in itens:
            w.writerow([CAPITULOS["7"] + " (itens)", codigo("7i", it.get("descricao_curta", "")),
                        f"{it.get('modulo') or it.get('parede', '')} {it.get('divisao', '')} - {it.get('descricao_curta', '')}", it.get("descricao", ""),
                        1, "", round(it["largura"] * it["altura"], 3), "", 1, f"{fmt(it['largura'])}x{fmt(it['altura'])}"
                        + (" + estore" if it.get("estore") else ""), ""])
        for (ext, sec), L in base_modulos(casa):  # informative, never priced (user 2026-12-14)
            w.writerow([CAPITULOS["1"] + " (informativo)", "RESUMO", f"Peça de base sob a viga inferior - "
                        f"{'exteriores' if ext else 'interiores'} (fora da lista de corte)", f"Madeira {seccao(sec)}", "",
                        round(L, 2), "", "", "", "", ""])
        for cod, desc, a in areas(casa.G):  # the house's data, for the parcels priced per m² (Orçamentação)
            w.writerow(["Dados da obra", cod, desc, "", "", "", a, "", "", "", ""])
    # PDF (A4 portrait)
    pdf = PDF(titulo=f"{info['obra']} - Listagem de material")
    cols = [("Descrição", 44, "e"), ("Produto / secção (material de compra)", 52, "e"), ("Peças", 11, "d"), ("Comp. m", 14, "d"),
            ("Área m²", 14, "d"), ("Vol. m³", 14, "d"), ("Compra", 41, "d")]
    tab = []
    for cap in ("1", "2", "3", "4", "5", "6", "7", "8"):
        sel = [l for l in linhas if l[0] == cap or (cap == "8" and l[0] == "8m")]
        if cap == "7" and itens:
            tab.append(f"# 7 {CAPITULOS['7']}")
            for it in itens:
                tab.append([f"{it.get('modulo') or it.get('parede', '')} {it.get('divisao', '')}", it.get("descricao_curta", ""), "1", "",
                            fmt(it["largura"] * it["altura"], 2), "", f"{fmt(it['largura'])}x{fmt(it['altura'])}" + (" + estore" if it.get("estore") else "")])
            tab.append(["Total caixilharia", "", str(len(itens)), "", fmt(sum(i["largura"] * i["altura"] for i in itens), 2), "", ""])
            sel = [l for l in sel if not l[1].startswith(("Aros", "Vidros", "Estores", "Portas"))]
            if not sel:
                continue
        elif not sel:
            continue
        else:
            tab.append(f"# {cap} {CAPITULOS[cap]}")
        for l in sel:
            _c, d, p, n, L, A, Vv, q, u = l
            ref = ref_de.get(id(l), "")
            prod = p if (p or "").startswith("Madeira") or not ref or ref.startswith("não está") else ref
            tab.append([d, prod, str(n) if n else "", fmt(L, 1) if L else "", fmt(A, 1) if A else "", fmt(Vv, 3) if Vv else "",
                        (f"{fmt(q) if isinstance(q, float) else q} {u}") if q != "" else ""])
        if cap in ("1",):
            sel = [l for l in sel if l[2].startswith("Madeira")]  # not the hardware
            tab.append(["Total madeira", "", str(sum(l[3] for l in sel)), fmt(sum(l[4] for l in sel), 1), "",
                        fmt(sum(l[6] for l in sel), 2), (f"{fmt(sum(r[4] for r in tot_sec if r[4]))} m3 tábua 230x78"
                                                         if any(r[4] for r in tot_sec) else "")])
            for sec, n, L, Vv, tb, longas in tot_sec:
                tab.append([f"Total madeira {seccao(sec)}", f"{longas} peças > {fmt(compra_hub.TABUA_MAX)} m" if longas else "",
                            str(n), fmt(L, 1), "", fmt(Vv, 3), f"{fmt(tb)} m3 tábua 230x78" if tb else f"{fmt(math.ceil(Vv * 100) / 100)} m3"])
    corte = casa.lista_corte(False)
    tab.append("# Anexo - lista de corte da madeira (módulos, amarração, lameladas, madres, prumos, calços, pérgola)")
    for sec in sorted(corte, key=ordem_secoes):
        for cm, q in sorted(corte[sec].items(), reverse=True):
            tab.append([f"Madeira {seccao(sec)}", f"{fmt(cm / 100)} m", str(q), fmt(q * cm / 100, 1), "", "", ""])
    tab.append("# Anexo - peça de base sob a viga inferior dos módulos (informativa: cotas; fora da lista de corte)")
    for (ext, sec), L in base_modulos(casa):
        tab.append([f"Módulos {'exteriores' if ext else 'interiores'}", f"Madeira {seccao(sec)}", "", fmt(L, 1), "", "", ""])
    t = Tabela("", cols, tab, 1.8, 3.3)
    paginas = []
    ini = 0
    while ini < len(t.linhas):
        paginas.append(ini)
        y = 262 - 5.0 - t.alt - 0.6
        while ini < len(t.linhas) and y > 18:
            y -= t.alt + (0.8 if isinstance(t.linhas[ini], str) else 0)
            ini += 1
    total = len(paginas)
    for n, ini in enumerate(paginas, 1):
        pg = pdf.pagina(*A4)
        logo(pg, 10, 284, 4.6)
        pg.texto(200, 286, f"Obra {info['obra']}", 2.6, PRETO, negrito=True, alinh="d")
        pg.texto(200, 281.5, info.get("projeto", ""), 2.0, ESCURO_DC, alinh="d")
        pg.texto(10, 274, "LISTAGEM DE MATERIAL", 3.6, PRETO, negrito=True)
        pg.texto(200, 274, info.get("data", ""), 2.0, ESCURO_DC, alinh="d")
        pg.linha(10, 271, 200, 271, 0.3, PRETO)
        t.desenhar(pg, 10, 266, 18, ini)
        pg.linha(10, 12, 200, 12, 0.15, CINZA)
        pg.texto(10, 8, "Quantidades do modelo (líquidas, peças como cortadas; montantes inteiros); compra = quantidade x "
                 "(1 + desperdício) / unidade. Não inclui consumíveis, fundação, portas interiores nem instalações.", 1.5, CINZA)
        if lig:
            pg.texto(10, 5.5, "Compra na unidade do material do Hub (Orçamentação); madeira = m³ de tábua de casquinha 230x78 de onde se "
                     "cortam as secções (4 x 11x3,5, 6 x 7,5x3,5, 2 x 11x7,5, 1 x 22x7,5 por tábua; rendimento assumido, sem sobras "
                     "de comprimento).", 1.5, CINZA)
        pg.texto(200, 8, f"Página {n}/{total}", 1.8, ESCURO_DC, alinh="d")
    pdf.gravar(caminho_pdf)
    if SVG:
        pdf.gravar_svg(SVG, Path(caminho_pdf).stem)
    return total, linhas


# ============================================================================ main
# ============================================================================ MAPA DE QUANTIDADES
def fmt_m(v, un="m"):
    return f"{v:.2f}".replace(".", ",") + un


def _em(x, y, rs):
    """Point inside one of the plan rectangles (lists of corner points)."""
    return any(min(q[0] for q in r) - 1e-6 <= x <= max(q[0] for q in r) + 1e-6 and
               min(q[1] for q in r) - 1e-6 <= y <= max(q[1] for q in r) + 1e-6 for r in rs)


def _rotulos_salas(pg, casa, V, salas, rotulos):
    """The plan (outline and walls in grey) with each room's label block on a white box: rotulos(room) ->
    [(text, bold)], the first line the name."""
    fundo_planta(pg, casa, V)
    for s_ in salas:
        x, y = V.p(*s_["centro"])
        linhas_ = rotulos(s_)
        y0 = y + (len(linhas_) - 1) * 1.4
        w = max(largura(t_, 2.1 if k == 0 else 1.7, n_) for k, (t_, n_) in enumerate(linhas_)) + 1.6
        pg.ret(x - w / 2, y0 - (len(linhas_) - 1) * 2.6 - 1.9, w, (len(linhas_) - 1) * 2.6 + 4.4, esp=0.05,
               cor=(1, 1, 1), preench=(1, 1, 1))  # over the profiles
        for k, (txt, neg) in enumerate(linhas_):
            pg.texto(x, y0 - k * 2.6 - (0.6 if k else 0), txt, 2.1 if k == 0 else 1.7, ESCURO_DC if k == 0 else PRETO,
                     negrito=neg, alinh="c")


def _quadro(pg, titulo, linhas_, xs=(255, 304), cols=(25, 21)):
    """A two-column table (item, value) flowing into a second column at xs[1]."""
    tb = Tabela(titulo, [("", cols[0], "e"), ("", cols[1], "d")], linhas_, tam=1.8, alt=3.1)
    i = tb.desenhar(pg, xs[0], 284, 14)
    if i < len(linhas_):
        Tabela("", tb.colunas, linhas_, tam=1.8, alt=3.1).desenhar(pg, xs[1], 284, 14, i)


def paredes_hidraulicas(bancadas, rects, tol=0.25):
    """A room's walls with plumbing: for each worktop of the drawing (config `bancadas`, de_desenhos.bancadas_do_desenho)
    whose band lies in the room, the room's whole side along that wall (its ceiling boards' edges on the line, joined):
    [((x0, y0), (x1, y1))]."""
    out = []
    for b in bancadas:
        if not _em(*b["dentro"], rects):
            continue
        (x0, y0), (x1, y1) = b["de"], b["ate"]
        hor = abs(y1 - y0) < abs(x1 - x0)
        c = (y0 + y1) / 2 if hor else (x0 + x1) / 2
        segs = []
        for r_ in rects:
            xs, ys = [q[0] for q in r_], [q[1] for q in r_]
            lo, hi, k0, k1 = (min(xs), max(xs), min(ys), max(ys)) if hor else (min(ys), max(ys), min(xs), max(xs))
            if min(abs(k0 - c), abs(k1 - c)) <= tol:
                segs.append((lo, hi, k0 if abs(k0 - c) <= abs(k1 - c) else k1))
        runs = []
        for lo, hi, k in sorted(segs):
            if runs and lo <= runs[-1][1] + 0.05:
                runs[-1][1] = max(runs[-1][1], hi)
            else:
                runs.append([lo, hi, k])
        for lo, hi, k in runs:
            seg = ((lo, k), (hi, k)) if hor else ((k, lo), (k, hi))
            if seg not in out:
                out.append(seg)
    return out


def vaos_salas(casa, salas, pe):
    """The openings in each room's walls, from the model's wall modules (the rough opening, cut to the finished floor ..
    pé direito, where the wall board runs): per room id [(area m², (x, y) on the wall's centre line)], an interior
    wall's opening in the rooms on both sides, an outside wall's in the room inside."""
    fin = casa.S.get("pavimentos", {}).get("piso0", {}).get("acabado_z", 0.0)
    out = {s_["id"]: [] for s_ in salas}
    for m in casa.modulos:
        for ab in m.aberturas:
            u0, u1, v0, v1 = ab[:4]
            h = min(m.o[2] + v1, fin + pe) - max(m.o[2] + v0, fin)
            if h <= 1e-6 or u1 - u0 <= 1e-6:
                continue
            uc = (u0 + u1) / 2
            c = m.mundo(uc, 0.0, 0.0)[:2]
            for d in (-(m.t / 2 + 0.15), m.t / 2 + 0.15):
                x, y, _z = m.mundo(uc, 0.0, d)
                s_ = next((s_ for s_ in salas if _em(x, y, s_["rects"])), None)
                if s_ is not None:
                    out[s_["id"]].append(((u1 - u0) * h, c))
    return out


def _no_segmento(p, segs, tol=0.25):
    """Whether point p lies on one of the wall segments [((x0, y0), (x1, y1))] (within tol across, inside along)."""
    for (x0, y0), (x1, y1) in segs:
        if abs(y1 - y0) < abs(x1 - x0):
            if abs(p[1] - y0) <= tol and min(x0, x1) - 1e-6 <= p[0] <= max(x0, x1) + 1e-6:
                return True
        elif abs(p[0] - x0) <= tol and min(y0, y1) - 1e-6 <= p[1] <= max(y0, y1) + 1e-6:
            return True
    return False


def salas_quantidades(casa):
    """Per room of the layers (camadas.py `divisao`): its name(s) from the drawing (config `divisoes`: a point inside
    each room), the finish codes (JSON `mapa_quantidades.regras`), ceiling area, perimeter (the perimeter angle), wall
    area (perimeter x pé direito, openings not deducted - as the company's map C2503), the ceiling profiles (rows,
    metres) and suspension strips; the ceiling boards' and profiles' outlines for the plan. Sorted top to bottom."""
    MQ, T = casa.S.get("mapa_quantidades", {}), casa.S.get("tetos", {})
    nome_de = {T.get(k, {}).get("nome"): k for k in ("acabamento", "perfis", "suspensao", "cantoneira")}
    pe = float(casa.cfg.get("niveis", {}).get("pe_direito", 2.5))
    salas = {}
    for o in casa.objetos:
        pr = o["props"]
        dv, k = pr.get("divisao"), nome_de.get(pr.get("camada"))
        if not dv or not k:
            continue
        s_ = salas.setdefault(dv, {"id": dv, "piso": pr.get("piso", 0), "rects": [], "perfis": [], "calhas": [],
                                   "teto": 0.0, "perim": 0.0, "mt_n": 0, "mt_m": 0.0, "cs_n": 0})
        if k == "acabamento":
            s_["teto"] += pr.get("area_m2", 0.0) or 0.0
            s_["rects"] += [[q[:2] for q in pc["b"]] for pc in o["pecas"]]
        elif k == "cantoneira":
            s_["perim"] += pr.get("comprimento_m", 0.0) or 0.0
        elif k == "perfis":
            s_["mt_n"] += pr.get("pecas", 1)
            s_["mt_m"] += pr.get("comprimento_m", 0.0) or 0.0
            s_["perfis"] += [[q[:2] for q in pc["b"]] for pc in o["pecas"]]
        elif k == "suspensao":
            s_["cs_n"] += pr.get("pecas", 1)
            s_["calhas"] += [[q[:2] for q in pc["b"]] for pc in o["pecas"]]

    dentro = _em
    regras = MQ.get("regras") or [{"nomes": ".", "teto": "AT1", "paredes": "AP1"}]
    out = []
    for s_ in salas.values():
        if not s_["rects"]:
            continue
        nomes = [d["nome"] for d in casa.cfg.get("divisoes", []) if dentro(*d["ponto"], s_["rects"])]
        s_["nome"] = " + ".join(nomes) if nomes else s_["id"]
        s_["com_nome"] = bool(nomes)
        r = next((r for r in regras if re.search(r["nomes"], s_["nome"].upper())), regras[-1])
        s_["cod_teto"], s_["cod_paredes"] = r["teto"], r["paredes"]
        s_["paredes"] = s_["perim"] * pe
        s_["paredes_cod"] = {r["paredes"]: s_["perim"] * pe}
        s_["hidraulicas"], s_["sem_bancada"] = [], False
        if r.get("paredes_hidraulicas"):
            # hydrophobic board only on the kitchen's walls with plumbing (user 2026-12-17): the worktop's wall read from
            # the drawing; none read: every wall (as the company's map C2503 had the whole kitchen), to confirm
            segs = paredes_hidraulicas(casa.cfg.get("bancadas", []), s_["rects"])
            lh = min(sum(math.dist(a_, b_) for a_, b_ in segs), s_["perim"])
            if segs:
                s_["hidraulicas"] = segs
                s_["paredes_cod"] = {r["paredes"]: (s_["perim"] - lh) * pe, r["paredes_hidraulicas"]: lh * pe}
            else:
                s_["paredes_cod"] = {r["paredes_hidraulicas"]: s_["perim"] * pe}
                s_["sem_bancada"] = True
        xs = [q[0] for r_ in s_["rects"] for q in r_]
        ys = [q[1] for r_ in s_["rects"] for q in r_]
        s_["caixa"] = (min(xs), max(xs), min(ys), max(ys))
        # the label where the drawing writes the room's name; else the middle of the room (or of its largest board
        # when the middle is outside it: an L-shaped room)
        pts = [d["ponto"] for d in casa.cfg.get("divisoes", []) if dentro(*d["ponto"], s_["rects"])]
        meio = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)
        if pts:
            s_["centro"] = (sum(p_[0] for p_ in pts) / len(pts), sum(p_[1] for p_ in pts) / len(pts))
        elif dentro(*meio, s_["rects"]):
            s_["centro"] = meio
        else:
            r_ = max(s_["rects"], key=lambda r_: (max(q[0] for q in r_) - min(q[0] for q in r_)) *
                     (max(q[1] for q in r_) - min(q[1] for q in r_)))
            s_["centro"] = (sum(q[0] for q in r_) / len(r_), sum(q[1] for q in r_) / len(r_))
        out.append(s_)
    # the wall board really used: the order area (perimeter x pé direito, as C2503) less the doors and windows (user
    # 2026-12-17: "retirando os vãos (janelas e portas) passar a ser menor ou seja o valor que realmente vamos gastar")
    vaos = vaos_salas(casa, out, pe)
    for s_ in out:
        s_["vaos"] = {c_: 0.0 for c_ in s_["paredes_cod"]}
        for a_, p_ in vaos[s_["id"]]:
            c_ = next((c_ for c_ in s_["paredes_cod"] if c_ != s_["cod_paredes"]), s_["cod_paredes"]) \
                if s_["hidraulicas"] and _no_segmento(p_, s_["hidraulicas"]) else s_["cod_paredes"]
            if c_ not in s_["vaos"]:  # no worktop read: every wall in the kitchen's wet-wall code
                c_ = next(iter(s_["vaos"]))
            s_["vaos"][c_] += a_
        s_["paredes_liq"] = {c_: max(0.0, a_ - s_["vaos"][c_]) for c_, a_ in s_["paredes_cod"].items()}
    out.sort(key=lambda s_: (-round(s_["caixa"][3], 1), s_["caixa"][0]))
    return out, pe


def plano_perfis(casa):
    """The ceiling profiles (MT) from the company's bars (3 m, user 2026-12-17 «Barras de 3 m»): each row's pieces
    (whole bars, then the rest - corte.pecas_fiada; neighbouring rows alternate the end the short piece goes, so their
    joints do not line up) and the cutting plan of the whole house (the rests packed into bars, offcuts used in any
    room - corte.barras_corte). {"barra", "unidade", "salas": {room id: [(along x, across, start, end, pieces)]},
    "inteiras", "barras" (plan of the rests), "n" (bars), "margem", "compra", "emendas" (= union pieces: the profiles of a
    row are joined with a union piece, no overlap - user 2026-12-17), "metros", "sobra", "peca_min", "uniao"}."""
    P = casa.S.get("tetos", {}).get("perfis", {})
    MQ = casa.S.get("mapa_quantidades", {})
    barra, pmin = float(P.get("comprimento_unidade_m") or 3.0), float(P.get("peca_min_m", 0.3))
    por_sala = defaultdict(list)
    for o in casa.objetos:
        pr = o["props"]
        if pr.get("camada") != P.get("nome") or not pr.get("divisao"):
            continue
        for pc in o["pecas"]:
            xs, ys = [q[0] for q in pc["b"]], [q[1] for q in pc["b"]]
            hor = max(xs) - min(xs) >= max(ys) - min(ys)
            a_, b_ = (min(xs), max(xs)) if hor else (min(ys), max(ys))
            c_ = (min(ys) + max(ys)) / 2 if hor else (min(xs) + max(xs)) / 2
            por_sala[pr["divisao"]].append((hor, c_, a_, b_))
    salas, resto, inteiras, emendas, metros = {}, [], 0, 0, 0.0
    for dv, fil in sorted(por_sala.items()):
        fil.sort(key=lambda f: (not f[0], round(f[1], 3), f[2]))
        out = []
        for i, (hor, c_, a_, b_) in enumerate(fil):
            pcs = pecas_fiada(b_ - a_, barra, pmin)
            if i % 2 and len(pcs) > 1:
                pcs = pcs[::-1]
            out.append((hor, c_, a_, b_, pcs))
            emendas += max(0, len(pcs) - 1)
            metros += b_ - a_
            for q in pcs:
                if q >= barra - 1e-6:
                    inteiras += 1
                else:
                    resto.append(q)
        salas[dv] = out
    plano = barras_corte(resto, [barra]) if resto else []
    n = inteiras + len(plano)
    margem = math.ceil(n * MQ.get("margem_mt", 0.05) - 1e-9)
    return {"barra": barra, "unidade": f"barra {fmt(barra, 1)} m", "salas": salas, "inteiras": inteiras, "barras": plano,
            "n": n, "margem": margem, "compra": n + margem, "emendas": emendas, "metros": metros,
            "sobra": sum(w for _st, _p, w in plano), "peca_min": pmin, "uniao": P.get("uniao") or {}}


def totais_quantidades(salas, MQ):
    """The house's area per finish code ({code: m²}) and the hydrophobic wall board to buy (m²): the codes laid on
    hydrophobic board (JSON `mapa_quantidades.placa_hidrofuga_paredes`: AP2, and AP4 - the bathrooms' ceramic goes on
    hydrophobic board, user 2026-12-17)."""
    tot = {}
    for s_ in salas:
        tot[s_["cod_teto"]] = tot.get(s_["cod_teto"], 0.0) + s_["teto"]
        for c_, a_ in s_["paredes_cod"].items():
            tot[c_] = tot.get(c_, 0.0) + a_
    return tot, sum(tot.get(c_, 0.0) for c_ in MQ.get("placa_hidrofuga_paredes", []))


def totais_sem_vaos(salas, MQ):
    """The wall areas really used, without the doors and windows: ({wall code: m²}, hydrophobic wall board m²)."""
    liq = {}
    for s_ in salas:
        for c_, a_ in s_.get("paredes_liq", {}).items():
            liq[c_] = liq.get(c_, 0.0) + a_
    return liq, sum(liq.get(c_, 0.0) for c_ in MQ.get("placa_hidrofuga_paredes", []))


def doc_quantidades(casa, info, caminho):
    """Mapa de quantidades (company document, as Torres Vedras C2503): sheet 1 the gypsum board / ceramic areas per
    room on the plan and the room table; sheet 2 the ceiling profiles (montantes para teto, MT) and suspension strips
    (calhas de suspensão, CS) per room; sheet 3 the profiles cut from the 3 m bars (plano_perfis), piece by piece."""
    MQ = casa.S.get("mapa_quantidades", {})
    sig = MQ.get("siglas", {})
    salas, pe = salas_quantidades(casa)
    if not salas:
        return 0
    D = Documento(info, f"{info['obra']} - Mapa de quantidades")
    V, e = vista_caixa(casa, 12, 14, 238, 270)
    cs_peca = MQ.get("cs_peca_m", 0.16)
    AZUL_MT, LARANJA = (0.0, 0.44, 0.58), (1.0, 0.5, 0.0)
    tot, hid_par = totais_quantidades(salas, MQ)
    liq, hid_liq = totais_sem_vaos(salas, MQ)
    perim = sum(s_["perim"] for s_ in salas)
    sem_nome = [s_["id"] for s_ in salas if not s_["com_nome"]]
    notas = [f"Paredes: área de encomenda = perímetro × pé direito ({fmt_m(pe)}), vãos não descontados (como o mapa "
             "C2503); «sem vãos» = a área que realmente se gasta, sem as portas e janelas (vão em bruto do modelo, do "
             "pavimento acabado ao pé direito). Os remates dos vãos não estão incluídos.",
             "AP3 (gesso cartonado ignífugo): só junto a salamandra / lareira — indicar por obra."]
    for s_ in salas:  # the kitchens: hydrophobic board only on the walls with plumbing (user 2026-12-17)
        if s_["hidraulicas"]:
            lh = sum(math.dist(a_, b_) for a_, b_ in s_["hidraulicas"])
            notas.append(f"{s_['nome']}: hidrófugo só nas paredes com instalações hidráulicas — {fmt_m(lh)} da parede da "
                         f"bancada (lava-loiça) lida no desenho; restantes paredes {s_['cod_paredes']}, teto {s_['cod_teto']}.")
        elif s_["sem_bancada"]:
            notas.append(f"{s_['nome']}: bancada não encontrada no desenho — todas as paredes em hidrófugo; indicar as "
                         "paredes com instalações hidráulicas.")
    if any(s_["cod_paredes"] == "AP4" for s_ in salas):
        notas.append("Casas de banho: gesso cartonado hidrófugo no teto (AT2) e nas paredes, sob o cerâmico (AP4) "
                     f"(utilizador 2026-12-17). Placa hidrófuga de parede = AP2 + AP4 = {fmt_m(hid_par, ' m²')} de "
                     f"encomenda, {fmt_m(hid_liq, ' m²')} sem vãos.")
    notas.append("Hidrófugo só nas casas de banho e nas paredes da cozinha com instalações hidráulicas (utilizador "
                 "2026-12-17); lavandaria e garagem em gesso cartonado normal.")
    if sem_nome:
        notas.append(f"Sem nome no desenho: {', '.join(sem_nome)} — acabamento normal (AT1 / AP1), a confirmar.")

    def planta(pg, rotulos):
        _rotulos_salas(pg, casa, V, salas, rotulos)

    quadro = _quadro

    COR_HID = (0.1, 0.6, 0.35)

    def des1(pg):
        planta(pg, lambda s_: [(s_["nome"], True), (f"{s_['cod_teto']}: {fmt_m(s_['teto'], ' m²')}", False)] +
               [(f"{c_}: {fmt_m(a_, ' m²')}", False) for c_, a_ in s_["paredes_cod"].items()] +
               [(f"PERÍMETRO: {fmt_m(s_['perim'])}", False)])
        for s_ in salas:  # the walls with plumbing (hydrophobic board)
            for a_, b_ in s_["hidraulicas"]:
                pg.linha(*V.p(*a_), *V.p(*b_), 1.2, COR_HID)
        ls = []
        for s_ in salas:
            ls += [f"#{s_['nome']}", [s_["cod_teto"], fmt_m(s_["teto"], " m²")]]
            for c_, a_ in s_["paredes_cod"].items():
                ls += [[c_, fmt_m(a_, " m²")], [f"{c_} SEM VÃOS", fmt_m(s_["paredes_liq"][c_], " m²")]]
            ls += [["PERÍMETRO", fmt_m(s_["perim"])]]
        ls += ["#TOTAL"]
        for c in sig:
            if c in tot:
                ls += [[c, fmt_m(tot[c], " m²")]] + ([[f"{c} SEM VÃOS", fmt_m(liq[c], " m²")]] if c in liq else [])
        ls += [["PERÍMETRO", fmt_m(perim)]]
        if hid_par > tot.get("AP2", 0.0) + 1e-6:  # the bathrooms' ceramic on hydrophobic board
            ls += [["HIDRÓFUGO PAREDES", fmt_m(hid_par, " m²")], ["HIDRÓFUGO SEM VÃOS", fmt_m(hid_liq, " m²")]]
        quadro(pg, "QUADRO DE ÁREAS", ls)

    leg1 = [("texto", PRETO, f"{c}  {t}") for c, t in sig.items() if c.startswith(("AT", "AP", "AC"))]
    if any(s_["hidraulicas"] for s_ in salas):
        leg1.append(("linha", COR_HID, "Parede com instalações hidráulicas (cozinha): gesso cartonado hidrófugo"))
    D.add("Mapa de quantidades - Áreas", e, leg1, des1, notas)

    mt_n = sum(s_["mt_n"] for s_ in salas)
    mt_m = sum(s_["mt_m"] for s_ in salas)
    cs_n = sum(s_["cs_n"] for s_ in salas)
    pp = plano_perfis(casa)
    bt = fmt(pp["barra"], 1)

    def des2(pg):
        for s_ in salas:
            for r_ in s_["perfis"]:  # each profile along its length
                xs, ys = [q[0] for q in r_], [q[1] for q in r_]
                if max(xs) - min(xs) >= max(ys) - min(ys):
                    ym = (min(ys) + max(ys)) / 2
                    pg.linha(*V.p(min(xs), ym), *V.p(max(xs), ym), 0.3, AZUL_MT, tracejado=(2.0, 0.8))
                else:
                    xm = (min(xs) + max(xs)) / 2
                    pg.linha(*V.p(xm, min(ys)), *V.p(xm, max(ys)), 0.3, AZUL_MT, tracejado=(2.0, 0.8))
            for r_ in s_["calhas"]:
                cx, cy = V.p(sum(q[0] for q in r_) / 4, sum(q[1] for q in r_) / 4)
                pg.ret(cx - 0.35, cy - 0.35, 0.7, 0.7, esp=0.05, cor=LARANJA, preench=LARANJA)
        planta(pg, lambda s_: [(s_["nome"], True), (f"MT: {s_['mt_n']} fiadas ({fmt_m(s_['mt_m'])})", False),
                               (f"CS: {s_['cs_n']} un.", False)])
        ls = []
        for s_ in salas:
            ls += [f"#{s_['nome']}", ["MT", f"{s_['mt_n']} FIADAS"], ["MT EM METROS LINEARES", fmt_m(s_["mt_m"])],
                   ["CS", f"{s_['cs_n']} UNID."], ["CS EM METROS LINEARES", fmt_m(s_["cs_n"] * cs_peca)],
                   ["PERÍMETRO", fmt_m(s_["perim"])]]
        ls += ["#TOTAL", ["MT", f"{mt_n} FIADAS"], ["MT EM METROS LINEARES", fmt_m(mt_m)],
               [f"MT EM BARRAS DE {bt} M", f"{pp['n']} UNID."], ["MARGEM MT", f"+{pp['margem']} UNID."],
               ["MT A COMPRAR", f"{pp['compra']} BARRAS"], ["UNIÕES MT", f"{pp['emendas']} UNID."],
               ["CS", f"{cs_n} UNID."], ["CS EM METROS LINEARES", fmt_m(cs_n * cs_peca)], ["PERÍMETRO", fmt_m(perim)]]
        quadro(pg, "QUADRO DE QUANTIDADES", ls)

    esp = casa.S.get("tetos", {}).get("perfis", {}).get("espacamento", 0.5)
    leg2 = [("linha", AZUL_MT, f"MT  {sig.get('MT', 'MONTANTES PARA TETO')} (a {fmt_m(esp)})"),
            ("ret", LARANJA, f"CS  {sig.get('CS', 'CALHAS DE SUSPENSÃO')} (uma por montante em cada viga, {fmt_m(cs_peca)})")]
    notas2 = ["MT: uma fiada por linha de montantes, de parede a parede (o mapa C2503 conta as unidades assim).",
              f"Compra em barras de {bt} m pelo plano de corte da folha 3 (sobras aproveitadas); margem "
              f"{MQ.get('margem_mt', 0.05) * 100:.0f} % sobre as barras (C2503: +6 em 112).",
              "Cantoneira perimetral 30x30 ao longo do PERÍMETRO de cada divisão."]
    D.add("Mapa de quantidades - Montantes de teto e calhas de suspensão", e, leg2, des2, notas2)

    # ---------------------------------------------------------------- sheet 3: cutting the profiles from the bars
    COR_CORTE = (0.15, 0.6, 0.3)

    def des3(pg):
        for s_ in salas:  # each row piece by piece, a tick at every joint
            for hor, c_, a_, b_, pcs in pp["salas"].get(s_["id"], []):
                u = a_
                for k, q in enumerate(pcs):
                    p0 = (u, c_) if hor else (c_, u)
                    p1 = (u + q, c_) if hor else (c_, u + q)
                    pg.linha(*V.p(*p0), *V.p(*p1), 0.35, AZUL_MT if q >= pp["barra"] - 1e-6 else COR_CORTE)
                    if k:
                        x_, y_ = V.p(*p0)
                        if hor:
                            pg.linha(x_, y_ - 0.9, x_, y_ + 0.9, 0.25, PRETO)
                        else:
                            pg.linha(x_ - 0.9, y_, x_ + 0.9, y_, 0.25, PRETO)
                    u += q
        planta(pg, lambda s_: [(s_["nome"], True),
                               (f"{s_['mt_n']} fiadas, {sum(len(f[4]) - 1 for f in pp['salas'].get(s_['id'], []))} uniões", False)])
        # the bars: whole ones, then one row per cutting pattern (how many bars, their pieces, the offcut)
        x0, y = 255.0, 284.0
        pg.texto(x0, y, f"CORTE DAS BARRAS DE {bt} M", 2.4, PRETO, negrito=True)
        y -= 6.0
        kb = 54.0 / pp["barra"]
        grupos = defaultdict(int)
        for st, pcs, _w in pp["barras"]:
            grupos[tuple(pcs)] += 1
        linhas_b = ([((pp["barra"],), pp["inteiras"])] if pp["inteiras"] else []) + \
            sorted(grupos.items(), key=lambda kv: (-kv[1], kv[0]))
        mostrar = linhas_b[:22]
        for pcs, n in mostrar:
            pg.texto(x0, y, f"{n} x", 1.9, PRETO, negrito=True)
            xb = x0 + 9
            pg.ret(xb, y - 0.7, pp["barra"] * kb, 2.6, esp=0.15, cor=CINZA)
            for q in pcs:
                cor_ = AZUL_MT if q >= pp["barra"] - 1e-6 else COR_CORTE
                pg.ret(xb, y - 0.7, q * kb, 2.6, esp=0.2, cor=cor_, preench=clarear(cor_, 0.75))
                if q * kb > 5.0:
                    pg.texto(xb + q * kb / 2, y, fmt(q), 1.5, cor_, alinh="c")
                xb += q * kb
            sob = pp["barra"] - sum(pcs)
            if sob > 0.005:
                pg.texto(x0 + 9 + pp["barra"] * kb + 1.2, y, f"sobra {fmt(sob)}", 1.5, CINZA)
            y -= 4.0
        if len(linhas_b) > len(mostrar):
            pg.texto(x0, y, f"… e mais {len(linhas_b) - len(mostrar)} combinações", 1.7, CINZA)
            y -= 4.0
        for t_ in (f"{pp['n']} barras de {bt} m ({pp['inteiras']} inteiras + {len(pp['barras'])} cortadas), "
                   f"sobra {fmt(pp['sobra'], 1)} m",
                   f"+ margem {pp['margem']} = {pp['compra']} barras a comprar; {pp['emendas']} peças de união"):
            pg.texto(x0, y, t_, 1.8, ESCURO_DC, negrito=True)
            y -= 3.0
        # each room's rows and their pieces (for cutting on site)
        ls = []
        for s_ in salas:
            g = defaultdict(int)
            for _h, _c, a_, b_, pcs in pp["salas"].get(s_["id"], []):
                g[(round(b_ - a_, 2), tuple(sorted(pcs, reverse=True)))] += 1
            if g:
                ls.append(f"#{s_['nome']}")
                ls += [[f"{n} x {fmt(L)} m", " + ".join(fmt(q) for q in pcs)]
                       for (L, pcs), n in sorted(g.items(), key=lambda kv: (-kv[0][0], kv[0][1]))]
        Tabela("PEÇAS POR DIVISÃO (fiadas x comprimento: peças)", [("", 30, "e"), ("", 65, "e")], ls,
               tam=1.6, alt=2.6).desenhar(pg, x0, y - 3.0, 14)

    leg3 = [("linha", AZUL_MT, f"Barra inteira ({fmt(pp['barra'], 2)} m)"),
            ("linha", COR_CORTE, "Peça cortada de uma barra"),
            ("linha", PRETO, "Emenda com peça de união")]
    notas3 = [f"Perfis de teto em barras de {bt} m (utilizador 2026-12-17). Cada fiada leva barras inteiras e o resto; "
              "as fiadas vizinhas trocam o lado da peça curta, para as emendas não ficarem alinhadas.",
              f"Peça mínima {fmt(pp['peca_min'])} m (para a união): um resto mais curto tira comprimento à última barra "
              "inteira — pressuposto, a confirmar.",
              "As sobras de uma divisão servem as outras: o total de barras é o plano de corte da casa toda.",
              "Emendas com peça de união, sem sobreposição (utilizador 2026-12-17): uma peça por emenda."]
    D.add(f"Mapa de quantidades - Corte dos montantes de teto (barras de {bt} m)", e, leg3, des3, notas3)
    return D.gravar(caminho)


# ============================================================================ MAPA DE ELETRICIDADE
def ler_planta(casa):
    """The plan walls (config `planta`), or None."""
    f = casa.base / str(casa.cfg.get("planta") or "planta_paredes.json")
    return json.load(open(f, encoding="utf-8")) if f.exists() else None


def vaos_planta(casa, salas, pl=None):
    """The doors and windows of the plan walls (config `planta`): tipo, eixo, c (wall centre line), t, a..b (along the
    wall, world metres), ext, lado, centro, the rooms on each side (salas) and the roller shutter (collection 7.3, each
    matched to the nearest window); and the facade length."""
    pl = pl if pl is not None else ler_planta(casa)
    cont = casa.contorno
    fachada = sum(math.dist(cont[i - 1], cont[i]) for i in range(len(cont))) if cont else 0.0
    if not pl:
        return [], fachada
    vaos = []
    for w in pl.get("paredes", []):
        for ab in w.get("aberturas", []):
            a, b = ab["s0"], ab["s1"]
            if not (w["s0"] - 0.01 <= a and b <= w["s1"] + 0.01):  # along the wall from its start
                a, b = a + w["s0"], b + w["s0"]
            m = (a + b) / 2
            d = w["espessura"] / 2 + 0.15
            c = (m, w["c"]) if w["eixo"] == "x" else (w["c"], m)
            lados = [(m, w["c"] - d), (m, w["c"] + d)] if w["eixo"] == "x" else [(w["c"] - d, m), (w["c"] + d, m)]
            ids = [s_["id"] for x, y in lados for s_ in salas if _em(x, y, s_["rects"])]
            vaos.append({"tipo": ab.get("tipo", ""), "centro": c, "ext": bool(w.get("exterior")), "salas": ids,
                         "estore": False, "eixo": w["eixo"], "c": w["c"], "t": w["espessura"], "a": a, "b": b,
                         "lado": w.get("lado_exterior", 0) or 0, "parede": w.get("id")})
    for o in casa.objetos_de("7.3"):  # a shutter -> the nearest window
        pts = [q for pc in o.get("pecas", []) for q in pc.get("b", [])]
        if not pts:
            continue
        cx, cy = sum(q[0] for q in pts) / len(pts), sum(q[1] for q in pts) / len(pts)
        js = [v for v in vaos if v["tipo"] != "porta" and not v["estore"]]
        if js:
            v = min(js, key=lambda v: math.dist(v["centro"], (cx, cy)))
            if math.dist(v["centro"], (cx, cy)) < 1.0:
                v["estore"] = True
    return vaos, fachada


def aberturas_salas(casa, salas, vaos=None):
    """Per room id: {"portas", "portas_ext", "janelas", "estores"} from the plan walls' openings (vaos_planta); and the
    facade length."""
    out = {s_["id"]: {"portas": 0, "portas_ext": 0, "janelas": 0, "estores": 0} for s_ in salas}
    vs, fachada = vaos_planta(casa, salas)
    for v in (vs if vaos is None else vaos):
        for i in v["salas"]:
            o = out[i]
            if v["tipo"] == "porta":
                o["portas"] += 1
                o["portas_ext"] += v["ext"]
            else:
                o["janelas"] += 1
                o["estores"] += v["estore"]
    return out, fachada


def pontos_eletricos(casa):
    """(rooms with their electrical points, exterior points, general points) by the JSON `mapa_eletricidade`; the
    focos on a regular grid of each ceiling (planta_eletrica.grelha_focos: the drawing and the tables agree)."""
    E = casa.S.get("mapa_eletricidade") or {}
    salas, _pe = salas_quantidades(casa)
    if not E or not salas:
        return [], {}, {}
    abt, fachada = aberturas_salas(casa, salas)
    for s_ in salas:
        r = next((r for r in E["regras"] if re.search(r["nomes"], s_["nome"].upper())), E["regras"][-1])
        s_["focos_m2"] = r["focos_m2"]
        s_["focos_pts"] = PE.grelha_focos(s_, r["focos_m2"])
        it = {"Focos": len(s_["focos_pts"])}
        it.update(r.get("fixos", {}))
        if abt[s_["id"]]["estores"]:
            it[E.get("estore", "Interruptor para estore")] = abt[s_["id"]]["estores"]
        s_["eletrico"], s_["aberturas"] = it, abt[s_["id"]]
    ex = E.get("exterior") or {}
    n_ext = ex.get("por_porta", 1) * sum(a["portas_ext"] for a in abt.values()) + \
        (round(fachada / ex["fachada_m"]) if ex.get("fachada_m") else 0)
    return salas, ({ex.get("item", "Ponto de luz na parede (exterior)"): n_ext} if n_ext else {}), dict(E.get("gerais", {}))


def _tabela_eletrica(pg, x, y_topo, y_min, larg, linhas_, inicio=0, titulo=None):
    """A narrow-font quantities table as C2503's (room headings bold, item and quantity, thin rules), from row inicio
    down to y_min: the next row index."""
    if titulo:
        pg.texto(x, y_topo, titulo, 2.0, PRETO, negrito=True, estreito=PE.EST)
        pg.linha(x, y_topo - 1.3, x + larg, y_topo - 1.3, 0.25, PRETO)
        y_topo -= 4.2
    y, i = y_topo, inicio
    while i < len(linhas_) and y > y_min:
        ln = linhas_[i]
        if isinstance(ln, str):
            if y - 2.7 < y_min:
                break
            y -= 0.5
            pg.texto(x + 0.4, y, ln, 1.75, PRETO, negrito=True, estreito=PE.EST)
            y -= 2.75
            i += 1
            continue
        pg.texto(x + 0.4, y, ln[0], 1.65, PE.TEXTO, estreito=PE.EST)
        pg.texto(x + larg - 0.4, y, ln[1], 1.65, PE.TEXTO, alinh="d", estreito=PE.EST)
        pg.linha(x, y - 0.9, x + larg, y - 0.9, 0.08, PE.TRAMA)
        y -= 2.6
        i += 1
    return i


def doc_eletricidade(casa, info, caminho):
    """Mapa de eletricidade as the company's electrical plan C2503 (Torres Vedras 'Esquema elétrico'): the plan with
    every point at its place (planta_eletrica: hatched walls, the C2503 symbols and colours, circuits), the quantities
    per room and in total, the notes and the full C2503 legend under the plan. Points and positions by the standard
    (JSON `mapa_eletricidade`, proposed from C2503) and placement rules: a proposal to confirm."""
    salas, ext, gerais = pontos_eletricos(casa)
    if not salas:
        return 0
    E = casa.S["mapa_eletricidade"]
    pl = ler_planta(casa) or {"paredes": []}
    vaos, _f = vaos_planta(casa, salas, pl)
    paredes = PE.paredes_desenho(pl)
    tot = {}
    for it in [s_["eletrico"] for s_ in salas] + [ext, gerais]:
        for k, v in it.items():
            tot[k] = tot.get(k, 0) + v
    ls = []
    for s_ in salas:
        ls += [s_["nome"]] + [[k, str(v)] for k, v in s_["eletrico"].items()]
    if ext:
        ls += ["EXTERIOR"] + [[k, str(v)] for k, v in ext.items()]
    if gerais:
        ls += ["GERAIS"] + [[k, str(v)] for k, v in gerais.items()]
    # the plan box: what the per-room table leaves (columns of 56 mm, 84 rows each)
    Y0, Y1 = 43.0, 288.0
    n_col = max(1, math.ceil((len(ls) * 2.62 + 6) / (Y1 - Y0 - 6)))
    larg_tab = 56.0
    w_tab = n_col * (larg_tab + 4) - 4
    V, e = vista_caixa(casa, 14, Y0 + 3, 351 - 14 - 14 - w_tab, Y1 - Y0 - 6, escalas=(50, 60, 75, 100, 125, 150, 200))
    xs_ = [p[0] for p in casa.contorno] or [w["a"] for w in paredes]
    w_pl = (max(xs_) - min(xs_)) * V.k
    x_tab = 352.0 - w_tab  # the table by the title block, the plan centred in what is left (outside lights round it)
    V.px0 = max(16.0, 5 + (x_tab - 12 - 5 - w_pl) / 2)
    V.lim = (6.0, Y0 + 2, x_tab - 6, Y1 - 2)  # the plan's paper area (outside items kept in it)
    pontos, ligs, obs = PE.distribuir(salas, ext, gerais, vaos, paredes, casa.cfg.get("bancadas", []), V, E)
    D = Documento(info, f"{info['obra']} - Mapa de eletricidade")

    def des(pg):
        PE.desenhar_planta(pg, V, salas, paredes, vaos, pontos, ligs, obs)
        i = _tabela_eletrica(pg, x_tab, Y1 - 1, Y0 + 2, larg_tab, ls, 0, "MAPA DE QUANTIDADES POR COMPARTIMENTO")
        xc = x_tab
        while i < len(ls):
            xc += larg_tab + 4
            i2 = _tabela_eletrica(pg, xc, Y1 - 5.2, Y0 + 2, larg_tab, ls, i)
            if i2 == i:
                break
            i = i2
        _tabela_eletrica(pg, 358, 286, 122, 50, [[k, str(v)] for k, v in tot.items()], 0, "MAPA DE QUANTIDADES TOTAL")
        notas = list(E.get("notas", [])) + [
            "Quantidades e posições propostas pelo padrão (a partir do esquema elétrico C2503) — a confirmar com o "
            "projeto de eletricidade."]
        PE.legenda(pg, 5.0, 5.0, 356.0, 41.0, notas)

    D.add("Mapa de eletricidade - Planta e quantidades por compartimento", e, (), des, ())
    return D.gravar(caminho)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--saida")
    ap.add_argument("--sem-reconstruir", action="store_true")
    ap.add_argument("--svg", action="store_true", help="also SVG previews of every sheet in the work folder")
    a = ap.parse_args()
    global SVG
    casa = Casa(a.config, reconstruir=not a.sem_reconstruir)
    if a.svg:
        SVG = casa.trab / "svg"
    doc = casa.cfg.get("documentos", {})
    projeto_dir = casa.base.parents[1] if casa.base.parent.name == "modelos" else casa.base
    saida = Path(a.saida) if a.saida else projeto_dir / "documentos"
    saida.mkdir(parents=True, exist_ok=True)
    hoje = datetime.date.today()
    info = {"obra": casa.obra, "projeto": doc.get("projeto", casa.cfg.get("nome", "")), "local": doc.get("local", ""),
            "data": hoje.strftime("%d/%m/%Y"),
            "revisoes": doc.get("revisoes") or [["A", hoje.strftime("%y/%m/%d"), "Gerado a partir do modelo (BOB)"]],
            "origem": "Gerado pelo BOB a partir do modelo"}
    pre = casa.obra.replace(" ", "_")
    n1 = doc_modulos(casa, info, saida / f"{pre}_Modulos.pdf")
    doc_cob = doc_cobertura_avista if casa.G["cobertura"].get("tipo") == "a_vista" else doc_cobertura
    n2 = doc_cob(casa, info, saida / f"{pre}_Cobertura.pdf")
    n3, linhas = doc_listagem(casa, info, saida / f"{pre}_Listagem_Material.pdf", saida / f"{pre}_Listagem_Material.csv")
    n4 = doc_quantidades(casa, info, saida / f"{pre}_Mapa_Quantidades.pdf")
    n5 = doc_eletricidade(casa, info, saida / f"{pre}_Mapa_Eletricidade.pdf")
    mad = [l for l in linhas if l[0] == "1"]
    print(f"DOCS_OK {saida}")
    print(f"  {pre}_Modulos.pdf: {n1} folhas; {pre}_Cobertura.pdf: {n2} folhas; {pre}_Listagem_Material.pdf: {n3} páginas")
    if n4:
        print(f"  {pre}_Mapa_Quantidades.pdf: {n4} folhas")
    if n5:
        print(f"  {pre}_Mapa_Eletricidade.pdf: {n5} folhas")
    print(f"  madeira da estrutura: {sum(l[3] for l in mad)} peças, {sum(l[4] for l in mad):.1f} m, {sum(l[6] for l in mad):.2f} m3")


if __name__ == "__main__":
    main()

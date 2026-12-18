"""Plan analysis on synthetic drawings with a known answer (no files): any colour, any wall style, any angle.

    python -m unittest ferramentas/planta/test_analisar.py      (from BOB/)

A 10 x 8 m house (outside walls 0,30, one inside wall 0,12 with a door, a window in the south wall), drawn at 1:100
on the sheet in several styles: poché, diagonal hatching, two lines only, black and grey only (no red anywhere),
with furniture, a dimension chain, text-like marks and floor stipple around; and the same house turned 30 degrees.
"""
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from ferramentas.planta import analisar as A  # noqa: E402

ESC = 100            # 1:100 -> 1 m = 10 sheet mm
OX, OY = 50.0, 150.0  # sheet mm of the house's SW outer corner (sheet y down)


def _sheet(x, y, rot=0.0):
    """Model metres (y up, origin the house's SW outer corner) -> sheet mm (y down), turned by rot degrees."""
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    xr, yr = x * c - y * s, x * s + y * c
    return (OX + xr * 1000 / ESC, OY - yr * 1000 / ESC)


def _faixa(x0, y0, x1, y1, esp, lado=0):
    """The rectangle of a wall from (x0,y0) to (x1,y1) (axis-aligned) of thickness esp."""
    if y0 == y1:
        return [(x0, y0 - esp / 2), (x1, y0 - esp / 2), (x1, y0 + esp / 2), (x0, y0 + esp / 2)]
    return [(x0 - esp / 2, y0), (x0 + esp / 2, y0), (x0 + esp / 2, y1), (x0 - esp / 2, y1)]


def casa(estilo="poche", rot=0.0, cor="#000000", norte=((0, 10),), oeste=True, janelas_norte=(), portas_norte=(),
         batentes=False, padieira=False):
    """Paths of the test house. Walls as centre lines with openings cut: [(x0, y0, x1, y1, esp)]. `norte`: the solid
    pieces of the north wall (x from, x to); oeste=False leaves the west wall out (a glazed side drawn apart);
    janelas_norte: windows (x from, x to) in the north wall drawn as architects draw them in a hatched wall: the faces
    run on across (lintel), the hatching stops, jamb lines across the wall and two glazing lines inside it; batentes:
    each with its sash's swing dashed inside the room; portas_norte: doors drawn the same way but with one frame line
    inside the wall (4 cm from the inner face) and the leaf open with its swing dotted; padieira: the wall's inner face
    runs on across those doors, for walls whose openings are gaps between pieces (norte)."""
    E, I = 0.30, 0.12
    h = E / 2
    paredes = [
        (0, h, 4.0, h, E), (5.2, h, 10, h, E),            # south: window 4,0–5,2 m
        *[(a, 8 - h, b, 8 - h, E) for a, b in norte],     # north
        *([(h, h, h, 8 - h, E)] if oeste else []), (10 - h, h, 10 - h, 8 - h, E),  # west, east
        (6.0, E, 6.0, 3.0, I), (6.0, 3.9, 6.0, 8 - E, I),     # inside, door 3,0–3,9 m
    ]
    P = []

    def linha(pts, cor_=cor, sw=0.25):
        P.append({"fill": None, "stroke": cor_, "sw": sw, "subs": [([_sheet(x, y, rot) for x, y in pts], False)]})

    def cheio(pts, cor_="#808080"):
        P.append({"fill": cor_, "stroke": None, "sw": 0, "subs": [([_sheet(x, y, rot) for x, y in pts] + [_sheet(*pts[0], rot)], True)]})

    for x0, y0, x1, y1, esp in paredes:
        q = _faixa(x0, y0, x1, y1, esp)
        if y0 == y1:   # faces
            linha([(x0, y0 - esp / 2), (x1, y0 - esp / 2)])
            linha([(x0, y0 + esp / 2), (x1, y0 + esp / 2)])
        else:
            linha([(x0 - esp / 2, y0), (x0 - esp / 2, y1)])
            linha([(x0 + esp / 2, y0), (x0 + esp / 2, y1)])
        if estilo == "poche":
            cheio(q)
        elif estilo == "tracejado":   # 45 degree hatching every 4 cm across the band
            L = max(abs(x1 - x0), abs(y1 - y0))
            k = 0.0
            while k < L:            # clipped to the wall piece, up to its ends (as drawn: the hatching fills the wall)
                f = min(1.0, (L - k) / esp)
                if y0 == y1 and y0 == 8 - h and any(x0 + k < j1 and x0 + k + esp * f > j0
                                                    for j0, j1 in tuple(janelas_norte) + tuple(portas_norte)):
                    k += 0.04
                    continue
                if y0 == y1:
                    linha([(x0 + k, y0 - esp / 2), (x0 + k + esp * f, y0 - esp / 2 + esp * f)], "#909090", 0.0)
                else:
                    linha([(x0 - esp / 2, y0 + k), (x0 - esp / 2 + esp * f, y0 + k + esp * f)], "#909090", 0.0)
                k += 0.04
    # jambs
    for x in (4.0, 5.2):
        linha([(x, 0), (x, E)])
    def arco_tracejado(x, y, r, passo=6):     # a quarter swing into the room from the jamb at (x, y), in dashes
        for a0 in range(0, 90, 2 * passo):
            linha([(x + r * math.cos(math.radians(t)), y - r * math.sin(math.radians(t))) for t in (a0, a0 + passo)],
                  "#606060", 0.1)
    for j0, j1 in janelas_norte:
        for x in (j0, j1):
            linha([(x, 8 - E), (x, 8)])
        for yy in (8 - h - 0.02, 8 - h + 0.02):
            linha([(j0, yy), (j1, yy)], "#606060", 0.1)
        if batentes:
            arco_tracejado(j0, 8 - E, j1 - j0)
    for j0, j1 in portas_norte:
        for x in (j0, j1):
            linha([(x, 8 - E), (x, 8)])
        linha([(j0, 8 - E + 0.04), (j1, 8 - E + 0.04)], "#606060", 0.1)      # the frame
        for k in range(0, 9):                                                # the leaf, open, dotted
            linha([(j0, 8 - E - k * (j1 - j0) / 9), (j0, 8 - E - (k + 0.5) * (j1 - j0) / 9)], "#606060", 0.1)
        arco_tracejado(j0, 8 - E, j1 - j0, passo=3)
        if padieira:
            linha([(j0, 8 - E), (j1, 8 - E)])
    for y in (3.0, 3.9):
        linha([(6.0 - I / 2, y), (6.0 + I / 2, y)])
    # window: two glazing lines inside the south wall
    for yy in (0.13, 0.17):
        linha([(4.0, yy), (5.2, yy)], "#606060", 0.1)
    # door: leaf and swing (quarter circle centred on the jamb)
    linha([(6.0 + I / 2, 3.0), (6.0 + I / 2 + 0.9, 3.0)])
    linha([(6.0 + I / 2 + 0.9 * math.cos(math.radians(a)), 3.0 + 0.9 * math.sin(math.radians(a))) for a in range(0, 91, 5)],
          "#606060", 0.1)
    # the entrance door's swing (east wall, 4,0–4,9 m; the wall itself is drawn closed: a second arc for the scale)
    linha([(10 - E + 0.9 * math.cos(math.radians(a)) * -1, 4.0 + 0.9 * math.sin(math.radians(a))) for a in range(0, 91, 5)],
          "#606060", 0.1)
    # distractors: furniture (a bed, a table), a dimension chain under the house, text-like marks, floor stipple
    linha([(1.0, 1.0), (2.6, 1.0), (2.6, 3.0), (1.0, 3.0), (1.0, 1.0)])
    linha([(7.0, 5.0), (8.6, 5.0), (8.6, 5.9), (7.0, 5.9), (7.0, 5.0)])
    linha([(0, -0.8), (10, -0.8)])
    for x in (0, 4.0, 5.2, 10):
        linha([(x, -0.9), (x, -0.5)])
    for k in range(6):
        linha([(2.0 + 0.1 * k, 6.0), (2.05 + 0.1 * k, 6.1), (2.1 + 0.1 * k, 6.0)])
    for i in range(40):
        for j in range(30):
            x, y = 0.4 + i * 0.23, 0.4 + j * 0.24
            if x < 9.6 and y < 7.6:
                linha([(x, y), (x + 0.02, y)], "#A0A0A0", 0.0)
    return P


REGIAO = (OX - 15, OY - 95, OX + 115, OY + 15)


def a_tracejado(paths, traco=0.6, folga=0.3):
    """Every stroked line plotted as dashes in one path (AutoCAD linetypes, even for lines that look solid):
    `traco` mm dashes `folga` mm apart, the last one reaching the line's end."""
    out = []
    for p in paths:
        if not p["stroke"] or p["fill"]:
            out.append(p)
            continue
        subs = []
        for pts, cl in p["subs"]:
            for a, b in zip(pts, pts[1:]):
                L = math.hypot(b[0] - a[0], b[1] - a[1])
                t = 0.0
                while t < L - 1e-9:
                    t1 = L if L - (t + traco) < folga + traco / 2 else t + traco
                    subs.append(([(a[0] + (b[0] - a[0]) * t / L, a[1] + (b[1] - a[1]) * t / L),
                                  (a[0] + (b[0] - a[0]) * t1 / L, a[1] + (b[1] - a[1]) * t1 / L)], False))
                    t = t1 + folga
        out.append(dict(p, subs=subs))
    return out


class TestAnalisar(unittest.TestCase):
    def verifica(self, doc, nome):
        self.assertIsNotNone(doc, nome)
        ps = doc["paredes"]
        ext = [p for p in ps if p["exterior"]]
        cont = (doc.get("eixos") or doc)["contorno"]    # in the house's own axes (a turned house's box is bigger)
        L, D = cont[1], cont[3]
        self.assertAlmostEqual(max(L, D), 10.0, delta=0.1, msg=f"{nome}: {L} x {D}")
        self.assertAlmostEqual(min(L, D), 8.0, delta=0.1, msg=f"{nome}: {L} x {D}")
        self.assertGreaterEqual(len(ext), 4, nome)
        for p in ext:
            self.assertAlmostEqual(p["espessura"], 0.30, delta=0.04, msg=nome)
        dentro = [p for p in ps if not p["exterior"]]
        self.assertTrue(any(abs(p["espessura"] - 0.12) <= 0.03 for p in dentro), f"{nome}: inside wall")
        tipos = sorted((o["tipo"], round(o["t1"] - o["t0"], 2)) for p in ps for o in p["aberturas"])
        # windows in hatched walls are measured where the hatching stops: ±0,2 m for now
        tol = 0.25 if nome == "tracejado" else 0.06
        self.assertTrue(any(t_ == "janela" and abs(l_ - 1.2) <= tol for t_, l_ in tipos), f"{nome}: {tipos}")
        self.assertTrue(any(t_ == "porta" and abs(l_ - 0.9) <= 0.06 for t_, l_ in tipos), f"{nome}: {tipos}")
        areas = sorted(d["area"] for d in doc["divisoes"])
        self.assertEqual(len(areas), 2, f"{nome}: {areas}")
        self.assertAlmostEqual(sum(areas), (10 - 0.6) * (8 - 0.6) - 0.12 * (8 - 0.6), delta=2.5, msg=nome)

    def test_estilos_de_parede(self):
        for estilo in ("poche", "tracejado", "duas_linhas"):
            with self.subTest(estilo=estilo):
                self.verifica(A.analisar(casa(estilo), REGIAO, ESC), estilo)

    def test_linhas_a_tracejado(self):
        # Vila Real 2026-12-10: every face plotted as 0,6 mm dashes; each piece alone is below the texture limit
        self.verifica(A.analisar(a_tracejado(casa("poche")), REGIAO, ESC), "a tracejado")

    def test_sem_vermelho_cinzento(self):
        self.verifica(A.analisar(casa("poche", cor="#7F7F7F"), REGIAO, ESC), "cinzento")

    def test_rodada_30_graus(self):
        reg = (OX - 60, OY - 120, OX + 110, OY + 15)
        doc = A.analisar(casa("poche", rot=30), reg, ESC)
        self.verifica(doc, "rodada")
        self.assertIsNotNone(doc.get("eixos"))
        self.assertAlmostEqual(doc["eixos"]["rotacao_graus"] % 90, 30, delta=1)

    def test_escala_deduzida(self):
        doc = A.melhor(casa("poche"), REGIAO, esp_mm=3.0)
        self.assertIsNotNone(doc)
        self.assertEqual(doc["escala"], ESC)

    def test_formato_em_eixos(self):
        e = A.analisar(casa("poche"), REGIAO, ESC)["eixos"]
        self.assertEqual({p["eixo"] for p in e["paredes"]}, {"x", "y"})
        ext = [p for p in e["paredes"] if p["exterior"]]
        self.assertTrue(all(p["lado_exterior"] in (1, -1) for p in ext))
        # the south wall: outside below it (-c side)
        sul = min((p for p in ext if p["eixo"] == "x"), key=lambda p: p["c"])
        self.assertEqual(sul["lado_exterior"], -1)


def com_pergola(paths, n=9):
    """A pergola against the east wall: its beams (14 cm x 4 m, solid, 40 cm apart) run out from the wall: solid bands
    that touch the house and look like walls one by one (Fernão Ferro 2026-12-17: read as walls, the house grew by
    the pergola)."""
    out = list(paths)
    for k in range(n):
        y = 1.2 + 0.4 * k
        pts = [(10.0, y), (14.0, y), (14.0, y + 0.14), (10.0, y + 0.14)]
        out.append({"fill": "#808080", "stroke": None, "sw": 0, "subs": [([_sheet(*q) for q in pts] + [_sheet(*pts[0])], True)]})
    return out


def em_triangulos_abertos(paths):
    """Every filled quadrilateral split into two open 3-point figures, as some DWFx exports draw poché, and no face
    lines over it (Ribamar 2026-12-17: every black wall was lost)."""
    out = []
    for i, p in enumerate(paths):
        if not p["fill"]:
            if not any(q["fill"] for q in paths[i + 1:i + 3]):     # a wall's face lines come just before its fill
                out.append(p)
            continue
        subs = []
        for pts, _cl in p["subs"]:
            q = pts[:-1] if pts[0] == pts[-1] else pts
            if len(q) == 4:
                subs += [([q[0], q[1], q[2]], False), ([q[0], q[2], q[3]], False)]
            else:
                subs.append((pts, False))
        out.append(dict(p, subs=subs))
    return out


def no_lote(paths):
    """The house inside its plot: a 46 x 40 m boundary, terrain contour lines and a path across it."""
    out = list(paths)

    def linha(pts, sw=0.18):
        out.append({"fill": None, "stroke": "#000000", "sw": sw, "subs": [([_sheet(x, y) for x, y in pts], False)]})
    linha([(-12, -14), (34, -14), (34, 26), (-12, 26), (-12, -14)], 0.35)
    for k in range(6):
        linha([(-12 + t, -10 + 6.5 * k + math.sin(t / 3.0) * 1.2) for t in range(0, 47)])
    linha([(-12, 9.0), (-1.5, 9.0), (-1.5, 4.0)])
    linha([(-12, 10.2), (-0.3, 10.2), (-0.3, 4.0)])
    return out


def vidro(paths, x0, y0, x1, y1):
    """Glazing along a line (model metres): two panes as thin closed outlines 3 cm wide, as architects draw them."""
    out = list(paths)
    vertical = x0 == x1
    for d in (-0.05, 0.02):
        if vertical:
            pts = [(x0 + d, y0), (x0 + d + 0.03, y0), (x0 + d + 0.03, y1), (x0 + d, y1), (x0 + d, y0)]
        else:
            pts = [(x0, y0 + d), (x1, y0 + d), (x1, y0 + d + 0.03), (x0, y0 + d + 0.03), (x0, y0 + d)]
        out.append({"fill": None, "stroke": "#003FFF", "sw": 0.0, "subs": [([_sheet(*q) for q in pts], True)]})
    return out


def pilar(paths, x, y, lado=0.25):
    """A solid column (poché square) centred on (x, y)."""
    pts = [(x - lado / 2, y - lado / 2), (x + lado / 2, y - lado / 2), (x + lado / 2, y + lado / 2), (x - lado / 2, y + lado / 2)]
    return list(paths) + [{"fill": "#000000", "stroke": None, "sw": 0, "subs": [([_sheet(*q) for q in pts] + [_sheet(*pts[0])], True)]}]


def poche_em_leque(paths, x0, x1, y, esp=0.30, passo=0.3, a=0.8, b=0.8):
    """The poché of a wall drawn as triangles: small 45 degree ones over the first `a` and last `b` metres (their shared
    edges look like hatching there), two big ones between (Ribamar 2026-12-17: the fireplace wall read as an opening
    between the hatched-looking ends)."""
    out = list(paths)

    def tri(p, q, r):
        out.append({"fill": "#000000", "stroke": None, "sw": 0, "subs": [([_sheet(*p), _sheet(*q), _sheet(*r), _sheet(*p)], True)]})
    lo, hi = y - esp / 2, y + esp / 2
    for xa, xb in ((x0, x0 + a), (x1 - b, x1)):
        k = xa
        while k < xb - 1e-9:
            k1 = min(xb, k + passo)
            tri((k, lo), (k1, lo), (k1, hi))
            tri((k, lo), (k1, hi), (k, hi))
            k = k1
    tri((x0 + a, lo), (x1 - b, lo), (x1 - b, hi))
    tri((x0 + a, lo), (x1 - b, hi), (x0 + a, hi))
    return out


class TestLeituraDificil(unittest.TestCase):
    """Drawings that failed in the generator (2026-12-17), rebuilt with synthetic houses."""

    def test_pergola_encostada_fica_fora(self):
        # a guard for the stripes filter: the beams stay out and the wall they touch stays in
        doc = A.analisar(com_pergola(casa("poche")), (OX - 15, OY - 95, OX + 165, OY + 15), ESC)
        TestAnalisar.verifica(self, doc, "pérgola")

    def test_poche_em_triangulos_abertos(self):
        TestAnalisar.verifica(self, A.analisar(em_triangulos_abertos(casa("poche")), REGIAO, ESC), "triângulos")

    def test_casa_dentro_do_lote(self):
        ps = no_lote(casa("poche"))
        reg = (_sheet(-13, 27)[0], _sheet(-13, 27)[1], _sheet(35, -15)[0], _sheet(35, -15)[1])
        caixa = A.casa_na_regiao(ps, reg, ESC)
        self.assertIsNotNone(caixa)
        x0, y0 = _sheet(0, 8)
        x1, y1 = _sheet(10, 0)
        self.assertTrue(caixa[0] <= x0 and caixa[1] <= y0 and caixa[2] >= x1 and caixa[3] >= y1, caixa)
        self.assertLess(max(caixa[2] - caixa[0], caixa[3] - caixa[1]) * ESC / 1000, 20.0, caixa)
        TestAnalisar.verifica(self, A.analisar(ps, caixa, ESC), "no lote")

    def _vaos_norte(self, doc):
        e = doc["eixos"]
        norte = max((p for p in e["paredes"] if p["eixo"] == "x" and p["exterior"]), key=lambda p: p["c"])
        return norte, sorted((round(o["s0"], 2), round(o["s1"], 2), o["tipo"], bool(o.get("duvida"))) for o in norte["aberturas"])

    def test_fachada_envidracada_com_pilar(self):
        # Ribamar 2026-12-17: a 6 m glazed side between two walls, with a column in it: no wall drawn there, so the
        # outside ran into the room and the outline never closed
        ps = pilar(vidro(casa("poche", norte=((0, 2.0), (8.0, 10))), 2.0, 8 - 0.15, 8.0, 8 - 0.15), 5.0, 8 - 0.15)
        doc = A.analisar(ps, REGIAO, ESC)
        TestAnalisar.verifica(self, doc, "fachada envidraçada")
        norte, vaos = self._vaos_norte(doc)
        self.assertGreaterEqual(norte["s1"] - norte["s0"], 9.9, norte)
        # glazing either side of the column
        self.assertEqual(len(vaos), 2, vaos)
        self.assertTrue(all(t in ("janela", "correr") for _a, _b, t, _d in vaos), vaos)
        self.assertAlmostEqual(vaos[0][1], 4.875, delta=0.15, msg=vaos)
        self.assertAlmostEqual(vaos[1][0], 5.125, delta=0.15, msg=vaos)

    def test_lado_envidracado_de_canto(self):
        # Ribamar 2026-12-17: a room glazed from the south wall's corner to the north wall's: no wall to carry on
        ps = vidro(casa("poche", oeste=False), 0.15, 0.0, 0.15, 8.0)
        doc = A.analisar(ps, REGIAO, ESC)
        TestAnalisar.verifica(self, doc, "lado envidraçado")
        oeste = min((p for p in doc["eixos"]["paredes"] if p["eixo"] == "y"), key=lambda p: p["c"])
        self.assertTrue(oeste["exterior"])
        self.assertGreaterEqual(sum(o["s1"] - o["s0"] for o in oeste["aberturas"]), 6.5, oeste["aberturas"])
        self.assertTrue(all(oeste["s0"] <= o["s0"] < o["s1"] <= oeste["s1"] for o in oeste["aberturas"]), oeste)

    def test_poche_com_arestas_so_nas_pontas(self):
        # a solid wall whose fill triangles look like hatching only at its ends is not an opening between them
        ps = poche_em_leque(casa("poche", norte=()), 0.0, 10.0, 8 - 0.15, a=3.5, b=3.5)
        doc = A.analisar(ps, REGIAO, ESC)
        TestAnalisar.verifica(self, doc, "poché em leque")
        _norte, vaos = self._vaos_norte(doc)
        self.assertEqual(vaos, [], vaos)

    def test_muro_continua_da_fachada(self):
        # Gaia 2026-12-17: the south facade drawn on as the plot wall for 8 m: the house read 18 m long instead of 10
        ps = casa("poche")
        ps.append({"fill": "#000000", "stroke": None, "sw": 0,
                   "subs": [([_sheet(-8.0, 0.0), _sheet(0.0, 0.0), _sheet(0.0, 0.3), _sheet(-8.0, 0.3), _sheet(-8.0, 0.0)], True)]})
        doc = A.analisar(ps, (OX - 95, OY - 95, OX + 115, OY + 15), ESC)
        TestAnalisar.verifica(self, doc, "muro")

    def test_janela_pequena_em_parede_tracejada(self):
        # Sobral 2026-12-18: a 0,40 m window (a bathroom's) in a hatched facade was found or lost depending on where
        # the pixels fell: the hatching's break was measured in 5 cm steps (this one read as 0,50 m)
        for larg in (0.40, 0.35):
            with self.subTest(larg=larg):
                doc = A.analisar(casa("tracejado", janelas_norte=((7.0, 7.0 + larg),)), REGIAO, ESC)
                TestAnalisar.verifica(self, doc, "tracejado")
                _norte, vaos = self._vaos_norte(doc)
                self.assertTrue(any(t == "janela" and abs(a - 7.0) <= 0.05 and abs(b - (7.0 + larg)) <= 0.05
                                    for a, b, t, _d in vaos), vaos)

    def test_cobertura_textura_parede_fina(self):
        # a wall too thin for texture: no runs and no marks, in both forms (Vila Real 2026-12-18: the pair form
        # returned a bare [] and the whole plan was lost to a ValueError)
        P = A.Plano(1.0, 0.0, 0.0)
        w = {"th": 0.0, "c": 0.0, "s0": 0.0, "s1": 2.0, "esp": 0.05}
        self.assertEqual(A._cobertura_textura(P, w, []), [])
        self.assertEqual(A._cobertura_textura(P, w, [], com_marcas=True), ([], []))

    def test_porta_com_padieira(self):
        # Sobral 2026-12-18: a door between two wall pieces, a face of the wall running on across it and its frame drawn
        # 4 cm inside, its swing dashed, was read as a window (two lines along it); a window so drawn with a straight
        # line leaving its jamb (a paving line, Ribamar) stays a window
        pecas = ((0, 7.0), (7.9, 10))
        doc = A.analisar(casa(norte=pecas, portas_norte=((7.0, 7.9),), padieira=True), REGIAO, ESC)
        _norte, vaos = self._vaos_norte(doc)
        self.assertTrue(any(t == "porta" and abs(a - 7.0) <= 0.05 and abs(b - 7.9) <= 0.05 for a, b, t, _d in vaos), vaos)
        P = casa(norte=pecas)
        for yy in (8 - 0.30, 8 - 0.30 + 0.04):   # the inner face and the frame across the gap
            P.append({"fill": None, "stroke": "#000000", "sw": 0.25, "subs": [([_sheet(7.0, yy, 0), _sheet(7.9, yy, 0)], False)]})
        P.append({"fill": None, "stroke": "#000000", "sw": 0.25,          # a line leaving the jamb outwards, 0,8 m
                  "subs": [([_sheet(7.0, 8, 0), _sheet(7.0 + 0.57, 8 + 0.57, 0)], False)]})
        doc = A.analisar(P, REGIAO, ESC)
        _norte, vaos = self._vaos_norte(doc)
        self.assertTrue(any(t == "janela" and abs(a - 7.0) <= 0.05 and abs(b - 7.9) <= 0.05 for a, b, t, _d in vaos), vaos)

    def test_arco_continuo(self):
        # Ribamar 2026-12-18: points on the ring only at 0–8° and 89° (lines along and across the wall) are no swing;
        # a dotted quarter is
        class Pontos:
            def __init__(self, angs):
                self.p = [(math.cos(math.radians(g)), math.sin(math.radians(g))) for g in angs]

            def perto(self, x, y, r):
                return self.p
        falso = Pontos([0, 0, 0, 2, 2, 5, 5, 6, 7, 7, 8, 8, 89, 89])
        arco = Pontos(range(0, 91, 4))
        self.assertGreater(A._arco_quadrante(falso, 0, 0, 1, 0, 0, 1, 1.0), 0)
        self.assertEqual(A._arco_quadrante(falso, 0, 0, 1, 0, 0, 1, 1.0, cobertura=0.6), 0)
        self.assertGreater(A._arco_quadrante(arco, 0, 0, 1, 0, 0, 1, 1.0, cobertura=0.6), 0)

    def test_porta_com_aro_e_janela_com_batente(self):
        # Gaia 2026-12-18: a door with its frame drawn inside the wall and its swing dotted was read as a window;
        # Sobral: windows drawn closed (glazing inside the wall) with their sashes' swings dashed stay windows
        doc = A.analisar(casa("tracejado", janelas_norte=((2.0, 3.0),), portas_norte=((7.0, 7.9),), batentes=True),
                         REGIAO, ESC)
        TestAnalisar.verifica(self, doc, "tracejado")
        _norte, vaos = self._vaos_norte(doc)
        self.assertTrue(any(t == "janela" and abs(a - 2.0) <= 0.05 and abs(b - 3.0) <= 0.05 for a, b, t, _d in vaos), vaos)
        self.assertTrue(any(t == "porta" and abs(a - 7.0) <= 0.05 and abs(b - 7.9) <= 0.05 for a, b, t, _d in vaos), vaos)

    def test_parede_em_camadas(self):
        # Sobral 2026-12-17: a 0,25 m facade drawn as two hatched layers, read as two walls side by side (0,15 m
        # outside, 0,10 m inside); the outer one was then dropped as a site wall
        fora = {"th": 0.0, "c": -3.014, "esp": 0.152, "trocos": [(-5.06, 4.80)]}
        dentro = {"th": 0.0, "c": -2.889, "esp": 0.097, "trocos": [(-4.59, -3.71), (-2.20, 0.68), (1.81, 4.61)]}
        armario = {"th": 0.0, "c": -2.54, "esp": 0.60, "trocos": [(-1.0, 1.0)]}      # a wardrobe against the inside
        longe = {"th": 0.0, "c": -3.40, "esp": 0.15, "trocos": [(-5.0, 4.8)]}        # a path 0,25 m off the facade
        ws = A._camadas([dentro, fora, armario, longe])
        self.assertEqual(len(ws), 3, ws)
        w = ws[0]
        self.assertAlmostEqual(w["esp"], 0.25, delta=0.01)
        self.assertAlmostEqual(w["c"], -2.965, delta=0.01)
        self.assertEqual(w["trocos"], [(-5.06, 4.80)])


if __name__ == "__main__":
    unittest.main()

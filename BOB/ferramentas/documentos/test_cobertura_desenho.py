"""The roof plan read from the drawing (user 2026-12-15: «número de águas e orientação das mesmas» always the drawing's).
Synthetic sheets only (no client drawing in the repo)."""
import json
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from ferramentas.configurador import para_construtor as PC  # noqa: E402
from ferramentas.documentos import cobertura_desenho as CD  # noqa: E402

# an L with a 2,6 x 1,5 courtyard cut into the south side (the shape of 2026-12-15)
CONT = [[0.0, 11.606], [3.73, 11.606], [3.73, 6.005], [0.938, 6.005], [0.938, 0.0], [5.083, 0.0], [5.083, 1.5],
        [7.659, 1.5], [7.659, 0.0], [10.992, 0.0], [10.992, 14.1], [0.0, 14.1]]


class _Folha:
    """A fake leitor.Dwfx with one sheet: the roof plan at 1:200, turned 40°, with hatching, a ridge and two marks."""

    def __init__(self, cont, ridge_y, marcas, ang=40.0, esc=200, origem=(150.0, 150.0)):
        k, a = 1000.0 / esc, math.radians(ang)
        self.pages = [None]

        def T(x, y):
            u, v = x * k, -y * k
            return (origem[0] + u * math.cos(a) - v * math.sin(a), origem[1] + u * math.sin(a) + v * math.cos(a))

        def V(dx, dy):
            u, v = dx, -dy
            return (u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a))
        P = []
        n = len(cont)
        for i in range(n):  # the parapet: thick lines
            P.append({"fill": None, "stroke": "#000000", "sw": 0.19, "subs": [([T(*cont[i]), T(*cont[(i + 1) % n])], False)]})
        y = 0.1
        while y < 14.1:  # slope hatching, thin, along the fall (Y)
            P.append({"fill": None, "stroke": "#DBDBDB", "sw": 0.0, "subs": [([T(0.2 + y % 10, 0.1), T(0.2 + y % 10, 13.9)], False)]})
            y += 0.25
        P.append({"fill": None, "stroke": "#808080", "sw": 0.0, "subs": [([T(3.73, ridge_y), T(10.992, ridge_y)], False)]})
        self.g = []
        for (x, y_), (dx, dy) in marcas:  # an isosceles right triangle, apex down the slope, "8%" beside it
            c = T(x, y_)
            f = V(dx, dy)
            f = (f[0] / math.hypot(*f), f[1] / math.hypot(*f))
            p = (-f[1], f[0])
            ap = (c[0] + 0.5 * f[0], c[1] + 0.5 * f[1])
            b1 = (c[0] - 0.25 * f[0] + 0.75 * p[0], c[1] - 0.25 * f[1] + 0.75 * p[1])
            b2 = (c[0] - 0.25 * f[0] - 0.75 * p[0], c[1] - 0.25 * f[1] - 0.75 * p[1])
            P.append({"fill": "#00040F", "stroke": None, "sw": 0.0, "subs": [([ap, b1, b2], False)]})
            self.g.append((c[0] + 1.5, c[1] + 1.0, -40, 1.1, "8%"))
        self.P = P

    def paths(self, folha, curvas=False):
        return self.P

    def glyphs(self, folha):
        return self.g


class TestLeitura(unittest.TestCase):
    def test_duas_aguas_e_cumeeira(self):
        d = _Folha(CONT, 5.68, [((6.7, 3.5), (0, -1)), ((6.7, 9.9), (0, 1))])
        r = CD.ler(d, [1], CONT, {1: "Implantação e Cobertura"})
        self.assertIsNotNone(r)
        self.assertEqual(r["escala"], 200)
        self.assertEqual(sorted(tuple(a["cai"]) for a in r["aguas"]), [(0, -1), (0, 1)])
        self.assertEqual(r["inclinacao_pct"], 8.0)
        self.assertEqual(r["cumeeira"]["eixo"], "x")
        self.assertAlmostEqual(r["cumeeira"]["pos"], 5.68, delta=0.03)

    def test_sem_marcas(self):
        d = _Folha(CONT, 5.68, [])
        self.assertIsNone(CD.ler(d, [1], CONT, {}))


class TestConstrucao(unittest.TestCase):
    S = json.loads((Path(PC.__file__).resolve().parents[1] / "modelo" / "sistema_construtivo.json").read_text(encoding="utf-8"))

    def casa(self, aguas, cumeeira=None):
        dz = {"aguas": aguas, "inclinacao_pct": 8.0}
        if cumeeira:
            dz["cumeeira"] = cumeeira
        return {"base": {"contorno": CONT}, "cobertura": {"tipo": "escondida", "desenho": dz}}

    def test_patio_fica_patio(self):
        # each piece of a strip falls away from the ridge; the courtyard keeps its own gutter (no wall across it)
        c = self.casa([{"ponto": [6.7, 3.5], "cai": [0, -1], "pct": 8}, {"ponto": [6.7, 9.9], "cai": [0, 1], "pct": 8}],
                      {"eixo": "x", "pos": 5.68})
        notas = []
        cob = PC.cobertura_do_desenho(c, CONT, 14.1, notas, self.S)
        self.assertEqual(cob["cumeeira_y"], 5.68)
        self.assertNotIn("uma_agua", cob)
        sul = {tuple(a["x"]): a for a in cob["aguas"] if a["lado"] == "S"}
        self.assertEqual(sul[(5.083, 7.659)]["y_fim"], 1.5)          # the courtyard's gutter
        self.assertEqual(sul[(0.938, 3.73)].get("y_topo"), 6.005)     # under the recess: up to its high wall
        norte = [a for a in cob["aguas"] if a["lado"] == "N"]
        self.assertTrue(any(a.get("y_topo") == 11.606 for a in norte))  # over the recess: from its wall
        self.assertFalse(any(a["x"] == [0.938, 3.73] for a in norte))   # no slope of a few cm past the ridge
        self.assertEqual(cob["inclinacao_pct"], 8.0)

    def test_rodar_leva_a_cobertura(self):
        c = self.casa([{"ponto": [2.0, 7.0], "cai": [1, 0], "pct": 8}], {"eixo": "y", "pos": 5.0})
        r = PC.rodar(c)
        dz = r["cobertura"]["desenho"]
        self.assertEqual(dz["aguas"][0]["cai"], [0, 1])
        self.assertEqual(dz["cumeeira"], {"eixo": "x", "pos": 5.0})
        self.assertEqual(dz["aguas"][0]["ponto"], [round(14.1 - 7.0, 4), 2.0])


class TestFolhasCobertura(unittest.TestCase):
    """Cutting plan of the lameladas from bars and the panels to cut (Cobertura sheets, as the company's D2503)."""

    def setUp(self):
        from ferramentas.documentos import gerar as G
        self.G = G

    def test_barra_mais_curta_que_serve(self):
        # the supplier's bars 8 and 13,5 m (user 2026-12-15): an 8,5 m lamelada does not fit 8 m, so it comes out of
        # a 13,5 m bar with 5 m waste, as D2503 sheet 1; a 7,9 m one out of an 8 m bar
        b = self.G.barras_corte([8.5, 7.9], [8.0, 13.5])
        self.assertEqual([(st, pcs) for st, pcs, _s in b], [(13.5, [8.5]), (8.0, [7.9])])
        self.assertAlmostEqual(sum(s for *_r, s in b), 5.0 + 0.1, places=6)

    def test_lamelada_partida_partilha_barra(self):
        # a lamelada split on a wall (5,90 + 5,91): both halves come out of one 13,5 m bar (1,69 waste, not two 8 m)
        b = self.G.barras_corte([5.90, 5.91, 8.27], [8.0, 13.5])
        self.assertEqual(len(b), 2)
        self.assertIn((13.5, [5.91, 5.90]), [(st, pcs) for st, pcs, _s in b])

    def test_barras_de_8_sem_desperdicio(self):
        # 6,5 + 1,5 fill an 8 m bar exactly: two 8 m bars, no waste (packing the 13,5 m bars first gave
        # 6,5 + 6,5 in a 13,5 and 1,5 + 1,5 in an 8: 5,5 m waste)
        b = self.G.barras_corte([6.5, 6.5, 1.5, 1.5], [8.0, 13.5])
        self.assertEqual(sorted(st for st, *_r in b), [8.0, 8.0])
        self.assertAlmostEqual(sum(s for *_r, s in b), 0.0, places=6)
        self.assertEqual(sorted(c for _st, pcs, _s in b for c in pcs), [1.5, 1.5, 6.5, 6.5])  # every piece once

    def test_faixas_de_painel(self):
        # 0,503 + 0,497 fit one 1,00 m panel; 0,28 needs another: 2 panels to cut (3 at most, one per strip)
        self.assertEqual(len(self.G.faixas_corte([0.503, 0.497, 0.28], 1.0)), 2)
        self.assertEqual(self.G.faixas_corte([], 1.0), [])


if __name__ == "__main__":
    unittest.main()

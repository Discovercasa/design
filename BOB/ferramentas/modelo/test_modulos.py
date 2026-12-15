"""Module rules (user 2026-12-14, «MÓDULOS – CORREÇÕES A FAZER») on small synthetic walls, no files:

    python -m unittest ferramentas/modelo/test_modulos.py      (from BOB/)

1 no module over 2,55 m, except a site-built stretch round an opening that needs it; 2 a stud on every OSB joint;
3 bottom and top plates over the whole module, studs = height - 0,07; 4 studs equally spaced, 0,40-0,50 clear;
5 every 11x7,5 shows its 7,5 face in elevation.
"""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from ferramentas.modelo.divisor_modulos import dividir, parametros  # noqa: E402
from ferramentas.modelo.estrutura_dc import emoldurar, n_intermedios  # noqa: E402

S = json.load(open(Path(__file__).resolve().parent / "sistema_construtivo.json", encoding="utf-8"))
E = S["estrutura"]
EXT, INT = E["exterior"], E["interior"]
H = 2.853


def caixa(m):
    us, vs = [q[0] for q in m["poly"]], [q[1] for q in m["poly"]]
    return min(us), max(us), min(vs), max(vs)


def verticais(ms, nivel):
    return sorted((u0, u1) for m in ms for u0, u1, v0, v1 in [caixa(m)] if v1 - v0 > u1 - u0 and v0 <= nivel <= v1)


def vaos(ms, nivel):
    vs = verticais(ms, nivel)
    return [round(b0 - a1, 4) for (_a0, a1), (b0, _b1) in zip(vs, vs[1:]) if b0 - a1 > 0.002]


class TestEspacamento(unittest.TestCase):
    def test_numero_de_montantes(self):
        self.assertEqual(n_intermedios(1.40, 0.035), 2)          # 0,443 clear
        self.assertEqual(n_intermedios(0.45, 0.035), 0)
        self.assertEqual(n_intermedios(2.30, 0.035), 4)          # 0,432
        # 0,60 cannot reach 0,40-0,50 (0,60 or 0,28): the closer one
        self.assertEqual(n_intermedios(0.60, 0.035), 0)

    def test_modulo_liso(self):
        W = 2.21
        ms = emoldurar(0.0, W, H, [], EXT, E, False, False)
        tipos = [m["tipo"] for m in ms]
        self.assertEqual(tipos.count("Travessa inferior"), 1)
        self.assertEqual(tipos.count("Travessa superior"), 1)
        for m in ms:
            u0, u1, v0, v1 = caixa(m)
            if m["tipo"] == "Montante":
                self.assertAlmostEqual(v1 - v0, H - 0.07, places=4)   # the plates are inside the module height
            if m["tipo"].startswith("Travessa"):
                self.assertAlmostEqual(u1 - u0, W, places=4)
        for g in vaos(ms, 1.4):
            self.assertTrue(0.40 - 1e-3 <= g <= 0.50 + 1e-3, g)


class TestJuntasOSB(unittest.TestCase):
    def test_montante_centrado_na_junta(self):
        ms = emoldurar(0.0, 2.21, H, [], EXT, E, False, False, juntas_osb=[1.30])
        self.assertTrue(any(abs((u0 + u1) / 2 - 1.30) < 1e-4 for u0, u1 in verticais(ms, 1.4)))

    def test_junta_sobre_ombreira(self):
        # the joint falls on a jamb: no extra stud
        ab = [[0.60, 1.60, 0.9, 2.25, "janela"]]
        ms = emoldurar(0.0, 2.21, H, ab, EXT, E, False, False, juntas_osb=[1.64])
        n = sum(1 for m in ms if m["tipo"] == "Montante" and caixa(m)[0] < 1.64 < caixa(m)[1])
        self.assertEqual(n, 0)


class TestOmbreiras(unittest.TestCase):
    def test_face_de_7_5(self):
        # a jamb 2 cm from the module end (no room for an end stud): flush with the end, still 7,5 wide
        ab = [[0.095, 1.095, 0.9, 2.25, "janela"]]
        ms = emoldurar(0.0, 2.0, H, ab, EXT, E, False, False)
        for m in ms:
            if m["section"] == "110x75":
                u0, u1, v0, v1 = caixa(m)
                face = (u1 - u0) if v1 - v0 > u1 - u0 else (v1 - v0)
                self.assertAlmostEqual(face, 0.075, places=4, msg=m["tipo"])

    def test_duas_ombreiras_juntas(self):
        # two openings 0,11 apart: one 11x7,5 and a stud, never one 11 wide piece
        ab = [[0.2, 0.9, 0.9, 2.25, "janela"], [1.01, 1.8, 0.9, 2.25, "janela"]]
        ms = emoldurar(0.0, 2.0, H, ab, EXT, E, False, False)
        for m in ms:
            if m["section"] == "110x75" and m["tipo"] == "Ombreira":
                u0, u1, *_ = caixa(m)
                self.assertAlmostEqual(u1 - u0, 0.075, places=4)

    def test_porta_com_travessa_inferior(self):
        ab = [[0.6, 1.47, 0.0, 2.04, "porta"]]
        ms = emoldurar(0.0, 2.21, 2.543, ab, INT, E, False, False)
        inf = [caixa(m) for m in ms if m["tipo"] == "Travessa inferior"]
        self.assertEqual(len(inf), 1)
        self.assertAlmostEqual(inf[0][1] - inf[0][0], 2.21, places=4)


class TestDivisor(unittest.TestCase):
    def test_maximo_2_55(self):
        P = parametros(E, True)
        r = dividir({"id": "T", "exterior": True, "a": 0.0, "b": 9.0, "fim_a": "canto", "fim_b": "canto",
                     "aberturas": [[2.0, 3.0, "janela"]], "juncoes": []}, P)
        for m in r["modulos"]:
            self.assertLessEqual(m["comprimento"], 2.55 + 1e-6)
            self.assertFalse(m["obra"])

    def test_nunca_passa_do_topo(self):
        # a door whose jamb ends 0,7 cm past the wall end (Vila Real P21, 2026-12-14): the door moves, the module
        # stops at the wall it meets
        P = parametros(E, False)
        r = dividir({"id": "T", "exterior": False, "a": 0.11, "b": 8.13, "fim_a": "parede", "fim_b": "parede",
                     "aberturas": [[5.168, 6.038, "porta"], [7.157, 8.027, "porta"]], "juncoes": []}, P)
        self.assertLessEqual(max(m["s1"] for m in r["modulos"]), 8.13 + 1e-6)
        self.assertGreaterEqual(min(m["s0"] for m in r["modulos"]), 0.11 - 1e-6)

    def test_vao_grande_em_obra(self):
        # a 2,70 window + its jambs (2,85) does not fit a 2,55 module: built on site, only as long as it needs
        P = parametros(E, True)
        r = dividir({"id": "T", "exterior": True, "a": 0.0, "b": 9.0, "fim_a": "canto", "fim_b": "canto",
                     "aberturas": [[3.0, 5.7, "janela"]], "juncoes": []}, P)
        obra = [m for m in r["modulos"] if m["obra"]]
        self.assertEqual(len(obra), 1)
        self.assertLessEqual(obra[0]["comprimento"], 2.85 + 0.45)
        for m in r["modulos"]:
            if not m["obra"]:
                self.assertLessEqual(m["comprimento"], 2.55 + 1e-6)


if __name__ == "__main__":
    unittest.main()

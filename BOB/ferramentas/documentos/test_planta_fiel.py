"""The module plan is the drawing's plan (user 2026-12-15: «aquela zona que criaste na planta não existe na planta
original, isso é impensável de acontecer»; a room wall missing at a courtyard), glulam beams within 13,5 m and module
joints on board joints. Synthetic plans only (no client drawing in the repo)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from ferramentas.configurador.para_construtor import partir_lameladas  # noqa: E402
from ferramentas.documentos import de_desenhos as DD  # noqa: E402
from ferramentas.documentos.gerar import fiel_ao_desenho  # noqa: E402
from ferramentas.modelo.casa_planta import juntas_placas  # noqa: E402


def _w(i, eixo, c, s0, s1, lado, ext=True, esp=0.2):
    return {"id": i, "eixo": eixo, "c": c, "s0": s0, "s1": s1, "espessura": esp, "exterior": ext,
            "lado_exterior": lado, "aberturas": []}


def _patio():
    """8 x 6 m, a 2 x 1,5 m courtyard cut into the bottom side; its left wall runs on 0,6 m into the house, to a
    bedroom wall."""
    return {"contorno": [0.0, 8.0, 0.0, 6.0], "paredes": [
        _w("P01", "x", 0.1, 0.0, 3.1, -1), _w("P02", "x", 0.1, 4.9, 8.0, -1), _w("P03", "x", 1.6, 2.9, 5.1, -1),
        _w("P04", "y", 2.9, 0.0, 2.1, 1), _w("P05", "y", 5.1, 0.0, 1.6, -1), _w("P06", "x", 5.9, 0.0, 8.0, 1),
        _w("P07", "y", 0.1, 0.0, 6.0, -1), _w("P08", "y", 7.9, 0.0, 6.0, 1),
        _w("N01", "x", 2.1, 0.2, 2.9, 0, ext=False, esp=0.12)]}


class TestContinuacao(unittest.TestCase):
    def test_parede_exterior_que_entra_na_casa(self):
        casa, avisos = DD.planta_para_casa(_patio(), {"cobertura": "plana"})
        segs = [(tuple(w["de"]), tuple(w["ate"])) for w in casa["paredes_interiores"]]
        self.assertIn(((2.9, 1.5), (2.9, 2.1)), segs)
        self.assertTrue(any("P04 continua 0.60 m" in a for a in avisos), avisos)
        self.assertEqual(len(casa["paredes_desenho"]), 9)

    def test_canto_simples_nao_e_parede(self):
        # walls drawn to the other wall's outer face (0,1 past the corner): nothing added
        casa, _ = DD.planta_para_casa(_patio(), {"cobertura": "plana"})
        self.assertEqual(len(casa["paredes_interiores"]), 2)


class _Mod:
    def __init__(self, nome, p):
        self.rotulo, self._p = nome, p

    def pegada(self):
        return self._p


class _Casa:
    def __init__(self, ds, mods):
        self.cfg = {"paredes_desenho": ds, "fundacao": {"contorno": [[0, 0], [4, 0], [4, 3], [0, 3]]}}
        self.modulos = [_Mod(n, p) for n, p in mods]


class TestFiel(unittest.TestCase):
    DS = [{"id": "P01", "de": [0, 0.1], "ate": [4, 0.1], "esp": 0.2, "ext": True},
          {"id": "P02", "de": [0, 2.9], "ate": [4, 2.9], "esp": 0.2, "ext": True},
          {"id": "P03", "de": [0.1, 0], "ate": [0.1, 3], "esp": 0.2, "ext": True},
          {"id": "P04", "de": [3.9, 0], "ate": [3.9, 3], "esp": 0.2, "ext": True},
          {"id": "N01", "de": [0.2, 1.5], "ate": [3.8, 1.5], "esp": 0.12, "ext": False}]
    EXT = [("P01.1", (0, 4, 0, 0.25)), ("P02.1", (0, 4, 2.75, 3)), ("P03.1", (0, 0.25, 0.25, 2.75)),
           ("P04.1", (3.75, 4, 0.25, 2.75))]

    def test_tudo_certo(self):
        f, g = fiel_ao_desenho(_Casa(self.DS, self.EXT + [("N01.1", (0.25, 3.75, 1.44, 1.56))]))
        self.assertEqual((f, g), ([], []))

    def test_parede_em_falta(self):
        f, _g = fiel_ao_desenho(_Casa(self.DS, self.EXT + [("N01.1", (0.25, 2.0, 1.44, 1.56))]))
        self.assertEqual(len(f), 1)
        self.assertIn("N01", f[0])

    def test_parede_inventada(self):
        _f, g = fiel_ao_desenho(_Casa(self.DS, self.EXT + [("N01.1", (0.25, 3.75, 1.44, 1.56)),
                                                           ("X.1", (1.0, 3.0, 0.7, 0.82))]))
        self.assertEqual(len(g), 1)
        self.assertIn("X.1", g[0])

    def test_sem_desenho_nada(self):
        self.assertEqual(fiel_ao_desenho(_Casa([], self.EXT)), ([], []))


class TestLameladas(unittest.TestCase):
    def test_parte_na_parede_sob_a_cumeeira(self):
        notas = []
        z = partir_lameladas([[0.0, 6.0, 0.0, 14.1]], [{"de": [0.0, 5.87], "ate": [6.0, 5.87]},
                                                       {"de": [0.0, 9.0], "ate": [6.0, 9.0]}], 5.68, notas)
        self.assertEqual(z, [[0.0, 6.0, 0.0, 5.87], [0.0, 6.0, 5.87, 14.1]])

    def test_juntas_sobrepostas(self):
        # user 2026-12-15 «sobrepostas lado a lado as lameladas»: the joint is handed on for the lap (0,30 over the wall)
        notas, juntas = [], []
        partir_lameladas([[0.0, 6.0, 0.0, 14.1]], [{"de": [0.0, 5.87], "ate": [6.0, 5.87]}], 5.68, notas,
                         juntas=juntas)
        self.assertEqual(juntas, [[0.0, 6.0, 5.87]])
        self.assertIn("sobrepostas lado a lado 0.30 m", notas[0])
        self.assertIn("(5.91 + 8.27 m)", notas[0])

    def test_sem_parede_avisa(self):
        notas = []
        z = partir_lameladas([[0.0, 6.0, 0.0, 14.1]], [], 5.68, notas)
        self.assertEqual(z, [[0.0, 6.0, 0.0, 14.1]])
        self.assertTrue(notas and notas[0].startswith("ATENÇÃO"))

    def test_parede_com_menos_desperdicio(self):
        # the supplier's bars are 8 and 13,5 m (user 2026-12-15 «a) só há 8 e 13,5 m»): split on the wall at 7,33 the
        # pieces are 7,37 + 6,81 (an 8 m bar each, 96 m bought) — on the ridge's wall 5,91 + 8,27 (121,5 m)
        import json
        S = json.loads((Path(__file__).resolve().parents[1] / "modelo" / "sistema_construtivo.json").read_text(encoding="utf-8"))
        notas, juntas = [], []
        z = partir_lameladas([[0.0, 6.0, 0.0, 14.1]], [{"de": [0.0, 5.87], "ate": [6.0, 5.87]},
                                                       {"de": [0.0, 7.33], "ate": [6.0, 7.33]}], 5.68, notas, S,
                             juntas=juntas)
        self.assertEqual(z, [[0.0, 6.0, 0.0, 7.33], [0.0, 6.0, 7.33, 14.1]])
        self.assertEqual(juntas, [[0.0, 6.0, 7.33]])
        self.assertTrue(any("menos lamelada" in n for n in notas), notas)

    def test_empate_fica_na_cumeeira(self):
        # 5,87 (5,91 + 8,27) and 9,00 (9,04 + 5,14) buy the same bars: the wall under the ridge stays
        import json
        S = json.loads((Path(__file__).resolve().parents[1] / "modelo" / "sistema_construtivo.json").read_text(encoding="utf-8"))
        z = partir_lameladas([[0.0, 6.0, 0.0, 14.1]], [{"de": [0.0, 5.87], "ate": [6.0, 5.87]},
                                                       {"de": [0.0, 9.0], "ate": [6.0, 9.0]}], 5.68, [], S)
        self.assertEqual(z, [[0.0, 6.0, 0.0, 5.87], [0.0, 6.0, 5.87, 14.1]])

    def test_curtas_ficam(self):
        self.assertEqual(partir_lameladas([[0.0, 6.0, 0.0, 12.0]], [], None, []), [[0.0, 6.0, 0.0, 12.0]])


class TestPlacas(unittest.TestCase):
    def test_juntas_da_parede(self):
        # courses from alternate ends over the whole wall (method §2): 5,601 m, 3 courses
        js = juntas_placas(0.0, 5.601, 2.853, {"placas_osb": {"comprimento": 2.5, "largura": 1.25}})
        self.assertEqual(js, [0.601, 2.5, 3.101, 5.0])


class TestFalhas(unittest.TestCase):
    def test_lista_cheia_e_possivel_falha(self):
        # user 2026-12-15: say which check may have failed and what it checks; documents are made anyway
        n = DD.notas_falhas({"f": ["parede P02 do desenho: 2,37 m sem módulo"], "g": [], "c": ["x"] * 9,
                             "e": [f"M{i}" for i in range(8)]})
        self.assertEqual(len(n), 2)
        self.assertTrue(n[0].startswith("POSSÍVEL FALHA f) paredes do desenho sem módulo (1): a planta dos módulos"))
        self.assertIn("confirmar: parede P02", n[0])
        self.assertTrue(n[1].startswith("POSSÍVEL FALHA e)") and n[1].endswith(" …"))

    def test_listas_vazias_nada(self):
        self.assertEqual(DD.notas_falhas({"a": [], "f": [], "g": []}), [])


if __name__ == "__main__":
    unittest.main()

"""Generator helpers on synthetic data (no client drawings).

    python -m unittest ferramentas/documentos/test_de_desenhos.py      (from BOB/)
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from ferramentas.documentos import compra  # noqa: E402
from ferramentas.documentos import de_desenhos as DD  # noqa: E402


class TestFormas(unittest.TestCase):
    def test_l_sem_mexer(self):
        cont = [[0, 0], [10, 0], [10, 14], [0, 14], [0, 11.6], [3.7, 11.6], [3.7, 6], [0, 6]]
        self.assertEqual(DD._sem_recortes(cont), (cont, []))

    def test_patio_num_lado_preenchido(self):
        # an L whose other side has a 2,6 x 1,5 m courtyard, its mouth read 2 mm off: the builder cannot make it
        cont = [[0.0, 11.606], [3.73, 11.606], [3.73, 6.006], [0.938, 6.006], [0.938, 0.002], [5.082, 0.002],
                [5.082, 1.5], [7.659, 1.5], [7.659, 0.0], [10.993, 0.0], [10.993, 14.101], [0.0, 14.101]]
        self.assertFalse(DD._suportada(cont))
        novo, cheios = DD._sem_recortes(cont)
        self.assertTrue(DD._suportada(novo))
        self.assertEqual(len(novo), 8)
        self.assertEqual(cheios, [(2.58, 1.5)])


class TestCompra(unittest.TestCase):
    def test_osb_entre_as_madeiras(self):
        # the hidden roof's gutter board ("OSB 22") travels with the timber pieces: no crash, not a timber section
        t = compra.totais_madeira([("g", "16x8", 3.0, 0.0384, "x"), ("g", "OSB 22", 2.0, 0.01, "x")])
        self.assertEqual([r[0] for r in t], ["16x8"])


if __name__ == "__main__":
    unittest.main()

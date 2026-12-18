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


def _caixa(aberturas_baixo=(), interiores=()):
    """An 8 x 6 m box of 20 cm outside walls (the review step's plan format), plus interior walls."""
    def w(i, eixo, c, s1, lado, ab=()):
        return {"id": i, "eixo": eixo, "s0": 0.0, "s1": s1, "c": c, "espessura": 0.2, "exterior": True,
                "lado_exterior": lado, "aberturas": list(ab)}
    return {"contorno": [0.0, 8.0, 0.0, 6.0],
            "paredes": [w("P01", "x", 0.1, 8.0, -1, aberturas_baixo), w("P02", "x", 5.9, 8.0, 1),
                        w("P03", "y", 0.1, 6.0, -1), w("P04", "y", 7.9, 6.0, 1), *interiores]}


class TestRevisao(unittest.TestCase):
    """What the generator's review step can set reaches the house (user 2026-12-10: every opening identified)."""

    def test_alturas_e_correr(self):
        planta = _caixa([{"s0": 1.0, "s1": 2.0, "tipo": "janela", "altura": 1.4, "peitoril": 0.9},
                         {"s0": 3.0, "s1": 4.2, "tipo": "correr"},
                         {"s0": 5.0, "s1": 6.0, "tipo": "porta", "altura": 2.1, "duvida": True}])
        casa, _ = DD.planta_para_casa(planta)
        v = sorted(casa["vaos"], key=lambda v: v["centro"])
        self.assertEqual([x["tipo"] for x in v], ["janela", "janela_correr", "porta"])
        self.assertEqual((v[0]["altura"], v[0]["peitoril"]), (1.4, 0.9))
        self.assertEqual(v[1]["altura"], DD.PORTA_ALTURA)
        self.assertEqual(v[2]["altura"], 2.1)

    def test_paredes_interiores_na_mesma_linha(self):
        # two room walls end to end read 3 cm apart (Vila Real 2026-12-14) and a wall meeting them at the joint:
        # one straight wall, no module over another
        import json
        from ferramentas.configurador.para_construtor import converter
        def i(n, eixo, c, s0, s1, ab=()):
            return {"id": n, "eixo": eixo, "s0": s0, "s1": s1, "c": c, "espessura": 0.13, "exterior": False,
                    "lado_exterior": 0, "aberturas": list(ab)}
        planta = _caixa(interiores=[i("N01", "x", 3.0, 0.2, 4.0), i("N02", "x", 3.03, 4.0, 7.8),
                                    i("N03", "y", 4.0, 0.2, 3.0)])
        casa, _ = DD.planta_para_casa(planta)
        S = json.loads((Path(DD.__file__).resolve().parents[1] / "modelo" / "sistema_construtivo.json").read_text(encoding="utf-8"))
        pl, _cfg, _n = converter(casa, S)
        linhas = [w for w in pl["paredes"] if not w["exterior"]]
        self.assertEqual(len(linhas), 2, [(w["eixo"], w["c"], w["s0"], w["s1"]) for w in linhas])

    def test_porta_interior_padrao(self):
        # interior doors are the standard 0,80 x 2,00 (method §3): only their centre goes to the builder
        int_ = {"id": "N01", "eixo": "y", "s0": 0.2, "s1": 5.8, "c": 4.0, "espessura": 0.1, "exterior": False,
                "lado_exterior": 0, "aberturas": [{"s0": 1.0, "s1": 2.0, "tipo": "porta"}]}
        casa, _ = DD.planta_para_casa(_caixa(interiores=[int_]))
        self.assertEqual(casa["paredes_interiores"][0]["portas"], [{"centro": 1.3}])

    def test_folha_para_planta(self):
        # a plan drawn turned 30 degrees on the sheet: the map from sheet mm to the plan's metres lands every outside
        # wall's ends where the axis format puts them (so the drawing sits right under the walls in the review)
        import math
        from ferramentas.planta import analisar as AP
        a = math.radians(30)
        u, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        cantos = [(0, 0), (8, 0), (8, 6), (0, 6)]
        P = [(5 + x * u[0] + y * n[0], 2 + x * u[1] + y * n[1]) for x, y in cantos]     # doc metres, y up
        ps = [{"p0": list(P[i]), "p1": list(P[(i + 1) % 4]), "espessura": 0.2, "exterior": True, "lado_exterior": -1,
               "aberturas": []} for i in range(4)]
        X0, Y0, k, dx, dy = 100.0, 50.0, 0.1, 3.0, 20.0
        doc = {"paredes": ps, "_folha": [X0, Y0, k, dx, dy]}
        e = AP.em_eixos(doc)
        A = e["folha_para_planta"]
        fim = {(round(s, 2), round(w["c"], 2)) if w["eixo"] == "x" else (round(w["c"], 2), round(s, 2))
               for w in e["paredes"] for s in (w["s0"], w["s1"])}
        for x, y in P:
            X, Y = (x + dx) / k + X0, (dy - y) / k + Y0          # the doc point on the sheet
            px, py = A[0] * X + A[1] * Y + A[2], A[3] * X + A[4] * Y + A[5]
            self.assertTrue(any(abs(px - q[0]) < 0.01 and abs(py - q[1]) < 0.01 for q in fim), (px, py, fim))


class TestVariosFicheiros(unittest.TestCase):
    """An architecture project dropped as separate files (user 2026-12-17: 10 files, «não consegui ler»)."""

    def test_plantas_primeiro(self):
        nomes = ["/e/0_ARq.07.1_-_alcados_e_corte.dwfx", "/e/1_ARq.04.1_-_planta_piso_0.dwfx", "/e/2_ARq.00.1.dwfx",
                 "/e/3_ARq.06.1_-_planta_cobertura.dwfx", "/e/4_ARq.12.1_-_acessibilidades.dwfx",
                 "/e/5_ARq.05.1_-_planta_cave.dwfx", "/e/6_ARq.10.1_-_corte.dwfx"]
        ordem = DD.ordem_ficheiros(nomes)
        self.assertEqual([c for c, p in ordem if p == 0], [nomes[1], nomes[5]])
        self.assertEqual([c for c, p in ordem if p == 1], [nomes[2]])
        self.assertEqual({c for c, p in ordem if p == 2}, {nomes[0], nomes[3], nomes[4], nomes[6]})

    def test_vermelho_fraco_nao_passa_a_frente(self):
        cs = [{"leitor": "vermelho", "nota": 8.8}, {"leitor": "forma", "nota": 45.8}, {"leitor": "vermelho", "nota": 30.0}]
        self.assertEqual([c["nota"] for c in sorted(cs, key=DD.ordem_candidato)], [30.0, 45.8, 8.8])

    def test_piso_terreo_primeiro(self):
        # Gaia 2026-12-17: the accessibility copy of the upper floor (score 45,8) came before the ground floor (38,8)
        cs = [{"leitor": "forma", "nota": 45.8, "nome": "X_-Acessibilidades"}, {"leitor": "forma", "nota": 38.8, "nome": "X_-Piso 1"},
              {"leitor": "forma", "nota": 40.0, "nome": "X_-Piso 2"}]
        self.assertEqual(sorted(cs, key=DD.ordem_candidato)[0]["nome"], "X_-Piso 1")
        self.assertGreater(DD._piso("PLANTA R/C"), DD._piso("PLANTA 1º ANDAR"))
        # 2026-12-18: the accessibility copy's doors read better (53,7 against 42,2): still after the plain plan, also
        # when its name gives a floor
        cs[0]["nota"], cs[1]["nota"] = 53.7, 42.2
        self.assertEqual(sorted(cs, key=DD.ordem_candidato)[0]["nome"], "X_-Piso 1")
        self.assertLess(DD._piso("PISO 1 - ACESSIBILIDADES"), DD._piso("PISO 2"))
        # a plain plan read far worse (30 points less) gives way
        self.assertLess(DD.ordem_candidato({"leitor": "forma", "nota": 80.0, "nome": "Acessibilidades"}),
                        DD.ordem_candidato({"leitor": "forma", "nota": 40.0, "nome": "Piso 1"}))

    def test_vistas_repetidas_uma_vez(self):
        # «Existente», «Sobreposição» and «Proposto»: the same plan three times on one sheet
        def c(folha, L, n):
            return {"folha": folha, "caminho": "a", "planta": {"contorno": [0, L, 0, 5.2], "paredes": [{"aberturas": [1]}] * n}}
        cs = [c(4, 18.21, 11), c(4, 18.22, 11), c(4, 18.21, 12), c(5, 18.21, 11)]
        self.assertEqual(len(DD.sem_repetidos(cs)), 3)


class TestCompra(unittest.TestCase):
    def test_osb_entre_as_madeiras(self):
        # the hidden roof's gutter board ("OSB 22") travels with the timber pieces: no crash, not a timber section
        t = compra.totais_madeira([("g", "16x8", 3.0, 0.0384, "x"), ("g", "OSB 22", 2.0, 0.01, "x")])
        self.assertEqual([r[0] for r in t], ["16x8"])


class TestMadres(unittest.TestCase):
    def test_madres_assentam_em_lameladas(self):
        # Vila Real 2026-12-15: a 14,1 m deep house has its lameladas split on a wall and lapped side by side, so the
        # pieces beyond the wall stand 0,10 aside; madre joints must sit on a lamelada under that madre line, and no
        # madre piece is a stub (>= peca_min: on two prumos at least)
        import json
        import tempfile
        from ferramentas.configurador.para_construtor import converter
        from ferramentas.documentos import gerar as G
        S = json.loads((Path(DD.__file__).resolve().parents[1] / "modelo" / "sistema_construtivo.json").read_text(encoding="utf-8"))

        def w(i, eixo, c, s0, s1, lado, ext=True, esp=0.2):
            return {"id": i, "eixo": eixo, "s0": s0, "s1": s1, "c": c, "espessura": esp, "exterior": ext,
                    "lado_exterior": lado, "aberturas": []}
        planta = {"contorno": [0.0, 15.0, 0.0, 14.1],  # both sides > 13,5: the lameladas split on N01
                  "paredes": [w("P01", "x", 0.1, 0.0, 15.0, -1), w("P02", "x", 14.0, 0.0, 15.0, 1),
                              w("P03", "y", 0.1, 0.0, 14.1, -1), w("P04", "y", 14.9, 0.0, 14.1, 1),
                              w("N01", "x", 5.87, 0.2, 14.8, 0, ext=False, esp=0.13)]}
        casa, _ = DD.planta_para_casa(planta)
        pl, cfg, _n = converter(casa, S)
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "planta_paredes.json").write_text(json.dumps(pl), encoding="utf-8")
            (Path(d) / "config.json").write_text(json.dumps(cfg), encoding="utf-8")
            import contextlib
            import io
            with contextlib.redirect_stdout(io.StringIO()):
                c = G.Casa(str(Path(d) / "config.json"), reconstruir=True)
        lams = [G.caixa_planta(l["pecas"][0]) for l in c.extra if l["colecao"] == "1.7"]
        self.assertGreater(len({round(l[0], 2) for l in lams}), len({round(l[2], 2) for l in lams}))  # lapped: shifted
        linhas = {}
        for p in c.extra:
            if p["colecao"] == "1.9" and p["props"]["tipo"].startswith("Madre"):
                a, b, y0, y1, *_ = G.caixa_planta(p["pecas"][0])
                self.assertGreaterEqual(b - a, S["estrutura"]["madres"]["peca_min"] - 1e-6, (a, b, y0))
                linhas.setdefault(round((y0 + y1) / 2, 3), []).append((a, b))
        juntas = 0
        for y, pcs in linhas.items():
            pcs.sort()
            for (_a1, b1), (a2, _b2) in zip(pcs, pcs[1:]):
                if abs(b1 - a2) < 0.01:
                    juntas += 1
                    self.assertTrue(any(abs((l[0] + l[1]) / 2 - b1) < 0.02 and l[2] - 0.01 <= y <= l[3] + 0.01 for l in lams),
                                    f"junta x={b1:.3f} na madre y={y} sem lamelada por baixo")
        self.assertGreater(juntas, 0)


class TestMapaQuantidades(unittest.TestCase):
    def test_nomes_das_divisoes(self):
        # the plan sheet writes each room's name with its area just under it (Vila Real ARQ.8, 2026-12-15); sheet mm,
        # y down; «I.S.» has no two letters in a row
        class Folha:
            def textos(self, folha):
                return [("QUARTO", 100.0, 50.0, 1.9, 0.0), ("13.39 m2", 99.0, 53.0, 1.9, 0.0),
                        ("I.S.", 150.0, 50.0, 1.9, 0.0), ("3,04 m²", 149.5, 53.0, 1.9, 0.0),
                        ("2,50", 200.0, 50.0, 1.9, 0.0), ("PLANTA PISO 1", 100.0, 20.0, 3.3, 0.0)]
        divs = DD.divisoes_do_desenho(Folha(), 1, [0.1, 0.0, -5.0, 0.0, -0.1, 20.0])  # 1:100
        self.assertEqual([(d["nome"], d["area"]) for d in divs], [("QUARTO", 13.39), ("I.S.", 3.04)])
        x, y = divs[0]["ponto"]
        self.assertTrue(5.0 < x < 6.0 and 14.5 < y < 15.1, divs[0]["ponto"])

    def test_areas_e_fiadas_por_divisao(self):
        # the company's quantities map (Torres Vedras C2503): each room's finish from its name, wall area =
        # perimeter x pé direito, ceiling profile rows from the wall every 0,50 (garage 5,21 deep: 11 rows)
        import contextlib
        import io
        import json
        import math
        import tempfile
        from ferramentas.configurador.para_construtor import converter
        from ferramentas.documentos import gerar as G
        S = json.loads((Path(DD.__file__).resolve().parents[1] / "modelo" / "sistema_construtivo.json").read_text(encoding="utf-8"))
        planta = _caixa(interiores=[{"id": "N01", "eixo": "x", "s0": 0.2, "s1": 7.8, "c": 3.73, "espessura": 0.13,
                                     "exterior": False, "lado_exterior": 0, "aberturas": []}])
        planta["divisoes"] = [{"nome": "QUARTO", "area": 25.0, "ponto": [4.0, 2.0]},
                              {"nome": "I.S.", "area": 15.0, "ponto": [4.0, 4.8]}]
        casa, _ = DD.planta_para_casa(planta)
        pl, cfg, _n = converter(casa, S)
        self.assertEqual(len(cfg.get("divisoes", [])), 2)
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "planta_paredes.json").write_text(json.dumps(pl), encoding="utf-8")
            (Path(d) / "config.json").write_text(json.dumps(cfg), encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                c = G.Casa(str(Path(d) / "config.json"), reconstruir=True)
        salas, pe = G.salas_quantidades(c)
        por_nome = {s_["nome"]: s_ for s_ in salas}
        self.assertEqual(set(por_nome), {"QUARTO", "I.S."})
        self.assertEqual((por_nome["I.S."]["cod_teto"], por_nome["I.S."]["cod_paredes"]), ("AT2", "AP4"))
        self.assertEqual((por_nome["QUARTO"]["cod_teto"], por_nome["QUARTO"]["cod_paredes"]), ("AT1", "AP1"))
        T = S["tetos"]
        esp, off = T["perfis"]["espacamento"], T["cantoneira"]["aba"] + T["perfis"]["largura"] / 2
        for s_ in salas:
            self.assertAlmostEqual(s_["paredes"], s_["perim"] * pe, places=6)
            x0, x1, y0, y1 = s_["caixa"]
            fundo = y1 - y0  # the profiles run along x, spaced along y
            filas = sorted({round(sum(q[1] for q in r) / 4, 3) for r in s_["perfis"]})
            self.assertEqual(len(filas), math.floor((fundo - off - 0.05) / esp + 1e-9) + 1, (s_["nome"], fundo, filas))
            self.assertAlmostEqual(filas[0] - y0, off, delta=0.003)  # the boards stop 1 mm short (joint)


    def test_pecas_da_fiada(self):
        # ceiling profiles come in 3 m bars (user 2026-12-17): whole bars, then the rest; a rest under the minimum
        # takes length from the last whole bar
        from ferramentas.modelo.corte import pecas_fiada
        self.assertEqual(pecas_fiada(2.67, 3.0, 0.3), [2.67])
        self.assertEqual(pecas_fiada(3.38, 3.0, 0.3), [3.0, 0.38])
        self.assertEqual(pecas_fiada(7.18, 3.0, 0.3), [3.0, 3.0, 1.18])
        self.assertEqual(pecas_fiada(6.0, 3.0, 0.3), [3.0, 3.0])
        self.assertEqual(pecas_fiada(3.10, 3.0, 0.3), [2.8, 0.3])

    def test_barras_de_3m(self):
        # the profiles bought in 3 m bars from the cutting plan of the whole house (offcuts used again), plus the
        # map's margin; the Listagem buys the same number
        import contextlib
        import io
        import json
        import math
        import tempfile
        from ferramentas.configurador.para_construtor import converter
        from ferramentas.documentos import gerar as G
        S = json.loads((Path(DD.__file__).resolve().parents[1] / "modelo" / "sistema_construtivo.json").read_text(encoding="utf-8"))
        planta = _caixa(interiores=[{"id": "N01", "eixo": "x", "s0": 0.2, "s1": 7.8, "c": 3.73, "espessura": 0.13,
                                     "exterior": False, "lado_exterior": 0, "aberturas": []}])
        casa, _ = DD.planta_para_casa(planta)
        pl, cfg, _n = converter(casa, S)
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "planta_paredes.json").write_text(json.dumps(pl), encoding="utf-8")
            (Path(d) / "config.json").write_text(json.dumps(cfg), encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                c = G.Casa(str(Path(d) / "config.json"), reconstruir=True)
        pp = G.plano_perfis(c)
        barra = S["tetos"]["perfis"]["comprimento_unidade_m"]
        self.assertEqual(barra, 3.0)
        fiadas = [f for fs in pp["salas"].values() for f in fs]
        self.assertTrue(fiadas)
        for _h, _c, a_, b_, pcs in fiadas:
            self.assertAlmostEqual(sum(pcs), b_ - a_, delta=0.011)
            self.assertTrue(all(q <= barra + 1e-9 for q in pcs), pcs)
        for st, pcs, w in pp["barras"]:
            self.assertEqual(st, barra)
            self.assertLessEqual(sum(pcs), barra + 1e-6)
        self.assertEqual(pp["n"], pp["inteiras"] + len(pp["barras"]))
        self.assertGreaterEqual(pp["n"], math.ceil(pp["metros"] / barra - 0.01))
        self.assertLessEqual(pp["n"], sum(len(f[4]) for f in fiadas))
        self.assertAlmostEqual(pp["sobra"], len(pp["barras"]) * barra - sum(q for _s, pcs, _w in pp["barras"] for q in pcs), places=6)
        self.assertEqual(len(G.barras_corte([0.38] * 11, [barra])), 2)  # short rests share bars (11 garage rows of 3,38)
        self.assertEqual(pp["compra"], pp["n"] + math.ceil(pp["n"] * S["mapa_quantidades"]["margem_mt"]))
        for fs in pp["salas"].values():  # neighbouring rows: the joints do not line up
            for f1, f2 in zip(fs, fs[1:]):
                if len(f1[4]) > 1 and f1[4] != f1[4][::-1]:
                    self.assertNotEqual(f1[4], f2[4])
        linha = next(l for l in G.linhas_material(c) if l[1] == S["tetos"]["perfis"]["nome"])
        self.assertEqual((linha[7], linha[8]), (pp["compra"], "barra 3 m"))
        # one union piece per joint (user 2026-12-17 «Com peça de união»): no overlap, so no extra length
        uniao = next(l for l in G.linhas_material(c) if l[1] == S["tetos"]["perfis"]["uniao"]["nome"])
        self.assertEqual(pp["emendas"], sum(len(f[4]) - 1 for f in fiadas))
        self.assertEqual((uniao[3], uniao[7], uniao[8]), (pp["emendas"], pp["emendas"], "un"))


    def test_bancada_do_desenho(self):
        # the kitchen's wall with plumbing (user 2026-12-17): a worktop front 0,60 in front of a wall face with a sink
        # and a hob drawn in the band (Vila Real ARQ.8); a dimension line 0,60 off another wall, with its extension
        # lines, is no worktop. Sheet mm at 1:100, y down (x = X / 10, y = 20 - Y / 10).
        def tr(*pts):
            return {"stroke": "#BABABA", "subs": [([(x * 10, (20 - y) * 10) for x, y in pts], False)]}

        def caixa(x0, x1, y0, y1):
            return tr((x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0))
        paredes = [{"id": "P1", "eixo": "x", "c": 5.0, "s0": 0.0, "s1": 6.0, "espessura": 0.2},
                   {"id": "P2", "eixo": "y", "c": 8.0, "s0": 0.0, "s1": 5.0, "espessura": 0.2}]
        paths = [tr((1.0, 4.3), (3.0, 4.3)), tr((3.0, 4.3), (4.0, 4.3)),  # the worktop front, two strokes in line
                 caixa(2.0, 2.4, 4.4, 4.8), caixa(3.0, 3.6, 4.35, 4.85),   # sink, hob
                 tr((7.3, 1.0), (7.3, 4.0)), tr((7.9, 1.0), (7.25, 1.0)), tr((7.9, 4.0), (7.25, 4.0))]  # dimension
        bs = DD.bancadas_do_desenho(paths, [0.1, 0.0, 0.0, 0.0, -0.1, 20.0], paredes)
        self.assertEqual(len(bs), 1, bs)
        self.assertEqual((bs[0]["de"], bs[0]["ate"]), ([1.0, 4.9], [4.0, 4.9]))
        self.assertEqual(bs[0]["dentro"], [2.5, 4.6])

    def test_cozinha_hidrofugo_na_bancada(self):
        # hydrophobic board on the kitchen's walls with plumbing only (the worktop's wall), the rest normal board, the
        # ceiling normal (user 2026-12-17); no worktop read: every wall hydrophobic, to confirm
        import contextlib
        import io
        import json
        import tempfile
        from ferramentas.configurador.para_construtor import converter
        from ferramentas.documentos import gerar as G
        S = json.loads((Path(DD.__file__).resolve().parents[1] / "modelo" / "sistema_construtivo.json").read_text(encoding="utf-8"))
        planta = _caixa([{"s0": 1.0, "s1": 2.0, "tipo": "janela", "altura": 1.4, "peitoril": 0.9}],
                        interiores=[{"id": "N01", "eixo": "x", "s0": 0.2, "s1": 7.8, "c": 3.73, "espessura": 0.13,
                                     "exterior": False, "lado_exterior": 0,
                                     "aberturas": [{"s0": 5.0, "s1": 5.8, "tipo": "porta"}]}])
        planta["divisoes"] = [{"nome": "SALA/COZINHA", "area": 25.0, "ponto": [4.0, 2.0]},
                              {"nome": "I.S.", "area": 15.0, "ponto": [4.0, 4.8]}]
        casa, _ = DD.planta_para_casa(planta)
        pl, cfg, _n = converter(casa, S)
        d = tempfile.mkdtemp()  # kept to the end: the electricity plan reads the plan walls
        self.addCleanup(__import__("shutil").rmtree, d, True)
        (Path(d) / "planta_paredes.json").write_text(json.dumps(pl), encoding="utf-8")
        (Path(d) / "config.json").write_text(json.dumps(cfg), encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            c = G.Casa(str(Path(d) / "config.json"), reconstruir=True)
        pe = c.cfg["niveis"]["pe_direito"] if "niveis" in c.cfg else 2.5
        coz = next(s_ for s_ in G.salas_quantidades(c)[0] if "COZINHA" in s_["nome"])
        self.assertTrue(coz["sem_bancada"])
        self.assertEqual(set(coz["paredes_cod"]), {"AP2"})
        x0, x1, y0, _y1 = coz["caixa"]
        c.cfg["bancadas"] = [{"de": [x0 + 0.3, y0 - 0.04], "ate": [x1 - 0.3, y0 - 0.04], "dentro": [(x0 + x1) / 2, y0 + 0.3]}]
        salas, pe = G.salas_quantidades(c)
        coz = next(s_ for s_ in salas if "COZINHA" in s_["nome"])
        self.assertEqual(coz["cod_teto"], "AT1")
        self.assertAlmostEqual(coz["paredes_cod"]["AP2"], (x1 - x0) * pe, places=3)  # the whole wall, not the worktop
        self.assertAlmostEqual(coz["paredes_cod"]["AP1"], (coz["perim"] - (x1 - x0)) * pe, places=3)
        ise = next(s_ for s_ in salas if s_["nome"] == "I.S.")
        self.assertEqual((ise["cod_teto"], set(ise["paredes_cod"])), ("AT2", {"AP4"}))
        # the bathrooms' ceramic goes on hydrophobic board (user 2026-12-17): the hydrophobic wall board = AP2 + AP4
        tot, hid = G.totais_quantidades(salas, S["mapa_quantidades"])
        self.assertAlmostEqual(hid, tot["AP2"] + tot["AP4"], places=6)
        self.assertAlmostEqual(tot["AP4"], ise["paredes_cod"]["AP4"], places=6)
        # the area really used, without the doors and windows (user 2026-12-17): the window (1,00 x 1,40, its rough
        # opening a little larger) in the worktop's wall comes off AP2; the interior door (rough 0,87 x 2,03) off the
        # kitchen's AP1 and the I.S.'s AP4
        pi = S["estrutura"]["porta_interior"]
        porta = pi["largura"] * pi["altura"]
        janela = coz["vaos"]["AP2"]
        self.assertTrue(1.4 <= janela <= 1.4 * 1.25, janela)
        self.assertAlmostEqual(coz["vaos"]["AP1"], porta, delta=0.05)
        self.assertAlmostEqual(ise["vaos"]["AP4"], porta, delta=0.05)
        for s_ in (coz, ise):
            for c_, a_ in s_["paredes_cod"].items():
                self.assertAlmostEqual(s_["paredes_liq"][c_], a_ - s_["vaos"][c_], places=6)
        liq, hid_liq = G.totais_sem_vaos(salas, S["mapa_quantidades"])
        self.assertAlmostEqual(hid_liq, hid - janela - porta, places=6)
        # the electrical points per room as text for the agent eletricista (the Mapa de Eletricidade's data)
        from ferramentas.documentos import resumo_eletricidade as RE
        r = RE.resumo(c)
        self.assertEqual({s_["nome"] for s_ in r["salas"]}, {"SALA/COZINHA", "I.S."})
        self.assertTrue(all(s_["pontos"].get("Focos", 0) >= 1 for s_ in r["salas"]))
        self.assertIn("SALA/COZINHA", RE.texto(r))
        vc = next(s_ for s_ in r["salas"] if s_["nome"] == "SALA/COZINHA")["vaos"]
        self.assertTrue(any(v["exterior"] and not v["ao_chao"] and abs(v["peitoril"] - 0.9) < 0.15 for v in vc), vc)
        self.assertTrue(any(not v["exterior"] and v["ao_chao"] for v in vc), vc)  # the interior door
        # the electricity plan as the company's C2503 (user 2026-12-17: "mostres a distribuição de todos os elementos e
        # os identifiques na planta tal como nesse PDF"): every point of the tables placed on the plan, the kitchen
        # along its worktop, the sheet written
        from collections import Counter
        from ferramentas.documentos import planta_eletrica as PE
        salas_e, ext_e, gerais_e = G.pontos_eletricos(c)
        pl_e = G.ler_planta(c)
        vaos_e, _f = G.vaos_planta(c, salas_e, pl_e)
        V_e, _e = G.vista_caixa(c, 14, 46, 200, 240, escalas=(50, 60, 75, 100))
        P, ligs, obs = PE.distribuir(salas_e, ext_e, gerais_e, vaos_e, PE.paredes_desenho(pl_e), c.cfg["bancadas"], V_e,
                                     c.S["mapa_eletricidade"])
        for s_ in salas_e:
            got = Counter(p["item"] for p in P if p["sala"] == s_["id"] and "#" not in p["item"] and p["item"] not in gerais_e)
            self.assertEqual(got, Counter({k: v for k, v in s_["eletrico"].items() if v}), s_["nome"])
            self.assertEqual(s_["eletrico"]["Focos"], len(s_["focos_pts"]))
        self.assertEqual(Counter(p["item"] for p in P if p["item"] in gerais_e), Counter(gerais_e))
        self.assertEqual(sum(1 for p in P if p["tipo"] == "parede_ext"), sum(ext_e.values()))
        alts = {p.get("alt") for p in P if p["sala"] == coz["id"] and p["tipo"] in ("tomada", "caixa")}
        self.assertTrue({30, 60, 110, 160, 200} <= alts, alts)  # frigorífico, placa / M.L.L., forno, micro-ondas, exaustor
        self.assertTrue(obs["bancadas"] and any(r[2] == "PLACA + EXAUSTOR" for r in obs["rotulos"]))
        self.assertTrue(any(k == "circ" for k, _p, _q in ligs))
        # ITED entries, a fixed rule a house may change (user 2026-12-17: «Regra fixa no padrão», «mas depois pode estar
        # sujeita a alterações se assim foi decidi ou indicado»): ES from the ATI out to the CAM, PAT to the antennas
        rots = {r.split(" /")[0]: pts for pts, r in obs["ited"]}
        self.assertEqual(set(rots), {"ES", "PAT"})
        cam = next(p for p in P if p["tipo"] == "cam")
        self.assertFalse(any(G.PE._dentro((cam["x"], cam["y"]), s_["rects"]) for s_ in salas_e))  # outside the house
        self.assertEqual(rots["ES"][-1], (cam["x"], cam["y"]))
        from ferramentas.modelo.camadas import fundir
        E2 = fundir(c.S["mapa_eletricidade"], {"gerais": {"PAT (passagem aérea de topo, tubo 1xØ40)": None},
                                               "ited": {"cam": {"em": [-3.0, -3.0]}}})
        P2, _l2, obs2 = PE.distribuir(salas_e, ext_e, E2["gerais"], vaos_e, PE.paredes_desenho(pl_e), c.cfg["bancadas"],
                                      V_e, E2)
        self.assertEqual([r for _pts, r in obs2["ited"]], ["ES / 1XØ50"])
        self.assertEqual(next((p["x"], p["y"]) for p in P2 if p["tipo"] == "cam"), (-3.0, -3.0))
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "el.pdf"
            info = {"obra": "OBRA", "projeto": "Teste", "local": "", "data": "", "revisoes": []}
            self.assertEqual(G.doc_eletricidade(c, info, f), 1)
            self.assertGreater(f.stat().st_size, 20000)
        # lavandaria and garagem normal board, for now (user 2026-12-17: only bathrooms and the kitchen's walls with water)
        for nome in ("LAVANDARIA", "GARAGEM", "DESPENSA"):
            r = next(r for r in S["mapa_quantidades"]["regras"] if __import__("re").search(r["nomes"], nome))
            self.assertEqual((r["teto"], r["paredes"]), ("AT1", "AP1"), nome)


if __name__ == "__main__":
    unittest.main()

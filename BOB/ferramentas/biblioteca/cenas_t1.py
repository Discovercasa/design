"""Close-up scenes of the Senhora da Hora T1 (contemporâneo quente, estilos.json t1) for render_peca: each room as in
plantas.json t1 with the pieces placed as mobiliario.json t1 (plan x, z → here X = x − cx, Y = cz − z). Shells, the
kitchen run, wardrobes, doors and windows are context only (the apartment model is the other session's): cream lime
walls, warm-white ceilings, natural-oak LVT, travertine tiles in the kitchen and bathroom, walnut joinery and doors
with brass levers. The rooms face west (the plan's north wall): a low warm sun comes in through the windows. Each
scene function takes (sc, R) — R is the render_peca module — and returns its cameras."""
import math

import bpy

from . import geometria as G
from . import materiais as M
from . import pecas_cq as P
from . import decoracao_cq as D
from . import casa_banho_cq as W
from . import cozinha_cq as K
from . import divisoes_cq as V
from . import pecas_mq as Q
from . import pecas_t1 as T
from .cenas_mq import bloco, caixa_furada, casca, roupeiro, _pos

TETO = 2.50


def _casca_t1():
    piso = M.textura("T1_piso_lvt_carvalho", "oak_wood_planks", 2.2, tinta="#B48A5E", rug_mult=0.85, rug_add=0.08,
                     normal=0.5)
    cal = M.textura("T1_cal_creme", "plastered_wall_04", 1.6, tinta="#DCCFBC", rug_add=0.25, normal=0.5)
    teto = M.textura("T1_teto_branco_quente", "painted_plaster_wall", 2.0, tinta="#E6DED3", rug_add=0.2, normal=0.3)
    return piso, cal, teto


def _sol(sc, elev=22.0, azimute=-12.0, forca=14.0):
    """The low late-afternoon sun through the west windows (the plan's north wall, +Y here): travelling towards −Y and
    (azimute < 0) a little towards −X, `elev` degrees above the horizon. At 22–24° the patches fall inside the room (the
    dining table, the rug, across the bed); at 14–16° they would land 3–7 m in, past the shots. The bright backdrop
    planes behind the windows cast no shadow, so the sun reaches the room. `forca` ≈ 14: the window area lights of the
    shell are strong, and a sun of 3–4 (the outdoor value) gave a floor patch weaker than the room around it."""
    ld = bpy.data.lights.new("sol_poente", "SUN")
    ld.energy, ld.angle, ld.color = forca, math.radians(1.0), (1.0, 0.70, 0.46)
    so = bpy.data.objects.new("sol_poente", ld)
    sc.collection.objects.link(so)
    so.rotation_euler = (-math.radians(90 - elev), 0.0, math.radians(azimute))
    for o in sc.objects:
        if o.name.endswith("_exterior"):
            o.visible_shadow = False


def _luz(sc, nome, energia, pos, tam, rot=(0, 0, 0), cor=(1.0, 0.86, 0.70)):
    ld = bpy.data.lights.new(nome, "AREA")
    ld.shape, ld.size, ld.size_y, ld.energy, ld.color = "RECTANGLE", tam[0], tam[1], energia, cor
    lo = bpy.data.objects.new(nome, ld)
    sc.collection.objects.link(lo)
    lo.location, lo.rotation_euler = pos, rot
    return lo


# --- living / dining / kitchen / hall: plan x 0–4,6, z 0–6,6 → X = x − 2,3, Y = 3,3 − z --------------------------------

def cena_t1_sala(sc, R):
    """T1 open space as mobiliario.json t1: the dark-walnut ribbed TV wall with the floating walnut unit (warm LED
    under) and the 65'' TV, the setting-sun canvas beside it, the low cream bouclé 3-seater with its back to the
    bedroom passage (terracotta, cream and sand pillows, a sand mohair throw on the window arm), the round monolithic
    travertine table on the wool-and-jute rug, the olive by the window, the brass floor lamp, cream linen curtains
    open to the sun; the walnut table for three with its curved walnut-and-bouclé chairs, the brass linear pendant and
    the oval tray with two candlesticks; the walnut kitchen (context) with the open shelf and its stoneware, the board,
    spoons and herbs; the hall with the walnut console and travertine top, the walnut-ringed mirror, the vase of dry
    twigs, the key bowl, the rice-paper pendant and the entrance rug."""
    m = T.mats_t1()
    piso, cal, teto = _casca_t1()
    nog, lat = m["nogueira_t1"], m["latao_t1"]
    casca(R, sc, -2.3, 2.3, -3.3, 3.3, {
        "n": [(-0.95, 1.65, 0.9, 2.2, "janela")],
        # this face is on the 0,10 wall's axis (x 4,60): the bathroom door is drawn here (the bathroom shell has no
        # door), the bedroom door by the bedroom scene (depth 0)
        "e": [(-1.8, -1.15, 0.0, 2.05, "porta", 0.05), (2.2, 3.0, 0.0, 2.05, "porta", 0.0)],
        "s": [(0.9, 1.8, 0.0, 2.05, "porta")],
    }, fill=55, piso=piso, cal=cal, folha=nog, puxador=lat, teto_mat=teto)
    _sol(sc, elev=22.0, azimute=-12.0)
    bloco("divisoria_cozinha_hall", 0.10, 1.60, TETO, 0.30, -2.50, 0.0, cal, 0.002)
    trav = M.ladrilho("T1_gres_travertino_120x60", "acg_Travertine009", 1.37, 1.2, 0.6, plano="xy", tinta="#CDB9A0",
                      rug_mult=0.5, rug_add=0.35, normal=0.8)
    R.plano("piso_cozinha", 2.55, 2.60, trav, loc=(-1.025, -2.0, 0.002))
    # kitchen (context — the hub's joinery): walnut handle-less fronts with a 20 mm pull, recessed dark plinth,
    # 20 mm travertine top, black glass hob, steel undermount sink with a brass tap, wall units with a light line,
    # the fridge column
    escuro = M.simples("contexto_rodape_escuro", "#2A2420", rug=0.6)
    bloco("bancada_a_plinto", 0.52, 2.60, 0.10, -2.04, -2.0, 0.0, escuro, 0.002)
    bloco("bancada_b_plinto", 1.35, 0.52, 0.10, -1.025, -3.04, 0.0, escuro, 0.002)
    bloco("bancada_a_caixa", 0.58, 2.60, 0.78, -2.01, -2.0, 0.10, nog, 0.002)
    bloco("bancada_b_caixa", 1.35, 0.58, 0.78, -1.025, -3.01, 0.10, nog, 0.002)
    # bancada_a, fronts facing +X (Y −0,7…−2,7): a 0,75 door, the 60 cm oven under the hob (mobiliario t1_k_bancada_a:
    # «placa, forno e máquina de lavar loiça»; the first renders had only three plain fronts) over a drawer, a 0,65 door
    for k, (y0, y1) in enumerate(((-0.70, -1.45), (-2.05, -2.70))):
        bloco(f"bancada_a_frente{k}", 0.02, abs(y1 - y0) - 0.003, 0.76, -1.71, (y0 + y1) / 2, 0.10, nog, 0.002)
    bloco("bancada_a_gaveta_forno", 0.02, 0.597, 0.15, -1.71, -1.75, 0.10, nog, 0.002)
    _pos(K.forno_encastrar(nome="T1_forno", mats=m), -1.72, -1.75, 0.265, 90)
    for i in range(2):                               # bancada_b: two 0,675 fronts facing +Y (X −1,7…−0,35)
        bloco(f"bancada_b_frente{i}", 0.672, 0.02, 0.76, -1.7 + 0.3375 + 0.675 * i, -2.71, 0.10, nog, 0.002)
    bloco("tampo_a", 0.62, 2.60, 0.02, -1.99, -2.0, 0.88, m["travertino"], 0.002)
    caixa_furada("tampo_b", 1.35, 0.62, 0.02, -1.005, -2.99, 0.88, m["travertino"], (-1.30, -3.0, 0.50, 0.38, 0.02))
    inox = M.metal_escovado("contexto_inox", "#B9BBBC", 0.3, 0.5)
    bloco("lava_fundo", 0.50, 0.38, 0.01, -1.30, -3.0, 0.68, inox, 0.002)
    for nome, w, d, x, y in (("e", 0.008, 0.38, -1.546, -3.0), ("d", 0.008, 0.38, -1.054, -3.0),
                             ("f", 0.50, 0.008, -1.30, -3.186), ("t", 0.50, 0.008, -1.30, -2.814)):
        bloco(f"lava_{nome}", w, d, 0.20, x, y, 0.68, inox, 0.002)
    # the brushed-brass gooseneck mixer behind the sink (user 2026-12-08: «as torneiras … estão horríveis») and the
    # 60 cm frameless hob, controls towards the cook (+X)
    _pos(K.torneira_cozinha(nome="T1_torneira_cozinha", alcance=0.22, mat=lat, mats=m), -1.30, -3.24, 0.90, 180)
    _pos(K.placa_inducao(nome="T1_placa", largura=0.60, prof=0.50, mats=m), -2.0, -1.75, 0.90, 90)
    bloco("suspenso", 0.35, 2.30, 0.80, -2.125, -2.15, 1.45, nog, 0.002)
    bloco("suspenso_led", 0.012, 2.20, 0.006, -1.97, -2.15, 1.444, m["led_quente"], 0.002)
    P._luz("contexto_luz_cozinha", "AREA", 45, (-1.99, -2.15, 1.44), (0.05, 2.20), rot=(math.pi, 0, 0))
    bloco("frigorifico", 0.598, 0.60, 2.30, -0.05, -3.0, 0.10, nog, 0.002)    # on the recessed plinth, 3 mm gaps
    bloco("frigorifico_plinto", 0.598, 0.52, 0.10, -0.05, -3.04, 0.0, escuro, 0.002)
    for k, z in enumerate((0.822, 1.877)):
        bloco(f"frigorifico_junta{k}", 0.596, 0.004, 0.003, -0.05, -2.699, z, escuro, 0.0005)
    _pos(T.prateleira_cozinha(mats=m), -1.15, -3.3, 0.0, 180)
    _pos(T.loica_prateleira(mats=m), -1.15, -3.3, 1.55, 180)
    _pos(D.tabua_cortar(nome="T1_tabua_cortar", mats=m), -2.12, -1.15, 0.90, 90)
    _pos(D.jarra_colheres(nome="T1_jarra_colheres", mats=m), -2.15, -1.42, 0.90)
    _pos(D.vasos_ervas(nome="T1_ervas", mats=m), -0.575, -3.125, 0.90)
    # living: the ribbed TV wall (2,05 wide from the window corner), the unit, the TV, the canvas beside the slats
    _pos(T.painel_ripado(nome="T1_parede_ripada", largura=2.05, altura=TETO, led="rasante", mats=m), -2.3, 2.275, 0.0, 90)
    frente_ripado = -2.3 + 0.029
    _pos(P.movel_tv_suspenso(nome="T1_movel_tv", largura=1.60, prof=0.40, altura=0.35, base=0.25, led=True,
                             madeira="nogueira_t1", mats=m), frente_ripado + 0.20, 2.15, 0.0, 90)
    _pos(P.televisor(nome="T1_tv", mats=m), frente_ripado + 0.015, 2.15, 0.95, 90)
    _pos(T.jarra_terracota(), -2.11, 1.50, 0.60)
    _pos(D.livro("T1_livro_tv1", 0.28, 0.22, 0.03, "capa_creme", m), -2.10, 2.78, 0.60, 94)
    _pos(D.livro("T1_livro_tv2", 0.25, 0.19, 0.025, "tela_areia", m), -2.10, 2.77, 0.63, 84)
    _pos(T.tela_sol(), -2.3, 0.905, 1.15, 90)
    _pos(P.tapete_boucle(nome="T1_tapete_sala", largura=1.85, prof=1.75,
                         mats=Q.com(m, la_boucle="la_juta", debrum_ferrugem="debrum_terracota")), -0.025, 2.175)
    soltas = [(0.66, "linho_terracota", (0.50, 0.50), -6, False), (0.44, "boucle_creme", (0.50, 0.50), 4, True),
              (0.0, "linho_areia", (0.60, 0.30), 2, False)]
    _pos(P.sofa_baixo(nome="T1_sofa", largura=2.00, prof=0.95, altura=0.78, assentos=3, soltas=soltas,
                      tecido="boucle_creme", mats=m), 0.875, 2.15, 0.0, -90)
    # the throw across the window-side arm (sofa-local x −0,89, y −0,16 → turned −90°)
    _pos(D.manta_dobrada(nome="T1_manta", mats=m), 0.875 - 0.16, 2.15 + 0.89, 0.636, -90)
    _pos(T.mesa_centro_redonda(mats=m), -0.45, 2.15, 0.012)
    _pos(D.livros_com_vela(nome="T1_livros_vela", mats=m), -0.60, 2.05, 0.36, 12)
    _pos(D.taca_madeira(nome="T1_taca_madeira"), -0.32, 2.32, 0.36)
    _pos(T.oliveira(), -1.18, 2.96)
    _pos(P.candeeiro_pe(nome="T1_candeeiro_pe", altura=1.60, abajur_d=0.30, mats=m), 1.15, 0.95)
    m["voile_t1"] = D.voile_linho("T1_voile_linho_creme", cor="#E2D8C8", opacidade=0.72)
    mc = Q.com(m, voile="voile_t1")
    _pos(D.cortinado_onda(nome="T1_cortinado_sala_e", largura=0.55, altura=2.48, mats=mc), -0.875, 3.24, 0.0, 0)
    _pos(D.cortinado_onda(nome="T1_cortinado_sala_d", largura=0.55, altura=2.48, mats=mc), 1.575, 3.24, 0.0, 0)
    # dining: walnut table for three, the chairs facing it (two towards the window, one at the end)
    _pos(T.mesa_jantar_retangular(mats=m), -1.20, 0.225)
    cad = Q.com(m, nogueira_macica="nogueira_t1")
    for k, (x, y, rz) in enumerate(((-1.45, -0.41, 182), (-0.85, -0.41, 177), (-0.34, 0.225, -88))):
        _pos(P.cadeira_jantar(nome=f"T1_cadeira{k}", estofo="boucle_creme", mats=cad), x, y, 0.0, rz)
    _pos(P.pendente_linear(nome="T1_pendente_linear", comprimento=0.75, altura_base=1.55, teto=TETO, mats=m),
         -1.20, 0.225)
    _pos(T.centro_mesa_oval(mats=m), -1.20, 0.25, 0.75, 4)
    # hall
    roupeiro("roupeiro_hall", 1.50, 0.50, 0.60, -2.55, math.radians(90), 3, {"lacado": nog})
    _pos(T.consola_pe(mats=m), 2.075, -2.35, 0.0, -90)
    _pos(T.espelho_aro_nogueira(mats=m), 2.30, -2.35, 0.0, -90)
    _pos(V.jarra_ramos(nome="T1_jarra_hall", altura=0.26, mats=m), 2.06, -2.62, 0.85)
    _pos(V.taca_pedra(nome="T1_taca_chaves", d=0.15, mats=m), 2.06, -2.12, 0.85)
    _pos(V.pendente_papel(nome="T1_pendente_hall", d=0.45, altura_base=2.05, teto=TETO, mats=m), 1.20, -1.40)
    _pos(P.tapete_boucle(nome="T1_tapete_hall", largura=1.20, prof=0.80,
                         mats=Q.com(m, la_boucle="la_juta", debrum_ferrugem="linho")), 1.25, -1.30)
    return [
        R.camara(sc, "sala", (1.70, -0.80, 1.55), (-0.95, 2.45, 0.85), 20, (1600, 1066)) + (None,),
        R.camara(sc, "parede_tv", (2.05, 2.35, 1.45), (-2.30, 2.05, 1.10), 24, (1400, 1000)) + (None,),
        R.camara(sc, "sofa", (-1.55, 1.15, 1.10), (0.90, 2.25, 0.50), 28, (1400, 1000)) + (None,),
        R.camara(sc, "mesa_centro", (-1.25, 1.15, 0.95), (-0.45, 2.15, 0.30), 35, (1400, 1000)) + (None,),
        R.camara(sc, "tela_sol", (-0.45, 0.75, 1.40), (-2.30, 0.95, 1.40), 30, (1100, 1300)) + (None,),
        R.camara(sc, "jantar", (0.95, -1.65, 1.60), (-1.30, 0.40, 0.70), 24, (1500, 1100)) + (None,),
        R.camara(sc, "cadeira", (-0.25, -1.35, 1.00), (-1.20, -0.35, 0.52), 35, (1000, 1300)) + (None,),
        R.camara(sc, "cozinha", (1.00, -0.25, 1.60), (-1.60, -2.60, 1.10), 22, (1400, 1000)) + (None,),
        R.camara(sc, "prateleira", (-0.75, -1.65, 1.55), (-1.20, -3.20, 1.45), 30, (1400, 1000)) + (None,),
        R.camara(sc, "hall", (0.70, -0.55, 1.60), (2.10, -2.60, 1.00), 22, (1100, 1300)) + (None,),
        R.camara(sc, "consola", (1.05, -2.05, 1.30), (2.20, -2.38, 0.95), 26, (1100, 1300)) + (None,),
    ]


# --- bedroom: plan x 4,65–7,6, z 0–3,95 → X = x − 6,1, Y = 2,0 − z ---------------------------------------------------

def cena_t1_q1(sc, R):
    """T1 bedroom as mobiliario.json t1: the full-width dark-walnut ribbed headboard panel with a warm light line on
    top, the double bed on a cream bouclé base, warm-white linen with a terracotta throw, two sleeping pillows plus
    terracotta and bouclé ones, walnut bedside tables with travertine tops, low amber smoked-glass pendants, the
    textured cream wool rug, the sand-and-terracotta horizon canvas in a walnut box frame, cream linen curtains; the
    walnut wardrobe (context)."""
    m = T.mats_t1()
    piso, cal, teto = _casca_t1()
    casca(R, sc, -1.45, 1.50, -1.95, 2.0, {
        "n": [(-0.85, 0.65, 0.9, 2.2, "janela")],
        "w": [(0.9, 1.7, 0.0, 2.05, "porta", 0.05)],
    }, fill=40, piso=piso, cal=cal, folha=m["nogueira_t1"], puxador=m["latao_t1"], teto_mat=teto)
    _sol(sc, elev=24.0, azimute=-10.0, forca=13.0)
    # 1,10 wide (was 1,60) and against the north wall (Y 0,90–2,00), so 0,72 stays free between it and the foot of the
    # bed to reach the bed's east side (user 2026-12-09: «o armário tem de ser um pouco mais pequeno de forma a dar
    # espaço para passar para aquele lado da cama»)
    roupeiro("roupeiro_q1", 1.10, 0.60, 1.20, 1.45, math.radians(-90), 2, {"lacado": m["nogueira_t1"]})
    _pos(T.painel_ripado(nome="T1_cabeceira_ripada", largura=2.95, altura=1.20, fundo=0.04, led="cima", mats=m),
         0.025, -1.95, 0.0, 180)
    _pos(P.tapete_boucle(nome="T1_tapete_q1", largura=2.55, prof=1.60,
                         mats=Q.com(m, la_boucle="la_creme", debrum_ferrugem="linho")), 0.025, -0.60)
    cama_xy, col = (0.02, -0.86), (1.60, 2.00)
    terr = Q.com(m, linho_ferrugem="linho_terracota")
    _pos(P.cama_estofada(nome="T1_cama", colchao=col, mats=Q.com(m, linho_areia="boucle_creme")), *cama_xy, 0.0, 180)
    _pos(D.edredao(nome="T1_edredao", colchao=col, mats=m, semente=13), *cama_xy, 0.0, 180)
    _pos(D.manta_pes(nome="T1_manta_pes", colchao=col, mats=terr), *cama_xy, 0.0, 180)
    _pos(D.almofadas_cama(nome="T1_almofadas_cama", colchao=col, cabeceira_y=1.03, mats=terr), *cama_xy, 0.0, 180)
    for k, x in enumerate((-1.075, 1.115)):
        _pos(T.mesa_cabeceira_travertino(nome=f"T1_mesa_cabeceira{k}", mats=m), x, -1.69, 0.0, 180)
        _pos(P.pendente_globo(nome=f"T1_pendente_q1_{k}", diametro=0.25, altura_base=1.0, teto=TETO, mats=m), x, -1.67)
    _pos(D.livro("T1_livro_mc0", 0.22, 0.15, 0.03, "capa_creme", m), -1.00, -1.60, 0.50, 186)
    _pos(D.livro("T1_livro_mc0b", 0.20, 0.14, 0.025, "capa_terracota", m), -1.005, -1.605, 0.53, 176)
    _pos(D.copo_agua(nome="T1_copo_agua", mats=m), -1.20, -1.58, 0.50)
    _pos(D.livro("T1_livro_mc1", 0.21, 0.15, 0.028, "tela_areia", m), 1.04, -1.60, 0.50, 172)
    # the vase on the outer front corner and its twigs kept below the amber globe (base 1,00)
    jq = _pos(V.jarra_ramos(nome="T1_jarra_q1", altura=0.22, mats=m), 1.25, -1.56, 0.50)
    for o in jq.children:
        if o.name.endswith("_ramos"):
            o.scale = (0.55, 0.55, 0.55)
    _pos(V.quadro_moldura(nome="T1_quadro_q1", largura=1.00, altura=0.70, arte="horizonte_t1", moldura="nogueira_t1",
                          passe=0.0, caixa=True, mats=m), -1.45, -0.10, 1.20, 90)
    m["voile_t1"] = D.voile_linho("T1_voile_linho_creme", cor="#E2D8C8", opacidade=0.72)
    # the 1,90 curtain track with its linen in two 0,55 panels drawn open, so the low sun reaches the bed
    for lado, x in (("e", -0.775), ("d", 0.575)):
        _pos(D.cortinado_onda(nome=f"T1_cortinado_q1_{lado}", largura=0.55, altura=2.48,
                              mats=Q.com(m, voile="voile_t1")), x, 1.94, 0.0, 0)
    return [
        R.camara(sc, "q1", (0.60, 1.75, 1.60), (-0.20, -1.30, 0.70), 18, (1600, 1100)) + (None,),
        R.camara(sc, "cama", (1.25, 0.05, 1.20), (-0.30, -1.20, 0.55), 26, (1400, 1000)) + (None,),
        R.camara(sc, "cabeceira", (0.05, -0.20, 1.30), (1.10, -1.85, 0.80), 30, (1100, 1300)) + (None,),
        R.camara(sc, "quadro", (0.90, -0.30, 1.45), (-1.45, -0.10, 1.50), 30, (1400, 1000)) + (None,),
    ]


# --- bathroom: plan x 4,65–7,6, z 4,05–6,6 → X = x − 6,1, Y = 5,3 − z ------------------------------------------------

def cena_t1_wc(sc, R):
    """T1 bathroom («um pequeno spa»): the level sand-microcement shower 1,20 × 1,10 behind two fixed glass panels
    with brushed-brass profiles, the brass shower set, the freestanding oval bath in matt white mineral resin with its
    brass floor filler and a walnut tray across it (amber candle, book, sponge), the wall-hung WC on its pre-wall, the
    floating walnut vanity with a travertine top, the vessel basin and a tall brass mixer, the round backlit mirror,
    the brass towel rail with sand and terracotta towels, the walnut stool with a folded towel and an oil bottle;
    60 × 60 travertine floor, 120 × 60 to the ceiling in the shower and behind the bath, cream lime elsewhere."""
    m = T.mats_t1()
    cal = R.wc_cq(sc, -1.45, 1.50, -1.30, 1.25,
                  azulejo=(("n", 0.30, 1.50), ("e", 0.15, 1.25), ("s", -0.20, 1.50), ("e", -1.30, -0.45)),
                  luzes=((-0.45, 0.55), (0.90, 0.70), (0.60, -0.85)))
    pw = G.prisma_arredondado("contexto_preparede", 0.18, 0.55, 1.10, 0.004, 0.003)
    pw.location.x, pw.location.y = -1.45 + 0.09, -0.425
    M.aplicar(pw, cal)
    _pos(W.sanita_suspensa(nome="T1_sanita", mats=m), -1.27, -0.425, 0.0, 90)
    lv = _pos(T.movel_lavatorio_pousar(mats=m, torneira=False), -0.25, 1.25, 0.0, 0)
    for o, (x, y) in ((W.doseador(nome="T1_doseador", mats=m), (-0.33, -0.36)),
                      (W.frasco_ambar(nome="T1_frasco_ambar", mats=m), (-0.38, -0.24)),
                      (W.tabuleiro_travertino(nome="T1_saboneteira", mats=m), (0.31, -0.41))):
        o.parent = lv
        o.location = (x, y, 0.90)
    sc_, _ = D._importar("potted_plant_04", "T1_suculenta")
    sc_.parent = lv
    sc_.location = (-0.33, -0.09, 0.90)
    # the basin mixer on the wall, centred over the bowl (spout axis 1,165, outlet ≈ 0,11 over the rim, landing 3 cm
    # behind the bowl's centre), lever on the right; the round mirror raised 15 cm to clear it (user 2026-12-08: «a
    # torneira é suposto estar neste sítio ou há um placement um pouco mais aesthetic?» — a deck mixer centred behind
    # the Ø 0,40 bowl does not fit the 0,50 top)
    _pos(W.torneira_parede(nome="T1_torneira_lavatorio", bica=0.20, mats=m), -0.25, 1.25, 1.165)
    _pos(W.espelho_retroiluminado(nome="T1_espelho_wc", largura=0.70, altura=0.70, raio=0.35, base=1.25, mats=m),
         -0.25, 1.25, 0.0, 0)
    _pos(W.base_duche(nome="T1_base_duche", largura=1.20, prof=1.10, mats=Q.com(m, resina="microcimento_areia")),
         0.90, 0.70)
    # the side glass runs the tray's full depth (1,10, was 0,80 and stopped 30 cm short of the front corner, leaving
    # a slot by the vanity), both panels stand ON the tray edge (they hung 2 cm over the floor just outside it), and the
    # stabiliser rail crosses at the front over the 0,60 entry, capping the front glass — it ran at mid-depth beside
    # the rain head and read as the shower arm (user 2026-12-08: «uma parte do vidro que não está bem placed»)
    _pos(W.resguardo_vidro(nome="T1_resguardo1", largura=1.10, altura=2.00, base=0.02, parede="dir", barra=-1.195,
                           barra_pos=0.015, barra_alt=-0.012, mats=m), 0.305, 0.70, 0.0, 90)
    _pos(W.resguardo_vidro(nome="T1_resguardo2", largura=0.60, altura=2.00, base=0.02, parede="dir", barra=0,
                           mats=m), 1.20, 0.155, 0.0, 0)
    _pos(W.chuveiro_conjunto(nome="T1_chuveiro", mats=m), 1.50, 0.75, 0.0, -90)
    _pos(T.banheira_oval(mats=m), 0.65, -0.875)
    _pos(T.torneira_chao(mats=m), 0.02, -0.40)
    tt = _pos(W.tabuleiro_teca(nome="T1_tabuleiro_banheira", comprimento=0.82, largura=0.22,
                               mats=Q.com(m, teca="nogueira_t1")), 0.85, -0.875, 0.592, 90)
    for o, loc in ((D.vela_copo(nome="T1_vela_banho", mats=m), (-0.17, 0.0, 0.012)),
                   (D.livro("T1_livro_banho", 0.20, 0.14, 0.022, "capa_creme", m), (0.02, 0.0, 0.012)),
                   (W.esponja_natural(nome="T1_esponja", mats=m), (0.22, 0.02, 0.012))):
        o.parent = tt
        o.location = loc
    tw = _pos(W.toalheiro_eletrico(nome="T1_toalheiro", largura=0.50, altura=0.80, base=0.90, mats=m), -0.45, -1.30,
              0.0, 180)
    for nome_t, raio, frente, tras, mat, k in (("T1_toalha_banho1", 0.026, 0.42, 0.30, "toalha_areia", 6),
                                              ("T1_toalha_banho2", 0.043, 0.36, 0.26, "toalha_areia", 6),
                                              ("T1_toalha_rosto", 0.026, 0.20, 0.15, "toalha_terracota", 1)):
        t = W.toalha_varao(nome_t, largura=0.40 if k == 6 else 0.34, frente=frente, tras=tras, raio=raio, mat=mat,
                           mats=m, semente=k + int(raio * 100))
        t.parent = tw
        t.location = (0, -0.06, W.barra_z(0.90, 0.80, 7, k))
    bq = _pos(T.banquinho(mats=m), -0.425, -0.975, 0.0, 8)
    td = T.toalha_dobrada(mats=m)
    td.parent, td.location = bq, (0.0, 0.01, 0.45)
    fo = W.frasco_ambar(nome="T1_oleo_banho", mats=m)
    fo.parent, fo.location = bq, (0.10, -0.10, 0.45 + 0.047)
    return [
        R.camara(sc, "wc", (-1.25, 0.55, 1.60), (0.80, -0.35, 0.90), 16, (1500, 1100)) + (None,),
        R.camara(sc, "lavatorio", (0.30, -0.45, 1.45), (-0.25, 1.20, 1.05), 26, (1100, 1400)) + (None,),
        R.camara(sc, "banheira", (-0.95, 0.55, 1.45), (0.65, -0.90, 0.55), 22, (1400, 1000)) + (None,),
        R.camara(sc, "duche", (-0.65, -0.35, 1.60), (1.00, 0.80, 1.00), 20, (1100, 1400)) + (None,),
        R.camara(sc, "banquinho", (-0.15, 0.15, 1.10), (-0.45, -1.05, 0.50), 32, (1300, 1100)) + (None,),
    ]


CENAS = {"t1_sala": cena_t1_sala, "t1_q1": cena_t1_q1, "t1_wc": cena_t1_wc}

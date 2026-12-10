"""Close-up approval renders of library pieces, each saved beside its reference image (rulebook 10 §5: every piece is
approved in a close-up next to its reference). Run inside Blender:

  blender -b --factory-startup -P ferramentas/biblioteca/render_peca.py -- --cena cq_sala --saida _trabalho/biblioteca
          [--amostras 160] [--so <camera>[,<camera>…]] [--pre]

Outputs (git-ignored): <saida>/<cena>_<camera>.png, <cena>_<camera>_vs_ref.png (render | reference), <cena>.blend.
References stay local (`_trabalho/referencias/`, copyright)."""
import argparse
import math
import os
import random
import sys

import bpy
from mathutils import Vector

AQUI = os.path.dirname(os.path.abspath(__file__))
BOB = os.path.abspath(os.path.join(AQUI, "..", ".."))
sys.path.insert(0, os.path.join(BOB, "ferramentas"))
from biblioteca import geometria as G  # noqa: E402
from biblioteca import materiais as M  # noqa: E402
from biblioteca import pecas_cq  # noqa: E402
from biblioteca import decoracao_cq as D  # noqa: E402
from biblioteca import casa_banho_cq as W  # noqa: E402
from biblioteca import divisoes_cq as V  # noqa: E402
from biblioteca import cenas_mq  # noqa: E402
from biblioteca import cenas_t1  # noqa: E402

REFS = os.path.join(BOB, "_trabalho", "referencias")


def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--cena", default="cq_sala")
    ap.add_argument("--saida", default=os.path.join(BOB, "_trabalho", "biblioteca"))
    ap.add_argument("--amostras", type=int, default=160)
    ap.add_argument("--so", default=None)
    ap.add_argument("--pre", action="store_true", help="quick preview: 1/2 resolution, 48 samples")
    return ap.parse_args(a)


def limpar():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    return sc


def gpu(sc, amostras):
    sc.render.engine = "CYCLES"
    try:
        pr = bpy.context.preferences.addons["cycles"].preferences
        for tipo in ("OPTIX", "CUDA"):
            try:
                pr.compute_device_type = tipo
                pr.get_devices()
                if any(d.type == tipo for d in pr.devices):
                    break
            except TypeError:
                continue
        for d in pr.devices:
            d.use = d.type != "CPU"
        sc.cycles.device = "GPU" if any(d.use for d in pr.devices) else "CPU"
    except Exception as e:  # CPU fallback
        print("GPU:", e)
    sc.cycles.samples = amostras
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.max_bounces = 8
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = -0.25
    sc.render.image_settings.file_format = "PNG"


def plano(nome, sx, sy, mat, loc=(0, 0, 0), rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    ob = bpy.context.active_object
    ob.name = nome
    ob.scale = (sx, sy, 1)
    bpy.ops.object.transform_apply(scale=True)
    M.aplicar(ob, mat)
    return ob


def sala_cq(sc, tapete=True):
    """A warm room corner: oak floor, warm plaster back wall, a window wall on the left letting in low sun, jute rug."""
    piso = M.textura("CQ_piso_carvalho", "wood_floor", 1.70, rug_mult=0.9, normal=0.6, brilho=0.95)
    reboco = M.textura("CQ_reboco", "painted_plaster_wall", 2.0, tinta="#D9CDBA", rug_add=0.2, normal=0.4)
    plano("piso", 9, 9, piso)
    plano("parede_fundo", 9, 2.7, reboco, loc=(0, 1.62, 1.35), rot=(math.radians(90), 0, 0))
    # left wall with a tall opening (the window) between y = -1.6 and 0.9
    plano("parede_esq_a", 2.2, 2.7, reboco, loc=(-2.6, 2.0 + 0.9, 1.35), rot=(math.radians(90), 0, math.radians(90)))
    plano("parede_esq_b", 3.0, 2.7, reboco, loc=(-2.6, -1.6 - 1.5, 1.35), rot=(math.radians(90), 0, math.radians(90)))
    plano("parede_esq_topo", 2.5, 0.35, reboco, loc=(-2.6, -0.35, 2.52), rot=(math.radians(90), 0, math.radians(90)))
    plano("parede_dir", 9, 2.7, reboco, loc=(3.3, 0, 1.35), rot=(math.radians(90), 0, math.radians(90)))
    if tapete:
        tap = pecas_cq.tapete_boucle(nome="CQ_tapete_boucle", largura=3.0, prof=2.2, mats=pecas_cq.mats_cq())
        tap.location = (0.25, 0.25, 0.0)
    # light: low warm sun through the window + soft sky + a window-sized fill
    sol = bpy.data.lights.new("sol", "SUN")
    sol.energy = 4.6
    sol.angle = math.radians(1.2)
    sol.color = (1.0, 0.76, 0.52)
    so = bpy.data.objects.new("sol", sol); sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(74), 0, math.radians(-40))      # from the left window, ≈ 16° above the horizon
    fill = bpy.data.lights.new("janela", "AREA")
    fill.shape = "RECTANGLE"; fill.size = 2.4; fill.size_y = 2.2
    fill.energy = 260; fill.color = (1.0, 0.92, 0.82)
    fo = bpy.data.objects.new("janela", fill); sc.collection.objects.link(fo)
    fo.location = (-2.5, -0.35, 1.35)
    fo.rotation_euler = (0, math.radians(-90), 0)
    w = bpy.data.worlds.new("mundo"); sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    hdr = os.path.join(M.ATIVOS, "kloofendal_38d_partly_cloudy_puresky")
    hdri = [f for f in os.listdir(hdr) if f.lower().endswith((".hdr", ".exr"))] if os.path.isdir(hdr) else []
    if hdri:
        env = w.node_tree.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(os.path.join(hdr, hdri[0]))
        w.node_tree.links.new(env.outputs["Color"], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (0.75, 0.82, 0.95, 1)
    bg.inputs["Strength"].default_value = 0.22


def camara(sc, nome, pos, alvo, lente, res):
    cd = bpy.data.cameras.new(nome)
    cd.lens = lente
    cd.sensor_width = 36
    co = bpy.data.objects.new(nome, cd); sc.collection.objects.link(co)
    co.location = pos
    d = Vector(alvo) - Vector(pos)
    co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return co, res


def lado_a_lado(render_png, ref_path, saida_png, gap=16):
    """render | reference, same height (the reference scaled), on a warm-grey band."""
    import numpy as np
    a = bpy.data.images.load(render_png)
    b = bpy.data.images.load(ref_path)
    ha, wa = a.size[1], a.size[0]
    nb = max(1, round(b.size[0] * ha / b.size[1]))
    b.scale(nb, ha)
    pa = np.array(a.pixels[:], dtype=np.float32).reshape(ha, wa, 4)
    pb = np.array(b.pixels[:], dtype=np.float32).reshape(ha, nb, 4)
    sep = np.ones((ha, gap, 4), dtype=np.float32) * np.array([0.85, 0.83, 0.80, 1.0], dtype=np.float32)
    out = np.concatenate([pa, sep, pb], axis=1)
    img = bpy.data.images.new("lado", out.shape[1], ha, alpha=False)
    img.pixels = out.ravel()
    img.filepath_raw = saida_png
    img.file_format = "PNG"
    img.save()


def ref_de(rid):
    import json
    cat = json.load(open(os.path.join(BOB, "conhecimento", "design", "referencias", "catalogo.json"), encoding="utf-8"))
    for r in cat["imagens"]:
        if r["id"] == rid:
            return os.path.join(BOB, r["caminho"].replace("/", os.sep))
    return None


def cena_cq_sala(sc):
    sala_cq(sc)
    mats = pecas_cq.mats_cq()
    sofa = pecas_cq.sofa_baixo(mats=mats)
    sofa.location = (0.0, 1.08, 0)
    mc = pecas_cq.mesa_centro_travertino(mats=mats, altura=0.308)          # 0,32 overall, standing on the rug
    mc.location = (0.05, -0.34, 0.012)                       # on the rug, ≈ 42 cm in front of the sofa
    cp = pecas_cq.candeeiro_pe(mats=mats)
    cp.location = (1.42, 1.30, 0.0)                          # beside the sofa's right arm
    # kitchen pass-through stand-in (context only, not a library piece): a 1,60 × 0,60 × 0,90 counter + 3 amber globes
    bal = G.prisma_arredondado("contexto_balcao", 0.60, 1.60, 0.90, 0.01, 0.004)
    bal.location = (-1.85, 0.95, 0.45)
    M.aplicar(bal, mats["nogueira"])
    tampo = G.prisma_arredondado("contexto_tampo", 0.64, 1.64, 0.02, 0.01, 0.004)
    tampo.location = (-1.85, 0.95, 0.91)
    M.aplicar(tampo, mats["travertino"])
    for k, y in enumerate((0.45, 0.95, 1.45)):
        gl = pecas_cq.pendente_globo(nome=f"CQ_pendente_globo{k}", mats=mats, altura_base=1.65, teto=2.60)
        gl.location = (-1.85, y, 0.0)
    ap = pecas_cq.aparador_canelado(mats=mats)
    ap.location = (2.40, 1.62 - 0.21, 0.0)                    # against the back wall, right of the floor lamp
    mt = pecas_cq.movel_tv_suspenso(mats=mats)
    mt.location = (3.30 - 0.20, -0.35, 0.0)                   # on the right wall, front facing −x
    mt.rotation_euler = (0, 0, math.radians(-90))
    tv = pecas_cq.televisor(mats=mats)
    tv.location = (3.30 - 0.015, -0.35, 0.98)
    tv.rotation_euler = (0, 0, math.radians(-90))
    # decoration (T3 list): coffee table, sideboard, wall, TV unit, window, sofa arm
    md = D.mats_deco()
    lv = D.livros_com_vela(mats=md); lv.location = (-0.25, -0.40, 0.012 + 0.32)
    tc = D.taca_madeira(); tc.location = (0.30, -0.30, 0.012 + 0.32)
    ga = D.grupo_aparador(); ga.location = (2.05, 1.42, 0.75)
    cm = D.candeeiro_mesa(mats=md); cm.location = (2.95, 1.45, 0.75)
    ta = D.tela_abstrata(mats=md); ta.location = (2.40, 1.62 - 0.02, 1.15)
    l1 = D.livro("CQ_livro_tv1", 0.28, 0.22, 0.03, "tela_creme", md); l1.location = (3.12, -0.85, 0.60)
    l1.rotation_euler.z = math.radians(-90)
    pv, _ = D._importar("potted_plant_04", "CQ_vaso_tv"); pv.location = (3.12, -0.60, 0.60)
    cr = D.cortinado_onda(mats=md); cr.location = (-2.55, -0.35, 0.0); cr.rotation_euler.z = math.radians(90)
    mn = D.manta_dobrada(mats=md); mn.location = (-1.04, 0.92, 0.636)     # on the arm top (body 0,64, smoothed)
    ol, _ = D._importar("potted_plant_01", "CQ_oliveira_substituta"); ol.location = (-1.38, 1.38, 0.0)
    tb = D.tabua_cortar(mats=md); tb.location = (-2.05, 1.50, 0.92)
    jc = D.jarra_colheres(mats=md); jc.location = (-1.95, 1.20, 0.92)
    fr = D.fruteira(mats=md); fr.location = (-1.80, 0.75, 0.92)
    ev = D.vasos_ervas(mats=md); ev.location = (-2.0, 0.45, 0.92); ev.rotation_euler.z = math.radians(70)
    cad = pecas_cq.cadeirao_moldura(mats=mats)
    cad.location = (1.80, -0.38, 0)
    cad.rotation_euler = (0, 0, math.radians(-128))          # facing the sofa, as in REF-CQ-24
    return [
        camara(sc, "conjunto", (-1.45, -3.05, 1.18), (0.55, 0.55, 0.42), 30, (1600, 1066)) + ("REF-CQ-04",),
        camara(sc, "cadeirao", (0.35, 0.55, 0.98), (1.80, -0.38, 0.40), 42, (1100, 1400)) + ("REF-CQ-24",),
        camara(sc, "cadeirao_tras", (2.75, -2.05, 1.05), (1.75, -0.30, 0.40), 40, (1100, 1400)) + ("REF-CQ-24",),
        camara(sc, "sofa_perto", (-0.55, -0.55, 0.92), (0.15, 0.95, 0.42), 40, (1400, 1000)) + ("REF-CQ-04",),
        camara(sc, "sofa_tras", (1.35, 3.7, 1.45), (0.0, 1.05, 0.45), 30, (1400, 1000)) + (None,),
        camara(sc, "mesa_centro_perto", (1.30, -1.95, 0.88), (0.05, -0.20, 0.17), 40, (1400, 1000)) + ("REF-CQ-32",),
        camara(sc, "candeeiros", (-0.65, -2.55, 1.35), (0.75, 0.55, 1.05), 30, (1400, 1000)) + ("REF-CQ-32",),
        camara(sc, "candeeiro_pe_perto", (0.45, -0.35, 1.05), (1.42, 1.30, 0.82), 35, (1000, 1400)) + ("REF-CQ-32",),
        camara(sc, "balcao_globos", (-0.55, -0.85, 1.55), (-1.85, 0.95, 1.45), 35, (1000, 1300)) + (None,),
        camara(sc, "aparador_perto", (1.55, -0.35, 1.10), (2.40, 1.40, 0.45), 40, (1400, 1000)) + ("REF-CQ-07",),
        camara(sc, "movel_tv", (0.75, 1.15, 1.35), (3.20, -0.35, 0.75), 32, (1400, 1000)) + ("REF-CQ-05",),
        camara(sc, "decoracao", (-0.20, -1.85, 1.25), (0.9, 0.6, 0.65), 32, (1500, 1000)) + (None,),
        camara(sc, "manta_cortinado", (-0.05, -1.05, 1.15), (-1.45, 0.85, 0.70), 35, (1400, 1000)) + (None,),
        camara(sc, "cozinha_deco", (-0.75, -0.25, 1.45), (-1.90, 0.85, 1.00), 38, (1400, 1000)) + (None,),
        camara(sc, "tapete_perto", (-0.45, -1.75, 0.62), (-1.05, -0.72, 0.02), 45, (1400, 1000)) + ("REF-BR-14",),
    ]


def cena_cq_jantar(sc):
    """The dining set in its own context: oval walnut table, six chairs, the linear pendant over it (lesson L23)."""
    sala_cq(sc, tapete=False)
    mats = pecas_cq.mats_cq()
    mesa = pecas_cq.mesa_jantar_oval(mats=mats)
    mesa.location = (0.0, 0.35, 0.0)
    # six chairs, two on each side and one at each end (user 2026-12-02: «2 de cada lado e 1 em cada ponta»);
    # each faces the table (its front is −y)
    for k, (x, y, rz) in enumerate(((-0.42, -0.27, 180), (0.42, -0.27, 180), (-0.42, 0.97, 0), (0.42, 0.97, 0),
                                     (-1.02, 0.35, 90), (1.02, 0.35, -90))):
        c = pecas_cq.cadeira_jantar(nome=f"CQ_cadeira_jantar{k}", mats=mats)
        c.location = (x, y, 0.0)
        c.rotation_euler = (0, 0, math.radians(rz + (k * 7 % 5 - 2)))      # chairs never perfectly aligned
    pl = pecas_cq.pendente_linear(mats=mats, altura_base=1.55, teto=2.60)
    pl.location = (0.0, 0.35, 0.0)
    return [
        camara(sc, "jantar", (2.15, -1.75, 1.95), (0.0, 0.35, 0.55), 32, (1500, 1100)) + ("REF-CQ-06",),
        camara(sc, "cadeira_perto", (0.95, -1.25, 0.95), (0.0, -0.27, 0.55), 45, (1000, 1300)) + ("REF-CQ-06",),
        camara(sc, "mesa_perto", (0.75, -0.55, 1.55), (-0.05, 0.40, 0.74), 35, (1400, 1000)) + ("REF-CQ-06",),
    ]


def quarto_cq(sc):
    """The T3 master bedroom (q1) as in mobiliario.json t3_proposta: the bed's head wall at y = 1,04 (the bed's origin at
    0, 0), the window wall on the left at x = −0,83 with the bed against it (window 1,00 wide, 0,20–1,20 from the head
    wall, sill 0,90, head 2,20), the right wall at x = 2,17; plaster, oak floor, low sun through the window."""
    piso = M.textura("CQ_piso_carvalho", "wood_floor", 1.70, rug_mult=0.9, normal=0.6, brilho=0.95)
    reboco = M.textura("CQ_reboco", "painted_plaster_wall", 2.0, tinta="#D9CDBA", rug_add=0.2, normal=0.4)
    caixilho = M.simples("contexto_caixilho", "#E6E1D8", rug=0.35)
    r90 = math.radians(90)
    xw, xd, yf = -0.83, 2.17, 1.04
    y0, y1, peit, verga = -0.16, 0.84, 0.90, 2.20
    plano("piso", 9, 9, piso)
    plano("parede_fundo", xd - xw, 2.7, reboco, loc=((xw + xd) / 2, yf, 1.35), rot=(r90, 0, 0))
    plano("parede_dir", 6, 2.7, reboco, loc=(xd, yf - 3, 1.35), rot=(r90, 0, r90))
    plano("teto", xd - xw, 6.2, reboco, loc=((xw + xd) / 2, yf - 3.1, 2.60), rot=(math.pi, 0, 0))
    plano("parede_esq_a", yf - y1, 2.7, reboco, loc=(xw, (yf + y1) / 2, 1.35), rot=(r90, 0, r90))
    plano("parede_esq_b", y0 + 5, 2.7, reboco, loc=(xw, (y0 - 5) / 2, 1.35), rot=(r90, 0, r90))
    plano("parede_esq_peitoril", y1 - y0, peit, reboco, loc=(xw, (y0 + y1) / 2, peit / 2), rot=(r90, 0, r90))
    plano("parede_esq_verga", y1 - y0, 2.7 - verga, reboco, loc=(xw, (y0 + y1) / 2, (verga + 2.7) / 2),
          rot=(r90, 0, r90))
    # a warm-white window frame with a central mullion (context only)
    for nb, sy, sz, y, z in (("caixilho_topo", y1 - y0, 0.05, (y0 + y1) / 2, verga - 0.05),
                             ("caixilho_base", y1 - y0, 0.05, (y0 + y1) / 2, peit),
                             ("caixilho_esq", 0.05, verga - peit, y0 + 0.025, peit),
                             ("caixilho_dir", 0.05, verga - peit, y1 - 0.025, peit),
                             ("caixilho_meio", 0.04, verga - peit, (y0 + y1) / 2, peit)):
        b = G.prisma_arredondado("contexto_" + nb, 0.07, sy, sz, 0.004, 0.003)
        b.location.x, b.location.y = xw, y
        b.location.z += z
        M.aplicar(b, caixilho)
    sol = bpy.data.lights.new("sol", "SUN")
    sol.energy = 4.2
    sol.angle = math.radians(1.2)
    sol.color = (1.0, 0.78, 0.56)
    so = bpy.data.objects.new("sol", sol); sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(64), 0, math.radians(-112))     # through the window, across the bed
    fill = bpy.data.lights.new("janela", "AREA")
    fill.shape = "RECTANGLE"; fill.size = y1 - y0; fill.size_y = verga - peit
    fill.energy = 140; fill.color = (1.0, 0.93, 0.84)
    fo = bpy.data.objects.new("janela", fill); sc.collection.objects.link(fo)
    fo.location = (xw - 0.05, (y0 + y1) / 2, (peit + verga) / 2)
    fo.rotation_euler = (0, math.radians(-90), 0)
    # what the window sees: a soft bright overcast backdrop (the opening read as a black hole)
    plano("exterior", 14, 6, M.simples("contexto_exterior", "#DCE1E2", rug=1.0, emissao="#E4E8EA", forca=1.4),
          loc=(xw - 2.5, (y0 + y1) / 2, 1.6), rot=(r90, 0, r90))
    mundo(sc)


def mundo(sc, forca=0.22):
    w = bpy.data.worlds.new("mundo"); sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    hdr = os.path.join(M.ATIVOS, "kloofendal_38d_partly_cloudy_puresky")
    hdri = [f for f in os.listdir(hdr) if f.lower().endswith((".hdr", ".exr"))] if os.path.isdir(hdr) else []
    if hdri:
        env = w.node_tree.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(os.path.join(hdr, hdri[0]))
        w.node_tree.links.new(env.outputs["Color"], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (0.75, 0.82, 0.95, 1)
    bg.inputs["Strength"].default_value = forca


def cena_cq_quarto(sc):
    """T3 master bedroom (q1) placed as mobiliario.json t3_proposta: the bed against the window wall, the full-width
    headboard behind the bed and its one bedside table, the tonal canvas above the bed, the wool rug under the foot."""
    quarto_cq(sc)
    mats = pecas_cq.mats_cq()
    md = D.mats_deco()
    tap = pecas_cq.tapete_boucle(nome="CQ_tapete_quarto", largura=2.05, prof=1.55, mats=mats)
    tap.location = (0.595, -0.485, 0.0)
    cab = pecas_cq.cabeceira_painel(mats=mats)
    cab.location = (0.0, 1.04 - 0.03, 0.0)                   # as wide as the bed (user 2026-12-02)
    for f in (pecas_cq.cama_estofada(mats=mats), D.edredao(mats=md, parede="esq"), D.manta_pes(mats=md, parede="esq"),
              D.almofadas_cama(mats=md, cabeceira_y=0.972)):
        f.location = (0.0, 0.0, 0.012)                       # the bed stands on the rug
    mc = pecas_cq.mesa_cabeceira(mats=mats)
    mc.location = (1.085, 1.04 - 0.20, 0.0)                  # against the wall: no headboard behind it now
    ct = D.candeeiro_mesa(nome="CQ_candeeiro_quarto", altura=0.35, abajur_d=0.25, abajur_h=0.15, base_r=0.065,
                          potencia=9, mats=md)
    ct.location = (1.04, 0.91, 0.50)                         # at the back, shade Ø 0,25 clear of the bare wall
    l1 = D.livro("CQ_livro_q1", 0.22, 0.15, 0.03, "tela_creme", md); l1.location = (1.16, 0.74, 0.50)
    l1.rotation_euler.z = math.radians(6)
    l2 = D.livro("CQ_livro_q2", 0.20, 0.14, 0.025, "tela_ferrugem", md); l2.location = (1.165, 0.745, 0.53)
    l2.rotation_euler.z = math.radians(-4)
    cp = D.copo_agua(mats=md); cp.location = (0.945, 0.72, 0.50)
    tt = D.tela_tonal(mats=md); tt.location = (0.0, 1.04 - 0.02, 1.40)
    es = D.estore_rolo(mats=md); es.location = (-0.83 + 0.035, 0.34, 2.25); es.rotation_euler.z = math.radians(90)
    return [
        camara(sc, "quarto", (1.25, -2.15, 1.45), (0.15, 0.55, 0.78), 24, (1600, 1100)) + ("REF-CQ-13",),
        camara(sc, "cama_perto", (1.45, -1.05, 1.10), (-0.05, 0.55, 0.62), 30, (1500, 1000)) + ("REF-CQ-13",),
        camara(sc, "almofadas", (0.55, -0.35, 0.98), (-0.05, 0.80, 0.72), 38, (1400, 1000)) + (None,),
        camara(sc, "mesa_cabeceira", (0.35, 0.02, 0.98), (1.08, 0.84, 0.58), 36, (1100, 1300)) + (None,),
        camara(sc, "pes_manta", (1.65, -2.0, 0.95), (0.2, -0.95, 0.38), 32, (1400, 1000)) + (None,),
        camara(sc, "estore", (1.6, -1.3, 1.45), (-0.83, 0.34, 1.55), 30, (1100, 1300)) + (None,),
    ]


def wc_cq(sc, x0, x1, y0, y1, teto=2.50, azulejo=(), luzes=((0.0, 0.0),)):
    """A bathroom shell for close-ups (context — the real walls and tiling are the apartment model's): sand lime-paint
    walls, 60 × 60 travertine-effect floor tiles, a warm-white ceiling with 2700 K downlights at `luzes`, and wall strips
    clad to the ceiling in 120 × 60 porcelain: `azulejo` = (side, a, b) with side 'n' (y1), 's' (y0), 'e' (x1),
    'w' (x0) and a…b the span along that wall. Returns the lime-paint material (for pre-walls)."""
    r90 = math.radians(90)
    cal = M.textura("CQ_cal_areia", "plastered_wall_04", 1.6, tinta="#DCCDB6", rug_add=0.25, normal=0.5)
    piso = M.ladrilho("CQ_gres_piso_60x60", "acg_Travertine009", 1.37, 0.6, 0.6, plano="xy", tinta="#D6C6AE",
                      rug_mult=0.5, rug_add=0.35, normal=0.8)
    gres = M.ladrilho("CQ_gres_parede_120x60", "acg_Travertine009", 1.37, 1.2, 0.6, plano="xy", tinta="#D6C6AE",
                      rug_mult=0.5, rug_add=0.35, normal=0.8)
    teto_m = M.textura("CQ_teto_branco", "painted_plaster_wall", 2.0, tinta="#EDE6DA", rug_add=0.2, normal=0.3)
    cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    plano("piso", w, d, piso, loc=(cx, cy, 0))
    plano("teto", w, d, teto_m, loc=(cx, cy, teto), rot=(math.pi, 0, 0))
    # every wall face looks into the room, upright: Cycles renders a plane from both sides, but a light bake
    # (exportar_web.py --luz) reads only the side its normal points to — the T1 bathroom's s and e walls baked black
    rot = {"n": (r90, 0, 0), "s": (r90, 0, math.pi), "e": (r90, 0, -r90), "w": (r90, 0, r90)}
    plano("parede_n", w, teto, cal, loc=(cx, y1, teto / 2), rot=rot["n"])
    plano("parede_s", w, teto, cal, loc=(cx, y0, teto / 2), rot=rot["s"])
    plano("parede_e", d, teto, cal, loc=(x1, cy, teto / 2), rot=rot["e"])
    plano("parede_w", d, teto, cal, loc=(x0, cy, teto / 2), rot=rot["w"])
    for k, (lado, a, b) in enumerate(azulejo):
        m_, c_ = (b - a), (a + b) / 2
        if lado in "ns":
            y = (y1 - 0.002) if lado == "n" else (y0 + 0.002)
            plano(f"azulejo{k}", m_, teto, gres, loc=(c_, y, teto / 2), rot=rot[lado])
        else:
            x = (x1 - 0.002) if lado == "e" else (x0 + 0.002)
            plano(f"azulejo{k}", m_, teto, gres, loc=(x, c_, teto / 2), rot=rot[lado])
    aro = M.simples("contexto_aro_foco", "#F3EFE8", rug=0.4)
    for k, (x, y) in enumerate(luzes):
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.04, depth=0.004, location=(x, y, teto - 0.002))
        disco = bpy.context.active_object
        disco.name = f"foco{k}"
        M.aplicar(disco, aro)
        ld = bpy.data.lights.new(f"foco{k}", "SPOT")
        ld.energy, ld.color = 80, pecas_cq.LUZ_2700K
        ld.spot_size, ld.spot_blend, ld.shadow_soft_size = math.radians(115), 0.85, 0.03
        lo = bpy.data.objects.new(f"foco{k}", ld); sc.collection.objects.link(lo)
        lo.location = (x, y, teto - 0.01)
    fill = bpy.data.lights.new("teto_difuso", "AREA")       # the light bouncing off a small bright room
    fill.shape, fill.size, fill.size_y, fill.energy, fill.color = "RECTANGLE", w * 0.7, d * 0.7, 45, (1.0, 0.86, 0.70)
    fo = bpy.data.objects.new("teto_difuso", fill); sc.collection.objects.link(fo)
    fo.location = (cx, cy, teto - 0.02)
    mundo(sc, 0.03)
    return cal


def cena_cq_wc1(sc):
    """T3 bathroom 1 (shower), placed as mobiliario.json t3_proposta (its x → X − 3,60, z → Y − 1,10): level shower
    across the far end behind a fixed glass, WC on its pre-wall, the vanity and mirror on the end wall, the towel rail
    between them."""
    cal = wc_cq(sc, -0.75, 0.75, -1.10, 1.10, azulejo=(("s", -0.75, 0.75), ("e", -1.10, -0.18), ("w", -1.10, -0.18)),
                luzes=((0.0, -0.65), (0.0, 0.55)))
    m = W.mats_wc()
    pw = G.prisma_arredondado("contexto_preparede", 0.18, 0.55, 1.10, 0.004, 0.003)     # z 1,10–1,65 in the plan
    pw.location.x, pw.location.y = 0.75 - 0.09, 0.275
    M.aplicar(pw, cal)
    bd = W.base_duche(mats=m); bd.location = (0, -0.65, 0); bd.rotation_euler.z = math.pi
    rg = W.resguardo_vidro(mats=m, largura=0.80, base=0.02, parede="dir", barra=-0.90); rg.location = (0.35, -0.19, 0)
    ch = W.chuveiro_conjunto(mats=m); ch.location = (0.25, -1.10, 0); ch.rotation_euler.z = math.pi
    sa = W.sanita_suspensa(mats=m); sa.location = (0.57, 0.275, 0); sa.rotation_euler.z = math.radians(-90)
    lv = W.lavatorio_suspenso(mats=m, largura=0.70, topo=0.88, cuba=(0.40, 0.30), cuba_x=-0.11)
    lv.location = (-0.35, 1.10, 0)
    tb = W.tabuleiro_travertino(mats=m); tb.parent = lv; tb.location = (0.22, -0.30, 0.88)
    tb.rotation_euler.z = math.radians(90)
    ds = W.doseador(mats=m); ds.parent = lv; ds.location = (0.22, -0.36, 0.895)
    vl = D.vela_copo(mats=m); vl.parent = lv; vl.location = (0.22, -0.25, 0.895)
    pl, _ = D._importar("potted_plant_04", "CQ_suculenta_wc1"); pl.parent = lv; pl.location = (0.24, -0.10, 0.88)
    es = W.espelho_retroiluminado(mats=m, largura=0.60, altura=0.80, base=1.00); es.location = (-0.35, 1.10, 0)
    tw = W.toalheiro_eletrico(mats=m, largura=0.45, altura=0.80, base=0.90); tw.location = (0.75, 0.825, 0)
    tw.rotation_euler.z = math.radians(-90)
    for nome_t, raio, frente, tras, mat, k in (("CQ_toalha_banho1", 0.026, 0.42, 0.30, "toalha_areia", 6),
                                              ("CQ_toalha_banho2", 0.043, 0.36, 0.26, "toalha_areia", 6),
                                              ("CQ_toalha_rosto", 0.026, 0.20, 0.15, "toalha_areia", 1)):
        t = W.toalha_varao(nome_t, largura=0.38 if k == 6 else 0.34, frente=frente, tras=tras, raio=raio, mat=mat,
                           mats=m, semente=k + int(raio * 100))
        t.parent = tw
        t.location = (0, -0.06, W.barra_z(0.90, 0.80, 7, k))
    return [
        camara(sc, "wc1", (-0.50, -0.12, 1.62), (0.20, 0.95, 0.90), 16, (1200, 1500)) + ("REF-CQ-28",),
        camara(sc, "wc1_lavatorio", (0.25, -0.05, 1.45), (-0.30, 1.05, 1.05), 24, (1100, 1400)) + ("REF-CQ-28",),
        camara(sc, "wc1_duche", (-0.45, 0.95, 1.65), (0.25, -0.95, 1.00), 18, (1100, 1400)) + ("REF-CQ-30",),
        camara(sc, "wc1_sanita", (-0.55, -0.05, 1.25), (0.65, 0.55, 0.75), 22, (1400, 1100)) + (None,),
    ]


def cena_cq_wc2(sc):
    """T3 bathroom 2 (bath), placed as mobiliario.json t3_proposta (x → X − 5,205, z → Y − 1,10): the built-in bath
    across the far end with a glass screen at the shower end, WC back to back with wc1's, the compact vanity and its
    rounded mirror, the towel rail on the near wall."""
    cal = wc_cq(sc, -0.755, 0.755, -1.10, 1.10, azulejo=(("s", -0.755, 0.755), ("w", -1.10, -0.38),
                                                        ("e", -1.10, -0.38)),
                luzes=((0.0, -0.70), (0.0, 0.50)))
    m = W.mats_wc()
    pw = G.prisma_arredondado("contexto_preparede", 0.18, 0.55, 1.10, 0.004, 0.003)     # z 0,85–1,40 in the plan
    pw.location.x, pw.location.y = -0.755 + 0.09, 0.025
    M.aplicar(pw, cal)
    bn = W.banheira_encastrada(mats=m, lado_ralo=1); bn.location = (0.0, -0.75, 0); bn.rotation_euler.z = math.pi
    rg = W.resguardo_vidro(mats=m, largura=0.70, altura=1.45, base=0.55, parede="esq", barra=-0.60)
    rg.location = (-0.395, -0.49, 0)
    ch = W.chuveiro_conjunto(mats=m, lado_mao=-1); ch.location = (-0.755, -0.75, 0); ch.rotation_euler.z = math.radians(90)
    bc = W.torneira_parede("CQ_bica_banheira", bica=0.20, mats=m); bc.location = (-0.755, -0.86, 0.75)
    bc.rotation_euler.z = math.radians(90)
    tt = W.tabuleiro_teca(mats=m); tt.location = (0.20, -0.75, 0.55); tt.rotation_euler.z = math.radians(90)
    ep = W.esponja_natural(mats=m); ep.parent = tt; ep.location = (0.10, 0.03, 0.012)
    fa = W.frasco_ambar(mats=m); fa.parent = tt; fa.location = (-0.12, -0.02, 0.012)
    sa = W.sanita_suspensa(mats=m); sa.location = (-0.575, 0.025, 0); sa.rotation_euler.z = math.radians(90)
    lv = W.lavatorio_suspenso(mats=m, largura=0.58, topo=0.85, cuba=(0.36, 0.28), cuba_x=0.0)
    lv.location = (-0.755, 0.81, 0); lv.rotation_euler.z = math.radians(90)
    ds = W.doseador(mats=m); ds.parent = lv; ds.location = (-0.235, -0.10, 0.85)
    cp = W.copo_ceramica(mats=m); cp.parent = lv; cp.location = (0.235, -0.10, 0.85)
    es = W.espelho_retroiluminado(mats=m, largura=0.52, altura=0.80, raio=0.08, base=1.00)
    es.location = (-0.755, 0.81, 0); es.rotation_euler.z = math.radians(90)
    tw = W.toalheiro_eletrico(mats=m, largura=0.30, altura=0.80, base=0.90); tw.location = (0.565, 1.10, 0)
    for nome_t, raio, frente, tras, mat, k in (("CQ_toalha_branca1", 0.026, 0.42, 0.30, "toalha_branca", 6),
                                              ("CQ_toalha_branca2", 0.043, 0.36, 0.26, "toalha_branca", 6),
                                              ("CQ_toalha_crianca", 0.026, 0.22, 0.16, "toalha_ferrugem", 1)):
        t = W.toalha_varao(nome_t, largura=0.26, frente=frente, tras=tras, raio=raio, mat=mat, mats=m,
                           semente=k + int(raio * 100))
        t.parent = tw
        t.location = (0, -0.06, W.barra_z(0.90, 0.80, 7, k))
    return [
        camara(sc, "wc2", (0.55, 0.95, 1.62), (-0.30, -0.60, 0.80), 16, (1200, 1500)) + (None,),
        camara(sc, "wc2_lavatorio", (0.45, 0.35, 1.45), (-0.70, 0.85, 1.05), 22, (1100, 1400)) + ("REF-CQ-29",),
        camara(sc, "wc2_banheira", (0.55, 0.35, 1.30), (-0.20, -0.80, 0.55), 20, (1400, 1100)) + (None,),
    ]


def cena_cq_cadeira(sc):
    """One dining chair alone, seen from above (as REF-CQ-06), three-quarter, side and back (user 2026-12-04: «look
    closely at the edge from different perspectives and make it right»)."""
    sala_cq(sc, tapete=False)
    mats = pecas_cq.mats_cq()
    c = pecas_cq.cadeira_jantar(mats=mats)
    c.location = (0.0, 0.30, 0.0)
    c.rotation_euler.z = math.radians(-20)
    alvo = (0.0, 0.30, 0.50)
    return [
        camara(sc, "cadeira_topo", (0.55, -0.85, 2.05), alvo, 50, (1100, 1100)) + ("REF-CQ-06",),
        camara(sc, "cadeira_34", (1.05, -0.75, 1.05), alvo, 50, (1100, 1100)) + ("REF-CQ-06",),
        camara(sc, "cadeira_lado", (1.45, 0.45, 0.80), alvo, 50, (1100, 1100)) + (None,),
        camara(sc, "cadeira_tras", (-0.75, 1.35, 1.20), alvo, 50, (1100, 1100)) + (None,),
    ]


def divisao_cq(sc, x0, x1, y0, y1, teto=2.50, janela=None, parede="#EDE6DA", forca_ceu=0.25):
    """A plain room shell for close-ups (context — the real rooms are the apartment model's): oak floor, warm-white walls
    and ceiling; `janela` = (xa, xb, peitoril, verga) in the south wall (y0) with a frame, a bright overcast outside and
    its daylight. Returns the wall material."""
    r90 = math.radians(90)
    piso = M.textura("CQ_piso_carvalho", "wood_floor", 1.70, rug_mult=0.9, normal=0.6, brilho=0.95)
    cal = M.textura("CQ_parede_branca", "painted_plaster_wall", 2.0, tinta=parede, rug_add=0.2, normal=0.3)
    cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    plano("piso", w + 0.2, d + 0.2, piso, loc=(cx, cy, 0))
    plano("teto", w, d, cal, loc=(cx, cy, teto), rot=(math.pi, 0, 0))
    plano("parede_n", w, teto, cal, loc=(cx, y1, teto / 2), rot=(r90, 0, 0))
    plano("parede_e", d, teto, cal, loc=(x1, cy, teto / 2), rot=(r90, 0, r90))
    plano("parede_w", d, teto, cal, loc=(x0, cy, teto / 2), rot=(r90, 0, r90))
    if janela:
        xa, xb, pe, ve = janela
        plano("parede_s_a", xa - x0, teto, cal, loc=((x0 + xa) / 2, y0, teto / 2), rot=(r90, 0, 0))
        plano("parede_s_b", x1 - xb, teto, cal, loc=((xb + x1) / 2, y0, teto / 2), rot=(r90, 0, 0))
        plano("parede_s_peitoril", xb - xa, pe, cal, loc=((xa + xb) / 2, y0, pe / 2), rot=(r90, 0, 0))
        plano("parede_s_verga", xb - xa, teto - ve, cal, loc=((xa + xb) / 2, y0, (ve + teto) / 2), rot=(r90, 0, 0))
        caixilho = M.simples("contexto_caixilho", "#E6E1D8", rug=0.35)
        for nb, sx, sz, x, z in (("topo", xb - xa, 0.05, (xa + xb) / 2, ve - 0.05), ("base", xb - xa, 0.05, (xa + xb) / 2, pe),
                                 ("esq", 0.05, ve - pe, xa + 0.025, pe), ("dir", 0.05, ve - pe, xb - 0.025, pe),
                                 ("meio", 0.04, ve - pe, (xa + xb) / 2, pe)):
            b = G.prisma_arredondado("contexto_caixilho_" + nb, sx, 0.07, sz, 0.004, 0.003)
            b.location.x, b.location.y = x, y0
            b.location.z += z
            M.aplicar(b, caixilho)
        plano("exterior", 14, 6, M.simples("contexto_exterior", "#DCE1E2", rug=1.0, emissao="#E4E8EA", forca=1.4),
              loc=((xa + xb) / 2, y0 - 2.5, 1.6), rot=(r90, 0, 0))
        fill = bpy.data.lights.new("janela", "AREA")
        fill.shape, fill.size, fill.size_y = "RECTANGLE", xb - xa, ve - pe
        fill.energy, fill.color = 160, (1.0, 0.95, 0.88)
        fo = bpy.data.objects.new("janela", fill); sc.collection.objects.link(fo)
        fo.location = ((xa + xb) / 2, y0 - 0.05, (pe + ve) / 2)
        fo.rotation_euler = (r90, 0, 0)
    else:
        plano("parede_s", w, teto, cal, loc=(cx, y0, teto / 2), rot=(r90, 0, 0))
    mundo(sc, forca_ceu)
    return cal


def _contexto(nome, sx, sy, sz, x, y, mat):
    b = G.prisma_arredondado("contexto_" + nome, sx, sy, sz, 0.004, 0.003)
    b.location.x, b.location.y = x, y
    M.aplicar(b, mat)
    return b


def _lapis(raiz, base, n, mats, semente=3):
    """A few pencils standing in a cup (children of `raiz`)."""
    rnd = random.Random(semente)
    for k in range(n):
        a = rnd.uniform(0, 6.28)
        p0 = base + Vector((0.012 * math.cos(a), 0.012 * math.sin(a), 0.01))
        p1 = p0 + Vector((0.03 * math.cos(a), 0.03 * math.sin(a), 0.16 + rnd.uniform(-0.02, 0.02)))
        t = G.tubo(f"{raiz.name}_lapis{k}", [p0, p1], 0.0035, res=2)
        M.aplicar(t, mats[rnd.choice(("mostarda", "capa_salva", "capa_terracota", "capa_azul"))])
        t.parent = raiz


def cena_cq_q2(sc):
    """T3 bedroom 2 (study / guest), placed as mobiliario.json t3_proposta (x → X − 1,85, z → Y = 4,95 − z): the desk
    under the window, the open bookcase on the west wall, the rust velvet sofa-bed on the east wall with the canvas over
    it, the floor lamp beside it, the work chair at the desk, the wardrobe (context) by the door."""
    divisao_cq(sc, -1.85, 1.85, -1.65, 1.65, janela=(-1.0, 0.70, 0.85, 2.20))
    md = V.mats_div()
    _contexto("roupeiro", 2.0, 0.60, 2.40, -0.85, 1.35, md["nogueira_macica"])
    es = V.estante_aberta(mats=md); es.location = (-1.66, -0.35, 0); es.rotation_euler.z = math.radians(90)
    sec = V.secretaria(mats=md); sec.location = (-0.025, -1.325, 0); sec.rotation_euler.z = math.pi
    cd = V.candeeiro_secretaria(mats=md); cd.location = (0.78, -1.47, 0.75); cd.rotation_euler.z = math.pi
    cad = V.cadeira_trabalho(mats=md); cad.location = (-0.15, -0.71, 0); cad.rotation_euler.z = math.radians(8)
    cn = D.livro("CQ_caderno_q2", 0.21, 0.15, 0.012, "tela_creme", md); cn.location = (-0.45, -1.30, 0.75)
    cn.rotation_euler.z = math.radians(8)
    ab = D.livro("CQ_livro_aberto_q2", 0.17, 0.23, 0.01, "tela_areia", md); ab.location = (0.05, -1.25, 0.75)
    ab2 = D.livro("CQ_livro_aberto_q2b", 0.17, 0.23, 0.01, "tela_areia", md); ab2.location = (0.22, -1.25, 0.75)
    for o, a in ((ab, -5), (ab2, 5)):
        o.rotation_euler.y = math.radians(a)
    cp = W.copo_ceramica("CQ_caneca_q2", mats=md); cp.location = (0.45, -1.42, 0.75)
    _lapis(cp, Vector((0, 0, 0)), 5, md)
    sf = pecas_cq.sofa_baixo(nome="CQ_sofa_cama", largura=1.70, prof=0.95, altura=0.80, assentos=2,
                             soltas=V.SOLTAS_Q2, tecido="veludo_ferrugem", mats=md)
    sf.location = (1.375, -0.10, 0); sf.rotation_euler.z = math.radians(-90)
    mn = D.manta_dobrada(mats=md); mn.parent = sf; mn.location = (0.74, -0.16, 0.636); mn.rotation_euler.z = math.pi
    cpe = pecas_cq.candeeiro_pe(mats=md); cpe.location = (1.65, -1.15, 0)
    tp = V.tapete_padrao(mats=md); tp.location = (-0.425, -0.05, 0)
    qd = V.quadro_moldura("CQ_quadro_q2", 0.90, 0.70, "monotipia", mats=md); qd.location = (1.85, -0.10, 1.20)
    qd.rotation_euler.z = math.radians(-90)
    et = D.estore_rolo("CQ_estore_q2", largura=1.80, altura_janela=1.35, descido=0.38, mats=md)
    et.location = (-0.15, -1.65 + 0.035, 2.25); et.rotation_euler.z = math.pi
    return [
        camara(sc, "q2", (1.45, 1.30, 1.60), (-0.55, -0.85, 0.80), 18, (1600, 1100)) + (None,),
        camara(sc, "q2_sofa", (-1.0, 0.6, 1.35), (1.40, -0.20, 0.80), 24, (1400, 1000)) + (None,),
        camara(sc, "q2_secretaria", (0.55, 0.10, 1.40), (-0.10, -1.35, 0.80), 26, (1400, 1000)) + (None,),
        camara(sc, "q2_estante", (0.45, 0.55, 1.30), (-1.66, -0.35, 1.05), 24, (1100, 1300)) + (None,),
    ]


def cena_cq_q3(sc):
    """T3 bedroom 3 (child), placed as mobiliario.json t3_proposta (x → X − 5,275, z → Y = 4,95 − z): the single bed
    along the east wall with the two framed watercolours over it, the bedside table at its head, the desk under the
    window with the mustard lamp and the study chair, the cube unit and the cover-out book ledges on the west wall, the
    round rug, the wardrobe (context) by the door."""
    divisao_cq(sc, -1.475, 1.475, -1.65, 1.65, janela=(-0.725, 0.775, 0.85, 2.20))
    md = V.mats_div()
    _contexto("roupeiro", 1.15, 0.60, 2.40, -0.90, 1.35, md["lacado_creme"])
    cm = V.cama_solteiro(mats=md); cm.location = (1.0, 0.17, 0)
    ed = D.edredao("CQ_edredao_q3", colchao=(0.90, 2.00), topo=0.52, cai=0.20, cai_pe=0.20, parede="dir",
                   mat="linho_salva", dobra=0.45, mats=md)
    ed.location = (1.0, 0.17, 0)
    al = pecas_cq.almofada_solta("CQ_almofada_q3", 0.50, md["linho_mostarda"], semente=7, largura=0.50, altura=0.38)
    al.parent = cm
    al.location = (0.0, 1.0 - 0.12, 0.46 + 0.17); al.rotation_euler = (math.radians(72), 0, 0)
    pl = V.peluche_coelho(mats=md); pl.location = (0.80, 0.70, 0.46); pl.rotation_euler.z = math.radians(-60)
    mc = pecas_cq.mesa_cabeceira("CQ_mesa_cabeceira_q3", altura=0.45, madeira="carvalho_claro", mats=md)
    mc.location = (1.25, 1.45, 0)
    ct = D.candeeiro_mesa("CQ_candeeiro_q3", altura=0.35, abajur_d=0.22, abajur_h=0.14, base_r=0.06, potencia=8,
                          ceramica="ceramica_ocre", mats=md)
    ct.location = (1.24, 1.47, 0.45)
    for k, y in enumerate((0.38, -0.02)):
        q = V.quadro_moldura(f"CQ_aguarela_q3_{k}", 0.30, 0.40, "aguarela", passe=0.04, mats=md)
        q.location = (1.475, y, 1.15); q.rotation_euler.z = math.radians(-90)
    sec = V.secretaria("CQ_secretaria_q3", largura=1.40, prof=0.60, altura=0.72, madeira="carvalho_claro", mats=md)
    sec.location = (-0.175, -1.35, 0); sec.rotation_euler.z = math.pi
    cd = V.candeeiro_secretaria("CQ_candeeiro_secretaria_q3", altura=0.38, articulado=True, cor="mostarda", mats=md)
    cd.location = (-0.78, -1.47, 0.72); cd.rotation_euler.z = math.pi
    cp = W.copo_ceramica("CQ_copo_lapis_q3", mats=md); cp.location = (0.30, -1.45, 0.72)
    _lapis(cp, Vector((0, 0, 0)), 7, md, semente=9)
    bl = V._caixa([], "CQ_bloco_desenho_q3", 0.30, 0.21, 0.006, -0.10, -1.30, 0.72, md["papel_desenho"], 0.001)
    bl.rotation_euler.z = math.radians(-6)
    bl.parent = G.juntar("CQ_bloco_raiz", [])
    ce = V.cadeira_estudo(mats=md); ce.location = (-0.30, -0.80, 0); ce.rotation_euler.z = math.radians(-6)
    mv = V.movel_cubos(mats=md); mv.location = (-1.275, -0.40, 0); mv.rotation_euler.z = math.radians(90)
    pr = V.prateleiras_livros(mats=md); pr.location = (-1.475, -0.40, 1.20); pr.rotation_euler.z = math.radians(90)
    tp = V.tapete_padrao("CQ_tapete_redondo_q3", padrao="pintas", d=1.30, mats=md); tp.location = (-0.375, 0.10, 0)
    et = D.estore_rolo("CQ_estore_q3", largura=1.60, altura_janela=1.35, descido=0.38, mats=md)
    et.location = (0.025, -1.65 + 0.035, 2.25); et.rotation_euler.z = math.pi
    return [
        camara(sc, "q3", (-0.20, 0.95, 1.60), (0.55, -0.70, 0.60), 18, (1600, 1100)) + (None,),
        camara(sc, "q3_cama", (-0.55, -0.60, 1.25), (1.00, 0.60, 0.55), 24, (1400, 1000)) + (None,),
        camara(sc, "q3_secretaria", (0.55, -0.15, 1.35), (-0.30, -1.40, 0.78), 26, (1400, 1000)) + (None,),
        camara(sc, "q3_arrumacao", (0.55, 0.35, 1.25), (-1.30, -0.40, 0.90), 24, (1100, 1300)) + (None,),
    ]


def cena_cq_hall(sc):
    """T3 hall, placed as mobiliario.json t3_proposta (x → X − 7,50, z → Y = 1,775 − z): the wall-hung console with the
    round mirror over it, the tall vase with dry olive branches and the travertine key bowl, the rice-paper pendant; the
    entrance wardrobe (context)."""
    divisao_cq(sc, -1.45, 1.45, -0.675, 0.675, forca_ceu=0.12)
    md = V.mats_div()
    _contexto("roupeiro", 1.10, 0.60, 2.40, -0.90, 0.375, md["nogueira_macica"])
    co = V.consola_suspensa(mats=md); co.location = (1.025, 0.675, 0)
    es = V.espelho_redondo(mats=md); es.location = (1.03, 0.675, 0)
    jr = V.jarra_ramos(mats=md); jr.location = (1.21, 0.50, 0.86)
    tc = V.taca_pedra(mats=md); tc.location = (0.86, 0.48, 0.86)
    pd = V.pendente_papel(mats=md); pd.location = (0.10, -0.475, 0)
    return [
        camara(sc, "hall", (-0.15, -0.60, 1.60), (1.00, 0.55, 1.10), 24, (1400, 1100)) + (None,),
        camara(sc, "hall_consola", (0.40, -0.40, 1.35), (1.03, 0.60, 1.00), 30, (1100, 1300)) + (None,),
    ]


def _porta(nome, largura, x, y, rz, md, altura=2.05, parede=0.10):
    """A warm-white lacquered door set IN its opening (context, as the proposal: «portas e aros lacados branco quente»):
    the leaf 4 cm thick recessed in the wall thickness, the architraves 7 cm wide round the opening standing 1,5 cm proud
    of the wall face, a slim aged-brass lever. Origin: the opening's bottom centre on the wall's corridor face; local −y
    is the corridor side (user 2026-12-04: the doors stuck on the wall read as «floating»)."""
    lac = md["lacado_branco"]
    partes = []
    for nb, sx, sz, xx, z0 in (("aro_topo", largura + 0.14, 0.07, 0, altura), ("aro_e", 0.07, altura, -largura / 2 - 0.035, 0),
                               ("aro_d", 0.07, altura, largura / 2 + 0.035, 0)):
        b = G.prisma_arredondado(f"{nome}_{nb}", sx, 0.015, sz, 0.002, 0.002)
        b.location.x, b.location.y = xx, -0.0075
        b.location.z += z0
        M.aplicar(b, lac); partes.append(b)
    folha = G.prisma_arredondado(f"{nome}_folha", largura - 0.006, 0.04, altura - 0.006, 0.002, 0.002)
    folha.location.y = 0.035                          # in the opening, behind the face
    folha.location.z += 0.003
    M.aplicar(folha, lac); partes.append(folha)
    pux = G.tubo(f"{nome}_puxador", [Vector((largura / 2 - 0.08, 0.015, 1.02)), Vector((largura / 2 - 0.08, -0.04, 1.02)),
                                     Vector((largura / 2 - 0.20, -0.04, 1.02))], 0.008, res=4)
    M.aplicar(pux, md["latao_t3"]); partes.append(pux)
    r = G.juntar(nome, partes)
    r.location = (x, y, 0)
    r.rotation_euler.z = rz
    return r


def _parede_vaos(nome, eixo, fixo, a0, a1, vaos, lado, cal, teto=2.50, altura=2.05, esp=0.10):
    """A wall face (a plane) from a0 to a1 along `eixo` ('x' or 'y') at `fixo`, with door openings `vaos` = [(centre,
    width)]: full-height pieces between them, a piece over each, and the reveals — both jambs and the head — showing the
    wall's thickness `esp` towards `lado` (+1 / −1 on the other axis, the room behind)."""
    r90 = math.radians(90)
    rot_face = (r90, 0, 0) if eixo == "x" else (r90, 0, r90)
    rot_ombr = (r90, 0, r90) if eixo == "x" else (r90, 0, 0)

    def pos(a, b_, z):
        return (a, b_, z) if eixo == "x" else (b_, a, z)

    cortes = sorted(vaos)
    ini = a0
    for k, (c, w) in enumerate(cortes):
        if c - w / 2 > ini + 1e-4:
            plano(f"{nome}_{k}a", c - w / 2 - ini, teto, cal, loc=pos((ini + c - w / 2) / 2, fixo, teto / 2), rot=rot_face)
        plano(f"{nome}_{k}padieira", w, teto - altura, cal, loc=pos(c, fixo, (altura + teto) / 2), rot=rot_face)
        for s in (-1, 1):
            plano(f"{nome}_{k}ombreira{s}", esp, altura, cal, loc=pos(c + s * w / 2, fixo + lado * esp / 2, altura / 2),
                  rot=rot_ombr)
        sof = plano(f"{nome}_{k}teto_vao", w if eixo == "x" else esp, esp if eixo == "x" else w, cal,
                    loc=pos(c, fixo + lado * esp / 2, altura), rot=(math.pi, 0, 0))
        ini = c + w / 2
    if a1 > ini + 1e-4:
        plano(f"{nome}_fim", a1 - ini, teto, cal, loc=pos((ini + a1) / 2, fixo, teto / 2), rot=rot_face)


def cena_cq_corredor(sc):
    """T3 corridor as in plantas.json (x 2,80–6,00, z 2,25–3,25, then the hall to the end wall face x 6,75; here X = x − 4,85,
    Y = 2,75 − z): the hand-woven runner, three plaster ceiling lights throwing grazing light, the arched canvas in its
    walnut box frame closing the view, and the doors as in the plan, set in real openings — master bedroom at the west
    end, bedrooms 2 and 3 on the south wall, bathroom 2 on the north wall (user 2026-12-04: «o corredor … não tem
    portas?», then «looks like the doors are floating on the wall»)."""
    r90 = math.radians(90)
    divisao_cq(sc, -2.05, 1.90, -0.50, 0.50, forca_ceu=0.05)          # end wall face at x 6,75 (I7 axis 6,80)
    md = V.mats_div()
    md["lacado_branco"] = M.simples("CQ_lacado_branco_quente", "#ECE5D8", rug=0.4)
    for o in list(bpy.data.objects):                  # rebuild the three walls that carry doors, with their openings
        if o.name in ("parede_n", "parede_s", "parede_w"):
            bpy.data.objects.remove(o, do_unlink=True)
    cal = bpy.data.materials.get("CQ_parede_branca")
    _parede_vaos("parede_s", "x", -0.50, -2.05, 1.90, [(-1.60, 0.80), (0.55, 0.80)], -1, cal)
    _parede_vaos("parede_n", "x", 0.50, -2.05, 1.15, [(0.425, 0.65)], 1, cal)
    _parede_vaos("parede_w", "y", -2.05, -0.50, 0.50, [(0.0, 0.80)], -1, cal)
    # the hall beyond x 6,0 on the north side: closed round so no sky shows through
    plano("parede_hall_fundo", 2.0, 2.50, cal, loc=(1.55, 1.85, 1.25), rot=(r90, 0, 0))
    plano("parede_hall_lado", 1.35, 2.50, cal, loc=(1.15, 1.175, 1.25), rot=(r90, 0, r90))
    plano("parede_hall_e", 1.40, 2.50, cal, loc=(1.90, 1.175, 1.25), rot=(r90, 0, r90))
    plano("piso_hall", 1.0, 1.4, bpy.data.materials.get("CQ_piso_carvalho"), loc=(1.55, 1.2, 0.0))
    plano("teto_hall", 0.80, 1.40, cal, loc=(1.525, 1.175, 2.50), rot=(math.pi, 0, 0))
    _porta("contexto_porta_q1", 0.80, -2.05, 0.0, math.radians(90), md)
    _porta("contexto_porta_q2", 0.80, -1.60, -0.50, math.pi, md)
    _porta("contexto_porta_q3", 0.80, 0.55, -0.50, math.pi, md)
    _porta("contexto_porta_wc2", 0.65, 0.425, 0.50, 0.0, md)
    ps = V.tapete_padrao("CQ_passadeira", largura=2.85, prof=0.60, padrao="riscas", mats=md); ps.location = (-0.425, 0, 0)
    for k, x in enumerate((-1.30, -0.30, 0.65)):
        a = V.aplique_gesso(f"CQ_aplique_{k}", mats=md); a.location = (x, 0, 0)
    q = V.quadro_moldura("CQ_quadro_arco", 0.50, 0.90, "arco", moldura="nogueira_macica", caixa=True, mats=md)
    q.location = (1.90, -0.10, 1.00); q.rotation_euler.z = math.radians(-90)
    return [
        camara(sc, "corredor", (-1.90, 0.10, 1.55), (1.90, -0.10, 1.20), 24, (1100, 1400)) + (None,),
        camara(sc, "corredor_luz", (-0.75, 0.30, 1.30), (-0.30, 0.0, 2.45), 22, (1100, 1300)) + (None,),
    ]


CENAS = {"cq_sala": cena_cq_sala, "cq_jantar": cena_cq_jantar, "cq_quarto": cena_cq_quarto,
         "cq_wc1": cena_cq_wc1, "cq_wc2": cena_cq_wc2, "cq_cadeira": cena_cq_cadeira,
         "cq_q2": cena_cq_q2, "cq_q3": cena_cq_q3, "cq_hall": cena_cq_hall, "cq_corredor": cena_cq_corredor}
# the T2 (minimalista) rooms live in cenas_mq; they get this module for plano / camara / mundo
CENAS.update({k: (lambda f: (lambda sc: f(sc, sys.modules[__name__])))(f) for k, f in cenas_mq.CENAS.items()})
# the T1 (contemporâneo quente) rooms, the same way
CENAS.update({k: (lambda f: (lambda sc: f(sc, sys.modules[__name__])))(f) for k, f in cenas_t1.CENAS.items()})


def main():
    a = args()
    a.saida = os.path.abspath(a.saida)
    sc = limpar()
    amostras = 48 if a.pre else a.amostras
    gpu(sc, amostras)
    cams = CENAS[a.cena](sc)
    # check: every library part has a material and belongs to its piece (a lost part rendered as a white slab at the
    # origin on 2026-11-28 — lesson L7)
    for o in sc.objects:
        if o.type in ("MESH", "CURVE") and not o.hide_render and o.name.startswith(("CQ_", "BR_", "MN_", "NC_", "MQ_", "T1_")):
            if not o.data.materials or o.parent is None:
                print(f"AVISO peça solta ou sem material: {o.name} (material={bool(o.data.materials)}, "
                      f"pai={o.parent.name if o.parent else None})")
    os.makedirs(a.saida, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(a.saida, a.cena + ".blend"))
    for (co, (rx, ry), rid) in cams:
        if a.so and co.name not in a.so.split(","):
            continue
        sc.camera = co
        fundo = sc.objects.get("parede_fundo")
        if fundo:                                   # the back view sees through the wall behind the sofa
            fundo.hide_render = co.name == "sofa_tras"
        f = 0.5 if a.pre else 1.0
        sc.render.resolution_x, sc.render.resolution_y = int(rx * f), int(ry * f)
        png = os.path.join(a.saida, f"{a.cena}_{co.name}.png")
        sc.render.filepath = png
        bpy.ops.render.render(write_still=True)
        ref = ref_de(rid) if rid else None
        if ref and os.path.exists(ref):
            lado_a_lado(png, ref, os.path.join(a.saida, f"{a.cena}_{co.name}_vs_ref.png"))
        print("RENDER", png)


if __name__ == "__main__":
    main()

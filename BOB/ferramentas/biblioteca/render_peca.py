"""Close-up approval renders of library pieces, each saved beside its reference image (rulebook 10 §5: every piece is
approved in a close-up next to its reference). Run inside Blender:

  blender -b --factory-startup -P ferramentas/biblioteca/render_peca.py -- --cena cq_sala --saida _trabalho/biblioteca
          [--amostras 160] [--so <camera>[,<camera>…]] [--pre]

Outputs (git-ignored): <saida>/<cena>_<camera>.png, <cena>_<camera>_vs_ref.png (render | reference), <cena>.blend.
References stay local (`_trabalho/referencias/`, copyright)."""
import argparse
import math
import os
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
    mn = D.manta_dobrada(mats=md); mn.location = (-1.04, 0.92, 0.625)
    tb = D.tabua_cortar(mats=md); tb.location = (-2.05, 1.50, 0.92)
    jc = D.jarra_colheres(mats=md); jc.location = (-1.95, 1.20, 0.92)
    fr = D.fruteira(mats=md); fr.location = (-1.80, 0.75, 0.92)
    ev = D.vasos_ervas(mats=md); ev.location = (-1.98, 0.30, 0.92); ev.rotation_euler.z = math.radians(90)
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
    # chairs face the table: front row turned 180° (their front is −y), back row as built
    for k, (x, y, rz) in enumerate(((-0.55, -0.27, 180), (0.0, -0.27, 180), (0.55, -0.27, 180),
                                     (-0.55, 0.97, 0), (0.0, 0.97, 0), (0.55, 0.97, 0))):
        c = pecas_cq.cadeira_jantar(nome=f"CQ_cadeira_jantar{k}", mats=mats)
        c.location = (x, y, 0.0)
        c.rotation_euler = (0, 0, math.radians(rz + (k * 7 % 5 - 2)))      # chairs never perfectly aligned
    pl = pecas_cq.pendente_linear(mats=mats, altura_base=1.55, teto=2.60)
    pl.location = (0.0, 0.35, 0.0)
    return [
        camara(sc, "jantar", (2.15, -1.75, 1.95), (0.0, 0.35, 0.55), 32, (1500, 1100)) + ("REF-CQ-06",),
        camara(sc, "cadeira_perto", (0.95, -1.25, 0.95), (0.0, -0.27, 0.55), 45, (1000, 1300)) + ("REF-CQ-06",),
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
    cab.location = (0.27, 1.04 - 0.03, 0.0)                  # x 0 … 2,20 from the window wall
    for f in (pecas_cq.cama_estofada(mats=mats), D.edredao(mats=md, parede="esq"), D.manta_pes(mats=md, parede="esq"),
              D.almofadas_cama(mats=md, cabeceira_y=0.972)):
        f.location = (0.0, 0.0, 0.012)                       # the bed stands on the rug
    mc = pecas_cq.mesa_cabeceira(mats=mats)
    mc.location = (1.085, 1.04 - 0.30, 0.0)                  # 4 cm clear of the headboard
    ct = D.candeeiro_mesa(nome="CQ_candeeiro_quarto", altura=0.35, abajur_d=0.25, abajur_h=0.15, base_r=0.065,
                          potencia=9, mats=md)
    ct.location = (1.04, 0.83, 0.50)                         # at the back: a Ø 0,25 lamp in the middle leaves no room
    l1 = D.livro("CQ_livro_q1", 0.22, 0.15, 0.03, "tela_creme", md); l1.location = (1.16, 0.64, 0.50)
    l1.rotation_euler.z = math.radians(6)
    l2 = D.livro("CQ_livro_q2", 0.20, 0.14, 0.025, "tela_ferrugem", md); l2.location = (1.165, 0.645, 0.53)
    l2.rotation_euler.z = math.radians(-4)
    cp = D.copo_agua(mats=md); cp.location = (0.945, 0.62, 0.50)
    tt = D.tela_tonal(mats=md); tt.location = (0.0, 1.04 - 0.02, 1.40)
    es = D.estore_rolo(mats=md); es.location = (-0.83 + 0.035, 0.34, 2.25); es.rotation_euler.z = math.radians(90)
    return [
        camara(sc, "quarto", (1.25, -2.15, 1.45), (0.15, 0.55, 0.78), 24, (1600, 1100)) + ("REF-CQ-13",),
        camara(sc, "cama_perto", (1.45, -1.05, 1.10), (-0.05, 0.55, 0.62), 30, (1500, 1000)) + ("REF-CQ-13",),
        camara(sc, "almofadas", (0.55, -0.35, 0.98), (-0.05, 0.80, 0.72), 38, (1400, 1000)) + (None,),
        camara(sc, "mesa_cabeceira", (0.35, -0.05, 0.98), (1.08, 0.74, 0.58), 36, (1100, 1300)) + (None,),
        camara(sc, "pes_manta", (1.65, -2.0, 0.95), (0.2, -0.95, 0.38), 32, (1400, 1000)) + (None,),
        camara(sc, "estore", (1.6, -1.3, 1.45), (-0.83, 0.34, 1.55), 30, (1100, 1300)) + (None,),
    ]


CENAS = {"cq_sala": cena_cq_sala, "cq_jantar": cena_cq_jantar, "cq_quarto": cena_cq_quarto}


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
        if o.type in ("MESH", "CURVE") and not o.hide_render and o.name.startswith(("CQ_", "BR_", "MN_", "NC_")):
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

"""Senhora da Hora T1 pieces (estilos.json t1: warm contemporary, the softened «dark luxe» variant — dark-walnut ribbed
wall and headboard, cream bouclé and linen, honed travertine, a terracotta accent, west light at sunset) that the T3
library (pecas_cq, decoracao_cq, divisoes_cq, casa_banho_cq) does not already have. Sizes come from the layout boxes in
mobiliario.json t1, so a site correction only moves the boxes. Origins follow the library: free-standing pieces at
their floor centre, front −y; wall pieces on the wall plane (+y = the wall side), front −y."""
import math
import random

import bmesh
import bpy
from mathutils import Vector

from . import geometria as G
from . import materiais as M
from . import pecas_cq as P
from . import decoracao_cq as D
from . import casa_banho_cq as W
from . import divisoes_cq as V
from . import pecas_mq as Q


def mats_t1():
    """The T3 living, decoration, rooms and bathroom sets plus the T1 palette (#4E3526 dark walnut, #5E4636 walnut,
    #B4573A terracotta, #CDB9A0 travertine/sand, #E2D8C8 bouclé cream, brushed brass rough ≈ 0,40)."""
    m = W.mats_wc(V.mats_div())
    if "nogueira_escura" in m:
        return m
    D._mats_cozinha(m)
    m.update({
        # walnut_veneer's grain runs up the image: the plain box projection stands it up on fronts and sides (slats,
        # doors, drawer fronts) and lays it across the depth on tops
        "nogueira_escura": M.textura("T1_nogueira_escura", "walnut_veneer", 0.9, tinta="#4E3526", rug_mult=0.6,
                                     rug_add=0.14, normal=0.6, coat=0.15, coat_rug=0.35, variacao=0.12),
        "nogueira_t1": M.textura("T1_nogueira", "walnut_veneer", 1.0, tinta="#5E4636", rug_mult=0.6, rug_add=0.12,
                                 normal=0.6, coat=0.25, coat_rug=0.3, variacao=0.1),
        "preto_fundo": M.simples("T1_fundo_ripado_preto", "#121110", rug=0.85),
        "linho_terracota": M.textura("T1_linho_terracota", "rough_linen", 0.75, tinta="#B4573A", rug_add=0.14,
                                     normal=1.5, sheen=0.35, variacao=0.2, desgaste=0.2),
        "la_juta": M.textura("T1_la_juta_creme", "hessian_230", 0.30, tinta="#D8CBB4", rug_add=0.15, normal=1.4,
                             variacao=0.15),
        "debrum_terracota": M.textura("T1_debrum_terracota", "rough_linen", 0.25, tinta="#A44E33", rug_add=0.18,
                                      normal=1.6, sheen=0.3, variacao=0.15),
        "la_creme": M.boucle("T1_la_creme_textura", "#CDBFA8", "#ECE3D3", laco_mm=9.0, relevo=1.6),
        "latao_t1": M.metal_escovado("T1_latao_escovado", "#B38D57", 0.40, 0.6),
        "resina_branca": M.textura("T1_resina_mineral_branca", "brushed_concrete", 1.5, tinta="#EFECE6",
                                   rug_mult=0.3, rug_add=0.36, normal=0.12),
        "ceramica_terracota": M.textura("T1_ceramica_terracota", "beige_wall_001", 0.4, tinta="#B4573A", rug_mult=0.7,
                                        rug_add=0.3, normal=0.5),
        "microcimento_areia": M.textura("T1_microcimento_areia", "brushed_concrete", 1.2, tinta="#CDB9A0",
                                        rug_mult=0.4, rug_add=0.45, normal=0.35),
        "vidro_claro": M.vidro("T1_vidro_claro", "#EEF1EE", 0.02),
        "agua": M.vidro("T1_agua", "#EEF3F2", 0.0, ior=1.33),
        "massa": M.simples("T1_massa_penne", "#E2C27E", rug=0.7),
        "toalha_terracota": W.favo("T1_toalha_favo_terracota", "#B4573A"),
        "manta": M.textura("T1_manta_mohair_areia", "rough_linen", 0.45, tinta="#CDB9A0", rug_add=0.28, normal=1.2,
                           sheen=0.7, variacao=0.2, desgaste=0.25),
    })
    m["latao_v"] = m["latao_t1"]          # every bathroom fitting in the T1 brushed brass
    m["latao"] = m["latao_t1"]            # lamps and the dining pendant too
    return m


# --- helpers ---------------------------------------------------------------------------------------------------------

def _malha_unica(nome, objs):
    """Convert curve parts to meshes and join them into ONE object, so a box-projected veneer runs on through them
    (separate slats each started the grain at their own origin and repeated the same figure)."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = nome
    return ob


def _tronco(nome, s_topo, s_pe, altura, mat, bisel=0.004):
    """A square leg tapering from s_topo to s_pe, eased edges; origin at its foot."""
    bm = bmesh.new()
    an = []
    for z, s in ((0.0, s_pe), (altura, s_topo)):
        h = s / 2
        an.append([bm.verts.new((x, y, z)) for x, y in ((-h, -h), (h, -h), (h, h), (-h, h))])
    b, t = an
    bm.faces.new(b[::-1])
    bm.faces.new(t)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((b[i], b[j], t[j], t[i]))
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    bv = ob.modifiers.new("bisel", "BEVEL")
    bv.width, bv.segments, bv.limit_method = bisel, 3, "ANGLE"
    bv.harden_normals = True
    for p in me.polygons:
        p.use_smooth = True
    ob.modifiers.new("normais", "WEIGHTED_NORMAL").keep_sharp = True
    M.aplicar(ob, mat)
    return ob


def _anel_plano(nome, r_ext, r_int, esp, mat, seg=128, bisel=0.003):
    """A flat ring (frame) in the x-z plane, `esp` deep towards −y from y = 0; origin at its centre."""
    bm = bmesh.new()
    an = []
    for y in (0.0, -esp):
        for r in (r_ext, r_int):
            an.append([bm.verts.new((r * math.cos(2 * math.pi * i / seg), y, r * math.sin(2 * math.pi * i / seg)))
                       for i in range(seg)])
    eb, ib, ef, if_ = an
    for i in range(seg):
        j = (i + 1) % seg
        bm.faces.new((ef[i], ef[j], if_[j], if_[i]))     # front
        bm.faces.new((eb[j], eb[i], ib[i], ib[j]))       # back
        bm.faces.new((eb[i], eb[j], ef[j], ef[i]))       # outer edge
        bm.faces.new((ib[j], ib[i], if_[i], if_[j]))     # inner edge
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    bv = ob.modifiers.new("bisel", "BEVEL")
    bv.width, bv.segments, bv.limit_method = bisel, 3, "ANGLE"
    bv.harden_normals = True
    for p in me.polygons:
        p.use_smooth = True
    ob.modifiers.new("normais", "WEIGHTED_NORMAL").keep_sharp = True
    M.aplicar(ob, mat)
    return ob


def _cmix(nt, f, a, b):
    """Colour mix a → b by f (sockets or hex strings)."""
    n = nt.nodes.new("ShaderNodeMix")
    n.data_type = "RGBA"
    ins = {s.identifier: s for s in n.inputs}
    for chave, v in (("A_Color", a), ("B_Color", b)):
        if isinstance(v, str):
            ins[chave].default_value = M._hex(v)
        else:
            nt.links.new(v, ins[chave])
    if isinstance(f, (int, float)):
        ins["Factor_Float"].default_value = f
    else:
        nt.links.new(f, ins["Factor_Float"])
    return {s.identifier: s for s in n.outputs}["Result_Color"]


def _cal_relevo(nt, bsdf, vec, forca=0.3):
    """A lime-paint / acrylic-with-plaster relief: two noise scales into a bump."""
    a = Q._ruido(nt, vec, 260.0, detalhe=4.0)
    b = Q._ruido(nt, vec, 35.0, detalhe=3.0, loc=(1.7, 0, 0.4))
    h = Q._no(nt, "ADD", Q._no(nt, "MULTIPLY", a, 0.6), Q._no(nt, "MULTIPLY", b, 0.4))
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = forca
    bump.inputs["Distance"].default_value = 0.0015
    nt.links.new(h, bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])


def _arte_sol(nome, largura, altura):
    """Our canvas for the T1 living room: «um sol em arco a pôr-se, terracota sobre areia» — a terracotta half sun
    sitting on a low horizon, a thin darker arc inside it and a soft ochre halo, warm sand sky, a deeper sand ground
    with a faint terracotta reflection under the sun; acrylic with lime texture (relief, blotchy value), no frame."""
    m, bsdf = M._novo(nome)
    if bsdf is None:
        return m
    nt = m.node_tree
    bsdf.inputs["Roughness"].default_value = 0.92
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vec = tc.outputs["Object"]
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(vec, sep.inputs["Vector"])
    x, z = sep.outputs["X"], sep.outputs["Z"]
    v = Q._no(nt, "ADD", Q._no(nt, "DIVIDE", z, altura), 0.5)
    hz = 0.38
    zh = (hz - 0.5) * altura
    r = 0.29 * largura
    d = Q._no(nt, "SQRT", Q._no(nt, "ADD", Q._no(nt, "POWER", x, 2.0),
                               Q._no(nt, "POWER", Q._no(nt, "SUBTRACT", z, zh), 2.0)))
    acima = Q._suave(nt, Q._no(nt, "SUBTRACT", v, hz), -0.0015, 0.0015)
    ceu = _cmix(nt, Q._suave(nt, v, hz, 1.0), "#DBC3A0", "#E9DDC8")
    chao = _cmix(nt, Q._suave(nt, v, 0.0, hz), "#B99B74", "#C9AE89")
    reflexo = Q._no(nt, "MULTIPLY", Q._no(nt, "SUBTRACT", 1.0, Q._suave(nt, Q._no(nt, "SUBTRACT", hz, v), 0.0, 0.07)),
                    Q._no(nt, "SUBTRACT", 1.0, Q._suave(nt, Q._no(nt, "ABSOLUTE", x), 0.6 * r, 1.05 * r)))
    chao = _cmix(nt, Q._no(nt, "MULTIPLY", reflexo, 0.35), chao, "#B4573A")
    cor = _cmix(nt, acima, chao, ceu)
    halo = Q._no(nt, "MULTIPLY", Q._no(nt, "SUBTRACT", 1.0, Q._suave(nt, d, r + 0.006, r + 0.075)), acima)
    cor = _cmix(nt, Q._no(nt, "MULTIPLY", halo, 0.45), cor, "#D9A77C")
    sol = Q._no(nt, "MULTIPLY", Q._no(nt, "SUBTRACT", 1.0, Q._suave(nt, d, r - 0.0025, r + 0.0025)), acima)
    cor = _cmix(nt, sol, cor, "#B4573A")
    arco = Q._no(nt, "MULTIPLY", Q._no(nt, "SUBTRACT", Q._suave(nt, d, 0.60 * r - 0.003, 0.60 * r),
                                       Q._suave(nt, d, 0.60 * r + 0.006, 0.60 * r + 0.009)), acima)
    cor = _cmix(nt, Q._no(nt, "MULTIPLY", arco, 0.8), cor, "#923F27")
    # lime blotches: value ±6 %
    manchas = Q._no(nt, "ADD", 0.94, Q._no(nt, "MULTIPLY", Q._ruido(nt, vec, 7.0, detalhe=5.0), 0.12))
    mult = nt.nodes.new("ShaderNodeMix")
    mult.data_type, mult.blend_type = "RGBA", "MULTIPLY"
    ins = {s.identifier: s for s in mult.inputs}
    ins["Factor_Float"].default_value = 1.0
    nt.links.new(cor, ins["A_Color"])
    cc = nt.nodes.new("ShaderNodeCombineColor")
    for i in range(3):
        nt.links.new(manchas, cc.inputs[i])
    nt.links.new(cc.outputs["Color"], ins["B_Color"])
    nt.links.new({s.identifier: s for s in mult.outputs}["Result_Color"], bsdf.inputs["Base Color"])
    _cal_relevo(nt, bsdf, vec, 0.35)
    return m


def _arte_horizonte(nome, largura, altura):
    """Our canvas for the T1 bedroom: a sand field split by one terracotta horizon band (soft-edged, slightly
    uneven), pale warm sky above, deeper sand below; lime texture. For a walnut box frame."""
    m, bsdf = M._novo(nome)
    if bsdf is None:
        return m
    nt = m.node_tree
    bsdf.inputs["Roughness"].default_value = 0.92
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vec = tc.outputs["Object"]
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(vec, sep.inputs["Vector"])
    v = Q._no(nt, "ADD", Q._no(nt, "DIVIDE", sep.outputs["Z"], altura), 0.5)
    ond = Q._no(nt, "MULTIPLY", Q._no(nt, "SUBTRACT", Q._ruido(nt, vec, 2.5, (1.0, 1.0, 0.2)), 0.5), 0.03)
    vv = Q._no(nt, "ADD", v, ond)
    hz0, hz1 = 0.40, 0.445
    banda = Q._no(nt, "MULTIPLY", Q._suave(nt, vv, hz0 - 0.008, hz0 + 0.004),
                  Q._no(nt, "SUBTRACT", 1.0, Q._suave(nt, vv, hz1 - 0.004, hz1 + 0.012)))
    ceu = _cmix(nt, Q._suave(nt, v, hz1, 1.0), "#D9C7AA", "#E8DDCB")
    chao = _cmix(nt, Q._suave(nt, v, 0.0, hz0), "#BFA47F", "#CDB593")
    cor = _cmix(nt, Q._suave(nt, vv, hz0 - 0.004, hz0 + 0.004), chao, ceu)
    cor = _cmix(nt, banda, cor, "#B4573A")
    nt.links.new(cor, bsdf.inputs["Base Color"])
    _cal_relevo(nt, bsdf, vec, 0.3)
    return m


V.ARTE_EXTRA["sol_t1"] = _arte_sol
V.ARTE_EXTRA["horizonte_t1"] = _arte_horizonte


# --- living room ------------------------------------------------------------------------------------------------------

def painel_ripado(nome="T1_painel_ripado", largura=2.05, altura=2.50, mats=None, ripa=0.04, prof_ripa=0.02,
                  vao=0.015, fundo=0.009, led=None):
    """Dark-walnut ribbed panel (estilos t1: slats 40 × 20 mm with 15 mm gaps on a matt black backing — the TV wall
    and, 2,95 wide, the headboard): solid slats with eased 1,5 mm edges, centred on the width with equal end gaps, one
    joined mesh so the grain runs on from slat to slat. `fundo` is the backing board depth (9 mm on the wall; 40 mm on
    the headboard, which is 60 mm deep in the box). led: None; "rasante" — a warm strip hidden at the top, grazing
    down the slats (the TV wall); "cima" — a warm line on the top back edge washing the wall above (the headboard).
    Origin: bottom centre on the wall plane (+y = wall), front −y; depth fundo + prof_ripa."""
    m = mats or mats_t1()
    partes = []
    f = G.prisma_arredondado(nome + "_fundo", largura, fundo, altura, 0.001, 0.001)
    f.location.y = -fundo / 2
    M.aplicar(f, m["preto_fundo"])
    partes.append(_malha_unica(nome + "_fundo", [f]))
    passo = ripa + vao
    n = int((largura + vao + 1e-6) // passo)
    x0 = -(n * passo - vao) / 2 + ripa / 2
    ripas = []
    for i in range(n):
        r = G.prisma_arredondado(f"{nome}_ripa{i}", ripa, prof_ripa, altura - 0.002, 0.0015, 0.0015, seg=3)
        r.location.x = x0 + i * passo
        r.location.y = -fundo - prof_ripa / 2
        r.location.z += 0.001
        ripas.append(r)
    rp = _malha_unica(nome + "_ripas", ripas)
    M.aplicar(rp, m["nogueira_escura"])
    partes.append(rp)
    frente = -(fundo + prof_ripa)
    if led == "rasante":
        fita = G.prisma_arredondado(nome + "_led", largura - 0.04, 0.012, 0.006, 0.003, 0.002)
        fita.location = (0, frente - 0.012, altura - 0.012)
        M.aplicar(fita, m["led_quente"]); partes.append(fita)
        partes.append(P._luz(nome + "_luz_led", "AREA", 22 * largura, (0, frente - 0.03, altura - 0.03),
                             (largura - 0.06, 0.02)))
    elif led == "cima":
        fita = G.prisma_arredondado(nome + "_led", largura - 0.12, 0.008, 0.006, 0.003, 0.002)
        fita.location = (0, -0.010, altura + 0.001)
        M.aplicar(fita, m["led_quente"]); partes.append(fita)
        partes.append(P._luz(nome + "_luz_led", "AREA", 4.5 * largura, (0, -0.012, altura + 0.008),
                             (largura - 0.14, 0.012), rot=(math.radians(180), 0, 0)))
    return G.juntar(nome, partes)


def mesa_centro_redonda(nome="T1_mesa_centro_travertino", d=0.80, altura=0.348, mats=None):
    """Round monolithic coffee table in honed travertine (T1 p_s_mesa_centro Ø 0,80 × 0,36 with the rug under it):
    one drum with a soft 1,5 cm top edge on a recessed plinth (Ø −8 cm, 2 cm) that draws a shadow line at the foot.
    Origin: floor centre."""
    m = mats or mats_t1()
    pl = G.prisma_arredondado(nome + "_plinto", d - 0.08, d - 0.08, 0.025, (d - 0.08) / 2, 0.004, seg=24)
    M.aplicar(pl, m["travertino"])
    corpo = G.prisma_arredondado(nome + "_corpo", d, d, altura - 0.02, d / 2, 0.015, seg=24)
    corpo.location.z += 0.02
    M.aplicar(corpo, m["travertino"])
    return G.juntar(nome, [_malha_unica(nome + "_pedra", [pl, corpo])])


def mesa_jantar_retangular(nome="T1_mesa_jantar", comprimento=1.20, largura=0.75, altura=0.75, mats=None):
    """Solid walnut dining table with soft corners (T1 p_j_mesa 1,20 × 0,75 × 0,75, for three): a 3,5 cm top with
    6 cm plan corners and an 8 mm eased edge, a 7 cm apron set back 4 cm, four square legs 5 → 3,5 cm tapering to the
    foot, flush with the apron. Every edge held, none sharp (07 §12.10). Origin: floor centre; length along x."""
    m = mats or mats_t1()
    mad = m["nogueira_t1"]
    partes = []
    t, rec, ah, pt = 0.035, 0.04, 0.07, 0.05
    top = G.prisma_arredondado(nome + "_tampo", comprimento, largura, t, 0.06, 0.008)
    top.location.z = altura - t / 2
    M.aplicar(top, mad); partes.append(top)
    ax, ay = comprimento - 2 * rec, largura - 2 * rec
    aro = []
    for k, (sx, sy, x, y) in enumerate(((ax, 0.022, 0, ay / 2 - 0.011), (ax, 0.022, 0, -ay / 2 + 0.011),
                                        (0.022, ay, ax / 2 - 0.011, 0), (0.022, ay, -ax / 2 + 0.011, 0))):
        b = G.prisma_arredondado(f"{nome}_aro{k}", sx, sy, ah, 0.002, 0.002)
        b.location = (x, y, altura - t - ah / 2)
        aro.append(b)
    a = _malha_unica(nome + "_aro", aro)
    M.aplicar(a, mad); partes.append(a)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = _tronco(f"{nome}_perna{sx}{sy}", pt, 0.035, altura - t, mad)
            p.location = (sx * (ax / 2 - pt / 2), sy * (ay / 2 - pt / 2), 0.0)
            partes.append(p)
    return G.juntar(nome, partes)


def centro_mesa_oval(nome="T1_centro_mesa", mats=None):
    """T1 table centre: an oval walnut tray 0,42 × 0,24, two brushed-brass candlesticks (0,17 and 0,23) with ivory
    candles, a dry olive branch lying beside them."""
    m = mats or mats_t1()
    partes = []
    # the tray: one smooth oval loft — foot, outer wall, a 1 cm rim, the dished floor
    an = [W._anel(a, b, 0.0, z, 2.0, 2.0, 72) for a, b, z in
          ((0.200, 0.110, 0.0), (0.208, 0.118, 0.004), (0.210, 0.120, 0.026), (0.206, 0.116, 0.028),
           (0.198, 0.108, 0.027), (0.195, 0.105, 0.017), (0.010, 0.006, 0.016))]
    tab = W._loft(nome + "_tabuleiro", an, m["nogueira_t1"])
    partes.append(tab)
    for k, (x, y, h) in enumerate(((-0.07, 0.02, 0.17), (0.06, -0.03, 0.23))):
        haste_h = h - 0.10
        base = G.prisma_arredondado(f"{nome}_base{k}", 0.075, 0.075, 0.012, 0.0375, 0.003, seg=16)
        base.location = (x, y, 0.017 + 0.006)
        M.aplicar(base, m["latao_t1"]); partes.append(base)
        hs = G.tubo(f"{nome}_haste{k}", [Vector((x, y, 0.028)), Vector((x, y, 0.016 + haste_h))], 0.007, res=6)
        M.aplicar(hs, m["latao_t1"]); partes.append(hs)
        copo = G.prisma_arredondado(f"{nome}_copo{k}", 0.032, 0.032, 0.02, 0.016, 0.002, seg=12)
        copo.location = (x, y, 0.016 + haste_h + 0.01)
        M.aplicar(copo, m["latao_t1"]); partes.append(copo)
        vela = G.prisma_arredondado(f"{nome}_vela{k}", 0.022, 0.022, 0.10, 0.011, 0.002, seg=12)
        vela.location = (x, y, 0.016 + haste_h + 0.012 + 0.05)
        M.aplicar(vela, m["cera"]); partes.append(vela)
    r = V.ramos_oliveira(nome + "_ramo", n=1, altura=0.42, semente=9, mats=m)
    r.rotation_euler = (0.0, math.radians(86), math.radians(12))
    r.location = (-0.20, -0.16, 0.012)
    partes.append(r)
    return G.juntar(nome, partes)


def jarra_terracota(nome="T1_jarra_terracota", altura=0.24):
    """The low terracotta vase on the TV unit (t1_s_jarra Ø 0,18 × 0,25): local CC0 ceramic_vase_02 re-tinted."""
    return Q.importar("ceramic_vase_02", nome, altura, cor="#B4573A")


# --- kitchen ---------------------------------------------------------------------------------------------------------

def prateleira_cozinha(nome="T1_prateleira_cozinha", largura=1.60, prof=0.25, esp=0.05, base=1.50, mats=None,
                       led=True):
    """Open walnut kitchen shelf (t1_k_prateleira 1,60 × 0,25 × 0,05, bottom at 1,50) on hidden brackets, a warm LED
    strip in a groove under its front edge lighting the worktop. Origin: floor centre on the wall plane (+y = wall),
    front −y."""
    m = mats or mats_t1()
    partes = []
    s = G.prisma_arredondado(nome + "_tabua", largura, prof, esp, 0.004, 0.004)
    s.location = (0, -prof / 2, base + esp / 2)
    M.aplicar(s, m["nogueira_t1"]); partes.append(s)
    if led:
        fita = G.prisma_arredondado(nome + "_led", largura - 0.08, 0.010, 0.004, 0.002, 0.0015)
        fita.location = (0, -prof + 0.04, base - 0.001)
        M.aplicar(fita, m["led_quente"]); partes.append(fita)
        partes.append(P._luz(nome + "_luz", "AREA", 18 * largura, (0, -prof + 0.04, base - 0.006),
                             (largura - 0.1, 0.02)))
    return G.juntar(nome, partes)


def loica_prateleira(nome="T1_loica", mats=None):
    """What stands on the T1 kitchen shelf (estilos t1): a walnut board leaning on the wall, four hand-made stoneware
    plates and four bowls stacked (sand and terracotta), two glasses, a glass jar of pasta with a walnut lid — and a
    third of the shelf left empty. Origin: the shelf top at its centre, on the wall plane (+y = wall); shelf 1,60 long."""
    m = mats or mats_t1()
    partes = []
    # the board, leaning back onto the wall
    tb = G.prisma_arredondado(nome + "_tabua", 0.30, 0.018, 0.42, 0.03, 0.004)
    tb.location.z = 0.21
    tb_raiz = G.juntar(nome + "_tabua_raiz", [tb])
    M.aplicar(tb, m["nogueira_t1"])
    tb_raiz.location = (-0.62, -0.085, 0.0)
    tb_raiz.rotation_euler.x = math.radians(-10)
    partes.append(tb_raiz)
    prato = [(0.085, 0.0), (0.095, 0.003), (0.118, 0.010), (0.132, 0.018), (0.135, 0.020)]
    for k in range(4):
        p = Q._torno(f"{nome}_prato{k}", prato, m["gres_areia" if k % 2 == 0 else "ceramica_terracota"], seg=72,
                     esp=0.005)
        p.location = (-0.33 + 0.003 * (k % 2), -0.13, 0.016 * k)
        partes.append(p)
    taca = [(0.032, 0.0), (0.040, 0.004), (0.058, 0.025), (0.070, 0.055), (0.074, 0.068)]
    for k in range(4):
        t = Q._torno(f"{nome}_taca{k}", taca, m["ceramica_terracota" if k % 2 == 0 else "gres_areia"], seg=64,
                     esp=0.005)
        t.location = (-0.10, -0.12 + 0.002 * (k % 2), 0.024 * k)
        partes.append(t)
    copo = [(0.030, 0.0), (0.033, 0.006), (0.036, 0.10)]
    for k, x in enumerate((0.05, 0.135)):
        c = Q._torno(f"{nome}_copo{k}", copo, m["vidro_claro"], seg=48, esp=0.002)
        c.location = (x, -0.11 - 0.02 * k, 0.0)
        partes.append(c)
    frasco = [(0.046, 0.0), (0.050, 0.004), (0.050, 0.17), (0.044, 0.18)]
    fr = Q._torno(nome + "_frasco", frasco, m["vidro_claro"], seg=48, esp=0.003)
    fr.location = (0.27, -0.12, 0.0)
    partes.append(fr)
    massa = G.prisma_arredondado(nome + "_massa", 0.086, 0.086, 0.115, 0.043, 0.01, seg=12)
    massa.location = (0.27, -0.12, 0.004 + 0.0575)
    M.aplicar(massa, m["massa"])
    massa = _malha_unica(nome + "_massa", [massa])
    partes.append(massa)
    d = massa.modifiers.new("grao", "DISPLACE")
    tx = bpy.data.textures.get("T1_massa_grao") or bpy.data.textures.new("T1_massa_grao", "VORONOI")
    tx.noise_scale = 0.012
    d.texture, d.strength, d.mid_level = tx, 0.006, 0.5
    tampa = G.prisma_arredondado(nome + "_tampa", 0.104, 0.104, 0.022, 0.052, 0.004, seg=12)
    tampa.location = (0.27, -0.12, 0.18 + 0.011)
    M.aplicar(tampa, m["nogueira_t1"]); partes.append(tampa)
    return G.juntar(nome, partes)


# --- hall ------------------------------------------------------------------------------------------------------------

def consola_pe(nome="T1_consola", largura=0.80, prof=0.35, altura=0.85, mats=None):
    """Walnut console with a honed travertine top (t1_h_consola 0,80 × 0,35 × 0,85): two 3 cm walnut slab ends, a
    lower shelf at 0,18, a back rail under the top, a 3 cm travertine top overhanging the ends by 1 cm. Origin: floor
    centre; front −y (its back to the wall)."""
    m = mats or mats_t1()
    mad = m["nogueira_t1"]
    partes = []
    t, e = 0.03, 0.03
    ah = altura - t
    madeira = []
    for s in (-1, 1):
        b = G.prisma_arredondado(f"{nome}_lado{s}", e, prof - 0.02, ah, 0.003, 0.003)
        b.location = (s * (largura / 2 - 0.01 - e / 2), 0.0, ah / 2)
        madeira.append(b)
    pr = G.prisma_arredondado(nome + "_prateleira", largura - 0.02 - 2 * e, prof - 0.04, 0.025, 0.002, 0.002)
    pr.location = (0, 0.0, 0.18 + 0.0125)
    madeira.append(pr)
    tr = G.prisma_arredondado(nome + "_travessa", largura - 0.02 - 2 * e, 0.02, 0.08, 0.002, 0.002)
    tr.location = (0, (prof - 0.02) / 2 - 0.01, ah - 0.04)
    madeira.append(tr)
    w = _malha_unica(nome + "_madeira", madeira)
    M.aplicar(w, mad); partes.append(w)
    top = G.prisma_arredondado(nome + "_tampo", largura, prof, t, 0.004, 0.005)
    top.location = (0, 0, altura - t / 2)
    M.aplicar(top, m["travertino"]); partes.append(top)
    return G.juntar(nome, partes)


def espelho_aro_nogueira(nome="T1_espelho_hall", d=0.60, base=1.05, mats=None):
    """Round mirror Ø 0,60 in a walnut ring 3 cm wide, 2,5 cm deep (t1_h_espelho), a dark backer behind the glass.
    Origin: floor, centred, on the wall plane; `base` is its bottom edge height."""
    m = mats or mats_t1()
    zc = base + d / 2
    aro = _anel_plano(nome + "_aro", d / 2, d / 2 - 0.03, 0.025, m["nogueira_t1"], seg=128)
    aro.location = (0, 0, zc)
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=d / 2 - 0.028, depth=0.005, location=(0, -0.012, zc),
                                        rotation=(math.radians(90), 0, 0))
    v = bpy.context.active_object
    v.name = nome + "_vidro"
    M.aplicar(v, m["espelho"])
    return G.juntar(nome, [aro, v])


# --- bathroom --------------------------------------------------------------------------------------------------------

def banheira_oval(nome="T1_banheira", comprimento=1.60, largura=0.75, altura=0.60, mats=None):
    """Freestanding oval bath in matt white mineral resin (t1_w_banheira 1,60 × 0,75 × 0,60): a soft superellipse
    shell narrowing to its foot, a thin 2–2,5 cm rim, a deep basin with a flat floor at 7 cm and a brass drain in the
    middle; one smooth closed loft. Origin: floor centre; length along x."""
    m = mats or mats_t1()
    a, b = comprimento / 2, largura / 2
    e = 2.5

    def anel(fa, fb, z):
        return W._anel(a * fa, b * fb, 0.0, z, e, e, 96)

    h = altura
    aneis = [anel(0.84, 0.79, 0.0), anel(0.855, 0.81, 0.008), anel(0.90, 0.88, 0.10), anel(0.95, 0.94, 0.26),
             anel(0.985, 0.98, 0.44), anel(1.0, 1.0, h - 0.03), anel(1.0, 1.0, h - 0.008), anel(0.992, 0.985, h),
             anel(0.968, 0.935, h), anel(0.958, 0.915, h - 0.012), anel(0.94, 0.89, h - 0.10),
             anel(0.88, 0.80, h - 0.30), anel(0.78, 0.66, 0.13), anel(0.66, 0.50, 0.08), anel(0.55, 0.38, 0.072),
             anel(0.05, 0.04, 0.07)]
    corpo = W._loft(nome + "_corpo", aneis, m["resina_branca"])
    ralo = W._disco(nome + "_ralo", 0.0, 0.0, 0.073, 0.035, 0.004, "z", m["latao_t1"])
    return G.juntar(nome, [corpo, ralo])


def torneira_chao(nome="T1_torneira_chao", altura=0.92, alcance=0.24, mats=None):
    """Floor-standing bath filler in brushed brass (t1_w_banheira): a floor rosette Ø 0,12, a Ø 0,035 column rising
    `altura`, a spout arching out `alcance` towards −y and turning down over the rim, a lever on the column's side, the
    hand shower standing in a cradle on the back (+y) with its hose looping down into the column. Origin: floor
    centre of the column."""
    m = mats or mats_t1()
    lt = m["latao_t1"]
    partes = []
    ros = G.prisma_arredondado(nome + "_roseta", 0.12, 0.12, 0.012, 0.06, 0.004, seg=16)
    M.aplicar(ros, lt); partes.append(ros)
    col = G.tubo(nome + "_coluna", [Vector((0, 0, 0.01)), Vector((0, 0, altura))], 0.0175, res=8)
    M.aplicar(col, lt); partes.append(col)
    r1, r2 = 0.07, 0.025
    pts = [Vector((0, 0, altura - 0.01)), Vector((0, 0, altura + 0.02))]
    for i in range(1, 9):
        q = (math.pi / 2) * i / 8
        pts.append(Vector((0, -r1 + r1 * math.cos(q), altura + 0.02 + r1 * math.sin(q))))
    yb = -alcance + r2
    pts.append(Vector((0, yb, altura + 0.02 + r1)))
    for i in range(1, 7):
        q = (math.pi / 2) * i / 6
        pts.append(Vector((0, yb - r2 * math.sin(q), altura + 0.02 + r1 - r2 + r2 * math.cos(q))))
    pts.append(Vector((0, -alcance, altura + 0.02 + r1 - r2 - 0.02)))
    bica = G.tubo(nome + "_bica", pts, 0.011, res=6)
    M.aplicar(bica, lt); partes.append(bica)
    cmd = G.tubo(nome + "_comando", [Vector((0.0, 0, altura - 0.07)), Vector((0.05, 0, altura - 0.07))], 0.014,
                 res=6)
    M.aplicar(cmd, lt); partes.append(cmd)
    alav = G.tubo(nome + "_alavanca", [Vector((0.045, 0, altura - 0.06)), Vector((0.06, -0.01, altura + 0.0))],
                  0.004, res=4)
    M.aplicar(alav, lt); partes.append(alav)
    zb = altura - 0.30
    ber = G.tubo(nome + "_berco", [Vector((0, 0.0, zb)), Vector((0, 0.05, zb))], 0.009, res=6)
    M.aplicar(ber, lt); partes.append(ber)
    mao = G.tubo(nome + "_chuveiro_mao", [Vector((0, 0.058, zb - 0.12)), Vector((0, 0.058, zb + 0.10))], 0.013, res=6)
    M.aplicar(mao, lt); partes.append(mao)
    cab = W._disco(nome + "_chuveiro_cabeca", 0.0, 0.058, zb + 0.10, 0.024, 0.03, "z", lt)
    partes.append(cab)
    mang = [Vector((0, 0.058, zb - 0.12)), Vector((0, 0.07, zb - 0.22)), Vector((0, 0.10, 0.30)),
            Vector((0, 0.11, 0.22)), Vector((0, 0.08, 0.17)), Vector((0, 0.03, 0.17)), Vector((0, 0.012, 0.19))]
    mg = G.tubo(nome + "_mangueira", mang, 0.006, res=6)
    M.aplicar(mg, lt); partes.append(mg)
    return G.juntar(nome, partes)


def movel_lavatorio_pousar(nome="T1_movel_lavatorio", largura=0.90, prof=0.50, base=0.45, topo=0.90, mats=None,
                           cuba_d=0.40, cuba_h=0.13, cuba_x=0.0, torneira=True):
    """Wall-hung walnut vanity with a honed travertine top and a round vessel basin (t1_w_movel 0,90 × 0,50, from
    0,45 to 0,90): a carcass with one full-width drawer whose front stops 20 mm under the top (the finger pull, no
    handle), a 3 cm travertine top, a matt white ceramic bowl Ø 0,40 × 0,13 on it (rim ≈ 1,03) and (torneira=True) a
    tall brushed-brass deck mixer beside it — the T1 scene now uses a wall spout centred over the bowl instead (user
    2026-12-08: «há um placement um pouco mais aesthetic?»). Origin: floor centre on the wall plane (+y = wall),
    front −y."""
    m = mats or mats_t1()
    mad = m["nogueira_t1"]
    partes = []
    t, pux = 0.03, 0.02
    hc = topo - t - base
    cx = G.prisma_arredondado(nome + "_caixa", largura, prof - 0.02, hc, 0.003, 0.003)
    cx.location = (0, -(prof - 0.02) / 2, base + hc / 2)
    M.aplicar(cx, mad); partes.append(cx)
    hf = hc - pux - 0.003
    fr = G.prisma_arredondado(nome + "_gaveta", largura - 0.004, 0.02, hf, 0.002, 0.002)
    fr.location = (0, -prof + 0.01, base + 0.003 + hf / 2)
    M.aplicar(fr, mad); partes.append(fr)
    top = G.prisma_arredondado(nome + "_tampo", largura, prof, t, 0.004, 0.005)
    top.location = (0, -prof / 2, topo - t / 2)
    M.aplicar(top, m["travertino"]); partes.append(top)
    rc = cuba_d / 2
    perfil = [(0.07, 0.0), (0.085, 0.004), (0.14 * rc / 0.2, 0.03), (0.18 * rc / 0.2, 0.07), (0.196 * rc / 0.2, 0.11),
              (rc, cuba_h)]
    cuba = Q._torno(nome + "_cuba", perfil, m["ceramica_branca"], seg=96, esp=0.008)
    yc = -prof / 2 + 0.02
    cuba.location = (cuba_x, yc, topo)
    partes.append(cuba)
    ralo = W._disco(nome + "_ralo", cuba_x, yc, topo + 0.009, 0.022, 0.003, "z", m["latao_t1"])
    partes.append(ralo)
    # a tall deck mixer beside the bowl, its spout over the bowl's centre (a wall spout at ≈ 1,15 would stand in the
    # round mirror, whose bottom is at 1,00–1,10)
    if torneira:
        tn = torneira_bancada_alta(nome + "_torneira", alcance=rc + 0.07, mats=m)
        tn.location = (cuba_x + rc + 0.07, yc, topo)
        tn.rotation_euler.z = math.radians(-90)
        partes.append(tn)
    return G.juntar(nome, partes)


def torneira_bancada_alta(nome="T1_torneira_alta", altura=0.30, alcance=0.27, mats=None):
    """A tall single-lever basin mixer in brushed brass for a vessel basin: a round base Ø 0,055, a Ø 0,03 column
    `altura` high, a spout arching out `alcance` towards −y and turning down, a slim lever on top. Origin: its foot on
    the worktop."""
    m = mats or mats_t1()
    lt = m["latao_t1"]
    partes = []
    b = G.prisma_arredondado(nome + "_base", 0.055, 0.055, 0.008, 0.0275, 0.002, seg=12)
    M.aplicar(b, lt); partes.append(b)
    col = G.tubo(nome + "_coluna", [Vector((0, 0, 0.006)), Vector((0, 0, altura))], 0.015, res=8)
    M.aplicar(col, lt); partes.append(col)
    r = 0.05
    pts = [Vector((0, 0, altura - 0.04))]
    for i in range(0, 9):
        q = (math.pi / 2) * i / 8
        pts.append(Vector((0, -r + r * math.cos(q), altura - 0.04 + r * math.sin(q))))
    pts.append(Vector((0, -alcance + 0.02, altura - 0.04 + r)))
    pts.append(Vector((0, -alcance, altura - 0.04 + r - 0.02)))
    pts.append(Vector((0, -alcance, altura - 0.04 + r - 0.045)))
    bc = G.tubo(nome + "_bica", pts, 0.009, res=6)
    M.aplicar(bc, lt); partes.append(bc)
    al = G.tubo(nome + "_alavanca", [Vector((0, 0.0, altura - 0.002)), Vector((0, 0.07, altura + 0.012))], 0.004,
                res=4)
    M.aplicar(al, lt); partes.append(al)
    return G.juntar(nome, partes)


def banquinho(nome="T1_banquinho", largura=0.35, prof=0.35, altura=0.45, mats=None):
    """Small solid walnut stool by the bath (t1_w: 0,35 × 0,35 × 0,45): a 3,5 cm top with eased edges, four square
    legs tapering 3,5 → 3 cm, a low stretcher frame. Origin: floor centre."""
    m = mats or mats_t1()
    mad = m["nogueira_t1"]
    partes = []
    t = 0.035
    top = G.prisma_arredondado(nome + "_tampo", largura, prof, t, 0.02, 0.008)
    top.location.z = altura - t / 2
    M.aplicar(top, mad); partes.append(top)
    o = largura / 2 - 0.035
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = _tronco(f"{nome}_perna{sx}{sy}", 0.035, 0.03, altura - t, mad, bisel=0.003)
            p.location = (sx * o, sy * o, 0.0)
            partes.append(p)
    trav = []
    for k, (sx, sy, x, y) in enumerate(((2 * o, 0.018, 0, o), (2 * o, 0.018, 0, -o), (0.018, 2 * o, o, 0),
                                        (0.018, 2 * o, -o, 0))):
        b = G.prisma_arredondado(f"{nome}_travessa{k}", sx, sy, 0.025, 0.002, 0.002)
        b.location = (x, y, 0.14)
        trav.append(b)
    tv = _malha_unica(nome + "_travessas", trav)
    M.aplicar(tv, mad); partes.append(tv)
    return G.juntar(nome, partes)


def toalha_dobrada(nome="T1_toalha_dobrada", largura=0.30, prof=0.22, camadas=3, mat="toalha_areia", mats=None,
                   semente=4):
    """A honeycomb towel folded in `camadas` soft layers (≈ 1,6 cm each), the fold rounded at the front. Origin: its
    bottom centre."""
    m = mats or mats_t1()
    partes = []
    for k in range(camadas):
        c = G.almofada(f"{nome}{k}", largura - 0.004 * k, prof - 0.003 * k, 0.016, 0.007, crown=0.002,
                       bulge=0.002, rugas=0.0012, res=24, edge_frac=0.3, semente=semente + k)
        c.location.z = 0.015 * k
        M.aplicar(c, m[mat]); partes.append(c)
    return G.juntar(nome, partes)


def tela_sol(nome="T1_tela_sol", largura=0.55, altura=0.70, espessura=0.04):
    """The T1 living-room canvas (t1_s_quadro 0,55 × 0,70): «um sol em arco a pôr-se, terracota sobre areia», acrylic
    with lime texture on a 4 cm stretcher, painted sides, no frame. Origin: bottom centre on the wall plane, front −y."""
    t = G.prisma_arredondado(nome, largura, espessura, altura, 0.003, 0.002)
    t.location.y = -espessura / 2
    M.aplicar(t, V._arte(nome + "_pintura", "sol_t1", largura, altura))
    return G.juntar(nome + "_raiz", [t])


def oliveira(nome="T1_oliveira_substituta", altura=1.40):
    """The small olive tree by the window (t1_s_oliveira 1,4 m): no CC0 olive exists, so the local potted_plant_01
    scan stands in, its pot re-coloured clay terracotta (estilos t1: «vaso de barro»)."""
    return Q.importar("potted_plant_01", nome, altura, cor="#B0673F", so="_pot", lo=0.85, hi=1.1)


def mesa_cabeceira_travertino(nome="T1_mesa_cabeceira", largura=0.45, prof=0.40, altura=0.50, mats=None):
    """The T3 walnut bedside table (one drawer with a finger-pull recess, open niche, recessed plinth) in the T1
    walnut with a honed travertine top (t1_q_mc 0,45 × 0,44 × 0,50). Origin: floor centre; front −y."""
    m = mats or mats_t1()
    r = P.mesa_cabeceira(nome=nome, largura=largura, prof=prof, altura=altura, mats=m, madeira="nogueira_t1")
    for o in r.children:
        if o.name.startswith(nome + "_tampo"):
            M.aplicar(o, m["travertino"])
    return r

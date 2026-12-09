"""Contemporâneo quente bathroom pieces — Senhora da Hora T3 wc1 (shower) and wc2 (bath), mobiliario.json t3_proposta.

Generic sanitary ware and taps until the user sends the brands (user 2026-12-02: «Generic for now», task 185).
Origins:
- wall pieces (WC, vanity, mirror, towel rail, taps, shower set): floor level, centred, ON THE WALL PLANE (y = 0) and
  coming forward to −y — place them at the wall face and turn them to face the room;
- floor pieces (shower tray, bath, glass screen): floor centre of the footprint, front −y.
Brass is the T3 palette's aged brass (#A88B5A); stone the light limestone; walnut as the rest of the house."""
import math

import bmesh
import bpy
from mathutils import Vector, noise

from . import geometria as G
from . import materiais as M
from . import pecas_cq as P
from . import decoracao_cq as D


def favo(nome, cor):
    """Honeycomb (waffle) cotton towel: soft matt cloth, a 7 mm waffle relief, a little sheen."""
    m, bsdf = M._novo(nome)
    if bsdf is None:
        return m
    nt = m.node_tree
    bsdf.inputs["Base Color"].default_value = M._hex(cor)
    bsdf.inputs["Roughness"].default_value = 0.92
    bsdf.inputs["Sheen Weight"].default_value = 0.6
    bsdf.inputs["Sheen Roughness"].default_value = 0.5
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ch = nt.nodes.new("ShaderNodeTexChecker")
    ch.inputs["Scale"].default_value = 140.0
    nt.links.new(tc.outputs["Object"], ch.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 320.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    b1 = nt.nodes.new("ShaderNodeBump")
    b1.inputs["Strength"].default_value = 0.55
    b1.inputs["Distance"].default_value = 0.002
    nt.links.new(ch.outputs["Fac"], b1.inputs["Height"])
    b2 = nt.nodes.new("ShaderNodeBump")
    b2.inputs["Strength"].default_value = 0.3
    b2.inputs["Distance"].default_value = 0.001
    nt.links.new(nz.outputs["Fac"], b2.inputs["Height"])
    nt.links.new(b1.outputs["Normal"], b2.inputs["Normal"])
    nt.links.new(b2.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def vidro_arquitetura(nome, cor="#F6F8F7"):
    """Thin architectural glass (shower screens): clear transmission plus a Fresnel reflection, no refraction — a real
    8 mm pane barely shifts what is behind it, but a solid refracting slab bent the pre-wall seen through it."""
    m, bsdf = M._novo(nome)
    if bsdf is None:
        return m
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    nt.nodes.remove(bsdf)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = M._hex(cor)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = 0.02
    fr = nt.nodes.new("ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = 1.5
    mx = nt.nodes.new("ShaderNodeMixShader")
    # Fresnel only on the faces looking at the camera: on the back face it is total internal reflection, and the ray
    # bounced between the two faces of the 8 mm pane until the glossy bounces ran out, so the glass turned near-black
    # seen at an angle (T2 shower, 2026-12-04)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    frente = nt.nodes.new("ShaderNodeMath")
    frente.operation = "SUBTRACT"
    frente.inputs[0].default_value = 1.0
    nt.links.new(geo.outputs["Backfacing"], frente.inputs[1])
    fac = nt.nodes.new("ShaderNodeMath")
    fac.operation = "MULTIPLY"
    nt.links.new(fr.outputs["Fac"], fac.inputs[0])
    nt.links.new(frente.outputs["Value"], fac.inputs[1])
    nt.links.new(fac.outputs["Value"], mx.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mx.inputs[2])
    nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
    return m


def mats_wc(mats=None):
    """The bathroom materials on top of the living-room and decoration sets."""
    m = mats or D.mats_deco()
    if "ceramica_branca" in m:
        return m
    m.update({
        "ceramica_branca": M.simples("CQ_ceramica_branca_mate", "#F1EEE8", rug=0.38),
        "calcario": M.textura("CQ_calcario_claro", "acg_Travertine009", 0.9, tinta="#E2D7C4", rug_mult=0.45,
                              rug_add=0.42, normal=0.6, variacao=0.08),
        "resina": M.textura("CQ_resina_areia", "brushed_concrete", 1.2, tinta="#D6C6AE", rug_mult=0.4, rug_add=0.5,
                            normal=0.35),
        "latao_v": M.metal_escovado("CQ_latao_envelhecido_t3", "#A88B5A", 0.34, 0.5),
        "espelho": M.simples("CQ_espelho", "#EDEDEA", rug=0.015, metal=1.0),
        "vidro_extra": vidro_arquitetura("CQ_vidro_extraclaro"),
        "acrilico": M.simples("CQ_acrilico_branco", "#F4F1EB", rug=0.1),
        "fundo_escuro": M.simples("CQ_fundo_espelho", "#2A2622", rug=0.8),
        "led_halo": M.simples("CQ_led_halo", "#FFE6C4", rug=0.4, emissao="#FFC27A", forca=60.0),
        "ceramica_areia": M.textura("CQ_ceramica_areia", "beige_wall_001", 0.4, tinta="#D6C6AE", rug_mult=0.7,
                                    rug_add=0.3, normal=0.4),
        "teca": M.textura("CQ_teca", "oak_veneer_01", 0.8, tinta="#8E6440", rug_mult=0.8, rug_add=0.1, normal=0.6),
        "esponja": M.simples("CQ_esponja_natural", "#C59D62", rug=0.95),
        "toalha_areia": favo("CQ_toalha_favo_areia", "#D6C6AE"),
        "toalha_branca": favo("CQ_toalha_favo_branca", "#EDE6DA"),
        "toalha_ferrugem": favo("CQ_toalha_favo_ferrugem", "#8A4224"),
        # the bath front stands in world axes: its tile grid lies on x-z
        "gres_frente": M.ladrilho("CQ_gres_travertino_120x60_frente", "acg_Travertine009", 1.37, 1.2, 0.6, plano="xz",
                                  tinta="#D6C6AE", rug_mult=0.5, rug_add=0.35, normal=0.8),
    })
    return m


# --- helpers ---------------------------------------------------------------------------------------------------------

def _malha(ob):
    """Curve → mesh in place (booleans need a mesh); keeps name and transform."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    novo = bpy.data.objects.new(ob.name + "_m", me)
    bpy.context.scene.collection.objects.link(novo)
    novo.matrix_world = ob.matrix_world.copy()
    nome = ob.name
    bpy.data.objects.remove(ob, do_unlink=True)
    novo.name = nome
    return novo


def _furar(ob, cortador):
    """Carve `cortador` out of `ob` (exact boolean, the cutter's material on the new faces) and bake it."""
    md = ob.modifiers.new("furo", "BOOLEAN")
    md.operation, md.solver, md.object = "DIFFERENCE", "EXACT", cortador
    if hasattr(md, "material_mode"):
        md.material_mode = "TRANSFER"
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.remove(md)
    velho = ob.data
    ob.data = me
    bpy.data.meshes.remove(velho)


def _anel(a, b, yc, z, n_frente=2.4, n_tras=6.0, n=64):
    """A ring for the WC body: superellipse a × b round (0, yc), rounder at the front (−y), squarer at the back."""
    pts = []
    for k in range(n):
        t = 2 * math.pi * k / n
        c, s = math.cos(t), math.sin(t)
        e = n_tras if s > 0 else n_frente
        pts.append(Vector((a * math.copysign(abs(c) ** (2 / e), c), yc + b * math.copysign(abs(s) ** (2 / e), s), z)))
    return pts


def _loft(nome, aneis, mat):
    """A closed smooth solid through rings (first and last closed by n-gons)."""
    bm = bmesh.new()
    rings = [[bm.verts.new(p) for p in r] for r in aneis]
    n = len(aneis[0])
    for i in range(len(rings) - 1):
        for k in range(n):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % n], rings[i + 1][(k + 1) % n], rings[i + 1][k]))
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    for f in me.polygons:
        f.use_smooth = True
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    sub = ob.modifiers.new("suave", "SUBSURF")
    sub.levels = sub.render_levels = 2
    M.aplicar(ob, mat)
    return ob


def _disco(nome, x, y, z, raio, esp, eixo, mat, res=6):
    """A short cylinder (rosette, knob, drain) of radius `raio` and length `esp` along axis 'y' (towards −y) or 'z'."""
    a = Vector((x, y, z))
    b = a + (Vector((0, -esp, 0)) if eixo == "y" else Vector((0, 0, esp)))
    ob = G.tubo(nome, [a, b], raio, res=res)
    M.aplicar(ob, mat)
    return ob


def _placa(nome, largura, altura, esp, raio, y_centro, z0, mat):
    """A flat panel in the wall plane (x × z) with rounded corners `raio`, `esp` thick round y = y_centro."""
    ob = G.prisma_arredondado(nome, largura, altura, esp, max(raio, 0.0015), min(0.0012, esp / 2 * 0.9))
    ob.rotation_euler.x = math.radians(90)
    ob.location = (0, y_centro, z0 + altura / 2)
    M.aplicar(ob, mat)
    return ob


def _contorno(largura, altura, raio, y, z0, seg=6):
    """Closed rounded-rectangle path in the wall plane (x × z), bottom at z0."""
    hw, hh = largura / 2, altura / 2
    r = max(0.005, min(raio, hw, hh))
    pts = []
    for cx, cz, a0 in ((hw - r, hh - r, 0), (-hw + r, hh - r, 90), (-hw + r, -hh + r, 180), (hw - r, -hh + r, 270)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            pts.append(Vector((cx + r * math.cos(a), y, z0 + hh + cz + r * math.sin(a))))
    pts.append(pts[0].copy())
    return pts


# --- sanitary ware ---------------------------------------------------------------------------------------------------

def sanita_suspensa(nome="CQ_sanita", largura=0.36, prof=0.53, assento=0.42, placa=0.95, mats=None):
    """Generic rimless wall-hung WC in matt white ceramic (T3 p_w1_sanita / p_w2_sanita): a soft egg-shaped bowl
    0,36 × 0,53 tapering to the wall, a slim soft-close seat with its lid closed (seat at 0,42), and the brass flush
    plate 0,25 × 0,16 on the pre-wall at `placa` (centre height). Origin: floor, centred, on the PRE-WALL face (y = 0)."""
    m = mats_wc(mats)
    partes = []
    a0, b0 = largura / 2, prof / 2
    zt = assento - 0.025
    corpo = []
    for k in range(13):                                   # the inner bowl, from its outlet up to the rim
        s = 1 - k / 12
        ai, bi = a0 - 0.035, b0 - 0.045
        corpo.append(_anel(ai + (0.045 - ai) * s ** 0.7, bi + (0.06 - bi) * s ** 0.7, -b0 - 0.01 + (-0.03) * s,
                           zt - 0.004 - 0.17 * s ** 0.9))
    corpo.append(_anel(a0 - 0.012, b0 - 0.012, -b0, zt + 0.002))     # the rim, softly rounded
    for k in range(10):                                   # the outer body, tapering towards the wall and down
        t = k / 9
        a, b = a0 - 0.05 * t ** 1.6, b0 - 0.075 * t ** 1.4
        corpo.append(_anel(a, b, -b, zt - 0.27 * t))
    a, b = a0 - 0.05, b0 - 0.075
    corpo.append(_anel(a * 0.8, b * 0.8, -b, zt - 0.27))
    partes.append(_loft(nome + "_bacia", corpo, m["ceramica_branca"]))
    # seat and closed lid, a fine split line between them
    aa, bb = a0 - 0.002, b0 - 0.006
    tampa = [_anel(aa, bb, -bb - 0.008, zt + 0.001), _anel(aa, bb, -bb - 0.008, assento - 0.002),
             _anel(aa - 0.003, bb - 0.003, -bb - 0.008, assento + 0.001), _anel(aa, bb, -bb - 0.008, assento + 0.004),
             _anel(aa - 0.004, bb - 0.004, -bb - 0.008, assento + 0.020), _anel(aa - 0.02, bb - 0.03, -bb - 0.01,
                                                                                  assento + 0.024)]
    partes.append(_loft(nome + "_tampa", tampa, m["ceramica_branca"]))
    if placa:
        pl = _placa(nome + "_placa", 0.25, 0.16, 0.006, 0.006, -0.003, placa - 0.08, m["latao_v"])
        partes.append(pl)
        for s in (-1, 1):
            partes.append(_placa(f"{nome}_botao{s}", 0.112, 0.14, 0.004, 0.005, -0.0075, placa - 0.07, m["latao_v"]))
            partes[-1].location.x = s * 0.059
    return G.juntar(nome, partes)


def torneira_parede(nome="CQ_torneira_parede", bica=0.17, alavanca=0.11, mats=None):
    """Wall-mounted basin / bath mixer in aged brass: a round rosette, a round spout Ø 0,022 coming out `bica` and
    turning down at the tip, a slim lever on its own rosette `alavanca` to the right. Origin: the spout axis on the wall
    plane (y = 0); out towards −y."""
    m = mats_wc(mats)
    partes = [_disco(nome + "_roseta", 0, 0, 0, 0.03, 0.008, "y", m["latao_v"]),
              _disco(nome + "_roseta2", alavanca, 0, 0, 0.026, 0.008, "y", m["latao_v"])]
    r = 0.016
    pts = [Vector((0, -0.006, 0)), Vector((0, -bica + r, 0))]
    for i in range(1, 7):
        a = (math.pi / 2) * i / 6
        pts.append(Vector((0, -bica + r - r * math.sin(a), -r + r * math.cos(a))))
    bc = G.tubo(nome + "_bica", pts, 0.011, res=6)
    M.aplicar(bc, m["latao_v"]); partes.append(bc)
    corpo = G.tubo(nome + "_comando", [Vector((alavanca, -0.006, 0)), Vector((alavanca, -0.034, 0))], 0.013, res=6)
    M.aplicar(corpo, m["latao_v"]); partes.append(corpo)
    al = G.tubo(nome + "_alavanca", [Vector((alavanca, -0.03, 0.008)), Vector((alavanca, -0.05, 0.075))], 0.004, res=4)
    M.aplicar(al, m["latao_v"]); partes.append(al)
    return G.juntar(nome, partes)


def chuveiro_conjunto(nome="CQ_chuveiro", altura=2.10, braco=0.35, d_chuveiro=0.25, misturadora=1.10, mao=True,
                      lado_mao=1, mats=None):
    """Shower set in aged brass: a wall arm `braco` with a round rain head Ø 0,25 at `altura`, a round thermostatic
    mixer plate Ø 0,13 with two knobs at `misturadora`, and a hand shower on a wall holder with its hose hanging in a
    loose loop. Origin: floor, on the wall plane; everything comes forward to −y, the hand shower 0,22 to +x
    (`lado_mao` = −1: to −x, away from a glass screen)."""
    m = mats_wc(mats)
    L = m["latao_v"]
    za = altura + 0.035
    partes = [_disco(nome + "_roseta_braco", 0, 0, za, 0.028, 0.008, "y", L)]
    br = G.tubo(nome + "_braco", [Vector((0, -0.006, za)), Vector((0, -braco, za))], 0.01, res=6)
    pe = G.tubo(nome + "_pescoco", [Vector((0, -braco, za)), Vector((0, -braco, altura + 0.006))], 0.008, res=6)
    for o in (br, pe):
        M.aplicar(o, L); partes.append(o)
    partes.append(_disco(nome + "_cabeca", 0, -braco, altura - 0.002, d_chuveiro / 2, 0.008, "z", L))
    partes.append(_disco(nome + "_placa", 0, 0, misturadora, 0.065, 0.01, "y", L))
    for k, x in enumerate((-0.03, 0.03)):
        partes.append(_disco(f"{nome}_manipulo{k}", x, -0.01, misturadora, 0.018, 0.03, "y", L))
    if mao:
        xs, zh, zs = 0.22 * lado_mao, misturadora + 0.16, misturadora - 0.08
        partes.append(_disco(nome + "_saida", xs, 0, zs, 0.018, 0.006, "y", L))
        sd = G.tubo(nome + "_cotovelo", [Vector((xs, -0.006, zs)), Vector((xs, -0.03, zs))], 0.011, res=6)
        su = G.tubo(nome + "_suporte", [Vector((xs, 0, zh)), Vector((xs, -0.04, zh))], 0.009, res=6)
        pg = G.tubo(nome + "_punho", [Vector((xs, -0.046, zh - 0.10)), Vector((xs, -0.05, zh + 0.09))], 0.012, res=6)
        ch = G.tubo(nome + "_chuveiro_mao", [Vector((xs, -0.048, zh + 0.10)), Vector((xs, -0.066, zh + 0.106))], 0.04,
                    res=6)
        mang = []
        for i in range(25):
            u = i / 24
            mang.append(Vector((xs + lado_mao * 0.07 * math.sin(math.pi * u), -0.03 - 0.016 * u - 0.03 * math.sin(math.pi * u),
                                zs + (zh - 0.10 - zs) * u - 0.55 * math.sin(math.pi * u) ** 1.3)))
        mg = G.tubo(nome + "_mangueira", mang, 0.0065, res=4)
        for o in (sd, su, pg, ch, mg):
            M.aplicar(o, L); partes.append(o)
    return G.juntar(nome, partes)


def lavatorio_suspenso(nome="CQ_lavatorio", largura=0.70, prof=0.45, topo=0.88, alt_movel=0.31, pedra=0.12,
                       cuba=(0.40, 0.30), cuba_x=-0.11, torneira=True, torneira_z=0.08, mats=None):
    """Wall-hung walnut vanity with a light limestone basin-top (T3 p_w1_movel 0,70 × 0,45, top 0,88; wc2 compact
    0,58): a drawer unit 0,31 high whose front stops 2,5 cm short of the stone (the finger pull, no handle), a 12 cm
    limestone slab with a soft carved basin (`cuba` W × D, 10 cm deep; `cuba_x` moves it sideways to leave a ledge for
    the accessories) and a brass slotted drain, the wall-mounted brass mixer above it. Origin: floor, centred, on the
    wall plane; front −y."""
    m = mats_wc(mats)
    partes = []
    z0 = topo - pedra - alt_movel
    cx = G.prisma_arredondado(nome + "_movel", largura - 0.004, prof - 0.03, alt_movel, 0.004, 0.003)
    cx.location.y = -(prof - 0.03) / 2
    cx.location.z += z0
    M.aplicar(cx, m["nogueira_macica"]); partes.append(cx)
    gv = G.prisma_arredondado(nome + "_gaveta", largura - 0.006, 0.02, alt_movel - 0.025, 0.003, 0.002)
    gv.location.y = -prof + 0.01
    gv.location.z += z0
    M.aplicar(gv, m["nogueira_macica"]); partes.append(gv)
    pd = _malha(G.prisma_arredondado(nome + "_pedra", largura, prof, pedra, 0.006, 0.003))
    pd.location.y = -prof / 2
    pd.location.z += topo - pedra
    M.aplicar(pd, m["calcario"])
    yc = -prof / 2 - 0.02
    ct = G.almofada(nome + "_cortador", cuba[0], cuba[1], 0.20, 0.075, res=24, subdiv=0)
    ct.location = (cuba_x, yc, topo - 0.10)
    M.aplicar(ct, m["calcario"])
    _furar(pd, ct)
    bpy.data.objects.remove(ct, do_unlink=True)
    partes.append(pd)
    partes.append(_disco(nome + "_ralo", cuba_x, yc, topo - 0.10 + 0.0005, 0.02, 0.002, "z", m["latao_v"]))
    if torneira:
        t = torneira_parede(nome + "_torneira", bica=min(0.20, prof / 2 + 0.02 - cuba[1] / 2 + 0.06), mats=m)
        t.location = (cuba_x, 0, topo + torneira_z)       # below the mirror (its bottom edge at ≈ 1,00)
        partes.append(t)
    return G.juntar(nome, partes)


def espelho_retroiluminado(nome="CQ_espelho", largura=0.60, altura=0.80, raio=0.0, esp=0.03, base=1.00, mats=None):
    """Backlit mirror (halo 2700 K, T3 p_w1_espelho 0,60 × 0,80; wc2 rounded): a 5 mm mirror on a recessed dark backer
    3 cm off the wall, a warm LED ring just inside its edge washing the wall round it. raio: corner radius (0 square;
    0,08 the wc2 one). Origin: floor, centred, on the wall plane; `base` is the bottom edge height."""
    m = mats_wc(mats)
    partes = [_placa(nome + "_fundo", largura - 0.08, altura - 0.08, esp - 0.006, max(raio - 0.04, 0.0015),
                     -(esp - 0.006) / 2, base + 0.04, m["fundo_escuro"]),
              _placa(nome + "_vidro", largura, altura, 0.005, raio, -esp + 0.0025, base, m["espelho"])]
    led = G.tubo(nome + "_led", _contorno(largura - 0.07, altura - 0.07, max(raio - 0.035, 0.01), -0.008,
                                          base + 0.035), 0.004, res=3)
    M.aplicar(led, m["led_halo"]); partes.append(led)
    return G.juntar(nome, partes)


def resguardo_vidro(nome="CQ_resguardo", largura=0.80, altura=2.00, base=0.0, parede="dir", barra=-0.90, esp=0.008,
                    mats=None, barra_pos=0.10, barra_alt=0.06):
    """Fixed extra-clear glass screen, 8 mm (T3 p_w1_resguardo 0,80 × 2,00 on the tray; wc2 0,70 × 1,45 on the bath),
    a brushed aged-brass wall profile and a Ø 0,016 stabiliser bar from its top to the wall behind (`barra`: signed
    length along y; 0 = none), `barra_pos` in from the free end and `barra_alt` under the top (negative: above it, a
    rail capping a second glass). parede: the end fixed to the wall, "dir" (+x) or "esq" (−x); the U profile's outer
    face is the glass end, on the wall (it stood 1,6 cm into the wall until 2026-12-08). Origin: floor centre under
    the glass; `base` lifts it (tray 0,02, bath rim 0,55)."""
    m = mats_wc(mats)
    s = 1 if parede == "dir" else -1
    v = G.prisma_arredondado(nome + "_vidro", largura, esp, altura, 0.002, 0.0015)
    v.location.z += base
    M.aplicar(v, m["vidro_extra"])
    pf = G.prisma_arredondado(nome + "_perfil", 0.02, 0.026, altura, 0.002, 0.0015)
    pf.location.x = s * (largura / 2 - 0.01)
    pf.location.z += base
    M.aplicar(pf, m["latao_v"])
    partes = [v, pf]
    if barra:
        x, zb = -s * (largura / 2 - barra_pos), base + altura - barra_alt
        sg = 1 if barra > 0 else -1
        bb = G.tubo(nome + "_barra", [Vector((x, 0, zb)), Vector((x, barra, zb))], 0.008, res=6)
        M.aplicar(bb, m["latao_v"]); partes.append(bb)
        rs = G.tubo(nome + "_barra_roseta", [Vector((x, barra - sg * 0.006, zb)), Vector((x, barra, zb))], 0.02, res=6)
        M.aplicar(rs, m["latao_v"]); partes.append(rs)
        gr = G.prisma_arredondado(nome + "_grampo", 0.03, 0.024, 0.03, 0.003, 0.002)
        gr.location.x = x
        gr.location.z += zb - 0.015
        M.aplicar(gr, m["latao_v"]); partes.append(gr)
    return G.juntar(nome, partes)


def base_duche(nome="CQ_base_duche", largura=1.50, prof=0.90, esp=0.02, mats=None):
    """Level shower tray in sand mineral resin (T3 p_w1_base 1,50 × 0,90): a fine anti-slip grain and a linear drain
    0,70 × 0,05 in aged brass along the back (+y, the wall). Origin: floor centre."""
    m = mats_wc(mats)
    b = G.prisma_arredondado(nome + "_resina", largura, prof, esp, 0.004, 0.003)
    M.aplicar(b, m["resina"])
    r = G.prisma_arredondado(nome + "_ralo", 0.70, 0.05, 0.003, 0.002, 0.001)
    r.location.y = prof / 2 - 0.07
    r.location.z += esp - 0.0015
    M.aplicar(r, m["latao_v"])
    partes = [b, r]
    for k in range(-16, 17):                              # the grate's slots
        f = G.prisma_arredondado(f"{nome}_fenda{k + 16}", 0.012, 0.032, 0.001, 0.0008, 0.0004)
        f.location = (k * 0.02, prof / 2 - 0.07, esp + 0.0012 + 0.0005)
        M.aplicar(f, m["fundo_escuro"]); partes.append(f)
    return G.juntar(nome, partes)


def banheira_encastrada(nome="CQ_banheira", largura=1.50, prof=0.70, altura=0.55, fundo=0.42, lado_ralo=-1,
                        frente=True, mats=None):
    """Built-in bath 1,50 × 0,70 × 0,55 (T3 p_w2_banheira): a white acrylic tub with a soft rounded basin 0,42 deep
    inside a narrow flat rim, the front panel clad in the 120 × 60 travertine-effect porcelain of the walls, a brass
    drain and overflow at the tap end (`lado_ralo`: −1 the −x end, 1 the +x end). Origin: floor centre; front −y (its
    back long side against the wall). frente=False: the tub only (rim, basin, waste, overflow) — its body set 2 cm back
    and hidden, for an apron the apartment model builds wall to wall up to the rim's underside (altura − 0,02)."""
    m = mats_wc(mats)
    corpo = _malha(G.prisma_arredondado(nome + "_frente", largura, prof - (0 if frente else 0.02), altura - 0.02,
                                        0.003, 0.002))
    if not frente:
        corpo.location.y += 0.01
    M.aplicar(corpo, m["gres_frente"] if frente else m["acrilico"])
    rb = _malha(G.prisma_arredondado(nome + "_rebordo", largura + 0.01, prof + 0.01, 0.02, 0.004, 0.003))
    rb.location.z += altura - 0.02
    M.aplicar(rb, m["acrilico"])
    ct = G.almofada(nome + "_cortador", largura - 0.16, prof - 0.16, 0.90, 0.16, res=28, subdiv=0)
    ct.location = (0, 0, altura - fundo)
    M.aplicar(ct, m["acrilico"])
    for o in (corpo, rb):
        _furar(o, ct)
    bpy.data.objects.remove(ct, do_unlink=True)
    xr = lado_ralo * (largura / 2 - 0.30)
    partes = [corpo, rb, _disco(nome + "_ralo", xr, 0, altura - fundo + 0.0005, 0.025, 0.002, "z", m["latao_v"])]
    xo = lado_ralo * (largura / 2 - 0.08)
    ov = G.tubo(nome + "_ladrao", [Vector((xo - lado_ralo * 0.001, 0, altura - 0.12)),
                                   Vector((xo - lado_ralo * 0.006, 0, altura - 0.12))], 0.025, res=6)
    M.aplicar(ov, m["latao_v"]); partes.append(ov)
    return G.juntar(nome, partes)


def toalheiro_eletrico(nome="CQ_toalheiro", largura=0.45, altura=0.80, base=0.90, barras=7, afast=0.06, mats=None):
    """Electric ladder towel rail in aged brass (T3 p_w1_toalheiro 0,45 × 0,80; wc2 0,30): two Ø 0,025 uprights and
    `barras` Ø 0,016 bars on four stand-offs `afast` from the wall. Bar k sits at base + 0,04 + (altura − 0,08)·k /
    (barras − 1). Origin: floor, centred, on the wall plane; the rail comes forward to −y."""
    m = mats_wc(mats)
    L = m["latao_v"]
    partes = []
    xi = largura / 2 - 0.0125
    for s in (-1, 1):
        u = G.tubo(f"{nome}_montante{s}", [Vector((s * xi, -afast, base)), Vector((s * xi, -afast, base + altura))],
                   0.0125, res=6)
        M.aplicar(u, L); partes.append(u)
        for zz in (base + 0.07, base + altura - 0.07):
            e = G.tubo(f"{nome}_afastador{s}_{int(zz * 100)}", [Vector((s * xi, 0, zz)), Vector((s * xi, -afast, zz))],
                       0.0075, res=4)
            M.aplicar(e, L); partes.append(e)
            partes.append(_disco(f"{nome}_roseta{s}_{int(zz * 100)}", s * xi, 0, zz, 0.018, 0.006, "y", L))
    for k in range(barras):
        z = base + 0.04 + (altura - 0.08) * k / (barras - 1)
        b = G.tubo(f"{nome}_barra{k}", [Vector((-xi, -afast, z)), Vector((xi, -afast, z))], 0.008, res=4)
        M.aplicar(b, L); partes.append(b)
    return G.juntar(nome, partes)


def barra_z(base=0.90, altura=0.80, barras=7, k=0):
    return base + 0.04 + (altura - 0.08) * k / (barras - 1)


def toalha_varao(nome="CQ_toalha", largura=0.38, frente=0.42, tras=0.30, raio=0.026, esp=0.014, mat="toalha_areia",
                 mats=None, semente=3):
    """A folded honeycomb towel hung over a rail bar: front panel `frente` and back panel `tras` hanging from a soft
    top round the bar (`raio` wide, so it passes in front of and behind the lower bars of a ladder rail), loose waves
    and a slightly flared hem. Stack a second towel over it with a larger `raio`. Origin: the bar's centre; width
    along x, front −y."""
    m = mats_wc(mats)
    rz = 0.008 + esp / 2 + 0.001                           # the top rests on the bar
    q = math.pi * (raio + rz) / 2
    comp = frente + q + tras
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=max(8, int(largura / 0.008)),
                                    y_subdivisions=max(8, int(comp / 0.008)), size=1)
    ob = bpy.context.active_object
    ob.name = nome
    for v in ob.data.vertices:
        x, s = v.co.x * largura, (v.co.y + 0.5) * comp
        if s < frente:
            Y, Z, lado = -raio, -(frente - s), -1
        elif s < frente + q:
            a = math.pi * (s - frente) / q
            Y, Z, lado = -raio * math.cos(a), rz * math.sin(a), 0
        else:
            Y, Z, lado = raio, -(s - frente - q), 1
        pend = min(1.0, max(0.0, -Z) / 0.3)
        onda = 0.006 * (0.5 + 0.5 * math.sin(x * 26 + 2.0 * noise.noise(Vector((x * 4, semente, Z * 2)))))
        Y += lado * onda * pend
        Y += lado * 0.006 * max(0.0, (-Z - (frente if lado < 0 else tras) + 0.06) / 0.06)    # flared hem
        v.co = Vector((x, Y, Z))
    sol = ob.modifiers.new("espessura", "SOLIDIFY"); sol.thickness = esp; sol.offset = 0.0
    sub = ob.modifiers.new("suave", "SUBSURF"); sub.levels = sub.render_levels = 1
    bpy.ops.object.shade_smooth()
    M.aplicar(ob, m[mat])
    return G.juntar(nome + "_raiz", [ob])


# --- accessories -----------------------------------------------------------------------------------------------------

def doseador(nome="CQ_doseador", d=0.07, h=0.16, mats=None):
    """Soap dispenser in matt sand ceramic with an aged-brass pump, Ø 0,07 × 0,16 (T3 wc1, wc2)."""
    m = mats_wc(mats)
    c = G.prisma_arredondado(nome + "_corpo", d, d, h - 0.035, d / 2 - 0.0005, 0.009)
    M.aplicar(c, m["ceramica_areia"])
    partes = [c, _disco(nome + "_colar", 0, 0, h - 0.035, 0.012, 0.01, "z", m["latao_v"]),
              _disco(nome + "_haste", 0, 0, h - 0.025, 0.0045, 0.018, "z", m["latao_v"])]
    bc = G.tubo(nome + "_bico", [Vector((0, 0.008, h - 0.006)), Vector((0, -0.032, h - 0.006)),
                                 Vector((0, -0.036, h - 0.012))], 0.0045, res=4)
    M.aplicar(bc, m["latao_v"]); partes.append(bc)
    partes.append(_disco(nome + "_topo", 0, 0, h - 0.01, 0.009, 0.008, "z", m["latao_v"]))
    return G.juntar(nome, partes)


def copo_ceramica(nome="CQ_copo_ceramica", d=0.07, h=0.10, mats=None):
    """Toothbrush cup in matt sand ceramic, Ø 0,07 × 0,10 (T3 wc2)."""
    m = mats_wc(mats)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=d / 2, depth=h, location=(0, 0, h / 2),
                                        end_fill_type="NOTHING")
    c = bpy.context.active_object
    c.name = nome
    s = c.modifiers.new("parede", "SOLIDIFY"); s.thickness = 0.005; s.offset = -1
    bv = c.modifiers.new("bisel", "BEVEL"); bv.width = 0.002; bv.segments = 2
    bpy.ops.object.shade_smooth()
    M.aplicar(c, m["ceramica_areia"])
    return G.juntar(nome + "_raiz", [c, _disco(nome + "_fundo", 0, 0, 0, d / 2 - 0.002, 0.008, "z", m["ceramica_areia"])])


def tabuleiro_travertino(nome="CQ_tabuleiro_travertino", comprimento=0.24, largura=0.12, mats=None):
    """Small honed travertine tray 0,24 × 0,12 × 0,015 (T3 wc1, under the dispenser and the candle)."""
    m = mats_wc(mats)
    t = G.prisma_arredondado(nome, comprimento, largura, 0.015, 0.012, 0.004)
    M.aplicar(t, m["travertino"])
    return G.juntar(nome + "_raiz", [t])


def tabuleiro_teca(nome="CQ_tabuleiro_teca", comprimento=0.66, largura=0.22, mats=None):
    """Slatted teak bath tray laid across the bath (T3 wc2): six slats with ≈ 1 cm gaps on two cross rails that sit
    just inside the rims. Origin: bottom centre (on the rims); length along x."""
    m = mats_wc(mats)
    n, w = 6, 0.025
    gap = (largura - n * w) / (n - 1)
    partes = []
    for k in range(n):
        r = G.prisma_arredondado(f"{nome}_ripa{k}", comprimento, w, 0.012, 0.004, 0.002)
        r.location.y = -largura / 2 + w / 2 + k * (w + gap)
        M.aplicar(r, m["teca"]); partes.append(r)
    for s in (-1, 1):
        t = G.prisma_arredondado(f"{nome}_travessa{s}", 0.025, largura, 0.015, 0.003, 0.002)
        t.location.x = s * (comprimento / 2 - 0.09)
        t.location.z -= 0.015
        M.aplicar(t, m["teca"]); partes.append(t)
    return G.juntar(nome, partes)


def esponja_natural(nome="CQ_esponja", d=0.11, mats=None):
    """Natural sea sponge ≈ 0,11 × 0,09 × 0,07, lumpy and porous."""
    m = mats_wc(mats)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=d / 2, location=(0, 0, 0))
    e = bpy.context.active_object
    e.name = nome
    for v in e.data.vertices:
        n = v.co.normalized()
        v.co += n * (0.010 * noise.noise(v.co * 40) + 0.004 * noise.noise(v.co * 110))
        v.co.x, v.co.y, v.co.z = v.co.x, v.co.y * 0.85, max(v.co.z * 0.62, -d * 0.24)
    e.location.z = d * 0.24
    sub = e.modifiers.new("suave", "SUBSURF"); sub.levels = sub.render_levels = 1
    bpy.ops.object.shade_smooth()
    M.aplicar(e, m["esponja"])
    return G.juntar(nome + "_raiz", [e])


def frasco_ambar(nome="CQ_frasco_ambar", d=0.055, h=0.14, mats=None):
    """Amber glass bottle Ø 0,055 × 0,14 with an aged-brass cap (bath oil)."""
    m = mats_wc(mats)
    c = G.prisma_arredondado(nome + "_corpo", d, d, h * 0.72, d / 2 - 0.0005, 0.01)
    M.aplicar(c, m["vidro_ambar"])
    return G.juntar(nome, [c, _disco(nome + "_gargalo", 0, 0, h * 0.70, 0.011, h * 0.15, "z", m["vidro_ambar"]),
                           _disco(nome + "_tampa", 0, 0, h * 0.84, 0.0135, h * 0.16, "z", m["latao_v"])])

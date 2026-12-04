"""Contemporâneo quente decoration (Senhora da Hora T3 decor list, `dados/estilos.json` t3.decoracao): books, candle,
bowls and vases (CC0 scans from the local Poly Haven library, re-tinted), the abstract canvas, the dining
centrepiece, the table lamp, curtains and the throw. Origin of every piece: its bottom centre; front −y.
Measurements in metres (user 2026-12-02: always state them)."""
import math
import os

import bmesh
import bpy
from mathutils import Vector

from . import geometria as G
from . import materiais as M
from . import pecas_cq as P


def mats_deco():
    m = P.mats_cq()
    m.update({
        "tela_creme": M.textura("CQ_tela_creme", "rough_linen", 0.30, tinta="#E2D8C8", rug_add=0.2, normal=0.8),
        "tela_ferrugem": M.textura("CQ_tela_ferrugem", "rough_linen", 0.30, tinta="#A2502F", rug_add=0.2, normal=0.8),
        "papel": M.simples("CQ_papel_paginas", "#EFE8DA", rug=0.85),
        "cera": M.simples("CQ_cera_marfim", "#F3EBDD", rug=0.6),
        "latao_velho": M.metal_escovado("CQ_latao_envelhecido", "#9C7A45", 0.42, 0.4),
        "chama": M.simples("CQ_chama", "#FFD7A0", rug=0.5, emissao="#FFB04A", forca=30.0),
        "ramo": M.simples("CQ_ramo_seco", "#7D7A5C", rug=0.8),
        "folha_seca": M.simples("CQ_folha_oliveira_seca", "#8E9278", rug=0.75),
        "ceramica_creme": M.textura("CQ_ceramica_creme", "beige_wall_001", 0.5, tinta="#E3D6C0", rug_mult=0.7,
                                    rug_add=0.25, normal=0.5),
        "voile": voile_linho(),
    })
    return m


def voile_linho(nome="CQ_voile_linho", cor="#EEE6D8", opacidade=0.55):
    """Sheer linen voile: woven texture, light passing through and partly see-through (transparent mix)."""
    m = M.abajur_linho(nome, cor, 0.6)
    nt = m.node_tree
    if any(n.type == "BSDF_TRANSPARENT" for n in nt.nodes):
        return m
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    prev = out.inputs["Surface"].links[0].from_socket
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = opacidade
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(prev, mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def _importar(ativo, nome):
    """Import a CC0 glTF from the local library under one empty root at its bottom centre (native size)."""
    p = os.path.join(M.ATIVOS, ativo)
    f = next((x for x in os.listdir(p) if x.endswith(".gltf")), None)
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(p, f))
    novos = [o for o in bpy.data.objects if o not in antes]
    raiz = bpy.data.objects.new(nome, None)
    bpy.context.scene.collection.objects.link(raiz)
    for o in novos:
        if o.parent is None:
            o.parent = raiz
    return raiz, [o for o in novos if o.type == "MESH"]


def _tingir(objetos, cor, forca=1.0):
    """Recolour a scan keeping its texture variation: multiply the base colour by a tint (lesson: re-tinted CC0)."""
    for o in objetos:
        for slot in o.material_slots:
            m = slot.material
            if not m or not m.use_nodes or m.get("tingido"):
                continue
            nt = m.node_tree
            b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if b is None:
                continue
            ent = b.inputs["Base Color"]
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
            mix.inputs["Factor"].default_value = forca
            mix.inputs["B"].default_value = M._hex(cor)
            if ent.links:
                nt.links.new(ent.links[0].from_socket, mix.inputs["A"])
            else:
                mix.inputs["A"].default_value = ent.default_value
            nt.links.new(mix.outputs["Result"], ent)
            m["tingido"] = True


def livro(nome, largura=0.30, prof=0.24, espessura=0.035, capa="tela_creme", mats=None):
    """A cloth-bound art book: hard covers 3 mm proud of the page block, rounded spine side. Lying flat."""
    mats = mats or mats_deco()
    partes = []
    capa_o = G.prisma_arredondado(nome + "_capa", largura, prof, espessura, 0.004, 0.0015)
    M.aplicar(capa_o, mats[capa]); partes.append(capa_o)
    pag = G.prisma_arredondado(nome + "_paginas", largura - 0.012, prof - 0.006, espessura - 0.006, 0.002, 0.001)
    pag.location = (0.004, -0.004, espessura / 2)
    M.aplicar(pag, mats["papel"]); partes.append(pag)
    return G.juntar(nome, partes)


def vela_copo(nome="CQ_vela_copo", d=0.075, h=0.085, mats=None, acesa=True):
    """Candle in an amber glass cup Ø 0,075 × 0,085, ivory wax, lit by default (small flame + 1 W light)."""
    mats = mats or mats_deco()
    partes = []
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=d / 2, depth=h, location=(0, 0, h / 2), end_fill_type="NGON")
    copo = bpy.context.active_object
    copo.name = nome + "_copo"
    s = copo.modifiers.new("vidro", "SOLIDIFY"); s.thickness = 0.003; s.offset = -1
    bpy.ops.object.shade_smooth()
    M.aplicar(copo, mats["vidro_ambar"]); partes.append(copo)
    cera = G.prisma_arredondado(nome + "_cera", d - 0.008, d - 0.008, h * 0.7, d / 2 - 0.004, 0.002)
    cera.location.z += 0.004
    M.aplicar(cera, mats["cera"]); partes.append(cera)
    if acesa:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.004, location=(0, 0, h * 0.7 + 0.016))
        ch = bpy.context.active_object
        ch.name = nome + "_chama"
        ch.scale = (1, 1, 2.6)
        M.aplicar(ch, mats["chama"]); partes.append(ch)
        partes.append(P._luz(nome + "_luz", "POINT", 1.2, (0, 0, h * 0.7 + 0.02), 0.004))
    return G.juntar(nome, partes)


def livros_com_vela(nome="CQ_livros_vela", mats=None):
    """Coffee-table group (T3): two cloth art books 0,30 × 0,24 (cream on rust), stacked slightly off, amber candle on top."""
    mats = mats or mats_deco()
    a = livro(nome + "_l1", capa="tela_ferrugem", espessura=0.038, mats=mats)
    b = livro(nome + "_l2", capa="tela_creme", espessura=0.03, mats=mats)
    b.location = (0.012, -0.008, 0.038)
    b.rotation_euler.z = math.radians(-6)
    v = vela_copo(nome + "_vela", mats=mats)
    v.location = (0.05, 0.02, 0.068)
    return G.juntar(nome, [a, b, v])


def taca_madeira(nome="CQ_taca_madeira"):
    """Turned wooden bowl Ø 0,31 × 0,09 (Poly Haven wooden_bowl_01, CC0, native size)."""
    raiz, _ = _importar("wooden_bowl_01", nome)
    return raiz


def grupo_aparador(nome="CQ_grupo_aparador"):
    """Sideboard group (T3 p_s_taca): the turned walnut bowl and two matt ceramic vases of different heights — sand
    0,31 (ceramic_vase_02) and terracotta 0,34 (ceramic_vase_04), re-tinted — with space left before the lamp."""
    t = taca_madeira(nome + "_taca")
    v1, m1 = _importar("ceramic_vase_02", nome + "_jarra_areia")
    _tingir(m1, "#D9C6A6", 1.0)
    v1.location = (0.30, 0.04, 0)
    v2, m2 = _importar("ceramic_vase_04", nome + "_jarra_terracota")
    _tingir(m2, "#B8704C", 1.0)
    v2.location = (0.47, -0.03, 0)
    return G.juntar(nome, [t, v1, v2])


def tela_abstrata(nome="CQ_tela_horizonte", largura=1.20, altura=0.80, espessura=0.04, mats=None):
    """Our abstract canvas (T3 p_s_quadro): wide horizontal bands like a horizon in sand, ochre, rust and a walnut line,
    mineral pigment with sand (relief), 1,20 × 0,80 on a 4 cm stretcher, painted sides, no frame. Origin: bottom centre
    against the wall (+y)."""
    mats = mats or mats_deco()
    m, bsdf = M._novo("CQ_tela_horizonte_pintura")
    if bsdf is not None:
        nt = m.node_tree
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
        noi = nt.nodes.new("ShaderNodeTexNoise"); noi.inputs["Scale"].default_value = 6.0
        noi.inputs["Detail"].default_value = 8.0
        nt.links.new(tc.outputs["Object"], noi.inputs["Vector"])
        add = nt.nodes.new("ShaderNodeMath"); add.operation = "MULTIPLY_ADD"
        add.inputs[1].default_value = 0.06
        nt.links.new(noi.outputs["Fac"], add.inputs[0])
        nt.links.new(sep.outputs["Z"], add.inputs[2])
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        cr = ramp.color_ramp
        cr.interpolation = "EASE"
        estacoes = [(0.00, "#B9A285"), (0.30, "#D8C7A9"), (0.46, "#C79A5E"), (0.52, "#6E4A33"), (0.56, "#A85A36"),
                    (0.74, "#E3D5BE"), (1.00, "#CDB99C")]
        cr.elements[0].position, cr.elements[0].color = estacoes[0][0], M._hex(estacoes[0][1])
        cr.elements[1].position, cr.elements[1].color = estacoes[-1][0], M._hex(estacoes[-1][1])
        for pos, cor in estacoes[1:-1]:
            e = cr.elements.new(pos); e.color = M._hex(cor)
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -altura / 2, altura / 2
        nt.links.new(add.outputs["Value"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        grao = nt.nodes.new("ShaderNodeTexNoise"); grao.inputs["Scale"].default_value = 900.0
        grao.inputs["Detail"].default_value = 4.0
        nt.links.new(tc.outputs["Object"], grao.inputs["Vector"])
        bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.35
        bump.inputs["Distance"].default_value = 0.001
        nt.links.new(grao.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        bsdf.inputs["Roughness"].default_value = 0.9
    t = G.prisma_arredondado(nome, largura, espessura, altura, 0.003, 0.002)
    M.aplicar(t, m)
    raiz = G.juntar(nome + "_raiz", [t])
    return raiz


def centro_mesa(nome="CQ_centro_mesa", mats=None):
    """Dining centrepiece (T3 p_s_mesa): a long walnut tray 0,60 × 0,20, three aged-brass candlesticks 0,15 / 0,22 /
    0,28 with ivory candles, and a dry olive branch lying beside them."""
    mats = mats or mats_deco()
    partes = []
    tab = G.prisma_arredondado(nome + "_tabuleiro", 0.60, 0.20, 0.018, 0.03, 0.004)
    M.aplicar(tab, mats["nogueira_macica"]); partes.append(tab)
    for k, (x, h) in enumerate(((-0.14, 0.15), (0.0, 0.22), (0.13, 0.28))):
        haste_h = h - 0.10
        base = G.prisma_arredondado(f"{nome}_base{k}", 0.075, 0.075, 0.012, 0.0375, 0.003)
        base.location = (x, 0.0, 0.018 + 0.006)
        M.aplicar(base, mats["latao_velho"]); partes.append(base)
        hs = G.tubo(f"{nome}_haste{k}", [Vector((x, 0, 0.03)), Vector((x, 0, 0.018 + haste_h))], 0.008, res=6)
        M.aplicar(hs, mats["latao_velho"]); partes.append(hs)
        copo = G.prisma_arredondado(f"{nome}_copo{k}", 0.03, 0.03, 0.02, 0.015, 0.002)
        copo.location = (x, 0, 0.018 + haste_h + 0.01)
        M.aplicar(copo, mats["latao_velho"]); partes.append(copo)
        vela = G.prisma_arredondado(f"{nome}_vela{k}", 0.022, 0.022, 0.10, 0.011, 0.002)
        vela.location = (x, 0, 0.018 + haste_h + 0.012 + 0.05)
        M.aplicar(vela, mats["cera"]); partes.append(vela)
    # the dry olive branch: a gently bent twig with narrow leaves in pairs
    pts = [Vector((-0.30 + 0.6 * i / 12, -0.15 + 0.03 * math.sin(i / 2.2), 0.008 + 0.006 * math.sin(i / 3)))
           for i in range(13)]
    ramo = G.tubo(nome + "_ramo", pts, 0.0028, res=4)
    M.aplicar(ramo, mats["ramo"]); partes.append(ramo)
    for i in range(1, 12):
        for lado in (-1, 1):
            p = pts[i]
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.03, segments=12, ring_count=6,
                                                 location=(p.x + 0.012 * lado, p.y + 0.022 * lado, p.z + 0.003))
            f = bpy.context.active_object
            f.name = f"{nome}_folha{i}{lado}"
            f.scale = (0.18, 1.0, 0.05)
            f.rotation_euler.z = math.radians(35 * lado + (i * 13 % 20) - 10)
            M.aplicar(f, mats["folha_seca"]); partes.append(f)
    return G.juntar(nome, partes)


def candeeiro_mesa(nome="CQ_candeeiro_mesa", altura=0.55, mats=None, abajur_d=0.36, abajur_h=0.22, base_r=0.11,
                   ceramica="ceramica_creme",
                   potencia=14):
    """Table lamp: a cream matt ceramic gourd base, brass stem, linen drum shade (2700 K). Living room (T3 p_s_cand_mesa):
    the defaults, 0,55 high, shade Ø 0,36. Master bedroom (p_q1_cand, low, 0,25 x 0,35): altura=0.35, abajur_d=0.25,
    abajur_h=0.15, base_r=0.065, potencia=9."""
    mats = mats or mats_deco()
    partes = []
    bpy.ops.mesh.primitive_uv_sphere_add(radius=base_r, segments=48, ring_count=24, location=(0, 0, base_r * 1.1 - 0.001))
    b = bpy.context.active_object
    b.name = nome + "_base"
    b.scale = (1.0, 1.0, 1.1)
    bpy.ops.object.shade_smooth()
    M.aplicar(b, mats[ceramica]); partes.append(b)
    hs = G.tubo(nome + "_haste", [Vector((0, 0, base_r * 2.2 - 0.002)), Vector((0, 0, altura - abajur_h + 0.04))], 0.006,
                res=6)
    M.aplicar(hs, mats["latao"]); partes.append(hs)
    h_ab = abajur_h
    bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=abajur_d / 2, radius2=abajur_d / 2 * 0.9167, depth=h_ab,
                                    end_fill_type="NOTHING", location=(0, 0, altura - h_ab / 2))
    ab = bpy.context.active_object
    ab.name = nome + "_abajur"
    s = ab.modifiers.new("espessura", "SOLIDIFY"); s.thickness = 0.0025
    bpy.ops.object.shade_smooth()
    M.aplicar(ab, mats["abajur"]); partes.append(ab)
    partes.append(P._luz(nome + "_lampada", "POINT", potencia, (0, 0, altura - h_ab * 0.55), 0.02))
    return G.juntar(nome, partes)


def cortinado_onda(nome="CQ_cortinado", largura=2.00, altura=2.48, passo=0.13, amplitude=0.035, mats=None):
    """Linen voile wave curtain (T3 p_s_cortinado 2,00 × 2,48): a soft S-wave of ≈ 10 cm pitch hanging from a ceiling
    track, light passing through the cloth, a weighted hem 1 cm above the floor. Origin: bottom centre at the window
    wall (+y); the wave runs along x."""
    mats = mats or mats_deco()
    nx, nz = int(largura / 0.01), 40
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=nx, y_subdivisions=nz, size=1, location=(0, 0, 0))
    c = bpy.context.active_object
    c.name = nome
    for v in c.data.vertices:
        x, zf = v.co.x * largura, v.co.y + 0.5
        onda = amplitude * math.sin(2 * math.pi * x / passo)
        abre = 1.0 + 0.25 * (1 - zf)                      # the folds open slightly towards the hem
        v.co = Vector((x, onda * abre, 0.01 + zf * (altura - 0.01)))
    s = c.modifiers.new("espessura", "SOLIDIFY"); s.thickness = 0.0015
    sub = c.modifiers.new("suave", "SUBSURF"); sub.levels = sub.render_levels = 1
    bpy.ops.object.shade_smooth()
    M.aplicar(c, mats["voile"])
    return G.juntar(nome + "_raiz", [c])


def manta_dobrada(nome="CQ_manta", largura=0.43, interior=0.25, exterior=0.55, mats=None, meio_braco=0.11, raio=0.075,
                  franja=0.035):
    """Sand wool-and-linen throw (T3: 1,30 × 1,70 folded → a strip ≈ 0,43 wide × 0,80 long, short fringe) draped ACROSS
    a sofa arm and resting on it: its underside follows the arm — a flat run over the top, rounding over both edges with
    the arm's radius (`raio`), then down its faces (`meio_braco` = half the arm width) — a short end (0,25) ending on the
    seat cushion, a long end (0,55) down the outside, soft folds only outwards, a short fringe at both ends (the inner
    one lying on the seat). User 2026-12-02: «tem de estar pousada, essa é a física».
    Origin: the arm-top centre (the top of the upholstery); the inner (seat) side is +x; width along y."""
    import random
    mats = mats or mats_deco()
    if "manta" not in mats:
        mats["manta"] = M.textura("CQ_manta_la_linho", "rough_linen", 0.45, tinta="#B89C78", rug_add=0.25,
                                  normal=1.2, sheen=0.6, variacao=0.2, desgaste=0.25)
    comp = interior + exterior
    topo = max(0.0, meio_braco - raio)                    # half of the flat run on the arm top
    q = raio * math.pi / 2
    esp = 0.009
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=110, y_subdivisions=30, size=1)
    m = bpy.context.active_object
    m.name = nome

    def ponto(tt):
        sg = 1.0 if tt >= 0 else -1.0
        d = abs(tt) - topo
        if d <= 0:
            return tt, 0.0, sg, 0.0
        if d <= q:
            return sg * (topo + raio * math.sin(d / raio)), -raio * (1 - math.cos(d / raio)), sg, 0.0
        return sg * (topo + raio), -raio - (d - q), sg, d - q

    for v in m.data.vertices:
        tt = (v.co.x + 0.5) * comp - exterior             # −exterior … +interior along the strip
        s = v.co.y * largura
        X, Z, sg, pend = ponto(tt)
        dobra = 0.010 * (0.5 + 0.5 * math.sin(s * 38 + tt * 7)) * min(1.0, pend / 0.3)
        v.co = Vector((X + sg * dobra if pend > 0 else X, s, Z))
    sol = m.modifiers.new("espessura", "SOLIDIFY"); sol.thickness = esp; sol.offset = 1   # thickness outwards
    sub = m.modifiers.new("suave", "SUBSURF"); sub.levels = sub.render_levels = 1
    bpy.ops.object.shade_smooth()
    M.aplicar(m, mats["manta"])
    partes = [m]
    if franja:
        rnd = random.Random(17)
        bm = bmesh.new()
        for ponta, direcao in ((-exterior, Vector((0, 0, -1))), (interior, Vector((1.0, 0, -0.12)).normalized())):
            X, Z, sg, _ = ponto(ponta)
            X += sg * esp / 2
            n = int(largura / 0.007)
            for k in range(n):
                y = -largura / 2 + (k + 0.5) * largura / n
                L = franja * rnd.uniform(0.8, 1.15)
                dv = (direcao + Vector((rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12), 0))).normalized()
                a = Vector((X, y, Z))
                b = a + dv * L
                lado = Vector((0, 0.0012, 0))
                fr = bm.faces.new([bm.verts.new(a - lado), bm.verts.new(a + lado), bm.verts.new(b + lado * 0.6),
                                   bm.verts.new(b - lado * 0.6)])
                fr.smooth = True
        me = bpy.data.meshes.new(nome + "_franja")
        bm.to_mesh(me)
        bm.free()
        fo = bpy.data.objects.new(nome + "_franja", me)
        bpy.context.scene.collection.objects.link(fo)
        sf = fo.modifiers.new("espessura", "SOLIDIFY"); sf.thickness = 0.002; sf.offset = 0
        M.aplicar(fo, mats["manta"])
        partes.append(fo)
    return G.juntar(nome + "_raiz", partes)



def _mats_cozinha(mats):
    if "gres_branco" not in mats:
        mats.update({
            "gres_branco": M.textura("CQ_gres_branco", "beige_wall_001", 0.4, tinta="#EEE8DE", rug_mult=0.6, rug_add=0.3,
                                     normal=0.4),
            "gres_areia": M.textura("CQ_gres_areia", "beige_wall_001", 0.4, tinta="#D4C3A8", rug_mult=0.6, rug_add=0.3,
                                    normal=0.5),
            "barro": M.textura("CQ_barro", "beige_wall_001", 0.4, tinta="#B5653F", rug_mult=0.7, rug_add=0.3, normal=0.8),
            "madeira_clara": M.textura("CQ_madeira_colher", "oak_veneer_01", 0.6, rug_add=0.2, normal=0.4),
            "limao": M.simples("CQ_limao", "#E3C33A", rug=0.45),
            "laranja": M.simples("CQ_laranja", "#E2852A", rug=0.45),
            "erva": M.simples("CQ_erva_folha", "#5A6E3A", rug=0.6),
            "alecrim": M.simples("CQ_alecrim", "#58644A", rug=0.7),
            "terra": M.simples("CQ_terra_vaso", "#3B2C22", rug=0.95),
        })
    return mats


def _contorno_vivo(nome, sx, sy, sz, semente=3):
    """A board with one live (wavy) long edge: the +y edge undulates by about 6 mm."""
    pts = []
    n = 40
    for i in range(n + 1):
        pts.append((-sx / 2 + sx * i / n, -sy / 2))
    for i in range(n + 1):
        x = sx / 2 - sx * i / n
        pts.append((x, sy / 2 + 0.006 * math.sin(x * 23 + semente) + 0.003 * math.sin(x * 61)))
    cu = bpy.data.curves.new(nome, "CURVE")
    cu.dimensions, cu.fill_mode = "2D", "BOTH"
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, (x, y) in zip(sp.points, pts):
        p.co = (x, y, 0, 1)
    sp.use_cyclic_u = True
    cu.extrude, cu.bevel_depth, cu.bevel_resolution = sz / 2 - 0.002, 0.002, 2
    ob = bpy.data.objects.new(nome, cu)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def tabua_cortar(nome="CQ_tabua", mats=None):
    """Walnut chopping board with a live edge 0,45 x 0,25 x 0,02, leaning against the wall (about 78 degrees)."""
    mats = mats or mats_deco()
    t = _contorno_vivo(nome, 0.45, 0.25, 0.02)
    M.aplicar(t, mats["nogueira_macica"])
    t.rotation_euler.x = math.radians(78)
    t.location = (0, 0.0, 0.125)
    return G.juntar(nome + "_raiz", [t])


def jarra_colheres(nome="CQ_jarra_colheres", mats=None):
    """Matt white stoneware jar 0,11 x 0,16 with four wooden spoons, beside the hob."""
    mats = _mats_cozinha(mats or mats_deco())
    partes = []
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.055, depth=0.16, location=(0, 0, 0.08))
    j = bpy.context.active_object
    j.name = nome + "_jarra"
    s = j.modifiers.new("parede", "SOLIDIFY"); s.thickness = 0.006
    b = j.modifiers.new("bisel", "BEVEL"); b.width = 0.004; b.segments = 3
    bpy.ops.object.shade_smooth()
    M.aplicar(j, mats["gres_branco"]); partes.append(j)
    for k in range(4):
        a = math.radians(k * 90 + 20)
        base = Vector((0.018 * math.cos(a), 0.018 * math.sin(a), 0.03))
        topo = Vector((0.07 * math.cos(a), 0.07 * math.sin(a), 0.33 + 0.02 * (k % 2)))
        cabo = G.tubo(f"{nome}_cabo{k}", [base, topo], 0.006, res=4)
        M.aplicar(cabo, mats["madeira_clara"]); partes.append(cabo)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.03, segments=16, ring_count=8, location=topo)
        c = bpy.context.active_object
        c.name = f"{nome}_concha{k}"
        # the head continues the handle (it read as a flat disc on a stick): long axis along the handle, flat face out
        from mathutils import Matrix
        d = (topo - base).normalized()
        fora = Vector((math.cos(a), math.sin(a), 0.0))
        fora = (fora - d * fora.dot(d)).normalized()
        c.location = topo + d * 0.026
        c.scale = (0.85, 1.25, 0.28)
        c.rotation_euler = Matrix((d.cross(fora), d, fora)).transposed().to_euler()
        M.aplicar(c, mats["madeira_clara"]); partes.append(c)
    return G.juntar(nome, partes)


def fruteira(nome="CQ_fruteira", mats=None, semente=5):
    """Wide sand stoneware bowl 0,30 x 0,09 with three lemons and three oranges, on the pass-through."""
    import random
    mats = _mats_cozinha(mats or mats_deco())
    rnd = random.Random(semente)
    partes = []
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.15, segments=64, ring_count=32, location=(0, 0, 0.0))
    t = bpy.context.active_object
    t.name = nome + "_taca"
    import bmesh
    bm = bmesh.new(); bm.from_mesh(t.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > -0.15 + 0.09], context="VERTS")
    bm.to_mesh(t.data); bm.free()      # the lower cap only: a shallow open bowl 0,30 x 0,09
    t.location.z = 0.15
    s = t.modifiers.new("parede", "SOLIDIFY"); s.thickness = 0.007
    bpy.ops.object.shade_smooth()
    M.aplicar(t, mats["gres_areia"]); partes.append(t)
    for k in range(6):
        ang, rr = k * 1.05 + rnd.uniform(-0.2, 0.2), (0.06 if k < 5 else 0.0)
        lim = k % 2 == 0
        r = 0.032 if lim else 0.038
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=32, ring_count=16,
                                             location=(rr * math.cos(ang), rr * math.sin(ang),
                                                       0.012 + r + (0.035 if k == 5 else 0)))
        f = bpy.context.active_object
        f.name = f"{nome}_fruta{k}"
        if lim:
            f.scale = (1.0, 1.0, 1.25)
            f.rotation_euler = (math.radians(rnd.uniform(60, 100)), 0, ang)
        bpy.ops.object.shade_smooth()
        M.aplicar(f, mats["limao" if lim else "laranja"]); partes.append(f)
    return G.juntar(nome, partes)


def vasos_ervas(nome="CQ_ervas", mats=None, tipos=("manjericao", "alecrim")):
    """Terracotta pots Ø 0,13 x 0,12 with herbs, 0,16 apart along x: two by default (basil, rosemary) — user 2026-12-02:
    «prefiro só ter um ou dois e posiciona-os melhor»; keep them well inside the worktop (one hung over the edge)."""
    import random
    mats = _mats_cozinha(mats or mats_deco())
    rnd = random.Random(11)
    partes = []
    for k, (x, tipo) in enumerate([((i - (len(tipos) - 1) / 2) * 0.16, t) for i, t in enumerate(tipos)]):
        bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=0.05, radius2=0.065, depth=0.12, location=(x, 0, 0.06),
                                        end_fill_type="NOTHING")
        v = bpy.context.active_object
        bpy.ops.mesh.primitive_circle_add(vertices=40, radius=0.05, fill_type="NGON", location=(x, 0, 0.0))
        fundo = bpy.context.active_object
        fundo.name = f"{nome}_fundo{k}"
        M.aplicar(fundo, mats["barro"]); partes.append(fundo)
        bpy.ops.mesh.primitive_circle_add(vertices=40, radius=0.059, fill_type="NGON", location=(x, 0, 0.105))
        terra = bpy.context.active_object
        terra.name = f"{nome}_terra{k}"
        M.aplicar(terra, mats["terra"]); partes.append(terra)
        v.name = f"{nome}_vaso{k}"
        s = v.modifiers.new("parede", "SOLIDIFY"); s.thickness = 0.008
        bpy.ops.object.shade_smooth()
        M.aplicar(v, mats["barro"]); partes.append(v)
        for j in range(70 if tipo == "manjericao" else 110):
            a, rr = rnd.uniform(0, 6.283), rnd.uniform(0, 0.045)
            z = 0.11 + rnd.uniform(0.01, 0.13 if tipo == "manjericao" else 0.19) * (1 - rr / 0.07)
            bpy.ops.mesh.primitive_uv_sphere_add(radius=(0.02 if tipo == "manjericao" else 0.012), segments=10,
                                                 ring_count=6, location=(x + rr * math.cos(a), rr * math.sin(a), z))
            f = bpy.context.active_object
            f.name = f"{nome}_folha{k}_{j}"
            f.scale = (0.9, 0.55, 0.12) if tipo == "manjericao" else (0.12, 0.12, 1.6)
            f.rotation_euler = (rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), a)
            M.aplicar(f, mats["erva" if tipo == "manjericao" else "alecrim"]); partes.append(f)
    return G.juntar(nome, partes)


# --- T3 master bedroom (q1) -----------------------------------------------------------------------------------------

def _cai(d, r):
    """Cloth leaving a flat top over a rounded edge of radius r: after a run d it is h out and dz down."""
    q = r * math.pi / 2
    if d <= q:
        return r * math.sin(d / r), r * (1 - math.cos(d / r))
    return r, r + (d - q)


def _amarrotado(X, Y, semente):
    """Washed-linen crumple height (m) at a point of the bed — one field for every layer, so a throw lying on the duvet
    follows its hollows instead of cutting through them."""
    from mathutils import noise
    p = Vector((X * 3.0 + semente * 3.1, Y * 3.0 + semente * 1.7, semente * 0.9))
    ondas = 0.016 * (noise.noise(p * 0.45) + 0.55)           # broad soft swells (≈ 0,7 m), mostly upwards
    meio = 0.009 * noise.noise(p * 1.6)
    vincos = 0.008 * (1.0 - abs(noise.noise(p * 1.2 + Vector((5.0, 0.0, 0.0))))) ** 5     # soft crease ridges
    fino = 0.0035 * noise.noise(p * 6.0) + 0.0008 * noise.noise(p * 20.0)
    return ondas + meio + vincos + fino


def _prega(t, semente, fase):
    """0…1 profile of the loose vertical folds of a fall, along its edge coordinate t."""
    from mathutils import noise
    return 0.5 + 0.5 * math.sin(t * 16 + 2.5 * noise.noise(Vector((t * 3.0, semente * 1.3, fase))))


def _pano(nome, ax_e, ax_d, ay0, ay1, topo, r, cai_e, cai_d, cai_pe, esp, mat, semente=7, res=0.014, pregas=0.02):
    """A cloth lying on a bed: flat on x ∈ [−ax_e, ax_d], y ∈ [ay0, ay1] with its upper surface at `topo`, rounding over
    the left / right sides and the foot (−y) with radius r and falling cai_e / cai_d / cai_pe below `topo` (0: no fall).
    Each corner falls as a cone with one cascade fold (the extra cloth a real duvet gathers there), its tip a little
    lower. Thickness `esp` goes inwards; washed-linen crumple on top; loose vertical folds in the falls."""
    q = r * math.pi / 2

    def run(c):
        return (q + max(0.0, c - r)) if c > 0 else 0.0

    le, ld, lp = run(cai_e), run(cai_d), run(cai_pe)
    W, U = ax_e + le + ax_d + ld, (ay1 - ay0) + lp
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=max(8, int(W / res)), y_subdivisions=max(4, int(U / res)), size=1)
    ob = bpy.context.active_object
    ob.name = nome
    for v in ob.data.vertices:
        s = -(ax_e + le) + (v.co.x + 0.5) * W
        u = ay0 - lp + (v.co.y + 0.5) * U
        cx, cy = max(-ax_e, min(ax_d, s)), max(ay0, u)
        dx, dy = s - cx, u - cy
        d = math.hypot(dx, dy)
        if d < 1e-9:
            X, Y, dz = s, u, 0.0
        else:
            h, dz = _cai(d, r)
            X, Y = cx + dx / d * h, cy + dy / d * h
            pend = min(1.0, max(0.0, dz - r) / 0.18)
            if abs(dx) > 1e-9 and dy < -1e-9:          # corner: one cascade fold out along the diagonal
                ex = 0.045 * pend * math.sin(2 * math.atan2(-dy, abs(dx)))
                X += math.copysign(ex * 0.7, dx)
                Y -= ex * 0.7
            elif abs(dx) > 1e-9:                       # side fall
                X += math.copysign(pregas * pend * _prega(Y, semente, 0.5), dx)
            else:                                      # foot fall
                Y -= pregas * pend * _prega(X, semente, 1.5)
        v.co = Vector((X, Y, topo - dz + _amarrotado(X, Y, semente) * (1.0 - 0.6 * min(1.0, dz / r))))
    sol = ob.modifiers.new("espessura", "SOLIDIFY"); sol.thickness = esp; sol.offset = -1
    sub = ob.modifiers.new("suave", "SUBSURF"); sub.levels = sub.render_levels = 1
    bpy.ops.object.shade_smooth()
    M.aplicar(ob, mat)
    return ob


def _lados(parede, folga, cai, folga_parede=0.025, cai_parede=0.16):
    """(stand-off, fall) for the left and right sides: against a wall the cloth only turns down and is tucked."""
    fe, ce = (folga_parede, cai_parede) if parede == "esq" else (folga, cai)
    fd, cd = (folga_parede, cai_parede) if parede == "dir" else (folga, cai)
    return fe, ce, fd, cd


def edredao(nome="CQ_edredao", colchao=(1.60, 1.90), topo=0.585, folga=0.08, cai=0.38, cai_pe=0.34, parede=None,
            mat="lencol",
            dobra=0.50, aba=0.30, mats=None, semente=7):
    """Washed-linen duvet in warm white (T3 q1) over a 1,60 x 1,90 mattress: natural crumple on the bed, rounding over
    the sides and the foot and falling ≈ 0,38 (≈ 0,34 at the foot) with loose folds, the corners to a soft point, 5 cm
    thick; its head end folded back `dobra` (0,50) from the head of the mattress — a 0,30 flap lying towards the foot, a soft roll at the fold — so the
    pillows stand on the sheet. `folga`: how far the falls stand off the mattress (clears the upholstered base, 3 cm
    wider each side). `parede` "esq"/"dir": that side is against a wall — there it only turns down, tucked.
    Origin: bed floor centre; head at +y."""
    mats = mats or mats_deco()
    hw, hl = colchao[0] / 2, colchao[1] / 2
    r, esp = 0.09, 0.05
    fe, ce, fd, cd = _lados(parede, folga, cai)
    axe, axd = hw + fe - r, hw + fd - r
    ay0, yd = -(hl + folga) + r, hl - dobra
    corpo = _pano(nome, axe, axd, ay0, yd, topo, r, ce, cd, cai_pe, esp, mats[mat], semente)
    # the folded-back part is the same cloth turned over: on top, concentric, falling a little shorter
    ce2, cd2 = max(0.0, ce - 0.06), max(0.0, cd - 0.06)
    capa = _pano(nome + "_aba", axe, axd, yd - aba, yd, topo + esp, r + esp, ce2, cd2, 0.0, esp, mats[mat],
                 semente, res=0.012)
    # the fold itself: a soft roll on the fold line, across the top and down both falls
    q = r * math.pi / 2
    le, ld = q + max(0.0, ce2 - r), q + max(0.0, cd2 - r)
    pts = []
    for i in range(161):
        s = -(axe + le) + (axe + le + axd + ld) * i / 160
        cx = max(-axe, min(axd, s))
        dx = s - cx
        if abs(dx) < 1e-9:
            X, dz = s, 0.0
        else:
            h, dz = _cai(abs(dx), r)
            pend = min(1.0, max(0.0, dz - r) / 0.18)
            X = cx + math.copysign(h + 0.02 * pend * _prega(yd, semente, 0.5), dx)
        pts.append(Vector((X, yd, topo - dz + _amarrotado(X, yd, semente) * (1.0 - 0.6 * min(1.0, dz / r)))))
    rolo = G.tubo(nome + "_dobra", pts, esp + 0.002, res=6)
    M.aplicar(rolo, mats[mat])
    return G.juntar(nome + "_raiz", [corpo, capa, rolo])


def manta_pes(nome="CQ_manta_pes", colchao=(1.60, 1.90), topo_edredao=0.585, folga=0.08, faixa=0.60, cai=0.27,
              parede=None, mats=None, semente=7):
    """Rust linen throw folded across the foot of the bed (T3 q1: a 0,60 band seen from above, ≈ 2,1 m long): it lies
    on the duvet following its crumple (same field, same `semente` as edredao), rounds over the foot and the free
    side(s) and falls ≈ 0,27, folded in layers (2 cm). Origin: bed floor centre; head at +y."""
    mats = mats or mats_deco()
    hw, hl = colchao[0] / 2, colchao[1] / 2
    r_ed, esp_ed = 0.09, 0.05
    esp, vao = 0.02, 0.004
    r = r_ed + esp + vao
    fe, ce, fd, cd = _lados(parede, folga, cai, cai_parede=0.12)
    axe, axd = hw + fe - r_ed, hw + fd - r_ed
    ay0 = -(hl + folga) + r_ed
    m = _pano(nome, axe, axd, ay0, ay0 + faixa - r, topo_edredao + esp + vao, r, ce, cd, cai, esp,
              mats["linho_ferrugem"], semente)
    return G.juntar(nome + "_raiz", [m])


def almofadas_cama(nome="CQ_almofadas_cama", colchao=(1.60, 1.90), topo=0.515, cabeceira_y=None, mats=None):
    """Bed pillows (T3 q1) placed by contact, as on the sofa: two warm-white linen sleeping pillows 0,70 x 0,50 standing
    against the headboard, a rust linen 0,50 x 0,50 and a cream bouclé lumbar 0,60 x 0,30 leaning on them.
    `topo`: the mattress top; `cabeceira_y`: the headboard's front face (default 3,5 cm behind the mattress head).
    Origin: bed floor centre; head at +y."""
    mats = mats or mats_deco()
    partes = []
    apoio = colchao[1] / 2 + 0.035 if cabeceira_y is None else cabeceira_y
    esp, aperto, afundar = 0.03, 0.012, 0.012

    def pousar(k, x, mk, lw, lh, apoio_y, incl_g, rz, cheio, plano=False, **forma):
        incl = math.radians(incl_g)
        t = esp + 2 * cheio
        c = P.almofada_solta(f"{nome}{k}", lw, mats[mk], semente=60 + k, espessura=esp, cheio=cheio, largura=lw,
                             altura=lh, **{"repuxo": 0.06, "raio": 0.02, **forma})
        recuo = (t / 2) * math.cos(incl) - aperto
        if plano:     # against a flat headboard the thin top edge touches first, not the belly
            recuo = max(recuo, (lh / 2) * math.sin(incl) + (esp / 2) * math.cos(incl))
        yc = apoio_y - recuo
        c.location = (x, yc, topo + (lh / 2) * math.cos(incl) - afundar)
        c.rotation_euler = (math.radians(90) - incl, 0, math.radians(rz))
        partes.append(c)
        return yc - (t / 2) * math.cos(incl)

    # sleeping pillows: full and soft, ears, a drooping top, creases, leaning well back (they read as boards upright)
    dormir = dict(plano=True, repuxo=0.065, raio=0.03, perfil=2.4, cair=0.03, vincos=5, vinco_prof=0.006,
                  vinco_base=0.006)
    f0 = pousar(0, -0.39, "lencol", 0.70, 0.50, apoio, 28, 2, 0.08, **dormir)
    f1 = pousar(1, 0.39, "lencol", 0.70, 0.50, apoio, 31, -3, 0.08, **dormir)
    pousar(2, -0.31, "linho_ferrugem", 0.50, 0.50, f0, 20, 5, 0.085)
    pousar(3, 0.29, "boucle_creme", 0.60, 0.30, f1, 18, -2, 0.07)
    return G.juntar(nome, partes)


def tela_tonal(nome="CQ_tela_tonal", largura=0.80, altura=0.60, espessura=0.04, mats=None):
    """Our tonal canvas (T3 q1): monochrome greige, plaster and pigment in soft relief, 0,80 x 0,60 on a 4 cm stretcher,
    no frame. Origin: bottom centre against the wall (+y)."""
    m, bsdf = M._novo("CQ_tela_tonal_gesso")
    if bsdf is not None:
        nt = m.node_tree
        tc = nt.nodes.new("ShaderNodeTexCoord")
        manchas = nt.nodes.new("ShaderNodeTexNoise"); manchas.inputs["Scale"].default_value = 2.2
        manchas.inputs["Detail"].default_value = 3.0
        nt.links.new(tc.outputs["Object"], manchas.inputs["Vector"])
        cor = nt.nodes.new("ShaderNodeMix"); cor.data_type = "RGBA"
        cor.inputs["A"].default_value = M._hex("#8C7058"); cor.inputs["B"].default_value = M._hex("#B89D80")
        nt.links.new(manchas.outputs["Fac"], cor.inputs["Factor"])
        nt.links.new(cor.outputs["Result"], bsdf.inputs["Base Color"])
        # trowelled plaster: broad soft ridges (stretched noise) plus a fine sandy grain
        esc = nt.nodes.new("ShaderNodeMapping"); esc.inputs["Scale"].default_value = (1.0, 1.0, 3.5)
        nt.links.new(tc.outputs["Object"], esc.inputs["Vector"])
        relevo = nt.nodes.new("ShaderNodeTexNoise"); relevo.inputs["Scale"].default_value = 4.0
        relevo.inputs["Detail"].default_value = 9.0; relevo.inputs["Roughness"].default_value = 0.62
        nt.links.new(esc.outputs["Vector"], relevo.inputs["Vector"])
        bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 1.0
        bump.inputs["Distance"].default_value = 0.014
        nt.links.new(relevo.outputs["Fac"], bump.inputs["Height"])
        grao = nt.nodes.new("ShaderNodeTexNoise"); grao.inputs["Scale"].default_value = 700.0
        nt.links.new(tc.outputs["Object"], grao.inputs["Vector"])
        bump2 = nt.nodes.new("ShaderNodeBump"); bump2.inputs["Strength"].default_value = 0.25
        bump2.inputs["Distance"].default_value = 0.001
        nt.links.new(grao.outputs["Fac"], bump2.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bump2.inputs["Normal"])
        nt.links.new(bump2.outputs["Normal"], bsdf.inputs["Normal"])
        bsdf.inputs["Roughness"].default_value = 0.93
    t = G.prisma_arredondado(nome, largura, espessura - 0.004, altura, 0.003, 0.002)
    t.location.y = 0.002
    M.aplicar(t, m)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=220, y_subdivisions=165, size=1)
    g = bpy.context.active_object
    g.name = nome + "_relevo"
    for v in g.data.vertices:                      # the painted face, towards −y
        v.co = Vector((v.co.x * (largura - 0.006), -espessura / 2 + 0.003, (v.co.y + 0.5) * (altura - 0.006) + 0.003))
    for nt_, esc, forca in (("CQ_tela_tonal_espatula", 0.16, 0.007), ("CQ_tela_tonal_grao", 0.03, 0.0015)):
        tx = bpy.data.textures.get(nt_) or bpy.data.textures.new(nt_, "CLOUDS")
        tx.noise_scale, tx.noise_depth = esc, 4
        dm = g.modifiers.new(nt_, "DISPLACE")
        dm.texture, dm.texture_coords, dm.strength, dm.mid_level = tx, "LOCAL", forca, 0.3
    bpy.ops.object.shade_smooth()
    M.aplicar(g, m)
    return G.juntar(nome + "_raiz", [t, g])


def copo_agua(nome="CQ_copo_agua", d=0.075, h=0.10, mats=None):
    """Fluted water glass Ø 0,075 x 0,10 (24 vertical flutes, thick base), two-thirds full of water."""
    mats = mats or mats_deco()
    if "vidro_claro" not in mats:
        mats["vidro_claro"] = M.vidro("CQ_vidro_claro", "#F2F3EE", 0.02)
        mats["agua"] = M.vidro("CQ_agua", "#EEF3F2", 0.0, ior=1.33)
    partes = []
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=d / 2, depth=h, location=(0, 0, h / 2),
                                        end_fill_type="NOTHING")
    c = bpy.context.active_object
    c.name = nome
    for v in c.data.vertices:                     # the flutes: 24 soft vertical grooves
        a = math.atan2(v.co.y, v.co.x)
        rr = d / 2 * (1 - 0.035 * (0.5 - 0.5 * math.cos(24 * a)))
        v.co.x, v.co.y = rr * math.cos(a), rr * math.sin(a)
    s = c.modifiers.new("vidro", "SOLIDIFY"); s.thickness = 0.0022; s.offset = -1
    bpy.ops.object.shade_smooth()
    M.aplicar(c, mats["vidro_claro"]); partes.append(c)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=d / 2 - 0.003, depth=0.008, location=(0, 0, 0.004))
    b = bpy.context.active_object
    b.name = nome + "_fundo"
    M.aplicar(b, mats["vidro_claro"]); partes.append(b)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=d / 2 - 0.004, depth=h * 0.6, location=(0, 0, 0.008 + h * 0.3))
    a = bpy.context.active_object
    a.name = nome + "_agua"
    M.aplicar(a, mats["agua"]); partes.append(a)
    return G.juntar(nome + "_raiz", partes)


def estore_rolo(nome="CQ_estore", largura=1.10, altura_janela=1.30, descido=0.45, mats=None):
    """Translucent natural-linen roller blind (T3 p_q1_estore) on the window head: a linen-wrapped roll Ø 0,045, the
    cloth let down `descido` of the window height with a slim linen-pocket bottom bar and a very slight sway.
    Origin: the roll's centre-line; the cloth hangs in −z with its face towards −y (turn it to face the room)."""
    mats = mats or mats_deco()
    if "estore" not in mats:
        mats["estore"] = M.abajur_linho("CQ_estore_linho", "#E2D8C8", 0.6)
    partes = []
    rr = 0.0225
    rolo = G.tubo(nome + "_rolo", [Vector((-largura / 2, 0, 0)), Vector((largura / 2, 0, 0))], rr, res=6)
    M.aplicar(rolo, mats["estore"]); partes.append(rolo)
    queda = altura_janela * descido
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=60, y_subdivisions=30, size=1)
    p = bpy.context.active_object
    p.name = nome + "_tela"
    for v in p.data.vertices:
        x, f = v.co.x * (largura - 0.02), v.co.y + 0.5          # f: 1 at the roll … 0 at the bottom bar
        v.co = Vector((x, -rr + 0.003 * math.sin(x * 9 + 1) * (1 - f), -(1 - f) * queda))
    s = p.modifiers.new("espessura", "SOLIDIFY"); s.thickness = 0.0008
    M.aplicar(p, mats["estore"]); partes.append(p)
    barra = G.prisma_arredondado(nome + "_barra", largura - 0.02, 0.012, 0.022, 0.003, 0.003)
    barra.location.y = -rr
    barra.location.z += -queda - 0.012
    M.aplicar(barra, mats["estore"]); partes.append(barra)
    return G.juntar(nome + "_raiz", partes)

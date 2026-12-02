"""Contemporâneo quente decoration (Senhora da Hora T3 decor list, `dados/estilos.json` t3.decoracao): books, candle,
bowls and vases (CC0 scans from the local Poly Haven library, re-tinted), the abstract canvas, the dining
centrepiece, the table lamp, curtains and the throw. Origin of every piece: its bottom centre; front −y.
Measurements in metres (user 2026-12-02: always state them)."""
import math
import os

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
    pag.location = (0.004, -0.004, 0.003)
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
        base.location = (x, 0.0, 0.018)
        M.aplicar(base, mats["latao_velho"]); partes.append(base)
        hs = G.tubo(f"{nome}_haste{k}", [Vector((x, 0, 0.03)), Vector((x, 0, 0.018 + haste_h))], 0.008, res=6)
        M.aplicar(hs, mats["latao_velho"]); partes.append(hs)
        copo = G.prisma_arredondado(f"{nome}_copo{k}", 0.03, 0.03, 0.02, 0.015, 0.002)
        copo.location = (x, 0, 0.018 + haste_h)
        M.aplicar(copo, mats["latao_velho"]); partes.append(copo)
        vela = G.prisma_arredondado(f"{nome}_vela{k}", 0.022, 0.022, 0.10, 0.011, 0.002)
        vela.location = (x, 0, 0.018 + haste_h + 0.012)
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


def candeeiro_mesa(nome="CQ_candeeiro_mesa", altura=0.55, mats=None):
    """Table lamp (T3 p_s_cand_mesa): a cream matt ceramic gourd base, brass stem, linen drum shade Ø 0,36 (2700 K)."""
    mats = mats or mats_deco()
    partes = []
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11, segments=48, ring_count=24, location=(0, 0, 0.12))
    b = bpy.context.active_object
    b.name = nome + "_base"
    b.scale = (1.0, 1.0, 1.1)
    bpy.ops.object.shade_smooth()
    M.aplicar(b, mats["ceramica_creme"]); partes.append(b)
    hs = G.tubo(nome + "_haste", [Vector((0, 0, 0.24)), Vector((0, 0, altura - 0.18))], 0.006, res=6)
    M.aplicar(hs, mats["latao"]); partes.append(hs)
    h_ab = 0.22
    bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=0.18, radius2=0.165, depth=h_ab, end_fill_type="NOTHING",
                                    location=(0, 0, altura - h_ab / 2))
    ab = bpy.context.active_object
    ab.name = nome + "_abajur"
    s = ab.modifiers.new("espessura", "SOLIDIFY"); s.thickness = 0.0025
    bpy.ops.object.shade_smooth()
    M.aplicar(ab, mats["abajur"]); partes.append(ab)
    partes.append(P._luz(nome + "_lampada", "POINT", 14, (0, 0, altura - h_ab * 0.55), 0.02))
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


def manta_dobrada(nome="CQ_manta", largura=0.43, interior=0.25, exterior=0.65, mats=None):
    """Sand wool-and-linen throw (T3: 1,30 × 1,70 folded → a strip ≈ 0,43 wide × 0,90 long, short fringe) draped ACROSS
    a sofa arm: a flat run over the arm top, then rounding down both sides — a short end (0,25) into the seat, a long end
    (0,65) towards the floor — with soft folds. Origin: the arm-top centre; the inner (seat) side is +x; width along y."""
    mats = mats or mats_deco()
    if "manta" not in mats:
        mats["manta"] = M.textura("CQ_manta_la_linho", "rough_linen", 0.45, tinta="#B89C78", rug_add=0.25,
                                  normal=1.2, sheen=0.6, variacao=0.2, desgaste=0.25)
    comp = interior + exterior
    topo, raio = 0.08, 0.06
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=90, y_subdivisions=30, size=1)
    m = bpy.context.active_object
    m.name = nome
    for v in m.data.vertices:
        tt = (v.co.x + 0.5) * comp - exterior               # −exterior … +interior along the strip
        s = v.co.y * largura
        sg = 1.0 if tt >= 0 else -1.0
        d = abs(tt) - topo
        if d <= 0:
            X, Z = tt, 0.0
        elif d <= raio * math.pi / 2:
            X, Z = sg * (topo + raio * math.sin(d / raio)), -raio * (1 - math.cos(d / raio))
        else:
            X, Z = sg * (topo + raio), -raio - (d - raio * math.pi / 2)
        pend = max(0.0, d) / 0.5                             # folds grow where the cloth hangs
        dobra = 0.010 * math.sin(s * 38 + tt * 7) * min(1.0, pend) + 0.004 * math.sin(s * 90)
        X += sg * abs(dobra) * 0.8
        v.co = Vector((X, s, Z + dobra * 0.3))
    sol = m.modifiers.new("espessura", "SOLIDIFY"); sol.thickness = 0.009; sol.offset = 1
    sub = m.modifiers.new("suave", "SUBSURF"); sub.levels = sub.render_levels = 1
    bpy.ops.object.shade_smooth()
    M.aplicar(m, mats["manta"])
    return G.juntar(nome + "_raiz", [m])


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
        c.scale = (0.85, 1.25, 0.28)
        c.rotation_euler.z = a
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


def vasos_ervas(nome="CQ_ervas", mats=None):
    """Three terracotta pots 0,13 x 0,12 with herbs (basil, rosemary, basil) under the kitchen window."""
    import random
    mats = _mats_cozinha(mats or mats_deco())
    rnd = random.Random(11)
    partes = []
    for k, (x, tipo) in enumerate(((-0.17, "manjericao"), (0.0, "alecrim"), (0.17, "manjericao"))):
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

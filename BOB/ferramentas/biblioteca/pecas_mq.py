"""Minimalista quente pieces — Senhora da Hora T2 (style sheet `conhecimento/design/estilos/minimalista.md`, a draft;
pieces and sizes from `Apartamentos Senhora da Hora/dados/mobiliario.json` t2, decoration from `estilos.json` t2).

One envelope colour (warm white, matt), one pale oak, raw linen, sand stone, black matt only as lines. Thin tops,
slim legs, recessed bases so the floor runs underneath, no handles (push latches, finger channels), very few objects.
Origin of every piece: floor centre, front −y (wall pieces: floor below them, on the wall plane, coming forward to −y),
as the CQ library. Object prefix MQ_. Pieces reused from the CQ library are called with these materials swapped in
(black for brass, pale oak for walnut, lacquer for veneer)."""
import math
import random

import bmesh
import bpy
from mathutils import Vector, noise

from . import geometria as G
from . import materiais as M
from . import pecas_cq as P
from . import decoracao_cq as D
from . import casa_banho_cq as W
from . import divisoes_cq as V


# --- materials -------------------------------------------------------------------------------------------------------

def _veio_vertical(m):
    """Turn a box-projected veneer so its grain runs up the fronts and sides (legs, uprights, tall panels): the
    red_oak_veneer photo's grain runs across the image, so the plain projection already lays it along x on fronts and
    tops and along y on the sides (boards lying flat); turning the projection 90° about y stands it up. (Until
    2026-12-04 this was the other way round, «_veio_horizontal», and fronts came out with vertical grain.)"""
    for n in m.node_tree.nodes:
        if n.type == "MAPPING":
            n.inputs["Rotation"].default_value = (0.0, math.pi / 2, 0.0)
    return m


def _opalino(nome, cor="#F4F0E8", brilho=1.2):
    """Opal (milk) glass: a smooth glossy skin over a white body that lets the bulb's light through (translucent),
    with a faint warm self-glow so the globe reads lit."""
    m, bsdf = M._novo(nome)
    if bsdf is None:
        return m
    nt = m.node_tree
    bsdf.inputs["Base Color"].default_value = M._hex(cor)
    bsdf.inputs["Roughness"].default_value = 0.3
    bsdf.inputs["Coat Weight"].default_value = 0.6
    bsdf.inputs["Coat Roughness"].default_value = 0.04
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    tr = nt.nodes.new("ShaderNodeBsdfTranslucent")
    tr.inputs["Color"].default_value = M._hex("#FFF3E2")
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = 0.55
    nt.links.new(bsdf.outputs["BSDF"], mix.inputs[1])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[2])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = M._hex("#FFE3C0")
    em.inputs["Strength"].default_value = brilho
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(mix.outputs["Shader"], add.inputs[0])
    nt.links.new(em.outputs["Emission"], add.inputs[1])
    nt.links.new(add.outputs["Shader"], out.inputs["Surface"])
    return m


def _limao(nome="MQ_limao"):
    """Lemon skin: waxy yellow with fine pits (bump), a soft sheen."""
    m, bsdf = M._novo(nome)
    if bsdf is None:
        return m
    nt = m.node_tree
    bsdf.inputs["Base Color"].default_value = M._hex("#E0BC30")
    bsdf.inputs["Roughness"].default_value = 0.42
    bsdf.inputs["Subsurface Weight"].default_value = 0.15
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 420.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.3
    bp.inputs["Distance"].default_value = 0.0006
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def mats_mq():
    """The T2 materials (palette of estilos.json t2), on top of the CQ sets (whose pieces are reused)."""
    m = V.mats_div(W.mats_wc())
    if "carvalho" in m:
        return m
    oak = dict(tinta="#CFB48F", rug_mult=0.8, rug_add=0.2, normal=0.45)
    m.update({
        # pale oak, oiled matt (red_oak_veneer reads pale beige once re-tinted): legs and uprights (grain up) ...
        "carvalho": _veio_vertical(M.textura("MQ_carvalho_claro", "red_oak_veneer", 1.0, variacao=0.06, **oak)),
        # ... boards lying flat (grain along their length) ...
        "carvalho_h": M.textura("MQ_carvalho_claro_h", "red_oak_veneer", 1.0, variacao=0.06, **oak),
        # ... and solid tops glued from 13 cm staves, the grain along x
        "carvalho_tampo": M.tabuas("MQ_carvalho_tabuas", "red_oak_veneer", 1.0, largura_tabua=0.13, eixo="x",
                                   contraste=0.22, variacao_tabua=0.06, **oak),
        "linho_cru": M.textura("MQ_linho_cru", "rough_linen", 0.75, tinta="#D9CFBF", rug_add=0.14, normal=1.5,
                               sheen=0.6, variacao=0.18, desgaste=0.3),
        "linho_cru_claro": M.textura("MQ_linho_cru_claro", "rough_linen", 0.75, tinta="#E6DED1", rug_add=0.14,
                                     normal=1.5, sheen=0.6, variacao=0.15, desgaste=0.25),
        "linho_cinza": M.textura("MQ_linho_cinza_areia", "rough_linen", 0.75, tinta="#A39888", rug_add=0.14,
                                 normal=1.5, sheen=0.5, variacao=0.18, desgaste=0.25),
        "lencol_branco": M.textura("MQ_lencol_branco_quente", "rough_linen", 0.55, tinta="#EFEAE2", rug_add=0.16,
                                   normal=1.1, sheen=0.5, variacao=0.08, desgaste=0.12),
        "lencol_areia": M.textura("MQ_lencol_areia", "rough_linen", 0.55, tinta="#D9CFBF", rug_add=0.16, normal=1.1,
                                  sheen=0.5, variacao=0.08, desgaste=0.12),
        "lencol_cinza": M.textura("MQ_lencol_cinza_areia", "rough_linen", 0.55, tinta="#BDB3A4", rug_add=0.16,
                                  normal=1.1, sheen=0.5, variacao=0.1, desgaste=0.15),
        # flat-woven natural wool (hessian relief, re-tinted cream); a plain short-pile cream wool; the sand-grey runner
        "la_plana": M.textura("MQ_la_plana_creme", "hessian_230", 0.45, tinta="#E2D8C7", rug_mult=0.9, rug_add=0.2,
                              normal=1.3, variacao=0.08),
        "la_lisa": M.boucle("MQ_la_creme_lisa", "#D9CDB9", "#ECE4D6", laco_mm=3.5, relevo=0.7),
        "la_cinza": M.textura("MQ_la_cinza_areia", "hessian_230", 0.45, tinta="#B3A898", rug_mult=0.9, rug_add=0.2,
                              normal=1.3, variacao=0.1),
        "abajur_mq": M.abajur_linho("MQ_abajur_linho_cru", "#E8DFD0", 0.6),
        "estore": M.abajur_linho("MQ_estore_linho_branco", "#EEE8DE", 0.65),
        "voile_mq": D.voile_linho("MQ_voile_linho_branco", cor="#F1ECE4", opacidade=0.55),
        # warm-white lacquer, matt; black matt powder coat; sand sintered stone; sand-grey microcement; pale cement
        "lacado": M.simples("MQ_lacado_branco_quente", "#EFEAE2", rug=0.6),
        "preto": M.simples("MQ_preto_mate", "#1E1E1E", rug=0.55),
        "pedra": M.textura("MQ_pedra_sinterizada_areia", "brushed_concrete", 1.2, tinta="#D2C6B4", rug_mult=0.35,
                           rug_add=0.42, normal=0.15, variacao=0.05),
        "microcimento": M.textura("MQ_microcimento_cinza_areia", "concrete_floor_02", 1.6, tinta="#B8AE9F",
                                  rug_mult=0.45, rug_add=0.4, normal=0.35, variacao=0.08),
        "cimento_claro": M.textura("MQ_cimento_claro", "brushed_concrete", 0.6, tinta="#CFC8BC", rug_mult=0.6,
                                   rug_add=0.35, normal=0.6),
        "ceramica_mq": M.textura("MQ_ceramica_branca_mate", "beige_wall_001", 0.4, tinta="#EEEAE3", rug_mult=0.6,
                                 rug_add=0.32, normal=0.35),
        "ceramica_preta": M.textura("MQ_ceramica_preta_mate", "beige_wall_001", 0.4, tinta="#2B2927", rug_mult=0.6,
                                    rug_add=0.38, normal=0.5),
        "opal": _opalino("MQ_vidro_opalino"),
        "limao": _limao(),
        "ramo_mq": M.simples("MQ_ramo_seco", "#6E5D4B", rug=0.8),
        "corda": M.textura("MQ_corda_natural", "rough_linen", 0.08, tinta="#CDB894", rug_add=0.25, normal=2.2),
        "passe_branco": M.simples("MQ_passe_branco", "#F3F0EA", rug=0.9),
        "capa_branca": M.simples("MQ_capa_branca", "#ECE8E1", rug=0.7),
        "capa_areia": M.simples("MQ_capa_areia", "#CFC3B0", rug=0.7),
        "capa_preta": M.simples("MQ_capa_preta", "#2A2826", rug=0.6),
        "capa_cinza": M.simples("MQ_capa_cinza", "#9E968B", rug=0.7),
    })
    return m


def com(mats, **trocas):
    """A copy of the material set with some keys swapped (to reuse a CQ piece in T2 materials)."""
    d = dict(mats)
    for k, v in trocas.items():
        d[k] = mats[v] if isinstance(v, str) else v
    return d


def _recolorir(m, cor, lo=0.82, hi=1.12, de=0.6):
    """Re-colour a scanned material keeping its light variation (luminance → tint), so a dark scan can turn white."""
    if not m or not m.use_nodes or m.get("mq_cor"):
        return
    nt = m.node_tree
    b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if b is None:
        return
    ent = b.inputs["Base Color"]
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    if ent.links:
        nt.links.new(ent.links[0].from_socket, bw.inputs["Color"])
    else:
        bw.inputs["Color"].default_value = ent.default_value
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Max"].default_value = de
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = lo, hi
    nt.links.new(bw.outputs["Val"], mr.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    mul.inputs["A"].default_value = M._hex(cor)
    nt.links.new(mr.outputs["Result"], mul.inputs["B"])
    nt.links.new(mul.outputs["Result"], ent)
    m["mq_cor"] = True


def importar(ativo, nome, altura, cor=None, so="", **kw):
    """A local CC0 scan under one root at its bottom centre, scaled to `altura`; `cor` re-colours the materials whose
    name contains `so` (all if empty) — e.g. only a plant's pot."""
    raiz = V._importar_escala(ativo, nome, altura=altura)
    if cor:
        for o in raiz.children_recursive:
            if o.type == "MESH":
                for sl in o.material_slots:
                    if sl.material and so in sl.material.name:
                        _recolorir(sl.material, cor, **kw)
    return raiz


# --- helpers ---------------------------------------------------------------------------------------------------------

def _torno(nome, perfil, mat, seg=72, esp=0.004):
    """A turned (lathe) ceramic from a profile [(r, z), …] from the foot up, open at the top, closed at the foot;
    wall thickness `esp` inwards, softened by a subdivision."""
    bm = bmesh.new()
    aneis = []
    for r, z in perfil:
        aneis.append([bm.verts.new((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z))
                      for i in range(seg)])
    for a0, a1 in zip(aneis, aneis[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            bm.faces.new((a0[i], a0[j], a1[j], a1[i]))
    bm.faces.new(list(reversed(aneis[0])))
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    s = ob.modifiers.new("parede", "SOLIDIFY"); s.thickness = esp; s.offset = -1
    sub = ob.modifiers.new("suave", "SUBSURF"); sub.levels = sub.render_levels = 2
    M.aplicar(ob, mat)
    return ob


def _tira(nome, pts, z0, altura, esp, mat, bisel=0.004):
    """A bent board: a plan polyline [(x, y), …] swept with a rectangular section esp × altura from z0 up, the edges
    eased (a chair's curved back rail)."""
    bm = bmesh.new()
    n = len(pts)
    cortes = []
    for i, (x, y) in enumerate(pts):
        a = Vector(pts[max(i - 1, 0)]); b = Vector(pts[min(i + 1, n - 1)])
        t = (b - a).normalized()
        nn = Vector((-t.y, t.x)) * (esp / 2)
        cortes.append([bm.verts.new((x + sx * nn.x, y + sx * nn.y, z0 + zz)) for sx, zz in
                       ((-1, 0), (1, 0), (1, altura), (-1, altura))])
    for c0, c1 in zip(cortes, cortes[1:]):
        for k in range(4):
            q = (k + 1) % 4
            bm.faces.new((c0[k], c0[q], c1[q], c1[k]))
    bm.faces.new(list(reversed(cortes[0])))
    bm.faces.new(cortes[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    bv = ob.modifiers.new("bisel", "BEVEL"); bv.width = bisel; bv.segments = 3
    M.aplicar(ob, mat)
    return ob


def _cilindro(partes, nome, r, h, x, y, z0, mat, bisel=0.002, vertices=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=r, depth=h, location=(x, y, z0 + h / 2))
    c = bpy.context.active_object
    c.name = nome
    if bisel:
        bv = c.modifiers.new("bisel", "BEVEL"); bv.width = bisel; bv.segments = 2
    bpy.ops.object.shade_smooth()
    M.aplicar(c, mat)
    partes.append(c)
    return c


# --- living room -----------------------------------------------------------------------------------------------------

SOLTAS_T2 = [(-0.70, "linho_cinza", (0.50, 0.50), 4, False), (0.72, "linho_cru_claro", (0.50, 0.50), -5, False)]


def sofa_reto(nome="MQ_sofa_reto", largura=2.20, prof=0.95, altura=0.78, assentos=3, mats=None, soltas=None,
              tecido="linho_cru"):
    """Three-seat straight-line sofa in raw sand linen (T2 t2_s_sofa 2,20 × 0,95 × 0,78): thin straight arms 16 cm and a
    low straight back as one upholstered body (no joints, lesson L8), three box seat cushions with crisp edges (seat
    ≈ 0,43), three upright box back cushions, on a black recessed plinth 7 cm high set 7 cm in — the sofa floats, the
    feet hidden («base recuada (pés escondidos)»). Origin: floor centre; front (seat side) −y."""
    mats = mats or mats_mq()
    partes = []
    hw, hd = largura / 2, prof / 2
    braco, plinto_h, deck_top, braco_h, costas_d = 0.16, 0.07, 0.26, 0.60, 0.17
    pl = G.prisma_arredondado(nome + "_plinto", largura - 0.14, prof - 0.14, plinto_h, 0.005, 0.003)
    M.aplicar(pl, mats["preto"]); partes.append(pl)
    alt = braco_h - plinto_h
    corpo = G.corpo_unico(nome + "_corpo", [
        (braco, prof, alt, 0.035, (-(hw - braco / 2), 0, 0)),
        (braco, prof, alt, 0.035, (hw - braco / 2, 0, 0)),
        (largura - braco, costas_d, alt, 0.03, (0, hd - costas_d / 2, 0)),
        (largura - braco, prof - 0.02, deck_top - plinto_h, 0.02, (0, 0, 0)),
    ], voxel=0.005, suavizar=3)                      # crisper than the CQ sofa: few smoothing passes
    corpo.location.z = plinto_h
    M.aplicar(corpo, mats[tecido]); partes.append(corpo)
    interior = largura - 2 * braco
    w = interior / assentos
    sd = prof - costas_d - 0.02
    y_sc = -hd + 0.01 + sd / 2
    topo_assento = deck_top + 0.16 + 0.012
    incl, t_enc = math.radians(11), 0.17
    h_enc = altura - topo_assento + 0.02
    zr = braco_h - (topo_assento - 0.02)             # where the cushion meets the top of the back panel
    y_enc = hd - costas_d + 0.008 - (t_enc / 2 * math.cos(incl) + zr * math.sin(incl))
    for i in range(assentos):
        x = -interior / 2 + w * (i + 0.5)
        sc = G.almofada(f"{nome}_assento{i}", w - 0.006, sd, 0.16, 0.022, crown=0.016, crown_baixo=0.004,
                        bulge=0.008, rugas=0.002, pregas=0.003, perfil=2.0, semente=10 + i, vincos=3,
                        vinco_prof=0.004, vinco_larg=0.007, afundo=0.006 + 0.003 * i)
        sc.location = (x, y_sc, deck_top)
        M.aplicar(sc, mats[tecido]); partes.append(sc)
        bc = G.almofada(f"{nome}_encosto{i}", w - 0.01, t_enc, h_enc, 0.03, crown=0.008, crown_baixo=0.002,
                        bulge=0.016, rugas=0.002, pregas=0.002, perfil=2.2, semente=20 + i, vincos=3,
                        vinco_prof=0.004, vinco_larg=0.007)
        bc.location = (x, y_enc, topo_assento - 0.02)
        bc.rotation_euler.x = -incl                  # leaning back on the panel
        M.aplicar(bc, mats[tecido]); partes.append(bc)
    # throw pillows by contact (as sofa_baixo): lower edge on the seat, back belly on the back cushion's front
    inclin, esp, cheio = math.radians(18), 0.03, 0.085
    t = esp + 2 * cheio
    frente = y_enc - t_enc / 2 * math.cos(incl) + 0.18 * math.sin(incl)
    for k, (fx, mk, (lw, lh), rz, _) in enumerate(soltas if soltas is not None else SOLTAS_T2):
        c = P.almofada_solta(f"{nome}_solta{k}", lw, mats[mk], semente=40 + k, espessura=esp, cheio=cheio, largura=lw,
                             altura=lh)
        c.location = (fx * interior / 1.88, frente - (t / 2) * math.cos(inclin) + 0.012,
                      topo_assento + (lh / 2) * math.cos(inclin) - 0.015)
        c.rotation_euler = (math.radians(90) - inclin, 0, math.radians(rz))
        partes.append(c)
    return G.juntar(nome, partes)


def mesa_fina(nome="MQ_mesa_jantar", comprimento=1.60, largura=0.80, altura=0.75, tampo=0.025, perna=0.045,
              recuo=0.06, aro=0.06, r_planta=0.006, mats=None):
    """Oak table with a thin top (T2 t2_j_mesa 1,60 × 0,80 × 0,75, top 25 mm; the same family makes the coffee table and
    the desk): a top glued from staves, four square legs set `recuo` in from the edges and a shallow apron behind them,
    so from the room the top reads as one thin line. Origin: floor centre; long side along x."""
    mats = mats or mats_mq()
    partes = []
    top = G.prisma_arredondado(nome + "_tampo", comprimento, largura, tampo, r_planta, min(0.004, tampo / 2 * 0.9))
    top.location.z += altura - tampo
    M.aplicar(top, mats["carvalho_tampo"]); partes.append(top)
    ph = altura - tampo
    xa, ya = comprimento / 2 - recuo - perna / 2, largura / 2 - recuo - perna / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            V._caixa(partes, f"{nome}_perna{sx}{sy}", perna, perna, ph + 0.002, sx * xa, sy * ya, 0, mats["carvalho"],
                     0.004)
    for s in (-1, 1):
        V._caixa(partes, f"{nome}_aro_l{s}", 2 * xa, 0.022, aro, 0, s * ya, ph - aro, mats["carvalho_h"], 0.002)
        V._caixa(partes, f"{nome}_aro_t{s}", 0.022, 2 * ya, aro, s * xa, 0, ph - aro, mats["carvalho_h"], 0.002)
    return G.juntar(nome, partes)


def mesa_centro(nome="MQ_mesa_centro", largura=1.00, prof=0.60, altura=0.35, mats=None):
    """Low oak coffee table with soft corners (T2 t2_s_mesa_centro 1,00 × 0,60 × 0,35): the table family, a 3 cm top with
    3,5 cm plan corners, legs set 4 cm in. Origin: floor centre."""
    return mesa_fina(nome, largura, prof, altura, tampo=0.03, perna=0.045, recuo=0.04, aro=0.05, r_planta=0.035,
                     mats=mats)


def banco_corrido(nome="MQ_banco_corrido", comprimento=1.40, prof=0.34, altura=0.45, mats=None):
    """Oak bench by the window (T2 t2_j_banco 1,40 × 0,34 × 0,45): a 3,5 cm staved top on two slab legs set 13 cm in and
    a stretcher under the top. Origin: floor centre."""
    mats = mats or mats_mq()
    partes = []
    e = 0.035
    top = G.prisma_arredondado(nome + "_tampo", comprimento, prof, e, 0.006, 0.004)
    top.location.z += altura - e
    M.aplicar(top, mats["carvalho_tampo"]); partes.append(top)
    xl = comprimento / 2 - 0.13
    for s in (-1, 1):
        V._caixa(partes, f"{nome}_pe{s}", 0.035, prof - 0.05, altura - e + 0.002, s * xl, 0, 0, mats["carvalho"], 0.004)
    V._caixa(partes, nome + "_travessa", 2 * xl, 0.025, 0.06, 0, 0, altura - e - 0.06, mats["carvalho_h"], 0.002)
    return G.juntar(nome, partes)


def cadeira(nome="MQ_cadeira", largura=0.48, prof=0.52, altura=0.80, assento=0.46, mats=None, estofo="linho_cru"):
    """Oak dining chair with a raw-linen seat (T2 t2_j_cadeira 0,48 × 0,52 × 0,80; also the desk chair): round legs, the
    front ones tapering to the floor, the back ones rising past the seat and raking back, one curved back rail 6,5 cm
    deep joining them at the top, a light apron frame and a 5 cm upholstered linen pad on it (seat 0,46).
    Origin: floor centre; the seat front −y — at a table it points AT the table (mobiliario.json's chair «frente» is the
    opposite side, the pull-out clearance; lesson L29)."""
    mats = mats or mats_mq()
    partes = []
    hw, hd = largura / 2, prof / 2
    z_aro = assento - 0.045
    xl = hw - 0.025
    for s in (-1, 1):
        V._perna(partes, f"{nome}_perna_f{s}", s * xl, -(hd - 0.025), z_aro, 0.0125, 0.0165, mats["carvalho"])
        tr = G.tubo(f"{nome}_perna_t{s}", [Vector((s * xl, hd - 0.04, 0.0)), Vector((s * xl, hd - 0.03, z_aro)),
                                           Vector((s * xl, hd - 0.005, altura - 0.006))], 0.0155, res=6)
        M.aplicar(tr, mats["carvalho"]); partes.append(tr)
    ah, ae = 0.055, 0.02
    for s in (-1, 1):
        V._caixa(partes, f"{nome}_aro_lado{s}", ae, prof - 0.06, ah, s * xl, -0.005, z_aro - ah, mats["carvalho_h"], 0.002)
    V._caixa(partes, nome + "_aro_frente", 2 * xl, ae, ah, 0, -(hd - 0.025), z_aro - ah, mats["carvalho_h"], 0.002)
    V._caixa(partes, nome + "_aro_tras", 2 * xl, ae, ah, 0, hd - 0.03, z_aro - ah, mats["carvalho_h"], 0.002)
    # the back rail: bowed 2,5 cm backwards at the middle, embedded in the legs
    pts = [(x, hd - 0.008 + 0.025 * (1 - (x / xl) ** 2)) for x in [-xl + 2 * xl * i / 24 for i in range(25)]]
    partes.append(_tira(nome + "_costas", pts, altura - 0.068, 0.065, 0.02, mats["carvalho_h"]))
    pad = G.almofada(nome + "_assento", largura - 0.006, prof - 0.045, 0.05, 0.014, crown=0.01, crown_baixo=0.0,
                     bulge=0.004, rugas=0.0015, semente=31, vincos=2, vinco_prof=0.003, vinco_larg=0.006)
    pad.location = (0, -0.0225, z_aro - 0.004)
    M.aplicar(pad, mats[estofo]); partes.append(pad)
    return G.juntar(nome, partes)


def pendente_opalino(nome="MQ_pendente_opalino", diametro=0.25, altura_base=1.65, teto=2.50, potencia=None,
                     mats=None):
    """Opal glass globe pendant (T2 kitchen island 2 × Ø 0,25, base 1,65; master bedroom 2 × Ø 0,15, base 0,95): a milk
    glass globe glowing warm (2700 K bulb inside), a short black matt gallery, a thin black cable and a small black
    canopy. Origin: floor below its centre."""
    mats = mats or mats_mq()
    partes = []
    r = diametro / 2
    zc = altura_base + r
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=64, ring_count=32, location=(0, 0, zc))
    g = bpy.context.active_object
    g.name = nome + "_globo"
    s = g.modifiers.new("vidro", "SOLIDIFY"); s.thickness = 0.003; s.offset = -1
    bpy.ops.object.shade_smooth()
    M.aplicar(g, mats["opal"]); partes.append(g)
    rg = max(0.02, 0.12 * diametro)
    _cilindro(partes, nome + "_galeria", rg, 0.035, 0, 0, zc + r * 0.92, mats["preto"])
    cabo = G.tubo(nome + "_cabo", [Vector((0, 0, zc + r * 0.92 + 0.035)), Vector((0, 0, teto - 0.012))], 0.0018, res=3)
    M.aplicar(cabo, mats["preto"]); partes.append(cabo)
    _cilindro(partes, nome + "_florao", 0.04, 0.014, 0, 0, teto - 0.014, mats["preto"])
    partes.append(P._luz(nome + "_lampada", "POINT", potencia or (16 if diametro > 0.2 else 8), (0, 0, zc), 0.03))
    return G.juntar(nome, partes)


def plafond_gesso(nome="MQ_plafond", d=0.25, altura=0.07, teto=2.50, potencia=22, mats=None):
    """Minimal plaster ceiling light Ø 0,25 (T2 hall): a white plaster drum 7 cm with rounded edges on the ceiling, an
    opal diffuser set in its underside, 2700 K. Origin: floor below its centre."""
    mats = mats or mats_mq()
    partes = []
    c = G.prisma_arredondado(nome + "_corpo", d, d, altura, d / 2, 0.012)
    c.location.z += teto - altura
    M.aplicar(c, mats["gesso"]); partes.append(c)
    dif = G.prisma_arredondado(nome + "_difusor", d - 0.06, d - 0.06, 0.006, (d - 0.06) / 2, 0.002)
    dif.location.z += teto - altura - 0.003
    M.aplicar(dif, mats["opalino"]); partes.append(dif)
    partes.append(P._luz(nome + "_lampada", "POINT", potencia, (0, 0, teto - altura - 0.04), 0.06))
    return G.juntar(nome, partes)


def tapete_liso(nome="MQ_tapete", largura=2.20, prof=1.80, mat="la_plana", esp=0.010, ondas=0.008, mats=None,
                semente=71):
    """A plain rug lying like a real one: flat-woven cream wool (T2 living 2,20 × 1,80), plain cream wool (master bedroom
    1,90 × 2,15; bedroom 2 0,80 × 0,90) or the sand-grey runner (hall 2,00 × 0,50); a gentle ripple upwards.
    Origin: floor centre."""
    mats = mats or mats_mq()
    c = G.almofada(nome + "_la", largura, prof, esp, 0.004, crown=0.001, crown_baixo=0.0, rugas=0.0006, res=48,
                   edge_frac=0.08, semente=semente)
    M.aplicar(c, mats[mat])
    tx = bpy.data.textures.get("MQ_tapete_ondas") or bpy.data.textures.new("MQ_tapete_ondas", "CLOUDS")
    tx.noise_scale = 0.5
    dm = c.modifiers.new("ondas", "DISPLACE")
    dm.texture, dm.direction, dm.texture_coords, dm.strength, dm.mid_level = tx, "Z", "GLOBAL", ondas, 0.0
    return G.juntar(nome, [c])


# --- art: black-and-white photographs (registered in divisoes_cq._arte) --------------------------------------------

def _no(nt, op, a, b=0.0, c=0.0):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    for i, v in enumerate((a, b, c)):
        if hasattr(v, "is_linked") or hasattr(v, "node"):
            nt.links.new(v, n.inputs[i])
        else:
            n.inputs[i].default_value = v
    return n.outputs["Value"]


def _suave(nt, x, a, b):
    """0 → 1 between a and b (smoothstep)."""
    n = nt.nodes.new("ShaderNodeMapRange")
    n.interpolation_type = "SMOOTHSTEP"
    n.inputs["From Min"].default_value, n.inputs["From Max"].default_value = a, b
    nt.links.new(x, n.inputs["Value"])
    return n.outputs["Result"]


def _ruido(nt, vec, escala, esc_xyz=(1, 1, 1), detalhe=4.0, loc=(0, 0, 0)):
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = esc_xyz
    mp.inputs["Location"].default_value = loc
    nt.links.new(vec, mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = escala
    nz.inputs["Detail"].default_value = detalhe
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    return nz.outputs["Fac"]


def _mix(nt, f, a, b):
    """a·(1−f) + b·f for scalar sockets/values."""
    return _no(nt, "ADD", _no(nt, "MULTIPLY", a, _no(nt, "SUBTRACT", 1.0, f)), _no(nt, "MULTIPLY", b, f))


def _foto_pb(nome, largura, altura, tipo="foto_mar"):
    """Our black-and-white photograph, printed on warm matt paper, drawn in the shader (x across, z up, centred):
    'foto_mar' a long-exposure seascape — silky sea, streaked sky, a small rock islet on the horizon; 'foto_duna' a
    sand dune — one curved crest between a shadowed face and a lit face with fine ripples, pale sky above.
    Film grain and a slight vignette, so it reads as a photograph, not a gradient."""
    m, bsdf = M._novo(nome)
    if bsdf is None:
        return m
    nt = m.node_tree
    bsdf.inputs["Roughness"].default_value = 0.6
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vec = tc.outputs["Object"]
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(vec, sep.inputs["Vector"])
    u = _no(nt, "DIVIDE", sep.outputs["X"], largura)
    v = _no(nt, "ADD", _no(nt, "DIVIDE", sep.outputs["Z"], altura), 0.5)
    if tipo == "foto_duna":
        uu = _no(nt, "ADD", u, 0.5)
        crista = _no(nt, "ADD", _no(nt, "ADD", 0.12, _no(nt, "MULTIPLY", uu, 0.78)),
                     _no(nt, "ADD", _no(nt, "MULTIPLY", _no(nt, "POWER", uu, 2.0), -0.14),
                         _no(nt, "MULTIPLY", _no(nt, "SINE", _no(nt, "MULTIPLY", u, 6.5)), 0.025)))
        sombra = _suave(nt, _no(nt, "SUBTRACT", v, crista), -0.004, 0.006)        # 1 above-left of the crest
        topo = _no(nt, "ADD", 0.80, _no(nt, "MULTIPLY", _no(nt, "SINE", _no(nt, "ADD", _no(nt, "MULTIPLY", u, 3.0),
                                                                                   1.0)), 0.05))
        ceu = _suave(nt, _no(nt, "SUBTRACT", v, topo), -0.003, 0.004)
        ond = nt.nodes.new("ShaderNodeTexWave")
        ond.inputs["Scale"].default_value = 22.0
        ond.inputs["Distortion"].default_value = 5.0
        ond.inputs["Detail"].default_value = 2.0
        mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, math.radians(35), 0)
        nt.links.new(vec, mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], ond.inputs["Vector"])
        lit = _no(nt, "ADD", _no(nt, "SUBTRACT", 0.80, _no(nt, "MULTIPLY", v, 0.10)),
                  _no(nt, "MULTIPLY", _no(nt, "SUBTRACT", ond.outputs["Fac"], 0.5), 0.07))
        esc = _no(nt, "ADD", _no(nt, "SUBTRACT", 0.30, _no(nt, "MULTIPLY", uu, 0.10)),
                  _no(nt, "MULTIPLY", _no(nt, "SUBTRACT", _ruido(nt, vec, 3.0), 0.5), 0.08))
        val = _mix(nt, sombra, lit, esc)
        ceu_v = _no(nt, "SUBTRACT", 0.90, _no(nt, "MULTIPLY", _no(nt, "SUBTRACT", v, 0.8), 0.4))
        val = _mix(nt, ceu, val, ceu_v)
    else:
        hz = 0.44
        s = _no(nt, "MAXIMUM", _no(nt, "DIVIDE", _no(nt, "SUBTRACT", v, hz), 1 - hz), 0.0)
        nuvem = _ruido(nt, vec, 3.0, (1.2, 1.0, 9.0), 6.0, (2.3, 0.0, 0.7))
        ceu_v = _no(nt, "ADD", _no(nt, "SUBTRACT", 0.82, _no(nt, "MULTIPLY", _no(nt, "POWER", s, 0.8), 0.30)),
                    _no(nt, "MULTIPLY", _no(nt, "SUBTRACT", nuvem, 0.5), _no(nt, "MULTIPLY", _suave(nt, s, 0.0, 0.3),
                                                                             0.34)))
        w = _no(nt, "MAXIMUM", _no(nt, "DIVIDE", _no(nt, "SUBTRACT", hz, v), hz), 0.0)
        risca = _ruido(nt, vec, 4.0, (1.5, 1.0, 40.0), 3.0)
        mar_v = _no(nt, "ADD", _no(nt, "SUBTRACT", 0.64, _no(nt, "MULTIPLY", w, 0.30)),
                    _no(nt, "MULTIPLY", _no(nt, "SUBTRACT", risca, 0.5), 0.05))
        val = _mix(nt, _suave(nt, _no(nt, "SUBTRACT", v, hz), -0.0015, 0.0015), mar_v, ceu_v)
        # the islet: a low irregular dome sitting on the horizon, right of centre
        du = _no(nt, "DIVIDE", _no(nt, "SUBTRACT", u, 0.22), 0.11)
        dv = _no(nt, "DIVIDE", _no(nt, "SUBTRACT", v, hz), 0.05)
        d = _no(nt, "ADD", _no(nt, "ADD", _no(nt, "POWER", _no(nt, "ABSOLUTE", du), 2.0), _no(nt, "POWER",
                                                                                          _no(nt, "ABSOLUTE", dv), 2.0)),
                _no(nt, "MULTIPLY", _no(nt, "SUBTRACT", _ruido(nt, vec, 30.0), 0.5), 0.5))
        ilha = _no(nt, "MULTIPLY", _no(nt, "SUBTRACT", 1.0, _suave(nt, d, 0.85, 1.0)),
                   _suave(nt, _no(nt, "SUBTRACT", v, hz), -0.002, 0.001))
        val = _mix(nt, ilha, val, 0.16)
    # vignette and grain
    r2 = _no(nt, "ADD", _no(nt, "POWER", u, 2.0), _no(nt, "POWER", _no(nt, "SUBTRACT", v, 0.5), 2.0))
    val = _no(nt, "MULTIPLY", val, _no(nt, "SUBTRACT", 1.0, _no(nt, "MULTIPLY", r2, 0.35)))
    val = _no(nt, "ADD", val, _no(nt, "MULTIPLY", _no(nt, "SUBTRACT", _ruido(nt, vec, 1800.0, detalhe=1.0), 0.5), 0.05))
    val = _no(nt, "POWER", _no(nt, "MAXIMUM", val, 0.0), 2.2)          # print values → linear
    cc = nt.nodes.new("ShaderNodeCombineColor")
    for i, k in enumerate((1.0, 0.975, 0.94)):                       # warm fibre paper
        nt.links.new(_no(nt, "MULTIPLY", val, k), cc.inputs[i])
    nt.links.new(cc.outputs["Color"], bsdf.inputs["Base Color"])
    return m


V.ARTE_EXTRA["foto_mar"] = lambda nome, l, a: _foto_pb(nome, l, a, "foto_mar")
V.ARTE_EXTRA["foto_duna"] = lambda nome, l, a: _foto_pb(nome, l, a, "foto_duna")


def quadro_foto(nome="MQ_foto", largura=1.00, altura=0.70, foto="foto_mar", moldura="preto", passe=0.0, mats=None):
    """A b&w photograph in a thin frame (T2 living: 1,00 × 0,70 thin black frame, no mount; master bedroom: 0,80 × 0,70
    thin oak frame with a white mount). Origin: bottom centre on the wall plane; forward −y."""
    mats = mats or mats_mq()
    return V.quadro_moldura(nome, largura, altura, foto, moldura=moldura, passe=passe,
                            mats=com(mats, passe="passe_branco"))


def tela_relevo(nome="MQ_tela_relevo", largura=0.70, altura=0.90, espessura=0.04, mats=None):
    """Our monochrome sand canvas (T2 hall, 0,70 × 0,90): trowelled sand plaster on a 4 cm stretcher, no frame, with one
    raised stroke — a single gesture sweeping up the canvas, tapering at both ends. Origin: bottom centre on the wall
    plane; forward −y."""
    m, bsdf = M._novo("MQ_tela_gesso_areia")
    if bsdf is not None:
        nt = m.node_tree
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.5
        nz.inputs["Detail"].default_value = 3.0
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        cor = nt.nodes.new("ShaderNodeMix"); cor.data_type = "RGBA"
        cor.inputs["A"].default_value = M._hex("#CBBCA4"); cor.inputs["B"].default_value = M._hex("#D9CDB9")
        nt.links.new(nz.outputs["Fac"], cor.inputs["Factor"])
        nt.links.new(cor.outputs["Result"], bsdf.inputs["Base Color"])
        grao = nt.nodes.new("ShaderNodeTexNoise"); grao.inputs["Scale"].default_value = 650.0
        nt.links.new(tc.outputs["Object"], grao.inputs["Vector"])
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.3
        bp.inputs["Distance"].default_value = 0.001
        nt.links.new(grao.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
        bsdf.inputs["Roughness"].default_value = 0.93
    partes = []
    t = G.prisma_arredondado(nome + "_chassis", largura, espessura - 0.004, altura, 0.003, 0.002)
    t.location.y = -espessura / 2 - 0.002
    M.aplicar(t, m); partes.append(t)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=160, y_subdivisions=200, size=1)
    g = bpy.context.active_object
    g.name = nome + "_face"
    for vv in g.data.vertices:
        vv.co = Vector((vv.co.x * (largura - 0.006), -espessura + 0.001, (vv.co.y + 0.5) * (altura - 0.006) + 0.003))
    tx = bpy.data.textures.get("MQ_tela_espatula") or bpy.data.textures.new("MQ_tela_espatula", "CLOUDS")
    tx.noise_scale, tx.noise_depth = 0.14, 4
    dm = g.modifiers.new("espatula", "DISPLACE")
    dm.texture, dm.texture_coords, dm.strength, dm.mid_level, dm.direction = tx, "LOCAL", 0.004, 0.5, "Y"
    bpy.ops.object.shade_smooth()
    M.aplicar(g, m); partes.append(g)
    pts = []
    for i in range(41):
        s = i / 40
        pts.append(Vector((-0.20 * largura / 0.7 + 0.34 * largura / 0.7 * s + 0.09 * math.sin(math.pi * s),
                           0.0, altura * (0.18 + 0.62 * s))))
    tr = G.tubo(nome + "_gesto", pts, 0.017, res=6)
    for i, p in enumerate(tr.data.splines[0].points):
        s = i / 40
        p.radius = 0.15 + 0.85 * math.sin(math.pi * s) ** 0.6 * (1 - 0.35 * s)
    tr.location.y = -espessura + 0.002
    tr.scale.y = 0.38                                 # a flattened ridge of plaster, ≈ 6 mm proud
    M.aplicar(tr, m); partes.append(tr)
    return G.juntar(nome, partes)


# --- decoration -----------------------------------------------------------------------------------------------------

def taca(nome="MQ_taca", d=0.22, h=0.07, mat="ceramica_mq", mats=None):
    """A low hand-thrown bowl in matt ceramic (coffee table Ø 0,22 white; hall key bowl Ø 0,14 black; kitchen
    Ø 0,24 with lemons). Origin: foot centre."""
    mats = mats or mats_mq()
    r = d / 2
    perfil = [(0.0, 0.0), (r * 0.42, 0.0), (r * 0.5, 0.004), (r * 0.62, h * 0.18), (r * 0.82, h * 0.48),
              (r * 0.95, h * 0.78), (r, h)]
    return G.juntar(nome, [_torno(nome + "_ceramica", perfil, mats[mat], esp=0.005)])


def jarra_alta(nome="MQ_jarra_alta", h=0.34, d=0.10, mat="ceramica_mq", mats=None):
    """A tall narrow bottle vase in matt white ceramic (dining table). Origin: foot centre."""
    mats = mats or mats_mq()
    r = d / 2
    perfil = [(0.0, 0.0), (r * 0.70, 0.0), (r * 0.84, h * 0.02), (r * 0.98, h * 0.20), (r, h * 0.42),
              (r * 0.86, h * 0.62), (r * 0.42, h * 0.82), (r * 0.30, h * 0.94), (r * 0.34, h)]
    return G.juntar(nome, [_torno(nome + "_ceramica", perfil, mats[mat], esp=0.004)])


def ramo_seco(nome="MQ_ramo_seco", altura=0.62, semente=2, mats=None):
    """A single bare dry branch for a bottle vase: a gently bent stem tapering to a point and three side twigs.
    Origin: the stem's foot (put it in the vase's mouth)."""
    mats = mats or mats_mq()
    rnd = random.Random(semente)
    partes = []

    def galho(k, p0, direcao, comp, r0, n=10):
        pts = []
        d = direcao.normalized()
        curva = Vector((rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), 0.0))
        for i in range(n + 1):
            s = i / n
            pts.append(p0 + d * comp * s + curva * comp * 0.25 * math.sin(math.pi * s))
        t = G.tubo(f"{nome}_{k}", pts, r0, res=3)
        for i, p in enumerate(t.data.splines[0].points):
            p.radius = 1.0 - 0.85 * i / n
        M.aplicar(t, mats["ramo_mq"]); partes.append(t)
        return pts

    # preview: three twigs on a 3,5 mm stem read as a bare stick at room distance → a 5 mm stem, six twigs, each with a
    # short side shoot
    tronco = galho("haste", Vector((0, 0, 0)), Vector((0.12, 0.04, 1.0)), altura, 0.005, 14)
    for k, (i, ang, comp) in enumerate(((5, 45, 0.18), (7, -55, 0.16), (8, 150, 0.12), (10, 35, 0.14),
                                        (11, -40, 0.11), (13, 70, 0.08))):
        a = math.radians(ang)
        g = galho(f"galho{k}", tronco[i], Vector((math.sin(a), math.cos(a) * 0.5, 0.85)), comp, 0.0028, 8)
        b = math.radians(ang + rnd.choice((-35, 35)))
        galho(f"rebento{k}", g[5], Vector((math.sin(b), math.cos(b) * 0.5, 0.95)), comp * 0.45, 0.0016, 6)
    return G.juntar(nome, partes)


def jarra_ramo(nome="MQ_jarra_ramo", h=0.34, pe=0.24, mats=None):
    """Dining table: the tall narrow white vase with one dry branch standing in its mouth. The stem leans and bends, so
    its foot is set `pe` up inside the neck and the branch shifted until the stem crosses the mouth on its axis (the
    first render had the foot on the axis at 0,20 and the stem 2–3 cm off it at the mouth: it came out through the
    shoulder — user 2026-12-08: «o ramo está a entrar pelo meio da jarra e não pela abertura»)."""
    mats = mats or mats_mq()
    j = jarra_alta(nome + "_jarra", h=h, mats=mats)
    r = ramo_seco(nome + "_ramo", mats=mats)
    haste = next(o for o in r.children if o.name.endswith("_haste"))
    pts = [p.co for p in haste.data.splines[0].points]
    alvo, cx, cy = h - pe, 0.0, 0.0
    for a, b in zip(pts, pts[1:]):
        if a.z <= alvo <= b.z:
            t = (alvo - a.z) / (b.z - a.z)
            cx, cy = a.x + t * (b.x - a.x), a.y + t * (b.y - a.y)
            break
    r.location = (-cx, -cy, pe)
    return G.juntar(nome, [j, r])


def limao(nome, mats):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.029, segments=32, ring_count=16)
    o = bpy.context.active_object
    o.name = nome
    for v in o.data.vertices:                         # elongated, with a small nipple at both ends
        x = v.co.x
        v.co.x = x * 1.25 + math.copysign(0.006, x) * (abs(x) / 0.029) ** 10
    bpy.ops.object.shade_smooth()
    M.aplicar(o, mats["limao"])
    return o


def taca_limoes(nome="MQ_taca_limoes", mats=None):
    """Kitchen island: a low white matt bowl Ø 0,24 with three lemons."""
    mats = mats or mats_mq()
    b = taca(nome + "_taca", 0.24, 0.085, mats=mats)
    partes = [b]
    for k, (x, y, z, rz, ry) in enumerate(((-0.035, -0.018, 0.034, 20, 5), (0.036, -0.012, 0.036, -35, -8),
                                           (0.002, 0.034, 0.058, 80, 12))):
        lm = limao(f"{nome}_limao{k}", mats)
        lm.location = (x, y, z)
        lm.rotation_euler = (0, math.radians(ry), math.radians(rz))
        partes.append(lm)
    return G.juntar(nome, partes)


def tabua_carvalho(nome="MQ_tabua", mats=None):
    """Kitchen island: an oak board 0,42 × 0,26 × 0,022 with a short rounded handle, lying flat."""
    mats = mats or mats_mq()
    a = G.prisma_arredondado(nome + "_tabua", 0.42, 0.26, 0.022, 0.03, 0.005)
    h = G.prisma_arredondado(nome + "_pega", 0.12, 0.075, 0.022, 0.035, 0.005)
    h.location.x = 0.25
    for o in (a, h):
        M.aplicar(o, mats["carvalho_tampo"])
    return G.juntar(nome, [a, h])


def livro_foto(nome="MQ_livro_foto", mats=None):
    """Coffee table: one large photo book 0,34 × 0,27 × 0,04, white cloth."""
    mats = mats or mats_mq()
    return D.livro(nome, 0.34, 0.27, 0.04, "capa_branca", mats)


def planta(ativo, nome, altura, mats=None):
    """A CC0 plant scan scaled to `altura`, its pot re-coloured pale cement (T2: «vaso de cimento claro»)."""
    return importar(ativo, nome, altura, cor="#CDC6BA", so="_pot", lo=0.85, hi=1.1)


def vaso_branco(ativo, nome, altura):
    """A CC0 ceramic vase scan re-coloured matt warm white."""
    return importar(ativo, nome, altura, cor="#EEEAE3", lo=0.86, hi=1.06)


# --- hall ------------------------------------------------------------------------------------------------------------

def banco_suspenso(nome="MQ_banco_suspenso", comprimento=0.85, prof=0.40, esp=0.06, base=0.40, mats=None):
    """Floating oak bench (T2 t2_h_banco 0,85 × 0,40, seat 0,46): one 6 cm staved board on concealed steel brackets.
    Origin: floor below it, on the wall plane; forward −y."""
    mats = mats or mats_mq()
    b = G.prisma_arredondado(nome + "_tampo", comprimento, prof, esp, 0.006, 0.005)
    b.location.y = -prof / 2
    b.location.z += base
    M.aplicar(b, mats["carvalho_tampo"])
    return G.juntar(nome, [b])


def espelho_alto(nome="MQ_espelho_alto", largura=0.65, altura=1.30, base=0.65, mats=None):
    """Tall frameless mirror (T2 hall 0,65 × 1,30, from 0,65): 6 mm glass with a polished edge on a dark backer set
    3 cm in, 2 cm off the wall — a shadow line instead of a frame. Origin: floor below, on the wall plane; forward −y."""
    mats = mats or mats_mq()
    partes = []
    V._caixa(partes, nome + "_fundo", largura - 0.06, 0.018, altura - 0.06, 0, -0.009, base + 0.03,
             mats["fundo_escuro"], 0.002)
    V._caixa(partes, nome + "_vidro", largura, 0.006, altura, 0, -0.021, base, mats["espelho"], 0.0025)
    return G.juntar(nome, partes)


# --- bedrooms --------------------------------------------------------------------------------------------------------

def cama_plataforma(nome="MQ_cama", colchao=(1.60, 2.00), topo=0.50, mats=None, lencol="lencol_areia"):
    """Low platform bed in pale oak (T2 q1 1,60 × 2,00 «estrado baixo em carvalho claro»; q2 single 0,90 × 2,00): a
    2,5 cm oak frame 3 cm wider than the mattress all round, on a black plinth set 10 cm in so the bed floats; the
    mattress in a fitted linen sheet, its top at `topo` (0,50). The bedding is separate (decoracao_cq.edredao,
    almofadas_cama), same origin. Origin: floor centre; head +y."""
    mats = mats or mats_mq()
    partes = []
    cw, cl = colchao
    fw, fl = cw + 0.06, cl + 0.06
    plinto_h = 0.07
    q_top = topo - 0.20
    V._caixa(partes, nome + "_plinto", fw - 0.20, fl - 0.20, plinto_h + 0.002, 0, 0, 0, mats["preto"], 0.003)
    e, hq = 0.025, q_top - plinto_h
    for s in (-1, 1):
        V._caixa(partes, f"{nome}_lado{s}", e, fl, hq, s * (fw / 2 - e / 2), 0, plinto_h, mats["carvalho_h"], 0.003)
        V._caixa(partes, f"{nome}_topo{s}", fw - 2 * e, e, hq, 0, s * (fl / 2 - e / 2), plinto_h, mats["carvalho_h"],
                 0.003)
    V._caixa(partes, nome + "_estrado", fw - 2 * e, fl - 2 * e, 0.02, 0, 0, q_top - 0.06, mats["carvalho_h"], 0.002)
    col = G.almofada(nome + "_colchao", cw, cl, 0.22, 0.05, crown=0.008, bulge=0.008, rugas=0.002, res=40, semente=93)
    col.location.z = q_top - 0.02
    M.aplicar(col, mats[lencol]); partes.append(col)
    return G.juntar(nome, partes)


def cabeceira_madeira(nome="MQ_cabeceira_carvalho", largura=0.96, altura=0.70, esp=0.03, mats=None):
    """A low oak headboard board (T2 q2 single bed, our addition: the head is not against a wall). Origin: floor
    centre; the back +y."""
    mats = mats or mats_mq()
    partes = []
    V._caixa(partes, nome + "_painel", largura, esp, altura, 0, 0, 0, mats["carvalho_h"], 0.004)
    return G.juntar(nome, partes)


def almofadas(nome, itens, topo, apoio, mats=None):
    """Bed pillows placed by contact (as decoracao_cq.almofadas_cama), from a list of
    (x, material, width, height, incl °, z-turn °, fullness, leans on: 'cabeceira' or the index of a pillow).
    `topo`: the mattress top; `apoio`: the headboard's front face (y). Origin: bed floor centre; head +y."""
    mats = mats or mats_mq()
    partes, frentes = [], []
    esp, aperto, afundar = 0.03, 0.012, 0.012
    for k, (x, mk, lw, lh, incl_g, rz, cheio, sobre) in enumerate(itens):
        incl = math.radians(incl_g)
        t = esp + 2 * cheio
        dormir = sobre == "cabeceira"
        forma = dict(repuxo=0.065, raio=0.03, perfil=2.4, cair=0.03, vincos=5, vinco_prof=0.006,
                     vinco_base=0.006) if dormir else dict(repuxo=0.06, raio=0.02)
        c = P.almofada_solta(f"{nome}{k}", lw, mats[mk], semente=60 + k, espessura=esp, cheio=cheio, largura=lw,
                             altura=lh, **forma)
        a = apoio if dormir else frentes[sobre]
        recuo = (t / 2) * math.cos(incl) - aperto
        if dormir:
            recuo = max(recuo, (lh / 2) * math.sin(incl) + (esp / 2) * math.cos(incl))
        yc = a - recuo
        c.location = (x, yc, topo + (lh / 2) * math.cos(incl) - afundar)
        c.rotation_euler = (math.radians(90) - incl, 0, math.radians(rz))
        partes.append(c)
        frentes.append(yc - (t / 2) * math.cos(incl))
    return G.juntar(nome, partes)


def gaveta_suspensa(nome="MQ_gaveta_suspensa", largura=0.45, prof=0.40, altura=0.15, base=0.35, mats=None):
    """Floating oak bedside drawer (T2 q1 0,45 × 0,40 × 0,15, top at 0,50): a 2,2 cm top over one drawer whose front
    stops 1,8 cm under it — the finger channel, no handle. Origin: floor below, on the wall plane; forward −y."""
    mats = mats or mats_mq()
    partes = []
    t, canal = 0.022, 0.018
    V._caixa(partes, nome + "_tampo", largura, prof, t, 0, -prof / 2, base + altura - t, mats["carvalho_h"], 0.003)
    V._caixa(partes, nome + "_caixa", largura - 0.004, prof - 0.04, altura - t, 0, -(prof - 0.04) / 2, base,
             mats["carvalho_h"], 0.002)
    V._caixa(partes, nome + "_frente", largura, 0.02, altura - t - canal, 0, -prof + 0.01, base, mats["carvalho_h"], 0.002)
    return G.juntar(nome, partes)


def comoda(nome="MQ_comoda", largura=1.20, prof=0.45, altura=0.75, gavetas=3, mats=None):
    """Low oak chest of drawers with flat fronts (T2 t2_q1_comoda 1,20 × 0,45 × 0,75): three full-width drawers, each
    front stopping 1,8 cm under the next — a finger channel instead of handles — on a recessed oak plinth 6 cm.
    Origin: floor centre; front −y."""
    mats = mats or mats_mq()
    partes = []
    pl, folga, canal = 0.06, 0.003, 0.018
    V._caixa(partes, nome + "_plinto", largura - 0.06, prof - 0.08, pl + 0.002, 0, 0.01, 0, mats["carvalho_h"], 0.003)
    corpo_h = altura - pl
    V._caixa(partes, nome + "_caixa", largura, prof - 0.02, corpo_h, 0, 0.01, pl, mats["carvalho_h"], 0.003)
    gh = (corpo_h - folga) / gavetas
    for i in range(gavetas):
        V._caixa(partes, f"{nome}_gaveta{i}", largura - 2 * folga, 0.02, gh - folga - canal, 0, -prof / 2 + 0.01,
                 pl + folga + i * gh, mats["carvalho_h"], 0.002)
    return G.juntar(nome, partes)


def prateleira(nome="MQ_prateleira", largura=0.50, prof=0.25, esp=0.025, base=1.30, mats=None):
    """A floating oak wall shelf (T2 q2: two, 0,50 × 0,25, at 1,30 and 1,70). Origin: floor below, on the wall plane;
    forward −y."""
    mats = mats or mats_mq()
    b = G.prisma_arredondado(nome + "_tabua", largura, prof, esp, 0.004, 0.003)
    b.location.y = -prof / 2
    b.location.z += base
    M.aplicar(b, mats["carvalho_h"])
    return G.juntar(nome, [b])


# --- balcony ---------------------------------------------------------------------------------------------------------

def mesa_bistro(nome="MQ_mesa_bistro", d=0.60, altura=0.73, mats=None):
    """Round bistro table in black matt metal (T2 varanda Ø 0,60 × 0,73): a 2 cm top with a rolled edge on a slim column
    and a round foot. Origin: floor centre."""
    mats = mats or mats_mq()
    partes = []
    top = G.prisma_arredondado(nome + "_tampo", d, d, 0.02, d / 2, 0.008)
    top.location.z += altura - 0.02
    M.aplicar(top, mats["preto"]); partes.append(top)
    _cilindro(partes, nome + "_aranha", 0.07, 0.012, 0, 0, altura - 0.032, mats["preto"])
    _cilindro(partes, nome + "_coluna", 0.022, altura - 0.05, 0, 0, 0.018, mats["preto"], 0.0)
    pe = G.prisma_arredondado(nome + "_pe", 0.42, 0.42, 0.018, 0.21, 0.006)
    M.aplicar(pe, mats["preto"]); partes.append(pe)
    return G.juntar(nome, partes)


def cadeira_corda(nome="MQ_cadeira_corda", largura=0.52, prof=0.48, altura=0.80, assento=0.44, mats=None):
    """Outdoor chair in black matt metal and natural rope (T2 varanda 0,52 × 0,48 × 0,80): a Ø 18 mm tube frame — legs,
    a seat ring, back uprights raking back — the seat strung front-to-back with rope sagging a little and the back
    wrapped with horizontal rope. Origin: floor centre; front −y."""
    mats = mats or mats_mq()
    partes = []
    r = 0.009
    hw, hd = largura / 2 - r, prof / 2 - r
    a = assento - 0.02
    rake = 0.07

    def tubo(n, pts, rr=r, mat="preto"):
        t = G.tubo(f"{nome}_{n}", [Vector(p) for p in pts], rr, res=4)
        M.aplicar(t, mats[mat]); partes.append(t)
        return t

    for s in (-1, 1):
        tubo(f"perna_f{s}", [(s * hw, -hd, 0.0), (s * hw, -hd, a)])
        tubo(f"perna_t{s}", [(s * hw, hd - 0.02, 0.0), (s * hw, hd, a), (s * hw, hd + rake, altura - r)])
    tubo("aro", [(-hw, -hd, a), (hw, -hd, a), (hw, hd, a), (-hw, hd, a), (-hw, -hd, a)])
    tubo("costas_topo", [(-hw, hd + rake, altura - r), (hw, hd + rake, altura - r)])
    zb = a + 0.08
    yb = hd + rake * (zb - a) / (altura - r - a)
    tubo("costas_base", [(-hw, yb, zb), (hw, yb, zb)])
    # rope: the seat strung front to back, the back wrapped across
    n = int((2 * hw - 0.02) / 0.0125)
    for i in range(n + 1):
        x = -hw + 0.01 + (2 * hw - 0.02) * i / n
        tubo(f"corda_assento{i}", [(x, -hd, a + 0.004), (x, -hd * 0.5, a - 0.006), (x, 0.0, a - 0.010),
                                   (x, hd * 0.5, a - 0.006), (x, hd, a + 0.004)], 0.0055, "corda")
    m = int((altura - r - 0.02 - zb) / 0.0125)
    for i in range(m + 1):
        z = zb + 0.01 + (altura - r - 0.02 - zb) * i / m
        y = hd + rake * (z - a) / (altura - r - a)
        tubo(f"corda_costas{i}", [(-hw, y, z), (0.0, y + 0.012, z), (hw, y, z)], 0.0055, "corda")
    return G.juntar(nome, partes)

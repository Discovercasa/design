"""Senhora da Hora T3 — bedroom 2 (study / guest), bedroom 3 (child), hall and corridor (mobiliario.json t3_proposta,
estilos.json t3). Built-in wardrobes are the apartment model's joinery, not here.
Origins: free-standing pieces at the floor centre of their footprint, front −y; wall pieces (shelves, frames, mirror,
console, ceiling lights) on the wall / ceiling plane, coming forward to −y (down for ceiling pieces)."""
import math
import random

import bmesh
import bpy
from mathutils import Vector, noise

from . import geometria as G
from . import materiais as M
from . import pecas_cq as P
from . import decoracao_cq as D


def _couro(nome, cor):
    """Smooth aniline leather: warm colour with darker creases, a soft satin sheen and a fine grain."""
    m, bsdf = M._novo(nome)
    if bsdf is None:
        return m
    nt = m.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 18.0; nz.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = M._hex(cor)
    h = cor.lstrip("#")
    escuro = "#%02X%02X%02X" % tuple(int(int(h[i:i + 2], 16) * 0.72) for i in (0, 2, 4))
    mix.inputs["B"].default_value = M._hex(escuro)
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.45, 0.75
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.42
    bsdf.inputs["Coat Weight"].default_value = 0.2
    bsdf.inputs["Coat Roughness"].default_value = 0.35
    gr = nt.nodes.new("ShaderNodeTexVoronoi"); gr.inputs["Scale"].default_value = 900.0
    nt.links.new(tc.outputs["Object"], gr.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.12
    bp.inputs["Distance"].default_value = 0.0005
    nt.links.new(gr.outputs["Distance"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def mats_div(mats=None):
    """Materials for bedrooms 2–3, hall and corridor, on top of the living-room and decoration sets."""
    m = mats or D.mats_deco()
    if "carvalho_claro" in m:
        return m
    m.update({
        "veludo_ferrugem": M.veludo("CQ_veludo_ferrugem", "#8A4224", tamanho_m=0.12),
        "carvalho_claro": M.textura("CQ_carvalho_claro", "oak_veneer_01", 1.0, tinta="#C9A57B", rug_mult=0.8,
                                    rug_add=0.15, normal=0.5, variacao=0.08),
        "lacado_creme": M.simples("CQ_lacado_creme", "#E6DCCB", rug=0.45),
        "couro_conhaque": _couro("CQ_couro_conhaque", "#8B4A22"),
        "linho_salva": M.textura("CQ_linho_salva", "rough_linen", 0.6, tinta="#A9B49A", rug_add=0.16, normal=1.1,
                                 sheen=0.5, variacao=0.12, desgaste=0.15),
        "linho_mostarda": M.textura("CQ_linho_mostarda", "rough_linen", 0.6, tinta="#C99A2E", rug_add=0.16, normal=1.2,
                                    sheen=0.4, variacao=0.12),
        "malha_creme": M.boucle("CQ_malha_creme", "#E2D7C6", "#F2EADF", laco_mm=3.0, relevo=0.6),
        "mostarda": M.simples("CQ_mostarda", "#C9962F", rug=0.4),
        "ceramica_ocre": M.textura("CQ_ceramica_ocre", "beige_wall_001", 0.4, tinta="#C08A3E", rug_mult=0.7,
                                   rug_add=0.3, normal=0.5),
        "ceramica_areia": M.textura("CQ_ceramica_areia", "beige_wall_001", 0.4, tinta="#D6C6AE", rug_mult=0.7,
                                    rug_add=0.3, normal=0.4),
        "papel_arroz": M.abajur_linho("CQ_papel_arroz", "#F1E9DA", 0.75),
        "gesso": M.simples("CQ_gesso", "#EFE9DF", rug=0.9),
        "latao_t3": M.metal_escovado("CQ_latao_envelhecido_t3", "#A88B5A", 0.34, 0.5),
        "espelho": M.simples("CQ_espelho", "#EDEDEA", rug=0.015, metal=1.0),
        "preto_mate": M.simples("CQ_preto_mate", "#1E1C1A", rug=0.6),
        "tela_areia": M.textura("CQ_tela_areia", "rough_linen", 0.30, tinta="#CDB9A0", rug_add=0.2, normal=0.8),
        "tela_nogueira": M.textura("CQ_tela_nogueira", "rough_linen", 0.30, tinta="#5E4636", rug_add=0.2, normal=0.8),
        "passe": M.simples("CQ_passe_partout", "#EFE7DA", rug=0.9),
        "papel_desenho": M.simples("CQ_papel_desenho", "#F4EFE6", rug=0.85),
        "grafite": M.simples("CQ_grafite", "#3A3632", rug=0.6),
    })
    for k, c in (("capa_mostarda", "#D4A13C"), ("capa_salva", "#9FAE8E"), ("capa_terracota", "#B4573A"),
                 ("capa_azul", "#8FA9B8"), ("capa_creme", "#EAE0CE")):
        m[k] = M.simples("CQ_" + k, c, rug=0.7)
    return m


# --- helpers ---------------------------------------------------------------------------------------------------------

def _caixa(partes, nome, sx, sy, sz, x, y, z0, mat, r=0.003):
    b = G.prisma_arredondado(nome, sx, sy, sz, r, min(r, sz / 2 * 0.9, sy / 2 * 0.9, sx / 2 * 0.9))
    b.location.x, b.location.y = x, y
    b.location.z += z0
    M.aplicar(b, mat)
    partes.append(b)
    return b


def _perna(partes, nome, x, y, altura, r_pe, r_topo, mat):
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=r_pe, radius2=r_topo, depth=altura, location=(x, y, altura / 2))
    p = bpy.context.active_object
    p.name = nome
    bv = p.modifiers.new("bisel", "BEVEL"); bv.width = 0.002; bv.segments = 2
    bpy.ops.object.shade_smooth()
    M.aplicar(p, mat)
    partes.append(p)
    return p


def _importar_escala(ativo, nome, altura=None, largura=None, cor=None, forca=1.0):
    """Import a local CC0 glTF under one root at its bottom centre, scaled to a target height (or width), recoloured."""
    raiz, malhas = D._importar(ativo, nome)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in malhas for c in o.bound_box]
    if pts:
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        s = 1.0
        if altura:
            s = altura / max(hi.z - lo.z, 1e-6)
        elif largura:
            s = largura / max(hi.x - lo.x, hi.y - lo.y, 1e-6)
        centro = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
        for o in list(raiz.children):
            o.location = (o.location - centro) * s
            o.scale = o.scale * s
    if cor:
        D._tingir(malhas, cor, forca)
    return raiz


def livro_em_pe(nome, altura=0.24, prof=0.17, espessura=0.03, capa="tela_creme", mats=None):
    """A book standing on a shelf, spine to the front (−y). Origin: bottom centre."""
    mats = mats or mats_div()
    partes = []
    _caixa(partes, nome + "_capa", espessura, prof, altura, 0, 0, 0, mats[capa], 0.0015)
    _caixa(partes, nome + "_paginas", espessura - 0.005, prof - 0.004, altura - 0.008, 0, 0.003, 0.004,
           mats["papel"], 0.001)
    return G.juntar(nome, partes)


def livro_de_frente(nome, largura=0.22, altura=0.28, espessura=0.012, capa="capa_mostarda", mats=None):
    """A children's picture book standing with its cover to the front (−y), leaning slightly back. Origin: bottom centre."""
    mats = mats or mats_div()
    partes = []
    _caixa(partes, nome + "_capa", largura, espessura, altura, 0, 0, 0, mats[capa], 0.002)
    for k, (dx, dz, r) in enumerate(((-0.04, 0.55, 0.045), (0.05, 0.35, 0.03))):   # a simple printed shape
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=r, depth=0.001,
                                            location=(dx, -espessura / 2 - 0.0005, altura * dz),
                                            rotation=(math.radians(90), 0, 0))
        f = bpy.context.active_object
        f.name = f"{nome}_figura{k}"
        M.aplicar(f, mats["capa_creme"] if capa != "capa_creme" else mats["capa_terracota"])
        partes.append(f)
    r = G.juntar(nome, partes)
    return r


# --- art ---------------------------------------------------------------------------------------------------------------

ARTE_EXTRA = {}     # other styles register their art here: tipo → function(nome, largura, altura) (pecas_mq: b&w photos)


def _arte(nome, tipo, largura, altura):
    """Our own art for the frames, drawn in the shader on the panel's object coordinates (x across, z up):
    'monotipia' overlapping sand / ochre stains on cream paper; 'aguarela' soft sage and mustard washes on white
    paper; 'arco' an organic arch in ochre with a rust inner band on a lime ground, plaster relief."""
    if tipo in ARTE_EXTRA:
        return ARTE_EXTRA[tipo](nome, largura, altura)
    m, bsdf = M._novo(nome)
    if bsdf is None:
        return m
    nt = m.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    bsdf.inputs["Roughness"].default_value = 0.92

    def mistura(fac, a, b):
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
        nt.links.new(fac, mx.inputs["Factor"])
        if isinstance(a, str):
            mx.inputs["A"].default_value = M._hex(a)
        else:
            nt.links.new(a, mx.inputs["A"])
        mx.inputs["B"].default_value = M._hex(b)
        return mx.outputs["Result"]

    def mancha(escala, lo, hi, semente):
        mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (semente, semente * 0.7, 0)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = escala
        nz.inputs["Detail"].default_value = 6; nz.inputs["Roughness"].default_value = 0.6
        nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = lo, hi
        nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
        return mr.outputs["Result"]

    if tipo == "monotipia":
        cor = mistura(mancha(2.2, 0.48, 0.56, 1.3), "#EEE6D8", "#CDB592")
        cor = mistura(mancha(3.0, 0.55, 0.62, 4.1), cor, "#B98A55")
        cor = mistura(mancha(1.6, 0.60, 0.64, 7.7), cor, "#9E6E44")
        rel = mancha(40.0, 0.3, 0.7, 2.0)
    elif tipo == "aguarela":
        cor = mistura(mancha(2.6, 0.44, 0.56, 3.3), "#F4EFE6", "#A9B896")
        cor = mistura(mancha(3.4, 0.52, 0.60, 9.1), cor, "#D9A441")
        cor = mistura(mancha(4.6, 0.56, 0.63, 5.5), cor, "#7E8F6E")
        cor = mistura(mancha(7.0, 0.60, 0.66, 2.9), cor, "#5E6B52")
        rel = mancha(60.0, 0.4, 0.6, 1.0)
    else:   # arco
        cx = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(sep.outputs["X"], cx.inputs["X"])
        sz = nt.nodes.new("ShaderNodeMath"); sz.operation = "ADD"; sz.inputs[1].default_value = altura * 0.22
        nt.links.new(sep.outputs["Z"], sz.inputs[0])
        nt.links.new(sz.outputs["Value"], cx.inputs["Y"])
        ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"
        nt.links.new(cx.outputs["Vector"], ln.inputs[0])
        w = nt.nodes.new("ShaderNodeTexNoise"); w.inputs["Scale"].default_value = 6.0
        nt.links.new(tc.outputs["Object"], w.inputs["Vector"])
        rr = nt.nodes.new("ShaderNodeMath"); rr.operation = "MULTIPLY_ADD"; rr.inputs[1].default_value = 0.04
        nt.links.new(w.outputs["Fac"], rr.inputs[0]); nt.links.new(ln.outputs["Value"], rr.inputs[2])

        def anel(r0, r1):
            a = nt.nodes.new("ShaderNodeMapRange"); a.inputs["From Min"].default_value = r0 - 0.008
            a.inputs["From Max"].default_value = r0 + 0.008
            nt.links.new(rr.outputs["Value"], a.inputs["Value"])
            b = nt.nodes.new("ShaderNodeMapRange"); b.inputs["From Min"].default_value = r1 - 0.008
            b.inputs["From Max"].default_value = r1 + 0.008
            b.inputs["To Min"].default_value, b.inputs["To Max"].default_value = 1.0, 0.0
            nt.links.new(rr.outputs["Value"], b.inputs["Value"])
            mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"
            nt.links.new(a.outputs["Result"], mm.inputs[0]); nt.links.new(b.outputs["Result"], mm.inputs[1])
            return mm.outputs["Value"]

        r = largura * 0.42
        cima = nt.nodes.new("ShaderNodeMapRange")                # an arch: the ring's upper half only
        cima.inputs["From Min"].default_value, cima.inputs["From Max"].default_value = -0.01, 0.01
        nt.links.new(sz.outputs["Value"], cima.inputs["Value"])

        def arco(r0, r1):
            mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"
            nt.links.new(anel(r0, r1), mm.inputs[0]); nt.links.new(cima.outputs["Result"], mm.inputs[1])
            return mm.outputs["Value"]

        cor = mistura(mancha(2.0, 0.45, 0.6, 2.2), "#E6DDCF", "#DCD0BE")
        cor = mistura(arco(r * 0.62, r), cor, "#C08A3E")
        cor = mistura(arco(0.0, r * 0.62), cor, "#A2502F")
        rel = mancha(14.0, 0.3, 0.7, 6.0)
    nt.links.new(cor, bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35 if tipo == "arco" else 0.15
    bp.inputs["Distance"].default_value = 0.002
    nt.links.new(rel, bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def quadro_moldura(nome="CQ_quadro", largura=0.90, altura=0.70, arte="monotipia", moldura="carvalho_claro",
                   passe=0.07, caixa=False, mats=None):
    """A framed work, hung on the wall: a thin moulding 2 cm wide (a 5 cm deep box frame with `caixa`), a cream
    passe-partout `passe` wide (none on a box-framed canvas) and our art panel. Origin: bottom centre on the wall plane
    (y = 0); the frame comes forward to −y."""
    mats = mats or mats_div()
    partes = []
    f, prof = 0.02, (0.05 if caixa else 0.03)
    mf = mats[moldura]
    _caixa(partes, nome + "_topo", largura, prof, f, 0, -prof / 2, altura - f, mf, 0.002)
    _caixa(partes, nome + "_base", largura, prof, f, 0, -prof / 2, 0, mf, 0.002)
    for s in (-1, 1):
        _caixa(partes, f"{nome}_lado{s}", f, prof, altura - 2 * f, s * (largura / 2 - f / 2), -prof / 2, f, mf, 0.002)
    _caixa(partes, nome + "_fundo", largura - 2 * f, 0.004, altura - 2 * f, 0, -0.004, f, mats["passe"], 0.001)
    p = 0.0 if caixa else passe
    a = _caixa(partes, nome + "_arte", largura - 2 * f - 2 * p, 0.006, altura - 2 * f - 2 * p, 0,
               -(0.012 if not caixa else prof - 0.012), f + p, _arte(nome + "_pintura", arte, largura, altura), 0.001)
    return G.juntar(nome, partes)


# --- bedroom 2: study / guest room -------------------------------------------------------------------------------------

def estante_aberta(nome="CQ_estante", largura=1.20, prof=0.38, altura=2.00, prateleiras=5, mats=None, decor=True):
    """Open walnut bookcase (T3 p_q2_estante 1,20 × 0,38 × 2,00): 2,5 cm sides, top and shelves, a back panel, a warm LED
    line under the top board; with decor: books in vertical and horizontal groups (cream, sand, rust, walnut spines),
    three matt ceramics, a walnut box, about a third of the shelf space left empty. Origin: floor centre, back +y."""
    mats = mats or mats_div()
    partes = []
    t, hw = 0.025, largura / 2
    N = mats["nogueira_macica"]
    for s in (-1, 1):
        _caixa(partes, f"{nome}_lado{s}", t, prof, altura, s * (hw - t / 2), 0, 0, N)
    _caixa(partes, nome + "_costas", largura - 2 * t, 0.01, altura - 0.06, 0, prof / 2 - 0.005, 0.03, N)
    _caixa(partes, nome + "_rodape", largura - 2 * t, 0.02, 0.06, 0, -prof / 2 + 0.03, 0, N)
    passo = (altura - 0.06 - t) / prateleiras
    zs = [0.06 + i * passo for i in range(prateleiras)] + [altura - t]
    for i, z in enumerate(zs):
        _caixa(partes, f"{nome}_prateleira{i}", largura - 2 * t, prof - 0.012, t, 0, -0.006, z, N)
    led = G.prisma_arredondado(nome + "_led", largura - 0.1, 0.008, 0.004, 0.002, 0.001)
    led.location.y = -prof / 2 + 0.03
    led.location.z += altura - t - 0.006
    M.aplicar(led, mats["led_quente"]); partes.append(led)
    partes.append(P._luz(nome + "_luz_led", "AREA", 6, (0, -prof / 2 + 0.05, altura - t - 0.01),
                         (largura - 0.12, 0.02)))
    raiz = G.juntar(nome, partes)
    if not decor:
        return raiz
    rnd = random.Random(5)
    capas = ("tela_creme", "tela_areia", "tela_ferrugem", "tela_nogueira")
    w_util = largura - 2 * t
    planos = [("pe", 0.55), ("vazio", 0), ("ceramica", 0)], [("deitado", 0.4), ("caixa", 0)], \
        [("ceramica2", 0), ("pe", 0.45)], [("pe", 0.35), ("ceramica3", 0)], [("vazio", 0), ("deitado", 0.35)]
    for i, plano in enumerate(planos):
        z = zs[i] + t
        x = -w_util / 2 + 0.03
        for tipo, frac in plano:
            if tipo == "pe":
                n = int(w_util * frac / 0.032)
                for k in range(n):
                    h = rnd.uniform(0.20, 0.28)
                    e = rnd.uniform(0.022, 0.04)
                    lv = livro_em_pe(f"{nome}_livro{i}_{k}", h, rnd.uniform(0.15, 0.19), e, rnd.choice(capas), mats)
                    lv.parent = raiz
                    lv.location = (x + e / 2, -0.02, z)
                    x += e + 0.001
                x += 0.05
            elif tipo == "deitado":
                for k in range(4):
                    e = rnd.uniform(0.025, 0.035)
                    lv = D.livro(f"{nome}_pilha{i}_{k}", rnd.uniform(0.22, 0.26), rnd.uniform(0.16, 0.19), e,
                                 rnd.choice(("tela_creme", "tela_ferrugem")), mats)
                    lv.parent = raiz
                    lv.location = (x + 0.13, -0.03, z + k * 0.033)
                    lv.rotation_euler.z = math.radians(rnd.uniform(-4, 4))
                x += 0.32
            elif tipo == "caixa":
                cx = G.prisma_arredondado(f"{nome}_caixa{i}", 0.22, 0.16, 0.10, 0.006, 0.004)
                cx.parent = raiz
                cx.location.x, cx.location.y = x + 0.12, -0.03
                cx.location.z += z
                M.aplicar(cx, mats["nogueira_macica"])
                x += 0.28
            elif tipo.startswith("ceramica"):
                ativo, h, cor = {"ceramica": ("ceramic_vase_01", 0.24, "#CDB9A0"),
                                 "ceramica2": ("ceramic_vase_03", 0.18, "#B87A4B"),
                                 "ceramica3": ("ceramic_vase_04", 0.20, "#E3D6C0")}[tipo]
                v = _importar_escala(ativo, f"{nome}_{tipo}", altura=h, cor=cor, forca=0.85)
                v.parent = raiz
                v.location = (x + 0.08, -0.02, z)
                x += 0.20
            else:
                x += 0.25
    return raiz


def secretaria(nome="CQ_secretaria", largura=1.85, prof=0.65, altura=0.75, madeira="nogueira_macica", mats=None):
    """Desk (T3 p_q2_secretaria 1,85 × 0,65 × 0,75 in solid walnut; p_q3 1,40 × 0,60 × 0,72 in light oak): a 3 cm top
    with softened edges, a slim drawer box under it (a finger pull, no handle), four round tapered legs set in 5 cm.
    Origin: floor centre; front −y (the sitter's side)."""
    mats = mats or mats_div()
    partes = []
    W_ = mats[madeira]
    _caixa(partes, nome + "_tampo", largura, prof, 0.03, 0, 0, altura - 0.03, W_, 0.006)
    _caixa(partes, nome + "_gaveteiro", largura * 0.42, prof - 0.12, 0.07, 0, 0.02, altura - 0.10, W_)
    _caixa(partes, nome + "_frente_gaveta", largura * 0.42 - 0.006, 0.018, 0.055, 0, -(prof - 0.12) / 2 + 0.02 - 0.009,
           altura - 0.10, W_)
    for sx in (-1, 1):
        for sy in (-1, 1):
            _perna(partes, f"{nome}_perna{sx}{sy}", sx * (largura / 2 - 0.06), sy * (prof / 2 - 0.06), altura - 0.03,
                   0.013, 0.02, W_)
    return G.juntar(nome, partes)


def candeeiro_secretaria(nome="CQ_candeeiro_secretaria", altura=0.45, articulado=False, cor="latao_t3", mats=None):
    """Desk lamp: a weighted round base, a stem and a dome shade over the work (2700 K). Brushed brass with a curved
    arm (T3 q2); with `articulado`, a jointed arm and a cone shade, in mustard (T3 q3). Origin: base centre; it reaches
    towards −y."""
    mats = mats or mats_div()
    m = mats[cor]
    partes = []
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.07, depth=0.02, location=(0, 0, 0.01))
    b = bpy.context.active_object; b.name = nome + "_base"
    bv = b.modifiers.new("bisel", "BEVEL"); bv.width = 0.006; bv.segments = 3
    bpy.ops.object.shade_smooth(); M.aplicar(b, m); partes.append(b)
    if articulado:
        j1, j2 = Vector((0, 0.01, 0.02)), Vector((0, 0.04, altura * 0.62))
        topo = Vector((0, -0.16, altura * 0.92))
        pts = [j1, j2, topo]
    else:
        pts = [Vector((0, 0.0, 0.02)), Vector((0, 0.0, altura * 0.8))]
        for i in range(1, 9):
            a = (math.pi / 2) * i / 8
            pts.append(Vector((0, -0.10 * (1 - math.cos(a)), altura * 0.8 + 0.10 * math.sin(a) * 0.6)))
        topo = pts[-1]
    braco = G.tubo(nome + "_braco", pts, 0.006, res=4)
    M.aplicar(braco, m); partes.append(braco)
    for k, pj in enumerate(pts[1:-1] if articulado else []):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.012, location=pj)
        jj = bpy.context.active_object; jj.name = f"{nome}_junta{k}"
        bpy.ops.object.shade_smooth(); M.aplicar(jj, m); partes.append(jj)
    rr = 0.07 if not articulado else 0.065
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=rr, radius2=0.018, depth=0.09 if articulado else 0.07,
                                    location=(topo.x, topo.y - (0.02 if articulado else 0.0), topo.z - 0.035),
                                    end_fill_type="NOTHING")
    ab = bpy.context.active_object; ab.name = nome + "_abajur"
    if articulado:
        ab.rotation_euler.x = math.radians(-25)
    s = ab.modifiers.new("espessura", "SOLIDIFY"); s.thickness = 0.0015
    bpy.ops.object.shade_smooth(); M.aplicar(ab, m); partes.append(ab)
    partes.append(P._luz(nome + "_lampada", "SPOT", 8, (topo.x, topo.y, topo.z - 0.06), 0.01))
    partes[-1].data.spot_size = math.radians(110)
    return G.juntar(nome, partes)


def cadeira_trabalho(nome="CQ_cadeira_trabalho", mats=None):
    """Low-back work chair (T3 p_q2_cadeira 0,56 × 0,58 × 0,88): a five-star base in walnut on soft black castors, a
    gas column, a cognac leather seat cushion and a low curved walnut back with a leather pad. Origin: floor centre;
    front −y."""
    mats = mats or mats_div()
    partes = []
    Nw, C = mats["nogueira_macica"], mats["couro_conhaque"]
    for k in range(5):
        a = math.radians(90 + 72 * k)
        p0, p1 = Vector((0, 0, 0.09)), Vector((0.27 * math.cos(a), 0.27 * math.sin(a), 0.07))
        br = G.tubo(f"{nome}_estrela{k}", [p0, p1], 0.016, res=4)
        M.aplicar(br, Nw); partes.append(br)
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.025, depth=0.022, location=(p1.x, p1.y, 0.025),
                                            rotation=(0, math.radians(90), a))
        rd = bpy.context.active_object; rd.name = f"{nome}_rodizio{k}"
        bpy.ops.object.shade_smooth(); M.aplicar(rd, mats["preto_mate"]); partes.append(rd)
    col = G.tubo(nome + "_coluna", [Vector((0, 0, 0.09)), Vector((0, 0, 0.40))], 0.022, res=6)
    M.aplicar(col, mats["preto_mate"]); partes.append(col)
    _caixa(partes, nome + "_base_assento", 0.40, 0.38, 0.025, 0, 0.01, 0.40, Nw, 0.02)
    seat = G.almofada(nome + "_assento", 0.50, 0.46, 0.07, 0.03, crown=0.012, bulge=0.006, rugas=0.002, res=30,
                      semente=31)
    seat.location = (0, -0.01, 0.425)
    M.aplicar(seat, C); partes.append(seat)
    costas = P._banda_costas(nome + "_costas", 0.24, 0.24, 0.24 - 0.24 - 0.0, 0.84, (0.17, 0.11), (0.05, 0.04),
                             math.radians(30), expo=2.4, e_planta=2.0)
    costas.location.y = 0.0
    M.aplicar(costas, Nw); partes.append(costas)
    almof = P._banda_costas(nome + "_encosto", 0.215, 0.215, 0.0, 0.82, (0.12, 0.08), (0.03, 0.025),
                            math.radians(40), expo=2.4, e_planta=2.0)
    M.aplicar(almof, C); partes.append(almof)
    for s in (-1, 1):
        sp = G.tubo(f"{nome}_suporte{s}", [Vector((s * 0.15, 0.17, 0.42)), Vector((s * 0.17, 0.19, 0.70))], 0.012,
                    res=4)
        M.aplicar(sp, Nw); partes.append(sp)
    return G.juntar(nome, partes)


SOLTAS_Q2 = [(-0.60, "linho", (0.50, 0.50), 5, False), (0.62, "linho", (0.50, 0.50), -5, False),
             (-0.38, "boucle_creme", (0.42, 0.42), -3, True)]


def tapete_padrao(nome="CQ_tapete_padrao", largura=1.65, prof=0.60, padrao="losangos", d=None, mats=None):
    """Wool rug with a quiet pattern, 12 mm: 'losangos' (T3 q2 1,65 × 0,60, cream with a terracotta diamond band),
    'pintas' round (T3 q3 Ø 1,30 with `d`, cream with terracotta dots) or 'riscas' (the corridor runner 2,85 × 0,60, wool
    and jute, terracotta stripes near both edges). Origin: floor centre."""
    mats = mats or mats_div()
    m, bsdf = M._novo(f"CQ_la_{padrao}")
    if bsdf is not None:
        nt = m.node_tree
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
        base = {"riscas": "#DDD0BA", "pintas": "#E2D6C3"}.get(padrao, "#E6DCCB")
        if padrao == "losangos":
            ax = nt.nodes.new("ShaderNodeMath"); ax.operation = "ABSOLUTE"
            nt.links.new(sep.outputs["Y"], ax.inputs[0])
            mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "PINGPONG"; mx.inputs[1].default_value = 0.08
            nt.links.new(sep.outputs["X"], mx.inputs[0])
            sm = nt.nodes.new("ShaderNodeMath"); sm.operation = "ADD"
            nt.links.new(ax.outputs["Value"], sm.inputs[0]); nt.links.new(mx.outputs["Value"], sm.inputs[1])
            fac = nt.nodes.new("ShaderNodeMapRange")
            fac.inputs["From Min"].default_value, fac.inputs["From Max"].default_value = 0.085, 0.075
            nt.links.new(sm.outputs["Value"], fac.inputs["Value"])
            mk = fac.outputs["Result"]
        elif padrao == "pintas":
            vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 7.0
            vo.inputs["Randomness"].default_value = 0.8
            nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
            fac = nt.nodes.new("ShaderNodeMapRange")
            fac.inputs["From Min"].default_value, fac.inputs["From Max"].default_value = 0.24, 0.21
            nt.links.new(vo.outputs["Distance"], fac.inputs["Value"])
            mk = fac.outputs["Result"]
        else:
            ax = nt.nodes.new("ShaderNodeMath"); ax.operation = "ABSOLUTE"
            nt.links.new(sep.outputs["Y"], ax.inputs[0])
            a1 = nt.nodes.new("ShaderNodeMapRange")
            a1.inputs["From Min"].default_value, a1.inputs["From Max"].default_value = 0.215, 0.22
            nt.links.new(ax.outputs["Value"], a1.inputs["Value"])
            a2 = nt.nodes.new("ShaderNodeMapRange")
            a2.inputs["From Min"].default_value, a2.inputs["From Max"].default_value = 0.245, 0.24
            nt.links.new(ax.outputs["Value"], a2.inputs["Value"])
            mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"
            nt.links.new(a1.outputs["Result"], mm.inputs[0]); nt.links.new(a2.outputs["Result"], mm.inputs[1])
            mk = mm.outputs["Value"]
        mxc = nt.nodes.new("ShaderNodeMix"); mxc.data_type = "RGBA"
        mxc.inputs["A"].default_value = M._hex(base); mxc.inputs["B"].default_value = M._hex("#B4573A")
        nt.links.new(mk, mxc.inputs["Factor"])
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 500.0
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        ov = nt.nodes.new("ShaderNodeMix"); ov.data_type, ov.blend_type = "RGBA", "OVERLAY"
        ov.inputs["Factor"].default_value = 0.25
        nt.links.new(mxc.outputs["Result"], ov.inputs["A"]); nt.links.new(nz.outputs["Fac"], ov.inputs["B"])
        nt.links.new(ov.outputs["Result"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.95
        bsdf.inputs["Sheen Weight"].default_value = 0.5
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.5
        bp.inputs["Distance"].default_value = 0.002
        nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    if d:
        bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=d / 2, depth=0.012, location=(0, 0, 0.006))
        t = bpy.context.active_object
        t.name = nome
        bv = t.modifiers.new("bisel", "BEVEL"); bv.width = 0.004; bv.segments = 3
        bpy.ops.object.shade_smooth()
    else:
        t = G.prisma_arredondado(nome, largura, prof, 0.012, 0.01, 0.004)
    M.aplicar(t, m)
    return G.juntar(nome + "_raiz", [t])


# --- bedroom 3: child --------------------------------------------------------------------------------------------------

def cama_solteiro(nome="CQ_cama_solteiro", colchao=(0.90, 2.00), mats=None):
    """Single bed in light oak with a big drawer (T3 p_q3_cama 0,90 × 2,00): an oak box base 0,95 × 2,06 × 0,28 whose
    open long side (−x) carries the drawer front with a finger pull, a 0,18 mattress (top 0,46) and a low oak headboard
    0,70 high at the head (+y). Origin: floor centre; head +y."""
    mats = mats or mats_div()
    partes = []
    cw, cl = colchao
    Ow = mats["carvalho_claro"]
    _caixa(partes, nome + "_caixa", cw + 0.05, cl + 0.06, 0.26, 0, 0, 0.02, Ow, 0.006)
    _caixa(partes, nome + "_rodape", cw - 0.05, cl - 0.04, 0.02, 0, 0, 0, mats["carvalho_escuro"], 0.003)
    _caixa(partes, nome + "_gavetao", 0.02, cl - 0.30, 0.18, -(cw + 0.05) / 2 - 0.009, 0, 0.05, Ow, 0.003)
    _caixa(partes, nome + "_puxador", 0.012, 0.16, 0.018, -(cw + 0.05) / 2 - 0.02, 0, 0.20, mats["sombra_nicho"]
           if "sombra_nicho" in mats else mats["preto_mate"], 0.003)
    _caixa(partes, nome + "_cabeceira", cw + 0.05, 0.03, 0.70, 0, cl / 2 + 0.03 + 0.015, 0, Ow, 0.008)
    col = G.almofada(nome + "_colchao", cw, cl, 0.18, 0.04, crown=0.008, bulge=0.008, rugas=0.002, res=34, semente=93)
    col.location.z = 0.28
    M.aplicar(col, mats["lencol"]); partes.append(col)
    return G.juntar(nome, partes)


def peluche_coelho(nome="CQ_peluche_coelho", altura=0.26, mats=None):
    """A knitted cream bunny, sitting (≈ 0,26): round body, head, long soft ears, small feet and two dark bead eyes.
    Origin: bottom centre; it looks towards −y."""
    mats = mats or mats_div()
    partes = []
    k = altura / 0.26

    def bola(n, r, loc, esc=(1, 1, 1), mat="malha_creme"):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r * k, segments=32, ring_count=16, location=Vector(loc) * k)
        o = bpy.context.active_object; o.name = f"{nome}_{n}"; o.scale = esc
        bpy.ops.object.shade_smooth(); M.aplicar(o, mats[mat]); partes.append(o)
        return o

    bola("corpo", 0.065, (0, 0, 0.065), (1.0, 0.9, 1.05))
    bola("cabeca", 0.05, (0, -0.01, 0.16))
    for s in (-1, 1):
        o = bola(f"orelha{s}", 0.022, (s * 0.022, 0.0, 0.235), (0.6, 0.35, 2.2))
        o.rotation_euler.y = math.radians(s * 12)
        bola(f"pe{s}", 0.022, (s * 0.035, -0.05, 0.015), (1.0, 1.5, 0.7))
        bola(f"olho{s}", 0.005, (s * 0.018, -0.056, 0.17), mat="preto_mate")
    return G.juntar(nome, partes)


def movel_cubos(nome="CQ_movel_cubos", colunas=3, linhas=2, prof=0.40, altura=0.75, largura=1.20, mats=None,
                cestos=True):
    """Low storage unit in light oak cubes (T3 p_q3_arrumacao 1,20 × 0,40 × 0,75): 2 cm boards in a grid, on a recessed
    plinth; natural-fibre baskets with toys in the lower row (`cestos`). Origin: floor centre; front −y."""
    mats = mats or mats_div()
    partes = []
    Ow, t = mats["carvalho_claro"], 0.02
    z0 = 0.05
    _caixa(partes, nome + "_rodape", largura - 0.04, prof - 0.06, z0, 0, 0, 0, mats["carvalho_escuro"])
    h = altura - z0
    for i in range(colunas + 1):
        x = -largura / 2 + t / 2 + i * (largura - t) / colunas
        _caixa(partes, f"{nome}_vertical{i}", t, prof, h, x, 0, z0, Ow)
    for j in range(linhas + 1):
        z = z0 + j * (h - t) / linhas
        _caixa(partes, f"{nome}_horizontal{j}", largura, prof, t, 0, 0, z, Ow)
    _caixa(partes, nome + "_costas", largura - 2 * t, 0.006, h - 2 * t, 0, prof / 2 - 0.003, z0 + t, Ow)
    raiz = G.juntar(nome, partes)
    if cestos:
        cw = (largura - t) / colunas - t
        for i in range(colunas):
            x = -largura / 2 + t + cw / 2 + i * (cw + t)
            c = _importar_escala("wicker_basket_02", f"{nome}_cesto{i}", largura=cw - 0.03)
            c.parent = raiz
            c.location = (x, -0.01, z0 + t)
    return raiz


def prateleiras_livros(nome="CQ_prateleiras", largura=1.10, prof=0.12, niveis=(0.0, 0.40), mats=None, decor=True):
    """Picture-ledge shelves in light oak for books shown cover-out (T3 p_q3_prateleiras 1,10, from 1,20 to 1,60): each a
    12 cm board with a 3 cm front lip; five children's books and a small wooden peg figure. Origin: the lower shelf's
    bottom centre on the wall plane (place it at z 1,20); the shelves come forward to −y."""
    mats = mats or mats_div()
    partes = []
    Ow = mats["carvalho_claro"]
    for k, z in enumerate(niveis):
        _caixa(partes, f"{nome}_tabua{k}", largura, prof, 0.018, 0, -prof / 2, z, Ow)
        _caixa(partes, f"{nome}_aba{k}", largura, 0.012, 0.035, 0, -prof + 0.006, z, Ow)
    raiz = G.juntar(nome, partes)
    if decor:
        capas = ("capa_mostarda", "capa_salva", "capa_terracota", "capa_azul", "capa_creme")
        pos = ((-0.38, 0), (-0.12, 0), (0.30, 0), (-0.25, 1), (0.10, 1))
        for i, ((x, n), capa) in enumerate(zip(pos, capas)):
            lv = livro_de_frente(f"{nome}_livro{i}", 0.20 + 0.03 * (i % 2), 0.24 + 0.03 * (i % 3), 0.012, capa, mats)
            lv.parent = raiz
            lv.location = (x, -prof + 0.03, niveis[n] + 0.018)
            lv.rotation_euler.x = math.radians(-8)
        fig = []
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.018, depth=0.05, location=(0.42, -0.06, niveis[1] + 0.043))
        fig.append(bpy.context.active_object)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.016, location=(0.42, -0.06, niveis[1] + 0.083))
        fig.append(bpy.context.active_object)
        for o in fig:
            o.name = nome + "_figura_" + o.name
            bpy.ops.object.shade_smooth()
            M.aplicar(o, Ow)
            o.parent = raiz
    return raiz


def cadeira_estudo(nome="CQ_cadeira_estudo", mats=None):
    """Child's study chair in light oak with a mustard upholstered seat (T3 p_q3_cadeira 0,45 × 0,50 × 0,85, seat
    0,45): round tapered legs, a seat frame, two back posts with a curved top rail and a slim middle rail. Origin: floor
    centre; front −y."""
    mats = mats or mats_div()
    partes = []
    Ow = mats["carvalho_claro"]
    for sx in (-1, 1):
        _perna(partes, f"{nome}_perna_f{sx}", sx * 0.18, -0.20, 0.42, 0.012, 0.016, Ow)
        _perna(partes, f"{nome}_poste{sx}", sx * 0.18, 0.20, 0.85, 0.012, 0.015, Ow)
    _caixa(partes, nome + "_aro", 0.40, 0.44, 0.03, 0, 0, 0.39, Ow, 0.006)
    seat = G.almofada(nome + "_assento", 0.42, 0.44, 0.045, 0.018, crown=0.01, bulge=0.004, rugas=0.0015, res=26,
                      semente=41)
    seat.location.z = 0.415
    M.aplicar(seat, mats["linho_mostarda"]); partes.append(seat)
    for k, (z, h) in enumerate(((0.74, 0.08), (0.58, 0.035))):
        pts = [Vector((-0.18 + 0.36 * i / 16, 0.20 + 0.035 * math.sin(math.pi * i / 16), z)) for i in range(17)]
        perfil = G.perfil_retangulo_arredondado(f"{nome}_perfil{k}", 0.018, h, 0.008)
        tr = G.tubo(f"{nome}_travessa{k}", pts, 0.01, perfil=perfil)
        M.aplicar(tr, Ow); partes.append(tr)
    return G.juntar(nome, partes)


# --- hall and corridor -------------------------------------------------------------------------------------------------

def consola_suspensa(nome="CQ_consola", largura=0.75, prof=0.35, altura=0.14, base=0.72, mats=None):
    """Wall-hung walnut console with a honed travertine top and a warm LED line underneath (T3 p_h_consola 0,75 × 0,35,
    from 0,72 to 0,86). Origin: floor, centred, on the wall plane; it comes forward to −y."""
    mats = mats or mats_div()
    partes = []
    _caixa(partes, nome + "_caixa", largura, prof - 0.01, altura - 0.02, 0, -(prof - 0.01) / 2, base,
           mats["nogueira_macica"], 0.004)
    _caixa(partes, nome + "_tampo", largura + 0.01, prof + 0.005, 0.02, 0, -(prof + 0.005) / 2, base + altura - 0.02,
           mats["travertino"], 0.004)
    led = G.prisma_arredondado(nome + "_led", largura - 0.1, 0.008, 0.004, 0.002, 0.001)
    led.location.y = -prof + 0.05
    led.location.z += base - 0.004
    M.aplicar(led, mats["led_quente"]); partes.append(led)
    partes.append(P._luz(nome + "_luz_led", "AREA", 10, (0, -prof + 0.05, base - 0.008), (largura - 0.12, 0.02)))
    return G.juntar(nome, partes)


def espelho_redondo(nome="CQ_espelho_redondo", d=0.70, base=1.05, mats=None):
    """Round mirror Ø 0,70 in a fine aged-brass ring (T3 p_h_espelho). Origin: floor, centred, on the wall plane."""
    mats = mats or mats_div()
    partes = []
    zc = base + d / 2
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=d / 2 - 0.006, depth=0.005, location=(0, -0.012, zc),
                                        rotation=(math.radians(90), 0, 0))
    v = bpy.context.active_object; v.name = nome + "_vidro"
    M.aplicar(v, mats["espelho"]); partes.append(v)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=d / 2 - 0.04, depth=0.01, location=(0, -0.005, zc),
                                        rotation=(math.radians(90), 0, 0))
    f = bpy.context.active_object; f.name = nome + "_fundo"
    M.aplicar(f, mats["preto_mate"]); partes.append(f)
    bpy.ops.mesh.primitive_torus_add(major_radius=d / 2 - 0.003, minor_radius=0.006, major_segments=128,
                                     minor_segments=12, location=(0, -0.013, zc), rotation=(math.radians(90), 0, 0))
    a = bpy.context.active_object; a.name = nome + "_aro"
    bpy.ops.object.shade_smooth(); M.aplicar(a, mats["latao_t3"]); partes.append(a)
    return G.juntar(nome, partes)


def taca_pedra(nome="CQ_taca_pedra", d=0.15, mats=None):
    """A small honed travertine bowl Ø 0,15 × 0,05 for keys (T3 hall)."""
    mats = mats or mats_div()
    bpy.ops.mesh.primitive_uv_sphere_add(radius=d / 2, segments=48, ring_count=24, location=(0, 0, 0))
    t = bpy.context.active_object
    t.name = nome
    bm = bmesh.new(); bm.from_mesh(t.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > -d / 2 + 0.05], context="VERTS")
    bm.to_mesh(t.data); bm.free()
    for v in t.data.vertices:
        v.co.z *= 0.9
    t.location.z = d / 2 * 0.9
    s = t.modifiers.new("parede", "SOLIDIFY"); s.thickness = 0.008
    bpy.ops.object.shade_smooth()
    M.aplicar(t, mats["travertino"])
    return G.juntar(nome + "_raiz", [t])


def ramos_oliveira(nome="CQ_ramos_oliveira", n=5, altura=0.55, semente=4, mats=None):
    """A loose bunch of dry olive twigs (≈ `altura` above the vase mouth): thin bent stems fanning out, narrow silvery
    leaves in pairs along them. Origin: where the stems meet (put it in the vase's mouth)."""
    mats = mats or mats_div()
    rnd = random.Random(semente)
    bm = bmesh.new()
    partes = []
    for k in range(n):
        a = 2 * math.pi * k / n + rnd.uniform(-0.3, 0.3)
        incl = rnd.uniform(0.15, 0.45)
        h = altura * rnd.uniform(0.75, 1.05)
        pts = []
        for i in range(9):
            s = i / 8
            r = math.sin(incl) * h * s ** 1.3
            pts.append(Vector((r * math.cos(a) + 0.01 * math.sin(s * 9 + k), r * math.sin(a), math.cos(incl) * h * s)))
        haste = G.tubo(f"{nome}_haste{k}", pts, 0.0025, res=2)
        M.aplicar(haste, mats["ramo"]); partes.append(haste)
        for i in range(3, 9):
            p = pts[i] if i < len(pts) else pts[-1]
            for lado in (-1, 1):
                bpy.ops.mesh.primitive_uv_sphere_add(radius=0.022, segments=8, ring_count=4,
                                                     location=p + Vector((lado * 0.012 * math.sin(a), -lado * 0.012
                                                                          * math.cos(a), 0)))
                f = bpy.context.active_object
                f.name = f"{nome}_folha{k}_{i}_{lado}"
                f.scale = (0.22, 0.08, 1.0)
                f.rotation_euler = (rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6) + lado * 0.6, a)
                M.aplicar(f, mats["folha_seca"]); partes.append(f)
    bm.free()
    return G.juntar(nome, partes)


def jarra_ramos(nome="CQ_jarra_ramos", altura=0.40, mats=None):
    """A tall hand-made sand ceramic vase (≈ 0,40) with dry olive twigs rising ≈ 0,50 above it (T3 hall, on the console):
    local CC0 ceramic_vase_01 re-tinted, our twigs (the CC0 «dry branches» is a whole fallen branch)."""
    mats = mats or mats_div()
    v = _importar_escala("ceramic_vase_01", nome + "_jarra", altura=altura, cor="#CDB9A0", forca=0.9)
    r = ramos_oliveira(nome + "_ramos", altura=0.50, mats=mats)
    r.location.z = altura * 0.75
    return G.juntar(nome, [v, r])


def pendente_papel(nome="CQ_pendente_papel", d=0.40, altura_base=2.05, teto=2.50, mats=None):
    """Rice-paper pendant Ø 0,40, slightly flattened, with fine horizontal ribs, a thin cable and a white canopy, a
    2700 K lamp inside (T3 p_h_pendente). Origin: floor below its centre."""
    mats = mats or mats_div()
    partes = []
    h = d * 0.82
    zc = altura_base + h / 2
    bpy.ops.mesh.primitive_uv_sphere_add(radius=d / 2, segments=64, ring_count=32, location=(0, 0, zc))
    s = bpy.context.active_object; s.name = nome + "_papel"; s.scale.z = 0.82
    bpy.ops.object.shade_smooth(); M.aplicar(s, mats["papel_arroz"]); partes.append(s)
    for k in range(1, 12):
        f = -1 + 2 * k / 12
        zz = zc + f * h / 2
        rr = (d / 2) * math.sqrt(max(0.0, 1 - f * f)) + 0.0008
        bpy.ops.mesh.primitive_torus_add(major_radius=rr, minor_radius=0.0012, major_segments=96, minor_segments=6,
                                         location=(0, 0, zz))
        t = bpy.context.active_object; t.name = f"{nome}_nervura{k}"
        M.aplicar(t, mats["papel_arroz"]); partes.append(t)
    cabo = G.tubo(nome + "_cabo", [Vector((0, 0, zc + h / 2)), Vector((0, 0, teto - 0.01))], 0.002, res=3)
    M.aplicar(cabo, mats["preto_mate"]); partes.append(cabo)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.05, depth=0.02, location=(0, 0, teto - 0.01))
    cp = bpy.context.active_object; cp.name = nome + "_florao"
    M.aplicar(cp, mats["gesso"]); partes.append(cp)
    partes.append(P._luz(nome + "_lampada", "POINT", 30, (0, 0, zc), 0.03))
    return G.juntar(nome, partes)


def aplique_gesso(nome="CQ_aplique_gesso", d=0.25, teto=2.50, mats=None):
    """Plaster ceiling light Ø 0,25 (T3 p_c_luz): a shallow white plaster bowl hung 4 cm under the ceiling, a 2700 K
    lamp inside throwing grazing light across the ceiling. Origin: floor below its centre."""
    mats = mats or mats_div()
    partes = []
    bpy.ops.mesh.primitive_uv_sphere_add(radius=d / 2, segments=64, ring_count=32, location=(0, 0, 0))
    t = bpy.context.active_object
    t.name = nome + "_taca"
    bm = bmesh.new(); bm.from_mesh(t.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > -d * 0.18], context="VERTS")
    bm.to_mesh(t.data); bm.free()
    for v in t.data.vertices:
        v.co.z *= 0.55
    t.location.z = teto - 0.04 + d * 0.18 * 0.55
    s = t.modifiers.new("parede", "SOLIDIFY"); s.thickness = 0.008
    bpy.ops.object.shade_smooth()
    M.aplicar(t, mats["gesso"]); partes.append(t)
    for k in range(3):
        a = math.radians(120 * k)
        h = G.tubo(f"{nome}_haste{k}", [Vector((0.06 * math.cos(a), 0.06 * math.sin(a), teto - 0.042)),
                                          Vector((0.06 * math.cos(a), 0.06 * math.sin(a), teto))], 0.003, res=3)
        M.aplicar(h, mats["gesso"]); partes.append(h)
    partes.append(P._luz(nome + "_lampada", "POINT", 24, (0, 0, teto - 0.045), 0.02))
    return G.juntar(nome, partes)

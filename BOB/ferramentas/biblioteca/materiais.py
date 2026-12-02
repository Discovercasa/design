"""Materials for the furniture library (Cycles/Eevee, Blender 4.x): photographic CC0 textures from the local Poly Haven
library (`_trabalho/assets/polyhaven/`, never in Git) and procedural ones where no free texture exists (bouclé).
Meshes need no UVs: textures use box projection on object coordinates at their real-world size."""
import os

import bpy

ATIVOS = os.environ.get("DC_ATIVOS") or os.path.join(os.path.dirname(__file__), "..", "..", "_trabalho", "assets", "polyhaven")


def _hex(h, a=1.0):
    h = h.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (*lin, a)


def _novo(nome):
    m = bpy.data.materials.get(nome)
    if m:
        return m, None
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, bsdf


def _coords(nt, tamanho_m, rot=0.0):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    s = 1.0 / tamanho_m
    mp.inputs["Scale"].default_value = (s, s, s)
    mp.inputs["Rotation"].default_value = (0, 0, rot)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    return mp.outputs["Vector"]


def _img(nt, caminho, vec, cor=True):
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(caminho, check_existing=True)
    t.image.colorspace_settings.name = "sRGB" if cor else "Non-Color"
    t.projection = "BOX"
    t.projection_blend = 0.25
    nt.links.new(vec, t.inputs["Vector"])
    return t


def _pasta(nome):
    p = os.path.join(ATIVOS, nome)
    if os.path.isdir(os.path.join(p, "4k")):
        p = os.path.join(p, "4k")
    elif os.path.isdir(os.path.join(p, "2k")):
        p = os.path.join(p, "2k")
    return p


def textura(nome, ativo, tamanho_m, tinta=None, rug_mult=1.0, rug_add=0.0, normal=1.0, sheen=0.0, coat=0.0,
            coat_rug=0.2, brilho=1.0, rot=0.0, variacao=0.0, desgaste=0.0):
    """A photographic material. tinta: recolour the texture keeping its variation (fabrics, plaster)."""
    m, bsdf = _novo(nome)
    if bsdf is None:
        return m
    nt = m.node_tree
    p = _pasta(ativo)
    vec = _coords(nt, tamanho_m, rot)
    dif = _img(nt, os.path.join(p, "Diffuse.jpg"), vec)
    cor = dif.outputs["Color"]
    if tinta:
        bw = nt.nodes.new("ShaderNodeRGBToBW")
        nt.links.new(cor, bw.inputs["Color"])
        mr = nt.nodes.new("ShaderNodeMapRange")       # keep ±25 % of the texture's light variation round the tint
        mr.inputs["From Min"].default_value = 0.0
        mr.inputs["From Max"].default_value = 1.0
        mr.inputs["To Min"].default_value = 0.55
        mr.inputs["To Max"].default_value = 1.45
        nt.links.new(bw.outputs["Val"], mr.inputs["Value"])
        mul = nt.nodes.new("ShaderNodeMix")
        mul.data_type = "RGBA"
        mul.blend_type = "MULTIPLY"
        mul.inputs["Factor"].default_value = 1.0
        mul.inputs["A"].default_value = _hex(tinta)
        nt.links.new(mr.outputs["Result"], mul.inputs["B"])
        cor = mul.outputs["Result"]
    if variacao:   # slow slub / dye variation across a cushion, so large fabric areas are not uniform
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 9.0 * tamanho_m
        nz.inputs["Detail"].default_value = 3.0
        nt.links.new(vec, nz.inputs["Vector"])
        ov = nt.nodes.new("ShaderNodeMix")
        ov.data_type = "RGBA"
        ov.blend_type = "OVERLAY"
        ov.inputs["Factor"].default_value = variacao
        nt.links.new(cor, ov.inputs["A"])
        nt.links.new(nz.outputs["Fac"], ov.inputs["B"])
        cor = ov.outputs["Result"]
    if desgaste:   # lived-in fabric (lesson L21): a touch lighter/faded where light falls, warmer and darker deep in folds
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Normal"], sep.inputs["Vector"])
        mz = nt.nodes.new("ShaderNodeMapRange")
        mz.inputs["From Min"].default_value = 0.35
        mz.inputs["From Max"].default_value = 1.0
        nt.links.new(sep.outputs["Z"], mz.inputs["Value"])
        fz = nt.nodes.new("ShaderNodeMath"); fz.operation = "MULTIPLY"; fz.inputs[1].default_value = desgaste
        nt.links.new(mz.outputs["Result"], fz.inputs[0])
        claro = nt.nodes.new("ShaderNodeHueSaturation")
        claro.inputs["Saturation"].default_value = 0.82
        claro.inputs["Value"].default_value = 1.07
        nt.links.new(cor, claro.inputs["Color"])
        m1 = nt.nodes.new("ShaderNodeMix"); m1.data_type = "RGBA"
        nt.links.new(fz.outputs["Value"], m1.inputs["Factor"])
        nt.links.new(cor, m1.inputs["A"]); nt.links.new(claro.outputs["Color"], m1.inputs["B"])
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.035
        inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
        nt.links.new(ao.outputs["AO"], inv.inputs[1])
        fa = nt.nodes.new("ShaderNodeMath"); fa.operation = "MULTIPLY"; fa.inputs[1].default_value = desgaste * 2.2
        nt.links.new(inv.outputs["Value"], fa.inputs[0])
        m2 = nt.nodes.new("ShaderNodeMix"); m2.data_type = "RGBA"; m2.blend_type = "MULTIPLY"
        m2.inputs["B"].default_value = _hex("#B9A487")
        nt.links.new(fa.outputs["Value"], m2.inputs["Factor"])
        nt.links.new(m1.outputs["Result"], m2.inputs["A"])
        cor = m2.outputs["Result"]
    if brilho != 1.0:
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Value"].default_value = brilho
        nt.links.new(cor, hsv.inputs["Color"])
        cor = hsv.outputs["Color"]
    nt.links.new(cor, bsdf.inputs["Base Color"])
    rough = _img(nt, os.path.join(p, "Rough.jpg"), vec, cor=False)
    mr2 = nt.nodes.new("ShaderNodeMath")
    mr2.operation = "MULTIPLY_ADD"
    mr2.inputs[1].default_value = rug_mult
    mr2.inputs[2].default_value = rug_add
    nt.links.new(rough.outputs["Color"], mr2.inputs[0])
    nt.links.new(mr2.outputs["Value"], bsdf.inputs["Roughness"])
    nor = _img(nt, os.path.join(p, "nor_gl.jpg"), vec, cor=False)
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = normal
    nt.links.new(nor.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    if sheen:
        bsdf.inputs["Sheen Weight"].default_value = sheen
        bsdf.inputs["Sheen Roughness"].default_value = 0.5
    if coat:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = coat_rug
    return m


def boucle(nome, cor_a, cor_b, laco_mm=5.0, relevo=0.7):
    """Bouclé made from scratch (no free texture exists): small loops (Voronoi) + yarn noise, two-tone, fabric sheen."""
    m, bsdf = _novo(nome)
    if bsdf is None:
        return m
    nt = m.node_tree
    vec = _coords(nt, 1.0)
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.feature = "SMOOTH_F1"
    vor.inputs["Scale"].default_value = 1000.0 / laco_mm
    vor.inputs["Randomness"].default_value = 1.0
    nt.links.new(vec, vor.inputs["Vector"])
    noi = nt.nodes.new("ShaderNodeTexNoise")
    noi.inputs["Scale"].default_value = 2400.0 / laco_mm
    noi.inputs["Detail"].default_value = 6.0
    nt.links.new(vec, noi.inputs["Vector"])
    big = nt.nodes.new("ShaderNodeTexNoise")           # slow colour drift of the yarn
    big.inputs["Scale"].default_value = 18.0
    nt.links.new(vec, big.inputs["Vector"])
    mixf = nt.nodes.new("ShaderNodeMath")
    mixf.operation = "MULTIPLY_ADD"
    mixf.inputs[1].default_value = 0.6
    mixf.inputs[2].default_value = 0.0
    nt.links.new(vor.outputs["Distance"], mixf.inputs[0])
    nt.links.new(noi.outputs["Fac"], mixf.inputs[2])
    col = nt.nodes.new("ShaderNodeMix")
    col.data_type = "RGBA"
    col.inputs["A"].default_value = _hex(cor_a)
    col.inputs["B"].default_value = _hex(cor_b)
    nt.links.new(mixf.outputs["Value"], col.inputs["Factor"])
    col2 = nt.nodes.new("ShaderNodeMix")
    col2.data_type = "RGBA"
    col2.blend_type = "OVERLAY"
    col2.inputs["Factor"].default_value = 0.25
    nt.links.new(col.outputs["Result"], col2.inputs["A"])
    nt.links.new(big.outputs["Fac"], col2.inputs["B"])
    nt.links.new(col2.outputs["Result"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = relevo
    bump.inputs["Distance"].default_value = laco_mm / 1000.0 * 0.6
    nt.links.new(mixf.outputs["Value"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.95
    bsdf.inputs["Sheen Weight"].default_value = 0.8
    bsdf.inputs["Sheen Roughness"].default_value = 0.55
    return m


def simples(nome, cor, rug=0.5, metal=0.0, emissao=None, forca=0.0):
    m, bsdf = _novo(nome)
    if bsdf is None:
        return m
    bsdf.inputs["Base Color"].default_value = _hex(cor)
    bsdf.inputs["Roughness"].default_value = rug
    bsdf.inputs["Metallic"].default_value = metal
    if emissao:
        bsdf.inputs["Emission Color"].default_value = _hex(emissao)
        bsdf.inputs["Emission Strength"].default_value = forca
    return m


def juta(nome, cor="#A08462"):
    """A chunky woven jute/wool rug look (procedural): ribs (Wave) crossed with yarn noise."""
    m, bsdf = _novo(nome)
    if bsdf is None:
        return m
    nt = m.node_tree
    vec = _coords(nt, 1.0)
    wav = nt.nodes.new("ShaderNodeTexWave")
    wav.inputs["Scale"].default_value = 24.0
    wav.inputs["Distortion"].default_value = 4.0
    wav.inputs["Detail"].default_value = 4.0
    nt.links.new(vec, wav.inputs["Vector"])
    noi = nt.nodes.new("ShaderNodeTexNoise")
    noi.inputs["Scale"].default_value = 260.0
    noi.inputs["Detail"].default_value = 5.0
    nt.links.new(vec, noi.inputs["Vector"])
    h = nt.nodes.new("ShaderNodeMath")
    h.operation = "MULTIPLY_ADD"
    h.inputs[1].default_value = 0.7
    nt.links.new(wav.outputs["Fac"], h.inputs[0])
    nt.links.new(noi.outputs["Fac"], h.inputs[2])
    col = nt.nodes.new("ShaderNodeMix")
    col.data_type = "RGBA"
    col.inputs["A"].default_value = _hex("#5A4630")
    col.inputs["B"].default_value = _hex(cor)
    nt.links.new(h.outputs["Value"], col.inputs["Factor"])
    nt.links.new(col.outputs["Result"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 1.0
    bump.inputs["Distance"].default_value = 0.006
    nt.links.new(h.outputs["Value"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.95
    bsdf.inputs["Sheen Weight"].default_value = 0.4
    return m


def aplicar(ob, mat):
    if ob.type in ("MESH", "CURVE"):
        ob.data.materials.clear()
        ob.data.materials.append(mat)


def metal_escovado(nome, cor="#B48A52", rug=0.32, aniso=0.7):
    """Brushed metal (brass by default): fully metallic, anisotropic highlights along the brushing."""
    m, bsdf = _novo(nome)
    if bsdf is None:
        return m
    bsdf.inputs["Base Color"].default_value = _hex(cor)
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = rug
    if "Anisotropic" in bsdf.inputs:
        bsdf.inputs["Anisotropic"].default_value = aniso
    return m


def abajur_linho(nome, tinta="#E8DCC6", translucidez=0.55):
    """A linen lampshade: the linen texture outside plus light passing through the cloth (translucent BSDF)."""
    m = textura(nome, "rough_linen", 0.22, tinta=tinta, rug_add=0.2, normal=2.0, sheen=0.3, variacao=0.15)
    nt = m.node_tree
    out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if out is None or bsdf is None or any(n.type == "BSDF_TRANSLUCENT" for n in nt.nodes):
        return m
    tr = nt.nodes.new("ShaderNodeBsdfTranslucent")
    tr.inputs["Color"].default_value = _hex(tinta)
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = translucidez
    nt.links.new(bsdf.outputs["BSDF"], mix.inputs[1])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def vidro(nome, cor="#C77A2C", rug=0.03, ior=1.5):
    """Coloured glass (amber by default): full transmission, tinted, nearly smooth."""
    m, bsdf = _novo(nome)
    if bsdf is None:
        return m
    bsdf.inputs["Base Color"].default_value = _hex(cor)
    bsdf.inputs["Roughness"].default_value = rug
    bsdf.inputs["IOR"].default_value = ior
    for k in ("Transmission Weight", "Transmission"):
        if k in bsdf.inputs:
            bsdf.inputs[k].default_value = 1.0
            break
    return m

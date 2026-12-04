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


def ladrilho(nome, ativo, tamanho_m, larg=1.2, alt=0.6, junta=0.002, plano="xy", cor_junta="#CBBDA6", **kw):
    """Tiles: a photographic stone texture (`textura` arguments in kw) in a stack-bond grid of larg × alt with joints of
    `junta` (metres, object coordinates), the joints slightly recessed. plano: the two object axes the grid lies on —
    "xy" for floors and for wall planes made flat and then turned (their own axes), "xz" / "yz" for solids standing in
    the world axes (a bath front). Give `tamanho_m` a size that does not divide the tile, so tiles differ."""
    if bpy.data.materials.get(nome):
        return bpy.data.materials[nome]
    m = textura(nome, ativo, tamanho_m, **kw)
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    base = bsdf.inputs["Base Color"].links[0].from_socket
    nor = bsdf.inputs["Normal"].links[0].from_socket
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    cmb = nt.nodes.new("ShaderNodeCombineXYZ")
    a, b = {"xy": ("X", "Y"), "xz": ("X", "Z"), "yz": ("Y", "Z")}[plano]
    nt.links.new(sep.outputs[a], cmb.inputs["X"])
    nt.links.new(sep.outputs[b], cmb.inputs["Y"])
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0                                    # stack bond
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = junta
    br.inputs["Mortar Smooth"].default_value = 0.2
    br.inputs["Brick Width"].default_value = larg
    br.inputs["Row Height"].default_value = alt
    nt.links.new(cmb.outputs["Vector"], br.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(br.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(base, mix.inputs["A"])
    mix.inputs["B"].default_value = _hex(cor_junta)
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.invert = True
    bump.inputs["Strength"].default_value = 0.5
    bump.inputs["Distance"].default_value = 0.0015
    nt.links.new(br.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(nor, bump.inputs["Normal"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def tabuas(nome, ativo, tamanho_m, largura_tabua=0.12, eixo="x", tinta=None, rug_mult=1.0, rug_add=0.0, normal=1.0,
           coat=0.0, coat_rug=0.3, variacao_tabua=0.10, junta=0.0012, contraste=0.45, faixa=(0.0, 1.0), veios=0.0):
    """Solid wood glued from staves (a table top as REF-CQ-06): the photographic veneer shifted and re-toned plank by
    plank (`largura_tabua` wide, running along `eixo` "x" or "y"), with fine glue lines between the planks — a uniform
    veneer read as fake (user 2026-12-02: «a textura pode ficar mais realista e mais próxima da imagem»)."""
    m, bsdf = _novo(nome)
    if bsdf is None:
        return m
    nt = m.node_tree
    p = _pasta(ativo)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    dv = nt.nodes.new("ShaderNodeMath")
    dv.operation = "DIVIDE"
    dv.inputs[1].default_value = largura_tabua
    nt.links.new(sep.outputs["Y" if eixo == "x" else "X"], dv.inputs[0])
    fl = nt.nodes.new("ShaderNodeMath")
    fl.operation = "FLOOR"
    nt.links.new(dv.outputs["Value"], fl.inputs[0])
    wn = nt.nodes.new("ShaderNodeTexWhiteNoise")
    wn.noise_dimensions = "1D"
    nt.links.new(fl.outputs["Value"], wn.inputs["W"])
    off = nt.nodes.new("ShaderNodeVectorMath")             # each plank samples another part of the veneer
    off.operation = "SCALE"
    off.inputs["Scale"].default_value = 3.7
    nt.links.new(wn.outputs["Color"], off.inputs[0])
    add = nt.nodes.new("ShaderNodeVectorMath")
    add.operation = "ADD"
    nt.links.new(tc.outputs["Object"], add.inputs[0])
    nt.links.new(off.outputs["Vector"], add.inputs[1])
    mp = nt.nodes.new("ShaderNodeMapping")
    s = 1.0 / tamanho_m
    mp.inputs["Scale"].default_value = (s, s, s)
    if eixo == "x":                                       # the photo's grain runs up the image (v)
        mp.inputs["Rotation"].default_value = (0, 0, 1.5707963)
    nt.links.new(add.outputs["Vector"], mp.inputs["Vector"])
    vec = mp.outputs["Vector"]
    cor = _img(nt, os.path.join(p, "Diffuse.jpg"), vec).outputs["Color"]
    if tinta:
        bw = nt.nodes.new("ShaderNodeRGBToBW")
        nt.links.new(cor, bw.inputs["Color"])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = faixa   # stretch a pale texture
        mr.inputs["To Min"].default_value = 1.0 - contraste      # how much of the grain's light/dark survives the tint
        mr.inputs["To Max"].default_value = 1.0 + contraste
        nt.links.new(bw.outputs["Val"], mr.inputs["Value"])
        mul = nt.nodes.new("ShaderNodeMix")
        mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
        mul.inputs["Factor"].default_value = 1.0
        mul.inputs["A"].default_value = _hex(tinta)
        nt.links.new(mr.outputs["Result"], mul.inputs["B"])
        cor = mul.outputs["Result"]
    hsv = nt.nodes.new("ShaderNodeHueSaturation")          # each plank a touch lighter / darker, warmer / cooler
    mv = nt.nodes.new("ShaderNodeMapRange")
    mv.inputs["To Min"].default_value = 1.0 - variacao_tabua
    mv.inputs["To Max"].default_value = 1.0 + variacao_tabua
    nt.links.new(wn.outputs["Value"], mv.inputs["Value"])
    nt.links.new(mv.outputs["Result"], hsv.inputs["Value"])
    mh = nt.nodes.new("ShaderNodeMapRange")
    mh.inputs["To Min"].default_value = 0.49
    mh.inputs["To Max"].default_value = 0.51
    nt.links.new(wn.outputs["Value"], mh.inputs["Value"])
    nt.links.new(mh.outputs["Result"], hsv.inputs["Hue"])
    nt.links.new(cor, hsv.inputs["Color"])
    cor = hsv.outputs["Color"]
    if veios:                                              # long light/dark figure streaks within each plank
        m2 = nt.nodes.new("ShaderNodeMapping")
        m2.inputs["Scale"].default_value = (2.0, 18.0, 2.0) if eixo == "x" else (18.0, 2.0, 2.0)
        nt.links.new(add.outputs["Vector"], m2.inputs["Vector"])
        tn = nt.nodes.new("ShaderNodeTexNoise")
        tn.inputs["Scale"].default_value = 1.0
        tn.inputs["Detail"].default_value = 6.0
        nt.links.new(m2.outputs["Vector"], tn.inputs["Vector"])
        mv2 = nt.nodes.new("ShaderNodeMapRange")
        mv2.inputs["From Min"].default_value, mv2.inputs["From Max"].default_value = 0.35, 0.65
        mv2.inputs["To Min"].default_value, mv2.inputs["To Max"].default_value = 1.0 - veios, 1.0 + veios * 0.6
        nt.links.new(tn.outputs["Fac"], mv2.inputs["Value"])
        h2 = nt.nodes.new("ShaderNodeHueSaturation")
        nt.links.new(mv2.outputs["Result"], h2.inputs["Value"])
        nt.links.new(cor, h2.inputs["Color"])
        cor = h2.outputs["Color"]
    fr = nt.nodes.new("ShaderNodeMath")                    # distance to the nearest glue line, in metres
    fr.operation = "FRACT"
    nt.links.new(dv.outputs["Value"], fr.inputs[0])
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(fr.outputs["Value"], inv.inputs[1])
    mn = nt.nodes.new("ShaderNodeMath")
    mn.operation = "MINIMUM"
    nt.links.new(fr.outputs["Value"], mn.inputs[0])
    nt.links.new(inv.outputs["Value"], mn.inputs[1])
    mm = nt.nodes.new("ShaderNodeMath")
    mm.operation = "MULTIPLY"
    mm.inputs[1].default_value = largura_tabua
    nt.links.new(mn.outputs["Value"], mm.inputs[0])
    mk = nt.nodes.new("ShaderNodeMapRange")
    mk.inputs["From Max"].default_value = junta
    mk.inputs["To Min"].default_value = 0.55
    mk.inputs["To Max"].default_value = 0.0
    nt.links.new(mm.outputs["Value"], mk.inputs["Value"])
    jm = nt.nodes.new("ShaderNodeMix")
    jm.data_type, jm.blend_type = "RGBA", "MULTIPLY"
    jm.inputs["B"].default_value = _hex("#5A3A24")
    nt.links.new(mk.outputs["Result"], jm.inputs["Factor"])
    nt.links.new(cor, jm.inputs["A"])
    nt.links.new(jm.outputs["Result"], bsdf.inputs["Base Color"])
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
    bp = nt.nodes.new("ShaderNodeBump")
    bp.invert = True
    bp.inputs["Strength"].default_value = 0.3
    bp.inputs["Distance"].default_value = 0.0008
    nt.links.new(mk.outputs["Result"], bp.inputs["Height"])
    nt.links.new(nm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    if coat:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = coat_rug
    return m


def veludo(nome, cor, tamanho_m=0.16, esmagado=0.35, normal=1.6):
    """Plush velvet / mohair (REF-CQ-06 chairs): the velour weave tinted, a strong soft sheen lighting the pile at
    grazing angles, and crushed light/dark patches where the pile lies differently (user 2026-12-04: «the texture is
    way off, its some kind of velvet»)."""
    if bpy.data.materials.get(nome):
        return bpy.data.materials[nome]
    m = textura(nome, "velour_velvet", tamanho_m, tinta=cor, rug_add=0.3, normal=normal, sheen=1.0, variacao=esmagado)
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Sheen Roughness"].default_value = 0.3
    if "Sheen Tint" in bsdf.inputs:
        bsdf.inputs["Sheen Tint"].default_value = _hex("#E8D9C6")
    nt = m.node_tree                                       # the pile: fine tufts over the weave
    prev = bsdf.inputs["Normal"].links[0].from_socket
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 260.0
    nz.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.4
    bp.inputs["Distance"].default_value = 0.0015
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(prev, bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def nogueira_veios(nome, largura_tabua=0.12, cores=("#2E1F15", "#47301F", "#62432C", "#85603E"), escala_veio=14.0,
                   distorcao=7.0, poro="walnut_veneer", coat=0.08):
    """Solid walnut top in staves with a drawn grain (REF-CQ-06; user 2026-12-04: «in the reference image we can tell
    more the stripes on the wood and its more natural ours looks fake»): per plank, long wavering light/dark stripes
    running along x (a distorted band pattern, its phase shifted plank by plank), slow heartwood/sapwood patches, the
    photographic veneer kept only for the fine pores, fine glue lines between the planks; oiled satin."""
    m, bsdf = _novo(nome)
    if bsdf is None:
        return m
    nt = m.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    dv = nt.nodes.new("ShaderNodeMath"); dv.operation = "DIVIDE"; dv.inputs[1].default_value = largura_tabua
    nt.links.new(sep.outputs["Y"], dv.inputs[0])
    fl = nt.nodes.new("ShaderNodeMath"); fl.operation = "FLOOR"
    nt.links.new(dv.outputs["Value"], fl.inputs[0])
    wn = nt.nodes.new("ShaderNodeTexWhiteNoise"); wn.noise_dimensions = "1D"
    nt.links.new(fl.outputs["Value"], wn.inputs["W"])
    off = nt.nodes.new("ShaderNodeVectorMath"); off.operation = "SCALE"; off.inputs["Scale"].default_value = 7.0
    nt.links.new(wn.outputs["Color"], off.inputs[0])
    add = nt.nodes.new("ShaderNodeVectorMath"); add.operation = "ADD"
    nt.links.new(tc.outputs["Object"], add.inputs[0]); nt.links.new(off.outputs["Vector"], add.inputs[1])
    # the stripes: bands across y, wavering slowly along x
    mg = nt.nodes.new("ShaderNodeMapping"); mg.inputs["Scale"].default_value = (0.12, 1.0, 1.0)
    nt.links.new(add.outputs["Vector"], mg.inputs["Vector"])
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type, wv.bands_direction, wv.wave_profile = "BANDS", "Y", "SIN"
    wv.inputs["Scale"].default_value = escala_veio
    wv.inputs["Distortion"].default_value = distorcao
    wv.inputs["Detail"].default_value = 4.0
    wv.inputs["Detail Scale"].default_value = 1.6
    wv.inputs["Detail Roughness"].default_value = 0.7
    ph = nt.nodes.new("ShaderNodeMath"); ph.operation = "MULTIPLY"; ph.inputs[1].default_value = 40.0
    nt.links.new(wn.outputs["Value"], ph.inputs[0])
    nt.links.new(ph.outputs["Value"], wv.inputs["Phase Offset"])
    nt.links.new(mg.outputs["Vector"], wv.inputs["Vector"])
    # wider streaks: a second, coarser band layer
    wv2 = nt.nodes.new("ShaderNodeTexWave")
    wv2.wave_type, wv2.bands_direction, wv2.wave_profile = "BANDS", "Y", "SIN"
    wv2.inputs["Scale"].default_value = escala_veio * 0.3
    wv2.inputs["Distortion"].default_value = distorcao * 1.4
    wv2.inputs["Detail"].default_value = 3.0
    nt.links.new(mg.outputs["Vector"], wv2.inputs["Vector"])
    mx0 = nt.nodes.new("ShaderNodeMix"); mx0.data_type = "FLOAT"; mx0.inputs["Factor"].default_value = 0.5
    nt.links.new(wv.outputs["Fac"], mx0.inputs["A"]); nt.links.new(wv2.outputs["Fac"], mx0.inputs["B"])
    # figure comes and goes: large calm areas where the stripes fade towards the mid tone
    mk0 = nt.nodes.new("ShaderNodeMapping"); mk0.inputs["Scale"].default_value = (0.6, 3.0, 1.0)
    nt.links.new(add.outputs["Vector"], mk0.inputs["Vector"])
    nm0 = nt.nodes.new("ShaderNodeTexNoise"); nm0.inputs["Scale"].default_value = 1.4
    nt.links.new(mk0.outputs["Vector"], nm0.inputs["Vector"])
    am = nt.nodes.new("ShaderNodeMapRange")
    am.inputs["From Min"].default_value, am.inputs["From Max"].default_value = 0.35, 0.7
    am.inputs["To Min"].default_value, am.inputs["To Max"].default_value = 0.2, 0.85
    nt.links.new(nm0.outputs["Fac"], am.inputs["Value"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "FLOAT"
    mx.inputs["A"].default_value = 0.55
    nt.links.new(am.outputs["Result"], mx.inputs["Factor"])
    nt.links.new(mx0.outputs["Result"], mx.inputs["B"])
    rp = nt.nodes.new("ShaderNodeValToRGB")
    cr = rp.color_ramp
    cr.interpolation = "B_SPLINE"
    cr.elements[0].position, cr.elements[0].color = 0.05, _hex(cores[0])
    cr.elements[1].position, cr.elements[1].color = 0.95, _hex(cores[3])
    for pos, c in ((0.3, cores[1]), (0.6, cores[2])):
        e = cr.elements.new(pos); e.color = _hex(c)
    nt.links.new(mx.outputs["Result"], rp.inputs["Fac"])
    cor = rp.outputs["Color"]
    # heartwood / sapwood patches and the plank's own tone
    mp2 = nt.nodes.new("ShaderNodeMapping"); mp2.inputs["Scale"].default_value = (0.35, 2.5, 1.0)
    nt.links.new(add.outputs["Vector"], mp2.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.0; nz.inputs["Detail"].default_value = 3
    nt.links.new(mp2.outputs["Vector"], nz.inputs["Vector"])
    soma = nt.nodes.new("ShaderNodeMath"); soma.operation = "MULTIPLY_ADD"
    soma.inputs[1].default_value = 0.5
    nt.links.new(nz.outputs["Fac"], soma.inputs[0])
    nt.links.new(wn.outputs["Value"], soma.inputs[2])
    mv = nt.nodes.new("ShaderNodeMapRange")
    mv.inputs["From Min"].default_value, mv.inputs["From Max"].default_value = 0.35, 1.25
    mv.inputs["To Min"].default_value, mv.inputs["To Max"].default_value = 0.78, 1.18
    nt.links.new(soma.outputs["Value"], mv.inputs["Value"])
    hv = nt.nodes.new("ShaderNodeHueSaturation")
    nt.links.new(mv.outputs["Result"], hv.inputs["Value"])
    nt.links.new(cor, hv.inputs["Color"])
    cor = hv.outputs["Color"]
    # the photo veneer for its fine pores only
    p = _pasta(poro)
    mp3 = nt.nodes.new("ShaderNodeMapping"); mp3.inputs["Scale"].default_value = (1 / 1.2, 1 / 1.2, 1 / 1.2)
    mp3.inputs["Rotation"].default_value = (0, 0, 1.5707963)
    nt.links.new(add.outputs["Vector"], mp3.inputs["Vector"])
    ft = _img(nt, os.path.join(p, "Diffuse.jpg"), mp3.outputs["Vector"])
    ov = nt.nodes.new("ShaderNodeMix"); ov.data_type, ov.blend_type = "RGBA", "OVERLAY"
    ov.inputs["Factor"].default_value = 0.35
    nt.links.new(cor, ov.inputs["A"]); nt.links.new(ft.outputs["Color"], ov.inputs["B"])
    cor = ov.outputs["Result"]
    # glue lines between planks
    fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"
    nt.links.new(dv.outputs["Value"], fr.inputs[0])
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    nt.links.new(fr.outputs["Value"], inv.inputs[1])
    mn = nt.nodes.new("ShaderNodeMath"); mn.operation = "MINIMUM"
    nt.links.new(fr.outputs["Value"], mn.inputs[0]); nt.links.new(inv.outputs["Value"], mn.inputs[1])
    mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = largura_tabua
    nt.links.new(mn.outputs["Value"], mm.inputs[0])
    mk = nt.nodes.new("ShaderNodeMapRange")
    mk.inputs["From Max"].default_value = 0.0012
    mk.inputs["To Min"].default_value, mk.inputs["To Max"].default_value = 0.5, 0.0
    nt.links.new(mm.outputs["Value"], mk.inputs["Value"])
    jm = nt.nodes.new("ShaderNodeMix"); jm.data_type, jm.blend_type = "RGBA", "MULTIPLY"
    jm.inputs["B"].default_value = _hex("#4A2E1C")
    nt.links.new(mk.outputs["Result"], jm.inputs["Factor"])
    nt.links.new(cor, jm.inputs["A"])
    nt.links.new(jm.outputs["Result"], bsdf.inputs["Base Color"])
    # oiled satin: a little rougher in the dark latewood, the grain faintly in relief
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value, rr.inputs["To Max"].default_value = 0.52, 0.40
    nt.links.new(mx.outputs["Result"], rr.inputs["Value"])
    nt.links.new(rr.outputs["Result"], bsdf.inputs["Roughness"])
    nor = _img(nt, os.path.join(p, "nor_gl.jpg"), mp3.outputs["Vector"], cor=False)
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 0.5
    nt.links.new(nor.outputs["Color"], nm.inputs["Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.12
    bp.inputs["Distance"].default_value = 0.0006
    nt.links.new(mx.outputs["Result"], bp.inputs["Height"])
    nt.links.new(nm.outputs["Normal"], bp.inputs["Normal"])
    bp2 = nt.nodes.new("ShaderNodeBump"); bp2.invert = True
    bp2.inputs["Strength"].default_value = 0.3; bp2.inputs["Distance"].default_value = 0.0008
    nt.links.new(mk.outputs["Result"], bp2.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bp2.inputs["Normal"])
    nt.links.new(bp2.outputs["Normal"], bsdf.inputs["Normal"])
    if coat:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.35
    return m

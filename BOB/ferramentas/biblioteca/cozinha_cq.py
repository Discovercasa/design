"""Kitchen appliances and fittings shared by every scene (T1, T2, T3): the single-lever kitchen mixer, the built-in
oven / compact oven pair and the frameless induction hob. Built from the manufacturers' published sizes (user
2026-12-08: «as torneiras das bancas da cozinha estão horríveis» and «os fornos ou eletrodomésticos estão super mal,
podes usar referências online»): a 60 cm built-in oven is 595 × 594 × 548 with a 357 × 480 cavity (Bosch Serie 8
HBG7741B1, TFT display and control ring), its matching compact oven / microwave 455 high; a kitchen mixer is ≈ 0,40
high with a Ø 22–26 mm spout reaching 0,20–0,24 (Grohe Essence / Dornbracht Tara class)."""

import math

from mathutils import Vector

from . import geometria as G
from . import materiais as M


def _bsdf(m):
    return next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m.use_nodes else None


def vidro_vitroceramico(nome, cor, rug_base=0.4):
    """Black glass with what is printed behind it: a matt base colour under a clear glossy coat — one continuous
    glass reflection over a frame print and a deeper window (oven doors, hobs, control panels)."""
    m = M.simples(nome, cor, rug=rug_base)
    b = _bsdf(m)
    if b is not None and "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = 1.0
        b.inputs["Coat Roughness"].default_value = 0.02
        b.inputs["Coat IOR"].default_value = 1.5
    return m


def mats_cozinha(mats=None):
    """The kitchen appliance materials on top of a scene set."""
    m = mats if mats is not None else {}
    if "coz_inox" in m:
        return m
    m.update({
        "coz_inox": M.metal_escovado("CQ_inox_escovado", "#C3C5C6", 0.26, 0.6),
        "coz_moldura": M.simples("CQ_eletro_moldura", "#111112", rug=0.5),
        "coz_vidro_preto": vidro_vitroceramico("CQ_vidro_preto", "#0B0B0C", 0.35),
        "coz_serigrafia": vidro_vitroceramico("CQ_forno_serigrafia", "#1F1F21", 0.55),
        "coz_janela": vidro_vitroceramico("CQ_forno_janela", "#030303", 0.2),
        "coz_display": vidro_vitroceramico("CQ_forno_display", "#060607", 0.2),
        "coz_digitos": M.simples("CQ_forno_digitos", "#FFE7C2", rug=0.4, emissao="#FFD9A0", forca=6.0),
        "coz_icone": M.simples("CQ_eletro_icone", "#6A6A6C", rug=0.45),
        "coz_arejador": M.simples("CQ_torneira_arejador", "#2A2A2A", rug=0.7),
        "coz_preto_mate": M.simples("CQ_torneira_preto_mate", "#161616", rug=0.42, metal=0.55),
    })
    return m


def _caixa(nome, sx, sy, sz, x, y, z0, mat, r=0.0015):
    """A box sx × sy × sz with its bottom at z0, rounded corners r (edges ≤ r)."""
    b = G.prisma_arredondado(nome, sx, sy, sz, r, min(r * 0.8, sz / 2 * 0.9, sy / 2 * 0.9, sx / 2 * 0.9))
    b.location = (x, y, z0 + sz / 2)
    M.aplicar(b, mat)
    return b


def _cilindro(nome, a, b, raio, mat, res=10):
    t = G.tubo(nome, [Vector(a), Vector(b)], raio, res=res)
    M.aplicar(t, mat)
    return t


def torneira_cozinha(nome="CQ_torneira_cozinha", altura=0.40, alcance=0.22, d_bica=0.024, mat=None, mats=None):
    """Single-lever kitchen mixer with a swivel gooseneck: a round foot Ø 0,058, a Ø 0,048 body 0,15 high with a side
    joystick lever (+x), a swivel collar, a Ø `d_bica` spout rising and turning over in one smooth half-circle to
    `alcance` in front (−y) and an outlet head with a dark aerator, its outlet ≈ 0,23 above the worktop. Every part
    round and held, the arc in 40 steps (the old stand-in was a 5-point bent pipe, «horrível»). W × D × H
    0,058 × (alcance + 0,04) × altura. Origin: the foot centre on the worktop; spout towards −y."""
    m = mats_cozinha(mats)
    mt = mat or m["coz_inox"]
    partes = []
    partes.append(_caixa(nome + "_pe", 0.058, 0.058, 0.006, 0, 0, 0, mt, r=0.029))
    partes.append(_caixa(nome + "_corpo", 0.048, 0.048, 0.150, 0, 0, 0.0065, mt, r=0.024))
    partes.append(_caixa(nome + "_anel", 0.034, 0.034, 0.012, 0, 0, 0.1575, mt, r=0.017))
    rb = d_bica / 2
    R = alcance / 2
    zc = altura - R - rb
    pts = [Vector((0, 0, 0.165)), Vector((0, 0, zc))]
    for i in range(1, 41):
        a = math.pi * i / 40
        pts.append(Vector((0, -R + R * math.cos(a), zc + R * math.sin(a))))
    zt = zc - 0.02
    pts.append(Vector((0, -2 * R, zt)))
    bica = G.tubo(nome + "_bica", pts, rb, res=10)
    M.aplicar(bica, mt); partes.append(bica)
    hc = 0.05                                        # the spray head, its joint a bevelled seam on the spout
    partes.append(_caixa(nome + "_cabeca", d_bica + 0.004, d_bica + 0.004, hc, 0, -2 * R, zt - hc + 0.001, mt,
                         r=(d_bica + 0.004) / 2))
    partes.append(_cilindro(nome + "_arejador", (0, -2 * R, zt - hc + 0.0005), (0, -2 * R, zt - hc + 0.0015),
                            rb * 0.75, m["coz_arejador"]))
    zl = 0.118                                       # the side lever: a hub on the body and a slim rising handle
    partes.append(_cilindro(nome + "_cubo", (0.020, 0, zl), (0.036, 0, zl), 0.0115, mt))
    al = G.tubo(nome + "_alavanca", [Vector((0.033, 0, zl)), Vector((0.041, 0, zl + 0.012)),
                                     Vector((0.045, 0, zl + 0.040)), Vector((0.046, 0, zl + 0.074))], 0.0055, res=8)
    M.aplicar(al, mt); partes.append(al)
    return G.juntar(nome, partes)


def forno_encastrar(nome="CQ_forno", altura=0.595, largura=0.595, painel=0.095, mats=None):
    """Built-in oven front in black glass (60 cm oven: altura 0,595; compact oven / microwave of the same line:
    0,455). From the top: a control panel strip `painel` high with a centred TFT display (lit clock digits), touch
    icons on the left and a brushed-steel control ring on the right; a 3 mm shadow gap; the door — one coated glass
    with a dark grey frame print round a deeper black window (the cavity behind it, 0,48 wide like the real 357 × 480
    cavity of a 60 cm oven) — and a Ø 19 mm brushed-steel bar handle on two posts 3,8 cm off the glass. W × D × H
    largura × 0,068 (with the handle) × altura. Origin: bottom centre of the front on the cabinet face (y = 0); out
    towards −y (the body sits in the niche)."""
    m = mats_cozinha(mats)
    partes = []
    partes.append(_caixa(nome + "_moldura", largura, 0.018, altura, 0, -0.009, 0, m["coz_moldura"]))
    yv = -0.018 - 0.002                              # the glass: 4 mm, its face at y = −0,022
    zp = altura - painel                             # panel bottom
    partes.append(_caixa(nome + "_painel", largura - 0.003, 0.004, painel - 0.0025, 0, yv, zp + 0.001,
                         m["coz_vidro_preto"]))
    hd = zp - 0.002 - 0.0015
    partes.append(_caixa(nome + "_porta", largura - 0.003, 0.004, hd, 0, yv, 0.0015, m["coz_serigrafia"]))
    wj, hj = largura - 0.115, hd - 0.12
    partes.append(_caixa(nome + "_janela", wj, 0.0008, hj, 0, -0.0222, 0.045, m["coz_janela"], r=0.006))
    # control panel: display + clock digits, touch icons, control ring
    zm = zp + painel / 2
    partes.append(_caixa(nome + "_display", 0.125, 0.0006, 0.042, 0, -0.0222, zm - 0.021, m["coz_display"], r=0.002))
    for k, x in enumerate((-0.017, -0.0075, 0.0075, 0.017)):
        partes.append(_caixa(f"{nome}_digito{k}", 0.0065, 0.0003, 0.012, x, -0.0226, zm - 0.006, m["coz_digitos"],
                             r=0.0005))
    for k, z in enumerate((zm - 0.003, zm + 0.003)):
        partes.append(_caixa(f"{nome}_dois_pontos{k}", 0.0012, 0.0003, 0.0012, 0, -0.0226, z, m["coz_digitos"],
                             r=0.0004))
    for k, x in enumerate((-0.215, -0.19, -0.165, -0.14)):
        partes.append(_caixa(f"{nome}_icone{k}", 0.006, 0.0003, 0.006, x, -0.0224, zm - 0.003, m["coz_icone"],
                             r=0.001))
    xa = 0.17
    partes.append(_cilindro(nome + "_anel_comando", (xa, -0.022, zm), (xa, -0.034, zm), 0.021, m["coz_inox"], res=12))
    partes.append(_cilindro(nome + "_anel_centro", (xa, -0.0335, zm), (xa, -0.0345, zm), 0.0145, m["coz_display"],
                            res=12))
    # the bar handle on two posts
    zh = hd - 0.032
    for k, s in enumerate((-1, 1)):
        partes.append(_cilindro(f"{nome}_pega_apoio{k}", (s * (largura / 2 - 0.075), -0.021, zh),
                                (s * (largura / 2 - 0.075), -0.058, zh), 0.0065, m["coz_inox"]))
    partes.append(_cilindro(nome + "_pega", (-(largura / 2 - 0.055), -0.058, zh), ((largura / 2 - 0.055), -0.058, zh),
                            0.0095, m["coz_inox"], res=12))
    return G.juntar(nome, partes)


def _anel_impresso(nome, x, y, z, raio, mat, esp=0.0006):
    pts = [Vector((x + raio * math.cos(2 * math.pi * i / 64), y + raio * math.sin(2 * math.pi * i / 64), z))
           for i in range(64)]
    t = G.tubo(nome, pts, esp, res=2)
    t.data.splines[0].use_cyclic_u = True
    M.aplicar(t, mat)
    return t


def placa_inducao(nome="CQ_placa_inducao", largura=0.75, prof=0.50, mats=None):
    """Frameless induction hob in black glass with a polished bevelled edge (T2 80 cm: 0,75 × 0,50; T1 60 cm:
    0,60 × 0,50), 6 mm on the worktop: four cooking zones printed as thin grey rings (two Ø 0,18/0,16 on the left,
    Ø 0,21/0,145 on the right), a touch slider and four zone dots along the front. W × D × H largura × prof × 0,006.
    Origin: bottom centre; the controls at the front (−y)."""
    m = mats_cozinha(mats)
    partes = [_caixa(nome + "_vidro", largura, prof, 0.006, 0, 0, 0, m["coz_vidro_preto"], r=0.004)]
    zt = 0.0062
    dx = largura / 2 - 0.19 if largura > 0.65 else largura / 2 - 0.15
    for k, (x, y, d) in enumerate(((-dx, 0.11, 0.18), (-dx, -0.085, 0.16), (dx, 0.095, 0.21), (dx, -0.11, 0.145))):
        partes.append(_anel_impresso(f"{nome}_zona{k}", x, y, zt, d / 2, m["coz_icone"]))
    yc = -prof / 2 + 0.035
    partes.append(_caixa(nome + "_cursor", 0.20, 0.004, 0.0004, 0, yc, 0.006, m["coz_icone"], r=0.0015))
    for k, x in enumerate((-dx - 0.03, -dx + 0.03, dx - 0.03, dx + 0.03)):
        partes.append(_caixa(f"{nome}_tecla{k}", 0.008, 0.008, 0.0004, x, yc, 0.006, m["coz_icone"], r=0.004))
    return G.juntar(nome, partes)

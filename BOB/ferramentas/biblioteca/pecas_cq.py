"""Contemporâneo quente pieces (style sheet `conhecimento/design/estilos/contemporaneo-quente.md`).

- sofa_baixo: the low deep cream linen sofa on a recessed plinth (PEC-CQ-18; main reference REF-CQ-04).
- cadeirao_moldura: the bouclé lounge armchair inside a bent walnut frame (PEC-CQ-67; REF-CQ-24) — our reinterpretation
  of the wrap-frame language, not a copy of a product.
- almofada_solta: a throw pillow (thin edge, full belly, seam round the perimeter).
Dimensions are the sheets' estimates (seat 0,42, deep seat), to be approved in the close-up render beside the reference.
Origin of every piece: floor, centre; the front faces −y (as `interiores/catalogo.json`)."""
import math

import bmesh
import bpy
from mathutils import Vector, noise

from . import geometria as G
from . import materiais as M


def mats_cq():
    return {
        # the weave is scaled up (0,9 m tile) so the slubby linen reads at 1–3 m, as in REF-CQ-04 (lesson L4)
        "linho": M.textura("CQ_linho_creme", "rough_linen", 0.75, tinta="#DED1BD", rug_add=0.14, normal=1.5, sheen=0.7,
                           desgaste=0.35,
                           variacao=0.2),
        "linho_taupe": M.textura("CQ_linho_taupe", "rough_linen", 0.75, tinta="#A08F7C", rug_add=0.14, normal=1.5,
                                 desgaste=0.35,
                                 sheen=0.7, variacao=0.2),
        "veludo_oliva": M.textura("CQ_veludo_oliva", "velour_velvet", 0.28, tinta="#575236", rug_add=0.25, normal=0.8,
                                  sheen=0.45),
        "boucle": M.boucle("CQ_boucle_taupe", "#56412F", "#9A7E62", laco_mm=7.0, relevo=1.0),
        # Senhora da Hora T3 set (estilos.json t3): rust and sand washed linen, cream bouclé; the rug and its binding
        "linho_ferrugem": M.textura("CQ_linho_ferrugem", "rough_linen", 0.75, tinta="#8A4224", rug_add=0.14, normal=1.5,
                                    sheen=0.3, variacao=0.2, desgaste=0.2),
        "linho_areia": M.textura("CQ_linho_areia", "rough_linen", 0.75, tinta="#C8B596", rug_add=0.14, normal=1.5,
                                 sheen=0.6, variacao=0.2, desgaste=0.3),
        "boucle_creme": M.boucle("CQ_boucle_creme", "#CDBFA9", "#EFE6D7", laco_mm=6.0, relevo=0.9),
        "la_boucle": M.boucle("CQ_la_boucle_creme", "#B3A389", "#E2D6C2", laco_mm=10.0, relevo=1.8),
        # honed (amaciado) travertine: matt-satin, open pores — not polished
        "travertino": M.textura("CQ_travertino", "acg_Travertine009", 1.2, tinta="#D4C1A1", rug_mult=0.5, rug_add=0.42,
                                normal=1.7, variacao=0.14, desgaste=0.15),
        "latao": M.metal_escovado("CQ_latao_escovado", "#B48A52", 0.32, 0.7),
        "abajur": M.abajur_linho("CQ_abajur_linho", "#DCCBAE", 0.42),
        "opalino": M.simples("CQ_difusor_opalino", "#FBF3E6", rug=0.35, emissao="#FFD7A3", forca=4.0),
        "vidro_ambar": M.vidro("CQ_vidro_ambar", "#C9822F", 0.04),
        "filamento": M.simples("CQ_filamento", "#FFE2B0", rug=0.3, emissao="#FFB866", forca=25.0),
        # solid walnut for tables, chairs and cabinets: the veneer's natural figure, darkened, oiled satin
        "nogueira_macica": M.textura("CQ_nogueira_macica", "walnut_veneer", 1.1, rug_mult=0.55, rug_add=0.18, normal=0.6,
                                     coat=0.2, coat_rug=0.3, brilho=0.62, variacao=0.1),
        "led_quente": M.simples("CQ_led_quente", "#FFE6C4", rug=0.4, emissao="#FFC27A", forca=12.0),
        "ecra": M.simples("CQ_ecra_tv", "#050506", rug=0.08),
        "tv_corpo": M.simples("CQ_tv_corpo", "#1A1A1C", rug=0.45, metal=0.4),
        "debrum_ferrugem": M.textura("CQ_debrum_ferrugem", "rough_linen", 0.25, tinta="#7A3F27", rug_add=0.18, normal=1.6,
                                     sheen=0.35, variacao=0.15),
        "nogueira": M.textura("CQ_nogueira", "walnut_veneer", 1.0, tinta="#5C3F2B", rug_mult=0.6, rug_add=0.12,
                              normal=0.7, coat=0.3, coat_rug=0.22),
        "carvalho_escuro": M.textura("CQ_carvalho_fumado", "oak_veneer_01", 1.83, tinta="#6E5640", rug_mult=0.8, normal=0.5),
        # dining (REF-CQ-06): golden walnut staves for the table top, taupe plush for the chairs
        "nogueira_tabuas": M.nogueira_veios("CQ_nogueira_tabuas", largura_tabua=0.12),
        "veludo_taupe": M.veludo("CQ_veludo_taupe", "#8E7B69", tamanho_m=0.11, esmagado=0.4, normal=2.2),
        # bed linen (T3 q1): washed linen in warm white, a finer weave than the upholstery
        "lencol": M.textura("CQ_lencol_linho", "rough_linen", 0.55, tinta="#ECE5D8", rug_add=0.16, normal=1.1, sheen=0.5,
                            variacao=0.1, desgaste=0.12),
    }


def almofada_solta(nome, lado, mat, semente=0, espessura=0.03, cheio=0.085, largura=None, altura=None, repuxo=0.085,
                   perfil=2.6, raio=0.013, **extra):
    """A throw pillow built lying flat (front/back panels = top/bottom, seam on the perimeter), origin at its centre;
    stand it up by rotating about x."""
    c = G.almofada(nome, largura or lado, altura or lado, espessura, raio, crown=cheio, crown_baixo=cheio,
                   bulge=0.0, rugas=0.007, semente=semente, res=48, edge_frac=0.12, repuxo=repuxo, perfil=perfil,
                   **{"vincos": 2, **extra})
    for v in c.data.vertices:                    # recentre on z (built from the bottom)
        v.co.z -= espessura / 2
    M.aplicar(c, mat)
    return c


# throw pillows: (x as a fraction of the seat width/1,86, material, (width, height), z-turn °, leans on the previous one)
SOLTAS_CQ = [(-0.64, "linho_taupe", (0.50, 0.50), 5, False), (-0.42, "veludo_oliva", (0.42, 0.42), -4, True),
             (0.66, "linho", (0.52, 0.52), -6, False)]
SOLTAS_T3 = [(-0.66, "linho_ferrugem", (0.50, 0.50), 5, False), (-0.44, "linho_areia", (0.50, 0.50), -4, True),
             (0.68, "linho_ferrugem", (0.50, 0.50), -6, False), (0.42, "boucle_creme", (0.60, 0.30), 3, True)]


def sofa_baixo(nome="CQ_sofa_baixo", largura=2.30, prof=1.00, mats=None, altura=0.88, assentos=2, soltas=None,
               tecido="linho"):
    """Low deep sofa as REF-CQ-04 (largura × prof × altura overall, `assentos` seat cushions): a straight upholstered back panel as high as the back cushions, which lean on it;
    clean rounded arms (no bulges); thick fluffy seat cushions with a seam on the top edge only; recessed plinth.
    User 2026-11-28: no bulges on the arms or cushion edges, the back straight, cushions «mais fluffy»."""
    mats = mats or mats_cq()
    partes = []
    braco, plinto_h, deck_top, costas_top = 0.22, 0.07, 0.25, 0.73
    hw, hd = largura / 2, prof / 2
    pl = G.bloco(nome + "_plinto", largura - 0.14, prof - 0.14, plinto_h, 0.006)
    M.aplicar(pl, mats["carvalho_escuro"]); partes.append(pl)
    # ONE upholstered body: arms + straight back + seat deck fused, no joints (lesson L8); arms and back the same
    # height so the U reads as one continuous line
    alt = 0.64 - plinto_h
    corpo = G.corpo_unico(nome + "_corpo", [
        (braco, prof, alt, 0.075, (-(hw - braco / 2), 0, 0)),
        (braco, prof, alt, 0.075, (hw - braco / 2, 0, 0)),
        (largura - braco, 0.20, alt, 0.06, (0, hd - 0.10, 0)),
        (largura - braco, prof - 0.02, deck_top - plinto_h, 0.035, (0, 0, 0)),
    ])
    corpo.location.z = plinto_h; M.aplicar(corpo, mats[tecido]); partes.append(corpo)
    n, interior = assentos, largura - 2 * braco
    topo_assento = deck_top + 0.19 + 0.02            # seat cushion + crown
    # thick back cushions (user 2026-11-28: «demasiado finas»): ≈ 12 cm boxing at the edge, ≈ 27 cm at the belly,
    # rounded top edge, corners still pinched to a point — as REF-CQ-04 zoomed
    # plump pillow-like back cushions (lesson L21): ≈ 16 cm at the edge, ≈ 32 cm at the belly, soft round top
    esp_enc, cheio_enc, incl_enc = 0.16, 0.08, math.radians(8)
    alt_enc = (altura - topo_assento + 0.02) / math.cos(incl_enc)     # back cushions fill up to the overall height
    t_enc = esp_enc + 2 * cheio_enc
    y_enc = (hd - 0.20) - (t_enc / 2) * math.cos(incl_enc) + 0.012        # back belly on the back panel
    z_enc = topo_assento + (alt_enc / 2) * math.cos(incl_enc) - 0.02      # lower edge sunk 2 cm into the seat
    w = interior / n
    for i in range(n):
        x = -interior / 2 + w * (i + 0.5)
        # seat cushions as in the zoomed REF-CQ-04: a box cushion with tight edges (r ≈ 3 cm, not 9), a gently domed
        # top, an almost vertical front with vertical puckers (user 2026-11-28: corners «demasiado rounded»)
        sc = G.almofada(f"{nome}_assento{i}", w - 0.008, prof - 0.24, 0.19, 0.035, crown=0.042, crown_baixo=0.006,
                        bulge=0.015, rugas=0.003, pregas=0.0055, perfil=2.0, semente=10 + i,
                        vincos=4, vinco_prof=0.0055, vinco_larg=0.008, afundo=0.009 + 0.005 * i)  # used, not equally
        sc.location = (x, -0.11, deck_top); M.aplicar(sc, mats[tecido]); partes.append(sc)
        # back cushions are big knife-edge cushions (two panels sewn at the perimeter): thin crisp edge, full belly,
        # pointed top corners, leaning ≈ 8° on the straight back
        bc = almofada_solta(f"{nome}_encosto{i}", 1.0, mats[tecido], semente=20 + i, espessura=esp_enc,
                            # small radius: square outline ending in pointed corners (user 2026-12-02)
                            cheio=cheio_enc, largura=w - 0.012, altura=alt_enc, repuxo=0.055, perfil=2.4, raio=0.025,
                            vincos=5, vinco_prof=0.006, vinco_larg=0.009, vinco_base=0.008, cair=0.03 + 0.008 * i)
        bc.location = (x, y_enc, z_enc)
        bc.rotation_euler = (math.radians(90) - incl_enc, 0, 0)
        partes.append(bc)
    # throw pillows placed by contact, not by eye (user 2026-11-28: they collided with the sofa and each other):
    # each rests its lower edge on the seat and leans its back belly on the back cushion — or on the pillow behind —
    # with ≈ 1 cm of soft compression.
    inclin = math.radians(20)                         # from vertical
    esp, cheio = 0.03, 0.085
    t = esp + 2 * cheio                               # pillow thickness at its belly
    frente_encosto = y_enc - (t_enc / 2) * math.cos(incl_enc)   # the back cushions' front belly
    aperto, afundar = 0.012, 0.015

    def pousar(k, x, mk, tam, rz, apoio_y):
        lw, lh = tam
        c = almofada_solta(f"{nome}_solta{k}", lw, mats[mk], semente=40 + k, espessura=esp, cheio=cheio,
                           largura=lw, altura=lh)
        yc = apoio_y - (t / 2) * math.cos(inclin) + aperto
        zc = topo_assento + (lh / 2) * math.cos(inclin) - afundar
        c.location = (x, yc, zc)
        c.rotation_euler = (math.radians(90) - inclin, 0, math.radians(rz))
        partes.append(c)
        return yc - (t / 2) * math.cos(inclin)        # its front belly: where a pillow in front can lean

    k = interior / 1.86                               # pillow positions scale with the seat width
    frente = frente_encosto
    for j, (fx, mk, tam, rz, sobre) in enumerate(soltas or SOLTAS_CQ):
        frente = pousar(j, fx * k, mk, tam, rz, frente if sobre else frente_encosto)
    return G.juntar(nome, partes)


def cadeirao_moldura(nome="CQ_cadeirao_moldura", largura=0.92, prof=0.86, mats=None):
    """Plump bouclé body — a base, a continuous roll that forms the back and both arms, a crowned seat — held by a
    bent walnut frame: four posts and a U rail wrapping round the back at arm height, plus a low U rail."""
    mats = mats or mats_cq()
    partes = []
    hw, hd = largura / 2, prof / 2
    post, rail_z, rail_baixo_z = 0.046, 0.40, 0.10
    raio_u = 0.24
    hx, ty = hw - post / 2, hd - post / 2
    a45 = math.radians(45)                          # rear posts sit on the middle of the rail's back corners
    tras = (hx - raio_u + raio_u * math.sin(a45), ty - raio_u * (1 - math.cos(a45)))
    for sx in (-1, 1):
        for (px, py), h, nm in (((hx, -ty), 0.455, "F"), (tras, 0.44, "T")):
            p = G.bloco(f"{nome}_pe{nm}{sx}", post, post, h, 0.018, crown=0.003)
            p.location = (sx * px, py, 0)
            if nm == "T":
                p.rotation_euler.z = math.radians(45 * sx)
            M.aplicar(p, mats["nogueira"]); partes.append(p)
    for z, nm in ((rail_z, "alto"), (rail_baixo_z, "baixo")):
        pts = G.caminho_u(largura - post, prof - post, 0.24, -(hd - post / 2), hd - post / 2, z)
        t = G.tubo(f"{nome}_aro_{nm}", pts, 0.021, res=6)
        t.data.use_fill_caps = False                # the ends die inside the front posts
        M.aplicar(t, mats["nogueira"]); partes.append(t)
    inner_w, inner_d = largura - 2 * post - 0.012, prof - 2 * post - 0.012
    base = G.almofada(nome + "_corpo", inner_w - 0.09, inner_d - 0.09, 0.18, 0.08, crown=0.0, bulge=0.018, rugas=0.004,
                      semente=51)
    base.location.z = 0.13; M.aplicar(base, mats["boucle"]); partes.append(base)
    # the roll: one fat bolster along a U (back + arms), its front ends closed by spheres
    rr = 0.125
    pts = G.caminho_u(largura - post - 0.036 - 2 * rr + 0.02, inner_d, 0.20, -(inner_d / 2 - rr * 0.6),
                      inner_d / 2 - rr, 0.0)
    rolo = G.tubo(nome + "_rolo", pts, rr, res=8)
    rolo.data.use_fill_caps = False                 # open ends hidden inside the end spheres (no cap crease)
    rolo.location.z = 0.355 + rr
    M.aplicar(rolo, mats["boucle"]); partes.append(rolo)
    for p, q in ((pts[0], pts[1]), (pts[-1], pts[-2])):
        d = (q - p).normalized() * 0.012              # 1,2 cm into the roll
        bpy.ops.mesh.primitive_uv_sphere_add(radius=rr * 1.015, segments=48, ring_count=24,
                                             location=(p.x + d.x, p.y + d.y, 0.355 + rr))
        e = bpy.context.active_object
        e.name = nome + "_rolo_ponta"
        bpy.ops.object.shade_smooth()
        M.aplicar(e, mats["boucle"]); partes.append(e)
    # the seat fills the whole width between the rolls (sides tucked under them), below their top — lesson L5
    seat = G.almofada(nome + "_assento", inner_w - 0.02, inner_d - 0.04, 0.13, 0.06, crown=0.014,
                      crown_baixo=0.0, bulge=0.014, seam=0.005, rugas=0.002, semente=60)
    # its front stands 3–4 cm proud of the recessed body, in shadow below
    seat.location = (0, -0.015, 0.30); M.aplicar(seat, mats["boucle"]); partes.append(seat)
    return G.juntar(nome, partes)


def tapete_boucle(nome="CQ_tapete_boucle", largura=2.0, prof=2.0, mats=None, debrum=0.035, esp=0.012):
    """Warm-cream bouclé wool rug with a rust binding (Senhora da Hora T3 p_s_tapete, 2,00 × 2,00 × 12 mm): looped pile
    (procedural, ≈ 8 mm loops), a cloth binding band wrapping the edge, a gentle ripple and lifted corners so it lies
    like a real rug (lessons L21: imperfection by material). Origin: floor centre."""
    mats = mats or mats_cq()
    partes = []
    hw, hd = largura / 2, prof / 2
    corpo = G.almofada(nome + "_la", largura - 2 * debrum + 0.012, prof - 2 * debrum + 0.012, esp - 0.0015, 0.004,
                       crown=0.0012, crown_baixo=0.0, rugas=0.0007, res=40, edge_frac=0.08, semente=70)
    M.aplicar(corpo, mats["la_boucle"]); partes.append(corpo)
    b = esp
    anel = G.corpo_unico(nome + "_debrum", [
        (largura, debrum, b, 0.004, (0, -hd + debrum / 2, 0)), (largura, debrum, b, 0.004, (0, hd - debrum / 2, 0)),
        (debrum, prof, b, 0.004, (-hw + debrum / 2, 0, 0)), (debrum, prof, b, 0.004, (hw - debrum / 2, 0, 0)),
    ], voxel=0.0025, suavizar=1)                  # a flat cloth tape, not a rounded cord
    M.aplicar(anel, mats["debrum_ferrugem"]); partes.append(anel)
    ondas = bpy.data.textures.get("CQ_tapete_ondas") or bpy.data.textures.new("CQ_tapete_ondas", "CLOUDS")
    ondas.noise_scale = 0.45
    for o in (corpo, anel):                       # the same world-space ripple on wool and binding: only upwards
        d = o.modifiers.new("ondas", "DISPLACE")
        d.texture, d.direction, d.texture_coords = ondas, "Z", "GLOBAL"
        d.strength, d.mid_level = 0.014, 0.0
    return G.juntar(nome, partes)


def mesa_centro_travertino(nome="CQ_mesa_centro_travertino", largura=1.50, prof=0.90, altura=0.32, mats=None):
    """Honed travertine coffee table as REF-CQ-32 (PEC-CQ-31; Senhora da Hora T3 p_s_mesa_centro 1,00 × 0,55): a thick
    rounded-rectangle top (≈ 4,5 cm, bullnose edge r ≈ 2 cm, plan corners r ≈ 10 cm) on two recessed slab legs with
    rounded edges — all the same stone so it reads as one monolith. Origin: floor centre."""
    mats = mats or mats_cq()
    partes = []
    # low, large and slim (user 2026-12-02, lesson L22): 1,50 × 0,90, top 3,5 cm with a 1,5 cm bullnose
    topo_h = 0.035
    topo = G.prisma_arredondado(nome + "_tampo", largura, prof, topo_h, 0.11, 0.015)
    topo.location.z += altura - topo_h
    M.aplicar(topo, mats["travertino"]); partes.append(topo)
    perna_h = altura - topo_h + 0.004
    for s in (-1, 1):
        pe = G.prisma_arredondado(f"{nome}_pe{'E' if s < 0 else 'D'}", 0.10, prof * 0.66, perna_h, 0.035, 0.012)
        pe.location.x = s * (largura / 2 - 0.28)
        M.aplicar(pe, mats["travertino"]); partes.append(pe)
    return G.juntar(nome, partes)


LUZ_2700K = (1.0, 0.70, 0.42)          # a warm 2700 K lamp, as linear RGB


def _luz(nome, tipo, energia, pos, tamanho=0.02, rot=(0, 0, 0)):
    ld = bpy.data.lights.new(nome, tipo)
    ld.energy = energia
    ld.color = LUZ_2700K
    if tipo == "AREA":
        ld.shape = "RECTANGLE"
        ld.size, ld.size_y = tamanho
    else:
        ld.shadow_soft_size = tamanho
    lo = bpy.data.objects.new(nome, ld)
    bpy.context.scene.collection.objects.link(lo)
    lo.location, lo.rotation_euler = pos, rot
    return lo


def candeeiro_pe(nome="CQ_candeeiro_pe", altura=1.60, abajur_d=0.30, mats=None, topo=0.78):
    """Reading floor lamp (T3 p_s_candeeiro_pe; PEC-CQ-43, REF-CQ-32): brushed-brass disc base and thin straight stem,
    a tapered linen drum shade that glows warm (2700 K bulb inside). Footprint ≈ the shade (Ø 0,30), origin floor centre."""
    mats = mats or mats_cq()
    partes = []
    base = G.prisma_arredondado(nome + "_base", 0.26, 0.26, 0.018, 0.13, 0.006)
    M.aplicar(base, mats["latao"]); partes.append(base)
    h_ab = 0.26
    z_ab = altura - h_ab
    haste = G.tubo(nome + "_haste", [Vector((0, 0, 0.015)), Vector((0, 0, z_ab + 0.06))], 0.008, res=6)
    M.aplicar(haste, mats["latao"]); partes.append(haste)
    bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=abajur_d / 2, radius2=abajur_d / 2 * topo, depth=h_ab,
                                    end_fill_type="NOTHING", location=(0, 0, z_ab + h_ab / 2))
    ab = bpy.context.active_object
    ab.name = nome + "_abajur"
    sol = ab.modifiers.new("espessura", "SOLIDIFY"); sol.thickness = 0.0025
    bpy.ops.object.shade_smooth()
    M.aplicar(ab, mats["abajur"]); partes.append(ab)
    for z, r in ((z_ab, abajur_d / 2), (z_ab + h_ab, abajur_d / 2 * topo)):   # thin brass rims, as a real shade
        bpy.ops.mesh.primitive_torus_add(major_radius=r + 0.001, minor_radius=0.0022, major_segments=96,
                                         minor_segments=8, location=(0, 0, z))
        aro = bpy.context.active_object
        aro.name = nome + "_aro"
        M.aplicar(aro, mats["latao"]); partes.append(aro)
    partes.append(_luz(nome + "_lampada", "POINT", 22, (0, 0, z_ab + h_ab * 0.45), 0.025))
    return G.juntar(nome, partes)


def pendente_linear(nome="CQ_pendente_linear", comprimento=1.10, altura_base=1.55, teto=2.50, mats=None):
    """Linear pendant over the dining table (T3 p_s_pendente): a slim brushed-brass bar 1,10 × 0,06 × 0,045 with an opal
    diffuser glowing warm underneath (2700 K), hung by two fine cables from small brass canopies. Origin: floor
    centre below it (z = 0), so altura_base and teto are absolute heights."""
    mats = mats or mats_cq()
    partes = []
    barra = G.prisma_arredondado(nome + "_barra", comprimento, 0.06, 0.045, 0.02, 0.006)
    barra.location.z += altura_base + 0.008
    M.aplicar(barra, mats["latao"]); partes.append(barra)
    dif = G.prisma_arredondado(nome + "_difusor", comprimento - 0.03, 0.045, 0.012, 0.015, 0.005)
    dif.location.z += altura_base
    M.aplicar(dif, mats["opalino"]); partes.append(dif)
    for s in (-1, 1):
        x = s * (comprimento / 2 - 0.12)
        cabo = G.tubo(f"{nome}_cabo{s}", [Vector((x, 0, altura_base + 0.05)), Vector((x, 0, teto - 0.01))], 0.0009, res=3)
        M.aplicar(cabo, mats["latao"]); partes.append(cabo)
        flor = G.prisma_arredondado(f"{nome}_florao{s}", 0.07, 0.07, 0.012, 0.035, 0.003)
        flor.location = (x, 0, teto - 0.006)
        M.aplicar(flor, mats["latao"]); partes.append(flor)
    partes.append(_luz(nome + "_luz", "AREA", 35, (0, 0, altura_base - 0.005), (comprimento - 0.05, 0.04),
                       rot=(math.radians(180), 0, 0)))
    return G.juntar(nome, partes)


def pendente_globo(nome="CQ_pendente_globo", diametro=0.20, altura_base=1.65, teto=2.50, mats=None):
    """Small pendant for the kitchen pass-through (T3 p_k_pendente, user 2026-12-02: «3 globos, âmbar»): an amber glass
    globe Ø 0,20 with a filament bulb inside (2700 K), a short brass neck, a thin brass rod and a ceiling rose.
    altura_base = height of the globe's bottom (≈ 0,75 above a 0,90 counter); origin: floor below it."""
    mats = mats or mats_cq()
    partes = []
    r = diametro / 2
    zc = altura_base + r
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=64, ring_count=32, location=(0, 0, zc))
    g = bpy.context.active_object
    g.name = nome + "_globo"
    sol = g.modifiers.new("vidro", "SOLIDIFY"); sol.thickness = 0.003; sol.offset = -1
    bpy.ops.object.shade_smooth()
    M.aplicar(g, mats["vidro_ambar"]); partes.append(g)
    pesc = G.prisma_arredondado(nome + "_pescoco", 0.045, 0.045, 0.045, 0.0225, 0.004)
    pesc.location.z += zc + r - 0.012
    M.aplicar(pesc, mats["latao"]); partes.append(pesc)
    haste = G.tubo(nome + "_haste", [Vector((0, 0, zc + r + 0.03)), Vector((0, 0, teto - 0.01))], 0.004, res=6)
    M.aplicar(haste, mats["latao"]); partes.append(haste)
    flor = G.prisma_arredondado(nome + "_florao", 0.09, 0.09, 0.015, 0.045, 0.004)
    flor.location.z = teto - 0.015
    M.aplicar(flor, mats["latao"]); partes.append(flor)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.022, segments=24, ring_count=12, location=(0, 0, zc + 0.01))
    fil = bpy.context.active_object
    fil.name = nome + "_filamento"
    fil.scale = (0.8, 0.8, 1.3)
    M.aplicar(fil, mats["filamento"]); partes.append(fil)
    partes.append(_luz(nome + "_lampada", "POINT", 14, (0, 0, zc), 0.015))
    return G.juntar(nome, partes)


def mesa_jantar_oval(nome="CQ_mesa_jantar_oval", comprimento=1.80, largura=0.90, altura=0.75, mats=None):
    """Racetrack dining table in solid walnut as REF-CQ-06 (PEC-CQ-16; T3 p_s_mesa 1,80 × 0,90 × 0,75): a 4,5 cm top with
    semicircular ends and an eased edge, on two pairs of rounded slab legs near the middle. Origin: floor centre, the
    long side along x."""
    mats = mats or mats_cq()
    partes = []
    topo_h = 0.045
    topo = G.prisma_arredondado(nome + "_tampo", comprimento, largura, topo_h, largura / 2, 0.015)
    topo.location.z += altura - topo_h
    M.aplicar(topo, mats["nogueira_tabuas"]); partes.append(topo)       # staves 12 cm, as REF-CQ-06
    perna_h = altura - topo_h + 0.003
    for sx in (-1, 1):
        for sy in (-1, 1):
            pe = G.prisma_arredondado(f"{nome}_pe{sx}{sy}", 0.065, 0.19, perna_h, 0.03, 0.01)
            pe.location.x, pe.location.y = sx * comprimento * 0.22, sy * 0.115
            M.aplicar(pe, mats["nogueira_macica"]); partes.append(pe)
    return G.juntar(nome, partes)


def _almofada_planta(nome, hx, hy, altura, r, crown, n=2.8, estreita=0.12, bojo=0.015, pontos=96, semente=81):
    """A seat cushion with a clean soft plan — a rounded trapezoid (superellipse exponent n, `estreita` narrower at the
    back +y, the front edge bowed forward by `bojo`) — round edges of radius r all round and a domed top (`crown`).
    Built as one smooth loft, so its corners carry no pinches (user 2026-12-04: «has some things on the corners that are
    not supposed to be there»). Origin: bottom centre."""
    def contorno(th):
        c, s = math.cos(th), math.sin(th)
        u, w = math.copysign(abs(c) ** (2 / n), c), math.copysign(abs(s) ** (2 / n), s)
        return Vector((u * hx * (1 - estreita * (w + 1) / 2), w * hy - bojo * max(0.0, -w) * (1 - u * u), 0.0))

    base, nor = [], []
    for k in range(pontos):
        th = 2 * math.pi * k / pontos
        p = contorno(th)
        t = (contorno(th + 1e-4) - contorno(th - 1e-4)).normalized()
        base.append(p)
        nor.append(Vector((t.y, -t.x, 0.0)))

    def anel(d, z):
        return [p - nn * d + Vector((0, 0, z)) for p, nn in zip(base, nor)]

    def escala(s, z, d=r):
        return [(p - nn * d) * s + Vector((0, 0, z)) for p, nn in zip(base, nor)]

    aneis = [escala(s, 0.0) for s in (0.15, 0.5, 0.85)]
    for i in range(7):                                    # the bottom edge round
        f = math.radians(90 * i / 6)
        aneis.append(anel(r * (1 - math.sin(f)), r * (1 - math.cos(f))))
    for i in range(7):                                    # the top edge round
        f = math.radians(90 * i / 6)
        aneis.append(anel(r * (1 - math.cos(f)), altura - r + r * math.sin(f)))
    for s in (0.92, 0.78, 0.6, 0.4, 0.2, 0.06):           # the domed top
        aneis.append(escala(s, altura + crown * (1 - s * s)))
    bm = bmesh.new()
    rings = [[bm.verts.new(p) for p in rg] for rg in aneis]
    for i in range(len(rings) - 1):
        for k in range(pontos):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % pontos], rings[i + 1][(k + 1) % pontos], rings[i + 1][k]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    sd = Vector((semente * 1.7, semente * 0.3, 0))
    for v in bm.verts:                                    # a touch of softness in the cover
        if v.co.z > altura * 0.5:
            v.co.z += 0.0015 * noise.noise(v.co * 18 + sd)
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    for f in me.polygons:
        f.use_smooth = True
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    sub = ob.modifiers.new("suave", "SUBSURF")
    sub.levels = sub.render_levels = 2
    return ob


def _centro_u(a, b, cy, e):
    """Centre line of the chair back: a superellipse U (exponent e > 2: a flatter back, rounded corners, straighter
    sides), x = a·|cosθ|^(2/e), y = cy + b·|sinθ|^(2/e) with signs."""
    def f(th):
        c, s = math.cos(th), math.sin(th)
        return Vector((a * math.copysign(abs(c) ** (2 / e), c), cy + b * math.copysign(abs(s) ** (2 / e), s), 0.0))
    return f


def _banda_costas(nome, a, b, cy, z_topo, alturas, espessuras, th0, n=96, seg=20, expo=2.6, e_planta=2.6):
    """The upholstered back of the dining chair: a soft band swept along a U seen from above (`_centro_u`, θ from th0 to
    π − th0) — not a half circle — tallest and thickest at the back and tapering towards the tips, which end in rounded
    caps; its section is a soft superellipse, its top edge level at z_topo. alturas / espessuras = (back, tip)."""
    centro = _centro_u(a, b, cy, e_planta)

    def anel(th, f=1.0, avanco=0.0, sinal=0):
        s = abs(th - math.pi / 2) / (math.pi / 2 - th0)
        h = alturas[0] - (alturas[0] - alturas[1]) * s ** 1.5
        w = espessuras[0] - (espessuras[0] - espessuras[1]) * s ** 1.5
        p = centro(th) + Vector((0, 0, z_topo - h / 2))
        t = (centro(th + 1e-4) - centro(th - 1e-4)).normalized()
        nn = Vector((t.y, -t.x, 0.0))                     # outwards (the arc runs anticlockwise)
        p += t * (sinal * avanco)
        pts = []
        for k in range(seg):
            q = 2 * math.pi * k / seg
            c, sn = math.cos(q), math.sin(q)
            ex = math.copysign(abs(c) ** (2 / expo), c) * (w / 2) * f
            ez = math.copysign(abs(sn) ** (2 / expo), sn) * (h / 2) * (0.35 + 0.65 * f)
            pts.append(p + nn * ex + Vector((0, 0, ez)))
        return pts, w

    th1 = math.pi - th0
    aneis = []
    _, w0 = anel(th0)
    for i in range(6, 0, -1):                    # rounded cap at the start, built outwards → inwards
        phi = (math.pi / 2) * i / 6
        aneis.append(anel(th0, max(0.06, math.cos(phi)), (w0 / 2) * math.sin(phi), -1)[0])
    for i in range(n + 1):
        aneis.append(anel(th0 + (th1 - th0) * i / n)[0])
    _, w1 = anel(th1)
    for i in range(1, 7):                        # and at the end
        phi = (math.pi / 2) * i / 6
        aneis.append(anel(th1, max(0.06, math.cos(phi)), (w1 / 2) * math.sin(phi), 1)[0])
    bm = bmesh.new()
    rings = [[bm.verts.new(p) for p in r] for r in aneis]
    for i in range(len(rings) - 1):
        for k in range(seg):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % seg], rings[i + 1][(k + 1) % seg], rings[i + 1][k]))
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
    return ob


def cadeira_jantar(nome="CQ_cadeira_jantar", largura=0.50, prof=0.52, altura=0.76, assento=0.46, mats=None,
                   estofo="veludo_taupe"):
    """Dining chair as REF-CQ-06 (PEC-CQ-24; T3 p_s_cad), 0,50 × 0,52 × 0,76, seat 0,46, in taupe plush velvet:
    - the back: a soft upholstered band on a shallow circular arc seen from above (R 0,26, ≈ 140°: the lower part of a
      circle, not a U nor a half circle), 0,19 high and 11 cm thick at the back, narrowing to 0,10 × 0,065 at the tips,
      which end rounded; its top edge level (user 2026-12-04: «not a semi circle … more like the bottom part of the
      circle and then they narrow on the tips and are rounded in the tips aswell is a smooth edge»);
    - the seat: a thick cushion (9,5 cm, domed) whose plan is a soft rounded trapezoid, wider at the front, front edge
      bowed («it is not a rectangle»), sitting on four walnut arms that cross in the middle — the cushion is the seat;
    - four round tapered walnut legs; the rear legs stand behind the seat cushion and carry the back.
    Origin: floor centre; front −y."""
    mats = mats or mats_cq()
    partes = []
    est = mats[estofo]
    # a shallow circular arc — the lower part of a circle, ≈ 140° — not a U (user 2026-12-04: «still too much of an U
    # needs to be like the bottom part of a circle not half a circle»)
    a = b = 0.26
    th0 = math.radians(20)
    cy = prof / 2 - 0.055 - b                         # the back of the arc: its outer face at the chair's depth
    th_perna = math.acos(0.165 / a)                   # rear legs at x ±0,165
    pl = _centro_u(a, b, cy, 2.0)(th_perna)
    lxt, lyt = pl.x, pl.y                             # rear legs under the band
    lxf, lyf = largura / 2 - 0.07, -prof / 2 + 0.06
    altura_almofada = 0.095
    z_cruz = assento - altura_almofada                # the cross the cushion sits on
    # user 2026-12-04: the back «needs to be thicker» and closer to the seat («back wood pieces … a little smaller»)
    alturas, espessuras = (0.19, 0.10), (0.11, 0.065)
    s_perna = abs(th_perna - math.pi / 2) / (math.pi / 2 - th0)
    base_banda = altura - (alturas[0] - (alturas[0] - alturas[1]) * s_perna ** 1.5)
    for x, y, topo in ((lxf, lyf, z_cruz), (-lxf, lyf, z_cruz),
                       (lxt, lyt, base_banda + 0.02), (-lxt, lyt, base_banda + 0.02)):
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.012, radius2=0.017, depth=topo, location=(x, y, topo / 2))
        perna = bpy.context.active_object
        perna.name = f"{nome}_perna{int(x * 100)}_{int(y * 100)}"
        bev = perna.modifiers.new("bisel", "BEVEL"); bev.width = 0.003; bev.segments = 2
        bpy.ops.object.shade_smooth()
        M.aplicar(perna, mats["nogueira_macica"]); partes.append(perna)
    # the base: four walnut arms from the legs crossing in the middle (two diagonals), the cushion sits on them and IS
    # the seat (user 2026-12-04: «the base of the chair is just 4 pieces of wood that cross in the middle and the
    # pillow sits on top of that»)
    for (x0, y0), (x1, y1), k in (((-lxf, lyf), (lxt, lyt), 0), ((lxf, lyf), (-lxt, lyt), 1)):
        comp = math.hypot(x1 - x0, y1 - y0)
        br = G.prisma_arredondado(f"{nome}_cruz{k}", comp, 0.034, 0.028, 0.008, 0.006)
        br.location.x, br.location.y = (x0 + x1) / 2, (y0 + y1) / 2
        br.location.z += z_cruz - 0.028 - 0.004 * k        # the second arm just under the first where they cross
        br.rotation_euler.z = math.atan2(y1 - y0, x1 - x0)
        M.aplicar(br, mats["nogueira_macica"]); partes.append(br)
    # a bigger seat reaching back to the rear legs (user 2026-12-04: «bigger and more close to the back wood pieces»):
    # its rounded back edge passes just in front of each leg and between them reaches the legs' line
    frente = -prof / 2 - 0.005
    fim = lyt + 0.015
    seat = _almofada_planta(nome + "_assento", largura / 2 - 0.004, (fim - frente) / 2, altura_almofada, 0.032, 0.024)
    seat.location = (0, (fim + frente) / 2, z_cruz)
    M.aplicar(seat, est); partes.append(seat)
    banda = _banda_costas(nome + "_costas", a, b, cy, altura, alturas, espessuras, th0, expo=2.2, e_planta=2.0)
    M.aplicar(banda, est); partes.append(banda)
    return G.juntar(nome, partes)


def aparador_canelado(nome="CQ_aparador_canelado", largura=1.60, prof=0.42, altura=0.75, portas=4, mats=None):
    """Low sideboard (T3 p_s_aparador 1,60 × 0,42 × 0,75; fluted walnut like REF-CQ-07): a walnut carcass on a recessed
    shadow plinth, four doors with vertical half-round flutes (≈ 2,4 cm) and 3 mm gaps, a 3 cm honed travertine top
    with an eased edge. Origin: floor centre; front −y."""
    mats = mats or mats_cq()
    partes = []
    plinto_h, topo_h = 0.07, 0.03
    pl = G.prisma_arredondado(nome + "_plinto", largura - 0.08, prof - 0.08, plinto_h, 0.005, 0.003)
    M.aplicar(pl, mats["carvalho_escuro"]); partes.append(pl)
    corpo_h = altura - plinto_h - topo_h
    cx = G.prisma_arredondado(nome + "_caixa", largura - 0.01, prof - 0.03, corpo_h, 0.006, 0.003)
    cx.location.z += plinto_h
    cx.location.y = 0.015
    M.aplicar(cx, mats["nogueira_macica"]); partes.append(cx)
    folga, flauta = 0.003, 0.024
    pw = (largura - 0.01 - folga * (portas + 1)) / portas
    ph = corpo_h - 2 * folga
    y_frente = -(prof / 2) + 0.012
    for i in range(portas):
        x0 = -(largura - 0.01) / 2 + folga + i * (pw + folga)
        porta = G.prisma_arredondado(f"{nome}_porta{i}", pw, 0.018, ph, 0.002, 0.002)
        porta.location = (x0 + pw / 2, y_frente + 0.009, plinto_h + folga + ph / 2)
        M.aplicar(porta, mats["nogueira_macica"]); partes.append(porta)
        n = max(1, int(pw / flauta))
        passo = pw / n
        for k in range(n):                     # half-round flutes standing proud of the door face
            x = x0 + passo * (k + 0.5)
            bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=passo / 2 * 0.96, depth=ph - 0.012,
                                                location=(x, y_frente, plinto_h + folga + ph / 2))
            fl = bpy.context.active_object
            fl.name = f"{nome}_flauta{i}_{k}"
            fl.scale.y = 0.45
            bpy.ops.object.shade_smooth()
            M.aplicar(fl, mats["nogueira_macica"]); partes.append(fl)
    topo = G.prisma_arredondado(nome + "_tampo", largura + 0.01, prof + 0.005, topo_h, 0.01, 0.006)
    topo.location.z += altura - topo_h
    M.aplicar(topo, mats["travertino"]); partes.append(topo)
    return G.juntar(nome, partes)


def movel_tv_suspenso(nome="CQ_movel_tv", largura=1.60, prof=0.40, altura=0.35, base=0.25, mats=None, led=True,
                      madeira="nogueira_macica"):
    """Wall-hung walnut TV unit (T3 p_s_movel_tv 1,60 × 0,40 × 0,35, bottom at 0,25; PEC-CQ-14, REF-CQ-05): a slim
    handleless box with three push-open fronts (3 mm shadow gaps) and a warm LED line set back underneath that washes
    the wall and floor (2700 K). Origin: floor below its centre; back against the wall at +y."""
    mats = mats or mats_cq()
    partes = []
    cx = G.prisma_arredondado(nome + "_caixa", largura, prof - 0.02, altura, 0.004, 0.003)
    cx.location = (0, 0.01, base + altura / 2)       # prism origin: mid-height
    M.aplicar(cx, mats[madeira]); partes.append(cx)
    n, folga = 3, 0.003
    fw = (largura - folga * (n + 1)) / n
    for i in range(n):
        f = G.prisma_arredondado(f"{nome}_frente{i}", fw, 0.02, altura - 2 * folga, 0.002, 0.002)
        f.location = (-largura / 2 + folga + fw / 2 + i * (fw + folga), -prof / 2 + 0.01, base + altura / 2)
        M.aplicar(f, mats[madeira]); partes.append(f)
    if led:                                          # off where the room already has its one light line (minimal T2)
        fita = G.prisma_arredondado(nome + "_led", largura - 0.12, 0.012, 0.006, 0.003, 0.002)
        fita.location = (0, -prof / 2 + 0.09, base - 0.004)
        M.aplicar(fita, mats["led_quente"]); partes.append(fita)
        partes.append(_luz(nome + "_luz_led", "AREA", 30, (0, -prof / 2 + 0.09, base - 0.01), (largura - 0.14, 0.02),
                           rot=(math.radians(180), 0, 0)))
    return G.juntar(nome, partes)


def televisor(nome="CQ_tv", polegadas=65, mats=None):
    """Wall-mounted flat TV (T3 p_s_tv 65''): thin black body, glossy screen, 6 mm bezel. Origin: bottom centre on the
    wall (+y = wall side), so place its bottom at the wanted height (≈ 0,95–1,05 above the floor for 65'')."""
    mats = mats or mats_cq()
    partes = []
    diag = polegadas * 0.0254
    w, h = diag * 16 / math.hypot(16, 9), diag * 9 / math.hypot(16, 9)
    corpo = G.prisma_arredondado(nome + "_corpo", w, 0.028, h, 0.004, 0.002)
    M.aplicar(corpo, mats["tv_corpo"]); partes.append(corpo)
    ecra = G.prisma_arredondado(nome + "_ecra", w - 0.012, 0.002, h - 0.012, 0.002, 0.0005)
    ecra.location = (0, -0.0145, h / 2)              # the screen on the body, not below it
    M.aplicar(ecra, mats["ecra"]); partes.append(ecra)
    return G.juntar(nome, partes)


# --- T3 master bedroom (q1) -----------------------------------------------------------------------------------------

def cabeceira_painel(nome="CQ_cabeceira", largura=1.66, altura=1.15, esp=0.06, mats=None, led=True,
                     tecido="linho_areia"):
    """Upholstered headboard panel as wide as the bed (T3 p_q1_cabeceira 1,66 x 0,06 x 1,15 — user 2026-12-02: «deve ser
    apenas da largura da cama e não da largura da cama+mesinha de cabeceira»; it was 2,20) in sand linen: soft rounded edges, gently filled faces, a warm LED line on its top back edge washing the wall above
    (2700 K). Origin: floor centre; the back (+y) against the wall."""
    mats = mats or mats_cq()
    partes = []
    p = G.almofada(nome + "_painel", largura, esp, altura, 0.025, crown=0.0, bulge=0.010, rugas=0.0015, res=36,
                   semente=90)
    M.aplicar(p, mats[tecido]); partes.append(p)
    if not led:                                      # T2 minimal: no light line on the headboard
        return G.juntar(nome, partes)
    fita = G.prisma_arredondado(nome + "_led", largura - 0.12, 0.008, 0.006, 0.003, 0.002)
    fita.location.y = esp / 2 - 0.008
    fita.location.z += altura - 0.002
    M.aplicar(fita, mats["led_quente"]); partes.append(fita)
    # the wash: a thin area light just above the top back edge, aimed up the wall
    partes.append(_luz(nome + "_luz_led", "AREA", 6, (0, esp / 2 - 0.012, altura + 0.006), (largura - 0.14, 0.012),
                       rot=(math.radians(180), 0, 0)))
    return G.juntar(nome, partes)


def cama_estofada(nome="CQ_cama_estofada", colchao=(1.60, 1.90), mats=None):
    """Double bed on an upholstered sand-linen platform (T3 p_q1_cama: 1,60 x 1,90 mattress, 1,66 x 1,96 base): one soft
    rounded base 0,30 high, a 0,22 mattress in a warm-white linen fitted sheet (top ≈ 0,51–0,52). The bedding is
    separate (decoracao_cq: edredao, manta_pes, almofadas_cama), all with the same origin.
    Origin: floor centre; the head at +y (against the headboard), the foot at −y."""
    mats = mats or mats_cq()
    partes = []
    cw, cl = colchao
    base_h = 0.30
    base = G.almofada(nome + "_estrado", cw + 0.06, cl + 0.06, base_h, 0.04, crown=0.004, bulge=0.008, rugas=0.0015,
                      res=40, semente=91)
    M.aplicar(base, mats["linho_areia"]); partes.append(base)
    col = G.almofada(nome + "_colchao", cw, cl, 0.22, 0.05, crown=0.01, bulge=0.01, rugas=0.002, res=40, semente=92)
    col.location.z = base_h - 0.01
    M.aplicar(col, mats["lencol"]); partes.append(col)
    return G.juntar(nome, partes)


def mesa_cabeceira(nome="CQ_mesa_cabeceira", largura=0.45, prof=0.40, altura=0.50, mats=None,
                   madeira="nogueira_macica"):
    """Walnut bedside table with one drawer (T3 p_q1_mc 0,45 x 0,40 x 0,50): a top board over a drawer whose front stops
    1,8 cm short of it (the finger-pull recess, no handle), an open niche below between two side boards, on a recessed
    dark plinth 4 cm high. Origin: floor centre; front −y."""
    mats = mats or mats_cq()
    partes = []
    hw, hp, t = largura / 2, prof / 2, 0.02
    plinto, z_nicho = 0.04, 0.30
    puxador = 0.018

    def tabua(n, sx, sy, sz, x, y, z0, mat=None, r=0.003):
        b = G.prisma_arredondado(f"{nome}_{n}", sx, sy, sz, r, r)
        b.location.x, b.location.y = x, y
        b.location.z += z0
        M.aplicar(b, mats[mat or madeira]); partes.append(b)
        return b

    tabua("plinto", largura - 0.06, prof - 0.06, plinto, 0, 0, 0, "carvalho_escuro", 0.004)
    tabua("fundo", largura, prof, t, 0, 0, plinto)
    for s, n in ((-1, "lado_esq"), (1, "lado_dir")):
        tabua(n, t, prof, z_nicho - plinto - t, s * (hw - t / 2), 0, plinto + t)
    tabua("costas", largura - 2 * t, 0.012, z_nicho - plinto - t, 0, hp - 0.006, plinto + t)
    # the drawer block: its carcass 2 cm behind the drawer front, the top board over it
    tabua("caixa_gaveta", largura, prof - 0.02, altura - t - z_nicho, 0, 0.01, z_nicho)
    tabua("tampo", largura, prof, t, 0, 0, altura - t)
    tabua("gaveta", largura - 0.006, 0.02, altura - t - puxador - z_nicho - 0.003, 0, -hp + 0.01, z_nicho + 0.003)
    return G.juntar(nome, partes)

"""Contemporâneo quente pieces (style sheet `conhecimento/design/estilos/contemporaneo-quente.md`).

- sofa_baixo: the low deep cream linen sofa on a recessed plinth (PEC-CQ-18; main reference REF-CQ-04).
- cadeirao_moldura: the bouclé lounge armchair inside a bent walnut frame (PEC-CQ-67; REF-CQ-24) — our reinterpretation
  of the wrap-frame language, not a copy of a product.
- almofada_solta: a throw pillow (thin edge, full belly, seam round the perimeter).
Dimensions are the sheets' estimates (seat 0,42, deep seat), to be approved in the close-up render beside the reference.
Origin of every piece: floor, centre; the front faces −y (as `interiores/catalogo.json`)."""
import math

import bpy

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
        "linho_ferrugem": M.textura("CQ_linho_ferrugem", "rough_linen", 0.75, tinta="#94502F", rug_add=0.14, normal=1.5,
                                    sheen=0.6, variacao=0.2, desgaste=0.3),
        "linho_areia": M.textura("CQ_linho_areia", "rough_linen", 0.75, tinta="#C8B596", rug_add=0.14, normal=1.5,
                                 sheen=0.6, variacao=0.2, desgaste=0.3),
        "boucle_creme": M.boucle("CQ_boucle_creme", "#CDBFA9", "#EFE6D7", laco_mm=6.0, relevo=0.9),
        "la_boucle": M.boucle("CQ_la_boucle_creme", "#B3A389", "#E2D6C2", laco_mm=10.0, relevo=1.8),
        # honed (amaciado) travertine: matt-satin, open pores — not polished
        "travertino": M.textura("CQ_travertino", "acg_Travertine009", 1.2, tinta="#D4C1A1", rug_mult=0.5, rug_add=0.42,
                                normal=1.7, variacao=0.14, desgaste=0.15),
        "debrum_ferrugem": M.textura("CQ_debrum_ferrugem", "rough_linen", 0.25, tinta="#7A3F27", rug_add=0.18, normal=1.6,
                                     sheen=0.35, variacao=0.15),
        "nogueira": M.textura("CQ_nogueira", "walnut_veneer", 1.0, tinta="#5C3F2B", rug_mult=0.6, rug_add=0.12,
                              normal=0.7, coat=0.3, coat_rug=0.22),
        "carvalho_escuro": M.textura("CQ_carvalho_fumado", "oak_veneer_01", 1.83, tinta="#6E5640", rug_mult=0.8, normal=0.5),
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


def sofa_baixo(nome="CQ_sofa_baixo", largura=2.30, prof=1.00, mats=None, altura=0.88, assentos=2, soltas=None):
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
    corpo.location.z = plinto_h; M.aplicar(corpo, mats["linho"]); partes.append(corpo)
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
        sc.location = (x, -0.11, deck_top); M.aplicar(sc, mats["linho"]); partes.append(sc)
        # back cushions are big knife-edge cushions (two panels sewn at the perimeter): thin crisp edge, full belly,
        # pointed top corners, leaning ≈ 8° on the straight back
        bc = almofada_solta(f"{nome}_encosto{i}", 1.0, mats["linho"], semente=20 + i, espessura=esp_enc,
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


def mesa_centro_travertino(nome="CQ_mesa_centro_travertino", largura=1.20, prof=1.00, altura=0.32, mats=None):
    """Honed travertine coffee table as REF-CQ-32 (PEC-CQ-31; Senhora da Hora T3 p_s_mesa_centro 1,00 × 0,55): a thick
    rounded-rectangle top (≈ 4,5 cm, bullnose edge r ≈ 2 cm, plan corners r ≈ 10 cm) on two recessed slab legs with
    rounded edges — all the same stone so it reads as one monolith. Origin: floor centre."""
    mats = mats or mats_cq()
    partes = []
    # low, large and slim (user 2026-12-02, lesson L22): 1,20 × 1,00, top 3,5 cm with a 1,5 cm bullnose
    topo_h = 0.035
    topo = G.prisma_arredondado(nome + "_tampo", largura, prof, topo_h, 0.11, 0.015)
    topo.location.z += altura - topo_h
    M.aplicar(topo, mats["travertino"]); partes.append(topo)
    perna_h = altura - topo_h + 0.004
    for s in (-1, 1):
        pe = G.prisma_arredondado(f"{nome}_pe{'E' if s < 0 else 'D'}", 0.10, prof * 0.66, perna_h, 0.035, 0.012)
        pe.location.x = s * (largura / 2 - 0.24)
        M.aplicar(pe, mats["travertino"]); partes.append(pe)
    return G.juntar(nome, partes)

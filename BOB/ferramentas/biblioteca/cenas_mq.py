"""Close-up scenes of the Senhora da Hora T2 (minimalista quente) for render_peca: each room as in plantas.json t2 with
the pieces placed as mobiliario.json t2 (plan x, z → here X = x − cx, Y = cz − z: the plan's z grows south, our Y
north). Shells and joinery are context only (the apartment model is the other session's): warm-white plaster, pale oak
LVT, flush lacquered wardrobes and doors. Each scene function takes (sc, R) — R is the render_peca module (plano,
camara, mundo) — and returns its cameras."""
import math

import bpy
from mathutils import Vector

from . import geometria as G
from . import materiais as M
from . import pecas_cq as P
from . import decoracao_cq as D
from . import casa_banho_cq as W
from . import cozinha_cq as K
from . import divisoes_cq as V
from . import pecas_mq as Q

R90 = math.radians(90)
TETO = 2.50


def _materiais_casca():
    piso = M.textura("MQ_piso_lvt_carvalho", "oak_wood_planks", 2.2, tinta="#CDB290", rug_mult=0.85, rug_add=0.06,
                     normal=0.5)
    cal = M.textura("MQ_parede_branca_quente", "painted_plaster_wall", 2.0, tinta="#EFEAE2", rug_add=0.2, normal=0.3)
    return piso, cal


def bloco(nome, sx, sy, sz, x, y, z0, mat, r=0.004):
    b = G.prisma_arredondado("contexto_" + nome, sx, sy, sz, r, min(r, sz / 2 * 0.9))
    b.location.x, b.location.y = x, y
    b.location.z += z0
    M.aplicar(b, mat)
    return b


def caixa_furada(nome, sx, sy, sz, x, y, z0, mat, furo, bisel=0.002):
    """A box sx × sy × sz (floor at z0) with a rectangular hole cut down from its top: furo = (cx, cy, largura, fundo,
    profundidade). One mesh at real size (object coordinates = metres, so the textures keep their scale)."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z0 + sz / 2))
    o = bpy.context.active_object
    o.name = "contexto_" + nome
    o.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    fx, fy, fw, fd, fh = furo
    bpy.ops.mesh.primitive_cube_add(size=1, location=(fx, fy, z0 + sz - fh / 2 + 0.01))
    c = bpy.context.active_object
    c.scale = (fw, fd, fh + 0.02)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    b = o.modifiers.new("furo", "BOOLEAN")
    b.object, b.operation, b.solver = c, "DIFFERENCE", "EXACT"
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier="furo")
    bpy.data.objects.remove(c, do_unlink=True)
    if bisel:
        bv = o.modifiers.new("bisel", "BEVEL")
        bv.width, bv.segments, bv.limit_method = bisel, 2, "ANGLE"
    M.aplicar(o, mat)
    return o


def parede(R, sc, nome, eixo, fixo, a0, a1, vaos, fora, cal, esp=0.20, teto=TETO, folha=None, puxador=None,
           piso=None):
    """A wall face from a0 to a1 along `eixo` ('x': running along X at Y = fixo; 'y': along Y at X = fixo) with openings
    `vaos` = [(b0, b1, peitoril, verga, tipo[, fundo])], tipo 'janela' (a frame, the bright outside and its daylight),
    'porta' (a flush closed leaf in the wall colour, black lever) or 'vao' (open); `fora` = ±1, the side away from the
    room on the other axis, where the reveals (wall thickness `esp`) go. `folha` / `puxador`: the door leaf and lever
    materials (default the T2 lacquer and black; the T1 has walnut leaves and brass levers).
    `fundo` (default `esp`): how deep this opening's reveals go. An inner wall's door or passage takes HALF the wall
    (0,05 of a 0,10 wall): the room on the other side closes the other half, so no scene's reveals stick out into its
    neighbour when the navigation page puts the rooms together (user 2026-12-09: «o caixilho da porta parece que tem
    relevo no exterior e as portas … estão demasiado dentro da parede»); 0 = the neighbour draws this opening (leaf,
    reveals, floor) and this face keeps only the wall above it. The leaf stands 2 mm behind the wall face (flush).
    Openings down to the floor get a floor strip across their depth — the room's floor, or a stone sill under a balcony
    door (user 2026-12-09: «um espaço vazio entre a varanda e a janela») — 0,5 mm below the floor, so the scene's own
    floor covers it in the renders."""
    # every face looks into the room (−fora) and each reveal into its opening: Cycles renders a plane from both sides,
    # but a light bake (exportar_web.py --luz) reads only the side its normal points to — half the walls baked black
    if eixo == "x":
        rot_face = (R90, 0, 0) if fora > 0 else (-R90, 0, 0)
        rot_ombr = {-1: (R90, 0, R90), 1: (R90, 0, -R90)}
    else:
        rot_face = (R90, 0, R90) if fora < 0 else (R90, 0, -R90)
        rot_ombr = {-1: (-R90, 0, 0), 1: (R90, 0, 0)}

    def pos(a, b, z):
        return (a, b, z) if eixo == "x" else (b, a, z)

    def tam(ao_longo, atraves):
        return (ao_longo, atraves) if eixo == "x" else (atraves, ao_longo)

    lac = folha or Q.mats_mq()["lacado"]
    preto = puxador or Q.mats_mq()["preto"]
    caixilho = M.simples("contexto_caixilho", "#E6E1D8", rug=0.35)
    ini = a0
    for k, v in enumerate(sorted(vaos)):
        b0, b1, pe, ve, tipo = v[:5]
        esp_v = v[5] if len(v) > 5 else esp
        if b0 > ini + 1e-4:
            R.plano(f"{nome}_{k}a", b0 - ini, teto, cal, loc=pos((ini + b0) / 2, fixo, teto / 2), rot=rot_face)
        w, c = b1 - b0, (b0 + b1) / 2
        R.plano(f"{nome}_{k}verga", w, teto - ve, cal, loc=pos(c, fixo, (ve + teto) / 2), rot=rot_face)
        if pe > 0:
            R.plano(f"{nome}_{k}peitoril", w, pe, cal, loc=pos(c, fixo, pe / 2), rot=rot_face)
        if esp_v < 0.01:                     # the room on the other side draws this opening
            if tipo == "porta":              # what the renders see through it: the neighbour's closed leaf and reveals
                # (contexto_anexo*: left out of the web 3D, where the neighbour's scene brings its own; a 360° photo saw
                # the sky through the hole, 2026-12-09)
                sx_, sy_ = tam(w, 0.04)
                bloco(f"contexto_anexo_{nome}_{k}_folha", sx_, sy_, ve, *pos(c, fixo + fora * 0.07, 0)[:2], 0.0, lac, 0.002)
                for s_, bb in ((-1, b0), (1, b1)):
                    R.plano(f"contexto_anexo_{nome}_{k}_ombreira{s_}", 0.10, ve, cal,
                            loc=pos(bb, fixo + fora * 0.05, ve / 2), rot=rot_ombr[s_])
                sx_, sy_ = tam(w, 0.10)
                R.plano(f"contexto_anexo_{nome}_{k}_chao", sx_, sy_, piso or cal, loc=pos(c, fixo + fora * 0.05, -0.0005))
                R.plano(f"contexto_anexo_{nome}_{k}_teto", sx_, sy_, cal, loc=pos(c, fixo + fora * 0.05, ve),
                        rot=(math.pi, 0, 0))
            ini = b1
            continue
        if pe > 0:
            sx, sy = tam(w, esp_v)
            R.plano(f"{nome}_{k}soleira", sx, sy, cal, loc=pos(c, fixo + fora * esp_v / 2, pe))
        else:
            m_chao = M.simples("soleira_pedra", "#D6CEC1", rug=0.45) if tipo == "janela" else (piso or cal)
            sx, sy = tam(w, esp_v)
            R.plano(f"{nome}_{k}chao_vao", sx, sy, m_chao, loc=pos(c, fixo + fora * esp_v / 2, -0.0005))
        for s, bb in ((-1, b0), (1, b1)):
            R.plano(f"{nome}_{k}ombreira{s}", esp_v, ve - pe, cal, loc=pos(bb, fixo + fora * esp_v / 2, (pe + ve) / 2),
                    rot=rot_ombr[s])
        sx, sy = tam(w, esp_v)
        R.plano(f"{nome}_{k}teto_vao", sx, sy, cal, loc=pos(c, fixo + fora * esp_v / 2, ve), rot=(math.pi, 0, 0))
        if tipo == "janela":
            yj = fixo + fora * esp_v * 0.6
            for nb, ao, al, aa, z0 in (("topo", w, 0.05, c, ve - 0.05), ("base", w, 0.05, c, pe),
                                       ("esq", 0.05, ve - pe, b0 + 0.025, pe), ("dir", 0.05, ve - pe, b1 - 0.025, pe)) + \
                    ((("meio", 0.04, ve - pe, c, pe),) if w > 1.1 else ()):
                sx_, sy_ = tam(ao, 0.07)
                bloco(f"{nome}_{k}_caixilho_{nb}", sx_, sy_, al, *pos(aa, yj, 0)[:2], z0, caixilho, 0.003)
            ex = M.simples("contexto_exterior", "#DCE1E2", rug=1.0, emissao="#E4E8EA", forca=1.4)
            R.plano(f"{nome}_{k}_exterior", 14, 6, ex, loc=pos(c, fixo + fora * 3.0, 1.6), rot=rot_face)
            ld = bpy.data.lights.new(f"{nome}_{k}_luz", "AREA")
            ld.shape = "RECTANGLE"
            ld.size, ld.size_y = (w, ve - pe) if eixo == "x" else (ve - pe, w)
            ld.energy, ld.color = 105 * w * (ve - pe), (1.0, 0.95, 0.88)
            lo = bpy.data.objects.new(f"{nome}_{k}_luz", ld); sc.collection.objects.link(lo)
            lo.location = pos(c, fixo + fora * 0.05, (pe + ve) / 2)
            lo.rotation_euler = ((-fora * R90, 0, 0) if eixo == "x" else (0, fora * R90, 0))
        elif tipo == "porta":
            fl = min(0.04, esp_v - 0.006)    # the leaf, flush: its face 2 mm behind the wall face, 3 mm joints
            sx_, sy_ = tam(w - 0.006, fl)
            bloco(f"{nome}_{k}_folha", sx_, sy_, ve - 0.006, *pos(c, fixo + fora * (0.002 + fl / 2), 0)[:2], 0.003, lac,
                  0.002)
            # a slim black lever on the room side, 1,02 up, near the leading edge
            a_m = b1 - 0.07
            p0, p1, p2 = (Vector(pos(a_m, fixo + fora * 0.002, 1.02)), Vector(pos(a_m, fixo - fora * 0.05, 1.02)),
                          Vector(pos(a_m - 0.12, fixo - fora * 0.05, 1.02)))
            t = G.tubo(f"contexto_{nome}_{k}_puxador", [p0, p1, p2], 0.008, res=4)
            M.aplicar(t, preto)
        ini = b1
    if a1 > ini + 1e-4:
        R.plano(f"{nome}_fim", a1 - ini, teto, cal, loc=pos((ini + a1) / 2, fixo, teto / 2), rot=rot_face)


def sol_manha(sc, forca=12.0, elev=30.0, azimute=-20.0):
    """The morning sun through the T2's east windows (the plan's east facade is −Y here): travelling towards +Y and
    (azimute < 0) a little towards +X (north), `elev` degrees up — a sun from the east-south-east at about 10 h, so its
    patches fall 3–4 m into the rooms. The real light of a photo (stage 5, «ultrarealismo», user 2026-12-09): without
    it the white rooms read flat. The bright backdrops behind the windows cast no shadow, so the sun gets in; indoors
    `forca` ≈ 12 against the shell's strong window lights (as the T1's late sun, cenas_t1._sol), outdoors ≈ 3,6."""
    ld = bpy.data.lights.new("sol_manha", "SUN")
    ld.energy, ld.angle, ld.color = forca, math.radians(1.0), (1.0, 0.88, 0.74)
    so = bpy.data.objects.new("sol_manha", ld)
    sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(90 - elev), 0.0, math.radians(azimute))
    for o in sc.objects:
        if o.name.endswith("_exterior"):
            o.visible_shadow = False


def casca(R, sc, x0, x1, y0, y1, vaos=None, forca_ceu=0.25, fill=40, teto=TETO, piso=None, cal=None, folha=None,
          puxador=None, teto_mat=None):
    """Floor, ceiling and four walls (n at y1, s at y0, e at x1, w at x0), each with its openings `vaos[lado]`; a soft
    ceiling fill (the light bouncing in a white room). Returns (floor, wall) materials."""
    p_, c_ = _materiais_casca()
    piso, cal = piso or p_, cal or c_
    vaos = vaos or {}
    cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    R.plano("piso", w + 0.5, d + 0.5, piso, loc=(cx, cy, 0))
    R.plano("teto", w + 0.5, d + 0.5, teto_mat or cal, loc=(cx, cy, teto), rot=(math.pi, 0, 0))
    kw = dict(teto=teto, folha=folha, puxador=puxador, piso=piso)
    parede(R, sc, "parede_n", "x", y1, x0, x1, vaos.get("n", []), 1, cal, **kw)
    parede(R, sc, "parede_s", "x", y0, x0, x1, vaos.get("s", []), -1, cal, **kw)
    parede(R, sc, "parede_e", "y", x1, y0, y1, vaos.get("e", []), 1, cal, **kw)
    parede(R, sc, "parede_w", "y", x0, y0, y1, vaos.get("w", []), -1, cal, **kw)
    if fill:
        ld = bpy.data.lights.new("teto_difuso", "AREA")
        ld.shape, ld.size, ld.size_y, ld.energy, ld.color = "RECTANGLE", w * 0.7, d * 0.7, fill, (1.0, 0.88, 0.74)
        lo = bpy.data.objects.new("teto_difuso", ld); sc.collection.objects.link(lo)
        lo.location = (cx, cy, teto - 0.02)
    R.mundo(sc, forca_ceu)
    sol_manha(sc)
    return piso, cal


def roupeiro(nome, largura, prof, x, y, rz, portas, mats, altura=2.40):
    """A flush wall-to-wall wardrobe in warm-white lacquer (context; the hub's joinery): a carcass and `portas` doors
    with 3 mm shadow gaps, push-open. Its front −y before the turn rz."""
    partes = []
    cx = G.prisma_arredondado(f"contexto_{nome}_caixa", largura, prof - 0.02, altura, 0.003, 0.002)
    cx.location.y = 0.01
    M.aplicar(cx, mats["lacado"]); partes.append(cx)
    fw = (largura - 0.003 * (portas + 1)) / portas
    for i in range(portas):
        f = G.prisma_arredondado(f"contexto_{nome}_porta{i}", fw, 0.02, altura - 0.006, 0.002, 0.0015)
        f.location = (-largura / 2 + 0.003 + fw / 2 + i * (fw + 0.003), -prof / 2 + 0.01, 0.003 + (altura - 0.006) / 2)
        M.aplicar(f, mats["lacado"]); partes.append(f)
    r = G.juntar("contexto_" + nome, partes)
    r.location, r.rotation_euler.z = (x, y, 0), rz
    return r


def _pos(o, x, y, z=0.0, rz=0.0):
    o.location = (x, y, z)
    o.rotation_euler.z = math.radians(rz)
    return o


def anexo(R, eixo, fixo, b0, b1, fora, prof=1.6, teto=TETO, nome="contexto_anexo"):
    """The room seen through an open passage (b0…b1 along the wall `eixo` at `fixo`, `fora` = ±1): floor, ceiling, a far
    wall and two sides, so no sky shows through (context)."""
    piso, cal = _materiais_casca()
    w, c, f = b1 - b0 + 1.2, (b0 + b1) / 2, fixo + fora * prof / 2
    if eixo == "y":
        R.plano(nome + "_piso", prof, w, piso, loc=(f, c, 0.0))
        R.plano(nome + "_teto", prof, w, cal, loc=(f, c, teto), rot=(math.pi, 0, 0))
        R.plano(nome + "_fundo", w, teto, cal, loc=(fixo + fora * prof, c, teto / 2), rot=(R90, 0, R90))
        for s in (-1, 1):
            R.plano(f"{nome}_lado{s}", prof, teto, cal, loc=(f, c + s * w / 2, teto / 2), rot=(R90, 0, 0))
    else:
        R.plano(nome + "_piso", w, prof, piso, loc=(c, f, 0.0))
        R.plano(nome + "_teto", w, prof, cal, loc=(c, f, teto), rot=(math.pi, 0, 0))
        R.plano(nome + "_fundo", w, teto, cal, loc=(c, fixo + fora * prof, teto / 2), rot=(R90, 0, 0))
        for s in (-1, 1):
            R.plano(f"{nome}_lado{s}", prof, teto, cal, loc=(c + s * w / 2, f, teto / 2), rot=(R90, 0, R90))


# --- living / kitchen / dining: x 6,05–10,0, z 0–6,6 → X = x − 8, Y = 3,3 − z -----------------------------------------

def cena_mq_sala(sc, R):
    """T2 living room, kitchen and dining as mobiliario.json t2: the straight raw-linen sofa against the east wall between
    its two windows with the b&w seascape above it, the flat-woven rug, the oak coffee table, the wall-hung lacquered TV
    unit and TV on the hall wall, the black floor lamp, the fig; the kitchen wall and the oak island (context, hub)
    with the two opal globes, the board and the lemons (the oven pair, hob and mixer from cozinha_cq); the thin oak
    table with five chairs (two on the window side, where the bench was),
    the black linear pendant; linen curtains to the floor."""
    q = Q.mats_mq()
    casca(R, sc, -1.95, 2.0, -3.3, 3.3, {
        "s": [(-1.3, 0.3, 0.9, 2.2, "janela")],
        "e": [(1.0, 2.4, 1.05, 2.2, "janela"), (-3.0, -1.7, 0.9, 2.2, "janela")],
        "w": [(1.35, 2.95, 0.0, 2.1, "vao", 0.05)],
    }, fill=70)
    anexo(R, "y", -1.95, 1.35, 2.95, -1, prof=1.4)
    # kitchen (context — hub joinery): oak columns, lacquered run with a sand stone top, wall unit with its light line
    # the two columns stand on the run's recessed plinth, their oak fronts parted by 3 mm shadow gaps (fridge: freezer
    # door, fridge door, top door; oven column: drawer, the oven and the compact oven / microwave, top door). The
    # appliances are real fronts (cozinha_cq), set into the column with the glass ≈ flush with the oak — the first
    # renders had two flat black slabs (user 2026-12-08: «os fornos ou eletrodomésticos estão super mal»)
    for nome, x, juntas in (("frigorifico", -0.85, (0.822, 1.877)), ("forno", -0.25, (0.785, 1.873))):
        bloco(f"col_{nome}", 0.598, 0.60, 2.30, x, 3.0, 0.10, q["carvalho"], 0.003)
        bloco(f"col_{nome}_plinto", 0.598, 0.52, 0.10, x, 3.04, 0.0, q["preto"], 0.002)
        for k, z in enumerate(juntas):
            bloco(f"col_{nome}_junta{k}", 0.596, 0.004, 0.003, x, 2.699, z, q["preto"], 0.0005)
    _pos(K.forno_encastrar(nome="MQ_forno", mats=q), -0.25, 2.72, 0.80)
    _pos(K.forno_encastrar(nome="MQ_forno_compacto", altura=0.455, mats=q), -0.25, 2.72, 1.405)
    bloco("bancada_plinto", 1.95, 0.52, 0.10, 1.025, 3.04, 0.0, q["preto"], 0.002)
    for i in range(3):
        bloco(f"bancada_frente{i}", 0.646, 0.58, 0.785, 0.05 + 0.003 + 0.325 + i * 0.649, 3.01, 0.10, q["lacado"], 0.002)
    bloco("bancada_tampo", 1.95, 0.62, 0.012, 1.025, 2.99, 0.888, q["pedra"], 0.002)
    _pos(K.placa_inducao(nome="MQ_placa", largura=0.75, prof=0.50, mats=q), 0.975, 3.0, 0.90)
    bloco("suspenso", 1.95, 0.35, 0.90, 1.025, 3.125, 1.50, q["lacado"], 0.002)
    led = bloco("suspenso_led", 1.85, 0.012, 0.006, 1.025, 2.99, 1.494, q["led_quente"], 0.002)
    P._luz("contexto_luz_cozinha", "AREA", 40, (1.025, 3.0, 1.49), (1.85, 0.05), rot=(math.pi, 0, 0))
    bloco("ilha_plinto", 1.52, 0.82, 0.10, 0.10, 1.25, 0.0, q["preto"], 0.002)
    # the island body and its stone top, each one solid with the undermount sink's 0,74 × 0,40 opening cut out (built from
    # blocks round the opening, the preview showed their joints on the island's faces)
    caixa_furada("ilha", 1.60, 0.90, 0.788, 0.10, 1.25, 0.10, q["carvalho_h"], (0.10, 1.43, 0.74, 0.40, 0.198))
    caixa_furada("ilha_tampo", 1.60, 0.90, 0.012, 0.10, 1.25, 0.888, q["pedra"], (0.10, 1.43, 0.74, 0.40, 0.012))
    # a mid-grey composite basin: dark grey read as a flat slab in the preview (no shading between walls and bottom)
    comp = M.simples("contexto_lava_composito", "#7A756E", rug=0.45)
    bloco("lava_fundo", 0.74, 0.40, 0.01, 0.10, 1.43, 0.69, comp, 0.002)
    for nome, w, d, x, y in (("e", 0.008, 0.40, -0.266, 1.43), ("d", 0.008, 0.40, 0.466, 1.43),
                             ("f", 0.74, 0.008, 0.10, 1.626), ("t", 0.74, 0.008, 0.10, 1.234)):
        bloco(f"lava_{nome}", w, d, 0.2, x, y, 0.69, comp, 0.002)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.045, depth=0.004, location=(0.25, 1.43, 0.702))
    ralo = bpy.context.active_object
    ralo.name = "contexto_lava_ralo"
    M.aplicar(ralo, q["preto"])
    # the matt black mixer on the living-room side of the sink, its spout over the bowl (lever on the cook's right)
    _pos(K.torneira_cozinha(nome="MQ_torneira_cozinha", alcance=0.23, mat=K.mats_cozinha(q)["coz_preto_mate"], mats=q),
         0.10, 1.17, 0.90, 180)
    for k, x in enumerate((-0.30, 0.50)):
        _pos(Q.pendente_opalino(f"MQ_pendente_ilha{k}", 0.25, 1.65, mats=q), x, 1.25)
    _pos(Q.tabua_carvalho(mats=q), -0.42, 0.98, 0.90, 3)
    _pos(Q.taca_limoes(mats=q), 0.56, 0.98, 0.90)
    # living
    _pos(Q.tapete_liso("MQ_tapete_sala", 2.20, 1.80, "la_plana", mats=q), 0.30, -0.55)
    _pos(Q.sofa_reto(mats=q), 1.525, -0.55, 0.0, -90)
    _pos(Q.mesa_centro(mats=q, altura=0.34), 0.30, -0.55, 0.010, 90)
    _pos(Q.livro_foto(mats=q), 0.22, -0.78, 0.35, 96)
    _pos(Q.taca("MQ_taca_mesa_centro", 0.22, 0.07, mats=q), 0.32, -0.28, 0.35)
    _pos(P.movel_tv_suspenso(nome="MQ_movel_tv", largura=1.60, prof=0.40, altura=0.30, base=0.25, led=False,
                             madeira="lacado", mats=q), -1.75, -0.55, 0.0, 90)
    _pos(P.televisor(nome="MQ_tv", mats=q), -1.935, -0.55, 0.95, 90)
    _pos(Q.vaso_branco("ceramic_vase_03", "MQ_vaso_movel_tv", 0.30), -1.78, -1.20, 0.55)
    _pos(P.candeeiro_pe(nome="MQ_candeeiro_pe", altura=1.60, abajur_d=0.28, topo=1.0,
                        mats=Q.com(q, latao="preto", abajur="abajur_mq")), 1.75, 0.855)
    _pos(Q.quadro_foto("MQ_foto_sala", 1.00, 0.70, "foto_mar", "preto", 0.0, mats=q), 2.0, -0.55, 1.12, -90)
    _pos(D.cortinado_onda(nome="MQ_cortinado_sala", largura=1.55, altura=2.48, mats=Q.com(q, voile="voile_mq")),
         1.94, -2.435, 0.0, -90)
    _pos(Q.planta("potted_plant_01", "MQ_planta_sala", 1.60), -1.71, -1.63)
    # dining
    _pos(Q.mesa_fina(mats=q), -0.30, -2.40)
    # each chair faces the table: its front (−y, the front legs) points at it — the first preview had them all turned
    # round, backs to the table (2026-12-04). Two chairs on the window side instead of the bench, pushed 16 cm under
    # the top so their backs clear the curtain (user 2026-12-08: «não quero um banco, quero cadeiras, elas até podem
    # ficar por baixo da mesa»)
    for k, (x, y, rz) in enumerate(((-0.70, -1.74, 0), (0.10, -1.74, 3), (-1.36, -2.40, 92), (-0.70, -2.90, 180),
                                    (0.10, -2.90, 177))):
        _pos(Q.cadeira(f"MQ_cadeira{k}", mats=q), x, y, 0.0, rz)
    _pos(P.pendente_linear(nome="MQ_pendente_linear", comprimento=1.00, altura_base=1.55, teto=TETO,
                           mats=Q.com(q, latao="preto")), -0.30, -2.40)
    _pos(Q.jarra_ramo(mats=q), -0.05, -2.36, 0.75)
    _pos(D.cortinado_onda(nome="MQ_cortinado_jantar", largura=2.00, altura=2.48, mats=Q.com(q, voile="voile_mq")),
         -0.50, -3.24, 0.0, 180)
    return [
        R.camara(sc, "sala", (-1.70, -1.95, 1.55), (1.40, 0.25, 0.60), 20, (1600, 1066)) + (None,),
        R.camara(sc, "sofa", (-0.25, 0.35, 0.95), (1.55, -0.55, 0.50), 30, (1400, 1000)) + (None,),
        R.camara(sc, "mesa_centro", (-0.55, -1.55, 0.95), (0.30, -0.55, 0.28), 36, (1400, 1000)) + (None,),
        R.camara(sc, "movel_tv", (1.05, 0.55, 1.30), (-1.80, -0.60, 0.95), 26, (1400, 1000)) + (None,),
        R.camara(sc, "candeeiro_pe", (0.35, -0.35, 1.25), (1.75, 0.85, 1.00), 30, (1000, 1400)) + (None,),
        R.camara(sc, "cozinha", (1.25, -0.85, 1.65), (0.05, 1.35, 1.15), 24, (1400, 1000)) + (None,),
        R.camara(sc, "ilha_deco", (0.70, -0.10, 1.40), (0.10, 1.05, 0.95), 32, (1400, 1000)) + (None,),
        R.camara(sc, "jantar", (1.55, -0.65, 1.70), (-0.45, -2.50, 0.60), 24, (1500, 1100)) + (None,),
        R.camara(sc, "cadeira", (-0.05, -1.05, 0.95), (-0.70, -1.80, 0.50), 38, (1000, 1300)) + (None,),
        R.camara(sc, "mesa_jantar", (0.65, -1.55, 1.45), (-0.25, -2.42, 0.76), 32, (1400, 1000)) + (None,),
        R.camara(sc, "parede_sofa", (-0.70, -0.45, 1.40), (2.0, -0.55, 1.25), 26, (1400, 1000)) + (None,),
    ]


# --- hall: x 2,05–5,95, z 0–2,15 → X = x − 4, Y = 1,1 − z ----------------------------------------------------------------

def cena_mq_hall(sc, R):
    """T2 hall: the flush lacquered entrance wardrobe (context), the floating oak bench with the tall frameless mirror
    over it, the black key bowl, the sand plaster canvas, the sand-grey wool runner, two plaster ceiling lights; the
    doors flush in the wall colour and the open passage to the living room."""
    q = Q.mats_mq()
    casca(R, sc, -1.95, 1.95, -1.05, 1.10, {
        "n": [(0.6, 1.5, 0.0, 2.1, "porta")],
        "s": [(-1.55, -0.75, 0.0, 2.05, "porta", 0.05), (0.2, 1.0, 0.0, 2.05, "porta", 0.05)],
        "w": [(-0.75, -0.1, 0.0, 2.05, "porta", 0.05)],
        "e": [(-0.85, 0.75, 0.0, 2.1, "vao", 0.05)],
    }, forca_ceu=0.1, fill=25)
    anexo(R, "y", 1.95, -0.85, 0.75, 1, prof=1.8)
    ld = bpy.data.lights.new("contexto_luz_sala", "AREA")
    ld.shape, ld.size, ld.size_y, ld.energy, ld.color = "RECTANGLE", 2.0, 1.6, 120, (1.0, 0.95, 0.88)
    lo = bpy.data.objects.new("contexto_luz_sala", ld); sc.collection.objects.link(lo)
    lo.location, lo.rotation_euler = (3.4, -0.05, 1.2), (0, R90, 0)
    roupeiro("roupeiro_hall", 2.40, 0.60, -0.75, 0.80, 0.0, 4, q)
    # the runner in front of the entrance door (x 0,6–1,5), leading in from it: 0,80 wide (was 0,50), 1,60 long, from
    # 0,12 inside the door to 0,43 short of the south wall. Laid along the hall its north edge could not come nearer
    # than 0,65 to the door (the wardrobe), and it still read as the wardrobe's rug (user 2026-12-08: «da place a
    # passadeira mais em frente a porta e aumenta a largura dela»)
    _pos(Q.tapete_liso("MQ_passadeira", 0.80, 1.60, "la_cinza", mats=q), 1.05, 0.18)
    _pos(Q.banco_suspenso(mats=q), -0.275, -1.05, 0.0, 180)
    _pos(Q.espelho_alto(mats=q), -0.275, -1.05, 0.0, 180)
    _pos(Q.taca("MQ_taca_chaves", 0.14, 0.05, "ceramica_preta", mats=q), -0.55, -0.88, 0.46)
    _pos(Q.tela_relevo(mats=q), 1.50, -1.05, 1.0, 180)
    _pos(Q.plafond_gesso("MQ_plafond0", mats=q), -1.0, -0.45)
    _pos(Q.plafond_gesso("MQ_plafond1", mats=q), 1.0, -0.30)
    return [
        R.camara(sc, "hall", (1.35, 0.55, 1.60), (-0.60, -0.95, 0.90), 20, (1400, 1100)) + (None,),
        R.camara(sc, "banco_espelho", (0.45, 0.35, 1.30), (-0.30, -1.0, 0.85), 28, (1100, 1300)) + (None,),
        R.camara(sc, "tela", (0.55, 0.25, 1.45), (1.50, -1.05, 1.45), 30, (1100, 1300)) + (None,),
        R.camara(sc, "passadeira", (1.45, -0.95, 1.55), (0.90, 1.10, 0.60), 20, (1400, 1000)) + (None,),
    ]


# --- bathroom: x 0–1,95, z 0–2,15 → X = x − 1, Y = 1,1 − z ---------------------------------------------------------------

def cena_mq_wc(sc, R):
    """T2 bathroom: the level microcement shower tray 0,90 × 1,20 behind a fixed extra-clear glass panel with a black
    profile, the black shower set, the wall-hung WC on its pre-wall with a black plate, the floating oak vanity with the
    integrated sintered-stone basin, its black wall mixer and the frameless backlit mirror, the black towel rail with
    two white honeycomb towels, a white dispenser and cup; 60 × 60 sand-grey porcelain floor, microcement walls in
    the shower."""
    q = Q.mats_mq()
    wc = Q.com(q, latao_v="preto", resina="microcimento", calcario="pedra", nogueira_macica="carvalho_h",
               ceramica_areia="ceramica_mq")
    piso = M.ladrilho("MQ_gres_60_cinza_areia", "brushed_concrete", 1.37, 0.6, 0.6, plano="xy", tinta="#C2B8A8",
                      rug_mult=0.5, rug_add=0.35, normal=0.4, cor_junta="#B1A797")
    casca(R, sc, -1.0, 0.95, -1.05, 1.10, {"e": [(-0.75, -0.1, 0.0, 2.05, "porta", 0.05)]}, forca_ceu=0.03, fill=45,
          piso=piso)
    mc = q["microcimento"]
    R.plano("microcimento_w", 1.20, TETO, mc, loc=(-0.998, 0.50, TETO / 2), rot=(R90, 0, R90))
    R.plano("microcimento_n", 0.92, TETO, mc, loc=(-0.54, 1.098, TETO / 2), rot=(R90, 0, 0))
    for k, (x, y) in enumerate(((-0.55, 0.55), (0.30, 0.0), (-0.45, -0.60))):
        ld = bpy.data.lights.new(f"foco{k}", "SPOT")
        ld.energy, ld.color = 70, P.LUZ_2700K
        ld.spot_size, ld.spot_blend, ld.shadow_soft_size = math.radians(115), 0.85, 0.03
        lo = bpy.data.objects.new(f"foco{k}", ld); sc.collection.objects.link(lo)
        lo.location = (x, y, TETO - 0.01)
        bloco(f"foco{k}_aro", 0.08, 0.08, 0.004, x, y, TETO - 0.004, M.simples("contexto_aro_foco", "#F3EFE8", rug=0.4),
              0.04)
    _pos(W.base_duche("MQ_base_duche", largura=0.90, prof=1.20, mats=wc), -0.55, 0.50)
    _pos(W.resguardo_vidro("MQ_resguardo", largura=0.90, altura=2.00, base=0.02, parede="dir", barra=0.90, mats=wc),
         -0.09, 0.65, 0.0, 90)
    _pos(W.chuveiro_conjunto("MQ_chuveiro", mats=wc), -1.0, 0.55, 0.0, 90)
    bloco("pre_parede", 0.80, 0.18, 1.10, 0.405, 1.01, 0.0, bpy.data.materials["MQ_parede_branca_quente"], 0.003)
    _pos(W.sanita_suspensa("MQ_sanita", mats=wc), 0.405, 0.92)
    _pos(W.lavatorio_suspenso("MQ_lavatorio", largura=0.80, prof=0.46, topo=0.88, alt_movel=0.38, pedra=0.05,
                              cuba=(0.44, 0.30), cuba_x=0.0, mats=wc), -1.0, -0.65, 0.0, 90)
    _pos(W.espelho_retroiluminado("MQ_espelho", largura=0.70, altura=0.80, base=1.02, mats=wc), -1.0, -0.65, 0.0, 90)
    tr = _pos(W.toalheiro_eletrico("MQ_toalheiro", largura=0.50, altura=0.80, base=0.90, mats=wc), 0.95, 0.45, 0.0, -90)
    for k, (kb, rr, fr, tb) in enumerate(((6, 0.026, 0.42, 0.30), (6, 0.044, 0.40, 0.28))):
        t = W.toalha_varao(f"MQ_toalha{k}", largura=0.40, frente=fr, tras=tb, raio=rr, mat="toalha_branca", mats=wc,
                           semente=3 + k)
        t.parent = tr
        t.location = (0.0 if k == 0 else 0.01, -0.06, W.barra_z(0.90, 0.80, 7, kb))
    _pos(W.doseador("MQ_doseador", mats=wc), -0.85, -0.33, 0.88)
    _pos(W.copo_ceramica("MQ_copo", mats=wc), -0.85, -0.97, 0.88)
    return [
        R.camara(sc, "wc", (0.70, -0.95, 1.60), (-0.60, 0.45, 1.00), 18, (1100, 1400)) + (None,),
        R.camara(sc, "lavatorio", (0.35, -0.25, 1.35), (-0.95, -0.65, 1.05), 28, (1100, 1300)) + (None,),
        R.camara(sc, "duche", (0.55, -0.35, 1.50), (-0.55, 0.60, 1.05), 22, (1100, 1300)) + (None,),
        R.camara(sc, "sanita_toalheiro", (-0.35, -0.55, 1.25), (0.55, 0.75, 0.75), 24, (1300, 1100)) + (None,),
    ]


# --- master bedroom: x 0–3,45, z 2,25–6,6 → X = x − 1,75, Y = 4,4 − z ------------------------------------------------------

def cena_mq_q1(sc, R):
    """T2 master bedroom: the low oak platform bed against the west wall with the low raw-linen headboard, white and
    sand linen bedding (the duvet folded back at a third), two floating oak bedside drawers with the small opal
    pendants over them, the oak chest with the b&w dune photograph above it and a book and a white vase on it, the
    bird-of-paradise plant, the cream wool rug, linen curtains on the balcony door; the flush wardrobe (context)."""
    q = Q.mats_mq()
    casca(R, sc, -1.75, 1.70, -2.2, 2.15, {
        "n": [(0.7, 1.5, 0.0, 2.05, "porta", 0.05)],
        "s": [(-0.75, 0.85, 0.0, 2.2, "janela")],
    }, fill=40)
    roupeiro("roupeiro_q1", 2.40, 0.60, -0.55, 1.85, 0.0, 4, q)
    cama_xy, cama_rz = (-0.66, -0.53), 90
    col = (1.60, 2.00)
    _pos(Q.tapete_liso("MQ_tapete_q1", 1.90, 2.15, "la_lisa", mats=q), 0.0, -0.525)
    _pos(P.cabeceira_painel(nome="MQ_cabeceira", largura=1.66, altura=1.00, led=False, tecido="linho_cru", mats=q),
         -1.72, -0.53, 0.0, 90)
    _pos(Q.cama_plataforma(colchao=col, mats=q), *cama_xy, 0.0, cama_rz)
    _pos(D.edredao("MQ_edredao", colchao=col, topo=0.57, folga=0.045, cai=0.25, cai_pe=0.24, mat="lencol_branco",
                   dobra=0.67, aba=0.30, mats=q, semente=11), *cama_xy, 0.0, cama_rz)
    _pos(Q.almofadas("MQ_almofadas_q1", [(-0.39, "lencol_branco", 0.70, 0.50, 28, 2, 0.08, "cabeceira"),
                                          (0.39, "lencol_branco", 0.70, 0.50, 31, -3, 0.08, "cabeceira"),
                                          (0.02, "linho_cru", 0.60, 0.30, 18, -2, 0.07, 0)],
                     topo=0.50, apoio=col[1] / 2 + 0.03, mats=q), *cama_xy, 0.0, cama_rz)
    for k, y in enumerate((0.53, -1.59)):
        _pos(Q.gaveta_suspensa(f"MQ_gaveta_suspensa{k}", mats=q), -1.75, y, 0.0, 90)
        _pos(Q.pendente_opalino(f"MQ_pendente_q1_{k}", 0.15, 0.95, mats=q), -1.525, y)
    _pos(Q.comoda(mats=q), 1.475, -0.40, 0.0, -90)
    _pos(Q.quadro_foto("MQ_foto_q1", 0.80, 0.70, "foto_duna", "carvalho", 0.08, mats=q), 1.70, -0.40, 1.15, -90)
    _pos(D.livro("MQ_livro_comoda", 0.26, 0.20, 0.03, "capa_areia", q), 1.45, -0.62, 0.75, -84)
    _pos(D.livro("MQ_livro_comoda2", 0.24, 0.18, 0.025, "capa_branca", q), 1.46, -0.63, 0.78, -96)
    _pos(Q.vaso_branco("ceramic_vase_04", "MQ_vaso_comoda", 0.26), 1.47, -0.10, 0.75)
    _pos(Q.planta("potted_plant_02", "MQ_planta_q1", 1.50), 1.45, -1.80)
    _pos(D.cortinado_onda(nome="MQ_cortinado_q1", largura=2.00, altura=2.48, mats=Q.com(q, voile="voile_mq")),
         0.05, -2.14, 0.0, 180)
    return [
        R.camara(sc, "q1", (1.30, 1.25, 1.60), (-1.05, -0.85, 0.70), 20, (1600, 1100)) + (None,),
        R.camara(sc, "cama", (0.95, 0.20, 1.20), (-1.15, -0.55, 0.60), 28, (1400, 1000)) + (None,),
        R.camara(sc, "cabeceira", (-0.55, 1.20, 1.15), (-1.55, 0.40, 0.75), 30, (1100, 1300)) + (None,),
        R.camara(sc, "comoda", (-0.25, 0.45, 1.30), (1.50, -0.45, 0.95), 28, (1400, 1000)) + (None,),
    ]


# --- bedroom 2: x 3,55–5,95, z 2,25–6,6 → X = x − 4,75, Y = 4,4 − z -------------------------------------------------------

def cena_mq_q2(sc, R):
    """T2 bedroom 2: the single oak platform bed along the west wall in sand-grey linen (with a low oak headboard — the
    head is not against a wall), the oak bedside table, the thin-top oak desk under the window with the black desk
    lamp and the oak chair, two floating oak shelves with books and a white vase, the small cream rug, the white linen
    roller blind; the lacquered wardrobe (context)."""
    q = Q.mats_mq()
    casca(R, sc, -1.20, 1.20, -2.2, 2.15, {
        "n": [(-0.55, 0.25, 0.0, 2.05, "porta", 0.05)],
        "s": [(-0.75, 0.65, 0.9, 2.2, "janela")],
    }, fill=35)
    # the wardrobe in the corner against the door wall and the east wall (Y 0,75–2,15), not floating 0,85 short of it
    # (user 2026-12-09: «o armário deste quarto deve estar encostado à parede ao lado da porta»)
    roupeiro("roupeiro_q2", 1.40, 0.60, 0.90, 1.45, math.radians(-90), 3, q)
    col = (0.90, 2.00)
    cama_xy = (-0.72, 0.22)
    _pos(Q.cama_plataforma("MQ_cama_solteiro", colchao=col, mats=q, lencol="lencol_areia"), *cama_xy)
    _pos(Q.cabeceira_madeira(mats=q), -0.72, 1.265)
    _pos(D.edredao("MQ_edredao_q2", colchao=col, topo=0.57, folga=0.045, cai=0.25, cai_pe=0.24, parede="esq",
                   mat="lencol_cinza", dobra=0.62, aba=0.28, mats=q, semente=13), *cama_xy)
    _pos(Q.almofadas("MQ_almofadas_q2", [(0.0, "lencol_cinza", 0.70, 0.50, 28, 1, 0.08, "cabeceira"),
                                          (0.06, "linho_cru", 0.45, 0.45, 18, -4, 0.08, 0)],
                     topo=0.50, apoio=col[1] / 2 + 0.03, mats=q), *cama_xy)
    _pos(P.mesa_cabeceira(nome="MQ_mesinha", largura=0.40, prof=0.40, altura=0.45, madeira="carvalho_h",
                          mats=Q.com(q, carvalho_escuro="carvalho_h")), -0.95, 1.48)
    _pos(Q.mesa_fina("MQ_secretaria", 1.30, 0.55, 0.75, mats=q), 0.50, -1.925)
    _pos(V.candeeiro_secretaria("MQ_candeeiro_secretaria", articulado=True, cor="preto", mats=q), 0.98, -2.02, 0.75, -110)
    _pos(Q.cadeira("MQ_cadeira_q2", mats=q), 0.625, -1.40, 0.0, 6)          # faces the desk (front −y)
    _pos(D.livro("MQ_caderno_q2", 0.21, 0.15, 0.012, "capa_cinza", q), 0.30, -1.90, 0.75, 6)
    for k, z in enumerate((1.30, 1.70)):
        _pos(Q.prateleira(f"MQ_prateleira{k}", base=z, mats=q), 0.95, -2.2, 0.0, 180)
    for k, (x, h, e, capa) in enumerate(((0.76, 0.24, 0.03, "capa_branca"), (0.795, 0.23, 0.028, "capa_areia"),
                                         (0.828, 0.22, 0.025, "capa_preta"))):
        _pos(V.livro_em_pe(f"MQ_livro_pe{k}", altura=h, prof=0.17, espessura=e, capa=capa, mats=q), x, -2.09, 1.325, 180)
    _pos(D.livro("MQ_livro_deitado", 0.24, 0.17, 0.035, "capa_cinza", q), 1.05, -2.09, 1.325, 2)
    _pos(Q.vaso_branco("ceramic_vase_02", "MQ_vaso_prateleira", 0.22), 1.0, -2.08, 1.725)
    # a bigger rug, 1,40 × 2,00, partly under the bed (X −0,95…0,45, Y −0,90…1,10) — it was 0,80 × 0,90 (user
    # 2026-12-09: «o tapete ser maior, pode ficar por baixo da cama o tapete/carpete»)
    _pos(Q.tapete_liso("MQ_tapete_q2", 1.40, 2.00, "la_lisa", mats=q), -0.25, 0.10)
    _pos(D.estore_rolo("MQ_estore_q2", largura=1.50, altura_janela=1.30, descido=0.33, mats=q), -0.05, -2.165, 2.28,
         180)
    return [
        R.camara(sc, "q2", (0.05, -1.60, 1.55), (-0.50, 1.20, 0.60), 18, (1400, 1100)) + (None,),
        R.camara(sc, "cama", (0.75, -0.55, 1.20), (-0.80, 0.70, 0.45), 28, (1400, 1000)) + (None,),
        R.camara(sc, "secretaria", (-0.55, -0.45, 1.35), (0.60, -1.95, 0.90), 28, (1400, 1000)) + (None,),
        R.camara(sc, "prateleiras", (0.10, -1.05, 1.55), (0.95, -2.15, 1.45), 32, (1100, 1300)) + (None,),
    ]


# --- balcony: x 0,85–2,85, z 6,85–7,95 → X = x − 1,85, Y = 7,4 − z --------------------------------------------------------

def cena_mq_varanda(sc, R):
    """T2 balcony off the master bedroom: the round black bistro table, two black metal and rope chairs facing each other,
    a small succulent on the table; the facade with the bedroom's door; the building's own solid parapet (context), open
    sky. The parapet: the real balconies of the east facade are rendered like the facade, ~1,05 high (Street View; until
    2026-12-09 a black bar railing stood here, which the real 360° photo with the site around showed was not the
    building's)."""
    q = Q.mats_mq()
    piso = M.ladrilho("MQ_ladrilho_exterior", "brushed_concrete", 1.37, 0.6, 0.6, plano="xy", tinta="#BDB4A6",
                      rug_mult=0.7, rug_add=0.3, normal=0.6, cor_junta="#A69C8E")
    fach = M.textura("MQ_reboco_fachada", "painted_plaster_wall", 2.0, tinta="#E9E4DA", rug_add=0.25, normal=0.4)
    R.plano("piso", 2.1, 1.2, piso, loc=(0.0, 0.0, 0.0))
    bloco("laje", 2.3, 1.3, 0.18, 0.0, -0.05, -0.18, fach)        # carries the parapet outside the floor
    parede(R, sc, "fachada", "x", 0.55, -1.2, 1.2, [(-0.85, 0.75, 0.0, 2.2, "vao")], 1, fach, esp=0.25, teto=2.90)
    anexo(R, "x", 0.80, -0.85, 0.75, 1, prof=2.0)
    # the bedroom's balcony door, closed: a two-leaf sliding aluminium frame like the windows' with clear glass, and the
    # bedroom's sheer curtain drawn behind it (context) — a 360° photo from the balcony saw an empty grey box there
    cx_ = M.simples("contexto_caixilho", "#E6E1D8", rug=0.35)
    vd = W.vidro_arquitetura("contexto_vidro_porta")
    for nb, sx_, sz_, x_, z_ in (("topo", 1.60, 0.05, -0.05, 2.15), ("base", 1.60, 0.03, -0.05, 0.0),
                                 ("esq", 0.05, 2.2, -0.825, 0.0), ("dir", 0.05, 2.2, 0.725, 0.0),
                                 ("meio", 0.05, 2.2, -0.05, 0.0)):
        bloco(f"caixilho_porta_{nb}", sx_, 0.07, sz_, x_, 0.70, z_, cx_, 0.003)
    for k, (x_, y_) in enumerate(((-0.4375, 0.685), (0.3375, 0.715))):
        bloco(f"vidro_porta{k}", 0.725, 0.006, 2.12, x_, y_, 0.03, vd, 0.001)
    _pos(D.cortinado_onda(nome="contexto_cortinado_q1", largura=2.00, altura=2.48, mats=Q.com(q, voile="voile_mq")),
         -0.05, 0.86, 0.0, 0)
    bloco("parapeito_frente", 2.3, 0.10, 1.05, 0.0, -0.65, 0.0, fach, 0.006)      # inner face on the floor's edge
    for s in (-1, 1):
        bloco(f"parapeito_lado{s}", 0.10, 1.25, 1.05, s * 1.10, -0.075, 0.0, fach, 0.006)
    sol_manha(sc, forca=3.6)          # the same morning sun as the rooms (it came from behind the facade before)
    R.mundo(sc, 0.9)
    # the street 6,6 m below (2nd floor), so the view down past the parapet is not grey fog
    R.plano("chao_rua", 80, 80, M.textura("contexto_relva", "grass_ground", 2.5, rug_add=0.2), loc=(0.0, 0.0, -6.6))
    _pos(Q.mesa_bistro(mats=q), 0.05, -0.25)
    _pos(Q.cadeira_corda("MQ_cadeira_corda0", mats=q), -0.51, -0.25, 0.0, 90)      # both face the table
    _pos(Q.cadeira_corda("MQ_cadeira_corda1", mats=q), 0.61, -0.25, 0.0, -90)
    _pos(Q.importar("potted_plant_04", "MQ_suculenta", 0.18), 0.10, -0.22, 0.73)
    return [
        R.camara(sc, "varanda", (-0.95, 0.45, 1.45), (0.25, -0.35, 0.50), 24, (1400, 1000)) + (None,),
        R.camara(sc, "cadeira", (0.22, 0.38, 1.15), (0.62, -0.30, 0.45), 30, (1100, 1300)) + (None,),
    ]


CENAS = {"mq_sala": cena_mq_sala, "mq_hall": cena_mq_hall, "mq_wc": cena_mq_wc, "mq_q1": cena_mq_q1,
         "mq_q2": cena_mq_q2, "mq_varanda": cena_mq_varanda}

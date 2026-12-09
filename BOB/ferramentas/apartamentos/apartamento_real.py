"""The real apartment (stages 4-5): the shell and the built-in joinery of one apartment variant at full quality, for the
Cycles references and the web page — walls with their openings, floors and wall finishes from the style spec (CC0
photo textures at real size, the same material module as the piece library), ceiling, skirting, windows (aluminium
frames, glass, stone sill), doors (lacquered leaves, frames, brass levers), the kitchen and the wardrobes from the
layout, and the real view out of the windows (the site's ground and the scanned CC0 trees at their surveyed places).
The loose pieces, lamps and decoration come from the piece library (ferramentas/biblioteca, another session) and are
placed with `--pecas` (BIBLIOTECA below maps layout pieces to library functions; the others stay out).

    blender -b --factory-startup --python ferramentas/apartamentos/apartamento_real.py -- <projeto> <variante>
            [--previa cam1,cam2|todas] [--amostras 128] [--meia] [--guardar]
      reads   dados/plantas.json, mobiliario.json (built-ins: bancada, armario_alto, armario_suspenso, frigorifico, placa,
              lava_loica, roupeiro), estilos.json (materials), sitio.json (trees, ground, for the view)
      writes  modelos/real/<variante>/: previa_<camara>.png (Cycles), cena.blend with --guardar

Axes: plan x -> X, plan z -> -Y, height -> Z (floor finish = 0). Cameras per apartment in CAMARAS below (plan
coordinates and eye height). Client data: the outputs stay local (git-ignored).
"""
import json
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PROJ, VAR = os.path.abspath(ARGV[0]), ARGV[1]
AP = VAR.split("_")[0]
MODO = "cur" if VAR.endswith("atual") else "pro"
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, ".."))
from biblioteca import materiais as M  # noqa: E402  (the piece library's materials: same look for room and pieces)

SAIDA = os.path.join(PROJ, "modelos", "real", VAR)
os.makedirs(SAIDA, exist_ok=True)
J = lambda n: json.load(open(os.path.join(PROJ, "dados", n), encoding="utf-8"))
PL, MOB, EST, SIT = J("plantas.json")["apartamentos"][AP], J("mobiliario.json")[VAR], J("estilos.json")[AP], J("sitio.json")
H = PL.get("pe_direito", 2.5)
opc = lambda n, d=None: ARGV[ARGV.index(n) + 1] if n in ARGV else d

# cameras: (position x, z, eye height), (target x, z, height), lens mm
CAMARAS = {
    "t3": {"sala_entrada": ((9.25, 1.35, 1.5), (11.6, 5.9, 1.15), 18),
           "sala_janela": ((9.65, 6.35, 1.55), (11.4, 1.6, 1.0), 18),
           "cozinha": ((7.65, 2.75, 1.6), (8.4, 6.4, 1.0), 18),
           "quarto1": ((2.55, 3.0, 1.55), (0.6, 0.5, 0.8), 18),
           "quarto1_roupeiro": ((2.4, 0.5, 1.5), (0.9, 3.0, 1.2), 16),              # from beside the bed
           "quarto2": ((2.95, 6.35, 1.55), (0.7, 3.6, 1.15), 18),                   # from the window corner
           "quarto3": ((6.45, 6.25, 1.55), (4.3, 3.6, 1.1), 18),
           "hall": ((8.7, 2.3, 1.55), (6.5, 1.35, 1.15), 18),
           "hall_roupeiro": ((6.45, 3.15, 1.55), (6.7, 1.3, 1.1), 16),             # the wardrobe's front, from the L
           # the library's check-scene views of these rooms, in this frame
           "quarto2_porta": ((3.30, 3.65, 1.6), (1.30, 5.80, 0.8), 18),
           "quarto3_porta": ((5.075, 4.0, 1.6), (5.825, 5.65, 0.6), 18),
           "hall_consola": ((7.35, 2.375, 1.6), (8.5, 1.225, 1.1), 22),
           "corredor": ((2.95, 2.70, 1.55), (6.70, 2.85, 1.2), 20),
           # bathrooms: no window, lit by their downlights and mirrors -> their own exposure (4th value)
           "wc1": ((2.95, 1.5, 1.6), (4.3, 0.3, 0.95), 14, -0.25),   # from the door: shower, WC
           "wc2": ((5.35, 2.1, 1.6), (5.0, 0.0, 0.85), 14, -0.25)},  # from the door: bath, WC
}

bpy.ops.wm.read_factory_settings(use_empty=True)
CENA = bpy.context.scene


def colecao(nome):
    c = bpy.data.collections.new(nome)
    CENA.collection.children.link(c)
    return c


COL = {k: colecao(k) for k in ("casca", "carpintarias", "vaos", "exterior")}


# ------------------------------------------------------------------ materials (style spec -> library materials)
def mat_da_spec(chave, padrao):
    m = next((x for x in EST["materiais"] if chave in x["superficie"]), None)
    return m or padrao


def material(chave, tamanho=None, **kw):
    s = mat_da_spec(chave, {})
    tex, cor = s.get("textura"), s.get("cor")
    if not tex:
        return M.simples("AR_" + chave, cor or "#e8e2d8", rug=kw.get("rug", 0.6))
    dims = {"oak_wood_planks": 1.2, "walnut_veneer": 1.8, "painted_plaster_wall": 2.0, "plastered_wall_04": 3.2,
            "acg_Travertine009": 1.2, "acg_Marble021": 1.0, "brushed_concrete": 2.5, "rough_linen": 0.27,
            "hessian_230": 0.27, "wool_boucle": 0.3, "velour_velvet": 0.3}
    return M.textura("AR_" + chave, tex, tamanho or dims.get(tex, 1.0), tinta=cor, **{k: v for k, v in kw.items() if k != "rug"})


MAT = {
    "parede": material("paredes e tetos", normal=0.35, rug_add=0.25),
    "destaque": material("parede de destaque", normal=0.8, rug_add=0.2),
    "soalho": material("pavimento sala", normal=0.6, brilho=1.25, rug_add=0.08),        # natural (not honey) oak, matt brushed
    "ceramico": material("pavimento cozinha", normal=0.5, rug_add=0.22),               # honed travertine look: no gloss
    "nogueira": material("frentes de cozinha", normal=0.4, coat=0.15),
    "quartzito": material("bancada", normal=0.3, coat=0.3, coat_rug=0.15, rug_mult=0.6),
    "lacado": M.simples("AR_lacado", "#EDE6DA", rug=0.32),
    "lacado_creme": M.simples("AR_lacado_creme", "#E3D7C1", rug=0.3),            # q3 wardrobe fronts
    "carvalho": material("pavimento sala", normal=0.4, rug_add=0.15),            # oak pulls (the floor's oak)
    "teto": M.simples("AR_teto", "#F1ECE3", rug=0.9),
    "aluminio": M.simples("AR_aluminio", "#E4E3DF", rug=0.35, metal=0.6),
    "inox": M.simples("AR_inox", "#B9B8B4", rug=0.28, metal=1.0),
    "latao": M.simples("AR_latao", "#B08D57", rug=0.38, metal=1.0),
    "vidro_preto": M.simples("AR_vidro_preto", "#0E0F10", rug=0.08),
    "junta": M.simples("AR_junta", "#CFC6B8", rug=0.9),
    "sombra": M.simples("AR_rasgo", "#2A231E", rug=0.7),
    "led": M.simples("AR_led", "#FFE2B8", rug=0.5, emissao="#FFD9A8", forca=6.0),
    # bathrooms: sand mineral lime paint (between the warm white and the greige limewash) and the 120 x 60 wall tile
    "parede_wc": M.textura("AR_cal_areia", "painted_plaster_wall", 2.0, tinta="#DDD0BC", normal=0.35, rug_add=0.25),
    "revestimento_wc": material("revestimento WC", normal=0.5, rug_add=0.2),
}
vidro = bpy.data.materials.new("AR_vidro")
vidro.use_nodes = True
_b = vidro.node_tree.nodes["Principled BSDF"]
_b.inputs["Base Color"].default_value = (0.92, 0.95, 0.95, 1)
_b.inputs["Roughness"].default_value = 0.0
_b.inputs["Transmission Weight"].default_value = 1.0
_b.inputs["IOR"].default_value = 1.05          # thin pane: no lens effect
MAT["vidro"] = vidro
acet = bpy.data.materials.new("AR_vidro_acetinado")      # satin glass of the glazed door leaves: light through, no view
acet.use_nodes = True
_b = acet.node_tree.nodes["Principled BSDF"]
_b.inputs["Base Color"].default_value = (0.93, 0.94, 0.93, 1)
_b.inputs["Roughness"].default_value = 0.35
_b.inputs["Transmission Weight"].default_value = 1.0
_b.inputs["IOR"].default_value = 1.45
MAT["vidro_acetinado"] = acet


# ------------------------------------------------------------------ geometry helpers
def caixa(bm, x0, z0, x1, z1, y0, y1):
    if x1 - x0 < 1e-4 or z1 - z0 < 1e-4 or y1 - y0 < 1e-4:
        return
    v = [bm.verts.new(p) for p in ((x0, -z1, y0), (x1, -z1, y0), (x1, -z0, y0), (x0, -z0, y0),
                                   (x0, -z1, y1), (x1, -z1, y1), (x1, -z0, y1), (x0, -z0, y1))]
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm.faces.new([v[i] for i in f])


def objeto(nome, bm, mat, col, suave=False):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(nome, me)
    me.materials.append(mat)
    col.objects.link(ob)
    if suave:
        for p in me.polygons:
            p.use_smooth = True
    return ob


def caixas(nome, lista, mat, col):
    bm = bmesh.new()
    for c in lista:
        caixa(bm, *c)
    return objeto(nome, bm, mat, col) if len(bm.verts) else (bm.free() or None)


def poligono(nome, pts, y, mat, col, baixo=False):
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((x, -z, y)) for x, z in pts])
    if (f.normal.z < 0) != baixo:
        f.normal_flip()
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(nome, me)
    me.materials.append(mat)
    col.objects.link(ob)
    return ob


def ret_parede(w):
    (ax, az), (bx, bz), t = w["a"], w["b"], w["t"]
    if abs(az - bz) < 1e-6:
        return "x", (min(ax, bx), az - t / 2, max(ax, bx), az + t / 2)
    return "z", (ax - t / 2, min(az, bz), ax + t / 2, max(az, bz))


PAREDES = [w for w in PL["paredes"] if w.get("mode") in (None, MODO)]


# ------------------------------------------------------------------ shell
def casca():
    solidos = []
    for w in PAREDES:
        eixo, (x0, z0, x1, z1) = ret_parede(w)
        s, fim = (x0, x1) if eixo == "x" else (z0, z1)
        for o in sorted(w.get("o", []), key=lambda o: o["r"][0]):
            a, b = o["r"]
            seg = (lambda p, q, y0, y1: (p, z0, q, z1, y0, y1)) if eixo == "x" else (lambda p, q, y0, y1: (x0, p, x1, q, y0, y1))
            solidos.append(seg(s, a, 0, H))
            if o["k"] == "win" or (o.get("sill") or 0) > 0.05:
                solidos.append(seg(a, b, 0, o.get("sill", 0.9)))
            solidos.append(seg(a, b, o.get("head", 2.1 if o["k"] != "open" else 2.25), H))
            s = b
        solidos.append((s, z0, fim, z1, 0, H) if eixo == "x" else (x0, s, x1, fim, 0, H))
    caixas("paredes", solidos, MAT["parede"], COL["casca"])
    molhadas = {d["id"] for d in PL["divisoes"] if "Cer" in str(d.get("piso_atual")) or "Gr" in str(d.get("piso_proposta"))}
    for d in PL["divisoes"]:
        poligono(f"piso_{d['id']}", d["contorno"], 0.0, MAT["ceramico"] if d["id"] in molhadas else MAT["soalho"], COL["casca"])
        poligono(f"teto_{d['id']}", d["contorno"], H, MAT["teto"], COL["casca"], baixo=True)
        if d["id"] in molhadas:                    # tile joints: 2 mm lines on the module (120 x 60 kitchen, 60 x 60 baths)
            mod = (1.2, 0.6) if d["id"].startswith("coz") else (0.6, 0.6)
            xs, zs = [p[0] for p in d["contorno"]], [p[1] for p in d["contorno"]]
            linhas = []
            if d["id"].startswith(MOLHADAS_PAREDE):  # baths: the layout centred between the wall faces (no slivers)
                jx = _juntas(min(xs) + 0.05, max(xs) - 0.05, mod[0])
                jz = _juntas(min(zs) + 0.05, max(zs) - 0.05, mod[1])
            else:
                jx = [min(xs) + mod[0] * k for k in range(1, 99) if min(xs) + mod[0] * k < max(xs) - 0.01]
                jz = [min(zs) + mod[1] * k for k in range(1, 99) if min(zs) + mod[1] * k < max(zs) - 0.01]
            for x in jx:
                linhas.append((x - 0.001, min(zs), x + 0.001, max(zs), 0.0, 0.0006))
            for z in jz:
                linhas.append((min(xs), z - 0.001, max(xs), z + 0.001, 0.0, 0.0006))
            caixas(f"juntas_{d['id']}", linhas, MAT["junta"], COL["casca"])
            if len(d["contorno"]) == 4:            # a rectangle: every tile its own piece of stone (see ladrilhos)
                ladrilhos(f"piso_{d['id']}", [(p, r, q, t, 0.0, 0.0004) for p, q in _tiras(min(xs), max(xs), jx)
                                              for r, t in _tiras(min(zs), max(zs), jz)], MAT["ceramico"], COL["casca"])
    # the feature wall (limewash) behind the sofa: the living room's wall facing the sofa's back
    sofa = next((p for p in MOB if p["peca"] == "sofa" and p["divisao"] == "sala"), None)
    if sofa:
        sala = next(d for d in PL["divisoes"] if d["id"] == "sala")
        xs, zs = [p[0] for p in sala["contorno"]], [p[1] for p in sala["contorno"]]
        lado = {"x-": ("x", max(xs)), "x+": ("x", min(xs)), "z-": ("z", max(zs)), "z+": ("z", min(zs))}.get(sofa.get("frente"))
        if lado:
            e, v = lado
            d = -0.004 if v == max(xs if e == "x" else zs) else 0.0
            painel = (v + d, min(zs), v + d + 0.004, max(zs), 0.0, H) if e == "x" else (min(xs), v + d, max(xs), v + d + 0.004, 0.0, H)
            caixas("parede_destaque", [painel], MAT["destaque"], COL["casca"])
    rodapes()


def rodapes(alt=0.07, esp=0.012):
    """Skirting on the faces of the wall pieces that stand on the floor and face a room (not across open passages,
    not outside)."""
    lista = []
    for w in PAREDES:
        eixo, (x0, z0, x1, z1) = ret_parede(w)
        s, fim = (x0, x1) if eixo == "x" else (z0, z1)
        segs = []
        for o in sorted(w.get("o", []), key=lambda o: o["r"][0]):
            a, b = o["r"]
            segs.append((s, a))
            if o["k"] == "win" or (o.get("sill") or 0) > 0.05:
                segs.append((a, b))
            s = b
        segs.append((s, fim))
        for a, b in segs:
            if b - a < 0.02:
                continue
            for f, sg in (((z0, -1), (z1, 1)) if eixo == "x" else ((x0, -1), (x1, 1))):
                for did, p, q in _trechos(eixo, f, sg, a, b):      # per room in front: none in the bathrooms
                    if did.startswith(MOLHADAS_PAREDE):
                        continue
                    g0, g1 = sorted((f, f + sg * esp))
                    lista.append((p, g0, q, g1, 0, alt) if eixo == "x" else (g0, p, g1, q, 0, alt))
    caixas("rodapes", lista, MAT["lacado"], COL["casca"])


MOLHADAS_PAREDE = ("wc",)      # rooms whose walls get the wet-room finish (paint/tiles, no skirting)


def _trechos(eixo, f, s, a, b):
    """The runs of a wall face [a, b] (along the wall) by the room in front of it: [(room id, from, to)] — the line
    5 cm in front of the face crossed with each room's outline (even-odd), so the runs end on the room limits."""
    q = f + s * 0.05
    out = []
    for d in PL["divisoes"]:
        c, us = d["contorno"], []
        for i in range(len(c)):
            p1, p2 = c[i], c[(i + 1) % len(c)]
            u1, v1, u2, v2 = (p1[0], p1[1], p2[0], p2[1]) if eixo == "x" else (p1[1], p1[0], p2[1], p2[0])
            if (v1 > q) != (v2 > q):
                us.append(u1 + (u2 - u1) * (q - v1) / (v2 - v1))
        us.sort()
        for i in range(0, len(us) - 1, 2):
            lo, hi = max(us[i], a), min(us[i + 1], b)
            if hi - lo > 0.02:
                out.append((d["id"], lo, hi))
    return sorted(out, key=lambda t: t[1])


def _juntas(lo, hi, passo, de=None, ate=None):
    """Tile joints on the span [lo, hi]: a joint or a tile at the centre, whichever leaves the larger cut pieces at
    both ends (a tie: the tile at the centre); the same grid extended over [de, ate]."""
    c = (lo + hi) / 2
    grade = lambda off, a, b: [c + off + k * passo for k in range(-80, 81) if a + 1e-3 < c + off + k * passo < b - 1e-3]
    def pontas(off):
        js = grade(off, lo, hi)
        return (round(min(js[0] - lo, hi - js[-1]), 4) if js else hi - lo), off
    _, off = max(pontas(0.0), pontas(passo / 2))
    return grade(off, lo if de is None else de, hi if ate is None else ate)


def _numa_divisao(px, pz):
    for d in PL["divisoes"]:
        c, ins = d["contorno"], False
        for i in range(len(c)):
            (x1, z1), (x2, z2) = c[i], c[(i + 1) % len(c)]
            if (z1 > pz) != (z2 > pz) and px < (x2 - x1) * (pz - z1) / (z2 - z1) + x1:
                ins = not ins
        if ins:
            return True
    return False


# ------------------------------------------------------------------ bathrooms: wall finishes and pre-walls
def _paineis(eixo, g0, g1, a, b, aberturas, y0=0.0, y1=None):
    """Boxes covering the strip [a, b] of a wall face (g0..g1 across it) from y0 to y1, open at the doors and
    windows of that wall (a window keeps the strip below its sill)."""
    y1 = H if y1 is None else y1
    C = (lambda p, q, u, v: (p, g0, q, g1, u, v)) if eixo == "x" else (lambda p, q, u, v: (g0, p, g1, q, u, v))
    out, s = [], a
    for o in sorted(aberturas, key=lambda o: o["r"][0]):
        oa, ob = max(o["r"][0], a), min(o["r"][1], b)
        if ob <= oa:
            continue
        if oa > s:
            out.append(C(s, oa, y0, y1))
        if o["k"] == "win" or (o.get("sill") or 0) > 0.05:
            out.append(C(oa, ob, y0, min(o.get("sill", 0.9), y1)))
        out.append(C(oa, ob, max(o.get("head", 2.1 if o["k"] != "open" else 2.25), y0), y1))
        s = max(s, ob)
    if b > s:
        out.append(C(s, b, y0, y1))
    return [c for c in out if c[5] - c[4] > 1e-4]


def _faces_molhadas(did):
    """Every wall face (sides and ends of each wall piece) in front of room `did`:
    [(axis of the face, face coordinate, inward sign, from, to, the wall's openings)]."""
    out = []
    for w in PAREDES:
        e, (x0, z0, x1, z1) = ret_parede(w)
        o = w.get("o", [])
        lados = [(e, f, s, a, b, o) for f, s in (((z0, -1), (z1, 1)) if e == "x" else ((x0, -1), (x1, 1)))
                 for a, b in [((x0, x1) if e == "x" else (z0, z1))]]
        e2 = "z" if e == "x" else "x"                       # the wall's two ends (a step between walls shows)
        pontas = [(e2, f, s, a, b, []) for f, s in (((x0, -1), (x1, 1)) if e == "x" else ((z0, -1), (z1, 1)))
                  for a, b in [((z0, z1) if e == "x" else (x0, x1))]]
        for eixo, f, s, a, b, ab in lados + pontas:
            out += [(eixo, f, s, p, q, ab) for d, p, q in _trechos(eixo, f, s, a, b) if d == did]
    return out


def revestimentos():
    """The bathrooms: sand mineral lime paint on every wall face; 120 x 60 travertine-look porcelain (2 mm joints,
    the layout centred on the shower or bath) floor to ceiling on each face a shower base or a bath stands against,
    from that fixture's top; tiled returns closing the gaps between a fixture's ends and the walls; the bath's tiled
    front wall to wall; the pre-wall of each wall-hung WC (0,18 deep x 1,10 high, the WC box's width) with a porcelain
    shelf."""
    tinta, ladrilho, juntas, pre, placas = [], [], [], [], []
    for d in PL["divisoes"]:
        if not d["id"].startswith(MOLHADAS_PAREDE):
            continue
        faces = _faces_molhadas(d["id"])
        fixos = [p for p in MOB if p["divisao"] == d["id"] and p["peca"] in ("base_duche", "banheira")]
        for eixo, f, s, a, b, ab in faces:
            g0, g1 = sorted((f, f + s * 0.003))
            tinta += _paineis(eixo, g0, g1, a, b, ab)
            for fx in fixos:
                al = fx["x"] if eixo == "x" else fx["z"]
                perp = fx["z"] if eixo == "x" else fx["x"]
                folga = min(abs(f - perp[0]), abs(f - perp[1]))
                if folga > 0.06 or al[1] < a + 0.02 or al[0] > b - 0.02:
                    continue                                   # this fixture does not stand against this face
                lo = a if al[0] - a <= 0.07 else max(al[0], a)  # into the corner when the fixture fills the wall
                hi = b if b - al[1] <= 0.07 else min(al[1], b)
                topo = fx["y"][1]
                y0 = topo                                       # from the fixture's top (a gap below is filled, below)
                t0, t1 = sorted((f + s * 0.003, f + s * 0.011))
                filas = _juntas(topo, H, 0.6, y0, H)            # rows: the same on every face of this fixture
                colunas = _juntas(max(al[0], a), min(al[1], b), 1.2, lo, hi)
                for pan in _paineis(eixo, t0, t1, lo, hi, ab, y0):      # cut into tiles on the joints
                    p0, p1 = (pan[0], pan[2]) if eixo == "x" else (pan[1], pan[3])
                    ladrilho += [(m, t0, n, t1, u, v) if eixo == "x" else (t0, m, t1, n, u, v)
                                 for u, v in _tiras(pan[4], pan[5], filas) for m, n in _tiras(p0, p1, colunas)]
                j0, j1 = sorted((f + s * 0.011, f + s * 0.0115))
                C = (lambda p, q, u, v: (p, j0, q, j1, u, v)) if eixo == "x" else (lambda p, q, u, v: (j0, p, j1, q, u, v))
                for y in filas:
                    juntas.append(C(lo, hi, y - 0.001, y + 0.001))
                for q in colunas:
                    juntas.append(C(q - 0.001, q + 0.001, y0, H))
        for fx in fixos:
            topo = fx["y"][1]
            ao_x = fx.get("frente", "z+") in ("z+", "z-")      # the fixture's length runs along plan x
            al, perp = (fx["x"], fx["z"]) if ao_x else (fx["z"], fx["x"])
            # the gap between each end of the fixture and the wall there: a tiled return up to the fixture's top
            for eixo, f, s, a, b, ab in faces:
                if eixo != ("z" if ao_x else "x") or not a - 0.01 <= (perp[0] + perp[1]) / 2 <= b + 0.01:
                    continue
                sup = f + s * 0.003
                for ponta in al:
                    if 0.002 < (ponta - sup) * s < 0.07:
                        p0, p1 = sorted((sup, ponta))
                        ladrilho.append((p0, perp[0], p1, perp[1], 0.0, topo) if ao_x
                                        else (perp[0], p0, perp[1], p1, 0.0, topo))
            if fx["peca"] != "banheira":
                continue
            # the built-in bath: the library's tub (frente=False: rim, basin, waste) and our tiled front, 2 cm, up to
            # the rim's underside, its joints on the back wall's columns
            fr = fx.get("frente", "z+")
            sg = 1 if fr.endswith("+") else -1
            q1 = perp[1] if sg > 0 else perp[0]
            g0, g1 = sorted((q1, q1 - sg * 0.02))
            colunas = _juntas(al[0], al[1], 1.2)
            for m, n in _tiras(al[0], al[1], colunas):
                ladrilho.append((m, g0, n, g1, 0.0, topo - 0.02) if ao_x else (g0, m, g1, n, 0.0, topo - 0.02))
            j0, j1 = sorted((q1, q1 + sg * 0.0005))
            for q in colunas:
                juntas.append((q - 0.001, j0, q + 0.001, j1, 0.0, topo - 0.02) if ao_x
                              else (j0, q - 0.001, j1, q + 0.001, 0.0, topo - 0.02))
        for p in MOB:
            if p["divisao"] != d["id"] or p["peca"] != "sanita":
                continue
            x0, x1, z0, z1 = p["x"][0], p["x"][1], p["z"][0], p["z"][1]
            c = {"x-": (x1 - 0.18, z0, x1, z1), "x+": (x0, z0, x0 + 0.18, z1),
                 "z-": (x0, z1 - 0.18, x1, z1), "z+": (x0, z0, x1, z0 + 0.18)}[p.get("frente")]
            pre.append((*c, 0.0, 1.10))
            ladrilho.append((c[0] - 0.01, c[1] - 0.01, c[2] + 0.01, c[3] + 0.01, 1.10, 1.12))   # porcelain shelf
            fr = p.get("frente")                       # brass flush plate 0,25 x 0,16 at 0,95 (the WC is called placa=0)
            cx, cz = (c[0] + c[2]) / 2, (c[1] + c[3]) / 2
            frente = {"x-": c[0], "x+": c[2], "z-": c[1], "z+": c[3]}[fr]
            g = sorted((frente, frente + (-1 if fr.endswith("-") else 1) * 0.006))
            placas.append((g[0], cz - 0.125, g[1], cz + 0.125, 0.87, 1.03) if fr[0] == "x"
                          else (cx - 0.125, g[0], cx + 0.125, g[1], 0.87, 1.03))
    caixas("wc_tinta", tinta, MAT["parede_wc"], COL["casca"])
    ladrilhos("wc_revestimento", ladrilho, MAT["revestimento_wc"], COL["casca"])
    caixas("wc_juntas", juntas, MAT["junta"], COL["casca"])
    caixas("wc_preparedes", pre, MAT["parede_wc"], COL["carpintarias"])
    caixas("wc_placas", placas, MAT["latao"], COL["carpintarias"])
    print(f"revestimentos: {len(tinta)} painéis de tinta, {len(ladrilho)} ladrilhos, {len(juntas)} juntas, "
          f"{len(pre)} pré-paredes", flush=True)


def _tiras(lo, hi, js):
    """[lo, hi] cut at the joints js: [(from, to), ...]."""
    p = [lo] + [j for j in js if lo + 1e-3 < j < hi - 1e-3] + [hi]
    return list(zip(p[:-1], p[1:]))


def ladrilhos(nome, celulas, mat, col):
    """Each tile its own object with its origin moved at random: the library's textures are mapped on object
    coordinates, so every tile shows another part of the stone and no vein runs on across a joint."""
    rnd = random.Random(nome)
    for i, c in enumerate(celulas):
        bm = bmesh.new()
        caixa(bm, *c)
        if not bm.verts:
            bm.free()
            continue
        ob = objeto(f"{nome}_{i:03d}", bm, mat, col)
        off = Vector((rnd.uniform(0, 4), rnd.uniform(0, 4), rnd.uniform(0, 4)))
        ob.data.transform(Matrix.Translation(-off))
        ob.location = off


# ------------------------------------------------------------------ windows and doors
def vaos():
    for w in PAREDES:
        eixo, (x0, z0, x1, z1) = ret_parede(w)
        ext = w["id"].startswith("E")
        for o in w.get("o", []):
            a, b = o["r"]
            if o["k"] == "win":
                janela(w["id"], eixo, (x0, z0, x1, z1), a, b, o.get("sill", 0.9), o.get("head", 2.2))
            elif o["k"] in ("door", "glass", "entry"):
                porta(w["id"], eixo, (x0, z0, x1, z1), a, b, o.get("head", 2.05), o["k"], ext, o.get("folhas", 1),
                      o.get("vidro", False))
            elif o["k"] == "open" and (o.get("sill") or 0) > 0.05:      # pass-through above a counter: a stone sill
                s = o["sill"]
                c = (a, z0 - 0.02, b, z1 + 0.02, s - 0.02, s) if eixo == "x" else (x0 - 0.02, a, x1 + 0.02, b, s - 0.02, s)
                caixas(f"passa_pratos_{w['id']}", [c], MAT["quartzito"], COL["vaos"])


def janela(nome, eixo, r, a, b, sill, head, perfil=0.055):
    """A two-leaf sliding aluminium window set ~half-way out in the wall; a stone sill inside; the reveal plastered.
    Works on walls along x or along z: the inside is the side with a room."""
    x0, z0, x1, z1 = r
    m = (a + b) / 2
    if eixo == "x":
        dentro_menor = _numa_divisao(m, z0 - 0.05)
        fi, fe = (z0, z1) if dentro_menor else (z1, z0)
    else:
        dentro_menor = _numa_divisao(x0 - 0.05, m)
        fi, fe = (x0, x1) if dentro_menor else (x1, x0)
    s = 1 if fe > fi else -1                              # from the inside face towards the outside
    f0 = fi + s * (abs(fe - fi) * 0.55)
    f1 = f0 + s * 0.06
    lo, hi = min(f0, f1), max(f0, f1)

    def C(p, q, d0, d1, y0, y1):                          # a box from along-wall (p, q) and across-wall (d0, d1)
        return (p, min(d0, d1), q, max(d0, d1), y0, y1) if eixo == "x" else (min(d0, d1), p, max(d0, d1), q, y0, y1)
    fr = [C(a, b, lo, hi, sill, sill + perfil), C(a, b, lo, hi, head - perfil, head), C(a, a + perfil, lo, hi, sill, head),
          C(b - perfil, b, lo, hi, sill, head), C(m - perfil * 0.6, m + perfil * 0.6, lo, hi, sill, head)]
    caixas(f"caixilho_{nome}_{a}", fr, MAT["aluminio"], COL["vaos"])
    g0 = f0 + s * 0.02
    caixas(f"vidro_{nome}_{a}", [C(a + perfil, m - perfil * 0.6, g0, g0 + s * 0.006, sill + perfil, head - perfil),
                                 C(m + perfil * 0.6, b - perfil, g0 + s * 0.014, g0 + s * 0.02, sill + perfil, head - perfil)],
           MAT["vidro"], COL["vaos"])
    caixas(f"peitoril_{nome}_{a}", [C(a - 0.03, b + 0.03, fi - s * 0.03, f0, sill - 0.03, sill)], MAT["quartzito"], COL["vaos"])


def porta(nome, eixo, r, a, b, head, tipo, ext, folhas=1, envidracada=False):
    """A lacquered leaf, closed, in a lined frame — 20 mm jambs and head across the whole wall thickness, a 12 mm stop
    behind the leaf, 3 mm joints, trims on both faces — with a brass lever; the entrance door in walnut. Until
    2026-12-09 the leaf stood 10 mm short of a bare opening with no lining, a slit of light down both sides (user: «a
    porta tem uma brecha … se não for uma porta de correr não queria essa brecha»). `folhas` = 2: a double door, two
    leaves meeting in the middle (3 mm), a lever on each by the meeting edge (the T3 hall–living door, user 2026-12-09:
    «não faças porta dupla de correr e faz apenas porta dupla»); `envidracada`: each leaf a lacquered frame (stiles and
    top rail 0,10, bottom rail 0,20) round a satin glass pane, so the living room's daylight reaches the hall."""
    x0, z0, x1, z1 = r
    t, ad, j, bt = 0.04, 0.02, 0.003, 0.012
    folha_m = MAT["nogueira"] if tipo == "entry" else MAT["lacado"]
    c0, c1 = (z0, z1) if eixo == "x" else (x0, x1)          # the wall's two faces
    cc = (c0 + c1) / 2

    def bx(a0, a1, k0, k1, y0, y1):                          # along the wall a0…a1, across it k0…k1
        return (a0, k0, a1, k1, y0, y1) if eixo == "x" else (k0, a0, k1, a1, y0, y1)

    topo = head - ad - j
    if folhas == 2:
        m = (a + b) / 2
        vaos_f = [(a + ad + j, m - j / 2), (m + j / 2, b - ad - j)]
    else:
        vaos_f = [(a + ad + j, b - ad - j)]
    for i, (f0, f1) in enumerate(vaos_f):
        if envidracada:
            e, eb, ev = 0.10, 0.20, 0.012
            caixas(f"porta_{nome}_{a}_{i}", [bx(f0, f0 + e, cc - t / 2, cc + t / 2, 0.008, topo),
                                             bx(f1 - e, f1, cc - t / 2, cc + t / 2, 0.008, topo),
                                             bx(f0 + e, f1 - e, cc - t / 2, cc + t / 2, topo - e, topo),
                                             bx(f0 + e, f1 - e, cc - t / 2, cc + t / 2, 0.008, 0.008 + eb)], folha_m,
                   COL["vaos"])
            caixas(f"vidro_porta_{nome}_{a}_{i}", [bx(f0 + e - 0.01, f1 - e + 0.01, cc - ev / 2, cc + ev / 2, 0.008 + eb - 0.01,
                                                      topo - e + 0.01)], MAT["vidro_acetinado"], COL["vaos"])
        else:
            caixas(f"porta_{nome}_{a}_{i}", [bx(f0, f1, cc - t / 2, cc + t / 2, 0.008, topo)], folha_m, COL["vaos"])
    forro = [bx(a, a + ad, c0, c1, 0, head), bx(b - ad, b, c0, c1, 0, head), bx(a, b, c0, c1, head - ad, head),
             # the stop on the far side of the leaf, overlapping it 12 mm: no light through the joints
             bx(a + ad, a + ad + 0.015, cc + t / 2, cc + t / 2 + bt, 0, head - ad),
             bx(b - ad - 0.015, b - ad, cc + t / 2, cc + t / 2 + bt, 0, head - ad),
             bx(a + ad, b - ad, cc + t / 2, cc + t / 2 + bt, head - ad - 0.015, head - ad)]
    if folhas == 2:                                          # the astragal over the meeting joint, far side
        forro.append(bx(m - 0.015, m + 0.015, cc + t / 2, cc + t / 2 + 0.006, 0.008, topo))
    aros = [bx(a - 0.07, a, c0 - 0.012, c0, 0, head + 0.07), bx(b, b + 0.07, c0 - 0.012, c0, 0, head + 0.07),
            bx(a - 0.07, b + 0.07, c0 - 0.012, c0, head, head + 0.07),
            bx(a - 0.07, a, c1, c1 + 0.012, 0, head + 0.07), bx(b, b + 0.07, c1, c1 + 0.012, 0, head + 0.07),
            bx(a - 0.07, b + 0.07, c1, c1 + 0.012, head, head + 0.07)]
    if folhas == 2:
        pux = [bx(m - 0.09, m - 0.07, cc - t / 2 - 0.06, cc + t / 2 + 0.06, 1.0, 1.02),
               bx(m + 0.07, m + 0.09, cc - t / 2 - 0.06, cc + t / 2 + 0.06, 1.0, 1.02)]
    else:
        pux = [bx(b - ad - 0.09, b - ad - 0.07, cc - t / 2 - 0.06, cc + t / 2 + 0.06, 1.0, 1.02)]
    caixas(f"aros_{nome}_{a}", aros + forro, MAT["lacado"], COL["vaos"])
    caixas(f"puxador_{nome}_{a}", pux, MAT["latao"], COL["vaos"])
    if tipo == "entry":         # a stone threshold across the wall: the rooms' floors stop at its inner face, and a 360°
        # photo saw the sky through the gap under the entrance door (2026-12-09)
        caixas(f"soleira_{nome}_{a}", [bx(a - 0.02, b + 0.02, min(c0, c1) - 0.03, max(c0, c1) + 0.03, -0.02, 0.006)],
               MAT["quartzito"], COL["vaos"])


# ------------------------------------------------------------------ built-in joinery
def carpintarias():
    for p in MOB:
        tipo = p["peca"]
        x0, x1, z0, z1, y0, y1 = p["x"][0], p["x"][1], p["z"][0], p["z"][1], p["y"][0], p["y"][1]
        f = p.get("frente") or _frente_livre(p)
        if tipo == "bancada":
            baixo(p["id"], x0, z0, x1, z1, y1, f)
        elif tipo == "roupeiro":
            roupeiro(p["id"], x0, z0, x1, z1, y1, f)
        elif tipo in ("armario_alto", "frigorifico"):
            coluna(p["id"], x0, z0, x1, z1, y1, f)
        elif tipo == "armario_suspenso":
            suspenso(p["id"], x0, z0, x1, z1, y0, y1, f)
        elif tipo == "placa":
            caixas(p["id"], [(x0, z0, x1, z1, y0, y0 + 0.006)], MAT["vidro_preto"], COL["carpintarias"])
        elif tipo == "lava_loica":
            caixas(p["id"], [(x0, z0, x1, z1, y0 - 0.004, y0 - 0.002)], MAT["inox"], COL["carpintarias"])
            cx, cz = (x0 + x1) / 2, z0 + 0.03 if f in ("z-", None) else z1 - 0.03
            caixas(p["id"] + "_torneira", [(cx - 0.015, cz - 0.015, cx + 0.015, cz + 0.015, y0, y0 + 0.22),
                                           (cx - 0.012, cz, cx + 0.012, cz + 0.17, y0 + 0.2, y0 + 0.22)], MAT["inox"], COL["carpintarias"])


def _frente_livre(p):
    """The side of a built-in facing the room's middle (when the layout gives none)."""
    d = next((d for d in PL["divisoes"] if d["id"] == p["divisao"]), None)
    if not d:
        return "z-"
    cx = sum(q[0] for q in d["contorno"]) / len(d["contorno"])
    cz = sum(q[1] for q in d["contorno"]) / len(d["contorno"])
    mx, mz = (p["x"][0] + p["x"][1]) / 2, (p["z"][0] + p["z"][1]) / 2
    return ("x-" if cx < mx else "x+") if abs(cx - mx) / max(p["x"][1] - p["x"][0], 1e-3) > abs(cz - mz) / max(p["z"][1] - p["z"][0], 1e-3) else ("z-" if cz < mz else "z+")


def _frentes(x0, z0, x1, z1, y0, y1, f, passo=0.6, gap=0.003):
    """Door fronts on the side f, divided about every `passo` m by shadow gaps; the carcass behind."""
    corpo, frentes, rasgos = [], [], []
    e = 0.019
    if f in ("x-", "x+"):
        xf0, xf1 = (x0, x0 + e) if f == "x-" else (x1 - e, x1)
        corpo.append((x0 + e if f == "x-" else x0, z0, x1 if f == "x-" else x1 - e, z1, y0, y1))
        n = max(1, round((z1 - z0) / passo))
        for i in range(n):
            a, b = z0 + (z1 - z0) * i / n + gap, z0 + (z1 - z0) * (i + 1) / n - gap
            frentes.append((xf0, a, xf1, b, y0, y1))
    else:
        zf0, zf1 = (z0, z0 + e) if f == "z-" else (z1 - e, z1)
        corpo.append((x0, z0 + e if f == "z-" else z0, x1, z1 if f == "z-" else z1 - e, y0, y1))
        n = max(1, round((x1 - x0) / passo))
        for i in range(n):
            a, b = x0 + (x1 - x0) * i / n + gap, x0 + (x1 - x0) * (i + 1) / n - gap
            frentes.append((a, zf0, b, zf1, y0, y1))
    return corpo, frentes


def baixo(nome, x0, z0, x1, z1, topo, f):
    """A base unit run: recessed plinth, walnut fronts (20 mm grip groove under the worktop), 20 mm quartzite top."""
    rec = 0.06
    pl = {"x-": (x0 + rec, z0, x1, z1), "x+": (x0, z0, x1 - rec, z1), "z-": (x0, z0 + rec, x1, z1), "z+": (x0, z0, x1, z1 - rec)}[f]
    caixas(nome + "_rodape", [(*pl[:2], *pl[2:], 0.0, 0.10)], MAT["sombra"], COL["carpintarias"])
    corpo, frentes = _frentes(x0, z0, x1, z1, 0.10, topo - 0.045, f)
    caixas(nome + "_corpo", corpo, MAT["lacado"], COL["carpintarias"])
    caixas(nome + "_frentes", frentes, MAT["nogueira"], COL["carpintarias"])
    rg = {"x-": (x0 + 0.03, z0, x1, z1), "x+": (x0, z0, x1 - 0.03, z1), "z-": (x0, z0 + 0.03, x1, z1), "z+": (x0, z0, x1, z1 - 0.03)}[f]
    caixas(nome + "_rasgo", [(*rg[:2], *rg[2:], topo - 0.045, topo - 0.02)], MAT["sombra"], COL["carpintarias"])
    o = {"x-": (x0 - 0.02, z0, x1, z1), "x+": (x0, z0, x1 + 0.02, z1), "z-": (x0, z0 - 0.02, x1, z1), "z+": (x0, z0, x1, z1 + 0.02)}[f]
    caixas(nome + "_tampo", [(*o[:2], *o[2:], topo - 0.02, topo)], MAT["quartzito"], COL["carpintarias"])


def coluna(nome, x0, z0, x1, z1, topo, f):
    rec = 0.06
    pl = {"x-": (x0 + rec, z0, x1, z1), "x+": (x0, z0, x1 - rec, z1), "z-": (x0, z0 + rec, x1, z1), "z+": (x0, z0, x1, z1 - rec)}[f]
    caixas(nome + "_rodape", [(*pl[:2], *pl[2:], 0.0, 0.10)], MAT["sombra"], COL["carpintarias"])
    corpo, frentes = _frentes(x0, z0, x1, z1, 0.10, topo, f, passo=0.55)
    caixas(nome + "_corpo", corpo, MAT["lacado"], COL["carpintarias"])
    caixas(nome + "_frentes", frentes, MAT["nogueira"], COL["carpintarias"])


# built-in wardrobes: layout piece -> doors, sliding or hinged, front finish, handles (the layout's names say which)
ROUPEIROS = {
    "p_q1_roupeiro": dict(portas=2, correr=True),                                    # sliding, walnut, flush brass pulls
    "p_q2_roupeiro": dict(portas=3),                                                 # three doors, walnut, push to open
    "p_q3_roupeiro": dict(portas=2, frente="lacado_creme", puxador="carvalho"),      # cream lacquer, oak pulls
    "p_h_roupeiro": dict(portas=2),                                                  # walnut, no handles
}


def _parede_em(eixo, v, lo, hi, tol=0.03):
    """A wall face at plan coordinate v (x if eixo == "x", else z) running past lo..hi along the other axis."""
    for w in PAREDES:
        (ax, az), (bx, bz), t = w["a"], w["b"], w["t"]
        if eixo == "x" and abs(ax - bx) < 1e-6 and min(az, bz) <= lo + tol and max(az, bz) >= hi - tol:
            if min(abs(ax - t / 2 - v), abs(ax + t / 2 - v)) < tol:
                return True
        if eixo == "z" and abs(az - bz) < 1e-6 and min(ax, bx) <= lo + tol and max(ax, bx) >= hi - tol:
            if min(abs(az - t / 2 - v), abs(az + t / 2 - v)) < tol:
                return True
    return False


def roupeiro(nome, x0, z0, x1, z1, topo, f):
    """A built-in wardrobe: carcass, recessed plinth, doors (hinged with 3 mm shadow gaps, or two sliding leaves on two
    tracks), a finished end panel on each end that is not against a wall (design rulebook 8.7: no unit ending without a
    trim), and a painted bulkhead from its top to the ceiling so it reads built in."""
    op = ROUPEIROS.get(nome, {})
    fm = MAT[op.get("frente", "nogueira")]
    e = 0.019
    run = "x" if f in ("z-", "z+") else "z"                  # the fronts run along this axis
    ua, ub = (x0, x1) if run == "x" else (z0, z1)
    lo, hi = (z0, z1) if run == "x" else (x0, x1)
    df, s = {"z-": (z0, 1), "z+": (z1, -1), "x-": (x0, 1), "x+": (x1, -1)}[f]    # front plane; s: towards the back
    db = df + s * (hi - lo)

    def B(u0, u1, d0, d1, y0, y1):
        return (u0, min(d0, d1), u1, max(d0, d1), y0, y1) if run == "x" else (min(d0, d1), u0, max(d0, d1), u1, y0, y1)

    eixo_pontas = run                                          # an end's wall is a wall at u = ua / ub
    livre_a = not _parede_em(eixo_pontas, ua, lo, hi)
    livre_b = not _parede_em(eixo_pontas, ub, lo, hi)
    ia, ib = ua + (e if livre_a else 0.0), ub - (e if livre_b else 0.0)
    pontas = ([B(ua, ua + e, df, db, 0.0, topo)] if livre_a else []) + ([B(ub - e, ub, df, db, 0.0, topo)] if livre_b else [])
    if pontas:
        caixas(nome + "_ilhargas", pontas, fm, COL["carpintarias"])
    fundo_frentes = 2 * e + 0.016 if op.get("correr") else e
    caixas(nome + "_rodape", [B(ia, ib, df + s * 0.06, db, 0.0, 0.10)], MAT["sombra"], COL["carpintarias"])
    caixas(nome + "_corpo", [B(ia, ib, df + s * fundo_frentes, db, 0.10, topo)], MAT["lacado"], COL["carpintarias"])
    caixas(nome + "_sanca", [B(ua, ub, df, db, topo, H - 0.001)], MAT["parede"], COL["casca"])
    n = op.get("portas", max(1, round((ib - ia) / 0.55)))
    frentes, pux, rasgos = [], [], []
    if op.get("correr"):                                       # two leaves, the left one on the back track, 3 cm overlap
        w = (ib - ia) / 2 + 0.015
        for i, (u0, u1) in enumerate(((ia + 0.002, ia + w), (ib - w, ib - 0.002))):
            d0 = df + s * (e + 0.008) if i == 0 else df
            frentes.append(B(u0, u1, d0, d0 + s * e, 0.105, topo - 0.005))
            uc = u0 + 0.06 if i == 0 else u1 - 0.06           # flush pull near each leaf's outer edge
            pux.append(B(uc - 0.0125, uc + 0.0125, d0 - s * 0.001, d0, 0.92, 1.08))
            rasgos.append(B(uc - 0.0075, uc + 0.0075, d0 - s * 0.0015, d0 - s * 0.001, 0.935, 1.065))
    else:
        for i in range(n):
            u0, u1 = ia + (ib - ia) * i / n + 0.0015, ia + (ib - ia) * (i + 1) / n - 0.0015
            frentes.append(B(u0, u1, df, df + s * e, 0.103, topo - 0.003))
            if op.get("puxador"):                              # a bar pull on each door's edge nearer the middle
                uc = u1 - 0.045 if (u0 + u1) / 2 < (ia + ib) / 2 - 0.01 else u0 + 0.045
                pux.append(B(uc - 0.011, uc + 0.011, df - s * 0.028, df - s * 0.010, 0.90, 1.22))
                for yy in (0.93, 1.19):
                    pux.append(B(uc - 0.006, uc + 0.006, df - s * 0.010, df, yy - 0.006, yy + 0.006))
    caixas(nome + "_frentes", frentes, fm, COL["carpintarias"])
    if pux:
        caixas(nome + "_puxadores", pux, MAT["carvalho"] if op.get("puxador") == "carvalho" else MAT["latao"],
               COL["carpintarias"])
    if rasgos:
        caixas(nome + "_rasgos", rasgos, MAT["sombra"], COL["carpintarias"])
    print(f"roupeiro {nome}: {n} portas{' de correr' if op.get('correr') else ''}, ilhargas "
          f"{'a ' if livre_a else ''}{'b' if livre_b else ''}", flush=True)


def suspenso(nome, x0, z0, x1, z1, y0, y1, f):
    corpo, frentes = _frentes(x0, z0, x1, z1, y0, y1, f, passo=0.5)
    caixas(nome + "_corpo", corpo, MAT["lacado"], COL["carpintarias"])
    caixas(nome + "_frentes", frentes, MAT["nogueira"], COL["carpintarias"])
    caixas(nome + "_led", [(x0 + 0.03, z0 + 0.03, x1 - 0.03, z1 - 0.03, y0 - 0.004, y0)], MAT["led"], COL["carpintarias"])


# ------------------------------------------------------------------ pieces from the library (another session's work)
# layout piece id or type -> (library function, its arguments from the layout box: width across the front, depth, height)
BIBLIOTECA = {
    # T3 living room — PEC-CQ-18 sofa (approved 2026-12-02) with the T3 throw-pillow set; bouclé rug with a rust binding
    "p_s_sofa": ("sofa_baixo", lambda L, P, A, lib: dict(largura=L, prof=P, altura=A, assentos=2, soltas=lib.SOLTAS_T3)),
    "p_s_tapete": ("tapete_boucle", lambda L, P, A, lib: dict(largura=L, prof=P)),                 # approved 2026-12-02
    "p_s_mesa_centro": ("mesa_centro_travertino", lambda L, P, A, lib: dict(largura=L, prof=P, altura=A)),   # approved
    "p_s_candeeiro_pe": ("candeeiro_pe", lambda L, P, A, lib: dict()),                       # Ø0,30 × 1,60, 2700 K inside
    # linear pendant: heights absolute (root at the floor under it), bar along the library's x -> along the table
    "p_s_pendente": ("pendente_linear", lambda L, P, A, lib: dict(altura_base=1.55, teto=H), {"chao": True, "ao_longo": True}),
    "p_s_mesa": ("mesa_jantar_oval", lambda L, P, A, lib: dict(), {"ao_longo": True}),              # 1,80 × 0,90 × 0,75
    # dining chairs: the layout's "frente" is the side a chair is pulled out to (its back): the seat faces the other way
    # six (user 2026-12-02: two each side, one at each end), REF-CQ-06 upholstered, 0,50 × 0,50 × 0,78
    "p_s_cad_*": ("cadeira_jantar", lambda L, P, A, lib: dict(), {"inverte": True, "acaso": 1.5}),
    # three amber globes over the pass-through counter, 0,75 above it (user 2026-12-02: three)
    "p_k_globo*": ("pendente_globo", lambda L, P, A, lib: dict(altura_base=1.65, teto=H), {"chao": True}),
    "p_s_aparador": ("aparador_canelado", lambda L, P, A, lib: dict(largura=L, prof=P, altura=A)),   # 1,60 × 0,42 × 0,75
    "p_s_movel_tv": ("movel_tv_suspenso", lambda L, P, A, lib: dict(largura=L, prof=P, base=0.25), {"chao": True}),
    "p_s_tv": ("televisor", lambda L, P, A, lib: dict(polegadas=65), {"na_parede": True}),
    # decoration (biblioteca/decoracao_cq, "D." functions)
    "p_s_cand_mesa": ("D.candeeiro_mesa", lambda L, P, A, lib: dict(altura=A)),
    "p_s_taca": ("D.grupo_aparador", lambda L, P, A, lib: dict(), {"origem": (10.9, 1.31)}),     # the bowl's centre (plan)
    "p_s_quadro": ("D.tela_abstrata", lambda L, P, A, lib: dict(largura=L, altura=A), {"na_parede": True}),
    "p_s_cortinado": ("D.cortinado_onda", lambda L, P, A, lib: dict(largura=L, altura=round(A - 0.02, 3)), {"na_parede": True}),
    "p_k_ervas": ("D.vasos_ervas", lambda L, P, A, lib: dict()),             # 2 pots Ø0,13, 0,16 apart, along x
    # olive tree stand-in at the sideboard's end (user OK 2026-12-02): a local CC0 potted plant
    "p_s_oliveira": ("D._importar", lambda L, P, A, lib: dict(ativo="potted_plant_01", nome="CQ_oliveira_substituta"),
                     {"chao": True}),
    # T3 master bedroom (q1)
    "p_q1_cabeceira": ("cabeceira_painel", lambda L, P, A, lib: dict(largura=L, altura=A, esp=P)),   # bed's width 1,66
    "p_q1_cama": ("cama_estofada", lambda L, P, A, lib: dict(colchao=(1.60, 1.90))),                 # base 1,66 × 1,96
    "p_q1_mc": ("mesa_cabeceira", lambda L, P, A, lib: dict(largura=L, prof=P, altura=A)),           # 0,45 × 0,40 × 0,50
    "p_q1_cand": ("D.candeeiro_mesa", lambda L, P, A, lib: dict(altura=0.35, abajur_d=0.25, abajur_h=0.15, base_r=0.065,
                                                                 potencia=9), {"origem": (1.87, 0.13)}),  # back, bed side
    # (the shade Ø 0,25 clears the wall by 5 mm; the library's scene has it 0,12 out: 5 mm into the wall)
}
# pieces that follow another piece (same origin and turn): the bedding on the bed
SEGUEM = {
    "p_q1_cama": [("D.edredao", {"parede": "esq"}), ("D.manta_pes", {"parede": "esq"}),
                  ("D.almofadas_cama", {"cabeceira_y": None})],        # None -> the headboard's front face, measured
}
# anything else at an explicit place: (function, arguments, plan (x, z), height, turn in degrees)
AVULSOS = {
    "t3_proposta": [("D.tela_tonal", {}, (0.83, 0.0), 1.40, 0),                  # above the bed, on the head wall
                    ("D.estore_rolo", {"largura": 1.10, "altura_janela": 1.30, "descido": 0.45}, (0.05, 0.70), 2.27, 90)],
}
# decoration resting on a piece that has no box of its own in the layout: (function, arguments, the piece it rests on,
# offset from that piece's centre in plan (dx, dz), turn about the vertical (degrees)[, extra height: stacked])
POUSADOS = {
    "t3_proposta": [("D.livros_com_vela", {}, "p_s_mesa_centro", (0.05, -0.38), 8),
                    ("D.taca_madeira", {}, "p_s_mesa_centro", (-0.05, 0.36), 0),
                    ("D.centro_mesa", {}, "p_s_mesa", (0.0, 0.0), 90),
                    # kitchen: board leaning on the wall in the corner, jar of spoons by the hob, fruit at the pass-through
                    ("D.tabua_cortar", {}, "p_k_canto", (0.23, -0.10), -90),
                    ("D.jarra_colheres", {}, "p_k_bancada_a", (0.17, 1.29), 0),
                    ("D.fruteira", {}, "p_k_bancada_a", (0.03, -1.03), 0),
                    # bedside table: two books and a glass at the front, the lamp at the back (bed side)
                    ("D.livro", {"nome": "CQ_livro_cabeceira", "largura": 0.22, "prof": 0.15, "espessura": 0.03,
                                 "capa": "tela_creme"}, "p_q1_mc", (0.075, 0.10), 6),
                    ("D.livro", {"nome": "CQ_livro_cabeceira2", "largura": 0.20, "prof": 0.14, "espessura": 0.025,
                                 "capa": "tela_ferrugem"}, "p_q1_mc", (0.08, 0.095), -4, 0.03),    # on the first one
                    ("D.copo_agua", {}, "p_q1_mc", (-0.14, 0.12), 0),
                    # TV unit top (0,60): a book flat along the unit and a small plant, 0,18 off the wall, window end
                    ("D.livro", {"nome": "CQ_livro_tv1", "largura": 0.28, "prof": 0.22, "espessura": 0.03, "capa": "tela_creme"},
                     "p_s_movel_tv", (-0.02, 0.50), 90),
                    ("D._importar", {"ativo": "potted_plant_04", "nome": "CQ_vaso_tv"}, "p_s_movel_tv", (-0.02, 0.25), 0)],
}


def registo(p):
    """The library entry of a layout piece: by id, by id prefix ('p_s_cad_*'), then by type."""
    if p["id"] in BIBLIOTECA:
        return BIBLIOTECA[p["id"]]
    for k, v in BIBLIOTECA.items():
        if k.endswith("*") and p["id"].startswith(k[:-1]):
            return v
    return BIBLIOTECA.get(p["peca"])
ROT = {"z+": 0.0, "z-": math.pi, "x-": -math.pi / 2, "x+": math.pi / 2}   # library front -Y -> the layout's "frente"


def _funcao(nome, mods):
    """'D.x' -> decoracao_cq.x, 'W.x' -> casa_banho_cq.x (with their materials), else pecas_cq.x."""
    pre, _, curto = nome.rpartition(".")
    mod, m = mods[pre]
    return getattr(mod, curto), m


def _criar(nome, args, mods):
    """Call a library function with its materials (imported models take none; D._importar returns (root, meshes))."""
    f_, m_ = _funcao(nome, mods)
    try:
        o = f_(mats=m_, **args)
    except TypeError:
        o = f_(**args)
    return o[0] if isinstance(o, tuple) else o


def _wc_pecas(W):
    """The T3 bathrooms' pieces (casa_banho_cq, user 2026-12-02: generic sanitary ware now, brands later), placed by
    hand: (function, arguments, plan (x, z), height, turn in degrees in this model, [children: (function, arguments,
    local (x, y, z), turn)]). Wall pieces have their origin on the finished wall plane (paint +0,003, tiles +0,011),
    front -y. The library's close-up scenes map plan z to +Y (a mirror of this model's -z): options tied to the plan
    (which end a screen is fixed to, the bath's waste end, the hand shower away from the glass) are set here for the
    plan; options tied to the piece (a vanity's ledge on the user's right, the accessories' local places) are the
    library's (2026-12-02 calls). The wc1 screen is fitted to the tiles: its brass profile reaches 0,016 past the glass,
    so the glass is 0,773 (not 0,79) for the profile to sit on the tile face, and it stands on the tray (z 0,895)."""
    t = lambda nome, larg, frente, tras, raio, mat, k: (            # a towel on rail bar k (from the bottom)
        "W.toalha_varao", {"nome": nome, "largura": larg, "frente": frente, "tras": tras, "raio": raio, "mat": mat,
                           "semente": k + int(raio * 100)}, (0.0, -0.06, W.barra_z(0.90, 0.80, 7, k)), 0)
    return [
        # wc1 — level shower across the far end behind a fixed glass, the WC on its pre-wall, vanity + mirror north
        ("W.base_duche", {}, (3.60, 0.45), 0.0, 0, []),                       # linear drain along the back wall
        ("W.resguardo_vidro", {"largura": 0.773, "altura": 2.00, "base": 0.02, "parede": "esq", "barra": -0.884},
         (3.9365, 0.895), 0.0, 180, []),                # fixed at the x 4,339 end (local -x after the turn); bar to z 0
        ("W.chuveiro_conjunto", {"lado_mao": -1}, (3.85, 0.011), 0.0, 0, []),  # hand shower away from the glass
        ("W.sanita_suspensa", {"prof": 0.52, "placa": 0}, (4.17, 1.375), 0.0, -90, []),   # the plate: our pre-wall
        ("W.lavatorio_suspenso", {"largura": 0.70, "topo": 0.88, "cuba": (0.40, 0.30), "cuba_x": -0.11},
         (3.25, 2.197), 0.0, 180, [("W.tabuleiro_travertino", {}, (0.22, -0.30, 0.88), 90),   # the right-hand ledge
                                   ("W.doseador", {}, (0.22, -0.36, 0.895), 0),
                                   ("D.vela_copo", {}, (0.22, -0.25, 0.895), 0),
                                   ("D._importar", {"ativo": "potted_plant_04", "nome": "CQ_suculenta_wc1"},
                                    (0.24, -0.10, 0.88), 0)]),
        ("W.espelho_retroiluminado", {"largura": 0.60, "altura": 0.80, "base": 1.00}, (3.25, 2.197), 0.0, 180, []),
        ("W.toalheiro_eletrico", {"largura": 0.45, "altura": 0.80, "base": 0.90}, (4.347, 1.925), 0.0, -90,
         [t("CQ_toalha_banho1", 0.38, 0.42, 0.30, 0.026, "toalha_areia", 6),
          t("CQ_toalha_banho2", 0.38, 0.36, 0.26, 0.043, "toalha_areia", 6),
          t("CQ_toalha_rosto", 0.34, 0.20, 0.15, 0.026, "toalha_areia", 1)]),
        # wc2 — the built-in bath across the far end (our tiled front), a glass screen at the shower end, the WC back
        # to back with wc1's, the compact vanity and its rounded mirror, the towel rail beside the door
        # the tub's rim 1,56 x 0,71 wall to wall (0,53-0,55) over our tiled front; waste at the I3 (shower) end
        ("W.banheira_encastrada", {"largura": 1.55, "lado_ralo": -1, "frente": False}, (5.225, 0.35), 0.0, 0, []),
        ("W.tabuleiro_teca", {"comprimento": 0.66}, (5.40, 0.35), 0.55, 90,
         [("W.esponja_natural", {}, (0.10, 0.03, 0.012), 0), ("W.frasco_ambar", {}, (-0.12, -0.02, 0.012), 0)]),
        ("W.resguardo_vidro", {"largura": 0.70, "altura": 1.45, "base": 0.55, "parede": "dir", "barra": -0.60},
         (4.827, 0.61), 0.0, 180, []),
        ("W.chuveiro_conjunto", {"lado_mao": 1}, (4.461, 0.35), 0.0, 90, []),   # hand shower away from the glass
        ("W.torneira_parede", {"nome": "CQ_bica_banheira", "bica": 0.20}, (4.461, 0.24), 0.75, 90, []),
        ("W.sanita_suspensa", {"prof": 0.52, "placa": 0}, (4.63, 1.125), 0.0, 90, []),
        ("W.lavatorio_suspenso", {"largura": 0.58, "topo": 0.85, "cuba": (0.36, 0.28), "cuba_x": 0.0},
         (4.453, 1.91), 0.0, 90, [("W.doseador", {}, (-0.235, -0.10, 0.85), 0),
                                  ("W.copo_ceramica", {}, (0.235, -0.10, 0.85), 0)]),
        ("W.espelho_retroiluminado", {"largura": 0.52, "altura": 0.80, "raio": 0.08, "base": 1.00},
         (4.453, 1.91), 0.0, 90, []),
        ("W.toalheiro_eletrico", {"largura": 0.30, "altura": 0.80, "base": 0.90}, (5.77, 2.197), 0.0, 180,
         [t("CQ_toalha_branca1", 0.26, 0.42, 0.30, 0.026, "toalha_branca", 6),
          t("CQ_toalha_branca2", 0.26, 0.36, 0.26, 0.043, "toalha_branca", 6),
          t("CQ_toalha_crianca", 0.26, 0.22, 0.16, 0.026, "toalha_ferrugem", 1)]),
    ]


def _topo_braco(raiz, braco=0.22):
    """Height of the sofa's +x arm top (local), measured on its upholstered body (not the cushions)."""
    inv = raiz.matrix_world.inverted()
    filhos = [o for o in raiz.children_recursive if o.type == "MESH"
              and not any(k in o.name.lower() for k in ("almof", "solta", "assento", "costa", "plinto"))]
    pts = [inv @ o.matrix_world @ v.co for o in filhos for v in o.data.vertices]
    if not pts:
        return None, None
    hw = max(q.x for q in pts)
    zona = [q for q in pts if q.x > hw - braco]
    return hw - braco / 2, max(q.z for q in zona)


# the library's check scenes for these rooms are this model's frame moved (render_peca cena_cq_q2/q3/hall/corredor:
# X = x − ox, Y = oz − z, no mirror): room -> (ox, oz)
DIVISOES_T3 = {"q2": (1.85, 4.95), "q3": (5.275, 4.95), "hall": (7.50, 1.775), "corr": (4.85, 2.75)}


def _lapis(raiz, n, mats, semente=3):
    """A few pencils standing in a cup (children of `raiz`) — the library scene helper render_peca._lapis."""
    from biblioteca import geometria as G
    rnd = random.Random(semente)
    for k in range(n):
        a = rnd.uniform(0, 6.28)
        p0 = Vector((0.012 * math.cos(a), 0.012 * math.sin(a), 0.01))
        p1 = p0 + Vector((0.03 * math.cos(a), 0.03 * math.sin(a), 0.16 + rnd.uniform(-0.02, 0.02)))
        t = G.tubo(f"{raiz.name}_lapis{k}", [p0, p1], 0.0035, res=2)
        M.aplicar(t, mats[rnd.choice(("mostarda", "capa_salva", "capa_terracota", "capa_azul"))])
        t.parent = raiz


def divisoes_t3():
    """T3 bedrooms 2 and 3, hall and corridor (library 2cde0ac, divisoes_cq): the library's calls placed exactly as its
    check scenes place them (DIVISOES_T3), so every piece stands where the library checked it. The wardrobes and doors
    are this model's (`roupeiro()`, `vaos()`); the library's are context blocks in its scenes only."""
    from biblioteca import pecas_cq as P, decoracao_cq as D, casa_banho_cq as W, divisoes_cq as V
    md = V.mats_div()

    def por(o, sala, X, Y, Z=0.0, rz=None):
        ox, oz = DIVISOES_T3[sala]
        o.location = (X + ox, Y - oz, Z)
        if rz is not None:
            o.rotation_euler.z = math.radians(rz)
        return o

    # bedroom 2 (study / guest): bookcase on the west wall, desk under the window, sofa-bed on the east wall
    por(V.estante_aberta(mats=md), "q2", -1.66, -0.35, 0, 90)
    por(V.secretaria(mats=md), "q2", -0.025, -1.325, 0, 180)
    por(V.candeeiro_secretaria(mats=md), "q2", 0.78, -1.47, 0.75, 180)          # its arm reaches over the desk
    por(V.cadeira_trabalho(mats=md), "q2", -0.15, -0.71, 0, 8)                   # facing the desk
    por(D.livro("CQ_caderno_q2", 0.21, 0.15, 0.012, "tela_creme", md), "q2", -0.45, -1.30, 0.75, 8)
    for nome, X, a in (("CQ_livro_aberto_q2", 0.05, -5), ("CQ_livro_aberto_q2b", 0.22, 5)):
        lv = por(D.livro(nome, 0.17, 0.23, 0.01, "tela_areia", md), "q2", X, -1.25, 0.75)
        lv.rotation_euler.y = math.radians(a)
    cp = por(W.copo_ceramica("CQ_caneca_q2", mats=md), "q2", 0.45, -1.42, 0.75)
    _lapis(cp, 5, md)
    sf = por(P.sofa_baixo(nome="CQ_sofa_cama", largura=1.70, prof=0.95, altura=0.80, assentos=2, soltas=V.SOLTAS_Q2,
                          tecido="veludo_ferrugem", mats=md), "q2", 1.375, -0.10, 0, -90)
    mn = D.manta_dobrada(mats=md)
    mn.parent = sf
    mn.location, mn.rotation_euler.z = (0.74, -0.16, 0.636), math.pi                # on the window-side arm
    por(P.candeeiro_pe(mats=md), "q2", 1.65, -1.15, 0)
    por(V.tapete_padrao(mats=md), "q2", -0.425, -0.05, 0)
    por(V.quadro_moldura("CQ_quadro_q2", 0.90, 0.70, "monotipia", mats=md), "q2", 1.85, -0.10, 1.20, -90)
    por(D.estore_rolo("CQ_estore_q2", largura=1.80, altura_janela=1.35, descido=0.38, mats=md), "q2",
        -0.15, -1.65 + 0.035, 2.25, 180)
    # bedroom 3 (child): single bed on the east wall, desk under the window, cube unit and book ledges on the west wall
    # the bed against the north wall (head at z 3,30, was 3,75 with the bedside table behind it) and the bedside table
    # at its foot, against the east wall (user 2026-12-09: «tem uma mesinha de cabeceira atrás da cama, coloca esta
    # mesinha no fundo da cama e encosta a cama a parede»)
    cm = por(V.cama_solteiro(mats=md), "q3", 1.0, 0.605, 0)    # head +y at z 3,315: the door trim (x 5,80–5,87) behind it
    por(D.edredao("CQ_edredao_q3", colchao=(0.90, 2.00), topo=0.52, cai=0.20, cai_pe=0.20, parede="dir",
                  mat="linho_salva", dobra=0.45, mats=md), "q3", 1.0, 0.605, 0)
    al = P.almofada_solta("CQ_almofada_q3", 0.50, md["linho_mostarda"], semente=7, largura=0.50, altura=0.38)
    al.parent = cm
    al.location, al.rotation_euler = (0.0, 1.0 - 0.12, 0.46 + 0.17), (math.radians(72), 0, 0)
    por(V.peluche_coelho(mats=md), "q3", 0.80, 1.15, 0.46, -60)
    por(P.mesa_cabeceira("CQ_mesa_cabeceira_q3", altura=0.45, madeira="carvalho_claro", mats=md), "q3", 1.275, -0.675, 0,
        -90)                                                                  # x 6,35–6,75, z 5,40–5,85, front −x
    por(D.candeeiro_mesa("CQ_candeeiro_q3", altura=0.35, abajur_d=0.22, abajur_h=0.14, base_r=0.06, potencia=8,
                         ceramica="ceramica_ocre", mats=md), "q3", 1.30, -0.72, 0.45)
    for k, Y in enumerate((0.83, 0.43)):                                         # over the bed's middle (z 4,33)
        por(V.quadro_moldura(f"CQ_aguarela_q3_{k}", 0.30, 0.40, "aguarela", passe=0.04, mats=md), "q3", 1.475, Y, 1.15, -90)
    por(V.secretaria("CQ_secretaria_q3", largura=1.40, prof=0.60, altura=0.72, madeira="carvalho_claro", mats=md),
        "q3", -0.175, -1.35, 0, 180)
    por(V.candeeiro_secretaria("CQ_candeeiro_secretaria_q3", altura=0.38, articulado=True, cor="mostarda", mats=md),
        "q3", -0.78, -1.47, 0.72, 180)
    cp = por(W.copo_ceramica("CQ_copo_lapis_q3", mats=md), "q3", 0.30, -1.45, 0.72)
    _lapis(cp, 7, md, semente=9)
    ox, oz = DIVISOES_T3["q3"]
    bl = V._caixa([], "CQ_bloco_desenho_q3", 0.30, 0.21, 0.006, -0.10 + ox, -1.30 - oz, 0.72, md["papel_desenho"], 0.001)
    bl.rotation_euler.z = math.radians(-6)
    por(V.cadeira_estudo(mats=md), "q3", -0.30, -0.80, 0, -6)                  # facing the desk
    por(V.movel_cubos(mats=md), "q3", -1.275, -0.40, 0, 90)
    por(V.prateleiras_livros(mats=md), "q3", -1.475, -0.40, 1.20, 90)
    por(V.tapete_padrao("CQ_tapete_redondo_q3", padrao="pintas", d=1.30, mats=md), "q3", -0.375, 0.10, 0)
    por(D.estore_rolo("CQ_estore_q3", largura=1.60, altura_janela=1.35, descido=0.38, mats=md), "q3",
        0.025, -1.65 + 0.035, 2.25, 180)
    # hall: wall-hung console and round mirror on the kitchen wall (I8, face z 2,45, x 7,95–8,70), facing whoever comes
    # in — they were on the entrance wall (user 2026-12-09: «o espelho e aquela peça de madeira … muda para a parede da
    # cozinha … que assim fica de frente para quando as pessoas entram em casa»); olive twigs, key bowl, the entrance
    # rug 1,10 × 0,75 inside the door (x 7,15–8,25, z 1,20–1,95, clear of the wardrobe; user: «falta um tapete no hall
    # de entrada do T3»), rice-paper pendant
    por(V.consola_suspensa(mats=md), "hall", 0.825, -0.675, 0, 180)
    por(V.espelho_redondo(mats=md), "hall", 0.825, -0.675, 0, 180)
    por(V.jarra_ramos(mats=md), "hall", 0.64, -0.50, 0.86)
    por(V.taca_pedra(mats=md), "hall", 0.99, -0.48, 0.86)
    por(V.tapete_padrao("CQ_tapete_hall", largura=1.10, prof=0.75, padrao="riscas", mats=md), "hall", 0.20, 0.20, 0)
    por(V.pendente_papel(mats=md), "hall", 0.10, -0.475, 0)
    # corridor: the runner, three plaster ceiling lights, the arched canvas closing the view
    por(V.tapete_padrao("CQ_passadeira", largura=2.85, prof=0.60, padrao="riscas", mats=md), "corr", -0.425, 0, 0)
    for k, X in enumerate((-1.30, -0.30, 0.65)):
        por(V.aplique_gesso(f"CQ_aplique_{k}", mats=md), "corr", X, 0, 0)
    # the end wall's face is x 6,75 here (I7 axis 6,80, 0,10 thick); the library's scene has it at 6,80
    por(V.quadro_moldura("CQ_quadro_arco", 0.50, 0.90, "arco", moldura="nogueira_macica", caixa=True, mats=md),
        "corr", 1.90, -0.10, 1.00, -90)
    print("divisões q2, q3, hall, corredor: peças da biblioteca colocadas", flush=True)


def pecas():
    """Place the piece library's pieces at their layout boxes (origin floor-centre, front -y in the library), the
    decoration resting on pieces (POUSADOS) and the throw on the sofa's window-side arm."""
    from biblioteca import pecas_cq, decoracao_cq, casa_banho_cq
    mats = pecas_cq.mats_cq()
    mods = {"": (pecas_cq, mats), "D": (decoracao_cq, decoracao_cq.mats_deco()), "W": (casa_banho_cq, casa_banho_cq.mats_wc())}
    raizes = {}
    for p in MOB:
        reg = registo(p)
        if not reg:
            continue
        fn, kw, op = reg if len(reg) == 3 else (*reg, {})
        f = p.get("frente") or "z-"
        dx, dz, A = p["x"][1] - p["x"][0], p["z"][1] - p["z"][0], p["y"][1] - p["y"][0]
        L, P = (dz, dx) if f in ("x-", "x+") else (dx, dz)
        raiz = _criar(fn, kw(L, P, A, pecas_cq), mods)
        cx, cz = (p["x"][0] + p["x"][1]) / 2, (p["z"][0] + p["z"][1]) / 2
        if op.get("na_parede"):                # origin on the wall face behind the piece (the side opposite its front)
            if f == "x+": cx = p["x"][0]
            elif f == "x-": cx = p["x"][1]
            elif f == "z+": cz = p["z"][0]
            else: cz = p["z"][1]
        if op.get("origem"):
            cx, cz = op["origem"]
        raiz.location = (cx, -cz, 0.0 if op.get("chao") else p["y"][0])
        raizes[p["id"]] = raiz
        if op.get("ao_longo"):          # a long piece (local x) laid along the box's longer side
            raiz.rotation_euler = (0, 0, math.pi / 2 if dz > dx else 0.0)
        else:
            rz = ROT[f] + (math.pi if op.get("inverte") else 0.0)
            if op.get("acaso"):         # a degree or two of turn, fixed per piece (a laid table is never perfect)
                rz += math.radians(op["acaso"]) * ((sum(map(ord, p["id"])) % 7) / 3.0 - 1.0)
            raiz.rotation_euler = (0, 0, rz)
        print("peça da biblioteca:", p["id"], fn, f"{L:.2f} x {P:.2f} x {A:.2f}", flush=True)
    caixa_de = {p["id"]: p for p in MOB}
    for fn, args, base, (dx, dz), rot, *extra in POUSADOS.get(VAR, []):
        b = caixa_de.get(base)
        if not b:
            continue
        o = _criar(fn, args, mods)
        o.location = ((b["x"][0] + b["x"][1]) / 2 + dx, -((b["z"][0] + b["z"][1]) / 2 + dz),
                      b["y"][1] + (extra[0] if extra else 0.0))
        o.rotation_euler = (0, 0, math.radians(rot))
        print("decoração:", fn, "em", base, flush=True)
    if VAR == "t3_proposta":                   # the bathrooms
        for fn, args, (x, z), y, rot, filhos in _wc_pecas(casa_banho_cq):
            o = _criar(fn, args, mods)
            o.location = (x, -z, y)
            o.rotation_euler = (0, 0, math.radians(rot))
            for fn2, args2, loc, rot2 in filhos:
                c = _criar(fn2, args2, mods)
                c.parent = o
                c.location = loc
                c.rotation_euler = (0, 0, math.radians(rot2))
            print("casa de banho:", fn, (x, z), flush=True)
        divisoes_t3()
    for base, lista in SEGUEM.items():
        b = raizes.get(base)
        if b is None:
            continue
        for fn, args in lista:
            args = dict(args)
            if "cabeceira_y" in args and args["cabeceira_y"] is None:   # the headboard's front face in the bed's frame
                cab, cama = caixa_de.get("p_q1_cabeceira"), caixa_de.get(base)
                if cab and cama:
                    args["cabeceira_y"] = round((cama["z"][0] + cama["z"][1]) / 2 - cab["z"][1], 3)
            o = _criar(fn, args, mods)
            o.parent = b
            o.location = (0, 0, 0)
            print("decoração:", fn, "segue", base, flush=True)
    for fn, args, (x, z), y, rot in AVULSOS.get(VAR, []):
        o = _criar(fn, args, mods)
        o.location = (x, -z, y)
        o.rotation_euler = (0, 0, math.radians(rot))
        print("decoração:", fn, "avulsa", flush=True)
    sofa = raizes.get("p_s_sofa")
    if sofa is not None:                       # the sand throw over the window-side arm (local +x after the sofa's turn)
        bpy.context.view_layer.update()
        x, topo = _topo_braco(sofa)
        if topo is not None:
            # it follows the arm's section (flat top, corner radius, both faces; the inner end on the seat): origin on
            # the arm-top centre, on the smoothed upholstery (the measured body less 4 mm: 0,636 on the T3 sofa),
            # 0,16 forward of the sofa's middle as in the library's scene
            manta = decoracao_cq.manta_dobrada(mats=mods["D"][1])
            manta.parent = sofa
            manta.location = (x, -0.16, round(topo - 0.004, 3))
            manta.rotation_euler = (0, 0, math.pi)     # its seat side (+x) towards the sofa's seat (-x)
            print("decoração: manta no braço a", round(topo - 0.004, 3), "x", round(x, 3), flush=True)


# ------------------------------------------------------------------ outside: ground and the surveyed trees
def exterior():
    sa = next(a for a in SIT["apartamentos"] if a["id"] == AP)
    K = PL.get("K", 1.0)
    piso_u = 0.4 + sa["piso"] * 2.9                    # this floor in the site's levels
    lado_e = sa["E"][1] >= 18.0                         # east or west facade
    def local(E, N):
        x = (N - sa["N"][0]) / K - 0.25
        z = (E - sa["E"][0]) / K - 0.25 if lado_e else (sa["E"][1] - E) / K - 0.25
        return x, z
    u_chao = (SIT["terreno"]["cota_nascente"] if lado_e else 0.0) - piso_u
    relva = M.textura("AR_relva", "leafy_grass", 2.0, normal=0.6) if os.path.isdir(os.path.join(M.ATIVOS, "leafy_grass")) else M.simples("AR_relva", "#7d8c5a")
    poligono("chao_exterior", [(-60, 6.9), (80, 6.9), (80, 90), (-60, 90)], u_chao, relva, COL["exterior"])
    arvores = []
    for t in SIT["arvores"]:
        x, z = local(t["E"], t["N"])
        h = t.get("altura", 10)
        z = max(z, 6.85 + 0.28 * h + 0.4)            # a crown never reaches into the building (the satellite shows
        if z < 45 and -20 < x < 35:                    # crowns overhanging the facade: push the trunk out)
            arvores.append((x, z, h))
    modelos = [m for m in ("island_tree_02", "island_tree_01") if os.path.isdir(os.path.join(M.ATIVOS, m))]
    if not modelos:
        return
    bases = []
    for m in modelos:
        pasta = os.path.join(M.ATIVOS, m)
        gl = next(os.path.join(pasta, f) for f in os.listdir(pasta) if f.endswith(".gltf"))
        antes = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=gl)
        novos = [o for o in bpy.data.objects if o not in antes]
        bpy.context.view_layer.update()
        for o in novos:                                   # unparent, keeping the world transform
            mw = o.matrix_world.copy()
            o.parent = None
            o.matrix_world = mw
        alt = max((o.matrix_world @ Vector(c)).z for o in novos if o.type == "MESH" for c in o.bound_box)
        for o in novos:
            for c in o.users_collection:
                c.objects.unlink(o)
            COL["exterior"].objects.link(o)
            o.hide_render = o.hide_viewport = True
        bases.append(([o for o in novos if o.type == "MESH"], alt))
    face_y = -(6.85 + 0.3)                              # the facade's outer face (+0,30 m) in Blender Y
    for i, (x, z, h) in enumerate(arvores):
        obs, alt = bases[i % len(bases)]
        s = h / alt
        copias = []
        for o in obs:
            c = o.copy()
            COL["exterior"].objects.link(c)
            c.hide_render = c.hide_viewport = False
            c.matrix_world = o.matrix_world.copy()
            c.scale = c.scale * s
            c.location = Vector((x, -z, u_chao)) + (o.matrix_world.translation * s)
            c.rotation_euler.z += i * 1.7
            copias.append(c)
        bpy.context.view_layer.update()                # measured, not estimated: push the whole tree off the facade
        ymax = max((c.matrix_world @ Vector(v)).y for c in copias for v in c.bound_box)
        if ymax > face_y:
            for c in copias:
                c.location.y -= ymax - face_y
    print("árvores na vista:", len(arvores), flush=True)


# ------------------------------------------------------------------ light, cameras, renders
def luz():
    w = bpy.data.worlds.new("ceu")
    w.use_nodes = True
    nt = w.node_tree
    hdr = os.path.join(M.ATIVOS, "kloofendal_38d_partly_cloudy_puresky", "kloofendal_38d_partly_cloudy_puresky_2k.hdr")
    if os.path.exists(hdr):
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(hdr)
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0, 0, math.radians(float(opc("--ceu_rot", "120"))))
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
        nt.links.new(env.outputs["Color"], nt.nodes["Background"].inputs["Color"])
    nt.nodes["Background"].inputs["Strength"].default_value = float(opc("--ceu", "1.0"))
    CENA.world = w
    CENA.render.engine = "CYCLES"
    CENA.cycles.device = "CPU"
    pref = bpy.context.preferences.addons["cycles"].preferences
    for tipo in ("OPTIX", "CUDA"):
        try:
            pref.compute_device_type = tipo
            pref.get_devices()
            gpus = [d for d in pref.devices if d.type == tipo]
            if gpus:
                for d in pref.devices:
                    d.use = d.type == tipo
                CENA.cycles.device = "GPU"
                print("Cycles:", tipo, [d.name for d in gpus], flush=True)
                break
        except Exception:  # noqa: BLE001
            continue
    CENA.cycles.samples = int(opc("--amostras", "128"))
    CENA.cycles.use_denoising = True
    CENA.view_settings.view_transform = "AgX"
    CENA.view_settings.exposure = float(opc("--exposicao", "3.2"))
    CENA.render.resolution_x, CENA.render.resolution_y = (960, 600) if "--meia" in ARGV else (1920, 1200)
    CENA.render.image_settings.file_format = "PNG"


def portais():
    """Cycles light portals in the exterior windows (cleaner interior light from the sky)."""
    for w in PAREDES:
        if not w["id"].startswith("E"):
            continue
        eixo, (x0, z0, x1, z1) = ret_parede(w)
        for o in w.get("o", []):
            if o["k"] != "win" or eixo != "x":
                continue
            a, b = o["r"]
            s, h = o.get("sill", 0.9), o.get("head", 2.2)
            ld = bpy.data.lights.new(f"portal_{w['id']}_{a}", "AREA")
            ld.shape = "RECTANGLE"
            ld.size, ld.size_y = b - a, h - s
            ld.cycles.is_portal = True
            ob = bpy.data.objects.new(ld.name, ld)
            CENA.collection.objects.link(ob)
            ob.location = ((a + b) / 2, -(z0 - 0.01), (s + h) / 2)
            ob.rotation_euler = (math.radians(90), 0, 0)     # emits along +Y in Blender = -z in the plan: into the room


def luz_auxiliar(ids=None):
    """--luz_auxiliar: a 2700 K ceiling panel in each room without a window (the bathrooms); --luz_teste q2,q3,hall:
    the same in the rooms named (rooms whose light fittings the library has not made yet). ONLY to check finishes in a
    preview before the library's fittings arrive; never in the delivered renders."""
    for d in PL["divisoes"]:
        if not (d["id"] in ids if ids else d["id"].startswith(MOLHADAS_PAREDE)):
            continue
        xs, zs = [p[0] for p in d["contorno"]], [p[1] for p in d["contorno"]]
        ld = bpy.data.lights.new("aux_" + d["id"], "AREA")
        ld.shape, ld.size, ld.size_y = "RECTANGLE", 0.6, 0.6
        area = (max(xs) - min(xs)) * (max(zs) - min(zs))
        ld.energy, ld.color = 4.0 * max(1.0, area / 3.5), (1.0, 0.78, 0.55)
        ob = bpy.data.objects.new(ld.name, ld)
        CENA.collection.objects.link(ob)
        ob.location = ((min(xs) + max(xs)) / 2, -(min(zs) + max(zs)) / 2, H - 0.02)     # points down by default


FOCOS = {    # recessed 2700 K IP65 downlights (user's choice pending; the library session and this one suggest them,
             # 2026-12-02): plan (x, z) — over the shower or bath, and in the middle of the dry side
    "t3_proposta": [(3.60, 0.45), (3.60, 1.65), (5.225, 0.40), (5.225, 1.60)],
}


def focos():
    """The recessed downlights in the ceiling: a flush white trim Ø 0,085 with a warm lens, and a 2700 K spot (80 W, a
    115° beam: the library's bathroom check renders, at their exposure)."""
    aros, lentes = [], []
    for k, (x, z) in enumerate(FOCOS.get(VAR, [])):
        bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.0425, depth=0.004, location=(x, -z, H - 0.002))
        aro = bpy.context.active_object
        aro.name = f"foco{k}_aro"
        aro.data.materials.append(MAT["lacado"])
        for c in aro.users_collection:
            c.objects.unlink(aro)
        COL["casca"].objects.link(aro)
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.03, depth=0.002, location=(x, -z, H - 0.0045))
        le = bpy.context.active_object
        le.name = f"foco{k}_lente"
        le.data.materials.append(MAT["led"])
        for c in le.users_collection:
            c.objects.unlink(le)
        COL["casca"].objects.link(le)
        ld = bpy.data.lights.new(f"foco{k}", "SPOT")
        ld.energy, ld.color = 80.0, (1.0, 0.70, 0.42)
        ld.spot_size, ld.spot_blend, ld.shadow_soft_size = math.radians(115), 0.85, 0.03
        ob = bpy.data.objects.new(ld.name, ld)
        CENA.collection.objects.link(ob)
        ob.location = (x, -z, H - 0.012)                      # points down by default


def camara(nome, c):
    (px, pz, py), (tx, tz, ty), lente = c[:3]
    cd = bpy.data.cameras.new(nome)
    cd.lens = lente
    cd.clip_start = 0.05
    ob = bpy.data.objects.new("cam_" + nome, cd)
    CENA.collection.objects.link(ob)
    ob.location = (px, -pz, py)
    d = Vector((tx, -tz, ty)) - ob.location
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return ob


casca()
revestimentos()
vaos()
carpintarias()
exterior()
if "--pecas" in ARGV:
    pecas()
luz()
portais()
focos()
if "--luz_auxiliar" in ARGV:
    luz_auxiliar()
if "--luz_teste" in ARGV:
    luz_auxiliar(opc("--luz_teste").split(","))
cams = {k: camara(k, v) for k, v in CAMARAS.get(AP, {}).items()}
if "--guardar" in ARGV:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(SAIDA, "cena.blend"))
pedidas = opc("--previa")
EXPO = CENA.view_settings.exposure
if pedidas:
    for k in (cams if pedidas == "todas" else pedidas.split(",")):
        CENA.camera = cams[k]
        c = CAMARAS[AP][k]                     # a view may carry its own exposure (a room lit only by its lamps)
        CENA.view_settings.exposure = c[3] if len(c) > 3 and "--exposicao" not in ARGV else EXPO
        CENA.render.filepath = os.path.join(SAIDA, f"previa_{k}.png")
        bpy.ops.render.render(write_still=True)
        print("prévia", k, flush=True)

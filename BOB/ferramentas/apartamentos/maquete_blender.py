"""The apartment's cut-open model ("maquete") rendered in Cycles from N angles around it, for the navigation page (user
2026-12-10: the live web 3D was far below the review renders — «não está perto de estar com qualidade para podermos
enviar a um cliente final» — so the page shows these images; turning steps through them, tapping a room opens its 360°
photo). Run by maquete.py, which writes the JSON this script reads:

    blender -b [<cena.blend>] --factory-startup --python ferramentas/apartamentos/maquete_blender.py -- <config.json>

The apartment comes either from the scene open on the command line (T3: apartamento_real.py's whole apartment) or from
the room scenes of the piece library put together (T2/T1: each room scene appended and moved by its origin in the plan,
the stand-ins of the next rooms — 'contexto*' — and everything outside the plan left out; the room scenes' walls are
planes facing in, so they get their thickness here: half the gap to the next room, or 0,25 m on the facade). Ceilings
off, a slab under the apartment, a shadow catcher, transparent film (the page lays the frames on its own background).
Axes: plan x -> X, plan z -> -Y. Writes <saida>/<var>_fNN.png and <saida>/<var>_maquete.json (per frame: the camera and
where each room's 360° point and label fall in the image, and whether they are hidden; per room: the other rooms' points
seen from its 360° eye, for the markers over the photo).
"""
import json
import math
import os
import re
import sys
import time

import bmesh
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from mathutils.bvhtree import BVHTree

C = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))
sc = bpy.context.scene
H = C["H"]
log = lambda *a: print("MAQUETE", *a, flush=True)


def plano(x, z, y=0.0):
    return Vector((x, -z, y))


# ---- the footprint: rooms + balcony, in the Blender frame ----
POLIS = [[(x, -z) for x, z in d["contorno"]] for d in C["divisoes"]]
for b in C.get("varanda", []):
    x0, z0, x1, z1 = b[:4]
    POLIS.append([(x0, -z0), (x1, -z0), (x1, -z1), (x0, -z1)])
xs = [p[0] for P in POLIS for p in P]
ys = [p[1] for P in POLIS for p in P]
LO, HI = Vector((min(xs), min(ys), 0)), Vector((max(xs), max(ys), H))
EXT = max(HI.x - LO.x, HI.y - LO.y)


def dentro(px, py, tol):
    for P in POLIS:
        n, ins = len(P), False
        for i in range(n):
            (x0, y0), (x1, y1) = P[i], P[(i + 1) % n]
            if (y0 > py) != (y1 > py) and px < x0 + (py - y0) * (x1 - x0) / (y1 - y0):
                ins = not ins
        if ins:
            return True
        for i in range(n):                       # within tol of an edge (the walls stand outside the rooms' outlines)
            (x0, y0), (x1, y1) = P[i], P[(i + 1) % n]
            dx, dy = x1 - x0, y1 - y0
            L2 = dx * dx + dy * dy or 1e-9
            t = max(0.0, min(1.0, ((px - x0) * dx + (py - y0) * dy) / L2))
            if math.hypot(px - x0 - t * dx, py - y0 - t * dy) <= tol:
                return True
    return False


def caixa_mundo(objs):
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for o in objs:
        if o.type in ("MESH", "CURVE"):
            for c in o.bound_box:
                w = o.matrix_world @ Vector(c)
                lo, hi = Vector(map(min, lo, w)), Vector(map(max, hi, w))
        else:
            w = o.matrix_world.translation
            lo, hi = Vector(map(min, lo, w)), Vector(map(max, hi, w))
    return lo, hi


def descendentes(o):
    r = [o]
    for c in o.children:
        r += descendentes(c)
    return r


FORA = ("contexto",) if C.get("montar") else ("contexto", "teto")   # cameras go by type ("cam…" matched the beds' "cama…")
# The room scenes (ferramentas/biblioteca/cenas_mq.py) give «contexto_» to two different things: the stand-ins of the next
# rooms (contexto_anexo_*: a box and a light, outside the room's floor) AND the room's own built-ins (the kitchen, the
# window frames, the door leaves and handles). Removing every contexto_ object lost T1/T2's kitchens, doors and frames
# (user 2026-12-11). juntar_salas keeps the built-ins (renamed embutido_*) and drops only what lies outside the room.
EMBUTIDO = "embutido_"
PLANTA = re.compile(r"planta|oliveira|ficus|monstera|palmeira|arvore|strelitzia", re.I)   # decor plants (juntar_salas)
# the openings' faces the plan's wall boxes draw themselves: the scene's planes there would coincide with them
FACES_DO_VAO = ("ombreira", "soleira", "teto_vao")


def limpar():
    """Cameras, ceilings, the next rooms' stand-ins and what stands outside the plan go; lights stop showing."""
    sc.view_layers[0].update()
    for o in list(sc.objects):
        if o.name not in sc.objects:
            continue
        if o.type == "CAMERA" or (o.name.startswith(FORA) and not o.name.startswith(EMBUTIDO)):
            bpy.data.objects.remove(o, do_unlink=True)
    for col in C.get("excluir_col", []):
        c = bpy.data.collections.get(col)
        if c:
            for o in list(c.all_objects):
                bpy.data.objects.remove(o, do_unlink=True)
    sc.view_layers[0].update()
    fora = 0
    for o in [o for o in sc.objects if o.parent is None]:
        if o.type == "LIGHT" and o.data.type == "SUN":
            continue
        objs = descendentes(o)
        lo, hi = caixa_mundo(objs)
        c = (lo + hi) / 2
        grande = max(hi.x - lo.x, hi.y - lo.y) > EXT * 1.6
        if grande or c.z < -0.35 or c.z > H + 0.6 or not dentro(c.x, c.y, 0.45):
            for x in objs:
                bpy.data.objects.remove(x, do_unlink=True)
            fora += 1
    sois = [o for o in sc.objects if o.type == "LIGHT" and o.data.type == "SUN"]
    for o in sois[1:]:
        bpy.data.objects.remove(o, do_unlink=True)
    for o in sc.objects:
        if o.type == "LIGHT" and not C.get("montar"):
            o.visible_camera = False
            if o.data.type == "SUN":              # a soft sun: the model's shadow on the ground reads as a shade
                o.data.angle = math.radians(C.get("sol_angulo", 9))
    log("fora da planta:", fora, "grupos; objetos:", len(sc.objects))


def tetos_fora():
    """Fittings flush with the ceiling (plafonds, ceiling cups): with the ceiling gone they would float as white discs
    over the rooms (user's T3 corridor, 2026-12-11). A fitting whose whole hierarchy is within 15 cm of the ceiling is
    hidden from the camera and casts no shadow; its lamp still lights the room. Pendants reach lower: they stay."""
    H, n = C.get("H", 2.5), 0
    raizes = [o for o in sc.objects if o.parent is None and not o.name.startswith(("parede", "maquete_", "teto"))]
    for r in raizes:
        geo = [o for o in descendentes(r) if o.type in ("MESH", "CURVE") and not o.hide_render]
        if not geo:
            continue
        lo, hi = caixa_mundo(geo)
        if lo.z >= H - C.get("teto_folga", 0.15) and lo.z < H + 0.3 and max(hi.x - lo.x, hi.y - lo.y) < 1.0:
            for o in geo:
                o.visible_camera = False
                o.visible_shadow = False
            n += 1
            log("teto", r.name, f"{lo.z:.2f}-{hi.z:.2f}")
    log("peças de teto escondidas da câmara:", n)


def juntar_salas():
    """T2/T1: the room scenes appended, each moved from its own frame to the plan frame."""
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    mundo = None
    for k, s in enumerate(C["cenas"]):
        cx, cz = s["origem"]
        with bpy.data.libraries.load(s["blend"], link=False) as (src, dst):
            dst.objects = [n for n in src.objects]
            if k == 0:
                dst.worlds = list(src.worlds)
                dst.scenes = list(src.scenes)[:1]
        novos = [o for o in dst.objects if o is not None]
        pisos = [o for o in novos if o.type == "MESH" and o.name.split(".")[0] == "piso"]
        if pisos:                                # the room's own floor (its frame): what lies outside is a neighbour's
            lo_p, hi_p = caixa_mundo(pisos[:1])
        tirados, guardados = [], 0
        for o in novos:                          # the built-ins: a contexto_ hierarchy whose centre is on the room's floor
            if (o.parent is None and o.name.startswith("contexto_") and not o.name.startswith(("contexto_anexo", "contexto_luz"))
                    and pisos):                  # contexto_luz_*: the next room's stand-in lamp, never a built-in (the hall's
                # contexto_luz_sala stood in the real living room and lit it twice, 2026-12-11)
                lo, hi = caixa_mundo(descendentes(o))
                w = (lo + hi) / 2
                if lo_p.x - 0.05 <= w.x <= hi_p.x + 0.05 and lo_p.y - 0.05 <= w.y <= hi_p.y + 0.05:
                    for x in descendentes(o):
                        if x.name.startswith("contexto_"):
                            x.name = EMBUTIDO + x.name[len("contexto_"):]
                    guardados += 1
        for o in novos:
            nome = o.name.split(".")[0]
            vao = nome.startswith("parede") and any(f in nome for f in FACES_DO_VAO)
            vizinho = "contexto_anexo" in o.name or "contexto_luz" in o.name   # a neighbour's stand-in under any prefix:
            # embutido_contexto_anexo_parede_e_1_folha, a second door leaf 2 mm behind the real one, was left out of the web
            # 3D but kept in the bake and turned the real leaf black (T1 bedroom door, 2026-12-11)
            if (o.type == "CAMERA" or (o.name.startswith(FORA) and not o.name.startswith(EMBUTIDO)) or vao or vizinho
                    or (k and o.type == "LIGHT" and o.data.type == "SUN")):
                if o.type != "CAMERA":
                    tirados.append(nome)
                bpy.data.objects.remove(o, do_unlink=True)
                continue
            sc.collection.objects.link(o)
        log("  embutidos guardados:", guardados, "· tirados:", len(tirados), sorted(set(t.rsplit("_", 1)[0] for t in tirados))[:14])
        vivos = []
        for o in novos:
            try:
                o.name
                vivos.append(o)
            except ReferenceError:
                pass
        paredes = [o for o in vivos if o.type == "MESH" and o.name.startswith("parede") and "chao_vao" not in o.name
                   and "exterior" not in o.name]   # the facade plane outside (parede_s_0_exterior) spans 14 m
        if paredes:                              # a plant's leaves never cross the room's walls: in the room's own photos
            sc.view_layers[0].update()           # (just appended: the children's world matrices are not computed yet)
            lo_s, hi_s = caixa_mundo(paredes)    # the wall hid them, in the whole apartment they stood in the next room
            for o in vivos:                      # (T2 bedroom plant, 37 cm through, 2026-12-11)
                if o.parent is not None or not PLANTA.search(o.name):
                    continue
                lo, hi = caixa_mundo(descendentes(o))
                dx = min(0.0, hi_s.x - 0.02 - hi.x) + max(0.0, lo_s.x + 0.02 - lo.x)
                dy = min(0.0, hi_s.y - 0.02 - hi.y) + max(0.0, lo_s.y + 0.02 - lo.y)
                if abs(dx) > 0.005 or abs(dy) > 0.005:
                    o.location += Vector((dx, dy, 0.0))
                    log(f"  {o.name} afastado da parede {dx:+.2f} {dy:+.2f} m")
        for o in novos:
            try:
                if o.parent is None:
                    o.location += Vector((cx, -cz, 0.0))
                    nome = o.name.split(".")[0]
                    if o.type == "MESH" and nome in ("piso", "teto"):   # the rooms' floors and ceilings overlap in the
                        o.location.z += (0.0007 if nome == "teto" else -0.0007) * k   # doorways: never coplanar
            except ReferenceError:
                pass
        if k == 0 and dst.worlds:
            mundo = next((w for w in dst.worlds if w and w.use_nodes), dst.worlds[0])
        if k == 0 and getattr(dst, "scenes", None) and dst.scenes[0]:
            s0 = dst.scenes[0]                   # the rooms' camera look (AgX look, exposure): the web 3D follows it
            for a in ("view_transform", "look", "exposure", "gamma"):
                try:
                    setattr(sc.view_settings, a, getattr(s0.view_settings, a))
                except (TypeError, AttributeError):
                    pass
            log("vista da sala:", s0.view_settings.look, s0.view_settings.exposure)
            bpy.data.scenes.remove(s0, do_unlink=True)
        log("sala", os.path.basename(s["blend"]), "origem", cx, cz)
    if mundo:
        sc.world = mundo


def paredes_do_plano():
    """The shell from the plan's wall boxes (C['paredes']: x0, z0, x1, z1, y0, y1, openings already cut), so the outer
    corners close (thickening each room's plane on its own left them open: «cantos comidos», user 2026-12-11). Each box is
    3 mm thinner on both faces than the plan, so the room scenes' finished planes stay in front (no coinciding faces);
    its ends stay whole: the openings' jambs, sills and heads are the boxes' faces (the scenes' own were left out).
    A long face stands back behind its room's own wall plane wherever the plan and the room scene disagree: 5 cm in front of
    the T1 hall wall it buried the round mirror (2026-12-11); anything hung on a wall would vanish the same way."""
    sc.view_layers[0].update()
    dg = bpy.context.evaluated_depsgraph_get()
    vs, fs = [], []
    for o in sc.objects:                         # the rooms' finished wall planes (not the doorway floors)
        if o.type != "MESH" or not o.name.startswith("parede") or "chao_vao" in o.name:
            continue
        me = o.evaluated_get(dg).to_mesh()
        k = len(vs)
        vs += [o.matrix_world @ v.co for v in me.vertices]
        fs += [[k + i for i in pl.vertices] for pl in me.polygons]
        o.evaluated_get(dg).to_mesh_clear()
    arvore = BVHTree.FromPolygons(vs, fs) if fs else None
    def recuo(ponto, direcao, maximo):           # how far behind the face the room's wall plane is (None: no wall)
        if arvore is None:
            return None
        loc, _, _, d = arvore.ray_cast(ponto, direcao, 0.25 + maximo)
        return None if loc is None else d - 0.25
    recuados = 0
    branco = material("maquete_parede", (0.80, 0.79, 0.77), 0.9)          # tops and outer faces (the web 3D: lit live)
    dentro_cor = material("parede_plano", (0.80, 0.79, 0.77), 0.9)        # faces toward the rooms and openings (baked)
    bm = bmesh.new()
    finas_x = [b for b in C["paredes"] if b[2] - b[0] <= b[3] - b[1]]
    finas_z = [b for b in C["paredes"] if b[2] - b[0] > b[3] - b[1]]
    # the outer envelope: the side walls' outer faces. A front wall drawn 25 cm against 20 cm sides stuck out 5 cm past the
    # corner, and the two tops overlapping there read as a darker square on every outer corner (T1 maquette, 2026-12-11)
    ex0 = min((b[0] for b in finas_x), default=-1e9); ex1 = max((b[2] for b in finas_x), default=1e9)
    ez0 = min((b[1] for b in finas_z), default=-1e9); ez1 = max((b[3] for b in finas_z), default=1e9)
    for b in C["paredes"]:
        x0, z0, x1, z1, y0, y1 = b
        x0, x1, z0, z1 = max(x0, ex0), min(x1, ex1), max(z0, ez0), min(z1, ez1)
        if x1 - x0 < 0.01 or z1 - z0 < 0.01:
            continue
        em_x = x1 - x0 <= z1 - z0                # thin along x: the long faces are x0 and x1
        if em_x and y1 >= C["H"] - 0.01:
            y1 += 0.001                          # where two walls cross, their tops are never coplanar
        t = (x1 - x0) if em_x else (z1 - z0)
        a0, a1 = (z0, z1) if em_x else (x0, x1)
        n = max(1, int((a1 - a0) / 0.25))
        ao_longo = [a0 + (a1 - a0) * (i + 0.5) / n for i in range(n)]
        alturas = [y0 + (y1 - y0) * f for f in (0.15, 0.5, 0.85)]
        rec = []
        for lado in (-1, 1):                     # -1: the x0 / z0 face, +1: the x1 / z1 face
            face = (x1 if lado > 0 else x0) if em_x else (z1 if lado > 0 else z0)
            fundo = []
            for a in ao_longo:
                for h in alturas:
                    if em_x:
                        r = recuo(Vector((face + lado * 0.25, -a, h)), Vector((-lado, 0, 0)), min(t / 2, 0.08))
                    else:
                        r = recuo(Vector((a, -(face + lado * 0.25), h)), Vector((0, lado, 0)), min(t / 2, 0.08))
                    if r is not None:
                        fundo.append(r)
            d = max([0.003] + [r + 0.004 for r in fundo])
            rec.append(min(d, max(0.003, t / 2 - 0.01)))
        recuados += sum(r > 0.0035 for r in rec)
        if em_x:
            x0, x1 = x0 + rec[0], x1 - rec[1]
        else:
            z0, z1 = z0 + rec[0], z1 - rec[1]
        for v in bmesh.ops.create_cube(bm, size=1.0)["verts"]:
            v.co.x = x0 if v.co.x < 0 else x1
            v.co.y = -z1 if v.co.y < 0 else -z0
            v.co.z = y0 if v.co.z < 0 else y1
    caixas = [b[:4] for b in C["paredes"]]
    def na_planta(x, y):                         # a room or a wall (plan z = -y)
        return dentro(x, y, 0.0) or any(x0 - 1e-3 <= x <= x1 + 1e-3 and z0 - 1e-3 <= -y <= z1 + 1e-3 for x0, z0, x1, z1 in caixas)
    fora = 0
    bm.normal_update()
    for f in bm.faces:                           # a top, or a face that looks out of the apartment: material 0 (white)
        n, c = f.normal, f.calc_center_median()
        exterior = n.z > 0.5 or (abs(n.z) < 0.5 and not na_planta(c.x + n.x * 0.3, c.y + n.y * 0.3))
        f.material_index = 0 if exterior else 1
        fora += exterior
    me = bpy.data.meshes.new("maquete_paredes")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("maquete_paredes", me)
    o.data.materials.append(branco)
    o.data.materials.append(dentro_cor)
    log("  faces de fora / topo:", fora)
    sc.collection.objects.link(o)
    log("paredes do plano:", len(C["paredes"]), "caixas;", recuados, "faces recuadas para tras da parede da sala")


def enterrados():
    """The gate after the shell: every piece whose body sits inside a plan wall box is named in the log (a hidden mirror,
    picture or cabinet). Points: each mesh's bbox centre and its corners pulled 20 % in; inside = behind the nearest face."""
    sc.view_layers[0].update()
    dg = bpy.context.evaluated_depsgraph_get()
    w = bpy.data.objects.get("maquete_paredes")
    if w is None:
        return
    arv = BVHTree.FromObject(w, dg)
    def dentro_da_parede(p):
        loc, nor, _, _ = arv.find_nearest(p)
        return loc is not None and (p - loc).dot(nor) < -0.002
    maus = []
    for o in sc.objects:
        if o.parent is not None or o.name.startswith(("parede", "piso", "teto", "maquete", "chao")):
            continue
        pts = []
        for c in [o] + list(o.children_recursive):
            if c.type != "MESH":
                continue
            bb = [c.matrix_world @ Vector(v) for v in c.bound_box]
            ctr = sum(bb, Vector()) / 8
            pts += [ctr] + [ctr + (v - ctr) * 0.8 for v in bb]
        if pts and sum(map(dentro_da_parede, pts)) / len(pts) > 0.3:
            maus.append(o.name)
    log("ENTERRADOS nas paredes do plano:", len(maus), ", ".join(maus[:20]))


def paredes_com_espessura():
    """The room scenes' walls are planes facing into their room: thickness outwards, half the gap to the next room."""
    sc.view_layers[0].update()
    dg = bpy.context.evaluated_depsgraph_get()
    paredes = [o for o in sc.objects if o.type == "MESH" and o.name.startswith("parede") and len(o.data.polygons)]
    feitas = 0
    branco = material("maquete_parede", (0.80, 0.79, 0.77), 0.9)   # the cut tops and the outer faces: a white model
    for o in paredes:
        me = o.data
        m = o.matrix_world
        n3 = m.to_3x3().inverted().transposed()
        areas = [p.area for p in me.polygons]
        if sum(areas) < 0.3:
            continue
        nz = [abs((n3 @ p.normal).normalized().z) for p in me.polygons]
        if max(nz) > 0.2:                        # not a vertical plane: a frame, a sill, a piece
            continue
        gaps = []
        for p in sorted(me.polygons, key=lambda p: -p.area)[:6]:
            c = m @ p.center
            nn = (n3 @ p.normal).normalized()
            for h in (0.6, 1.4, 2.1):
                orig = Vector((c.x, c.y, h)) - nn * 0.003
                ok, loc, _, _, ob, _ = sc.ray_cast(dg, orig, -nn, distance=0.6)
                if ok and ob is not o:
                    gaps.append((loc - orig).length)
        gaps.sort()
        esp = (gaps[len(gaps) // 2] / 2 + 0.002) if len(gaps) >= 3 else 0.25
        esp = max(0.03, min(esp, 0.25))
        mod = o.modifiers.new("espessura", "SOLIDIFY")
        mod.thickness, mod.offset, mod.use_even_offset, mod.use_rim = esp, -1.0, True, True
        me.materials.append(branco)              # an index past the faces' own: the shell and the rim take the white
        mod.material_offset = mod.material_offset_rim = len(me.materials) - 1
        feitas += 1
    log("paredes com espessura:", feitas, "de", len(paredes))


def material(nome, cor, rug=0.9):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*cor, 1.0)
    b.inputs["Roughness"].default_value = rug
    return m


def base_e_sombra():
    BASE = 0.30
    bm = bmesh.new()
    for P in POLIS:
        vs = [bm.verts.new((x, y, -0.004)) for x, y in P]
        f = bm.faces.new(vs)
        ext = bmesh.ops.extrude_face_region(bm, geom=[f])
        bmesh.ops.translate(bm, vec=(0, 0, -BASE), verts=[v for v in ext["geom"] if isinstance(v, bmesh.types.BMVert)])
    for b in C["paredes"]:                         # the walls' footprints too: the slab runs under them
        x0, z0, x1, z1 = b[:4]
        for v in bmesh.ops.create_cube(bm, size=1.0)["verts"]:
            v.co.x = x0 if v.co.x < 0 else x1
            v.co.y = -z1 if v.co.y < 0 else -z0
            v.co.z = -BASE - 0.004 if v.co.z < 0 else -0.004
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("maquete_laje")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("maquete_laje", me)
    o.data.materials.append(material("maquete_laje", (0.42, 0.39, 0.35), 0.95))
    sc.collection.objects.link(o)
    me = bpy.data.meshes.new("maquete_chao")
    bm = bmesh.new()
    c = (LO + HI) / 2
    r = EXT * 3
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=r)
    bmesh.ops.translate(bm, vec=(c.x, c.y, -BASE - 0.006), verts=bm.verts)
    bm.to_mesh(me)
    bm.free()
    ch = bpy.data.objects.new("maquete_chao", me)
    ch.data.materials.append(material("maquete_chao", (0.8, 0.78, 0.74), 1.0))
    ch.is_shadow_catcher = True
    sc.collection.objects.link(ch)


def sombra_leve(f):
    """The shadow catcher's pixels (black, part transparent) at C['sombra'] of their strength: a light shade under the
    model, not a black cut-out on the page."""
    import numpy as np
    im = bpy.data.images.load(f)
    w, h = im.size
    px = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)
    m = (px[..., 3] < 0.995) & (px[..., :3].max(axis=2) < 0.06)
    px[..., 3][m] *= C.get("sombra", 0.35)
    im.pixels[:] = px.ravel()
    im.filepath_raw = f
    im.file_format = "PNG"
    im.save()
    im.file_format = "WEBP"                      # the page's copy (alpha kept), next to the PNG master
    im.filepath_raw = f[:-4] + ".webp"
    try:
        im.save(quality=C.get("qualidade_webp", 92))
    except TypeError:                            # older Blender: the scene's quality setting
        sc.render.image_settings.quality = C.get("qualidade_webp", 92)
        im.save()
    bpy.data.images.remove(im)


def gpu():
    pr = bpy.context.preferences.addons["cycles"].preferences
    for tipo in ("OPTIX", "CUDA"):
        try:
            pr.compute_device_type = tipo
            pr.get_devices()
            if any(d.type == tipo for d in pr.devices):
                break
        except TypeError:
            continue
    for d in pr.devices:
        d.use = d.type != "CPU"
    sc.cycles.device = "GPU" if any(d.use for d in pr.devices) else "CPU"
    log("GPU", pr.compute_device_type, [d.name for d in pr.devices if d.use])


def main():
    t0 = time.time()
    if C.get("montar"):
        # the whole apartment as ONE scene, like T3's (apartamento_real.py): the room scenes with their built-ins, the
        # plan's walls, the ceilings kept (the 3D's walk view) — the source of the maquette and of the web 3D
        juntar_salas()
        limpar()
        paredes_do_plano()
        enterrados()
        os.makedirs(os.path.dirname(C["montar"]), exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=C["montar"], compress=True)
        log("MONTADO", C["montar"], len(sc.objects), "objetos", f"{time.time() - t0:.0f} s")
        return
    if C.get("cenas"):
        juntar_salas()
    limpar()
    tetos_fora()
    if C.get("cenas"):
        paredes_do_plano()
    base_e_sombra()
    if C.get("guardar"):
        bpy.ops.wm.save_as_mainfile(filepath=C["guardar"], compress=True)
    sc.render.engine = "CYCLES"
    gpu()
    rx, ry = C["res"]
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = rx, ry, 100
    sc.cycles.samples = C["amostras"]
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.02 if C.get("previa") else 0.01
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.sample_clamp_indirect = sc.cycles.sample_clamp_indirect or 6.0
    if C.get("textura"):
        sc.render.use_simplify = True
        sc.cycles.texture_limit_render = str(C["textura"])
    sc.render.film_transparent = True
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    if C.get("exposicao") is not None:
        sc.view_settings.exposure = C["exposicao"]
    if C.get("temperatura") and hasattr(sc.view_settings, "use_white_balance"):
        sc.view_settings.use_white_balance = True
        sc.view_settings.white_balance_temperature = C["temperatura"]
        sc.view_settings.white_balance_tint = 0.0
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.image_settings.compression = 40
    # ---- the camera: the page's apartment pose, then around in equal steps; one distance that frames every step ----
    cd = bpy.data.cameras.new("maquete")
    cd.lens, cd.sensor_width, cd.clip_start, cd.clip_end = C.get("lente", 50), 36, 0.1, 500
    cam = bpy.data.objects.new("maquete", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    centro = Vector(((LO.x + HI.x) / 2, (LO.y + HI.y) / 2, 0.9))
    cantos = [Vector((x, y, z)) for x in (LO.x, HI.x) for y in (LO.y, HI.y) for z in (-0.3, H)]
    elv = math.radians(C.get("elevacao", 52))
    N = C["frames"]
    a0 = math.atan2(-C["lado"] * math.cos(math.radians(35)), -math.sin(math.radians(35)))

    def pose(k, d):
        a = a0 + 2 * math.pi * k / N
        h = Vector((math.cos(a), math.sin(a), 0))
        p = centro + h * d * math.cos(elv) + Vector((0, 0, d * math.sin(elv)))
        cam.location = p
        cam.rotation_euler = (centro - p).to_track_quat("-Z", "Y").to_euler()
        bpy.context.view_layer.update()

    d = 0
    for k in range(N):                            # the distance that keeps every corner inside the frame (4-5 % margins)
        lo, hi = 0.5, 200.0
        for _ in range(40):
            mid = (lo + hi) / 2
            pose(k, mid)
            ok = all(0.04 < v.x < 0.96 and 0.05 < v.y < 0.95 and v.z > 0
                     for v in (world_to_camera_view(sc, cam, c) for c in cantos))
            lo, hi = (lo, mid) if ok else (mid, hi)
        d = max(d, hi)
    log("distância da câmara", round(d, 2), "m")
    dg = bpy.context.evaluated_depsgraph_get()

    def conta(ob):                                # what the camera sees: not hidden, not glass
        o = ob.original if hasattr(ob, "original") else ob
        if o.hide_render or not o.visible_camera or o.name.startswith(("maquete_chao",)):
            return False
        ms = [s.material for s in o.material_slots if s.material]
        return not ms or not all(m.name.lower().startswith(("vidro", "glass")) for m in ms)

    def visivel(p_ini, p_fim):
        v = p_fim - p_ini
        d, n = v.length - 0.03, v.normalized()
        o = p_ini.copy()
        for _ in range(12):                       # through what does not count (hidden helpers, glass)
            ok, loc, _, _, ob, _ = sc.ray_cast(dg, o, n, distance=d)
            if not ok:
                return True
            if conta(ob):
                if C.get("debug"):
                    log("tapa", ob.name, [round(x, 2) for x in loc])
                return False
            d -= (loc - o).length + 0.002
            o = loc + n * 0.002
            if d <= 0:
                return True
        return False

    ANEL = [(0, 0, 0)] + [(math.cos(i * math.pi / 4), math.sin(i * math.pi / 4), 0) for i in range(8)]

    def livre(p_ini, p, r):                       # how much of a floor disc of radius r is seen (0..1, 9 points)
        return sum(visivel(p_ini, p + Vector(o) * r) for o in ANEL) / len(ANEL)

    def lugar(p_ini, alvo, cands, r):             # where a room's circle goes: whole on seen floor, near its 360° point
        def nota(c):                              # (its centre seen, share of the disc seen)
            return visivel(p_ini, c), livre(p_ini, c, r)
        melhor, mn = alvo, nota(alvo)
        if mn == (True, 1):
            return alvo, False
        for c in sorted(cands, key=lambda c: (c - alvo).length):
            v = nota(c)
            if v == (True, 1):
                return c, False
            if v > mn:
                melhor, mn = c, v
        return melhor, not (mn[0] and mn[1] >= 5 / 9)   # faded only when the floor there is mostly hidden

    def amostras(dv, passo=0.3):                  # points over a room's floor, inside its outline
        P = [(x, -z) for x, z in dv["contorno"]]
        x0, x1 = min(p[0] for p in P), max(p[0] for p in P)
        y0, y1 = min(p[1] for p in P), max(p[1] for p in P)
        r = []
        y = y0 + passo / 2
        while y < y1:
            x = x0 + passo / 2
            while x < x1:
                n, ins = len(P), False
                for i in range(n):
                    (a, b), (c, e) = P[i], P[(i + 1) % n]
                    if (b > y) != (e > y) and x < a + (y - b) * (c - a) / (e - b):
                        ins = not ins
                if ins:
                    r.append(Vector((x, y, 0.06)))
                x += passo
            y += passo
        return r

    so = set(C.get("so") or range(N))
    cands = {dv["id"]: amostras(dv, 0.25) for dv in C["divisoes"]}
    quadros = []
    os.makedirs(C["saida"], exist_ok=True)
    for k in range(N):
        pose(k, d)
        q = {"k": k, "az": round(math.degrees(a0 + 2 * math.pi * k / N), 2), "pos": [round(v, 3) for v in cam.location],
             "pontos": {}}
        for dv in C["divisoes"]:                  # the circle on floor the camera sees, so it is drawn whole
            chao, oculto = lugar(cam.location, plano(*dv["p360"], 0.06), cands[dv["id"]], C.get("raio_alvo", 0.22))
            rot = chao + Vector((0, 0, 1.04))
            u = world_to_camera_view(sc, cam, chao)
            r = world_to_camera_view(sc, cam, rot)
            q["pontos"][dv["id"]] = {"u": round(u.x, 4), "v": round(1 - u.y, 4), "lu": round(r.x, 4),
                                     "lv": round(1 - r.y, 4), "oculto": oculto,
                                     "xz": [round(chao.x, 2), round(-chao.y, 2)]}
        quadros.append(q)
        if k in so:
            sc.render.filepath = os.path.join(C["saida"], f"{C['var']}_f{k:02d}.png")
            t1 = time.time()
            bpy.ops.render.render(write_still=True)
            sombra_leve(sc.render.filepath)
            log(f"quadro {k} {rx}x{ry} {time.time() - t1:.0f} s")
    # from each room's 360° eye: the floor of each other room it sees (through a door, an opening), and where on that
    # floor to put its marker — the seen point nearest to the room's own 360° point (plan x, z)
    vistas = {}
    for dv in C["divisoes"]:
        x, z = dv["p360"]
        olho = plano(x, z, C.get("olho", 1.6))
        vistas[dv["id"]] = {}
        for o in C["divisoes"]:
            if o is dv:
                continue
            alvo = plano(*o["p360"], 0.06)
            vistos = [p for p in cands[o["id"]] + [alvo] if livre(olho, p, 0.15) == 1]
            if len(vistos) >= 2:
                m = min(vistos, key=lambda p: (p - alvo).length)
                vistas[dv["id"]][o["id"]] = [round(m.x, 3), round(-m.y, 3)]
    json.dump({"var": C["var"], "frames": N, "res": [rx, ry], "lente": cd.lens, "elevacao": C.get("elevacao", 52),
               "distancia": round(d, 3), "centro": [round(v, 3) for v in centro], "quadros": quadros,
               "vistas": vistas}, open(os.path.join(C["saida"], f"{C['var']}_maquete.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    log("FIM", C["var"], f"{time.time() - t0:.0f} s")


main()

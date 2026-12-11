"""Inside a room scene (the one its 360° photo is rendered from): for each photo's eye, the other rooms whose floor it
sees through a door or an opening, and where on that floor to put each room's marker (the page draws a circle and the
room's name there, over the photo). Run by fotos_360.py --vistas:
    blender -b <cena.blend> --factory-startup -P vistas_360.py -- <pedido.json> <resposta.json>
pedido: {"olho": 1.6, "esconder": [...], "pontos": [{"nome", "X", "Y", "outras": [{"id", "alvo": [X, Y],
"amostras": [[X, Y], ...]}]}]} in the scene frame; resposta: {nome: {id: [X, Y]}}.
The test is the one maquete_blender.py uses: a disc of 0,15 m on the floor, all nine points seen from the eye, rays going
through what the photo does not show (hidden objects, glass)."""
import json
import math
import sys

import bpy
from mathutils import Vector

ped, resp = sys.argv[sys.argv.index("--") + 1:][:2]
P = json.load(open(ped, encoding="utf-8"))
sc = bpy.context.scene
esconder = tuple(P.get("esconder") or ())
for o in sc.objects:                                # as render_360.py --esconder
    if esconder and o.name.startswith(esconder):
        o.hide_render = True
dg = bpy.context.evaluated_depsgraph_get()


def conta(ob):
    o = ob.original if hasattr(ob, "original") else ob
    if o.hide_render or not o.visible_camera:
        return False
    ms = [s.material for s in o.material_slots if s.material]
    return not ms or not all(m.name.lower().startswith(("vidro", "glass")) for m in ms)


def visivel(a, b):
    v = b - a
    d, n, o = v.length - 0.03, v.normalized(), a.copy()
    for _ in range(12):
        ok, loc, _, _, ob, _ = sc.ray_cast(dg, o, n, distance=d)
        if not ok:
            return True
        if conta(ob):
            return False
        d -= (loc - o).length + 0.002
        o = loc + n * 0.002
        if d <= 0:
            return True
    return False


ANEL = [(0, 0, 0)] + [(math.cos(i * math.pi / 4), math.sin(i * math.pi / 4), 0) for i in range(8)]


def chao(a, p):
    """The first thing the ray from the eye meets, on its way to just under p, is a floor right at p (not open space:
    a scene without the building around it, such as the balcony's, would otherwise see rooms through nothing)."""
    q = Vector((p.x, p.y, -0.05))
    v = q - a
    d, n, o = v.length + 0.05, v.normalized(), a.copy()
    for _ in range(12):
        ok, loc, _, _, ob, _ = sc.ray_cast(dg, o, n, distance=d)
        if not ok:
            return False
        if conta(ob):
            return -0.03 <= loc.z <= 0.08 and (Vector((loc.x - p.x, loc.y - p.y))).length < 0.2
        d -= (loc - o).length + 0.002
        o = loc + n * 0.002
        if d <= 0:
            return False
    return False


def livre(a, p, r=0.15):
    return all(chao(a, p + Vector(o) * r) for o in ANEL)


out = {}
for pt in P["pontos"]:
    olho = Vector((pt["X"], pt["Y"], P.get("olho", 1.6)))
    r = {}
    for o in pt["outras"]:
        alvo = Vector((*o["alvo"], 0.06))
        vistos = [p for p in [Vector((x, y, 0.06)) for x, y in o["amostras"]] + [alvo] if chao(olho, p)]
        vistos = [p for p in vistos if livre(olho, p)]
        if len(vistos) >= 2:                        # a sliver is not a view into the room
            m = min(vistos, key=lambda p: (p - alvo).length)
            r[o["id"]] = [round(m.x, 3), round(m.y, 3)]
    out[pt["nome"]] = r
    print("VISTAS", pt["nome"], ", ".join(r) or "-", flush=True)
json.dump(out, open(resp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

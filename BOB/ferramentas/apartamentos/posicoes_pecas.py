"""Where each loose piece of a piece-library close-up scene lands in the apartment plan: one JSON line per piece with
its plan box (x, z, height), centre, size W × D × H and the way its front faces, so apartamento_real.py, the renders,
the 360° views and the web page can all put it in the same place.

    blender -b <cena.blend> --factory-startup --python ferramentas/apartamentos/posicoes_pecas.py -- cx,cz <saida.json>

The scene frame is X = plan x - cx, Y = cz - plan z (cenas_mq / cenas_t1). Left out: the shell (piso, teto, parede_*),
context (contexto_*, *_exterior), lights and cameras. A piece is a top-level object with its children; the front is the
piece's −y turned by its rotation about z (θ = −90 → front to −X), given in plan axes.
"""
import json
import math
import sys

import bpy
from mathutils import Vector

ARGV = sys.argv[sys.argv.index("--") + 1:]
CX, CZ = (float(v) for v in ARGV[0].split(","))
SAIDA = ARGV[1]
FORA = ("piso", "teto", "parede_", "contexto_", "chao_rua", "fachada_")


def caixa(o, dg):
    pts = []
    for d in [o] + list(o.children_recursive):
        if d.type not in ("MESH", "CURVE", "FONT", "SURFACE") or d.hide_render:
            continue
        ev = d.evaluated_get(dg)
        me = ev.to_mesh()                          # empty parents report a 2 m cube as their box: real vertices only
        pts += [ev.matrix_world @ v.co for v in me.vertices]
        ev.to_mesh_clear()
    return pts


def frente(o):
    t = o.matrix_world.to_euler().z
    dx, dz = math.sin(t), math.cos(t)          # scene (sin θ, −cos θ) → plan (x, −y)
    if abs(dx) < 0.2:
        return "+z" if dz > 0 else "-z"
    if abs(dz) < 0.2:
        return "+x" if dx > 0 else "-x"
    return f"{dx:+.2f},{dz:+.2f}"


dg = bpy.context.evaluated_depsgraph_get()
res = []
for o in bpy.context.scene.objects:
    if o.parent or o.type in ("LIGHT", "CAMERA", "LIGHT_PROBE") or o.name.startswith(FORA) or "_exterior" in o.name:
        continue
    pts = caixa(o, dg)
    if not pts:
        continue
    xs = [p.x + CX for p in pts]
    zs = [CZ - p.y for p in pts]
    ys = [p.z for p in pts]
    r = lambda v: round(v, 3)
    res.append({"peca": o.name, "x": [r(min(xs)), r(max(xs))], "z": [r(min(zs)), r(max(zs))],
                "y": [r(min(ys)), r(max(ys))], "centro": [r((min(xs) + max(xs)) / 2), r((min(zs) + max(zs)) / 2)],
                "origem": [r(o.matrix_world.translation.x + CX), r(CZ - o.matrix_world.translation.y),
                           r(o.matrix_world.translation.z)],
                "rz": round(math.degrees(o.matrix_world.to_euler().z), 1), "frente": frente(o)})
res.sort(key=lambda p: p["peca"])
with open(SAIDA, "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=0)
print(f"[pos] {len(res)} peças -> {SAIDA}")

"""Grey 3D of each apartment variant (stage 2: the layout, before any style): walls with their openings (sill and
head), floors per room, the furniture boxes from mobiliario.json — rendered from two axonometric viewpoints as a
dollhouse cut at 1,3 m (walls and furniture cut, what hangs higher left out), plus a whole GLB per variant.

    blender -b --factory-startup --python ferramentas/apartamentos/apartamento_blender.py -- <projeto> [variante ...]
      reads   <projeto>/dados/plantas.json, dados/mobiliario.json (every variant when none is given)
      writes  <projeto>/modelos/plantas/3d_<variante>_a.jpg, 3d_<variante>_b.jpg, <variante>.glb

Axes: plan x -> Blender X, plan z -> Blender -Y (so the top view reads like the plan drawing), height -> Z.
"""
import json
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PROJ = os.path.abspath(ARGV[0])
SAIDA = os.path.join(PROJ, "modelos", "plantas")
os.makedirs(SAIDA, exist_ok=True)
P = json.load(open(os.path.join(PROJ, "dados", "plantas.json"), encoding="utf-8"))["apartamentos"]
MOB = json.load(open(os.path.join(PROJ, "dados", "mobiliario.json"), encoding="utf-8"))
VARS = ARGV[1:] or [k for k, v in MOB.items() if not k.startswith("_") and isinstance(v, list)]
TINTA = {"sofa": "#cdbfac", "poltrona": "#cdbfac", "cama": "#e2dace", "roupeiro": "#c9bba8", "tapete": "#e9e2d4",
         "bancada": "#c3c9cb", "ilha": "#c3c9cb", "armario_alto": "#c3c9cb", "armario_suspenso": "#c3c9cb",
         "frigorifico": "#b8bec0", "sanita": "#f1f3f4", "lavatorio": "#f1f3f4", "base_duche": "#dfe7ea", "banheira": "#eef2f3",
         "bide": "#f1f3f4", "planta": "#8fa57e", "tv": "#3a3d40", "espelho": "#cfdde3", "cortinado": "#efece4"}


def lin(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]


MATS = {}


def mat(hexcor):
    if hexcor not in MATS:
        m = bpy.data.materials.new("m" + hexcor)
        m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*lin(hexcor), 1)
        m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.8
        MATS[hexcor] = m
    return MATS[hexcor]


def caixa(bm, x0, z0, x1, z1, y0, y1):
    if x1 - x0 < 1e-4 or z1 - z0 < 1e-4 or y1 - y0 < 1e-4:
        return
    X0, X1, Y0, Y1 = x0, x1, -z1, -z0
    v = [bm.verts.new(p) for p in ((X0, Y0, y0), (X1, Y0, y0), (X1, Y1, y0), (X0, Y1, y0),
                                   (X0, Y0, y1), (X1, Y0, y1), (X1, Y1, y1), (X0, Y1, y1))]
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm.faces.new([v[i] for i in f])


def objeto(nome, bm, hexcor, col):
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(nome, me)
    me.materials.append(mat(hexcor))
    col.objects.link(ob)
    return ob


def construir(var, corte=None):
    """corte: walls cut at this height (the renders: 1,3 m, the dollhouse view; the GLB keeps them whole)."""
    ap = P[var.split("_")[0]]
    modo = "cur" if var.endswith("atual") else "pro"
    H = ap.get("pe_direito", 2.5)
    HP = min(H, corte or H)
    col = bpy.data.collections.new(var + ("_corte" if corte else ""))
    bpy.context.scene.collection.children.link(col)
    bm = bmesh.new()
    for w in ap["paredes"]:
        if w.get("mode") not in (None, modo):
            continue
        (ax, az), (bx, bz), t = w["a"], w["b"], w["t"]
        horiz = abs(az - bz) < 1e-6
        x0, z0, x1, z1 = (min(ax, bx), az - t / 2, max(ax, bx), az + t / 2) if horiz else (ax - t / 2, min(az, bz), ax + t / 2, max(az, bz))
        s, fim = (x0, x1) if horiz else (z0, z1)
        for o in sorted(w.get("o", []), key=lambda o: o["r"][0]):
            a, b = o["r"]
            seg = lambda p, q, y0, y1: caixa(bm, p, z0, q, z1, y0, min(y1, HP)) if horiz else caixa(bm, x0, p, x1, q, y0, min(y1, HP))
            seg(s, a, 0, H)
            head = o.get("head", 2.1 if o["k"] != "open" else 2.25)
            if o["k"] == "win":
                seg(a, b, 0, o.get("sill", 0.9))
            seg(a, b, head, H)
            s = b
        if horiz:
            caixa(bm, s, z0, fim, z1, 0, HP)
        else:
            caixa(bm, x0, s, x1, fim, 0, HP)
    objeto(var + "_paredes", bm, "#eeebe6", col)
    for d in ap["divisoes"]:
        bm = bmesh.new()
        f = bm.faces.new([bm.verts.new((x, -z, 0.0)) for x, z in d["contorno"]])
        if f.normal.z < 0:
            f.normal_flip()
        cor = "#d9cdb9" if "Deck" in str(d.get("piso_atual")) and modo == "cur" else ("#e3e1dc" if "Gr" in str(d.get("piso_proposta")) or "Cer" in str(d.get("piso_atual")) else "#e6dccb")
        objeto(f"{var}_piso_{d['id']}", bm, cor, col)
    if ap.get("varanda") and modo == "pro":
        v = ap["varanda"]
        bm = bmesh.new()
        caixa(bm, v["x"][0], v["z"][0], v["x"][1], v["z"][1], -0.2, 0.0)
        e, h = 0.10, v.get("parapeito", 1.1)              # parapets on the three open sides (front and both ends)
        caixa(bm, v["x"][0], v["z"][1] - e, v["x"][1], v["z"][1], 0.0, h)
        caixa(bm, v["x"][0], v["z"][0], v["x"][0] + e, v["z"][1] - e, 0.0, h)
        caixa(bm, v["x"][1] - e, v["z"][0], v["x"][1], v["z"][1] - e, 0.0, h)
        objeto(var + "_varanda", bm, "#e7e2d6", col)
    for p in MOB[var]:
        if corte and p["y"][0] > corte:            # the dollhouse view: what hangs above the cut goes, tall pieces are cut
            continue
        p = dict(p, y=[p["y"][0], min(p["y"][1], corte + 0.2)]) if corte else p
        bm = bmesh.new()
        if p.get("forma") == "redonda":
            cx, cz = (p["x"][0] + p["x"][1]) / 2, (p["z"][0] + p["z"][1]) / 2
            rx, rz = (p["x"][1] - p["x"][0]) / 2, (p["z"][1] - p["z"][0]) / 2
            res = bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=1, radius2=1, depth=1)
            bmesh.ops.scale(bm, vec=(rx, rz, p["y"][1] - p["y"][0]), verts=res["verts"])
            bmesh.ops.translate(bm, vec=(cx, -cz, (p["y"][0] + p["y"][1]) / 2), verts=res["verts"])
        else:
            caixa(bm, p["x"][0], p["z"][0], p["x"][1], p["z"][1], p["y"][0], p["y"][1])
        objeto(f"{var}_{p['id']}", bm, TINTA.get(p["peca"], "#d6d0c6"), col)
    return col, ap


def camara(nome, alvo, az, el, escala):
    cd = bpy.data.cameras.new(nome)
    cd.type = "ORTHO"
    cd.ortho_scale = escala
    ob = bpy.data.objects.new(nome, cd)
    bpy.context.scene.collection.objects.link(ob)
    d = Vector((math.cos(el) * math.sin(az), math.cos(el) * math.cos(az), math.sin(el)))
    ob.location = Vector(alvo) + d * 60
    ob.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cd.clip_end = 200
    return ob


bpy.ops.wm.read_factory_settings(use_empty=True)
C = bpy.context.scene
C.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
C.view_settings.view_transform = "Standard"
C.view_settings.exposure = -0.35
C.render.resolution_x, C.render.resolution_y = 1600, 1000
C.render.image_settings.file_format = "JPEG"
C.render.image_settings.quality = 88
w = bpy.data.worlds.new("w")
w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (*lin("#f4f2ee"), 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.75
C.world = w
sd = bpy.data.lights.new("sol", "SUN")
sd.energy = 2.6
so = bpy.data.objects.new("sol", sd)
so.rotation_euler = (math.radians(40), math.radians(10), math.radians(-35))
C.collection.objects.link(so)
for var in VARS:
    for c in list(bpy.data.collections):
        c.hide_render = True
    col, ap = construir(var, corte=1.3)
    xs = [v[0] for d in ap["divisoes"] for v in d["contorno"]]
    zs = [v[1] for d in ap["divisoes"] for v in d["contorno"]]
    alvo = ((min(xs) + max(xs)) / 2, -(min(zs) + max(zs)) / 2, 0.6)
    esc = max(max(xs) - min(xs), (max(zs) - min(zs)) * 1.6) * 1.18
    for k, (az, el) in {"a": (math.radians(200), math.radians(50)), "b": (math.radians(20), math.radians(50))}.items():
        C.camera = camara(f"cam_{var}_{k}", alvo, az, el, esc)
        C.render.filepath = os.path.join(SAIDA, f"3d_{var}_{k}.jpg")
        bpy.ops.render.render(write_still=True)
    col.hide_render = True
    inteiro, _ = construir(var)
    for ob in bpy.context.scene.objects:
        ob.select_set(ob.name in inteiro.objects)
    bpy.ops.export_scene.gltf(filepath=os.path.join(SAIDA, f"{var}.glb"), export_format="GLB", use_selection=True,
                              export_yup=True, export_apply=True)
    inteiro.hide_render = True
    print("3d", var, flush=True)

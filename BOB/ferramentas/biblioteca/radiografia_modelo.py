"""X-ray of a third-party 3D model: how it is built and how its textures are used, to learn from it and to adapt it.

    blender -b --factory-startup -P ferramentas/biblioteca/radiografia_modelo.py -- <model> [--saida <folder>] [--sem-render]

<model>: .blend (all objects appended), .fbx, .obj, .gltf / .glb, .dae, .stl, .ply. (3ds Max .max files cannot be read
by Blender: ask the site for the FBX / OBJ version.) Prints a report and writes <folder>/<name>_radiografia.json and,
unless --sem-render, <folder>/<name>_wire.png and <name>_wire_detalhe.png — clay renders with the author's real polygon
edges drawn (whole set in three-quarter view, then a close-up of the densest object), to read the topology (edge flow,
bevels, density). Models in cm / mm (3ds Max, Revit and SketchUp exports often are) are brought to metres first.

Per object: vertices, triangles, quads / triangles / n-gons, real size, modifiers, UV maps and how much of 0–1 they
use, texel density, smooth / flat shading, sharp edges, and the share of very short edges (≤ 5 mm: bevels / chamfers).
Per material: every image (file, resolution, colour space) and the shader input it ends up feeding (Base Color,
Roughness, Metallic, Normal through Normal Map or Bump, Alpha, Displacement…), the projection (UV, box, generated) and
the mapping scale. Standard library only (plus bpy)."""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if not argv:
    raise SystemExit("usage: … -- <model> [--saida <folder>] [--sem-render] [--unidades m|cm|mm]")
MODELO = os.path.abspath(argv[0])
SAIDA = os.path.abspath(argv[argv.index("--saida") + 1]) if "--saida" in argv else os.path.dirname(MODELO)
RENDER = "--sem-render" not in argv
UNIDADES = argv[argv.index("--unidades") + 1] if "--unidades" in argv else None   # force when the guess is wrong
NOME = os.path.splitext(os.path.basename(MODELO))[0]


def importar(caminho):
    ext = os.path.splitext(caminho)[1].lower()
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    if ext == ".blend":
        with bpy.data.libraries.load(caminho, link=False) as (src, dst):
            dst.objects = list(src.objects)
        for o in dst.objects:
            if o is not None:
                bpy.context.scene.collection.objects.link(o)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=caminho)
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=caminho)
    elif ext in (".gltf", ".glb"):
        bpy.ops.import_scene.gltf(filepath=caminho)
    elif ext == ".dae":
        bpy.ops.wm.collada_import(filepath=caminho)
    elif ext == ".stl":
        bpy.ops.wm.stl_import(filepath=caminho)
    elif ext == ".ply":
        bpy.ops.wm.ply_import(filepath=caminho)
    elif ext == ".max":
        raise SystemExit(".max (3ds Max) cannot be opened in Blender: download the FBX or OBJ version")
    else:
        raise SystemExit(f"format not supported: {ext}")


def normalizar_unidades(objs):
    """Bring the model to metres and bake every transform, so sizes read W × D × H in world axes and edge lengths are
    real. Exporters from 3ds Max / Revit / SketchUp often write centimetres or millimetres without saying so. A piece of
    furniture or a fitting is 0,1–4 m, so the largest side read as a number decides: over 450 → mm (a 60 cm basin
    reads 600, a 2,5 m table 2500), 20–450 → cm (a 2,87 m sofa reads 287), else m (the 2026-12-08 batch: 2000 as the
    mm limit left an 0,8 m armchair at 8 m). `--unidades` forces it. Returns the label of what was done."""
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    if not pts:
        return "m"
    maior = max(max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(3))
    if UNIDADES:
        maior = {"mm": 1e9, "cm": 100.0, "m": 1.0}[UNIDADES]
    f, etiqueta = (0.001, "mm → m (×0.001)") if maior > 450 else (0.01, "cm → m (×0.01)") if maior > 20 else (1.0, "m")
    from mathutils import Matrix
    escala = Matrix.Scale(f, 4)
    for o in objs:
        mw = escala @ o.matrix_world
        o.parent = None
        if o.data.users > 1:
            o.data = o.data.copy()
        o.data.transform(mw)
        o.matrix_world = Matrix.Identity(4)
    for o in [o for o in bpy.context.scene.objects if o.type == "EMPTY"]:
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.view_layer.update()
    return etiqueta


def entrada_final(no, saida, visto=None):
    """Follow a node output downstream to the shader input(s) it ends up feeding (through Normal Map, Bump, mixes,
    colour ramps…). Returns a set of 'Node:Input' labels."""
    visto = visto or set()
    destinos = set()
    for ln in saida.links:
        alvo, sock = ln.to_node, ln.to_socket
        if (alvo.name, sock.identifier) in visto:
            continue
        visto.add((alvo.name, sock.identifier))
        if alvo.type in ("BSDF_PRINCIPLED", "BSDF_DIFFUSE", "BSDF_GLOSSY", "EMISSION", "BSDF_TRANSPARENT",
                         "BSDF_TRANSLUCENT", "SUBSURFACE_SCATTERING", "OUTPUT_MATERIAL"):
            destinos.add(f"{alvo.type}:{sock.name}")
            continue
        etiqueta = {"NORMAL_MAP": "via Normal Map", "BUMP": "via Bump", "DISPLACEMENT": "via Displacement"}.get(alvo.type)
        for o in alvo.outputs:
            for d in entrada_final(alvo, o, visto):
                destinos.add(d + (f" ({etiqueta})" if etiqueta else ""))
    return destinos


def materiais():
    rel = {}
    usados = {s.material.name for o in objs for s in o.material_slots if s.material}
    for m in bpy.data.materials:
        if not m.use_nodes or m.name not in usados:
            continue
        nos = sorted({n.type for n in m.node_tree.nodes})
        imagens = []
        for n in m.node_tree.nodes:
            if n.type != "TEX_IMAGE" or n.image is None:
                continue
            im = n.image
            proj = n.projection
            coord, escala = "UV (default)", None
            vec = n.inputs["Vector"]
            if vec.links:
                f = vec.links[0].from_node
                if f.type == "MAPPING":
                    escala = [round(v, 3) for v in f.inputs["Scale"].default_value]
                    if f.inputs["Vector"].links:
                        f2 = f.inputs["Vector"].links[0]
                        coord = f"{f2.from_node.type}:{f2.from_socket.name}"
                else:
                    coord = f"{f.type}:{vec.links[0].from_socket.name}"
            destinos = set()
            for o in n.outputs:
                destinos |= entrada_final(n, o)
            imagens.append({"imagem": im.name, "ficheiro": os.path.basename(im.filepath or ""),
                            "resolucao": list(im.size), "espaco_cor": im.colorspace_settings.name,
                            "projecao": proj, "coordenadas": coord, "escala": escala,
                            "alimenta": sorted(destinos)})
        p = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        valores = {}
        if p is not None:
            for k in ("Base Color", "Roughness", "Metallic", "Coat Weight", "Sheen Weight", "Transmission Weight",
                      "Subsurface Weight"):
                s = p.inputs.get(k)
                if s is not None and not s.links:
                    v = s.default_value
                    valores[k] = [round(x, 3) for x in v][:3] if hasattr(v, "__len__") else round(v, 3)
        rel[m.name] = {"nos": nos, "imagens": imagens, "valores_bsdf_sem_textura": valores}
    return rel


def objeto(o):
    me = o.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.transform(o.matrix_world)
    nf = len(bm.faces)
    tris = sum(len(f.verts) - 2 for f in bm.faces)
    quads = sum(1 for f in bm.faces if len(f.verts) == 4)
    tri = sum(1 for f in bm.faces if len(f.verts) == 3)
    ngon = nf - quads - tri
    comp = sorted(e.calc_length() for e in bm.edges) or [0.0]
    curtas = sum(1 for c in comp if c <= 0.005)
    area3d = sum(f.calc_area() for f in bm.faces)
    uv = {"mapas": [l.name for l in me.uv_layers]}
    if me.uv_layers:
        lay = bm.loops.layers.uv.active
        us = [l[lay].uv for f in bm.faces for l in f.loops]
        if us:
            uv["limites"] = [round(min(u.x for u in us), 3), round(min(u.y for u in us), 3),
                             round(max(u.x for u in us), 3), round(max(u.y for u in us), 3)]
        area_uv = 0.0
        for f in bm.faces:
            pts = [l[lay].uv for l in f.loops]
            area_uv += abs(sum(pts[i].x * pts[i - 1].y - pts[i - 1].x * pts[i].y for i in range(len(pts)))) / 2
        uv["area_uv_0_1"] = round(area_uv, 3)
        uv["uv_por_m2"] = round(area_uv / area3d, 4) if area3d else None
    suave = sum(1 for f in bm.faces if f.smooth) / nf if nf else 0
    afiadas = sum(1 for e in bm.edges if not e.smooth)
    bm.free()
    dim = o.dimensions
    return {"nome": o.name, "vertices": len(me.vertices), "faces": nf, "triangulos": tris,
            "quads": quads, "tris": tri, "ngons": ngon,
            "medidas_m": [round(v, 3) for v in dim],
            "modificadores": [f"{m.type}({getattr(m, 'levels', '')})" for m in o.modifiers],
            "materiais": [s.material.name for s in o.material_slots if s.material],
            "uv": uv, "faces_suaves": round(suave, 2), "arestas_afiadas": afiadas,
            "arestas_curtas_5mm": round(curtas / len(comp), 3), "aresta_mediana_mm": round(comp[len(comp) // 2] * 1000, 1),
            "area_m2": round(area3d, 3), "faces_por_m2": round(nf / area3d) if area3d else None}


def _mat(nome, cor, rug):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*cor, 1)
    b.inputs["Roughness"].default_value = rug
    return m


def _limites(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return (lo + hi) / 2, (hi - lo).length / 2


def render_wire(objs, rel, caminho, caminho_detalhe):
    """Clay render with the author's real polygon edges (quads stay quads: a Wireframe modifier on a linked copy, not
    the Wireframe shader node, which draws the render triangulation). Line width follows each object's median edge,
    so dense and coarse parts both read. A second frame closes in on the object with the most triangles."""
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 32
    sc.cycles.device = "CPU"            # a 32-sample clay frame: leave the GPU to the room renders
    sc.render.resolution_x, sc.render.resolution_y = 1400, 1400
    clay, tinta = _mat("radiografia_clay", (0.80, 0.78, 0.74), 0.6), _mat("radiografia_aresta", (0.03, 0.03, 0.035), 0.5)
    mediana = {ob["nome"]: ob["aresta_mediana_mm"] / 1000 for ob in rel["objetos"]}
    for o in objs:
        o.data.materials.clear()
        o.data.materials.append(clay)
        for m in o.modifiers:
            if m.type == "SUBSURF":        # draw the cage the author modelled, not the subdivided result
                m.show_render = False
        arame = o.copy()                   # shares the mesh: no extra memory
        arame.name = o.name + "_arame"
        sc.collection.objects.link(arame)
        arame.material_slots[0].link = "OBJECT"
        arame.material_slots[0].material = tinta
        w = arame.modifiers.new("arame", "WIREFRAME")
        w.thickness = max(0.00015, mediana.get(o.name, 0.01) * 0.07)
        w.use_even_offset, w.use_boundary = True, True
    centro, raio = _limites(objs)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    cam.data.lens = 50
    d = Vector((1.0, -1.25, 0.75)).normalized()
    sc.camera = cam
    sol = bpy.data.objects.new("sol", bpy.data.lights.new("sol", "SUN"))
    sol.data.energy = 3.0
    sol.rotation_euler = (math.radians(50), 0, math.radians(30))
    sc.collection.objects.link(sol)
    wd = bpy.data.worlds.new("w"); wd.use_nodes = True
    wd.node_tree.nodes["Background"].inputs["Color"].default_value = (0.35, 0.35, 0.36, 1)
    wd.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
    sc.world = wd
    sc.view_settings.view_transform = "AgX"
    cam.data.clip_start, cam.data.clip_end = raio * 0.01, raio * 20
    for alvo, dist, saida in ((None, 3.1, caminho), ("max", 1.5, caminho_detalhe)):
        if alvo == "max":
            o = max(objs, key=lambda ob: len(ob.data.polygons))
            c2, r2 = _limites([o])
            centro_v, raio_v = c2 + (Vector((r2 * 0.35, -r2 * 0.2, r2 * 0.15))), r2
        else:
            centro_v, raio_v = centro, raio
        cam.location = centro_v + d * raio_v * dist
        cam.rotation_euler = (centro_v - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = saida
        bpy.ops.render.render(write_still=True)


importar(MODELO)
objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
bpy.context.view_layer.update()
unidades = normalizar_unidades(objs)
rel = {"modelo": os.path.basename(MODELO), "unidades": unidades, "objetos": [objeto(o) for o in objs],
       "materiais": materiais()}
pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
if pts:
    rel["medidas_conjunto_m"] = [round(max(p[i] for p in pts) - min(p[i] for p in pts), 3) for i in range(3)]
rel["totais"] = {k: sum(ob[k] for ob in rel["objetos"]) for k in ("vertices", "faces", "triangulos", "quads", "tris",
                                                                     "ngons")}
t = rel["totais"]
if os.path.splitext(MODELO)[1].lower() in (".gltf", ".glb", ".stl"):
    rel["nota"] = "glTF / STL store triangles only: the author's quads cannot be read from this file (use FBX / OBJ / .blend)"
    print("NOTA", rel["nota"])
os.makedirs(SAIDA, exist_ok=True)
with open(os.path.join(SAIDA, NOME + "_radiografia.json"), "w", encoding="utf-8") as f:
    json.dump(rel, f, ensure_ascii=False, indent=1)
print(f"RADIOGRAFIA {rel['modelo']} (unidades {unidades}): {len(objs)} objetos, {t['triangulos']} triângulos "
      f"({t['quads']} quads, {t['tris']} tris, {t['ngons']} n-gons), conjunto L×P×A {rel.get('medidas_conjunto_m')} m")
for ob in rel["objetos"]:
    print(f"  OBJ {ob['nome']}: {ob['triangulos']} tri, {ob['quads']}q/{ob['tris']}t/{ob['ngons']}n, "
          f"{ob['medidas_m']} m, mods {ob['modificadores']}, UV {ob['uv'].get('mapas')} "
          f"{ob['uv'].get('limites', '')} uv/m² {ob['uv'].get('uv_por_m2')}, suave {ob['faces_suaves']}, "
          f"afiadas {ob['arestas_afiadas']}, curtas≤5mm {ob['arestas_curtas_5mm']}, "
          f"mediana {ob['aresta_mediana_mm']} mm, {ob['faces_por_m2']} faces/m²")
for nome, m in rel["materiais"].items():
    print(f"  MAT {nome}: nós {m['nos']}")
    for im in m["imagens"]:
        print(f"    IMG {im['ficheiro'] or im['imagem']} {im['resolucao']} {im['espaco_cor']} {im['projecao']} "
              f"{im['coordenadas']} escala {im['escala']} → {im['alimenta']}")
    if m["valores_bsdf_sem_textura"]:
        print(f"    SEM TEXTURA {m['valores_bsdf_sem_textura']}")
if RENDER and objs:
    render_wire(objs, rel, os.path.join(SAIDA, NOME + "_wire.png"), os.path.join(SAIDA, NOME + "_wire_detalhe.png"))
    print("RENDER", os.path.join(SAIDA, NOME + "_wire.png"), "+ _wire_detalhe.png")

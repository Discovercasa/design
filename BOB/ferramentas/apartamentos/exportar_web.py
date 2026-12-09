"""One Blender scene of an apartment -> one light GLB for the web page, the interior as in the Cycles images: the same
meshes and finishes, its procedural / object-mapped materials baked to ONE colour atlas (no light: the page lights it),
heavy pieces decimated, everything joined per material (few draw calls), the ceilings apart (the page hides them in the
dollhouse view) and moved to the plan's axes.

    blender -b <cena.blend> --factory-startup --python ferramentas/apartamentos/exportar_web.py -- <saida.glb>
            [--origem cx,cz] [--nome t2_sala] [--densidade 160] [--tris 3000] [--tris-m2 900] [--sem-gpu] [--sem-draco]
      cena.blend  a piece-library close-up scene (render_peca saves <cena>.blend; its frame X = x - cx, Y = cz - z,
                  give --origem cx,cz) or the real apartment (apartamento_real.py --guardar: plan x -> X, z -> -Y, no
                  --origem); context left out: contexto_anexo*, *_exterior, the 'exterior' collection, lights, cameras
      saida.glb   glTF axes = the plan's (x, height, z): the page places it like the grey model; meshes Draco-compressed
                  (KHR_draco_mesh_compression: ~1/6 of the bytes; the page decodes with three's DRACOLoader)

Materials: a Principled BSDF with a plain base colour exports as it is (glass keeps its transmission, a lamp's emission
is carried over); one whose base colour comes from an image on its own UVs (the scanned CC0 assets) keeps that image
(and its alpha); every other one (object-mapped photo textures, procedural wood, fabric, stone) is baked: DIFFUSE colour
only, into an atlas sized by the baked area (densidade px/m, 1024-2048; one page holds three apartments). Third-party scans stay local (git-ignored).
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAIDA = os.path.abspath(ARGV[0])
opc = lambda n, d=None: ARGV[ARGV.index(n) + 1] if n in ARGV else d
ORIGEM = [float(v) for v in opc("--origem").split(",")] if opc("--origem") else None
NOME = opc("--nome", os.path.splitext(os.path.basename(SAIDA))[0])
DENS = float(opc("--densidade", 160))
TRIS = int(opc("--tris", 3000))
TRI_M2 = float(opc("--tris-m2", 900))           # triangle budget per m² of a piece's surface (150 … TRIS)
FORA = ("contexto_anexo", "_exterior", "contexto_exterior", "chao_rua", "fachada_")
CENA = bpy.context.scene


def log(*a):
    print("[web]", *a, flush=True)


def gpu():
    if "--sem-gpu" in ARGV:
        return
    try:
        pr = bpy.context.preferences.addons["cycles"].preferences
        for tipo in ("OPTIX", "CUDA"):
            try:
                pr.compute_device_type = tipo
                pr.get_devices()
                if any(d.type == tipo for d in pr.devices):
                    for d in pr.devices:
                        d.use = d.type == tipo
                    CENA.cycles.device = "GPU"
                    log("GPU", tipo)
                    return
            except TypeError:
                continue
    except Exception as e:  # noqa: BLE001
        log("sem GPU:", e)


def escolhidos():
    fora_col = {o.name for c in bpy.data.collections if c.name.startswith("exterior") for o in c.all_objects}
    res = []
    for o in CENA.objects:
        if o.type not in ("MESH", "CURVE", "FONT", "SURFACE", "META") or o.hide_render or o.name in fora_col:
            continue
        if any(f in o.name for f in FORA):
            continue
        res.append(o)
    return res


def ativo(objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]


def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


# ---------------------------------------------------------------- 1. the objects, real meshes, light enough
for o in list(CENA.objects):
    if o.type in ("LIGHT", "CAMERA", "LIGHT_PROBE"):
        bpy.data.objects.remove(o, do_unlink=True)
objs = escolhidos()
deitar = [o for o in CENA.objects if o not in objs and o.type != "EMPTY"]
for o in deitar:
    bpy.data.objects.remove(o, do_unlink=True)
for o in objs:                                   # subdivision as the renders but capped: the decimation follows
    for m in o.modifiers:
        if m.type == "SUBSURF":
            m.levels = min(m.render_levels, 2)
        elif m.type == "MULTIRES":
            m.levels = min(m.render_levels, 2)
if ORIGEM:                                       # the library's shells: floor and ceiling are 0,5 larger than the room
    for o in objs:
        if o.name in ("piso", "teto"):
            dx, dy = o.dimensions.x, o.dimensions.y
            if dx > 0.6 and dy > 0.6:
                me = o.data
                c = sum((v.co for v in me.vertices), Vector()) / len(me.vertices)
                for v in me.vertices:
                    v.co.x = c.x + (v.co.x - c.x) * (dx - 0.5) / dx
                    v.co.y = c.y + (v.co.y - c.y) * (dy - 0.5) / dy
ativo(objs)
bpy.ops.object.convert(target="MESH")            # modifiers applied, curves to meshes, single users
objs = [o for o in bpy.context.selected_objects if o.type == "MESH"]
ativo(objs)
bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
for o in list(CENA.objects):
    if o.type == "EMPTY":
        bpy.data.objects.remove(o, do_unlink=True)
antes = sum(tris(o) for o in objs)


def area_m2(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.transform(o.matrix_world)
    a = sum(f.calc_area() for f in bm.faces)
    bm.free()
    return a


for o in objs:                                   # small pieces (books, bowls, handles) get few triangles
    t, alvo_t = tris(o), int(min(TRIS, max(60, area_m2(o) * TRI_M2)))
    if t > alvo_t:
        m = o.modifiers.new("dec", "DECIMATE")
        m.ratio = max(alvo_t / t, 0.005)
        with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
            bpy.ops.object.modifier_apply(modifier=m.name)
log(f"{len(objs)} objetos, {antes} -> {sum(tris(o) for o in objs)} triângulos")


# ---------------------------------------------------------------- 2. the materials: keep, simplify or bake
def principled(m):
    return next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m and m.use_nodes else None


def acima(sock, vistos=None):
    """The nodes upstream of a socket."""
    vistos = vistos if vistos is not None else set()
    for l in sock.links:
        n = l.from_node
        if n.name not in vistos:
            vistos.add(n.name)
            for i in n.inputs:
                acima(i, vistos)
    return vistos


def classe(m):
    b = principled(m)
    if not b:
        return "plano"
    bc = b.inputs["Base Color"]
    if not bc.is_linked:
        return "plano"
    nos = [m.node_tree.nodes[n] for n in acima(bc)]
    tex = [n for n in nos if n.type == "TEX_IMAGE" and n.image]
    if tex and all(n.type in ("TEX_IMAGE", "SEPARATE_COLOR", "MATH", "MIX", "MAP_RANGE", "RGBTOBW", "FRAME", "NORMAL_MAP",
                              "UVMAP", "HUE_SAT", "GAMMA", "BRIGHTCONTRAST")
                   for n in nos) and all(not t.inputs["Vector"].is_linked or
                                         t.inputs["Vector"].links[0].from_node.type == "UVMAP" for t in tex):
        return "uv"
    return "cozer"


def valor(b, nome, pad):
    s = b.inputs[nome]
    return s.default_value if not s.is_linked else pad


mats = {s.material for o in objs for s in o.material_slots if s.material}
CL = {m: classe(m) for m in mats}
for o in objs:                                   # one UV set per object: a scan sharing an object with a baked finish
    ms = {s.material for s in o.material_slots if s.material}   # is baked too
    if any(CL[m] == "cozer" for m in ms):
        for m in ms:
            if CL[m] == "uv":
                CL[m] = "cozer"
log("materiais:", {k: sum(1 for v in CL.values() if v == k) for k in ("plano", "uv", "cozer")})


def novo_principled(m, b_antigo, extra=None):
    """Replace the node tree with one Principled BSDF keeping roughness / metal / transmission / alpha."""
    nt = m.node_tree
    rug = valor(b_antigo, "Roughness", 0.6) if b_antigo else 0.6
    met = valor(b_antigo, "Metallic", 0.0) if b_antigo else 0.0
    trans = valor(b_antigo, "Transmission Weight", 0.0) if b_antigo else 0.0
    alfa = valor(b_antigo, "Alpha", 1.0) if b_antigo else 1.0
    cor = tuple(b_antigo.inputs["Base Color"].default_value) if b_antigo else (0.8, 0.8, 0.8, 1)
    temT = any(n.type == "BSDF_TRANSPARENT" for n in nt.nodes)
    emi = next((n for n in nt.nodes if n.type == "EMISSION"), None)
    emi_cor = tuple(emi.inputs["Color"].default_value) if emi else None
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], out.inputs[0])
    b.inputs["Roughness"].default_value = rug
    b.inputs["Metallic"].default_value = met
    b.inputs["Transmission Weight"].default_value = trans
    b.inputs["Base Color"].default_value = cor
    if temT:                                      # sheer curtains: see-through in the page
        alfa = min(alfa, 0.55)
    if alfa < 0.999:
        b.inputs["Alpha"].default_value = alfa
        try:
            m.blend_method = "BLEND"
        except (TypeError, AttributeError):
            pass
    if emi_cor:                                   # lamp shades and diffusers glow
        b.inputs["Emission Color"].default_value = emi_cor
        b.inputs["Emission Strength"].default_value = 1.5
    if extra:
        extra(nt, b)
    return b


# plain: tidy (emission and see-through carried into the Principled)
for m, k in CL.items():
    if k == "plano" and m.use_nodes:
        nt = m.node_tree
        if any(n.type in ("EMISSION", "BSDF_TRANSPARENT", "MIX_SHADER", "ADD_SHADER") for n in nt.nodes):
            novo_principled(m, principled(m))
# own-UV images: the image straight on the base colour (and its alpha)
for m, k in CL.items():
    if k != "uv":
        continue
    b0 = principled(m)
    nos = [m.node_tree.nodes[n] for n in acima(b0.inputs["Base Color"])]
    img = next(n.image for n in nos if n.type == "TEX_IMAGE" and n.image)
    alfa_img = None
    if b0.inputs["Alpha"].is_linked:
        alfa_img = next((m.node_tree.nodes[n].image for n in acima(b0.inputs["Alpha"])
                         if m.node_tree.nodes[n].type == "TEX_IMAGE" and m.node_tree.nodes[n].image), None)

    def ligar(nt, b, img=img, alfa_img=alfa_img, m=m):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = img
        nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
        if alfa_img is not None:
            nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
            try:
                m.blend_method = "BLEND"
            except (TypeError, AttributeError):
                pass
    if max(img.size) > 512:                        # the scans' 2-4K maps: 512 px is plenty at this size on screen
        k = 512 / max(img.size)
        img.scale(max(1, int(img.size[0] * k)), max(1, int(img.size[1] * k)))
    novo_principled(m, b0, ligar)

# bake: the objects with at least one such material get a 'bake' UV map packed into one atlas
cozer = [m for m, k in CL.items() if k == "cozer"]
misto = [o for o in objs if any(s.material in cozer for s in o.material_slots)
         and any(s.material not in cozer for s in o.material_slots if s.material)]
if misto:                                        # plain parts of a baked piece (legs, frames) need no atlas space
    ativo(misto)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.separate(type="MATERIAL")
    bpy.ops.object.mode_set(mode="OBJECT")
    objs = [o for o in CENA.objects if o.type == "MESH"]


def usados(o):
    n = len(o.material_slots)
    return {o.material_slots[p.material_index].material for p in o.data.polygons if p.material_index < n}


alvo = [o for o in objs if usados(o) & set(cozer)]
if alvo:
    area = 0.0
    for o in alvo:
        mw = o.matrix_world
        idx = {i for i, s in enumerate(o.material_slots) if s.material in cozer}
        bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(mw)
        area += sum(f.calc_area() for f in bm.faces if f.material_index in idx)
        bm.free()
    N = 1024
    while N < 2048 and N < math.sqrt(area) * DENS * 1.25:
        N *= 2
    log(f"atlas {N}px para {len(alvo)} objetos, {area:.1f} m²")
    for o in alvo:
        uv = o.data.uv_layers
        render = next((l for l in uv if l.active_render), None)
        nova = uv.new(name="bake")
        uv.active = nova
        if render:
            render.active_render = True
        else:
            nova.active_render = True
    # one bake pass per object costs a full scene sync each: join them first (the ceilings apart, the page hides them)
    nomes = {o.name for o in alvo}
    resto_b = [o for o in objs if o.name not in nomes]
    novos = []
    for g in ([o for o in alvo if not o.name.startswith("teto")], [o for o in alvo if o.name.startswith("teto")]):
        if g:
            ativo(g)
            if len(g) > 1:
                bpy.ops.object.join()
            j = bpy.context.view_layer.objects.active
            j.data.uv_layers.active = j.data.uv_layers["bake"]
            novos.append(j)
    objs, alvo = resto_b + novos, novos
    ativo(alvo)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0, area_weight=0.0, scale_to_bounds=False)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, margin=6 / N)
    bpy.ops.object.mode_set(mode="OBJECT")
    atlas = bpy.data.images.new(f"atlas_{NOME}", N, N, alpha=False)
    for m in cozer:
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = atlas
        m.node_tree.nodes.active = t
    for m in {s.material for o in alvo for s in o.material_slots if s.material} - set(cozer):
        if m.use_nodes:                            # Cycles wants a target in every material of a baked object
            t = m.node_tree.nodes.new("ShaderNodeTexImage")   # (left unconnected: the plain colour still exports)
            t.image = atlas
            m.node_tree.nodes.active = t
    gpu()
    CENA.render.engine = "CYCLES"
    CENA.cycles.samples = 4
    CENA.render.bake.margin = 6
    ativo(alvo)
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, margin=6, use_clear=True, target="IMAGE_TEXTURES")
    caminho = os.path.splitext(SAIDA)[0] + "_atlas.jpg"
    atlas.filepath_raw = caminho
    atlas.file_format = "JPEG"
    CENA.render.image_settings.quality = 88
    atlas.save()
    log("atlas cozido:", caminho)
    for m in cozer:
        b0 = principled(m)

        def ligar(nt, b):
            t = nt.nodes.new("ShaderNodeTexImage")
            t.image = atlas
            nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
        novo_principled(m, b0, ligar)
# one UV set named alike on every object (the glTF of the joined mesh then has one TEXCOORD_0 for every texture):
# the bake UVs, or the scan's own, or none for plain colours
for o in objs:
    uv = o.data.uv_layers
    if o in alvo:
        fica = uv.get("bake")
    elif any(CL.get(s.material) == "uv" for s in o.material_slots if s.material):
        fica = next((l for l in uv if l.active_render), uv[0] if len(uv) else None)
    else:
        fica = None
    for l in [l for l in uv if fica is None or l.name != fica.name]:
        uv.remove(l)
    if fica is not None:
        uv[0].name = "UVMap"
        uv[0].active_render = True

# ---------------------------------------------------------------- 3. join per kind, the plan's axes, export
tetos = [o for o in objs if o.name.startswith("teto")]
resto = [o for o in objs if o not in tetos]
final = []
for grupo, nome in ((resto, f"int_{NOME}"), (tetos, f"teto_{NOME}")):
    if not grupo:
        continue
    ativo(grupo)
    if len(grupo) > 1:
        bpy.ops.object.join()
    j = bpy.context.view_layer.objects.active
    j.name = nome
    final.append(j)
if ORIGEM:
    for o in final:
        o.location += Vector((ORIGEM[0], -ORIGEM[1], 0.0))
ativo(final)
bpy.ops.export_scene.gltf(filepath=SAIDA, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
                          export_lights=False, export_cameras=False, export_image_format="AUTO",
                          export_image_quality=80, export_tangents=False, export_extras=False,
                          export_draco_mesh_compression_enable="--sem-draco" not in ARGV,
                          export_draco_mesh_compression_level=6, export_draco_position_quantization=14,
                          export_draco_normal_quantization=10, export_draco_texcoord_quantization=12)
log("GLB", SAIDA, f"{os.path.getsize(SAIDA) / 2**20:.1f} MiB", f"{sum(tris(o) for o in final)} triângulos")

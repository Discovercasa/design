"""One Blender scene of an apartment -> one light GLB for the web page, the interior as in the Cycles images: the same
meshes and finishes, its procedural / object-mapped materials baked to ONE colour atlas (no light: the page lights it),
heavy pieces decimated, everything joined per material (few draw calls), the ceilings apart (the page hides them in the
dollhouse view) and moved to the plan's axes.

    blender -b <cena.blend> --factory-startup --python ferramentas/apartamentos/exportar_web.py -- <saida.glb>
            [--origem cx,cz] [--nome t2_sala] [--densidade 160] [--tris 3000] [--tris-m2 900] [--sem-gpu] [--sem-draco]
            [--luz [--amostras-luz 160] [--tam-luz 2048|4096|8192]] [--tex-max 512] [--atlas-max 2048] [--qualidade 80]
      --tex-max / --atlas-max / --qualidade: the scans' maps, the baked colour atlas and the glTF's JPEG quality; the
                  defaults keep the old light page; the client page at render quality (user 2026-12-11) uses
                  --densidade 400 --tex-max 2048 --atlas-max 4096 --qualidade 90 --luz --tam-luz 8192 --amostras-luz 256
      cena.blend  a piece-library close-up scene (render_peca saves <cena>.blend; its frame X = x - cx, Y = cz - z,
                  give --origem cx,cz) or the real apartment (apartamento_real.py --guardar: plan x -> X, z -> -Y, no
                  --origem); context left out: contexto_anexo*, *_exterior, the 'exterior' collection, lights, cameras
      saida.glb   glTF axes = the plan's (x, height, z): the page places it like the grey model; meshes Draco-compressed
                  (KHR_draco_mesh_compression: ~1/6 of the bytes; the page decodes with three's DRACOLoader)

--luz (stage 5, «ultrarealismo», user 2026-12-09): also bake the scene's Cycles light into a lightmap — diffuse
direct + indirect, no colour, the scene's own lights, sun, sky and context (backdrops, annexes, the garden) — on a second
UV map 'lm' (TEXCOORD_1) shared by the interior and its ceiling; saved as <saida>_lm.jpg, sRGB of value / K, with
<saida>_luz.json {K, tam, exposicao} (exposicao: the scene's view exposure, which the page's AgX exposure follows: 2^x).
The page draws each baked material as colour × lightmap × K (13-pagina-3d-realista.md §2), exactly Cycles' diffuse.
The light map holds only the islands of ≥ --ilha-mapa m² (0,01); the faces of smaller islands, and the pieces made mostly
of them, get the same light per face corner (COLOR_0, object mob_<nome>), baked on a copy pulled off the contact points
(13-pagina-3d-realista.md §11, 2026-12-14). --so-mapa: everything in the light map, as before. Client pages: no decimation
of furniture (--tris 60000 --tris-m2 30000). --temperatura 5000 --exposicao 2.8: the colour settings of the room photos
(fotos_360.py AJUSTES) when they differ from the scene's: written to _luz.json (exposicao, and Blender's white balance as a
3 x 3 matrix «wb» on linear Rec.709, measured through save_render) so the page draws the 3D as the photos (2026-12-14:
the T3 3D read peach and bright at the scene's 3,2 without white balance, the photos at 2,8 and 5000 K).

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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # atlas_ilhas, luz_buracos beside it

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAIDA = os.path.abspath(ARGV[0])
opc = lambda n, d=None: ARGV[ARGV.index(n) + 1] if n in ARGV else d
ORIGEM = [float(v) for v in opc("--origem").split(",")] if opc("--origem") else None
NOME = opc("--nome", os.path.splitext(os.path.basename(SAIDA))[0])
DENS = float(opc("--densidade", 160))
TRIS = int(opc("--tris", 3000))
TRI_M2 = float(opc("--tris-m2", 900))           # triangle budget per m² of a piece's surface (150 … TRIS)
FORA = ("contexto_anexo", "_exterior", "contexto_exterior", "chao_rua", "fachada_")
LUZ = "--luz" in ARGV
CLAMP_CENA = bpy.context.scene.cycles.sample_clamp_indirect     # as the scene was saved, before anything here
AMOSTRAS_LUZ = int(opc("--amostras-luz", 160))
ILHA_MAPA = float(opc("--ilha-mapa", 0.01))    # m² (10 x 10 cm): a light-map island smaller than this gets its light
                                               # per vertex (~1600 texels at 8192 for an apartment)
LARG_MAPA = float(opc("--largura-mapa", 0.03))   # m: and an island narrower than this (a strip of a few texels: door
                                               # frames, mouldings, shelf edges read as wavy mottled bands, 2026-12-15)
TEX_MAX = int(opc("--tex-max", 512))
ATLAS_MAX = int(opc("--atlas-max", 2048))
# the plain wall and ceiling finishes (plaster, lime, the accent wall) take half of a flat's baked area and show almost
# no detail: an atlas of their own at --densidade-lisa, so the furniture, floors and fronts keep the big one (T3,
# 2026-12-14: one 4096 atlas for 928 m² gave 70 px/m, the wood grain and the fabrics read as smudges up close)
LISO = opc("--atlas-liso", r"parede|teto|tecto|cal_|estuque|reboco|destaque")
DENS_LISO = float(opc("--densidade-lisa", 100))
QUALIDADE = int(opc("--qualidade", 80))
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
    if o.type in (("CAMERA", "LIGHT_PROBE") if LUZ else ("LIGHT", "CAMERA", "LIGHT_PROBE")):
        bpy.data.objects.remove(o, do_unlink=True)
objs = escolhidos()
deitar = [o for o in CENA.objects if o not in objs and o.type != "EMPTY"]
if LUZ:      # the light bake needs the lights and the context (backdrops, annexes, garden): they stay, not exported
    deitar = [o for o in deitar if o.type != "LIGHT" and o.hide_render]
    for o in CENA.objects:
        if o not in objs and o not in deitar:
            o["_contexto"] = 1
for o in deitar:
    bpy.data.objects.remove(o, do_unlink=True)
virar = 0             # ceilings face down and floors up: the bake gathers light on the side the normal points to, the
for o in objs:        # render shades either side. The T3 ceilings (one face each, normal up) baked the sky above them and
    nome = o.name.lower()    # came out blown white (2026-12-11)
    sinal = -1 if nome.startswith(("teto", "tecto")) else 1 if nome.startswith(("chao", "pavimento", "piso")) else 0
    if not sinal or o.type != "MESH" or o.dimensions.z > 0.02:      # a plane only: a slab's top faces up rightly
        continue
    rot = o.matrix_world.to_3x3()
    maus = [f.index for f in o.data.polygons if (rot @ f.normal).z * sinal < -0.5]
    if not maus:
        continue
    if o.data.users > 1:
        o.data = o.data.copy()
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.faces.ensure_lookup_table()
    bmesh.ops.reverse_faces(bm, faces=[bm.faces[i] for i in maus], flip_multires=True)
    bm.to_mesh(o.data)
    bm.free()
    virar += len(maus)
if virar:
    log("tetos / pavimentos virados para dentro da casa:", virar, "faces")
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
curvas = {o.name for o in objs if o.type != "MESH"}
bpy.ops.object.convert(target="MESH")            # modifiers applied, curves to meshes, single users
objs = [o for o in bpy.context.selected_objects if o.type == "MESH"]
virados = 0
for o in objs:                                   # a curve's fill comes out facing down: the light bake reads its underside
    if o.name not in curvas or not o.data.polygons:   # (black: the T1 shower base, 2026-12-11) and the web culls its top
        continue
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if o.dimensions.z < 0.002 and sum(f.normal.z * f.calc_area() for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)   # a flat fill: up
    bm.to_mesh(o.data)
    bm.free()
    virados += 1
log("curvas com as normais acertadas:", virados)
ativo(objs)
bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
if LUZ:                                          # lights in lamps, context under empties: keep where they are
    for o in CENA.objects:
        if o.parent is not None and o.get("_contexto"):
            mw = o.matrix_world.copy()
            o.parent = None
            o.matrix_world = mw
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
        # only a bare image goes to the page as it is: a tint, remap or colour correction on it is part of the colour
        # and the bare image drops it (the designed terracotta and sand vases came out as the scans' white, 2026-12-15)
        if any(n.type not in ("TEX_IMAGE", "UVMAP", "FRAME", "NORMAL_MAP") for n in nos):
            return "cozer"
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


def deixa_luz(m):
    """A material light goes through as it is drawn (paper and linen shades, opal glass, voile): the tidy below turns it
    into an opaque Principled."""
    if not m.use_nodes:
        return False
    ns = m.node_tree.nodes
    if any(n.type in ("BSDF_TRANSLUCENT", "BSDF_TRANSPARENT") for n in ns):
        return True
    b = principled(m)
    if b is None:
        return False
    t, sss = b.inputs["Transmission Weight"], b.inputs["Subsurface Weight"]
    return t.is_linked or 0.05 < t.default_value < 0.5 or sss.is_linked or sss.default_value > 0.05


# the light bake sees these as the 360° photos do: a copy of each as drawn, put back in its slots only while the light
# is baked. Made opaque, the rice-paper pendant shut its 30 W lamp in and the T3 hall came out at 0.6 of its photo; the
# linen shades held back 54-70 % of their lamps, the opal glass 98 % of the T2 island pendants (2026-12-15)
LUZ_ORIG = {m: m.copy() for m in mats if deixa_luz(m)} if LUZ else {}
for m, c in LUZ_ORIG.items():
    c.name = m.name + "_luz_orig"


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
    if max(img.size) > TEX_MAX:                    # the scans' 2-4K maps (512 px: the old light page)
        k = TEX_MAX / max(img.size)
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
    objs = [o for o in CENA.objects if o.type == "MESH" and not o.get("_contexto")]


def usados(o):
    n = len(o.material_slots)
    return {o.material_slots[p.material_index].material for p in o.data.polygons if p.material_index < n}


IMPLICITO = {"TEX_NOISE", "TEX_VORONOI", "TEX_WAVE", "TEX_MAGIC", "TEX_GRADIENT", "TEX_BRICK", "TEX_CHECKER",
             "TEX_MUSGRAVE", "TEX_GABOR"}         # Cycles feeds their empty Vector input the Generated coordinates


def coords_proprias(obs, mats):
    """The bake joins the pieces into ONE object first, and a material read on its Object (or Generated) coordinates
    then draws as if every piece stood in that object's frame: nearly all the procedural ones (57 in the T3: walnut planks
    from Object Y, fabrics, floors, rugs) — the T3 dining table's planks ran across it, coarse and striped, against the
    photo's smooth walnut (2026-12-15). Each piece's own coordinates go with its vertices (dc_obj, dc_gen) and the
    materials read them back."""
    for o in obs:
        me = o.data
        if "dc_obj" in me.attributes:
            continue
        n = len(me.vertices)
        co = [0.0] * (3 * n)
        me.vertices.foreach_get("co", co)
        me.attributes.new("dc_obj", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", co)
        L, S = me.texspace_location, [v or 1.0 for v in me.texspace_size]
        me.attributes.new("dc_gen", "FLOAT_VECTOR", "POINT").data.foreach_set(
            "vector", [(c - L[i % 3]) / S[i % 3] * 0.5 + 0.5 for i, c in enumerate(co)])

    def atributo(nt, nome, sitio):
        a = nt.nodes.new("ShaderNodeAttribute")
        a.attribute_type, a.attribute_name, a.location = "GEOMETRY", nome, sitio
        return a.outputs["Vector"]

    copias = {}

    def trocar(nt):
        mudou = False
        for n in list(nt.nodes):
            if n.type == "TEX_COORD" and n.object is None:
                for saida, nome in (("Object", "dc_obj"), ("Generated", "dc_gen")):
                    ls = list(n.outputs[saida].links)
                    if ls:
                        v = atributo(nt, nome, n.location)
                        for l in ls:
                            nt.links.new(v, l.to_socket)
                        mudou = True
            elif n.type in IMPLICITO and "Vector" in n.inputs and not n.inputs["Vector"].is_linked:
                nt.links.new(atributo(nt, "dc_gen", n.location), n.inputs["Vector"])
                mudou = True
            elif n.type == "GROUP" and n.node_tree:    # a copy: the group may serve materials left as they are
                if n.node_tree.name not in copias:
                    c = n.node_tree.copy()
                    if trocar(c):
                        copias[n.node_tree.name] = c
                    else:
                        copias[n.node_tree.name] = None
                        bpy.data.node_groups.remove(c)
                if copias[n.node_tree.name] is not None:
                    n.node_tree = copias[n.node_tree.name]
                    mudou = True
        return mudou
    feitos = [m.name for m in mats if m.use_nodes and trocar(m.node_tree)]
    log(f"coordenadas próprias de cada peça (antes de juntar): {len(feitos)} materiais")


def sem_coords(obs):
    for o in obs:
        for nome in ("dc_obj", "dc_gen"):
            a = o.data.attributes.get(nome)
            if a is not None:
                o.data.attributes.remove(a)


alvo = [o for o in objs if usados(o) & set(cozer)]
if alvo:
    import re
    eliso = {m: bool(LISO) and re.search(LISO, m.name, re.I) is not None for m in cozer}
    area = {"det": 0.0, "liso": 0.0}
    for o in alvo:
        mw = o.matrix_world
        idx = {i: ("liso" if eliso[s.material] else "det") for i, s in enumerate(o.material_slots) if s.material in cozer}
        bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(mw)
        for f in bm.faces:
            if f.material_index in idx:
                area[idx[f.material_index]] += f.calc_area()
        bm.free()
    TAM = {}
    for k, dens in (("det", DENS), ("liso", min(DENS, DENS_LISO))):
        if area[k] > 0:
            N = 1024
            while N < ATLAS_MAX and N < math.sqrt(area[k]) * dens * 1.25:
                N *= 2
            TAM[k] = N
            log(f"atlas {k} {N}px, {area[k]:.1f} m² (" + ", ".join(sorted(m.name for m in cozer if eliso[m] == (k == "liso")))[:300] + ")")
    for o in alvo:
        uv = o.data.uv_layers
        render = next((l for l in uv if l.active_render), None)
        nova = uv.new(name="bake")
        uv.active = nova
        if render:
            render.active_render = True
        else:
            nova.active_render = True
    coords_proprias(alvo, cozer)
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
    bpy.context.tool_settings.mesh_select_mode = (False, False, True)
    for k, N in TAM.items():                       # each atlas its own unwrap and pack (the faces of its materials)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="DESELECT")
        for o in alvo:
            bm = bmesh.from_edit_mesh(o.data)
            ns = len(o.material_slots)
            for f in bm.faces:
                mat = o.material_slots[f.material_index].material if f.material_index < ns else None
                if (k == "liso") == eliso.get(mat, False):
                    f.select_set(True)
            bm.select_flush_mode()
            bmesh.update_edit_mesh(o.data)
        bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0, area_weight=0.0, scale_to_bounds=False)
        bpy.ops.uv.select_all(action="SELECT")
        bpy.ops.uv.average_islands_scale()
        bpy.ops.uv.pack_islands(rotate=True, margin=6 / N)
        bpy.ops.object.mode_set(mode="OBJECT")
    ATLAS = {k: bpy.data.images.new(f"atlas_{NOME}" + ("" if k == "det" else "_liso"), N, N, alpha=False)
             for k, N in TAM.items()}
    for atlas in ATLAS.values():                   # a colour no material has: what the bake leaves of it is empty
        atlas.generated_color = (1.0, 0.0, 1.0, 1.0)
    for m in cozer:
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = ATLAS["liso" if eliso[m] else "det"]
        m.node_tree.nodes.active = t
    for m in {s.material for o in alvo for s in o.material_slots if s.material} - set(cozer):
        if m.use_nodes:                            # Cycles wants a target in every material of a baked object
            t = m.node_tree.nodes.new("ShaderNodeTexImage")   # (left unconnected: the plain colour still exports)
            t.image = ATLAS.get("det") or next(iter(ATLAS.values()))
            m.node_tree.nodes.active = t
    gpu()
    CENA.render.engine = "CYCLES"
    CENA.cycles.samples = 4
    CENA.render.bake.margin = 6
    ativo(alvo)
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, margin=6, use_clear=False, target="IMAGE_TEXTURES")
    sem_coords(alvo)
    # faces smaller than a texel (bevels, piping, rims) got no texel and would sample the empty atlas as black lines
    # and triangles along the edges (T2, 2026-12-15): painted with their neighbours' colour, the rest of the empty
    # atlas filled from the islands (atlas_ilhas.py)
    def pintar_atlas():                          # a function: its names stay out of the module
        import numpy as np
        from atlas_ilhas import pintar, triangulos
        faces_atlas = triangulos(alvo, {m: ("liso" if eliso[m] else "det") for m in cozer}, uv_nome="bake")
        for k, atlas in ATLAS.items():
            w, h = atlas.size
            px = np.empty(w * h * 4, dtype=np.float32)
            atlas.pixels.foreach_get(px)
            px = px.reshape(h, w, 4)
            fundo = (px[..., 0] > 0.99) & (px[..., 1] < 0.01) & (px[..., 2] > 0.99)
            if k in faces_atlas:
                feitas, pint, n = pintar(px, fundo, *faces_atlas[k], escuro=None)
            else:
                from luz_buracos import preencher
                feitas, pint, n = 0, 0, preencher(px, fundo)
            px[..., 3] = 1
            atlas.pixels.foreach_set(px.ravel())
            atlas.update()
            log(f"atlas {k}: {feitas} faces abaixo de um texel pintadas ({pint} texels), {n} texels vazios preenchidos")
            del px
    pintar_atlas()
    for k, atlas in ATLAS.items():
        caminho = os.path.splitext(SAIDA)[0] + ("_atlas.jpg" if k == "det" else "_atlas_liso.jpg")
        atlas.filepath_raw = caminho
        atlas.file_format = "JPEG"
        CENA.render.image_settings.quality = max(88, QUALIDADE)
        atlas.save()
        log("atlas cozido:", caminho)
    for m in cozer:
        b0 = principled(m)

        def ligar(nt, b, atlas=ATLAS["liso" if eliso[m] else "det"]):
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
# --luz: ONE light map cannot hold a furnished apartment — 227 000 triangles cut into ~38 000 islands, the chairs, sofas,
# books and legs got a few texels each and read as black and white patches (T3, 2026-12-14). The light map keeps the big
# islands (walls, floors, table tops, cabinet fronts: where light pools and shadows must be sharp); the faces of the small
# islands (bevels, edges, legs) and the pieces made mostly of them (sofas, chairs, cushions, books) get the Cycles light
# per face corner instead (COLOR_0): no islands, no gaps. Decided per island of the light map's own unwrap: by piece (the
# mean triangle) took the walls too, cut into small faces by their openings, and they lost the lamps' light; by face size
# it took the oval table top, a fan of thin triangles, and drew it in streaks (tests 2 and 3, 2026-12-14).
def ilhas_uv(me, uv):
    """The UV islands of mesh `me` on layer `uv`: one label per polygon (faces joined by an edge whose two ends have the
    same UVs on both sides), by union-find in numpy (a few million faces)."""
    import numpy as np
    n, F = len(me.loops), len(me.polygons)
    v = np.empty(n, dtype=np.int64); me.loops.foreach_get("vertex_index", v)
    co = np.empty(n * 2, dtype=np.float32); uv.data.foreach_get("uv", co)
    co = co.view(np.int32).reshape(n, 2).astype(np.int64)
    ini = np.empty(F, dtype=np.int64); me.polygons.foreach_get("loop_start", ini)
    tot = np.empty(F, dtype=np.int64); me.polygons.foreach_get("loop_total", tot)
    ordem = np.argsort(ini)
    pid = np.repeat(ordem, tot[ordem])[:n]
    idx = np.arange(n)
    st = ini[pid]
    nx = st + (idx - st + 1) % tot[pid]
    a_menor = v <= v[nx]                         # the edge as (low vertex, its UV, high vertex, its UV)
    va, vb = np.where(a_menor, v, v[nx]), np.where(a_menor, v[nx], v)
    ua, ub = np.where(a_menor[:, None], co, co[nx]), np.where(a_menor[:, None], co[nx], co)
    _, gid = np.unique(np.column_stack([va, vb, ua, ub]), axis=0, return_inverse=True)
    gid = gid.ravel()
    o = np.argsort(gid, kind="stable")
    g, pp = gid[o], pid[o]
    mesmo = g[1:] == g[:-1]
    a, b = pp[:-1][mesmo], pp[1:][mesmo]
    lab = np.arange(F)
    while True:
        la, lb = lab[a], lab[b]
        m = np.minimum(la, lb)
        novo = lab.copy()
        np.minimum.at(novo, la, m)
        np.minimum.at(novo, lb, m)
        while True:
            nn = novo[novo]
            if (nn == novo).all():
                break
            novo = nn
        if (novo == lab).all():
            return lab
        lab = novo


def separar_miudas(j):
    """The faces of j (the joined interior) in small islands of the light map's unwrap — and the whole pieces made mostly
    of them — into an object of their own, mob_<nome>, lit per vertex. 'lm_peca' (face attribute) says each face's piece."""
    import numpy as np
    ativo([j])
    if j.data.users > 1:
        j.data = j.data.copy()
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)   # areas in m²
    me = j.data
    F = len(me.polygons)
    tmp = me.uv_layers.new(name="_ilhas")
    me.uv_layers.active = tmp
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0, area_weight=0.0, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    lab = ilhas_uv(me, me.uv_layers["_ilhas"])
    me.uv_layers.remove(me.uv_layers["_ilhas"])
    ar = np.empty(F, dtype=np.float64); me.polygons.foreach_get("area", ar)
    area_ilha = np.bincount(lab, ar, F)
    peq = area_ilha[lab] < ILHA_MAPA
    # each island's width: its area over its length along its main axis (the island's corners, principal component)
    u, ilha = np.unique(lab, return_inverse=True)
    ilha, M = ilha.ravel(), len(u)
    n = len(me.loops)
    vi = np.empty(n, dtype=np.int64); me.loops.foreach_get("vertex_index", vi)
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    ini = np.empty(F, dtype=np.int64); me.polygons.foreach_get("loop_start", ini)
    tot = np.empty(F, dtype=np.int64); me.polygons.foreach_get("loop_total", tot)
    ordem = np.argsort(ini)
    il = ilha[np.repeat(ordem, tot[ordem])[:n]]
    pts = co[vi]
    cnt = np.maximum(np.bincount(il, minlength=M), 1).astype(np.float64)
    med = np.stack([np.bincount(il, pts[:, k], M) for k in range(3)], 1) / cnt[:, None]
    d = pts - med[il]
    cov = np.empty((M, 3, 3))
    for a in range(3):
        for b in range(a, 3):
            cov[:, a, b] = cov[:, b, a] = np.bincount(il, d[:, a] * d[:, b], M) / cnt
    eixo = np.linalg.eigh(cov)[1][:, :, 2]
    pr = (d * eixo[il]).sum(1)
    lo = np.full(M, np.inf); np.minimum.at(lo, il, pr)
    hi = np.full(M, -np.inf); np.maximum.at(hi, il, pr)
    larg = area_ilha[u] / np.maximum(hi - lo, 1e-6)
    fino = (larg < LARG_MAPA)[ilha] & ~peq
    log(f"luz: {int(fino.sum())} faces em ilhas com menos de {LARG_MAPA * 100:.0f} cm de largura -> luz por vértice")
    peq |= fino
    at = me.attributes.get("lm_peca")
    if at is not None:                           # a piece mostly in small islands goes whole: no seam on it
        pc = np.empty(F, dtype=np.int32); at.data.foreach_get("value", pc)
        P = int(pc.max()) + 1
        frac = np.bincount(pc, ar * peq, P) / np.maximum(np.bincount(pc, ar, P), 1e-12)
        peq |= frac[pc] > 0.5
        me.attributes.remove(at)
    log(f"luz: {len(np.unique(lab))} ilhas; {int(peq.sum())} de {F} faces em ilhas < {ILHA_MAPA} m² -> luz por vértice")
    if not peq.any():
        return None
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.context.tool_settings.mesh_select_mode = (False, False, True)
    bpy.ops.mesh.select_all(action="DESELECT")
    bm = bmesh.from_edit_mesh(me)
    bm.faces.ensure_lookup_table()
    for i in np.flatnonzero(peq):
        bm.faces[int(i)].select_set(True)
    bmesh.update_edit_mesh(me)
    bpy.ops.mesh.separate(type="SELECTED")
    bpy.ops.object.mode_set(mode="OBJECT")
    novo = next(o for o in bpy.context.selected_objects if o is not j)
    novo.name = f"mob_{NOME}"
    if "lm_peca" in novo.data.attributes:
        novo.data.attributes.remove(novo.data.attributes["lm_peca"])
    log("luz: mapa para", tris(j), "triângulos;", tris(novo), "triângulos com luz por vértice")
    return novo


MIUDAS = LUZ and "--so-mapa" not in ARGV
if MIUDAS:
    for k, o in enumerate(x for x in resto if x.type == "MESH"):
        at = o.data.attributes.get("lm_peca") or o.data.attributes.new("lm_peca", "INT", "FACE")
        at.data.foreach_set("value", [k] * len(o.data.polygons))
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
    if MIUDAS and nome.startswith("int_"):
        mob = separar_miudas(j)
        if mob is not None:
            final.append(mob)


def _sem_ruido(img, n):
    """OIDN on the baked map (the compositor's Denoise node in a scene of its own); None when it cannot run."""
    import numpy as np
    try:
        sc = bpy.data.scenes.new("_sem_ruido")
        sc.render.resolution_x = sc.render.resolution_y = n
        sc.render.resolution_percentage = 100
        sc.render.engine = "CYCLES"
        sc.cycles.samples = 1
        cam = bpy.data.objects.new("_cam", bpy.data.cameras.new("_cam"))
        sc.collection.objects.link(cam)
        sc.camera = cam
        if hasattr(sc, "compositing_node_group"):            # Blender 5
            nt = bpy.data.node_groups.new("_sem_ruido", "CompositorNodeTree")
            sc.compositing_node_group = nt
            nt.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
            out = nt.nodes.new("NodeGroupOutput")
        else:                                                   # Blender 4
            sc.use_nodes = True
            nt = sc.node_tree
            for nd in list(nt.nodes):
                nt.nodes.remove(nd)
            out = nt.nodes.new("CompositorNodeComposite")
        ni, dn = nt.nodes.new("CompositorNodeImage"), nt.nodes.new("CompositorNodeDenoise")
        ni.image = img
        nt.links.new(ni.outputs[0], dn.inputs[0])
        nt.links.new(dn.outputs[0], out.inputs[0])
        sc.render.image_settings.file_format = "OPEN_EXR"
        sc.render.filepath = os.path.splitext(SAIDA)[0] + "_sem_ruido.exr"
        bpy.ops.render.render(write_still=True, scene=sc.name)
        res = bpy.data.images.load(sc.render.filepath)
        px = np.array(res.pixels[:], dtype=np.float32).reshape(n, n, 4)[..., :3].copy()
        bpy.data.images.remove(res)
        os.remove(sc.render.filepath)
        bpy.data.scenes.remove(sc)
        return np.clip(px, 0, None)
    except Exception as e:      # noqa: BLE001
        log("sem OIDN no mapa de luz:", e)
        return None


def _tampas(obs, px, n):
    """Tops that touch the ceiling (wardrobes, tall units) bake black — they face the slab a few cm away — but the page
    hides the ceilings and looks down on them, so they read as holes (2026-12-09): give them the median light of the
    lit floor (the up-facing faces at the floor, leaving out what furniture covers), drawn into their islands on 'lm'
    with a 2 px apron over the bake margin.
    Returns how many faces were filled."""
    import bmesh
    import numpy as np
    from mathutils.bvhtree import BVHTree
    tetos = []
    for o in obs:                                # the ceilings in world space
        if o.name.startswith("teto"):
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bm.transform(o.matrix_world)
            tetos.append(BVHTree.FromBMesh(bm))
            bm.free()
    if not tetos:
        return 0
    cima, chao = [], []
    for o in obs:
        if o.name.startswith("teto"):
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        bm.normal_update()                       # transform() moves the vertices only: a joined object can be rotated
        uv = bm.loops.layers.uv.get("lm")
        for f in bm.faces:
            if f.normal.z < 0.9 or uv is None:
                continue
            c = f.calc_center_median()
            tri = [[lp[uv].uv.copy() for lp in (f.loops[0], f.loops[i], f.loops[i + 1])] for i in range(1, len(f.loops) - 1)]
            if c.z < 0.05:
                chao += tri
            elif any(t.ray_cast(c + Vector((0, 0, 0.001)), Vector((0, 0, 1)), 0.15)[0] is not None for t in tetos):
                cima += tri
        bm.free()
    if not cima or not chao:
        return 0

    def pixels(tri, apron):
        a, b, c = (np.array([p.x * n - 0.5, p.y * n - 0.5]) for p in tri)
        x0, y0 = np.floor(np.minimum(np.minimum(a, b), c) - apron).astype(int)
        x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c) + apron).astype(int)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, n - 1), min(y1, n - 1)
        if x1 < x0 or y1 < y0:
            return None
        X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(area) < 1e-9:
            return None
        s = 1.0 if area > 0 else -1.0
        dentro = np.ones_like(X, dtype=bool)
        for p, q in ((a, b), (b, c), (c, a)):
            e = q - p
            d = s * (e[0] * (Y - p[1]) - e[1] * (X - p[0])) / max(np.hypot(*e), 1e-9)
            dentro &= d >= -apron
        return Y[dentro], X[dentro]

    amostra = [px[r] for r in (pixels(t, 0.0) for t in chao) if r is not None and len(r[0])]
    if not amostra:
        return 0
    amostra = np.concatenate(amostra)
    lum = amostra.mean(axis=1)                   # the floor under the bed, the rug and the wardrobes is black (more
    ref = np.median(amostra[lum > 0.25 * np.percentile(lum, 90)], axis=0)   # than half of a small bedroom): lit floor only
    for t in cima:
        r = pixels(t, 2.0)
        if r is not None:
            px[r] = ref
    return len(cima)


def cozer_luz(obs):
    """The Cycles light of the scene (diffuse direct + indirect, no colour) into one lightmap on UV 'lm' (TEXCOORD_1)
    shared by `obs` (the interior and its ceiling), as casa_blender.gravar_luz does for the client houses."""
    import json
    import time
    import numpy as np
    area = 0.0
    for o in obs:
        uv = o.data.uv_layers
        if not len(uv):                          # 'lm' must be the second map: TEXCOORD_1
            uv.new(name="UVMap")
        uv.active = uv.new(name="lm")
        area += area_m2(o)
    N = int(opc("--tam-luz", 0)) or (2048 if area < 140 else 4096)
    ativo(obs)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0, area_weight=0.0, scale_to_bounds=False)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, margin=5 / N)
    bpy.ops.object.mode_set(mode="OBJECT")
    img = bpy.data.images.new(f"lm_{NOME}", N, N, alpha=False, float_buffer=True)
    nos = []
    for m in {s.material for o in obs for s in o.material_slots if s.material}:
        m.use_nodes = True
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = img
        m.node_tree.nodes.active = t
        nos.append((m, t))
    gpu()
    CENA.render.engine = "CYCLES"
    CENA.cycles.samples = AMOSTRAS_LUZ
    CENA.cycles.use_denoising = False
    # the scene's own clamp, as its 360° photos: 1.0 cut the light a lamp throws off the inside of its shade (T3 lit by
    # lamps at dusk came out black, 2026-12-11); OIDN takes the specks the glass makes. 0 (no clamp) -> 10
    CENA.cycles.sample_clamp_indirect = float(opc("--clamp-luz", 0)) or CLAMP_CENA or 10.0
    CENA.cycles.max_bounces = 6
    t0 = time.time()
    ativo(obs)
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, uv_layer="lm", margin=8,
                        margin_type="EXTEND", use_clear=True, target="IMAGE_TEXTURES")
    # texels whose centre lies inside a neighbouring piece (cushion against cushion, a frame set into the wall) bake
    # black and read as black specks and lines along the edges (T2, 2026-12-15): the ones near light or in a thin black
    # strip are refilled from the lit texels around them, a face with no lit texel at all takes the light of the nearest
    # lit corner of its material in 3D; metals, glass and lamps (no diffuse light) and a material black on most of its
    # faces (a matte black shower head) stay as baked; the empty map is never touched (luz_buracos.py, atlas_ilhas.py)
    from luz_buracos import buracos_cru, caixas, cobertura, preencher
    from atlas_ilhas import pintar, triangulos
    cru = np.empty(N * N * 4, dtype=np.float32)
    img.pixels.foreach_get(cru)
    cru = cru.reshape(N, N, 4)
    try:                                         # the raw bake on disk at once (2026-12-17: with no graphics card the
        import tempfile                          # OIDN step crashed Blender and a 2,7 h bake, only in memory, was lost)
        f_cru = os.path.join(tempfile.gettempdir(), f"{NOME}_lm_cru.npy")
        np.save(f_cru, cru[..., :3].astype(np.float16))
        log("luz crua gravada:", f_cru)
    except Exception as e:  # noqa: BLE001
        log("luz crua não gravada:", e)
    quais = {}
    for o in obs:
        for sl in o.material_slots:
            m = sl.material
            b = principled(m) if m else None
            if m is not None:
                quais[m] = "sd" if b is not None and (valor(b, "Metallic", 0) > 0.5
                                                       or valor(b, "Transmission Weight", 0) > 0.1
                                                       or valor(b, "Emission Strength", 0) > 0.01) else "pecas"
    t_lm = triangulos(obs, quais, uv_nome="lm")
    guarda = caixas(t_lm["sd"][0], N, N) if "sd" in t_lm else np.zeros((N, N), dtype=bool)
    cobre = cobertura(np.concatenate([t_lm[k][0] for k in t_lm]), N, N)
    escuro, furos = buracos_cru(cru, cobre=cobre)
    furos &= ~guarda
    preencher(cru, furos, cobre & ~escuro & ~guarda)
    preto = cobre & ~guarda & escuro & ~furos
    lum = cru[..., :3].mean(axis=2)
    ref = float(np.percentile(lum[lum > 0], 99.7)) if (lum > 0).any() else 1.0
    del lum
    feitas = pint = 0
    if "pecas" in t_lm and preto.any():
        feitas, pint, _ = pintar(cru, preto, *t_lm["pecas"], escuro=3e-3 * ref, fonte=cobre & ~guarda & ~preto)
    img.pixels.foreach_set(cru.ravel())
    img.update()
    del cru, guarda, cobre, preto
    log(f"luz: {int(furos.sum())} texels pretos junto a texels com luz preenchidos; {feitas} faces sem luz nenhuma "
        f"pintadas do 3D ({pint} texels)")
    px = _sem_ruido(img, N)
    if px is None:
        px = np.array(img.pixels[:], dtype=np.float32).reshape(N, N, 4)[..., :3]
        for _ in range(2):
            px = (px + np.roll(px, 1, 0) + np.roll(px, -1, 0) + np.roll(px, 1, 1) + np.roll(px, -1, 1)) / 5
    log("tampas junto ao teto preenchidas:", _tampas(obs, px, N), "triângulos")
    K = float(np.percentile(px, 99.7)) or 1.0
    pretos = {}                                  # the gate: a diffuse material whose light came out black (faces turned
                                                 # down, buried in a wall, a sub-pixel island), by AREA, sampled at each
    for o in obs:                                # face's UV centre (its corners sit on the island's edge)
        uv = o.data.uv_layers.get("lm")
        if uv is None or not o.data.polygons:
            continue
        co = np.empty(len(uv.data) * 2, dtype=np.float32)
        uv.data.foreach_get("uv", co)
        co = co.reshape(-1, 2)
        n = len(o.data.polygons)
        ini = np.empty(n, dtype=np.int64); o.data.polygons.foreach_get("loop_start", ini)
        tot = np.empty(n, dtype=np.int64); o.data.polygons.foreach_get("loop_total", tot)
        mi = np.empty(n, dtype=np.int32); o.data.polygons.foreach_get("material_index", mi)
        ar = np.empty(n, dtype=np.float32); o.data.polygons.foreach_get("area", ar)
        ordem = np.argsort(ini)                  # loops run polygon after polygon: each loop's polygon, then the centres
        pid = np.repeat(ordem, tot[ordem])[:len(co)]
        cen = np.stack([np.bincount(pid, co[:, 0], n), np.bincount(pid, co[:, 1], n)], axis=1) / np.maximum(tot, 1)[:, None]
        ix = np.clip((cen[:, 0] * N).astype(int), 0, N - 1)
        iy = np.clip((cen[:, 1] * N).astype(int), 0, N - 1)
        escuro_f = escuro[iy, ix]                # black in the raw bake (the contact lines refilled since)
        for k, sl in enumerate(o.material_slots):
            m = sl.material
            b = principled(m) if m else None
            if (b is None or m.name.startswith(("parede_plano", "maquete_")) or valor(b, "Metallic", 0) > 0.5
                    or valor(b, "Transmission Weight", 0) > 0.1 or valor(b, "Emission Strength", 0) > 0.01):
                continue
            sel = mi == k
            if sel.any():
                t = pretos.setdefault(m.name, [0.0, 0.0])
                t[0] += float(ar[sel & escuro_f].sum()); t[1] += float(ar[sel].sum())
    # whole pieces only (> 90 % of the area): floors under rugs, beds and wardrobes are rightly dark in part
    maus = sorted(((a / b, n) for n, (a, b) in pretos.items() if b > 1e-4 and a / b > 0.9), reverse=True)
    log("LUZ PRETA em", len(maus), "materiais:", ", ".join(f"{n} {f:.0%}" for f, n in maus[:25]))
    x = np.clip(px / K, 0, 1)
    enc = np.where(x <= 0.0031308, 12.92 * x, 1.055 * np.power(x, 1 / 2.4) - 0.055)
    out = bpy.data.images.new(f"lm_{NOME}_8", N, N, alpha=False)
    rgba = np.ones((N, N, 4), dtype=np.float32)
    rgba[..., :3] = enc
    out.pixels.foreach_set(rgba.ravel())
    out.filepath_raw = os.path.splitext(SAIDA)[0] + "_lm.jpg"
    out.file_format = "JPEG"
    CENA.render.image_settings.quality = max(88, QUALIDADE)
    out.save()
    for m, t in nos:
        m.node_tree.nodes.remove(t)
    for o in obs:
        o.data.uv_layers.active = o.data.uv_layers[0]
        o.data.uv_layers[0].active_render = True
    expo = float(opc("--exposicao", CENA.view_settings.exposure))   # the photos' own when given (fotos_360.py AJUSTES)
    info = {"K": round(K, 5), "tam": N, "exposicao": round(expo, 3),
            "look": CENA.view_settings.look}       # the page follows the AgX look's contrast too (2026-12-11)
    temp = opc("--temperatura", None)
    if temp:
        info["temperatura"] = float(temp)
        info["wb"] = matriz_wb(float(temp))
        log("balanço de brancos", temp, "K:", info["wb"])
    json.dump(info, open(os.path.splitext(SAIDA)[0] + "_luz.json", "w"))
    log(f"luz cozida {N}px, {AMOSTRAS_LUZ} amostras, K {K:.4f}, {time.time() - t0:.0f} s ->", out.filepath_raw)
    return K


def matriz_wb(temp):
    """Blender's view white balance (temperature, tint 0) as a 3 x 3 matrix on linear Rec.709, rows: measured on four
    pixels saved through the Standard view (a grey and a grey plus each primary), so the page can apply exactly what
    the photos got before its AgX (it is not a per-channel gain: 5000 K takes 12 % of green out of red)."""
    import tempfile
    sc = bpy.data.scenes.new("_wb")
    vs = sc.view_settings
    sc.display_settings.display_device = "sRGB"
    vs.view_transform, vs.look, vs.exposure, vs.gamma, vs.use_curve_mapping = "Standard", "None", 0.0, 1.0, False
    vs.use_white_balance = True
    vs.white_balance_temperature, vs.white_balance_tint = temp, 0.0
    base = [(0.1, 0.1, 0.1), (0.3, 0.1, 0.1), (0.1, 0.3, 0.1), (0.1, 0.1, 0.3)]
    im = bpy.data.images.new("_wb", 4, 1, float_buffer=True, alpha=False)
    im.pixels = [v for c in base for v in (*c, 1.0)]
    st = sc.render.image_settings
    st.file_format, st.color_depth, st.color_mode = "PNG", "16", "RGB"
    f = os.path.join(tempfile.gettempdir(), f"_wb_{os.getpid()}.png")
    im.save_render(f, scene=sc)
    r = bpy.data.images.load(f)
    r.colorspace_settings.name = "Non-Color"
    px = list(r.pixels)
    lin = [[(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in px[i * 4:i * 4 + 3]] for i in range(4)]
    for d in (im, r):
        bpy.data.images.remove(d)
    bpy.data.scenes.remove(sc)
    os.remove(f)
    return [[round((lin[j + 1][i] - lin[0][i]) / 0.2, 5) for j in range(3)] for i in range(3)]


def cozer_vertices(obs, K):
    """The same Cycles light (diffuse direct + indirect, no colour) per face corner into the colour attribute 'luz' of the
    dense / small pieces, as value / K (0..1, linear, 16 bits in the GLB): the page draws colour x luz x K, as the map."""
    import time
    import numpy as np
    t0 = time.time()

    def cantos(me):
        ca = me.color_attributes.get("luz") or me.color_attributes.new("luz", "FLOAT_COLOR", "CORNER")
        me.color_attributes.active_color = ca
        try:
            me.color_attributes.render_color_index = me.color_attributes.active_color_index
        except (AttributeError, TypeError):
            pass

    # Cycles bakes a corner AT its vertex, where the piece touches its neighbours (seams, piping, a picture under its frame,
    # tiles at the grout): those corners came out black and showed as dark spots on the chairs and black paintings (T3,
    # 2026-12-14). Each corner is baked instead on a copy built corner by corner (corner i of the copy is corner i of the
    # piece): faces apart, each corner pulled halfway to its face's centre and 2 mm off the surface; the copy casts no
    # shadow and is seen by no ray, the real pieces still cast every shadow.
    amostras = []
    for o in obs:
        src = o.data
        n, F = len(src.loops), len(src.polygons)
        co = np.empty(len(src.vertices) * 3, dtype=np.float64); src.vertices.foreach_get("co", co)
        v = np.empty(n, dtype=np.int64); src.loops.foreach_get("vertex_index", v)
        ini = np.empty(F, dtype=np.int64); src.polygons.foreach_get("loop_start", ini)
        tot = np.empty(F, dtype=np.int64); src.polygons.foreach_get("loop_total", tot)
        mi = np.empty(F, dtype=np.int32); src.polygons.foreach_get("material_index", mi)
        nf = np.empty(F * 3, dtype=np.float64); src.polygons.foreach_get("normal", nf)
        ordem = np.argsort(ini)
        pid = np.repeat(ordem, tot[ordem])[:n]
        P = co.reshape(-1, 3)[v]
        C = np.stack([np.bincount(pid, P[:, j], F) for j in range(3)], axis=1) / np.maximum(tot, 1)[:, None]
        Q = P + 0.5 * (C[pid] - P) + 0.002 * nf.reshape(F, 3)[pid]
        me = bpy.data.meshes.new(o.name + "_amostra")
        me.vertices.add(n)
        me.vertices.foreach_set("co", Q.astype(np.float32).ravel())
        me.loops.add(n)
        me.loops.foreach_set("vertex_index", np.arange(n, dtype=np.int32))
        me.polygons.add(F)
        me.polygons.foreach_set("loop_start", ini[ordem].astype(np.int32))
        try:
            me.polygons.foreach_set("loop_total", tot[ordem].astype(np.int32))
        except (AttributeError, TypeError, RuntimeError):
            pass                                  # Blender 4+: the sizes follow from the starts
        me.polygons.foreach_set("material_index", mi[ordem])
        for m in src.materials:
            me.materials.append(m)
        me.update(calc_edges=True)
        uv = me.uv_layers.new(name="UVMap")         # the bake wants a UV map even for corners: the piece's own, corner for corner
        if len(src.uv_layers):
            u = np.empty(n * 2, dtype=np.float32); src.uv_layers[0].data.foreach_get("uv", u)
            uv.data.foreach_set("uv", u)
        if len(me.loops) != n or len(me.polygons) != F:
            log("luz por vértice: a cópia afastada falhou para", o.name, "— cozido nos próprios cantos")
            bpy.data.meshes.remove(me)
            cantos(src)
            amostras.append((o, o))
            continue
        t = bpy.data.objects.new(o.name + "_amostra", me)
        t.matrix_world = o.matrix_world.copy()
        CENA.collection.objects.link(t)
        for at in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_shadow", "visible_volume_scatter"):
            if hasattr(t, at):
                setattr(t, at, False)
        cantos(me)
        amostras.append((o, t))
    CENA.cycles.samples = AMOSTRAS_LUZ * 4         # a few hundred thousand corners: cheap next to the 8192 map
    tile = CENA.cycles.use_auto_tile                # the corners as one image: tiled to disk, Cycles failed reading the
    CENA.cycles.use_auto_tile = False               # tiles back (1,5 million corners, 2026-12-14)
    ativo([t for _, t in amostras])
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, target="VERTEX_COLORS", use_clear=True)
    CENA.cycles.use_auto_tile = tile
    pretos = {}
    for o, t in amostras:
        n = len(t.data.loops)
        cor = np.empty(n * 4, dtype=np.float32)
        t.data.color_attributes["luz"].data.foreach_get("color", cor)
        cor = cor.reshape(n, 4)
        if t is not o:
            me_t = t.data
            bpy.data.objects.remove(t)
            bpy.data.meshes.remove(me_t)
            cantos(o.data)
        me = o.data
        ca = me.color_attributes["luz"]
        v = np.empty(n, dtype=np.int64)
        me.loops.foreach_get("vertex_index", v)
        nr = np.empty(n * 3, dtype=np.float32)
        try:
            me.corner_normals.foreach_get("vector", nr)
        except AttributeError:
            me.calc_normals_split()
            me.loops.foreach_get("normal", nr)
        ini = np.empty(len(me.polygons), dtype=np.int64); me.polygons.foreach_get("loop_start", ini)
        tot = np.empty(len(me.polygons), dtype=np.int64); me.polygons.foreach_get("loop_total", tot)
        mi = np.empty(len(me.polygons), dtype=np.int32); me.polygons.foreach_get("material_index", mi)
        ordem = np.argsort(ini)
        pid = np.repeat(ordem, tot[ordem])[:n]
        # less noise: the corners of one vertex that face the same way (a smooth surface) share their mean, then two
        # passes of a blur along the surface — a corner's neighbours are the next corners of its own faces, so the light
        # never bleeds across a hard edge (a box's top into its side)
        chave = np.column_stack([v, np.round(nr.reshape(n, 3) * 3).astype(np.int64)])
        _, inv = np.unique(chave, axis=0, return_inverse=True)
        inv = inv.ravel()
        G = int(inv.max()) + 1
        lum0 = cor[:, :3].mean(axis=1)
        w = (lum0 > 0.02 * (np.bincount(inv, lum0, G) / np.maximum(np.bincount(inv, minlength=G), 1))[inv]).astype(np.float64)
        w[np.bincount(inv, w, G)[inv] == 0] = 1.0          # all dark: keep them
        cnt = np.bincount(inv, w, G)
        idx = np.arange(n)
        st, tt = ini[pid], tot[pid]
        ga, gb = inv, inv[st + (idx - st + 1) % tt]
        viz = np.bincount(ga, minlength=G) + np.bincount(gb, minlength=G)
        for c in range(3):
            val = np.bincount(inv, cor[:, c] * w, G) / np.maximum(cnt, 1e-9)
            for _ in range(2):
                val = 0.5 * val + 0.5 * (np.bincount(ga, val[gb], G) + np.bincount(gb, val[ga], G)) / np.maximum(viz, 1)
            cor[:, c] = val[inv]
        cor[:, :3] = np.clip(cor[:, :3] / K, 0, 1)
        cor[:, 3] = 1
        ca.data.foreach_set("color", cor.ravel())
        lum = cor[:, :3].mean(axis=1)              # the gate, as the map's: a whole piece black
        escuro = (np.bincount(pid, lum, len(me.polygons)) / np.maximum(tot, 1)) < 0.002
        for k, sl in enumerate(o.material_slots):
            m = sl.material
            b = principled(m) if m else None     # metals, glass and lamps keep their own material on the page
            if b is not None and not (valor(b, "Metallic", 0) > 0.5 or valor(b, "Transmission Weight", 0) > 0.1
                                      or valor(b, "Emission Strength", 0) > 0.01):
                sel = mi == k
                t = pretos.setdefault(sl.material.name, [0, 0])
                t[0] += int((sel & escuro).sum()); t[1] += int(sel.sum())
    maus = sorted(((a / b, n) for n, (a, b) in pretos.items() if b and a / b > 0.9), reverse=True)
    log("LUZ PRETA (vértices) em", len(maus), "materiais:", ", ".join(f"{n} {f:.0%}" for f, n in maus[:25]))
    log(f"luz por vértice: {sum(len(o.data.loops) for o in obs)} cantos, {AMOSTRAS_LUZ * 4} amostras, "
        f"{time.time() - t0:.0f} s")


def luz_como_desenhada(obs):
    """Each shade, glass and voile as drawn while the light is baked (LUZ_ORIG); returns how to undo it."""
    trocas = []
    for o in obs:
        for i, m in enumerate(o.data.materials):
            if m in LUZ_ORIG:
                o.data.materials[i] = LUZ_ORIG[m]
                trocas.append((o, i, m))
    log("luz passa como desenhada no cozimento:", len(LUZ_ORIG), "materiais:",
        ", ".join(sorted(m.name for m in LUZ_ORIG))[:400])

    def desfazer():
        for o, i, m in trocas:
            o.data.materials[i] = m
    return desfazer


def vidro_deixa_passar():
    """Clear and satin glass let the light through during the bakes (shadow rays only): the glass over a picture left its
    mount black (CQ_passe_partout, T3 2026-12-14). Returns how to undo it."""
    feitos = []
    for m in bpy.data.materials:
        b = principled(m)
        if b is None or b.inputs["Transmission Weight"].is_linked or b.inputs["Transmission Weight"].default_value < 0.5:
            continue
        nt = m.node_tree
        saida = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None) or \
            next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
        if saida is None or not saida.inputs["Surface"].links:
            continue
        src = saida.inputs["Surface"].links[0].from_socket
        lp, tr, mx = (nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeBsdfTransparent"),
                      nt.nodes.new("ShaderNodeMixShader"))
        nt.links.new(lp.outputs["Is Shadow Ray"], mx.inputs[0])
        nt.links.new(src, mx.inputs[1])
        nt.links.new(tr.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], saida.inputs["Surface"])
        feitos.append((m, src, saida, (lp, tr, mx)))
    log("vidro transparente para a luz no cozimento:", len(feitos), "materiais")

    def desfazer():
        for m, src, saida, nos in feitos:
            m.node_tree.links.new(src, saida.inputs["Surface"])
            for n in nos:
                m.node_tree.nodes.remove(n)
    return desfazer


if LUZ:
    mobs = [o for o in final if o.name.startswith("mob_")]
    desfazer_vidro = vidro_deixa_passar()
    desfazer_orig = luz_como_desenhada(final)
    K_LUZ = cozer_luz([o for o in final if o not in mobs])
    if mobs:
        cozer_vertices(mobs, K_LUZ)
    desfazer_orig()
    desfazer_vidro()
if ORIGEM:
    for o in final:
        o.location += Vector((ORIGEM[0], -ORIGEM[1], 0.0))
ativo(final)
COR = {"export_vertex_color": "ACTIVE"} if bpy.app.version >= (4, 2, 0) else {"export_colors": True}
bpy.ops.export_scene.gltf(filepath=SAIDA, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
                          **COR, export_draco_color_quantization=16,
                          export_lights=False, export_cameras=False, export_image_format="AUTO",
                          export_image_quality=QUALIDADE, export_tangents=False, export_extras=False,
                          export_draco_mesh_compression_enable="--sem-draco" not in ARGV,
                          export_draco_mesh_compression_level=6, export_draco_position_quantization=14,
                          # UVs at 16 bits: 12 snapped every UV to a 2-texel grid on the 8192 light map, so every thin piece
                          # (bevels, desk and chair edges, frames) slid off its island onto the black gaps — black lines all
                          # over (user 2026-12-14: «na secretária continua com linhas pretas»)
                          export_draco_normal_quantization=10, export_draco_texcoord_quantization=16)
log("GLB", SAIDA, f"{os.path.getsize(SAIDA) / 2**20:.1f} MiB", f"{sum(tris(o) for o in final)} triângulos")

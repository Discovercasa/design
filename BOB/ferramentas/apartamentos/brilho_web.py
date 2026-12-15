"""The gloss of each material of a scene, for the web 3D (its sheen is drawn live over the baked light).

    blender -b <cena.blend> --python ferramentas/apartamentos/brilho_web.py -- <web/<nome>_brilho.json>

Why: the light map holds the diffuse light only. In the 360° photos the lacquer door frames read white, the kitchen fronts
seen side-on pale and the walnut table shines, all from their reflection of the bright room; colour x baked light drew
them beige, dark and flat (T3, 2026-12-15). The exported GLB keeps 0,6 for any textured roughness, so the real values are
read here from the node trees: {material: [roughness, F0, coat weight, coat roughness]}, only for the glossy non-metals.
A linked socket is evaluated on its mean (image means, separate, math, map range, ramp, mix); a procedural texture
counts as 0,5; anything else leaves the material out (no sheen rather than a wrong one).
"""
import json
import sys

import bpy

SAIDA = sys.argv[sys.argv.index("--") + 1]
MEDIAS = {}


def media_img(img):
    """Mean RGBA of an image (scaled down copy)."""
    if img.name in MEDIAS:
        return MEDIAS[img.name]
    try:
        c = img.copy()
        c.scale(64, 64)
        px = list(c.pixels[:])
        bpy.data.images.remove(c)
    except Exception:
        return MEDIAS.setdefault(img.name, None)
    n = len(px) // 4
    if not n:
        return MEDIAS.setdefault(img.name, None)
    return MEDIAS.setdefault(img.name, [sum(px[i::4]) / n for i in range(4)])


def lum(c):
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def cor(sock, prof=0):
    """Mean colour [r, g, b, a] of a socket, or None."""
    if prof > 12:
        return None
    if not sock.is_linked:
        v = sock.default_value
        try:
            v = list(v)
        except TypeError:
            return [float(v)] * 3 + [1.0]
        return (v + [1.0] * 4)[:4]
    l = sock.links[0]
    n, out = l.from_node, l.from_socket.name
    t = n.type
    if t == "TEX_IMAGE" and n.image:
        m = media_img(n.image)
        if m is None:
            return None
        return [m[3]] * 3 + [1.0] if out == "Alpha" else m
    if t in ("SEPARATE_COLOR", "SEPRGB"):
        c = cor(n.inputs[0], prof + 1)
        if c is None:
            return None
        k = {"Red": 0, "Green": 1, "Blue": 2, "R": 0, "G": 1, "B": 2}.get(out)
        return None if k is None else [c[k]] * 3 + [1.0]
    if t == "VALUE":
        return [n.outputs[0].default_value] * 3 + [1.0]
    if t == "RGB":
        return list(n.outputs[0].default_value)
    if t == "RGBTOBW":
        c = cor(n.inputs[0], prof + 1)
        return None if c is None else [lum(c)] * 3 + [1.0]
    if t == "INVERT":
        f, c = val(n.inputs[0], prof + 1), cor(n.inputs[1], prof + 1)
        if f is None or c is None:
            return None
        return [x * (1 - f) + (1 - x) * f for x in c[:3]] + [1.0]
    if t == "MATH":
        a = val(n.inputs[0], prof + 1)
        b = val(n.inputs[1], prof + 1) if len(n.inputs) > 1 else None
        c = val(n.inputs[2], prof + 1) if len(n.inputs) > 2 else None
        op = n.operation
        try:
            r = {"ADD": lambda: a + b, "SUBTRACT": lambda: a - b, "MULTIPLY": lambda: a * b,
                 "DIVIDE": lambda: a / b if b else 0.0, "POWER": lambda: a ** b, "MAXIMUM": lambda: max(a, b),
                 "MINIMUM": lambda: min(a, b), "MULTIPLY_ADD": lambda: a * b + c,
                 "ABSOLUTE": lambda: abs(a)}[op]()
        except (KeyError, TypeError, ValueError, ZeroDivisionError):
            return None
        if n.use_clamp:
            r = min(max(r, 0.0), 1.0)
        return [r] * 3 + [1.0]
    if t == "MAP_RANGE":
        x = val(n.inputs["Value"], prof + 1)
        a, b = val(n.inputs["From Min"], prof + 1), val(n.inputs["From Max"], prof + 1)
        c, d = val(n.inputs["To Min"], prof + 1), val(n.inputs["To Max"], prof + 1)
        if None in (x, a, b, c, d) or a == b:
            return None
        f = (x - a) / (b - a)
        if n.clamp:
            f = min(max(f, 0.0), 1.0)
        return [c + (d - c) * f] * 3 + [1.0]
    if t == "VALTORGB":
        f = val(n.inputs[0], prof + 1)
        if f is None:
            return None
        c = list(n.color_ramp.evaluate(min(max(f, 0.0), 1.0)))
        return [c[3]] * 3 + [1.0] if out == "Alpha" else c
    if t in ("MIX", "MIX_RGB"):
        f = val(n.inputs[0], prof + 1)
        ins = [i for i in n.inputs[1:] if i.enabled]
        if f is None or len(ins) < 2:
            return None
        a, b = cor(ins[0], prof + 1), cor(ins[1], prof + 1)
        if a is None or b is None:
            return None
        bt = getattr(n, "blend_type", "MIX")
        if bt == "MULTIPLY":
            return [x * (1 - f) + x * y * f for x, y in zip(a[:3], b[:3])] + [1.0]
        if bt == "ADD":
            return [x + y * f for x, y in zip(a[:3], b[:3])] + [1.0]
        return [x * (1 - f) + y * f for x, y in zip(a[:3], b[:3])] + [1.0]
    if t in ("TEX_NOISE", "TEX_VORONOI", "TEX_WAVE", "TEX_MUSGRAVE", "TEX_MAGIC", "TEX_GRADIENT", "TEX_CHECKER",
             "TEX_WHITE_NOISE"):
        return [0.5, 0.5, 0.5, 1.0]
    if t == "REROUTE":
        return cor(n.inputs[0], prof + 1)
    return None


def val(sock, prof=0):
    c = cor(sock, prof)
    return None if c is None else lum(c) if sock.type == "RGBA" or (sock.is_linked and sock.links[0].from_socket.type == "RGBA") else c[0]


def entrada(b, *nomes):
    for n in nomes:
        if n in b.inputs:
            return b.inputs[n]
    return None


usados = [m for m in bpy.data.materials if m.users]   # every material in use: pieces inside collection instances too
                                                     # (the T3 table) are not among the scene's own objects
res, sem = {}, []
for m in sorted(usados, key=lambda m: m.name):
    b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m.use_nodes else None
    if not b:
        continue
    met = val(b.inputs["Metallic"])
    tra = val(entrada(b, "Transmission Weight", "Transmission")) if entrada(b, "Transmission Weight", "Transmission") else 0.0
    if met is None or met > 0.5 or (tra or 0) > 0.5:
        continue
    rug = val(b.inputs["Roughness"])
    ior = b.inputs["IOR"].default_value if "IOR" in b.inputs and not b.inputs["IOR"].is_linked else 1.5
    lev = entrada(b, "Specular IOR Level", "Specular")
    nivel = (lev.default_value if lev and not lev.is_linked else 0.5) * 2.0
    f0 = ((ior - 1) / (ior + 1)) ** 2 * nivel
    cw_s, cr_s = entrada(b, "Coat Weight", "Clearcoat"), entrada(b, "Coat Roughness", "Clearcoat Roughness")
    cw = val(cw_s) if cw_s else 0.0
    cr = val(cr_s) if cr_s else 0.03
    if rug is None:
        sem.append(m.name)
        continue
    if rug < 0.8 or (cw or 0) > 0.01:
        res[m.name] = [round(rug, 3), round(f0, 4), round(cw or 0.0, 3), round(cr if cr is not None else 0.03, 3)]
json.dump(res, open(SAIDA, "w", encoding="utf-8"), indent=0, ensure_ascii=False)
print(f"BRILHO {len(res)} materiais com brilho -> {SAIDA}")
for k, v in res.items():
    print("BRILHO", k, v)
if sem:
    print("BRILHO sem rugosidade legível:", ", ".join(sem))

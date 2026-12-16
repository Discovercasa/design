"""Refill the black texels of finished light maps (web/<nome>_lm.jpg), in place (see luz_buracos.py).

    blender -b --factory-startup --python ferramentas/apartamentos/preencher_luz.py -- <a_lm.jpg> [<b_lm.jpg> ...]
        [--glb <a.glb>] [--margem 1] [--ponto 5] [--qualidade 90]

The GLB (default: <nome>.glb beside the map) tells where the metals, glass and lamps lie on the map: they bake no
diffuse light at all (the page draws them with their own material), so their black is kept, not refilled (T2 shower
head, 2026-12-15: refilled, the matte black head turned grey).
Keeps a copy of each original beside it (<nome>_lm.orig.jpg) the first time and always starts from it.
"""
import os
import shutil
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from atlas_ilhas import pintar, triangulos  # noqa: E402
from luz_buracos import alisar, buracos_jpg, caixas, cobertura, pontos_jpg, preencher  # noqa: E402

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def opc(nome, padrao):
    return ARGV[ARGV.index(nome) + 1] if nome in ARGV else padrao


MARGEM = int(opc("--margem", 1))
QUALIDADE = int(opc("--qualidade", 90))
PONTO = int(opc("--ponto", 5))                 # 0: holes only, no speck pass
GLB = opc("--glb", None)
ALISAR = opc("--alisar", "")                 # regex of materials whose light is smoothed (blotches on plain lacquer)
RAIO = int(opc("--raio", 4))
FICHEIROS = [a for i, a in enumerate(ARGV) if a.lower().endswith(".jpg") and (i == 0 or not ARGV[i - 1].startswith("--"))]


def do_glb(glb, h, w):
    """From the GLB beside the map: (guarda, cobre) on the light map (TEXCOORD_1) — the boxes of its metals, glass and
    lamps, and the texels its faces cover."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glb)
    quais = {}
    for m in bpy.data.materials:
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m.node_tree else None
        quais[m] = "pecas"
        if b is None:
            continue

        def v(nome, padrao=0.0):
            s = b.inputs.get(nome)
            return padrao if s is None else (s.default_value if not hasattr(s.default_value, "__len__") else max(s.default_value[:3]))
        if v("Metallic") > 0.5 or v("Transmission Weight") > 0.1 or v("Emission Strength") * v("Emission Color") > 0.01:
            quais[m] = "sem_difusa"
    obs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    t = triangulos(obs, quais, uv_indice=1)
    nomes = sorted(m.name for m, k in quais.items() if k == "sem_difusa")
    print(f"SEM LUZ DIFUSA ({len(nomes)}): " + ", ".join(nomes)[:400])
    guarda = caixas(t["sem_difusa"][0], h, w) if "sem_difusa" in t else np.zeros((h, w), dtype=bool)
    uv = np.concatenate([t[k][0] for k in t])
    cobre = cobertura(uv, h, w)
    print(f"COBERTURA {len(uv)} triângulos, {100 * cobre.mean():.1f} % do mapa")
    lisos = None
    if ALISAR:
        import re
        t2 = triangulos(obs, {m: "a" for m in bpy.data.materials if re.search(ALISAR, m.name)}, uv_indice=1)
        lisos = cobertura(t2["a"][0], h, w, folga=0.0) if "a" in t2 else None
        print(f"ALISAR {ALISAR}: {0 if lisos is None else int(lisos.sum())} texels")
    return guarda, cobre, t.get("pecas"), lisos


for f in FICHEIROS:
    f = os.path.abspath(f)
    orig = f[:-4] + ".orig.jpg"
    if not os.path.exists(orig):
        shutil.copy2(f, orig)
    glb = GLB or (f[:-len("_lm.jpg")] + ".glb" if f.endswith("_lm.jpg") else None)
    img = bpy.data.images.load(orig)
    w, h = img.size
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    px = px.reshape(h, w, 4)
    if not (glb and os.path.exists(glb)):
        raise SystemExit(f"falta o GLB de {f} (--glb): sem ele não se sabe onde estão as peças nem os metais")
    guarda, cobre, pecas, lisos = do_glb(glb, h, w)
    mau = buracos_jpg(px, margem=MARGEM, cobre=cobre) & ~guarda
    fonte = cobre & ~guarda & (px[..., :3].max(axis=2) > 12 / 255)
    n = preencher(px, mau, fonte & ~mau)
    # what is still black on the pieces: faces with no lit texel of their own (the 18 mm edge of a wardrobe side, a
    # strip packed beside other dark strips in the map) take the light of the nearest lit corner of the same material
    # in the room (3D), not of their neighbours in the map; a material black on most of its faces (a matte black shower
    # head, T2 2026-12-15) is left as it was baked
    preto = cobre & ~guarda & (px[..., :3].max(axis=2) <= 10 / 255)
    feitas = pint = 0
    if pecas is not None and preto.any():
        feitas, pint, r = pintar(px, preto, *pecas, escuro=12 / 255, fonte=cobre & ~guarda & ~preto)
        n += pint + r
    p = 0
    if PONTO:
        mau = pontos_jpg(px, tam=PONTO, margem=MARGEM, cobre=cobre) & ~guarda
        p = preencher(px, mau, fonte & ~mau)
    if lisos is not None:
        alisar(px, lisos, raio=RAIO)
    out = bpy.data.images.new("lm_preenchida", w, h, alpha=False)
    px[..., 3] = 1
    out.pixels.foreach_set(px.ravel())
    del px
    out.filepath_raw = f
    out.file_format = "JPEG"
    bpy.context.scene.render.image_settings.quality = QUALIDADE
    try:
        out.save(quality=QUALIDADE)
    except TypeError:
        out.save()
    bpy.data.images.remove(out)
    print(f"PREENCHIDA {os.path.basename(f)}: {feitas} faces pretas pintadas do 3D; buracos {n} texels ({100 * n / (w * h):.2f} %), pontos {p} "
          f"({100 * p / (w * h):.2f} %), protegidos {100 * guarda.mean():.2f} %, {w}x{h}")

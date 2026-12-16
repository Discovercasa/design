"""Faces that the colour atlas bake never reached, painted with the colour of their neighbours (Blender + numpy).

The atlas is unwrapped at one texel density, so a face smaller than a texel (a bevel, piping, the rim of a pot, a
chamfer strip along an edge) gets an island that covers no texel centre: Cycles writes nothing there, the bake margin
grows only from written texels, and the face samples the empty (black) atlas. On the page that reads as black
triangles and black lines along the edges of the furniture (T2 final, user 2026-12-15: «linhas pretas nas arestas dos
objetos»). Each such face is drawn into the atlas with the colour of the nearest baked face of its own material (at
its corners, nearest in 3D), over its UV footprint grown by a texel, only where the atlas is empty; then the rest of
the empty atlas takes the colour of the islands around it (push-pull, luz_buracos.preencher), so the page's mipmaps
never blend black into the edges seen from afar.

In exportar_web.py right after the atlas bake (the empty texels known exactly: a sentinel colour the bake never
writes), and on finished pages:

    blender -b --factory-startup --python ferramentas/apartamentos/atlas_ilhas.py -- <a.glb> [<b.glb> ...]

which rewrites each atlas image inside the GLB (and the <nome>_atlas*.jpg beside it), keeping <a>.orig.glb the first time.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from luz_buracos import preencher  # noqa: E402


def triangulos(obs, quais, uv_nome=None, uv_indice=None):
    """{atlas key: (uv T x 3 x 2, pos T x 3 x 3, material id T)} of the faces whose material is in quais
    ({material: atlas key}); uv_nome / uv_indice: the UV layer (default: the active render one)."""
    por = {}
    ids = {}
    for o in obs:
        me = o.data
        if not len(me.uv_layers) or not len(me.polygons):
            continue
        if uv_nome:
            uvl = me.uv_layers.get(uv_nome)
        elif uv_indice is not None:
            uvl = me.uv_layers[uv_indice] if len(me.uv_layers) > uv_indice else None
        else:
            uvl = next((l for l in me.uv_layers if l.active_render), me.uv_layers[0])
        if uvl is None:
            continue
        me.calc_loop_triangles()
        T = len(me.loop_triangles)
        lt = np.empty(T * 3, dtype=np.int64); me.loop_triangles.foreach_get("loops", lt)
        mi = np.empty(T, dtype=np.int64); me.loop_triangles.foreach_get("material_index", mi)
        L = len(me.loops)
        uv = np.empty(L * 2, dtype=np.float64); uvl.data.foreach_get("uv", uv)
        vi = np.empty(L, dtype=np.int64); me.loops.foreach_get("vertex_index", vi)
        co = np.empty(len(me.vertices) * 3, dtype=np.float64); me.vertices.foreach_get("co", co)
        M = np.array(o.matrix_world)
        co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        lt = lt.reshape(T, 3)
        for k, sl in enumerate(o.material_slots):
            m = sl.material
            if m not in quais:
                continue
            sel = mi == k
            if not sel.any():
                continue
            l = lt[sel]
            i = ids.setdefault(m.name, len(ids))
            a = por.setdefault(quais[m], [[], [], []])
            a[0].append(uv.reshape(-1, 2)[l])
            a[1].append(co[vi[l]])
            a[2].append(np.full(len(l), i))
    return {k: tuple(np.concatenate(x) for x in v) for k, v in por.items()}


def pintar(px, fundo, uv, pos, mid, escuro=0.12, folga=1.0, fonte=None):
    """px: H x W x 4 atlas (0..1, rows from the bottom as Blender keeps them), changed in place; fundo: H x W bool, the
    texels no island wrote (guessed from near-black on a finished atlas: then materials darker than `escuro` are left
    alone; None when known exactly). fonte: the texels the last fill may copy from (default: all but fundo). Returns
    (faces painted, texels painted, texels filled)."""
    from mathutils.kdtree import KDTree
    H, W = fundo.shape
    P = np.stack([uv[..., 0] * W - 0.5, uv[..., 1] * H - 0.5], axis=-1)        # texel-centre coordinates
    c = P.mean(axis=1)
    ix = np.clip(np.rint(c[:, 0]).astype(int), 0, W - 1)
    iy = np.clip(np.rint(c[:, 1]).astype(int), 0, H - 1)
    mau = fundo[iy, ix]
    # a material whose own texels are near black cannot tell a hole from its colour: left alone, and its islands (their
    # boxes, grown by the bake margin) kept out of the final fill
    guarda = np.zeros_like(fundo)
    for m in (np.unique(mid) if escuro is not None else ()):     # None: the empty texels are known exactly
        todos = mid == m
        bons = todos & ~mau                     # most faces "empty": a black material (matte black metal, a TV)
        if bons.sum() < 0.5 * todos.sum() or np.median(px[iy[bons], ix[bons], :3].max(axis=1)) < escuro:
            mau &= mid != m
            for t in P[mid == m]:
                x0, y0 = np.floor(t.min(axis=0) - 8).astype(int)
                x1, y1 = np.ceil(t.max(axis=0) + 8).astype(int)
                guarda[max(y0, 0):min(y1, H - 1) + 1, max(x0, 0):min(x1, W - 1) + 1] = True
    # the baked corners (pulled a third of the way in, inside their island) and their colour
    Q = P + (c[:, None, :] - P) / 3
    qx = np.clip(np.rint(Q[..., 0]).astype(int), 0, W - 1)
    qy = np.clip(np.rint(Q[..., 1]).astype(int), 0, H - 1)
    ok = ~mau[:, None] & ~fundo[qy, qx]
    arvores = {}
    for m in np.unique(mid[mau]):
        s = ok & (mid == m)[:, None]
        pts, cor = pos[s], px[qy[s], qx[s], :3]
        if not len(pts):
            continue
        t = KDTree(len(pts))
        for i, p in enumerate(pts):
            t.insert(p, i)
        t.balance()
        arvores[m] = (t, cor)
    feitas = pint = 0
    escrito = np.zeros_like(fundo)
    for f in np.nonzero(mau)[0]:
        if mid[f] not in arvores:
            continue
        t, cor = arvores[mid[f]]
        C = np.array([cor[t.find(p)[1]] for p in pos[f]])
        a, b, d = P[f]
        x0, x1 = int(np.floor(min(a[0], b[0], d[0]) - folga)), int(np.ceil(max(a[0], b[0], d[0]) + folga))
        y0, y1 = int(np.floor(min(a[1], b[1], d[1]) - folga)), int(np.ceil(max(a[1], b[1], d[1]) + folga))
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W - 1), min(y1, H - 1)
        if x1 < x0 or y1 < y0:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        area = (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0])
        if abs(area) < 1e-6:                     # a sliver: the segment between its farthest corners, mean colour
            pares = [(a, b), (b, d), (a, d)]
            p0, p1 = max(pares, key=lambda e: np.hypot(*(e[1] - e[0])))
            v = p1 - p0
            t_ = np.clip(((X - p0[0]) * v[0] + (Y - p0[1]) * v[1]) / max(v @ v, 1e-12), 0, 1)
            dist = np.hypot(X - p0[0] - t_ * v[0], Y - p0[1] - t_ * v[1])
            dentro = dist <= folga
            cor_px = np.broadcast_to(C.mean(axis=0), X.shape + (3,))
        else:
            s = np.sign(area)
            dists = []
            for (e0, e1) in ((b, d), (d, a), (a, b)):  # signed distance to each edge, inside > 0
                ev = e1 - e0
                dists.append(s * (ev[0] * (Y - e0[1]) - ev[1] * (X - e0[0])) / max(np.hypot(*ev), 1e-9))
            dentro = np.minimum(np.minimum(dists[0], dists[1]), dists[2]) >= -folga
            w = np.clip(np.stack(dists, axis=-1), 0, None)
            w = w / np.maximum(w.sum(axis=-1, keepdims=True), 1e-9)
            cor_px = w @ C
        alvo = dentro & fundo[y0:y1 + 1, x0:x1 + 1]
        if alvo.any():
            px[y0:y1 + 1, x0:x1 + 1, :3][alvo] = cor_px[alvo]
            escrito[y0:y1 + 1, x0:x1 + 1] |= alvo
            feitas += 1
            pint += int(alvo.sum())
    resto = fundo & ~escrito & ~guarda
    n = preencher(px, resto, (~fundo if fonte is None else fonte) | escrito)
    return feitas, pint, n


# --- on finished pages: the atlas images inside the GLB ----------------------------------------------------------

def _ler_glb(f):
    import json
    import struct
    b = open(f, "rb").read()
    _, _, _ = struct.unpack_from("<III", b, 0)
    lj, _ = struct.unpack_from("<II", b, 12)
    j = json.loads(b[20:20 + lj])
    o = 20 + lj
    lb, _ = struct.unpack_from("<II", b, o)
    return j, bytearray(b[o + 8:o + 8 + lb])


def _gravar_glb(f, j, binario):
    import json
    import struct
    js = json.dumps(j, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    binario = bytes(binario) + b"\0" * (-len(binario) % 4)
    tot = 12 + 8 + len(js) + 8 + len(binario)
    with open(f, "wb") as s:
        s.write(struct.pack("<III", 0x46546C67, 2, tot))
        s.write(struct.pack("<II", len(js), 0x4E4F534A) + js)
        s.write(struct.pack("<II", len(binario), 0x004E4942) + binario)


def trocar_imagem(j, binario, nome, novo):
    """Replace the bytes of image `nome` (a bufferView) in the parsed GLB; later views move along."""
    im = next(i for i in j["images"] if i.get("name") == nome)
    v = j["bufferViews"][im["bufferView"]]
    ini = v.get("byteOffset", 0)
    seg = [w.get("byteOffset", 0) for w in j["bufferViews"] if w.get("byteOffset", 0) > ini]
    fim = min(seg) if seg else len(binario)
    novo = bytes(novo) + b"\0" * (-len(novo) % 4)
    delta = len(novo) - (fim - ini)
    for w in j["bufferViews"]:
        if w.get("byteOffset", 0) > ini:
            w["byteOffset"] += delta
    v["byteLength"] = len(novo)
    binario[ini:fim] = novo
    j["buffers"][0]["byteLength"] = len(binario)
    return binario


def corrigir_glb(f, qualidade=90):
    import shutil
    import tempfile
    import bpy
    orig = f[:-4] + ".orig.glb"
    if not os.path.exists(orig):
        shutil.copy2(f, orig)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=orig)
    j, binario = _ler_glb(orig)
    atlas = {}                                   # image name -> material set
    for m in bpy.data.materials:
        if not m.node_tree:
            continue
        for n in m.node_tree.nodes:
            if n.type == "TEX_IMAGE" and n.image and "_atlas" in n.image.name:
                atlas.setdefault(n.image.name.split(".")[0], set()).add(m)
    obs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    quais = {m: k for k, ms in atlas.items() for m in ms}
    tris = triangulos(obs, quais)
    pasta = tempfile.mkdtemp()
    for k in atlas:
        img = next(i for i in bpy.data.images if i.name.split(".")[0] == k)
        w, h = img.size
        px = np.empty(w * h * 4, dtype=np.float32)
        img.pixels.foreach_get(px)
        px = px.reshape(h, w, 4)
        fundo = px[..., :3].max(axis=2) <= 8 / 255
        if k in tris:
            feitas, pint, n = pintar(px, fundo, *tris[k])
        else:
            feitas, pint, n = 0, 0, preencher(px, fundo)
        out = bpy.data.images.new(k + "_novo", w, h, alpha=False)
        px[..., 3] = 1
        out.pixels.foreach_set(px.ravel())
        del px
        caminho = os.path.join(pasta, k + ".jpg")
        out.filepath_raw = caminho
        out.file_format = "JPEG"
        bpy.context.scene.render.image_settings.quality = qualidade
        try:
            out.save(quality=qualidade)
        except TypeError:
            out.save()
        novo = open(caminho, "rb").read()
        binario = trocar_imagem(j, binario, k, novo)
        lado = os.path.join(os.path.dirname(f), k + ".jpg")
        if os.path.exists(lado):
            open(lado, "wb").write(novo)
        print(f"ATLAS {os.path.basename(f)} {k}: {feitas} faces pintadas ({pint} texels), {n} texels vazios preenchidos, "
              f"{len(novo) / 1e6:.1f} MB")
    _gravar_glb(f, j, binario)
    st = os.stat(orig)                           # the same export: keeps its date, so the page builder still pairs it
    os.utime(f, (st.st_atime, st.st_mtime))      # with its light map (_lm.jpg no older than the GLB)


if __name__ == "__main__" and "--" in sys.argv:
    for g in sys.argv[sys.argv.index("--") + 1:]:
        if g.lower().endswith(".glb"):
            corrigir_glb(os.path.abspath(g))

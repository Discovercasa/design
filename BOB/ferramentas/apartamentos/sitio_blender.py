"""Site sketch ('esboço do sítio') of an existing apartment building and its surroundings, built in Blender from the
project's sitio.json: flat colours, the building's real facade grid (windows, spandrel panels, balconies, ledge,
parapet), the neighbours with their floors and material colours, trees by canopy, streets, parking and green, the
terrain's two levels — and renders from the same viewpoints as the reference captures (satellite top view, Google Earth
3D, Street View) with side-by-side comparison images, plus a GLB for the sketch page (pagina_esboco.py).

    blender -b --factory-startup --python ferramentas/apartamentos/sitio_blender.py -- <projeto> [--sem_render] [--guardar]
      <projeto>     the project folder: dados/sitio.json, referencias/ (the captures named in sitio.json "camaras")
      output        <projeto>/modelos/esboco/: esboco.glb, render_<camara>.png/.jpg, comparacao_<camara>.jpg (reference |
                    sketch), verificacao.txt (the automatic checks)
      roads, sidewalks, footpaths and lawns come from the map captures (sitio.json "mapas": Google Maps road map;
                    "satelites": the satellite) when present, else from sitio.json "ruas"/"verde"
      --arvores_satelite  read the tree canopies from the satellite captures (sitio.json "satelites") and write
                    them into sitio.json "arvores" (once; later runs reuse them)
      --sem_render  model, checks and GLB only;  --guardar  also save esboco.blend
      sobreposicao_<camara>.jpg: the sketch over the reference at 50 % (to check the alignment);
      folha_comparacao.jpg: every comparison on one sheet

    --realista    the realistic exterior instead of the sketch outputs (esboco.glb and the sketch renders are left as
                  they are). Same geometry, made real: window pockets cut 0,16 m into the walls with aluminium frames,
                  meeting stiles, roller shutters lowered at random and stone sills; photographic CC0 materials (render
                  in the measured colours with grain, patches and run-off streaks, face brick, stone copings, tiles,
                  asphalt, pavers, lawn, rough grass with bare earth) and granite kerbs; the surveyed trees as scanned
                  trees (Poly Haven island_tree_01/02). Light: Cycles on the CPU, a sun at the page's direction (azimuth 200°,
                  elevation 48°) with the strength of the sun in the sky HDR (kloofendal_38d_partly_cloudy_puresky,
                  its own sun painted out), AgX. Only local assets (BOB/_trabalho/assets/polyhaven, or DC_ATIVOS).
      outputs       real_<camara>.jpg (Cycles stills from sitio.json "camaras"), real_comparacao_<camara>.jpg
                  (reference | real), real_folha.jpg (every comparison on one sheet); exterior_real.glb: the web
                  model with the node names of esboco.glb (PREDIO names, apartamento_<id> veils unchanged, chao/relva/
                  ruas/passeios/..., copas_<n>, troncos), every site mesh unlit (KHR_materials_unlit) with ONE baked
                  texture of colour x Cycles light (direct + indirect, denoised, through AgX): the building's walls,
                  slabs, panels and sills as modelled (with the window reveals) in one JPEG atlas; its windows one
                  quad each at the glass plane with frame, stiles, shutter and glass baked in from the full geometry
                  (own atlas); the neighbours as plain bodies with their pockets and sills baked into the facade (their
                  window quads show those texels); the ground in one plan-view atlas; the trees as five-card impostors
                  rendered under the same light (WebP with alpha, alpha clip); Draco. The full-detail geometry stays
                  in Cycles only (_hp_* objects). texturas_reais/ keeps the atlases; real_verificacao.txt: GLB size,
                  node names against esboco.glb, materials, images, timings and warnings.
      --rapido      quick test: atlases / 8, few samples, stills at 50 %
      --sem_cozer   stills only (no bake, no GLB);  --sem_render  no stills;  --camaras a,b  only these stills
      --atlas predio:4096,janelas:2048,vizinhos:2048,chao:2048   atlas sizes;  --amostras N  light-bake samples (64)
      --amostras_imagens N  still samples (128);  --exposicao EV (0,4);  --sol F  sun = F x the HDR sun (1,25)
      --ceu F  sky strength (1);  --qualidade Q  JPEG quality of the atlases (85);  --px_arvore N  impostor view (512)
      --sem_draco;  --guardar  also save exterior_real.blend

Axes: Blender x = E (east), y = N (north), z = U (up), metres; the GLB is written y-up (three.js x = E, y = U, z = -N).
The project data, the renders and the comparisons carry client data and Google imagery: they stay local (git-ignored).
"""
import json
import math
import os
import random
import struct
import sys
import time

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PROJ = os.path.abspath(ARGV[0])
SAIDA = os.path.join(PROJ, "modelos", "esboco")
os.makedirs(SAIDA, exist_ok=True)
D = json.load(open(os.path.join(PROJ, "dados", "sitio.json"), encoding="utf-8"))
PR = D["predio"]
AVISOS = []
REAL = "--realista" in ARGV                 # the realistic exterior (section "realistic mode" below)
VAOS_CORTES = {}                            # --realista: object name -> window pockets to cut (boxes)
SUP = {}                                    # --realista: surface name -> its polygons (kerbs along the roads)
RNG_R = random.Random(11)

# ---------------------------------------------------------------- scene, materials
bpy.ops.wm.read_factory_settings(use_empty=True)
CENA = bpy.context.scene


def colecao(nome):
    c = bpy.data.collections.new(nome)
    CENA.collection.children.link(c)
    return c


COL = {k: colecao(k) for k in ("terreno", "predio", "apartamentos", "vizinhos", "arvores", "camaras")}


def lin(hexcor):
    h = hexcor.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]


MATS = {}


def mat(nome, hexcor, rug=0.9, alfa=1.0, emissao=0.0):
    if nome in MATS:
        return MATS[nome]
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*lin(hexcor), 1)
    b.inputs["Roughness"].default_value = rug
    if emissao:
        b.inputs["Emission Color"].default_value = (*lin(hexcor), 1)
        b.inputs["Emission Strength"].default_value = emissao
    if alfa < 1:
        b.inputs["Alpha"].default_value = alfa
        for atr, val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
            try:
                setattr(m, atr, val)
            except (AttributeError, TypeError):
                pass
    m.diffuse_color = (*lin(hexcor), alfa)
    MATS[nome] = m
    return m


CORES = {"tijolo_bege": "#cdb791", "tijolo": "#ad7553", "reboco_creme": "#e2d5ba", "reboco_creme_varandas": "#e2d5ba",
         "reboco_branco": "#ebe7dc"}
M_VIDRO = mat("vidro", "#2c3640", rug=0.25)
M_CAIXILHO = mat("caixilho", "#e9e8e3", rug=0.5)
M_LAJE = mat("laje", "#dcd8cf")
M_COB = mat("cobertura", "#b4b3ae")
M_VERMELHO = mat("cobertura_vermelha", "#a5473b")
M_TRONCO = mat("tronco", "#6b5744")
M_FOLHA = [mat("folha_1", "#56733f"), mat("folha_2", "#4a6638"), mat("folha_3", "#64804a")]


def objeto(nome, bm, m, col):
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(nome, me)
    if isinstance(m, list):
        for x in m:
            me.materials.append(x)
    else:
        me.materials.append(m)
    col.objects.link(ob)
    return ob


class Lote:
    """Many boxes/quads with one material merged into one object (keeps the GLB small)."""
    def __init__(self, nome, m, col):
        self.nome, self.m, self.col, self.bm = nome, m, col, bmesh.new()

    def caixa(self, e0, n0, u0, e1, n1, u1, mi=0):
        if e1 - e0 < 1e-4 or n1 - n0 < 1e-4 or u1 - u0 < 1e-4:
            return
        v = [self.bm.verts.new(p) for p in ((e0, n0, u0), (e1, n0, u0), (e1, n1, u0), (e0, n1, u0),
                                            (e0, n0, u1), (e1, n0, u1), (e1, n1, u1), (e0, n1, u1))]
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            fc = self.bm.faces.new([v[i] for i in f])
            if mi:
                fc.material_index = mi

    def quad(self, pts, mi=0):
        fc = self.bm.faces.new([self.bm.verts.new(p) for p in pts])
        if mi:
            fc.material_index = mi

    def prisma(self, contorno, u0, u1, mi=0):
        n = len(contorno)
        if area(contorno) < 0:
            contorno = contorno[::-1]
        b = [self.bm.verts.new((e, nn, u0)) for e, nn in contorno]
        t = [self.bm.verts.new((e, nn, u1)) for e, nn in contorno]
        fs = [self.bm.faces.new(b[::-1]), self.bm.faces.new(t)]
        for i in range(n):
            j = (i + 1) % n
            fs.append(self.bm.faces.new((b[i], b[j], t[j], t[i])))
        if mi:
            for fc in fs:
                fc.material_index = mi

    def fechar(self):
        if not len(self.bm.verts):
            self.bm.free()
            return None
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        return objeto(self.nome, self.bm, self.m, self.col)


def area(c):
    return 0.5 * sum(c[i][0] * c[(i + 1) % len(c)][1] - c[(i + 1) % len(c)][0] * c[i][1] for i in range(len(c)))


# ---------------------------------------------------------------- terrain
T = D["terreno"]
TE0, TE1 = T["transicao_E"]


def cota(e, n=0.0):
    if e <= TE0:
        return T["cota_poente"]
    if e >= TE1:
        return T["cota_nascente"]
    k = (e - TE0) / (TE1 - TE0)
    return T["cota_poente"] + k * (T["cota_nascente"] - T["cota_poente"])


def faixa(lote, a, b, largura, dz):
    """A draped strip (road, parking line) from a to b, split so it follows the terrain."""
    a, b = Vector((a[0], a[1], 0)), Vector((b[0], b[1], 0))
    L = (b - a).length
    if L < 1e-3:
        return
    d = (b - a) / L
    p = Vector((-d.y, d.x, 0)) * (largura / 2)
    n = max(1, int(L / 2))
    for i in range(n):
        q0, q1 = a + (b - a) * (i / n), a + (b - a) * ((i + 1) / n)
        pts = [q0 - p, q1 - p, q1 + p, q0 + p]
        lote.quad([(q.x, q.y, cota(q.x, q.y) + dz) for q in pts])


def poligono_drapeado(lote, contorno, dz, passo=2.0):
    """A flat polygon draped on the terrain: triangulated, its edges split every `passo` metres."""
    bm = bmesh.new()
    vs = []
    for i, (e, n) in enumerate(contorno):
        e1, n1 = contorno[(i + 1) % len(contorno)]
        k = max(1, int(math.hypot(e1 - e, n1 - n) / passo))
        for j in range(k):
            vs.append((e + (e1 - e) * j / k, n + (n1 - n) * j / k))
    if area(vs) < 0:
        vs = vs[::-1]
    f = bm.faces.new([bm.verts.new((e, n, 0)) for e, n in vs])
    bmesh.ops.triangulate(bm, faces=[f], quad_method="BEAUTY", ngon_method="EAR_CLIP")
    for t in bm.faces:
        lote.quad([(v.co.x, v.co.y, cota(v.co.x, v.co.y) + dz) for v in t.verts])
    bm.free()


# ---------------------------------------------------------------- surfaces read from the map captures
# Google Maps captures at one scale (sitio.json "mapas": the road map; "satelites": the satellite), pasted into one
# raster; each surface is a mask -> its boundary loops -> simplified polygons (with holes) -> triangles draped on the
# terrain. "ui": screenshot rectangles hidden by the Maps interface (ignored).
UI_MAPS = [[0, 0, 58, 450], [16, 8, 334, 54], [336, 8, 390, 54], [380, 410, 478, 444], [0, 0, 800, 4]]


def _tela():
    caps = D.get("mapas", []) + D.get("satelites", [])
    m = caps[0]["m_px"]
    e0 = min(c["centro"][0] - 400 * m for c in caps)
    e1 = max(c["centro"][0] + 400 * m for c in caps)
    n0 = min(c["centro"][1] - 225 * m for c in caps)
    n1 = max(c["centro"][1] + 225 * m for c in caps)
    return e0, n1, int(round((e1 - e0) / m)), int(round((n1 - n0) / m)), m


def mosaico(lista, classificar, tela):
    """OR of classificar(image) over the captures, on the common raster (rows top-down); also where any is valid."""
    E0, N1, W, H, m = tela
    masc, val = np.zeros((H, W), bool), np.zeros((H, W), bool)
    for s in lista:
        a = pixels(os.path.join(PROJ, "referencias", s["ref"]))[::-1] * 255
        h, w = a.shape[:2]
        x0 = int(round((s["centro"][0] - w / 2 * m - E0) / m))
        y0 = int(round((N1 - s["centro"][1] - h / 2 * m) / m))
        v = np.ones((h, w), bool)
        for u0, v0, u1, v1 in s.get("ui", UI_MAPS):
            v[v0:v1, u0:u1] = False
        ys, xs = slice(max(0, y0), min(H, y0 + h)), slice(max(0, x0), min(W, x0 + w))
        ts = (slice(ys.start - y0, ys.stop - y0), slice(xs.start - x0, xs.stop - x0))
        masc[ys, xs] |= classificar(a)[ts] & v[ts]
        val[ys, xs] |= v[ts]
    return masc, val


def dilatar(m, r):
    out = m.copy()
    H, W = m.shape
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy > r * r or (dx == 0 and dy == 0):
                continue
            out[max(0, dy):H - max(0, -dy), max(0, dx):W - max(0, -dx)] |= m[max(0, -dy):H - max(0, dy), max(0, -dx):W - max(0, dx)]
    return out


def erodir(m, r):
    return ~dilatar(~m, r)


def _rdp(p, tol):
    """Ramer-Douglas-Peucker on an open polyline (numpy array of points)."""
    manter = np.zeros(len(p), bool)
    manter[0] = manter[-1] = True
    pilha = [(0, len(p) - 1)]
    while pilha:
        i, j = pilha.pop()
        if j <= i + 1:
            continue
        a, b = p[i], p[j]
        ab = b - a
        L = np.hypot(*ab)
        seg = p[i + 1:j] - a
        d = np.abs(ab[0] * seg[:, 1] - ab[1] * seg[:, 0]) / L if L > 1e-9 else np.hypot(seg[:, 0], seg[:, 1])
        k = int(np.argmax(d))
        if d[k] > tol:
            manter[i + 1 + k] = True
            pilha += [(i, i + 1 + k), (i + 1 + k, j)]
    return p[manter]


def lacos(m, tol=0.9):
    """Boundary loops of a boolean raster (rows top-down) in raster corner coordinates, simplified."""
    p = np.zeros((m.shape[0] + 2, m.shape[1] + 2), bool)
    p[1:-1, 1:-1] = m
    nxt = {}
    r, c = np.nonzero(p[1:-1, 1:-1] & ~p[:-2, 1:-1])           # top edges
    for y, x in zip(r, c):
        nxt.setdefault((x, y), []).append((x + 1, y))
    r, c = np.nonzero(p[1:-1, 1:-1] & ~p[1:-1, 2:])            # right edges
    for y, x in zip(r, c):
        nxt.setdefault((x + 1, y), []).append((x + 1, y + 1))
    r, c = np.nonzero(p[1:-1, 1:-1] & ~p[2:, 1:-1])            # bottom edges
    for y, x in zip(r, c):
        nxt.setdefault((x + 1, y + 1), []).append((x, y + 1))
    r, c = np.nonzero(p[1:-1, 1:-1] & ~p[1:-1, :-2])           # left edges
    for y, x in zip(r, c):
        nxt.setdefault((x, y + 1), []).append((x, y))
    out = []
    while nxt:
        ini = next(iter(nxt))
        laco, q = [ini], ini
        while True:
            lst = nxt.get(q)
            if not lst:
                break
            q2 = lst.pop()
            if not lst:
                del nxt[q]
            if q2 == ini:
                break
            laco.append(q2)
            q = q2
        if len(laco) >= 4:
            a = np.array(laco, dtype=float)
            k = int(np.argmax(np.hypot(*(a - a[0]).T)))
            s = np.vstack([_rdp(a[:k + 1], tol), _rdp(np.vstack([a[k:], a[:1]]), tol)[1:-1]])
            if len(s) >= 3:
                out.append(s)
    return out


def _dentro(p, c):
    x, y, d = p[0], p[1], False
    for i in range(len(c)):
        (x0, y0), (x1, y1) = c[i - 1], c[i]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            d = not d
    return d


def tesselar_grupos(polis):
    """--realista: triangles (indices into the loops concatenated) of each outer loop with its own holes, filled one
    group at a time. Filling every loop of a layer at once (the sketch) lets the scanline fill bridge separate loops:
    wedges of street and sidewalk across the yards (passeios came out at 1,6 x the whole site's area)."""
    from mathutils.geometry import tessellate_polygon
    ini, k = [], 0
    for p in polis:
        ini.append(k)
        k += len(p)
    caixa = [(min(e for e, n in p), min(n for e, n in p), max(e for e, n in p), max(n for e, n in p)) for p in polis]
    sinal = 1.0 if sum(area(p) for p in polis) > 0 else -1.0     # outer loops turn the way the total area does
    a = [area(p) * sinal for p in polis]
    ext = [i for i in range(len(polis)) if a[i] > 0]
    grupos = {i: [i] for i in ext}
    for h, p in enumerate(polis):
        if a[h] > 0:
            continue
        amostra = p[::max(1, len(p) // 5)][:5]
        melhor = None
        for i in ext:
            b, bh = caixa[i], caixa[h]
            if bh[0] < b[0] or bh[1] < b[1] or bh[2] > b[2] or bh[3] > b[3]:
                continue
            if 2 * sum(_dentro(q, polis[i]) for q in amostra) > len(amostra) and \
                    (melhor is None or a[i] < a[melhor]):
                melhor = i
        if melhor is not None:
            grupos[melhor].append(h)
    tri = []
    for g in grupos.values():
        base = [ini[i] + j for i in g for j in range(len(polis[i]))]
        for t in tessellate_polygon([[Vector((e, n, 0)) for e, n in polis[i]] for i in g]):
            tri.append(tuple(base[j] for j in t))
    return tri


def superficie(nome, m, cor, dz, tela, amin=2.0, tol=0.9):
    """A drapped surface object from a mask: loops (outer and holes, even-odd), triangulated, cut at the terrain's
    break lines so every face follows it."""
    from mathutils.geometry import tessellate_polygon
    E0, N1, W, H, mp = tela
    polis = []
    for s in lacos(m, tol):                       # outer loops are anticlockwise in E/N (area > 0), holes clockwise
        pts = [(E0 + x * mp, N1 - y * mp) for x, y in s]
        a = area(pts)
        if (a > 0 and a >= amin) or (a < 0 and -a >= 1.0):
            polis.append(pts)
    if not polis:
        return None
    if REAL:
        SUP[nome] = polis
        tri = tesselar_grupos(polis)
        pts = [q for p in polis for q in p]
        soma = sum(abs(area([pts[i] for i in t])) for t in tri)
        print(f"superfície {nome}: {len(polis)} laços, máscara {m.sum() * mp * mp:.0f} m², laços "
              f"{sum(area(p) for p in polis):.0f} m², triângulos {soma:.0f} m²", flush=True)
    else:
        tri = tessellate_polygon([[Vector((e, n, 0)) for e, n in p] for p in polis])
    bm = bmesh.new()
    vs = [bm.verts.new((e, n, 0)) for p in polis for e, n in p]
    for t in tri:
        try:
            bm.faces.new((vs[t[0]], vs[t[1]], vs[t[2]]))
        except ValueError:
            pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    for x in (TE0, TE1):
        g = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=g, plane_co=(x, 0, 0), plane_no=(1, 0, 0))
    for v in bm.verts:
        v.co.z = cota(v.co.x, v.co.y) + dz
    for f in bm.faces:
        if f.normal.z < 0:
            f.normal_flip()
    return objeto(nome, bm, mat(nome, cor, rug=0.95), COL["terreno"])


def raster_edificios(tela, folga=0.0):
    E0, N1, W, H, m = tela
    r = np.zeros((H, W), bool)
    for c in [PR["contorno"]] + [v["contorno"] for v in D["vizinhos"]]:
        e0, e1 = min(p[0] for p in c) - folga, max(p[0] for p in c) + folga
        n0, n1 = min(p[1] for p in c) - folga, max(p[1] for p in c) + folga
        r[max(0, int((N1 - n1) / m)):max(0, int(np.ceil((N1 - n0) / m))), max(0, int((e0 - E0) / m)):max(0, int(np.ceil((e1 - E0) / m)))] = True
    return r


def superficies_dos_mapas():
    tela = _tela()
    m = tela[4]
    ruas, val = mosaico(D["mapas"], lambda a: (a[..., 2] - a[..., 0] >= 20) & (a[..., 0] >= 140) & (a[..., 0] <= 188), tela)
    cam, _ = mosaico(D["mapas"], lambda a: (a[..., 2] - a[..., 0] >= 12) & (a[..., 0] > 188) & (a[..., 0] < 228), tela)
    edif = raster_edificios(tela)
    ruas = erodir(dilatar(ruas, 5), 5)                  # closing: the street names written on the roads
    largas = dilatar(erodir(ruas, 4), 4)                # opening: what is narrower than ~2.6 m is a footpath
    cam |= ruas & ~largas
    ruas = largas
    for i, v in enumerate([{"nome": "prédio", "contorno": PR["contorno"]}] + D["vizinhos"]):
        c = v["contorno"]
        r = np.zeros_like(ruas)
        e0, e1 = min(p[0] for p in c), max(p[0] for p in c)
        n0, n1 = min(p[1] for p in c), max(p[1] for p in c)
        r[int((tela[1] - n1) / m):int((tela[1] - n0) / m), int((e0 - tela[0]) / m):int((e1 - tela[0]) / m)] = True
        a = (r & ruas).sum() * m * m
        if a > 3:
            AVISOS.append(f"{v['nome']}: {a:.0f} m² em cima de rua (mapa)")
    ruas &= ~edif
    cam = dilatar(cam, 1) & ~ruas & ~edif
    pas = dilatar(ruas, 5) & ~ruas & ~edif & val
    superficie("passeios", pas, "#e3e0d8", 0.06, tela, amin=4)
    superficie("caminhos", cam, "#d8d2c4", 0.08, tela, amin=2)
    superficie("ruas", ruas, "#6c6f72", 0.10, tela, amin=20)
    if D.get("satelites"):
        relva, _ = mosaico(D["satelites"], lambda a: (a[..., 1] > a[..., 0] * 1.03) & (a[..., 1] > a[..., 2] * 1.10)
                           & ((a[..., 0] + a[..., 1] + a[..., 2]) / 3 > 72) & ((a[..., 0] + a[..., 1] + a[..., 2]) / 3 < 158), tela)
        relva = dilatar(erodir(dilatar(erodir(relva, 2), 2), 0), 0)
        relva = erodir(dilatar(relva, 3), 3) & ~dilatar(ruas | cam | edif | pas, 1)
        superficie("relva", relva, "#93a37a", 0.03, tela, amin=15)
    print("superfícies dos mapas: ok", flush=True)


def terreno():
    E = [D.get("extensao_E", [-130, 150])[0], TE0, TE1, D.get("extensao_E", [-130, 150])[1]]
    N = D.get("extensao_N", [-75, 105])
    chao = Lote("chao", mat("chao", "#cfcbbf"), COL["terreno"])
    for i in range(3):
        chao.quad([(E[i], N[0], cota(E[i])), (E[i + 1], N[0], cota(E[i + 1])), (E[i + 1], N[1], cota(E[i + 1])), (E[i], N[1], cota(E[i]))])
    chao.fechar()
    if D.get("mapas"):
        superficies_dos_mapas()
    else:
        verde = Lote("verde", mat("relvado", "#93a37a"), COL["terreno"])
        for g in D["verde"]:
            poligono_drapeado(verde, g, 0.03)
        verde.fechar()
        ruas = Lote("ruas", mat("asfalto", "#6c6f72", rug=0.95), COL["terreno"])
        passeios = Lote("passeios", mat("passeio", "#e3e0d8"), COL["terreno"])
        for r in D["ruas"]:
            for a, b in zip(r["eixo"], r["eixo"][1:]):
                faixa(passeios, a, b, r["largura"] + 3.2, 0.04)
                faixa(ruas, a, b, r["largura"], 0.06)
        passeios.fechar()
        ruas.fechar()
    est = Lote("estacionamento", mat("cubos", "#8a8781", rug=0.95), COL["terreno"])
    linhas = Lote("linhas", mat("linha", "#f1f0ea"), COL["terreno"])
    for k in D["estacionamento"]:
        c = k["contorno"]
        poligono_drapeado(est, c, 0.12)
        e0, e1 = min(p[0] for p in c), max(p[0] for p in c)
        n0, n1 = min(p[1] for p in c), max(p[1] for p in c)
        if k["linhas"] == "E":
            x = e0
            while x <= e1 + 1e-6:
                faixa(linhas, (x, n0), (x, n1), 0.12, 0.14)
                x += 2.5
        else:
            y = n0
            while y <= n1 + 1e-6:
                faixa(linhas, (e0, y), (e1, y), 0.12, 0.14)
                y += 2.5
    est.fechar()
    linhas.fechar()


# ---------------------------------------------------------------- the building
def nivel(k):
    return PR["piso_rc"] + k * PR["pe_direito"]


def janelas_fachada(vid, cx, eixo, plano, sinal, vaos, k, peitoril, verga, portas=(), sem_peitoril=(),
                    alvos=("predio_corpo",)):
    """Windows of level k on a facade: glass + a sill, `sinal` = outward direction of the plane. Behind a balcony
    (`portas`) the opening is a door; inside a spandrel-panel column (`sem_peitoril`) the panel below is the sill.
    --realista: a real window instead (janela_real), its pocket cut into the objects `alvos`."""
    u0 = nivel(k)
    for a, b in vaos:
        porta = any(a < p1 and b > p0 for p0, p1 in portas)
        s0, s1 = u0 + (0.05 if porta else peitoril), u0 + verga
        f0, f1 = plano + sinal * 0.012, plano + sinal * 0.035
        lo, hi = min(f0, f1), max(f0, f1)
        g0, g1 = min(plano, plano + sinal * 0.06), max(plano, plano + sinal * 0.06)
        sil = not porta and not any(a < p1 and b > p0 for p0, p1 in sem_peitoril)
        if REAL:
            janela_real(vid, cx, eixo, plano, sinal, a, b, s0, s1, porta, sil, alvos)
            continue
        if eixo == "N":       # facade runs along N (west / east): plane is an E value
            vid.caixa(lo, a, s0, hi, b, s1)
            if sil:
                cx.caixa(g0, a - 0.06, s0 - 0.06, g1, b + 0.06, s0)
        else:                 # facade runs along E (south / north): plane is an N value
            vid.caixa(a, lo, s0, b, hi, s1)
            if sil:
                cx.caixa(a - 0.06, g0, s0 - 0.06, b + 0.06, g1, s0)


def predio():
    C = PR["contorno"]
    F = PR["fachadas"]
    cores = PR["cores"]
    topo = nivel(PR["pisos"])
    base = min(cota(e) for e, _ in C) - 0.3
    # body: west half in the west render colour, east half in the east colour (the two facades differ)
    corpo = Lote("predio_corpo", mat("predio_poente", cores["poente"]), COL["predio"])
    corpo.prisma(C, base, topo)
    corpo.fechar()
    emid = (F["poente"]["plano"] + F["nascente"]["plano"]) / 2
    nasc = Lote("predio_nascente", mat("predio_nascente", cores["nascente"]), COL["predio"])
    E1 = F["nascente"]["plano"]
    if not REAL:                     # --realista: the body's east faces become predio_nascente (r_nascente)
        nasc.caixa(E1 - 0.02, 1.3, base, E1 + 0.01, 33.6, topo)          # east face skin
    nasc.fechar()
    cave = Lote("predio_cave", mat("predio_cave", cores["cave"]), COL["predio"])
    cave.caixa(E1 - 0.01, 1.3, base, E1 + 0.03, 33.6, PR["piso_rc"])
    cave.fechar()
    # parapet ring, roof, plant room
    plat = Lote("platibanda", corpo.m, COL["predio"])
    for i, (a, b) in enumerate(zip(C, C[1:] + C[:1])):
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        nx, ny = dy / L, -dx / L     # inward normal for a counter-clockwise outline
        if area(C) < 0:
            nx, ny = -nx, -ny
        q = [(a[0], a[1]), (b[0], b[1]), (b[0] + nx * 0.25, b[1] + ny * 0.25), (a[0] + nx * 0.25, a[1] + ny * 0.25)]
        plat.prisma(q, topo, PR["topo_platibanda"])
    plat.fechar()
    cob = Lote("cobertura", M_COB, COL["predio"])
    cm = PR["casa_maquinas"]
    cob.caixa(cm["E"][0], cm["N"][0], topo, cm["E"][1], cm["N"][1], topo + cm["altura"])
    cob.quad([(p[0], p[1], topo + 0.02) for p in (C if area(C) > 0 else C[::-1])])
    cob.fechar()
    vid = Lote("janelas", M_VIDRO, COL["predio"])
    cx = Lote("peitoris", M_CAIXILHO, COL["predio"])
    # west: main plane, recessed end bays, spandrel panel columns
    P = F["poente"]
    pan = Lote("paineis", mat("paineis", cores["paineis"]), COL["predio"])
    for k in range(PR["pisos"]):
        janelas_fachada(vid, cx, "N", P["plano"], -1, P["vaos"], k, P["peitoril"], P["verga"],
                        sem_peitoril=P["paineis"] if k > 0 else ())
        for b in P["baias"]:
            janelas_fachada(vid, cx, "N", b["plano"], -1, b["vaos"], k, P["peitoril"], P["verga"])
        for a, b in P["paineis"]:
            pan.caixa(P["plano"] - 0.10, a, nivel(k) + P["verga"], P["plano"], b, nivel(k + 1) + P["peitoril"])
    pan.fechar()
    # east: windows, balconies (doors behind them), the level-1 ledge, basement vents
    N_ = F["nascente"]
    var = Lote("varandas", mat("varandas", cores["varandas"]), COL["predio"])
    s = N_["saliencia_varanda"]
    for k in range(PR["pisos"]):
        if k == 0:
            janelas_fachada(vid, cx, "N", E1, 1, N_["vaos_rc"], k, N_["peitoril"], N_["verga"])
            continue
        janelas_fachada(vid, cx, "N", E1, 1, N_["vaos"], k, N_["peitoril"], N_["verga"], portas=N_["varandas"])
        u = nivel(k)
        for a, b in N_["varandas"]:
            var.caixa(E1, a, u - 0.2, E1 + s, b, u)                        # slab
            var.caixa(E1 + s - 0.12, a, u, E1 + s, b, u + 1.1)            # front parapet
            var.caixa(E1, a, u, E1 + s, a + 0.12, u + 1.1)                 # sides
            var.caixa(E1, b - 0.12, u, E1 + s, b, u + 1.1)
    pl = N_["pala_piso1"]                 # the level-1 ledge, interrupted where the balcony slabs are
    cortes = sorted(N_["varandas"])
    n0 = 1.3
    for a, b in cortes + [(33.6, 33.6)]:
        var.caixa(E1, n0, nivel(1) - pl["espessura"], E1 + pl["saliencia"], a, nivel(1))
        n0 = b
    var.fechar()
    n = 2.5
    while n < 33:
        vid.caixa(E1 + 0.03, n, cota(E1 + 1) + 0.35, E1 + 0.05, n + 0.7, cota(E1 + 1) + 0.65)
        n += 4.6
    # south and north end facades
    for k in range(PR["pisos"]):
        janelas_fachada(vid, cx, "E", F["sul"]["plano"], -1, F["sul"]["vaos"], k, 1.0, 2.2)
        janelas_fachada(vid, cx, "E", F["norte"]["plano"], 1, F["norte"]["vaos"], k, 1.05, 2.2)
    vid.fechar()
    cx.fechar()
    # the three apartments: coloured veils on their outside walls (switch in the page; hidden in the comparisons)
    for A in D["apartamentos"]:
        m = mat("apt_" + A["id"], A["cor"], alfa=0.55, emissao=0.6)
        L_ = Lote("apartamento_" + A["id"], m, COL["apartamentos"])
        u0, u1 = nivel(A["piso"]) + 0.05, nivel(A["piso"] + 1) - 0.05
        (e0, e1), (n0, n1) = A["E"], A["N"]
        if e1 >= E1 - 0.01:
            L_.caixa(E1 + 0.06, n0, u0, E1 + 0.09, n1, u1)
        if e0 <= 0.01:
            L_.caixa(-0.09, n0, u0, -0.06, n1, u1)
        if n0 <= 0.01:
            L_.caixa(e0, -0.09, u0, e1, -0.06, u1)
        if n1 >= 33.59:
            L_.caixa(e0, 33.66, u0, e1, 33.69, u1)
        L_.fechar()


# ---------------------------------------------------------------- neighbours
def vizinho(i, v):
    c = v["contorno"]
    pe = 2.9
    base = min(cota(e) for e, _ in c) - 0.3
    chao = max(cota(e) for e, _ in c)
    topo = chao + 0.6 + v["pisos"] * pe
    cor = CORES.get(v["cor"], "#d8d6cf")
    L = Lote(f"vizinho_{i:02d}", mat("viz_" + v["cor"], cor), COL["vizinhos"])
    L.prisma(c, base, topo)
    L.fechar()
    # the roof is a cap on the body (its colour seen from above); a low parapet ring around it
    tc = Lote(f"vizinho_{i:02d}_cobertura", M_VERMELHO if v["cobertura"] == "plana_vermelha" else M_COB, COL["vizinhos"])
    e0, e1 = min(p[0] for p in c), max(p[0] for p in c)
    n0, n1 = min(p[1] for p in c), max(p[1] for p in c)
    tc.caixa(e0 + 0.25, n0 + 0.25, topo, e1 - 0.25, n1 - 0.25, topo + 0.05)
    tc.fechar()
    pp = Lote(f"vizinho_{i:02d}_platibanda", L.m, COL["vizinhos"])
    for q in ((e0, n0, e1, n0 + 0.25), (e0, n1 - 0.25, e1, n1), (e0, n0 + 0.25, e0 + 0.25, n1 - 0.25), (e1 - 0.25, n0 + 0.25, e1, n1 - 0.25)):
        pp.caixa(q[0], q[1], topo, q[2], q[3], topo + 0.8)
    pp.fechar()
    vid = Lote(f"vizinho_{i:02d}_janelas", M_VIDRO, COL["vizinhos"])
    var = Lote(f"vizinho_{i:02d}_varandas", mat("viz_varandas", "#ece6d6"), COL["vizinhos"]) if v["cor"].endswith("varandas") else None
    for k in range(v["pisos"]):
        u = chao + 0.6 + k * pe
        for (a, b, plano, eixo, sinal) in ((e0, e1, n0, "E", -1), (e0, e1, n1, "E", 1), (n0, n1, e0, "N", -1), (n0, n1, e1, "N", 1)):
            comp = b - a
            nb = max(1, int(comp / 3.0))
            passo = comp / nb
            for j in range(nb):
                m0 = a + j * passo + (passo - 1.4) / 2
                f0, f1 = sorted((plano + sinal * 0.01, plano + sinal * 0.04))
                if REAL:
                    janela_real(vid, None, eixo, plano, sinal, m0, m0 + 1.4, u + 0.9, u + 2.2, False, True,
                                (f"vizinho_{i:02d}",), simples=True)
                elif eixo == "E":
                    vid.caixa(m0, f0, u + 0.9, m0 + 1.4, f1, u + 2.2)
                else:
                    vid.caixa(f0, m0, u + 0.9, f1, m0 + 1.4, u + 2.2)
            if var and eixo == "E" and k > 0:
                g0, g1 = sorted((plano, plano + sinal * 1.3))
                var.caixa(a, g0, u - 0.15, b, g1, u)
                var.caixa(a, (g1 - 0.1) if sinal > 0 else g0, u, b, g1 if sinal > 0 else g0 + 0.1, u + 1.0)
    vid.fechar()
    if var:
        var.fechar()
    return c


def intersetam(a, b):
    ea = (min(p[0] for p in a), max(p[0] for p in a), min(p[1] for p in a), max(p[1] for p in a))
    eb = (min(p[0] for p in b), max(p[0] for p in b), min(p[1] for p in b), max(p[1] for p in b))
    return ea[0] < eb[1] - 0.05 and eb[0] < ea[1] - 0.05 and ea[2] < eb[3] - 0.05 and eb[2] < ea[3] - 0.05


# ---------------------------------------------------------------- trees
def arvores_do_satelite(contornos):
    """Tree canopies read from the satellite captures (sitio.json "satelites": top views at a known scale): dark green
    pixels, in cells of ~1.5 m, filled with overlapping crowns 5 m apart; none on a building (+1 m). Heights 6-10 m,
    12-17 m inside sitio.json "zonas_arvores_altas" ([E0, E1, N0, N1] boxes, from the Google Earth 3D views). Replaces
    sitio.json "arvores" (written back, so the model no longer needs the images)."""
    rng = np.random.default_rng(7)
    edificios = [PR["contorno"]] + contornos
    caixas = [(min(p[0] for p in c) - 1, max(p[0] for p in c) + 1, min(p[1] for p in c) - 1, max(p[1] for p in c) + 1) for c in edificios]
    cand = []
    for s in D["satelites"]:
        a = pixels(os.path.join(PROJ, "referencias", s["ref"]))[::-1]         # rows top-down
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        lum = (r + g + b) / 3
        veg = (g > r * 1.04) & (g > b * 1.12) & (lum < 0.40) & (lum > 0.06)
        h, w = veg.shape
        k = 5
        for y in range(0, h - k, k):
            for x in range(0, w - k, k):
                if veg[y:y + k, x:x + k].mean() > 0.6:
                    E = s["centro"][0] + (x + k / 2 - w / 2) * s["m_px"]
                    N = s["centro"][1] - (y + k / 2 - h / 2) * s["m_px"]
                    if not any(c[0] < E < c[1] and c[2] < N < c[3] for c in caixas):
                        cand.append((E, N))
    rng.shuffle(cand)
    feitas = []
    for E, N in cand:
        if all((E - e) ** 2 + (N - n) ** 2 > 5.0 ** 2 for e, n, _, _ in feitas):
            alta = any(z[0] < E < z[1] and z[2] < N < z[3] for z in D.get("zonas_arvores_altas", []))
            feitas.append((E, N, round(float(rng.uniform(3.4, 4.8)), 2),
                           round(float(rng.uniform(12.0, 17.0) if alta else rng.uniform(6.0, 10.0)), 1)))
    D["arvores"] = [{"E": round(e, 2), "N": round(n, 2), "raio": r, "altura": h} for e, n, r, h in feitas]
    D["_arvores"] = "copas lidas no satélite (sitio_blender.py --arvores_satelite)"
    with open(os.path.join(PROJ, "dados", "sitio.json"), "w", encoding="utf-8") as f:
        json.dump(D, f, ensure_ascii=False, indent=1)
    print("árvores do satélite:", len(feitas), flush=True)


def arvores():
    tr = Lote("troncos", M_TRONCO, COL["arvores"])
    copas = [Lote(f"copas_{i}", M_FOLHA[i], COL["arvores"]) for i in range(3)]
    for i, t in enumerate(D["arvores"]):
        e, n, r = t["E"], t["N"], t["raio"]
        z = cota(e, n)
        H = t.get("altura") or min(2.0 * r + 3.5, 18.0)
        rz = min(0.5 * (H - 2.5), 1.1 * r)              # crown half-height: a broad crown down to ~2.5 m
        tr.caixa(e - 0.15, n - 0.15, z, e + 0.15, n + 0.15, z + H - 1.3 * rz)
        bm = copas[i % 3].bm
        res = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        mtx = Matrix.Translation((e, n, z + H - rz)) @ Matrix.Diagonal((r, r, rz, 1))
        bmesh.ops.transform(bm, matrix=mtx, verts=res["verts"])
    tr.fechar()
    for c in copas:
        ob = c.fechar()
        if ob:
            for p in ob.data.polygons:
                p.use_smooth = True


# ---------------------------------------------------------------- cameras and renders
def camara(nome, c):
    cd = bpy.data.cameras.new(nome)
    ob = bpy.data.objects.new("cam_" + nome, cd)
    COL["camaras"].objects.link(ob)
    if c["tipo"] == "orto":
        cd.type = "ORTHO"
        cd.ortho_scale = c["px"][0] * c["m_px"]
        cd.sensor_fit = "HORIZONTAL"
        ob.location = (c["centro"][0], c["centro"][1], 400)
        cd.clip_end = 1000
        return ob
    if c["tipo"] == "ge":
        h, t = math.radians(c["rumo"]), math.radians(c["inclinacao"])
        d = Vector((math.sin(t) * math.sin(h), math.sin(t) * math.cos(h), -math.cos(t)))
        pos = Vector(c["alvo"]) - c["distancia"] * d
        cd.sensor_fit = "VERTICAL"
        cd.angle = math.radians(c["vfov"])
    else:
        h, t = math.radians(c["rumo"]), math.radians(c["pitch"])
        d = Vector((math.sin(h) * math.cos(t), math.cos(h) * math.cos(t), math.sin(t)))
        pos = Vector(c["pos"])
        cd.sensor_fit = "HORIZONTAL"
        cd.angle = math.radians(c["hfov"])
    direita = Vector((math.cos(h), -math.sin(h), 0))
    cima = direita.cross(d)
    ob.matrix_world = Matrix((
        (direita.x, cima.x, -d.x, pos.x), (direita.y, cima.y, -d.y, pos.y), (direita.z, cima.z, -d.z, pos.z), (0, 0, 0, 1)))
    cd.clip_start, cd.clip_end = 0.3, 2000
    return ob


def luz_e_mundo():
    w = bpy.data.worlds.new("ceu")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (*lin("#c9d8e6"), 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.9
    CENA.world = w
    sd = bpy.data.lights.new("sol", "SUN")
    sd.energy = 3.2
    sd.angle = math.radians(1.0)
    so = bpy.data.objects.new("sol", sd)
    az, el = math.radians(200), math.radians(48)      # afternoon sun from the south-south-west, as in the captures
    so.rotation_euler = (Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
                         .to_track_quat("Z", "Y").to_euler())
    CENA.collection.objects.link(so)
    CENA.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
    CENA.view_settings.view_transform = "Standard"
    CENA.view_settings.look = "None"
    CENA.view_settings.exposure = 0.0
    CENA.render.image_settings.file_format = "PNG"
    try:
        CENA.eevee.taa_render_samples = 32
        CENA.eevee.use_shadows = True
        CENA.eevee.shadow_resolution_scale = 1.0
    except AttributeError:
        pass


def pixels(caminho):
    im = bpy.data.images.load(caminho, check_existing=False)
    w, h = im.size
    a = np.empty(w * h * 4, dtype=np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h, w, 4)


def gravar_jpg(arr, caminho):
    h, w = arr.shape[:2]
    im = bpy.data.images.new("tmp", w, h)
    im.pixels.foreach_set(arr.ravel())
    im.filepath_raw = caminho
    im.file_format = "JPEG"
    CENA.render.image_settings.quality = 90
    im.save()
    bpy.data.images.remove(im)


def renders():
    luz_e_mundo()
    COL["apartamentos"].hide_render = True
    pares = []
    for nome, c in D["camaras"].items():
        ob = camara(nome, c)
        CENA.camera = ob
        CENA.render.resolution_x, CENA.render.resolution_y = c["px"]
        CENA.render.resolution_percentage = 100
        CENA.render.filepath = os.path.join(SAIDA, f"render_{nome}.png")
        bpy.ops.render.render(write_still=True)
        ref = os.path.join(PROJ, "referencias", c["ref"])
        if os.path.exists(ref):
            a, b = pixels(ref), pixels(CENA.render.filepath)
            gravar_jpg(b, os.path.join(SAIDA, f"render_{nome}.jpg"))
            if a.shape[:2] == b.shape[:2]:
                sep = np.ones((a.shape[0], 6, 4), dtype=np.float32)
                comp = np.concatenate([a, sep, b], axis=1)
                comp[..., 3] = 1
                gravar_jpg(comp, os.path.join(SAIDA, f"comparacao_{nome}.jpg"))
                mist = 0.5 * a + 0.5 * b
                mist[..., 3] = 1
                gravar_jpg(mist, os.path.join(SAIDA, f"sobreposicao_{nome}.jpg"))
                pares.append(nome)
            else:
                AVISOS.append(f"{nome}: a referência tem {a.shape[1]}x{a.shape[0]} e o render {b.shape[1]}x{b.shape[0]}")
        print("render", nome, flush=True)
    COL["apartamentos"].hide_render = False
    if pares:                     # one sheet with every comparison, stacked (top of the sheet = first camera)
        cs = [pixels(os.path.join(SAIDA, f"comparacao_{n}.jpg")) for n in pares]
        w = max(c.shape[1] for c in cs)
        faixa = np.ones((12, w, 4), dtype=np.float32)
        linhas = []
        for c in cs[::-1]:        # Blender images are bottom-up
            if c.shape[1] < w:
                c = np.concatenate([c, np.ones((c.shape[0], w - c.shape[1], 4), dtype=np.float32)], axis=1)
            linhas += [c, faixa]
        gravar_jpg(np.concatenate(linhas[:-1], axis=0), os.path.join(SAIDA, "folha_comparacao.jpg"))
    return pares


# ================================================================ realistic mode (--realista)
# The sketch's geometry, made real (recessed windows with frames, shutters and sills; photographic CC0 materials;
# scanned trees), lit by Cycles on the CPU (sun at the page's direction + the sky HDR), then baked: every site mesh
# carries ONE texture of colour x light (direct + indirect) and is exported unlit. Only local CC0 assets are used.
ATIVOS = os.environ.get("DC_ATIVOS") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "_trabalho",
                                                     "assets", "polyhaven")
RAPIDO = "--rapido" in ARGV


def opcao(nome, padrao):
    return ARGV[ARGV.index(nome) + 1] if nome in ARGV and ARGV.index(nome) + 1 < len(ARGV) else padrao


ATLAS = {"predio": 4096, "janelas": 2048, "vizinhos": 2048, "chao": 2048}
ATLAS.update({k: int(v) for k, v in (p.split(":") for p in opcao("--atlas", "").split(",") if ":" in p)})
LUZ_FRACAO = {"predio": 0.5, "janelas": 0.5, "vizinhos": 1.0, "chao": 1.0}   # light map side / atlas side
AMOSTRAS = int(opcao("--amostras", "64"))
EXPOSICAO = float(opcao("--exposicao", "0.4"))
FATOR_SOL = float(opcao("--sol", "1.25"))
QUALIDADE = int(opcao("--qualidade", "85"))
if RAPIDO:
    ATLAS = {k: max(256, v // 8) for k, v in ATLAS.items()}
    AMOSTRAS = min(AMOSTRAS, 12)
TX = os.path.join(SAIDA, "texturas_reais")
VARIANTES = [("island_tree_01", 0.0), ("island_tree_02", 0.0), ("island_tree_01", 2.3)]   # scan, yaw (rad)
PREDIO_WEB = ["predio_corpo", "predio_nascente", "predio_cave", "platibanda", "cobertura", "paineis", "varandas",
              "janelas", "peitoris"]
CHAO_WEB = ["chao", "verde", "relva", "passeios", "caminhos", "ruas", "estacionamento", "linhas"]
TEMPOS = {}
T0 = time.time()
JAN_PREDIO = []                 # the building's windows (eixo, plano, sinal, a, b, s0, s1): one web quad each
JAN_VIZ = {}                    # neighbour body name -> its windows
PRE_BOOL = {}                   # neighbour body name -> its mesh before the window pockets (the web body)


def marca(etapa):
    TEMPOS[f"{etapa} (s desde o início)"] = round(time.time() - T0)
    print(f"[real] {etapa}: {round(time.time() - T0)} s desde o início", flush=True)


# ---------------------------------------------------------------- real windows (called while the sketch is built)
def recorte_fachada(eixo, plano, a, b, alvos):
    """Keep a window 0,12 m clear of the ends of the outline segment it is on (one opening in the data runs past the
    building's corner)."""
    if "predio_corpo" not in alvos:
        return a, b
    k = 0 if eixo == "N" else 1
    C = PR["contorno"]
    m = (a + b) / 2
    for p, q in zip(C, C[1:] + C[:1]):
        if abs(p[k] - plano) < 1e-3 and abs(q[k] - plano) < 1e-3:
            lo, hi = sorted((p[1 - k], q[1 - k]))
            if lo <= m <= hi:
                return max(a, lo + 0.12), min(b, hi - 0.12)
    return a, b


def fracao_estore():
    """How far a roller shutter is down (the Street View captures: about a third up, many half down, some closed)."""
    r = RNG_R.random()
    if r < 0.30:
        return 0.0
    if r < 0.70:
        return RNG_R.uniform(0.15, 0.55)
    if r < 0.90:
        return RNG_R.uniform(0.6, 0.92)
    return 1.0


def janela_real(vid, cx, eixo, plano, sinal, a, b, s0, s1, porta, sil, alvos, simples=False):
    """A real window: a pocket 0,16 m deep cut into the objects `alvos` (abrir_vaos), the glass 0,10 m behind the
    facade, a stone sill; unless `simples`, an aluminium frame with meeting stiles and a roller shutter lowered at random
    in its guides. Material slots: vid 0 glass, 1 shutter; cx 0 sill, 1 frame (without cx: vid 2 frame, 3 sill)."""
    a, b = recorte_fachada(eixo, plano, a, b, alvos)
    alvos = [x for x in alvos if x != "predio_nascente"]       # (the east faces are split off the body later)
    (JAN_VIZ.setdefault(alvos[0], []) if simples else JAN_PREDIO).append((eixo, plano, sinal, a, b, s0, s1))

    def C(lote, t0, t1, p0, p1, z0, z1, mi):          # t across the facade (outward +), p along it
        d0, d1 = sorted((plano + sinal * t0, plano + sinal * t1))
        if eixo == "N":
            lote.caixa(d0, p0, z0, d1, p1, z1, mi)
        else:
            lote.caixa(p0, d0, z0, p1, d1, z1, mi)
    d0, d1 = sorted((plano + sinal * 0.05, plano - sinal * 0.16))
    for alvo in alvos:
        VAOS_CORTES.setdefault(alvo, []).append((d0, a, s0, d1, b, s1) if eixo == "N" else (a, d0, s0, b, d1, s1))
    C(vid, -0.115, -0.105, a, b, s0, s1, 0)                              # glass
    if sil:
        C(cx or vid, -0.16, 0.05, a - 0.04, b + 0.04, s0 - 0.05, s0 + 0.005, 0 if cx else 3)
    if simples:
        return
    fr, mf, fw = (cx or vid), (1 if cx else 2), 0.05
    C(fr, -0.125, -0.065, a, a + fw, s0, s1, mf)                           # frame
    C(fr, -0.125, -0.065, b - fw, b, s0, s1, mf)
    C(fr, -0.125, -0.065, a + fw, b - fw, s1 - fw, s1, mf)
    C(fr, -0.125, -0.065, a + fw, b - fw, s0, s0 + (0.03 if porta else fw), mf)
    W = b - a
    folhas = 1 if W < 0.75 else (2 if W < 2.5 else 4)
    for k in range(1, folhas):                                             # meeting stiles of the sliding leaves
        x = a + W * k / folhas
        C(fr, -0.12, -0.07, x - 0.03, x + 0.03, s0 + fw, s1 - fw, mf)
    C(fr, -0.06, -0.03, a, a + 0.025, s0, s1, mf)                          # shutter guides
    C(fr, -0.06, -0.03, b - 0.025, b, s0, s1, mf)
    f = fracao_estore()
    if f > 0.02:
        C(vid, -0.052, -0.038, a + 0.012, b - 0.012, max(s0 + 0.003, s1 - (s1 - s0) * f), s1, 1)


# ---------------------------------------------------------------- geometry passes
def abrir_vaos():
    """The window pockets: one exact boolean difference per object with all its pockets."""
    for nome, caixas in VAOS_CORTES.items():
        ob = bpy.data.objects.get(nome)
        if ob is None or not caixas:
            continue
        bm = bmesh.new()
        for e0, n0, u0, e1, n1, u1 in caixas:
            v = [bm.verts.new(p) for p in ((e0, n0, u0), (e1, n0, u0), (e1, n1, u0), (e0, n1, u0),
                                           (e0, n0, u1), (e1, n0, u1), (e1, n1, u1), (e0, n1, u1))]
            for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
                bm.faces.new([v[i] for i in f])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new("_vaos")
        bm.to_mesh(me)
        bm.free()
        corte = bpy.data.objects.new("_vaos", me)
        CENA.collection.objects.link(corte)
        mod = ob.modifiers.new("vaos", "BOOLEAN")
        mod.operation, mod.solver, mod.object = "DIFFERENCE", "EXACT", corte
        with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
            bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(corte, do_unlink=True)
        bpy.data.meshes.remove(me)
    print("vãos abertos:", sum(len(c) for c in VAOS_CORTES.values()), "em", len(VAOS_CORTES), "objetos", flush=True)


def limpar_ocultas(solidos=None, contra=None):
    """Delete the faces nobody sees (inside a solid, under the ground, or against another face within 7 cm): no atlas
    space and no triangles spent on them. A face goes only when every sample point on it is hidden. `solidos`: the
    objects to clean (default: the building and the neighbours); `contra`: what hides them (default: the same + ground)."""
    from mathutils.bvhtree import BVHTree
    if solidos is None:
        solidos = [bpy.data.objects[n] for n in PREDIO_WEB if n in bpy.data.objects] + list(COL["vizinhos"].objects)
    chao = [o for o in COL["terreno"].objects if o.type == "MESH" and not o.name.startswith("_")]
    vs, ps = [], []
    for o in (contra if contra is not None else solidos) + chao:
        b = len(vs)
        vs.extend(o.matrix_world @ v.co for v in o.data.vertices)
        ps.extend([b + i for i in p.vertices] for p in o.data.polygons)
    arv = BVHTree.FromPolygons(vs, ps)

    def oculto(p, n):
        q = p + n * 0.002
        if q.z < cota(q.x, q.y) - 0.02:
            return True
        loc, nrm, _, dist = arv.ray_cast(q, n, 30.0)
        return loc is not None and (nrm.dot(n) > 0 or dist < 0.07)
    antes = depois = 0
    for o in solidos:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        antes += len(bm.faces)
        fora = []
        for f in bm.faces:
            c = f.calc_center_median()
            if all(oculto(p, f.normal) for p in [c] + [v.co.lerp(c, 0.15) for v in f.verts]):
                fora.append(f)
        bmesh.ops.delete(bm, geom=fora, context="FACES")
        depois += len(bm.faces)
        bm.to_mesh(o.data)
        bm.free()
    print(f"faces ocultas apagadas: {antes} -> {depois}", flush=True)


def r_lancis():
    """Granite kerbs along the roads (Cycles only: they show in the stills and are baked into the ground texture)."""
    polis = SUP.get("ruas") or []
    if not polis:
        return None
    tela = _tela() if D.get("mapas") else None

    def borda(e, n):
        if not tela:
            return False
        E0, N1, W, H, m = tela
        x, y = (e - E0) / m, (N1 - n) / m
        return x < 1.5 or y < 1.5 or x > W - 1.5 or y > H - 1.5
    L = Lote("lancis", mat("lancil", "#c4c1ba"), COL["terreno"])
    for p in polis:
        for i in range(len(p)):
            (e0, n0), (e1, n1) = p[i], p[(i + 1) % len(p)]
            comp = math.hypot(e1 - e0, n1 - n0)
            if comp < 0.3 or (borda(e0, n0) and borda(e1, n1)):
                continue
            ox, oy = (n1 - n0) / comp * 0.16, -(e1 - e0) / comp * 0.16       # right side = away from the road
            k = max(1, int(comp / 2))
            for j in range(k):
                a = (e0 + (e1 - e0) * j / k, n0 + (n1 - n0) * j / k)
                b = (e0 + (e1 - e0) * (j + 1) / k, n0 + (n1 - n0) * (j + 1) / k)
                z = cota((a[0] + b[0]) / 2)
                L.prisma([a, b, (b[0] + ox, b[1] + oy), (a[0] + ox, a[1] + oy)], z - 0.05, z + 0.14)
    return L.fechar()


def r_deformacao():
    """The ground atlas mapping: plan view (u = E, v = N), 60 % of the texels in the 120 m round the building."""
    obs = [bpy.data.objects[n] for n in CHAO_WEB if n in bpy.data.objects]
    co = np.concatenate([np.array([v.co[:] for v in o.data.vertices]) for o in obs])
    ce = sum(p[0] for p in PR["contorno"]) / len(PR["contorno"])
    cn = sum(p[1] for p in PR["contorno"]) / len(PR["contorno"])

    def eixo(lo, hi, c, R=60.0, f=0.6):
        a, b = max(lo + 1, c - R), min(hi - 1, c + R)
        fora = (a - lo) + (hi - b)
        ua = (1 - f) * (a - lo) / fora if fora > 0 else 0.0
        return [lo, a, b, hi], [0.0, ua, ua + f, 1.0]
    return (eixo(float(co[:, 0].min()) - 0.5, float(co[:, 0].max()) + 0.5, ce),
            eixo(float(co[:, 1].min()) - 0.5, float(co[:, 1].max()) + 0.5, cn))


def r_cortar_chao(DEF):
    """Split the ground meshes on the mapping's break lines (the mapping is linear inside every triangle)."""
    (xe, _), (xn, _) = DEF
    for nome in CHAO_WEB:
        o = bpy.data.objects.get(nome)
        if not o:
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        for x in xe[1:3]:
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(x, 0, 0), plane_no=(1, 0, 0))
        for y in xn[1:3]:
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, y, 0), plane_no=(0, 1, 0))
        bm.to_mesh(o.data)
        bm.free()


def r_chao_sem_sombra():
    """Degenerate ground faces out (the 2 m edge splits of the draped polygons leave zero-area triangles, which shade
    black in Cycles), every face up; the layers over the base ground (lawn, sidewalks, paths, roads, parking, lines) cast no
    shadow: their triangulations overlap here and there, and coincident triangles shadow each other black in Cycles
    (flat layers 3-14 cm apart have no shadow to cast; the base ground still closes the lower hemisphere)."""
    for nome in CHAO_WEB:
        o = bpy.data.objects.get(nome)
        if not o:
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        antes = len(bm.faces)
        bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges[:])
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_area() < 1e-6], context="FACES")
        for f in bm.faces:
            f.normal_update()
            if f.normal.z < 0:
                f.normal_flip()
        print(f"chão {nome}: {antes} -> {len(bm.faces)} faces (degeneradas fora)", flush=True)
        bm.to_mesh(o.data)
        bm.free()
        if nome != "chao":
            o.visible_shadow = False


def r_uv_planta(me, DEF, nome="bake"):
    (xe, ue), (xn, un) = DEF
    uv = me.uv_layers.new(name=nome)
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    li = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", li)
    uv.data.foreach_set("uv", np.column_stack([np.interp(co[li, 0], xe, ue), np.interp(co[li, 1], xn, un)]).ravel())
    return uv


# ---------------------------------------------------------------- materials (Cycles)
def pasta_ativo(nome):
    p = os.path.join(ATIVOS, nome)
    for r in ("4k", "2k"):
        if os.path.isdir(os.path.join(p, r)):
            return os.path.join(p, r)
    return p


MEDIAS = {}


def media_ativo(nome):
    """Mean linear luminance of an asset's colour photo (the tint keeps its grain around this mean)."""
    if nome not in MEDIAS:
        im = bpy.data.images.load(os.path.join(pasta_ativo(nome), "Diffuse.jpg"), check_existing=True)
        px = np.empty(im.size[0] * im.size[1] * 4, np.float32)
        im.pixels.foreach_get(px)
        c = px.reshape(-1, 4)[::7, :3]
        c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
        MEDIAS[nome] = max(float((c @ np.array([0.2126, 0.7152, 0.0722])).mean()), 0.02)
    return MEDIAS[nome]


def cor_lin(h):
    return (*lin(h), 1.0)


def _sk(col, ident):
    return next(s for s in col if s.identifier == ident)


class Nos:
    """A small node-tree builder (object coordinates = world: every site mesh sits at the origin)."""
    def __init__(self, nome):
        self.m = bpy.data.materials.new(nome)
        self.m.use_nodes = True
        self.t = self.m.node_tree
        self.t.nodes.clear()
        self.out = self.t.nodes.new("ShaderNodeOutputMaterial")
        self.b = self.t.nodes.new("ShaderNodeBsdfPrincipled")
        self.t.links.new(self.b.outputs[0], self.out.inputs[0])
        self._p = None

    def no(self, tipo):
        return self.t.nodes.new(tipo)

    def ln(self, a, b):
        self.t.links.new(a, b)

    def entra(self, sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.ln(v, sock)
        elif isinstance(v, str):
            sock.default_value = cor_lin(v)
        else:
            sock.default_value = v

    def pos(self):
        if self._p is None:
            self._p = self.no("ShaderNodeTexCoord").outputs["Object"]
        return self._p

    def xyz(self):
        s = self.no("ShaderNodeSeparateXYZ")
        self.ln(self.pos(), s.inputs[0])
        return s.outputs

    def vec(self, tam, esticar=(1, 1, 1)):
        mp = self.no("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = tuple(e / tam for e in esticar)
        self.ln(self.pos(), mp.inputs["Vector"])
        return mp.outputs[0]

    def img(self, ativo, mapa, tam, cor=True):
        t = self.no("ShaderNodeTexImage")
        t.image = bpy.data.images.load(os.path.join(pasta_ativo(ativo), mapa), check_existing=True)
        t.image.colorspace_settings.name = "sRGB" if cor else "Non-Color"
        t.projection, t.projection_blend = "BOX", 0.2
        self.ln(self.vec(tam), t.inputs["Vector"])
        return t

    def mat(self, op, a, b=0.0, c=0.0, clamp=False):
        m = self.no("ShaderNodeMath")
        m.operation, m.use_clamp = op, clamp
        for i, v in enumerate((a, b, c)):
            self.entra(m.inputs[i], v)
        return m.outputs[0]

    def faixa(self, v, de0, de1, para0, para1, clamp=True):
        r = self.no("ShaderNodeMapRange")
        r.clamp = clamp
        self.entra(r.inputs["Value"], v)
        r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = de0, de1
        r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = para0, para1
        return r.outputs["Result"]

    def mistura(self, a, b, fac, tipo="MIX"):
        m = self.no("ShaderNodeMix")
        m.data_type, m.blend_type = "RGBA", tipo
        self.entra(_sk(m.inputs, "Factor_Float"), fac)
        self.entra(_sk(m.inputs, "A_Color"), a)
        self.entra(_sk(m.inputs, "B_Color"), b)
        return _sk(m.outputs, "Result_Color")

    def ruido(self, escala, detalhe=3.0, esticar=(1, 1, 1)):
        n = self.no("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 1.0
        n.inputs["Detail"].default_value = detalhe
        self.ln(self.vec(1.0 / escala, esticar), n.inputs["Vector"])
        return n.outputs["Fac"]

    def valor(self, c, v, sat=1.0):
        h = self.no("ShaderNodeHueSaturation")
        self.entra(h.inputs["Value"], v)
        h.inputs["Saturation"].default_value = sat
        self.ln(c, h.inputs["Color"])
        return h.outputs["Color"]

    def tinta(self, ativo, tam, cor, contraste):
        """The photo's light and dark (luminance round its mean) on our colour."""
        d = self.img(ativo, "Diffuse.jpg", tam)
        bw = self.no("ShaderNodeRGBToBW")
        self.ln(d.outputs["Color"], bw.inputs[0])
        k = self.faixa(bw.outputs[0], 0.0, 2.0 * media_ativo(ativo), 1.0 - contraste, 1.0 + contraste)   # bounded
        return self.mistura(cor, k, 1.0, "MULTIPLY")

    def relevo(self, ativo, tam, forca):
        """Relief from the photo's luminance through a Bump node (a tangent-space normal map would need UVs, and the
        textures here are box-projected in object space)."""
        t = self.img(ativo, "Diffuse.jpg", tam)
        bw = self.no("ShaderNodeRGBToBW")
        self.ln(t.outputs["Color"], bw.inputs[0])
        bp = self.no("ShaderNodeBump")
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.5 * forca, 0.004
        self.ln(bw.outputs[0], bp.inputs["Height"])
        self.ln(bp.outputs["Normal"], self.b.inputs["Normal"])

    def fim(self, c, rug):
        self.ln(c, self.b.inputs["Base Color"])
        self.entra(self.b.inputs["Roughness"], rug)
        return self.m


def m_reboco(nome, cor, ativo="plastered_wall_04", tam=3.2, contraste=0.30, manchas=0.10, escorrido=0.0, topo=None,
             relevo=0.6):
    """Render (plaster) in our colour: the photo's grain, large soft patches, and dirt run-off streaks from the top
    (strongest on west faces, as the west facade in Street View)."""
    s = Nos(nome)
    c = s.tinta(ativo, tam, cor, contraste)
    c = s.valor(c, s.faixa(s.ruido(0.22, 3.0), 0.3, 0.7, 1.0 - manchas, 1.0 + manchas))
    if escorrido:
        P = s.xyz()
        topo = topo if topo is not None else nivel(PR["pisos"]) + 0.6
        risca = s.faixa(s.ruido(1.0, 5.0, (1.6, 1.6, 0.05)), 0.52, 0.76, 0.0, 1.0)
        alto = s.faixa(P[2], topo - 10.0, topo - 0.2, 0.15, 1.0)
        nx = s.no("ShaderNodeSeparateXYZ")
        s.ln(s.no("ShaderNodeNewGeometry").outputs["Normal"], nx.inputs[0])
        poente = s.faixa(nx.outputs[0], -0.9, -0.2, 1.0, 0.3)
        vertical = s.faixa(s.mat("ABSOLUTE", nx.outputs[2]), 0.3, 0.7, 1.0, 0.0)
        f = s.mat("MULTIPLY", s.mat("MULTIPLY", risca, alto), s.mat("MULTIPLY", poente, vertical))
        c = s.mistura(c, "#7d776c", s.mat("MULTIPLY", f, escorrido), "MULTIPLY")
    if relevo:
        s.relevo(ativo, tam, relevo)
    return s.fim(c, 0.88)


def m_tijolo(nome, cor, chao, pe=2.9):
    """Face brick (procedural: no brick scan in the library) with the concrete slab bands at every floor."""
    s = Nos(nome)
    P = s.xyz()
    uv = s.no("ShaderNodeCombineXYZ")
    s.ln(s.mat("ADD", P[0], P[1]), uv.inputs[0])
    s.ln(P[2], uv.inputs[1])
    br = s.no("ShaderNodeTexBrick")
    br.offset = 0.5
    s.ln(uv.outputs[0], br.inputs["Vector"])
    cl = lin(cor)
    br.inputs["Color1"].default_value = (*[x * 0.80 for x in cl], 1.0)
    br.inputs["Color2"].default_value = (*[min(1.0, x * 1.12) for x in cl], 1.0)
    br.inputs["Mortar"].default_value = cor_lin("#b5ab9d")
    for k, v in (("Scale", 1.0), ("Mortar Size", 0.010), ("Mortar Smooth", 0.1), ("Brick Width", 0.24), ("Row Height", 0.075)):
        br.inputs[k].default_value = v
    c = s.mistura(br.outputs["Color"], s.img("plastered_wall_04", "Diffuse.jpg", 2.0).outputs["Color"], 0.22, "OVERLAY")
    c = s.valor(c, s.faixa(s.ruido(0.2, 3.0), 0.3, 0.7, 0.9, 1.1), sat=1.25)      # (AgX takes some saturation)
    zr = s.mat("DIVIDE", s.mat("ADD", P[2], 0.25 - (chao + 0.6)), pe)
    banda = s.mat("LESS_THAN", s.mat("FRACT", zr), 0.30 / pe)
    c = s.mistura(c, s.tinta("concrete_floor_02", 2.0, "#bcb5a7", 0.3), banda)
    s.relevo("plastered_wall_04", 2.0, 0.5)
    return s.fim(c, 0.88)


def m_vidro(nome, persiana=None):
    """Window glass: dark, a curtain behind some panes (random per pane); in the bake ('modo_bake' = 1) a share of the
    sky's reflection, which an unlit texture cannot follow. persiana = (floor level, storey height): the neighbours'
    roller shutters drawn in the glass at random heights (they have no shutter geometry)."""
    s = Nos(nome)
    r = s.no("ShaderNodeNewGeometry").outputs["Random Per Island"]
    c = s.mistura("#1c252d", "#3b4752", r)
    cort = s.mistura("#a59d8e", "#cdc4b2", s.mat("FRACT", s.mat("MULTIPLY", r, 7.3)))
    c = s.mistura(c, cort, s.mat("GREATER_THAN", r, 0.80))
    bk = s.no("ShaderNodeValue")
    bk.name = bk.label = "modo_bake"
    bk.outputs[0].default_value = 0.0
    c = s.mistura(c, "#7c8998", s.mat("MULTIPLY", bk.outputs[0], 0.32))
    rug = 0.03
    if persiana:
        chao, pe = persiana
        P = s.xyz()
        zl = s.mat("SUBTRACT", s.mat("MULTIPLY", s.mat("FRACT", s.mat("DIVIDE", s.mat("SUBTRACT", P[2], chao + 0.6), pe)), pe), 0.9)
        fsh = s.mat("FRACT", s.mat("MULTIPLY", r, 13.7))
        limite = s.mat("MULTIPLY", s.mat("SUBTRACT", 1.0, s.mat("MULTIPLY", fsh, 0.95)), 1.3)
        tem = s.mat("MULTIPLY", s.mat("GREATER_THAN", zl, limite), s.mat("GREATER_THAN", fsh, 0.28))
        ripa = s.faixa(s.mat("FRACT", s.mat("DIVIDE", P[2], 0.05)), 0.0, 0.2, 0.6, 1.0)
        c = s.mistura(c, s.mistura("#d6cdbd", ripa, 1.0, "MULTIPLY"), tem)
        rug = s.faixa(tem, 0.0, 1.0, 0.03, 0.6)
    s.b.inputs["IOR"].default_value = 1.5
    return s.fim(c, rug)


def m_estore(nome, cor):
    """A roller shutter: slats 45 mm, a dark line at every joint, a slight tone per window."""
    s = Nos(nome)
    fr = s.mat("FRACT", s.mat("DIVIDE", s.xyz()[2], 0.045))
    var = s.faixa(s.no("ShaderNodeNewGeometry").outputs["Random Per Island"], 0.0, 1.0, 0.92, 1.06)
    c = s.mistura(cor, s.mat("MULTIPLY", s.faixa(fr, 0.0, 0.16, 0.55, 1.0), var), 1.0, "MULTIPLY")
    bp = s.no("ShaderNodeBump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.25, 0.003
    s.ln(fr, bp.inputs["Height"])
    s.ln(bp.outputs["Normal"], s.b.inputs["Normal"])
    return s.fim(c, 0.5)


def m_simples(nome, cor, rug=0.4):
    s = Nos(nome)
    s.b.inputs["Base Color"].default_value = cor_lin(cor)
    s.b.inputs["Roughness"].default_value = rug
    return s.m


def m_pedra(nome, cor, ativo="concrete_floor_02", tam=1.0, contraste=0.25):
    s = Nos(nome)
    c = s.tinta(ativo, tam, cor, contraste)
    s.relevo(ativo, tam, 0.4)
    return s.fim(c, 0.7)


def m_cobertura(nome, cor):
    """A flat roof: worn concrete / membrane, large patches and darker stains."""
    s = Nos(nome)
    c = s.tinta("concrete_floor_02", 4.0, cor, 0.35)
    c = s.valor(c, s.faixa(s.ruido(0.15, 4.0), 0.3, 0.7, 0.78, 1.15))
    c = s.mistura(c, "#6f6c66", s.faixa(s.ruido(0.6, 2.0), 0.55, 0.7, 0.0, 0.35), "MULTIPLY")
    s.relevo("concrete_floor_02", 4.0, 0.5)
    return s.fim(c, 0.9)


def m_pavimento(nome, cor, ativo, tam, contraste=0.45, manchas=0.08):
    s = Nos(nome)
    c = s.tinta(ativo, tam, cor, contraste)
    c = s.valor(c, s.faixa(s.ruido(0.08, 3.0), 0.3, 0.7, 1.0 - manchas, 1.0 + manchas))
    s.relevo(ativo, tam, 0.6)
    return s.fim(c, 0.9)


def m_relva(nome):
    """Lawn in a measured green (the scans here are brownish: only their grain is used), two grains mixed in patches,
    drier patches."""
    s = Nos(nome)
    a = s.tinta("leafy_grass", 2.0, "#6f8a4a", 0.45)
    b = s.tinta("grass_ground", 2.5, "#7a8a50", 0.45)
    c = s.mistura(a, b, s.faixa(s.ruido(0.08, 3.0), 0.35, 0.65, 0.0, 1.0))
    c = s.mistura(c, "#a39a6a", s.faixa(s.ruido(0.035, 2.0), 0.55, 0.7, 0.0, 0.35))
    c = s.valor(c, s.faixa(s.ruido(0.15, 3.0), 0.3, 0.7, 0.9, 1.08))
    s.relevo("leafy_grass", 2.0, 0.5)
    return s.fim(c, 0.95)


def m_chao_geral(nome):
    """The rest of the ground (yards, gardens, under the trees): mostly rough grass, as the satellite and Google Earth
    show green between the buildings, with worn bare earth and a few concrete yards in patches (the scans' grain on
    measured colours: the sparse-grass photo is almost black soil)."""
    s = Nos(nome)
    c = s.mistura(s.tinta("grass_ground", 2.5, "#71834a", 0.45), s.tinta("sparse_grass", 2.0, "#7b8654", 0.5),
                  s.faixa(s.ruido(0.08, 3.0), 0.35, 0.65, 0.0, 1.0))
    c = s.mistura(c, s.tinta("dry_ground_01", 4.0, "#8f8068", 0.45), s.faixa(s.ruido(0.05, 3.0), 0.58, 0.7, 0.0, 0.9))
    c = s.mistura(c, s.tinta("concrete_floor_02", 3.0, "#b9b3a5", 0.35), s.faixa(s.ruido(0.03, 2.0), 0.64, 0.74, 0.0, 1.0))
    c = s.valor(c, s.faixa(s.ruido(0.15, 3.0), 0.3, 0.7, 0.9, 1.06))
    s.relevo("grass_ground", 2.5, 0.5)
    return s.fim(c, 0.94)


def m_asfalto(nome, cor):
    s = Nos(nome)
    c = s.tinta("asphalt_02", 3.0, cor, 0.55)
    c = s.valor(c, s.faixa(s.ruido(0.06, 3.0), 0.3, 0.7, 0.88, 1.1))
    s.relevo("asphalt_02", 3.0, 0.5)
    return s.fim(c, 0.9)


def m_linha(nome):
    s = Nos(nome)
    c = s.mistura("#ecebe4", "#8d8f90", s.faixa(s.ruido(2.0, 4.0), 0.55, 0.75, 0.0, 0.6))
    return s.fim(c, 0.6)


def atribuir(ob, mats, classe=None):
    me = ob.data
    me.materials.clear()
    for m in mats:
        me.materials.append(m)
    if classe:
        for p in me.polygons:
            p.material_index = classe(p, me)


def _largura(p, me):
    co = [me.vertices[i].co for i in p.vertices]
    return min(max(c.x for c in co) - min(c.x for c in co), max(c.y for c in co) - min(c.y for c in co))


def topo_pedra(p, me):                 # parapets: the top is a stone coping
    return 1 if p.normal.z > 0.5 else 0


def cobertura_classe(p, me):           # roof: the flat faces roof, the plant room walls render
    return 1 if abs(p.normal.z) < 0.5 else 0


def varanda_classe(p, me):             # balconies: narrow tops = coping, wide tops = floor tiles
    if p.normal.z > 0.5:
        return 1 if _largura(p, me) < 0.2 else 2
    return 0


def materiais_reais():
    """Every site mesh gets its real material(s); the building, the neighbours and the ground use separate copies
    (each group bakes into its own atlas)."""
    cores = PR["cores"]
    corpo = m_reboco("P_reboco_poente", cores["poente"], escorrido=0.4)
    nasc = m_reboco("P_reboco_nascente", cores["nascente"], escorrido=0.12)
    cave = m_reboco("P_cave", cores["cave"], ativo="brushed_concrete", tam=2.5, contraste=0.25, escorrido=0.2)
    pain = m_reboco("P_paineis", cores["paineis"], ativo="painted_plaster_wall", tam=2.0, contraste=0.2, manchas=0.06,
                    escorrido=0.35)
    var = m_reboco("P_varandas", cores["varandas"], contraste=0.25, escorrido=0.1)
    pedra = m_pedra("P_pedra", "#d4cdbf")
    piso = m_pavimento("P_piso_varanda", "#a89a88", "large_grey_tiles", 1.5, 0.3)
    obj = bpy.data.objects.get

    def por(nome, mats, classe=None):
        if obj(nome):
            atribuir(obj(nome), mats, classe)
    por("predio_corpo", [corpo])
    por("predio_nascente", [nasc])
    por("predio_cave", [cave])
    por("platibanda", [corpo, pedra], topo_pedra)
    por("cobertura", [m_cobertura("P_cobertura", "#b4b3ae"), corpo], cobertura_classe)
    por("paineis", [pain])
    por("varandas", [var, pedra, piso], varanda_classe)
    por("janelas", [m_vidro("P_vidro"), m_estore("P_estore", "#d5cab6")])
    por("peitoris", [pedra, m_simples("P_aluminio", "#3a3c3d", 0.35)])
    v_cob, v_cobv = m_cobertura("V_cobertura", "#b3b1ab"), m_cobertura("V_cobertura_vermelha", "#9a4b3d")
    v_pedra = m_pedra("V_pedra", "#cfc9bd")
    v_var = m_reboco("V_varandas", "#ece6d6", contraste=0.25, escorrido=0.1)
    v_est, v_alu = m_estore("V_estore", "#d6cdbd"), m_simples("V_aluminio", "#e3e2dc")
    for i, v in enumerate(D["vizinhos"]):
        chao = max(cota(e) for e, _ in v["contorno"])
        cor = CORES.get(v["cor"], "#d8d6cf")
        if v["cor"].startswith("tijolo"):
            cv = m_tijolo(f"V_corpo_{i:02d}", cor, chao)
        else:
            cv = m_reboco(f"V_corpo_{i:02d}", cor, escorrido=0.3, topo=chao + 0.6 + v["pisos"] * 2.9 + 0.8)
        por(f"vizinho_{i:02d}", [cv])
        por(f"vizinho_{i:02d}_platibanda", [cv, v_pedra], topo_pedra)
        por(f"vizinho_{i:02d}_cobertura", [v_cobv if v["cobertura"] == "plana_vermelha" else v_cob])
        por(f"vizinho_{i:02d}_janelas", [m_vidro(f"V_vidro_{i:02d}", (chao, 2.9)), v_est, v_alu, v_pedra])
        por(f"vizinho_{i:02d}_varandas", [v_var, v_pedra], topo_pedra)
    relva = m_relva("C_relva")
    por("chao", [m_chao_geral("C_chao")])
    por("relva", [relva])
    por("verde", [relva])
    por("passeios", [m_pavimento("C_passeio", "#d3d0c8", "concrete_pavers_02", 2.0, 0.45)])
    por("caminhos", [m_pavimento("C_caminho", "#cfc7b6", "concrete_pavers_02", 1.5, 0.4)])
    por("ruas", [m_asfalto("C_asfalto", "#6c6f72")])
    por("estacionamento", [m_pavimento("C_cubos", "#8d8983", "concrete_pavers_02", 0.9, 0.5)])
    por("linhas", [m_linha("C_linha")])
    por("lancis", [m_pedra("C_lancil", "#c2bfb7", tam=0.8)])


# ---------------------------------------------------------------- trees, light, scene
def arvores_reais():
    """The surveyed trees as Poly Haven scans (CC0; the same as the interiors' window views): one instance per tree,
    scaled to its height and crown (crown 0,8-1,6 x the height ratio), pushed off the buildings (shrunk if still too
    close). Returns ([(variant, E, N, z, sx, sz)], [(lo, hi, trunk_xy, trunk_r)] per variant), or None without the scans."""
    protos = {}
    for aid in sorted({a for a, _ in VARIANTES}):
        pasta = os.path.join(ATIVOS, aid)
        if not os.path.isdir(pasta):
            AVISOS.append(f"sem o scan {aid}: ficam as copas do esboço")
            return None
        antes = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(pasta, next(f for f in os.listdir(pasta) if f.endswith(".gltf"))))
        novos = [o for o in bpy.data.objects if o not in antes]
        bpy.context.view_layer.update()
        col = bpy.data.collections.new("_scan_" + aid)
        CENA.collection.children.link(col)
        pts = []
        for o in novos:
            mw = o.matrix_world.copy()
            o.parent = None
            o.matrix_world = mw
            for c in list(o.users_collection):
                c.objects.unlink(o)
            col.objects.link(o)
            if o.type == "MESH":
                a = np.empty(len(o.data.vertices) * 3, np.float32)
                o.data.vertices.foreach_get("co", a)
                M4 = np.array(mw)
                pts.append(a.reshape(-1, 3) @ M4[:3, :3].T + M4[:3, 3])
        CENA.view_layers[0].layer_collection.children[col.name].exclude = True
        protos[aid] = {"col": col, "co": np.concatenate(pts)[::5]}
    VB = []
    for aid, yaw in VARIANTES:
        co = protos[aid]["co"]
        c, s = math.cos(yaw), math.sin(yaw)
        x, y = co[:, 0] * c - co[:, 1] * s, co[:, 0] * s + co[:, 1] * c
        r = np.column_stack([x, y, co[:, 2]])
        baixo = r[r[:, 2] < 0.4]
        txy = baixo[:, :2].mean(axis=0)
        tr = float(np.median(np.hypot(*(baixo[:, :2] - txy).T))) if len(baixo) else 0.1
        VB.append((r.min(axis=0), r.max(axis=0), txy, tr))
    caixas = [(min(p[0] for p in c), max(p[0] for p in c), min(p[1] for p in c), max(p[1] for p in c))
              for c in [PR["contorno"]] + [v["contorno"] for v in D["vizinhos"]]]

    def perto(e, n):
        best = None
        for e0, e1, n0, n1 in caixas:
            qx, qy = min(max(e, e0), e1), min(max(n, n0), n1)
            d = math.hypot(e - qx, n - qy)
            if best is None or d < best[0]:
                best = (d, qx, qy)
        return best
    col = colecao("arvores_reais")
    out, movidas, encolhidas = [], 0, 0
    for i, t in enumerate(D["arvores"]):
        H = t.get("altura") or min(2.0 * t["raio"] + 3.5, 18.0)
        v = (0 if i % 2 == 0 else 2) if H > 11 else i % 3
        lo, hi, _, _ = VB[v]
        hs, ws = float(hi[2] - lo[2]), float(max(hi[0] - lo[0], hi[1] - lo[1]))
        sz = H / hs
        sx = min(max(2.1 * t["raio"] / ws, sz / 1.6), sz / 0.8)
        e, n = t["E"], t["N"]
        for _ in range(3):
            d, qx, qy = perto(e, n)
            r = 0.85 * sx * ws / 2
            if d >= r or d < 1e-6:
                break
            k = min(r - d, 2.5) / d
            e, n = e + (e - qx) * k, n + (n - qy) * k
            movidas += 1
        d = perto(e, n)[0]
        r = 0.85 * sx * ws / 2
        if 1e-6 < d < r:
            sx *= max(0.55, d / r)
            sz = min(sz, sx * 1.6)
            encolhidas += 1
        z = cota(e, n) - 0.03
        inst = bpy.data.objects.new(f"arvore_{i:03d}", None)
        inst.instance_type = "COLLECTION"
        inst.instance_collection = protos[VARIANTES[v][0]]["col"]
        inst.location, inst.rotation_euler, inst.scale = (e, n, z), (0, 0, VARIANTES[v][1]), (sx, sx, sz)
        col.objects.link(inst)
        out.append((v, e, n, z, sx, sz))
    for o in COL["arvores"].objects:
        o.hide_render = True
    print(f"árvores reais: {len(out)} ({movidas} afastamentos, {encolhidas} encolhidas)", flush=True)
    return out, VB, protos


def r_cena():
    CENA.render.engine = "CYCLES"
    try:
        bpy.context.preferences.addons["cycles"].preferences.compute_device_type = "NONE"
    except Exception:  # noqa: BLE001
        pass
    CENA.cycles.device = "CPU"                      # the GPU is kept for the interior renders
    CENA.render.threads_mode = "FIXED"
    CENA.render.threads = max(1, (os.cpu_count() or 4) - 1)
    CENA.cycles.use_denoising = True
    CENA.cycles.denoiser = "OPENIMAGEDENOISE"
    c = CENA.cycles
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = 8, 3, 2, 2
    c.transparent_max_bounces = 12
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 10.0
    CENA.view_settings.view_transform = "AgX"
    try:
        CENA.view_settings.look = opcao("--look", "None")
    except TypeError:
        pass
    CENA.view_settings.exposure = EXPOSICAO
    CENA.render.film_transparent = False


def luz_real():
    """Sun at the page's direction (azimuth 200°, elevation 48°) + the sky HDR with its own sun painted out (and turned
    so its bright side is towards our sun); the sun's strength is the HDR sun's irradiance x --sol."""
    w = bpy.data.worlds.new("ceu_real")
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    az, el = math.radians(200), math.radians(48)
    alvo = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
    forca, cor = 3.5, (1.0, 0.95, 0.88)
    hdr = os.path.join(ATIVOS, "kloofendal_38d_partly_cloudy_puresky", "kloofendal_38d_partly_cloudy_puresky_2k.hdr")
    if os.path.exists(hdr):
        im = bpy.data.images.load(hdr)
        W, H = im.size
        px = np.empty(W * H * 4, np.float32)
        im.pixels.foreach_get(px)
        px = px.reshape(H, W, 4)
        pl = np.array([0.2126, 0.7152, 0.0722], np.float32)
        lum = px[..., :3] @ pl
        elv = (np.arange(H) + 0.5) / H * math.pi - math.pi / 2
        dom = np.broadcast_to(((math.pi / H) * (2 * math.pi / W) * np.cos(elv))[:, None], lum.shape)
        cima = np.broadcast_to((elv > 0)[:, None], lum.shape)
        sol = dilatar(lum > max(float(np.percentile(lum[cima], 99.9)), 20 * float(np.median(lum[cima]))), 3)
        anel = dilatar(sol, 8) & ~sol
        rep = np.median(px[anel][:, :3], axis=0)
        rgb = ((px[..., :3] - rep) * (dom * sol)[..., None]).reshape(-1, 3).sum(axis=0)
        forca = float(rgb @ pl) * FATOR_SOL
        cor = tuple(0.5 + 0.5 * float(x) for x in np.clip(rgb / max(float(rgb.max()), 1e-6), 0, 1))  # half-way to
        #   white: the HDR's late sun is warmer than the references' (the facades came out cream instead of grey)
        r_, c_ = np.unravel_index(int(np.argmax(lum)), lum.shape)
        u, v = (c_ + 0.5) / W, (r_ + 0.5) / H
        fi, e_ = math.pi - 2 * math.pi * u, (v - 0.5) * math.pi        # Cycles' equirectangular convention
        h = Vector((math.cos(fi) * math.cos(e_), math.sin(fi) * math.cos(e_), math.sin(e_)))
        px[sol, :3] = rep
        novo = bpy.data.images.new("ceu_sem_sol", W, H, alpha=False, float_buffer=True)
        novo.pixels.foreach_set(px.ravel())
        caminho = os.path.join(TX, "ceu_sem_sol.hdr")
        novo.filepath_raw, novo.file_format = caminho, "HDR"
        novo.save()
        bpy.data.images.remove(novo)
        bpy.data.images.remove(im)
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(caminho)
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0, 0, math.atan2(h.y, h.x) - math.atan2(alvo.y, alvo.x))
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
        nt.links.new(env.outputs["Color"], bg.inputs["Color"])
        print(f"céu: sol do HDR a {math.degrees(e_):.0f}° de elevação, irradiância {forca / FATOR_SOL:.2f}", flush=True)
    else:
        bg.inputs["Color"].default_value = (*lin("#c9d8e6"), 1)
        AVISOS.append("sem o HDR do céu: céu liso")
    bg.inputs["Strength"].default_value = float(opcao("--ceu", "1.0"))
    CENA.world = w
    sd = bpy.data.lights.new("sol_real", "SUN")
    sd.energy, sd.color, sd.angle = forca, cor, math.radians(0.55)
    so = bpy.data.objects.new("sol_real", sd)
    so.rotation_euler = alvo.to_track_quat("Z", "Y").to_euler()
    CENA.collection.objects.link(so)
    TEMPOS["sol_forca"] = round(forca, 2)
    print(f"sol: força {forca:.2f}, cor {tuple(round(x, 3) for x in cor)}", flush=True)


# ---------------------------------------------------------------- Cycles stills
def r_stills():
    sel = [c for c in opcao("--camaras", "").split(",") if c] or list(D["camaras"])
    CENA.cycles.samples = int(opcao("--amostras_imagens", "16" if RAPIDO else "128"))
    CENA.render.image_settings.file_format = "JPEG"
    CENA.render.image_settings.quality = 92
    pares = []
    for nome in sel:
        c = D["camaras"][nome]
        CENA.camera = camara(nome, c)
        CENA.render.resolution_x, CENA.render.resolution_y = c["px"]
        CENA.render.resolution_percentage = 50 if RAPIDO else 100
        f = os.path.join(SAIDA, f"real_{nome}.jpg")
        CENA.render.filepath = f
        t = time.time()
        bpy.ops.render.render(write_still=True)
        TEMPOS[f"imagem {nome}"] = round(time.time() - t)
        print(f"imagem {nome}: {TEMPOS[f'imagem {nome}']} s", flush=True)
        ref = os.path.join(PROJ, "referencias", c["ref"])
        if os.path.exists(ref) and not RAPIDO:
            a, b = pixels(ref), pixels(f)
            if a.shape[:2] == b.shape[:2]:
                comp = np.concatenate([a, np.ones((a.shape[0], 6, 4), dtype=np.float32), b], axis=1)
                comp[..., 3] = 1
                gravar_jpg(comp, os.path.join(SAIDA, f"real_comparacao_{nome}.jpg"))
                pares.append(nome)
    if pares:
        cs = [pixels(os.path.join(SAIDA, f"real_comparacao_{n}.jpg")) for n in pares]
        w = max(c.shape[1] for c in cs)
        linhas = []
        for c in cs[::-1]:
            if c.shape[1] < w:
                c = np.concatenate([c, np.ones((c.shape[0], w - c.shape[1], 4), dtype=np.float32)], axis=1)
            linhas += [c, np.ones((12, w, 4), dtype=np.float32)]
        gravar_jpg(np.concatenate(linhas[:-1], axis=0), os.path.join(SAIDA, "real_folha.jpg"))
    return pares


# ---------------------------------------------------------------- tree impostors for the web
def sangrar(a, n=24):
    """Leaf colours pushed into the transparent pixels around them (no dark fringe when the page filters the atlas)."""
    rgb, m = a[..., :3].copy(), a[..., 3] > 0.02
    if not m.any():
        return a
    for _ in range(n):
        acc, cnt = np.zeros_like(rgb), np.zeros(m.shape, np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            mm = np.roll(np.roll(m, dy, 0), dx, 1)
            acc += np.roll(np.roll(rgb, dy, 0), dx, 1) * mm[..., None]
            cnt += mm
        novo = ~m & (cnt > 0)
        if not novo.any():
            break
        rgb[novo] = acc[novo] / cnt[novo][:, None]
        m |= novo
    rgb[~m] = rgb[m].mean(axis=0)
    out = a.copy()
    out[..., :3] = rgb
    return out


def r_impostores(VB, protos):
    """Each tree variant rendered by Cycles under the same sun and sky, alone (a ground plane only bounces light):
    orthographic views from S, W, N, E and above, alpha kept, into one 4 x 4 atlas (WebP with alpha)."""
    px = 128 if RAPIDO else int(opcao("--px_arvore", "512"))
    vis = {c.name: c.hide_render for c in CENA.collection.children}
    for c in CENA.collection.children:
        if not c.name.startswith("_scan_"):         # the scans are instanced from their (excluded) collections
            c.hide_render = True
    col = bpy.data.collections.new("_impostor")
    CENA.collection.children.link(col)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=40.0)
    me = bpy.data.meshes.new("_chao_imp")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m_simples("_chao_imp", "#5f6650", 1.0))
    chao = bpy.data.objects.new("_chao_imp", me)
    chao.visible_camera = chao.visible_shadow = chao.visible_glossy = chao.visible_transmission = False
    col.objects.link(chao)
    cam = bpy.data.objects.new("_cam_imp", bpy.data.cameras.new("_cam_imp"))
    cam.data.type = "ORTHO"
    cam.data.clip_start, cam.data.clip_end = 1.0, 200.0
    col.objects.link(cam)
    CENA.camera = cam
    CENA.render.film_transparent = True
    CENA.render.resolution_x = CENA.render.resolution_y = px
    CENA.render.resolution_percentage = 100
    CENA.render.image_settings.file_format = "PNG"
    CENA.render.image_settings.color_mode = "RGBA"
    CENA.cycles.samples = 24 if RAPIDO else 96
    tiles, info = [], []
    for v, (aid, yaw) in enumerate(VARIANTES):
        inst = bpy.data.objects.new("_arvore_imp", None)
        inst.instance_type, inst.instance_collection = "COLLECTION", protos[aid]["col"]
        inst.rotation_euler = (0, 0, yaw)
        col.objects.link(inst)
        lo, hi = VB[v][0], VB[v][1]
        cx, cy, cz = [float(x) for x in (lo + hi) / 2]
        O = float(max(hi - lo)) * 1.04
        Ot = float(max(hi[0] - lo[0], hi[1] - lo[1])) * 1.04
        p2 = math.pi / 2
        vistas = [((cx, cy - 60, cz), (p2, 0, 0), O), ((cx - 60, cy, cz), (p2, 0, -p2), O),
                  ((cx, cy + 60, cz), (p2, 0, math.pi), O), ((cx + 60, cy, cz), (p2, 0, p2), O),
                  ((cx, cy, float(hi[2]) + 60), (0, 0, 0), Ot)]
        for pos, rot, o in vistas:
            cam.location, cam.rotation_euler, cam.data.ortho_scale = pos, rot, o
            f = os.path.join(TX, "_imp.png")
            CENA.render.filepath = f
            bpy.ops.render.render(write_still=True)
            tiles.append(pixels(f))
            os.remove(f)
        info.append({"c": (cx, cy, cz), "O": O, "Ot": Ot, "zt": float(lo[2] + 0.72 * (hi[2] - lo[2]))})
        bpy.data.objects.remove(inst, do_unlink=True)
    atlas = np.zeros((4 * px, 4 * px, 4), dtype=np.float32)
    for t, a in enumerate(tiles):
        r, c = divmod(t, 4)
        atlas[r * px:(r + 1) * px, c * px:(c + 1) * px] = sangrar(a)
    im = bpy.data.images.new("arvores_impostores", 4 * px, 4 * px, alpha=True)
    im.pixels.foreach_set(atlas.ravel())
    caminho = os.path.join(TX, "arvores_impostores.webp")
    im.filepath_raw, im.file_format = caminho, "WEBP"
    try:
        im.save(quality=88)
    except TypeError:
        im.save()
    bpy.data.images.remove(im)
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(col)
    for c in CENA.collection.children:
        c.hide_render = vis.get(c.name, False)
    CENA.render.film_transparent = False
    CENA.render.image_settings.color_mode = "RGB"
    return caminho, info, px


# ---------------------------------------------------------------- web versions (light geometry, detail baked in)
def invisivel(ob):
    """Not seen by any Cycles ray (a bake target that must not shade or shadow the scene)."""
    for k in ("visible_camera", "visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter",
              "visible_shadow"):
        setattr(ob, k, False)


def separar(ob, escolha, nome, col):
    """Move the faces escolha(face) of `ob` into a new object `nome` (same material slots)."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.faces.ensure_lookup_table()
    ids = {f.index for f in bm.faces if escolha(f)}
    me2 = ob.data.copy()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index in ids], context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    bm = bmesh.new()
    bm.from_mesh(me2)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in ids], context="FACES")
    bm.to_mesh(me2)
    bm.free()
    me2.name = nome
    novo = bpy.data.objects.new(nome, me2)
    col.objects.link(novo)
    return novo


def r_nascente():
    """The east facade in its own colour: the body's east faces (and their window reveals) become predio_nascente
    (the sketch's 1 cm skin would give 1 cm reveals and faces against the body)."""
    E1 = PR["fachadas"]["nascente"]["plano"]

    def leste(f):
        c = f.calc_center_median()
        return c.x >= E1 - 0.17 and 1.3 <= c.y <= 33.6
    separar(bpy.data.objects["predio_corpo"], leste, "predio_nascente", COL["predio"])


def quad_janela(eixo, plano, sinal, a, b, z0, z1, t):
    """A window quad t metres outside the facade plane (negative: inside), wound to face outward."""
    d = plano + sinal * t
    if eixo == "N":
        q = [(d, a, z0), (d, b, z0), (d, b, z1), (d, a, z1)]              # faces +E
        return q if sinal > 0 else q[::-1]
    q = [(a, d, z0), (b, d, z0), (b, d, z1), (a, d, z1)]                  # faces -N
    return q if sinal < 0 else q[::-1]


def r_quads(nome, quads, col, m):
    me = bpy.data.meshes.new(nome)
    me.from_pydata([p for q in quads for p in q], [], [tuple(range(4 * i, 4 * i + 4)) for i in range(len(quads))])
    me.materials.append(m)
    ob = bpy.data.objects.new(nome, me)
    col.objects.link(ob)
    return ob


def r_juntar(obs, nome):
    """One bake target from several objects (their 'bake' UVs), every face with its own vertices so the cage is pushed
    along the face normals; invisible to every ray."""
    vs, fs, uvs = [], [], []
    for o in obs:
        me = o.data
        uv = me.uv_layers["bake"].data
        M4 = o.matrix_world
        for p in me.polygons:
            fs.append(tuple(range(len(vs), len(vs) + len(p.vertices))))
            vs += [(M4 @ me.vertices[i].co)[:] for i in p.vertices]
            uvs += [uv[li].uv[:] for li in p.loop_indices]
    me = bpy.data.meshes.new(nome)
    me.from_pydata(vs, [], fs)
    me.uv_layers.new(name="bake").data.foreach_set("uv", np.array(uvs, dtype=np.float32).ravel())
    me.materials.append(m_simples(nome, "#808080", 1.0))
    ob = bpy.data.objects.new(nome, me)
    CENA.collection.objects.link(ob)
    invisivel(ob)
    return ob


def r_web_predio():
    """The building for the web: the walls, slabs, panels, sills as they are; every window ONE quad at the glass plane
    (frame, meeting stiles, shutter and glass are baked into it from the full geometry, which becomes _hp_janelas and
    _hp_caixilhos: Cycles only). Returns the quads object (invisible until exported)."""
    hp = bpy.data.objects["janelas"]
    hp.name = hp.data.name = "_hp_janelas"
    pe = bpy.data.objects["peitoris"]
    separar(pe, lambda f: f.material_index == 1, "_hp_caixilhos", COL["predio"])
    E1 = PR["fachadas"]["nascente"]["plano"]
    quads = [quad_janela(*j, t=-0.105) for j in JAN_PREDIO]
    n = 2.5
    while n < 33:                                                          # the basement vents (as in predio())
        quads.append(quad_janela("N", E1, 1, n, n + 0.7, cota(E1 + 1) + 0.35, cota(E1 + 1) + 0.65, 0.051))
        n += 4.6
    jw = r_quads("janelas", quads, COL["predio"], m_simples("_alvo_janelas", "#808080"))
    invisivel(jw)
    print(f"janelas do prédio: {len(JAN_PREDIO)} quadriláteros (+ ventilações)", flush=True)
    return jw


def r_uv_janelas(corpo, jan, t):
    """UVs of a neighbour's window quads taken from the body face behind them: the quads show the texels of the
    facade, where the pocket, glass and sill were baked (no atlas space of their own)."""
    me = corpo.data
    uv = me.uv_layers["bake"].data
    faces = [(p.normal.copy(), [me.vertices[i].co.copy() for i in p.vertices], [uv[li].uv.copy() for li in p.loop_indices])
             for p in me.polygons if abs(p.normal.z) < 0.1]
    quads, uvs, falta = [], [], 0
    for eixo, plano, sinal, a, b, s0, s1 in jan:
        q = [Vector(p) for p in quad_janela(eixo, plano, sinal, a, b, s0, s1, t)]
        c = sum(q, Vector()) / 4
        k = 1 if eixo == "N" else 0
        alvo = None
        for n, vs, us in faces:
            if (n.x if eixo == "N" else n.y) * sinal < 0.9 or abs((c - vs[0]).dot(n)) > 0.05:
                continue
            if min(v[k] for v in vs) - 1e-3 <= c[k] <= max(v[k] for v in vs) + 1e-3 and \
                    min(v.z for v in vs) <= c.z <= max(v.z for v in vs):
                alvo = (vs, us)
                break
        if alvo is None:
            falta += 1
            continue
        vs, us = alvo
        P0, e1, e2 = vs[0], vs[1] - vs[0], vs[2] - vs[0]
        g11, g12, g22 = e1.dot(e1), e1.dot(e2), e2.dot(e2)
        det = g11 * g22 - g12 * g12
        for X in q:
            d = X - P0
            r1, r2 = d.dot(e1), d.dot(e2)
            al, be = (r1 * g22 - r2 * g12) / det, (r2 * g11 - r1 * g12) / det
            uvs.append((us[0] + al * (us[1] - us[0]) + be * (us[2] - us[0]))[:])
        quads.append([p[:] for p in q])
    return quads, uvs, falta


def r_web_vizinhos():
    """The neighbours for the web: plain bodies (before the window pockets), roofs, parapets, balconies, and a window
    quad 1,2 cm off the facade per window that shows the facade texels (the pockets and sills are baked into the facade
    from the full geometry, which becomes _hp_*). Returns (web objects to bake, window objects)."""
    hp = [o for o in COL["vizinhos"].objects if o.type == "MESH"]
    web = []
    for o in hp:
        nome = o.name
        o.name = o.data.name = "_hp_" + nome
        if nome.endswith("_janelas"):
            continue
        me = PRE_BOOL.get(nome) or o.data.copy()
        me.name = nome
        w = bpy.data.objects.new(nome, me)
        COL["vizinhos"].objects.link(w)
        w.hide_render = True
        web.append(w)
    limpar_ocultas(web, [o for o in hp] + [bpy.data.objects[n] for n in PREDIO_WEB if n in bpy.data.objects])
    web = [w for w in web if w.data.polygons]
    return hp, web


def r_web_vizinhos_janelas(web):
    jans, falta = [], 0
    for w in web:
        if w.name not in JAN_VIZ:
            continue
        quads, uvs, f = r_uv_janelas(w, JAN_VIZ[w.name], 0.012)
        falta += f
        if not quads:
            continue
        j = r_quads(w.name + "_janelas", quads, COL["vizinhos"], m_simples("_alvo_" + w.name, "#808080"))
        j.data.uv_layers.new(name="bake").data.foreach_set("uv", np.array(uvs, dtype=np.float32).ravel())
        j.hide_render = True
        jans.append(j)
    if falta:
        AVISOS.append(f"{falta} janelas de vizinhos sem fachada atrás (ficaram fora do modelo web)")
    return jans


# ---------------------------------------------------------------- the bake
def r_alvo(mats, img):
    for m in mats:
        nt = m.node_tree
        n = nt.nodes.get("_alvo") or nt.nodes.new("ShaderNodeTexImage")
        n.name, n.image = "_alvo", img
        nt.nodes.active = n


def r_modo_bake(on):
    for m in bpy.data.materials:
        if m.use_nodes and m.node_tree and m.node_tree.nodes.get("modo_bake"):
            m.node_tree.nodes["modo_bake"].outputs[0].default_value = 1.0 if on else 0.0


def r_denoise(img):
    """OpenImageDenoise on a baked light map, through the compositor of a scratch scene (CPU)."""
    w, h = img.size
    try:
        sc = bpy.data.scenes.new("_denoise")
        sc.render.engine = "CYCLES"
        sc.cycles.device, sc.cycles.samples = "CPU", 1
        sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
        try:
            sc.render.compositor_device = "CPU"
        except (AttributeError, TypeError):
            pass
        cd = bpy.data.cameras.new("_dn")
        co = bpy.data.objects.new("_dn", cd)
        sc.collection.objects.link(co)
        sc.camera = co
        sc.use_nodes = True
        nt = sc.node_tree
        for n in list(nt.nodes):
            nt.nodes.remove(n)
        ni, dn, oc = (nt.nodes.new(t) for t in ("CompositorNodeImage", "CompositorNodeDenoise", "CompositorNodeComposite"))
        ni.image = img
        dn.use_hdr = True
        dn.prefilter = "ACCURATE"
        nt.links.new(ni.outputs["Image"], dn.inputs["Image"])
        nt.links.new(dn.outputs["Image"], oc.inputs["Image"])
        sc.render.image_settings.file_format = "OPEN_EXR"
        sc.render.image_settings.color_depth = "32"
        f = os.path.join(TX, "_denoise.exr")
        sc.render.filepath = f
        bpy.ops.render.render(write_still=True, scene=sc.name)
        r = bpy.data.images.load(f)
        p = np.empty(w * h * 4, np.float32)
        r.pixels.foreach_get(p)
        img.pixels.foreach_set(p)
        bpy.data.images.remove(r)
        os.remove(f)
        bpy.data.objects.remove(co)
        bpy.data.cameras.remove(cd)
        bpy.data.scenes.remove(sc)
        return True
    except Exception as e:  # noqa: BLE001
        print("denoise falhou, desfoque leve:", e, flush=True)
        p = np.empty(w * h * 4, np.float32)
        img.pixels.foreach_get(p)
        p = p.reshape(h, w, 4)
        q = p.copy()
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            q += np.roll(np.roll(p, dy, 0), dx, 1)
        img.pixels.foreach_set((q / 5).ravel())
        return False


def r_unir(obs, nome, copiar=True):
    """Several objects as ONE (copies, or the objects themselves): Blender bakes object by object with a full scene sync
    each time (~8 s here), so a group is baked through one joined object."""
    cs = []
    for o in obs:
        c = o
        if copiar:
            c = o.copy()
            c.data = o.data.copy()
            c.hide_render = False
            CENA.collection.objects.link(c)
        cs.append(c)
    if len(cs) > 1:
        with bpy.context.temp_override(active_object=cs[0], object=cs[0], selected_objects=cs,
                                       selected_editable_objects=cs):
            bpy.ops.object.join()
    cs[0].name = nome
    return cs[0]


def r_cozer(nome, obs, N, Nl, ativo=None, cage=0.0, sombra=True):
    """Bake one group: albedo (8 samples) and light (direct + indirect diffuse, AMOSTRAS samples, denoised), multiplied
    in linear light and written through the scene's view transform (AgX, the stills' exposure) as one JPEG. The group is
    baked through one joined copy (the originals are kept out of the render meanwhile)."""
    t = time.time()
    if len(obs) > 1:
        orig = [(o, o.hide_render) for o in obs]
        uniao = r_unir(obs, "_uniao_" + nome)
        uniao.visible_shadow = sombra
        for o, _ in orig:
            o.hide_render = True
        try:
            return r_cozer(nome, [uniao], N, Nl, ativo, cage)
        finally:
            bpy.data.objects.remove(uniao, do_unlink=True)
            for o, h in orig:
                o.hide_render = h
    sel = list(obs) + ([ativo] if ativo else [])
    bpy.ops.object.select_all(action="DESELECT")
    for o in sel:
        o.select_set(True)
    bpy.context.view_layer.objects.active = ativo or obs[0]
    mats = list({s.material for o in ([ativo] if ativo else obs) for s in o.material_slots if s.material})
    kw = dict(use_selected_to_active=bool(ativo), cage_extrusion=cage, use_clear=True, target="IMAGE_TEXTURES")
    r_modo_bake(True)
    alb = bpy.data.images.new(nome + "_albedo", N, N, alpha=False, float_buffer=True)
    r_alvo(mats, alb)
    CENA.cycles.samples = 4 if RAPIDO else 8
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, margin=max(2, N // 512), **kw)
    t1 = time.time()
    luz = bpy.data.images.new(nome + "_luz", Nl, Nl, alpha=False, float_buffer=True)
    r_alvo(mats, luz)
    CENA.cycles.samples = AMOSTRAS
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, margin=max(2, Nl // 512), **kw)
    t2 = time.time()
    r_modo_bake(False)
    for m in mats:
        m.node_tree.nodes.remove(m.node_tree.nodes["_alvo"])
    r_denoise(luz)
    if Nl != N:
        luz.scale(N, N)
    a = np.empty(N * N * 4, np.float32)
    alb.pixels.foreach_get(a)
    bpy.data.images.remove(alb)
    lz = np.empty(N * N * 4, np.float32)
    luz.pixels.foreach_get(lz)
    bpy.data.images.remove(luz)
    a *= lz
    a[3::4] = 1.0
    del lz
    fin = bpy.data.images.new(nome + "_final", N, N, alpha=False, float_buffer=True)
    fin.pixels.foreach_set(a)
    del a
    caminho = os.path.join(TX, f"real_{nome}.jpg")
    CENA.render.image_settings.file_format = "JPEG"
    CENA.render.image_settings.quality = QUALIDADE
    fin.save_render(caminho, scene=CENA)
    bpy.data.images.remove(fin)
    TEMPOS[f"cozedura {nome}"] = f"{round(time.time() - t)} s (albedo {round(t1 - t)} s, luz {round(t2 - t1)} s, {N}/{Nl} px)"
    print(f"[real] cozido {nome}: {TEMPOS[f'cozedura {nome}']}", flush=True)
    return caminho


def r_uv_atlas(obs, N, margem):
    """One atlas for a group of objects: smart projection, islands at one texel density, packed together with `margem`
    pixels between islands (at least 1,5 light-map texels: the light is baked at a lower resolution)."""
    if RAPIDO:
        margem = 2
    for o in obs:
        o.data.uv_layers.active = o.data.uv_layers.new(name="bake")
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.0, area_weight=0.0, correct_aspect=True,
                             scale_to_bounds=False)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    try:
        bpy.ops.uv.pack_islands(rotate=True, rotate_method="CARDINAL", margin_method="FRACTION", margin=margem / N,
                                shape_method="AABB")
    except TypeError:
        bpy.ops.uv.pack_islands(rotate=True, margin=margem / N)
    bpy.ops.object.mode_set(mode="OBJECT")
    usado = 0.0
    for o in obs:
        uv = o.data.uv_layers["bake"].data
        for p in o.data.polygons:
            pts = [uv[i].uv for i in p.loop_indices]
            usado += abs(sum(pts[i].x * pts[i - 1].y - pts[i - 1].x * pts[i].y for i in range(len(pts)))) / 2
    print(f"atlas {N}px: {len(obs)} objetos, {usado * 100:.0f} % do atlas com faces", flush=True)
    return usado


def r_unlit(nome, img=None, cor=None, alfa=False):
    """The web material: the baked texture (or a plain colour) as emission behind the light-path trick, which the glTF
    exporter writes as KHR_materials_unlit (three.js: MeshBasicMaterial); alpha clip at 0,5 for the tree cards."""
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    tx = None
    if img is not None:
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = img
        nt.links.new(tx.outputs["Color"], em.inputs["Color"])
    else:
        em.inputs["Color"].default_value = cor_lin(cor)
    lp, df, mx = (nt.nodes.new(t) for t in ("ShaderNodeLightPath", "ShaderNodeBsdfDiffuse", "ShaderNodeMixShader"))
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
    nt.links.new(df.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    fim = mx.outputs[0]
    if alfa and tx is not None:
        rd, tr, ma = (nt.nodes.new(t) for t in ("ShaderNodeMath", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader"))
        rd.operation = "ROUND"
        nt.links.new(tx.outputs["Alpha"], rd.inputs[0])
        nt.links.new(rd.outputs[0], ma.inputs[0])
        nt.links.new(tr.outputs[0], ma.inputs[1])
        nt.links.new(fim, ma.inputs[2])
        fim = ma.outputs[0]
        m.use_backface_culling = True               # the cards stand back to back, each shows its own side
    nt.links.new(fim, out.inputs["Surface"])
    return m


def r_so_uv(o, nome="bake"):
    uv = o.data.uv_layers
    for l in [l for l in uv if l.name != nome]:
        uv.remove(l)
    uv[nome].name = "UVMap"
    uv["UVMap"].active = uv["UVMap"].active_render = True


def r_copas(arv, VB, info, px, img):
    """The web trees: per tree five cards with the impostor views (crossed S/N and W/E pairs back to back, one on top),
    all trees of one variant in one mesh copas_<variant>; trunks as thin prisms (troncos)."""
    for o in list(COL["arvores"].objects):
        bpy.data.objects.remove(o, do_unlink=True)
    mt = r_unlit("real_arvores", img, alfa=True)
    q, d = 0.25, 2.0 / (4 * px)
    novos = []
    for v in range(len(VARIANTES)):
        cx, cy, cz = info[v]["c"]
        h, ht, zt = info[v]["O"] / 2, info[v]["Ot"] / 2, info[v]["zt"]
        locais = [([(cx - h, cy, cz - h), (cx + h, cy, cz - h), (cx + h, cy, cz + h), (cx - h, cy, cz + h)], 0),   # S
                  ([(cx, cy + h, cz - h), (cx, cy - h, cz - h), (cx, cy - h, cz + h), (cx, cy + h, cz + h)], 1),   # W
                  ([(cx + h, cy, cz - h), (cx - h, cy, cz - h), (cx - h, cy, cz + h), (cx + h, cy, cz + h)], 2),   # N
                  ([(cx, cy - h, cz - h), (cx, cy + h, cz - h), (cx, cy + h, cz + h), (cx, cy - h, cz + h)], 3),   # E
                  ([(cx - ht, cy - ht, zt), (cx + ht, cy - ht, zt), (cx + ht, cy + ht, zt), (cx - ht, cy + ht, zt)], 4)]
        vs, fs, uvs = [], [], []
        for vv, e, n, z, sx, sz in arv:
            if vv != v:
                continue
            for pts, k in locais:
                r, c = divmod(v * 5 + k, 4)
                u0, v0, u1, v1 = c * q + d, r * q + d, (c + 1) * q - d, (r + 1) * q - d
                b = len(vs)
                vs += [(e + x * sx, n + y * sx, z + w * sz) for x, y, w in pts]
                fs.append((b, b + 1, b + 2, b + 3))
                uvs += [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        if not fs:
            continue
        me = bpy.data.meshes.new(f"copas_{v}")
        me.from_pydata(vs, [], fs)
        uv = me.uv_layers.new(name="UVMap")
        uv.data.foreach_set("uv", np.array(uvs, dtype=np.float32).ravel())
        me.materials.append(mt)
        ob = bpy.data.objects.new(f"copas_{v}", me)
        COL["arvores"].objects.link(ob)
        novos.append(ob)
    tr = Lote("troncos", r_unlit("real_troncos", cor="#463d35"), COL["arvores"])
    for v, e, n, z, sx, sz in arv:
        lo, hi, txy, trr = VB[v]
        r = max(0.06, 0.8 * trr) * sx
        x0, y0 = e + txy[0] * sx, n + txy[1] * sx
        tr.prisma([(x0 + r * math.cos(k * math.pi / 3), y0 + r * math.sin(k * math.pi / 3)) for k in range(6)],
                  z, z + 0.3 * float(hi[2]) * sz)
    novos.append(tr.fechar())
    return novos


def r_glb_json(caminho):
    with open(caminho, "rb") as f:
        d = f.read()
    n = struct.unpack("<I", d[12:16])[0]
    return json.loads(d[20:20 + n].decode("utf-8"))


def r_verificar(caminho):
    """Node names (and primitives per node) of exterior_real.glb against esboco.glb, the textures and extensions."""
    linhas = []
    b = r_glb_json(caminho)
    nb = {n.get("name", ""): len(b["meshes"][n["mesh"]]["primitives"]) for n in b["nodes"] if "mesh" in n}
    esb = os.path.join(SAIDA, "esboco.glb")
    if os.path.exists(esb):
        a = r_glb_json(esb)
        na = {n.get("name", ""): len(a["meshes"][n["mesh"]]["primitives"]) for n in a["nodes"] if "mesh" in n}
        so_a, so_b = sorted(set(na) - set(nb)), sorted(set(nb) - set(na))
        prim = sorted(k for k in set(na) & set(nb) if na[k] != nb[k])
        linhas.append(f"nós com malha: esboco.glb {len(na)}, exterior_real.glb {len(nb)}")
        linhas.append("só no esboço: " + (", ".join(so_a) if so_a else "nenhum"))
        linhas.append("só no real: " + (", ".join(so_b) if so_b else "nenhum"))
        linhas.append("primitivas diferentes: " + (", ".join(f"{k} {na[k]}->{nb[k]}" for k in prim) if prim else "nenhuma"))
    falta = [n for n in PREDIO_WEB if n not in nb]
    linhas.append("PREDIO da página em falta: " + (", ".join(falta) if falta else "nenhum"))
    linhas.append("extensões: " + ", ".join(b.get("extensionsUsed", [])))
    linhas.append("materiais: " + ", ".join(f"{m.get('name')}{' (unlit)' if 'KHR_materials_unlit' in m.get('extensions', {}) else ''}"
                                          f"{' ' + m['alphaMode'] if 'alphaMode' in m else ''}" for m in b.get("materials", [])))
    for im in b.get("images", []):
        bv = b["bufferViews"][im["bufferView"]]
        linhas.append(f"imagem {im.get('name')}: {im.get('mimeType')} {bv['byteLength'] / 2**20:.2f} MiB")
    return linhas


def realista():
    os.makedirs(TX, exist_ok=True)
    r_cena()
    for nome in JAN_VIZ:                       # the neighbours' web bodies keep the facade without pockets
        PRE_BOOL[nome] = bpy.data.objects[nome].data.copy()
    abrir_vaos()
    r_nascente()
    marca("vãos abertos")
    limpar_ocultas()
    marca("faces ocultas")
    r_lancis()
    DEF = r_deformacao()
    r_cortar_chao(DEF)
    r_chao_sem_sombra()
    materiais_reais()
    for o in COL["apartamentos"].objects:
        o.hide_render = True
    marca("materiais")
    arv = arvores_reais()
    marca("árvores")
    luz_real()
    if "--sem_render" not in ARGV:
        r_stills()
        marca("imagens Cycles")
    linhas = []
    if "--sem_cozer" not in ARGV:
        if arv:
            atlas_arv, info, px = r_impostores(arv[1], arv[2])
            marca("impostores das árvores")
        texturas = {}
        # the building: walls, slabs, panels and sills baked as they are (one atlas) ...
        predio = [bpy.data.objects[n] for n in PREDIO_WEB if n in bpy.data.objects and n != "janelas"]
        jw = r_web_predio()
        N = ATLAS["predio"]
        r_uv_atlas(predio, N, 6)
        texturas["predio"] = r_cozer("predio", predio, N, int(N * LUZ_FRACAO["predio"]))
        marca("cozedura prédio")
        # ... its windows from the full geometry onto one quad each (their own atlas)
        N = ATLAS["janelas"]
        r_uv_atlas([jw], N, 6)
        hpj = [bpy.data.objects[n] for n in ("_hp_janelas", "_hp_caixilhos") if n in bpy.data.objects]
        texturas["janelas"] = r_cozer("janelas", hpj, N, int(N * LUZ_FRACAO["janelas"]), ativo=jw, cage=0.08)
        marca("cozedura janelas")
        # the neighbours: the full geometry baked onto the plain web bodies
        hp, web = r_web_vizinhos()
        N = ATLAS["vizinhos"]
        r_uv_atlas(web, N, 5)
        jans = r_web_vizinhos_janelas(web)
        alvo = r_juntar(web, "_vizinhos_bake")
        texturas["vizinhos"] = r_cozer("vizinhos", hp, N, int(N * LUZ_FRACAO["vizinhos"]), ativo=alvo, cage=0.07)
        bpy.data.objects.remove(alvo, do_unlink=True)
        marca("cozedura vizinhos")
        # the ground: one plan-view atlas baked from a proxy grid under it (the topmost layer wins), kerbs included
        (xe, ue), (xn, un) = DEF
        es = np.unique(np.concatenate([np.arange(xe[0], xe[-1], 2.0), xe, [TE0, TE1]]))
        es = es[(es >= xe[0]) & (es <= xe[-1])]
        ns = np.unique(np.concatenate([np.arange(xn[0], xn[-1], 4.0), xn]))
        me = bpy.data.meshes.new("_chao_bake")
        me.from_pydata([(float(e), float(n), cota(float(e)) - 0.02) for n in ns for e in es], [],
                       [(j * len(es) + i, j * len(es) + i + 1, (j + 1) * len(es) + i + 1, (j + 1) * len(es) + i)
                        for j in range(len(ns) - 1) for i in range(len(es) - 1)])
        r_uv_planta(me, DEF)
        me.materials.append(m_simples("_chao_alvo", "#808080", 1.0))
        proxy = bpy.data.objects.new("_chao_bake", me)
        invisivel(proxy)
        COL["terreno"].objects.link(proxy)
        chao = [bpy.data.objects[n] for n in CHAO_WEB if n in bpy.data.objects]
        alvos_chao = chao + ([bpy.data.objects["lancis"]] if "lancis" in bpy.data.objects else [])
        N = ATLAS["chao"]
        texturas["chao"] = r_cozer("chao", alvos_chao, N, int(N * LUZ_FRACAO["chao"]), ativo=proxy, cage=1.0,
                                   sombra=False)
        bpy.data.objects.remove(proxy, do_unlink=True)
        marca("cozedura chão")
        # the web model
        exportar = []
        for g, obs in (("predio", predio), ("janelas", [jw]), ("vizinhos", web + jans)):
            m = r_unlit(f"real_{g}", bpy.data.images.load(texturas[g]))
            for o in obs:
                atribuir(o, [m])
                r_so_uv(o)
                exportar.append(o)
        m = r_unlit("real_chao", bpy.data.images.load(texturas["chao"]))
        for o in chao:
            r_uv_planta(o.data, DEF)
            atribuir(o, [m])
            r_so_uv(o)
            exportar.append(o)
        if arv:
            exportar += r_copas(arv[0], arv[1], info, px, bpy.data.images.load(atlas_arv))
        else:
            exportar += [o for o in COL["arvores"].objects]
        exportar += list(COL["apartamentos"].objects)
        bpy.ops.object.select_all(action="DESELECT")
        for o in exportar:
            o.select_set(True)
        bpy.context.view_layer.objects.active = exportar[0]
        caminho = os.path.join(SAIDA, "exterior_real.glb")
        bpy.ops.export_scene.gltf(filepath=caminho, export_format="GLB", use_selection=True, export_yup=True,
                                  export_apply=True, export_cameras=False, export_lights=False,
                                  export_image_format="AUTO", export_image_quality=QUALIDADE, export_tangents=False,
                                  export_extras=False, export_draco_mesh_compression_enable="--sem_draco" not in ARGV,
                                  export_draco_mesh_compression_level=6, export_draco_position_quantization=16,
                                  export_draco_normal_quantization=10, export_draco_texcoord_quantization=14)
        marca("exportação")
        linhas = [f"exterior_real.glb: {os.path.getsize(caminho) / 2**20:.2f} MiB"] + r_verificar(caminho)
        linhas += [f"textura {os.path.basename(t)}: {os.path.getsize(t) / 2**20:.2f} MiB" for t in texturas.values()]
        if arv:
            linhas.append(f"textura arvores_impostores.webp: {os.path.getsize(atlas_arv) / 2**20:.2f} MiB")
    if "--guardar" in ARGV:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(SAIDA, "exterior_real.blend"))
    with open(os.path.join(SAIDA, "real_verificacao.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(linhas + ["avisos: " + ("; ".join(AVISOS) if AVISOS else "nenhum")]
                          + [f"tempo {k}: {v}" for k, v in TEMPOS.items()]))
    print("\n".join(linhas), flush=True)
    print("AVISOS:", AVISOS or "nenhum")


# ---------------------------------------------------------------- run
terreno()
predio()
contornos = [vizinho(i, v) for i, v in enumerate(D["vizinhos"])]
if "--arvores_satelite" in ARGV:
    arvores_do_satelite(contornos)
arvores()
# checks: nothing intersects the building or another neighbour; apartments inside the building; trees off the buildings
for i, c in enumerate(contornos):
    if intersetam(c, PR["contorno"]):
        AVISOS.append(f"vizinho {i} ({D['vizinhos'][i]['nome']}) interseta o prédio")
    for j in range(i):
        if intersetam(c, contornos[j]):
            AVISOS.append(f"vizinhos {j} e {i} intersetam-se")
FN = PR["fachadas"]["nascente"]
for a, b in FN["vaos"]:
    for v0, v1 in FN["varandas"]:
        if a < v1 and b > v0 and not (a >= v0 - 0.01 and b <= v1 + 0.01):
            AVISOS.append(f"nascente: o vão {a}-{b} fica meio atrás da varanda {v0}-{v1}")
for A in D["apartamentos"]:
    if not (A["E"][0] >= -0.01 and A["E"][1] <= 18.31 and A["N"][0] >= -0.01 and A["N"][1] <= 33.61):
        AVISOS.append(f"apartamento {A['id']} sai do prédio")
for t in D["arvores"]:
    for i, c in enumerate([PR["contorno"]] + contornos):
        e0, e1 = min(p[0] for p in c), max(p[0] for p in c)
        n0, n1 = min(p[1] for p in c), max(p[1] for p in c)
        if e0 < t["E"] < e1 and n0 < t["N"] < n1:
            AVISOS.append(f"árvore em ({t['E']}, {t['N']}) dentro do edifício {'prédio' if i == 0 else i - 1}")

if REAL:
    realista()
else:
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.export_scene.gltf(filepath=os.path.join(SAIDA, "esboco.glb"), export_format="GLB", export_yup=True,
                              export_apply=True, export_cameras=False, export_lights=False)
    if "--guardar" in ARGV:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(SAIDA, "esboco.blend"))
    pares = [] if "--sem_render" in ARGV else renders()
    with open(os.path.join(SAIDA, "verificacao.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(AVISOS) if AVISOS else "sem avisos")
    print("AVISOS:", AVISOS or "nenhum")
    print("comparações:", pares)

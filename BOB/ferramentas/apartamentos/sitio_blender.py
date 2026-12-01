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

Axes: Blender x = E (east), y = N (north), z = U (up), metres; the GLB is written y-up (three.js x = E, y = U, z = -N).
The project data, the renders and the comparisons carry client data and Google imagery: they stay local (git-ignored).
"""
import json
import math
import os
import sys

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

    def caixa(self, e0, n0, u0, e1, n1, u1):
        if e1 - e0 < 1e-4 or n1 - n0 < 1e-4 or u1 - u0 < 1e-4:
            return
        v = [self.bm.verts.new(p) for p in ((e0, n0, u0), (e1, n0, u0), (e1, n1, u0), (e0, n1, u0),
                                            (e0, n0, u1), (e1, n0, u1), (e1, n1, u1), (e0, n1, u1))]
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            self.bm.faces.new([v[i] for i in f])

    def quad(self, pts):
        self.bm.faces.new([self.bm.verts.new(p) for p in pts])

    def prisma(self, contorno, u0, u1):
        n = len(contorno)
        if area(contorno) < 0:
            contorno = contorno[::-1]
        b = [self.bm.verts.new((e, nn, u0)) for e, nn in contorno]
        t = [self.bm.verts.new((e, nn, u1)) for e, nn in contorno]
        self.bm.faces.new(b[::-1])
        self.bm.faces.new(t)
        for i in range(n):
            j = (i + 1) % n
            self.bm.faces.new((b[i], b[j], t[j], t[i]))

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


def janelas_fachada(vid, cx, eixo, plano, sinal, vaos, k, peitoril, verga, portas=(), sem_peitoril=()):
    """Windows of level k on a facade: glass + a sill, `sinal` = outward direction of the plane. Behind a balcony
    (`portas`) the opening is a door; inside a spandrel-panel column (`sem_peitoril`) the panel below is the sill."""
    u0 = nivel(k)
    for a, b in vaos:
        porta = any(a < p1 and b > p0 for p0, p1 in portas)
        s0, s1 = u0 + (0.05 if porta else peitoril), u0 + verga
        f0, f1 = plano + sinal * 0.012, plano + sinal * 0.035
        lo, hi = min(f0, f1), max(f0, f1)
        g0, g1 = min(plano, plano + sinal * 0.06), max(plano, plano + sinal * 0.06)
        sil = not porta and not any(a < p1 and b > p0 for p0, p1 in sem_peitoril)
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
                if eixo == "E":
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

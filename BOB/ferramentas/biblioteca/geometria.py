"""Shared geometry for the furniture library (Blender, bpy/bmesh): tailored cushions, rounded blocks, bent frames.

The cushion is a rounded box built on a dense grid with most vertices on the rounded edges, then shaped like a real
upholstered piece: a crown on the faces (filling), a seam groove along the top and bottom perimeters, light wrinkles.
Units: metres; the object's origin is at its bottom centre unless said otherwise. Used by the pieces in
`pecas_*.py` (DiscoverCasa interior design rulebook, `conhecimento/design/05-pecas.md` and `07-realismo-digital.md`)."""
import math
import random

import bmesh
import bpy
from mathutils import Vector, noise


def _clamp(v, a):
    return max(-a, min(a, v))


def _param(p, inner, half, edge_frac):
    """Map a cube parameter p in [-1, 1] to a coordinate, putting edge_frac of the samples on the rounded band."""
    s = 1.0 if p >= 0 else -1.0
    t = abs(p)
    if t <= 1.0 - edge_frac:
        return s * inner * t / (1.0 - edge_frac)
    return s * (inner + (half - inner) * (t - (1.0 - edge_frac)) / edge_frac)


def almofada(nome, sx, sy, sz, r, crown=0.0, crown_baixo=None, bulge=0.0, seam=0.0, seam_largura=0.05,
             rugas=0.0, semente=0, res=48, edge_frac=0.46, colecao=None, subdiv=1, frente=0.0, repuxo=0.0,
             perfil=2.0, seam_baixo=True, pregas=0.0, vincos=0, vinco_prof=0.003, vinco_larg=0.006,
             vinco_base=0.0, cair=0.0, afundo=0.0):
    """A tailored cushion / upholstered block of size sx × sy × sz (x width, y depth, z height), edge radius r.
    crown: how much the top swells (m); crown_baixo: the bottom (default crown × 0.25); bulge: the sides;
    seam: depth of the seam groove on the top (and bottom, seam_baixo) perimeter; rugas: wrinkle amplitude (m);
    perfil: shape of the swelling — 2 a dome, 3–4 a full 'fluffy' belly that stays high and falls near the edges.
    Imperfections (lesson L21): vincos = number of soft creases running in from the corners of the top face;
    vinco_base = depth of a compression crease across the face near its −y edge (where a back cushion meets the seat);
    cair = how far the +y end droops towards +z (a back cushion's top falling forward); afundo = sitting dent depth."""
    hx, hy, hz = sx / 2, sy / 2, sz / 2
    r = min(r, hx * 0.98, hy * 0.98, hz * 0.98)
    ix, iy, iz = hx - r, hy - r, hz - r
    cb = crown * 0.25 if crown_baixo is None else crown_baixo
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=res, use_grid_fill=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
    seed = Vector((semente * 7.13, semente * 3.71, semente * 1.93))
    rnd = random.Random(semente * 9973 + 17)
    segs = []
    for _ in range(vincos):          # soft creases: from near a corner towards the middle, tapered at both ends
        x0 = rnd.choice((-1, 1)) * hx * rnd.uniform(0.70, 0.95)
        y0 = rnd.choice((-1, 1)) * hy * rnd.uniform(0.70, 0.95)
        a = math.atan2(-y0, -x0) + rnd.uniform(-0.45, 0.45)
        segs.append((x0, y0, math.cos(a), math.sin(a), rnd.uniform(0.3, 0.6) * 2 * min(hx, hy), rnd.uniform(0.6, 1.0),
                     vinco_larg * rnd.uniform(0.8, 1.4)))
    if vinco_base:                   # one long compression crease across the face, slightly irregular
        segs.append((-hx * 0.92, -hy * 0.70, 1.0, rnd.uniform(-0.04, 0.04), 2 * hx * 0.92, vinco_base / vinco_prof,
                     vinco_larg * 1.6))
    dente = (rnd.uniform(-0.12, 0.12) * hx, -hy * rnd.uniform(0.05, 0.25))
    for v in bm.verts:
        p = v.co
        q = Vector((_param(p.x, ix, hx, edge_frac), _param(p.y, iy, hy, edge_frac), _param(p.z, iz, hz, edge_frac)))
        c = Vector((_clamp(q.x, ix), _clamp(q.y, iy), _clamp(q.z, iz)))
        d = q - c
        if d.length < 1e-9:
            d = Vector((0, 0, 1 if p.z >= 0 else -1))
        n = d.normalized()
        pos = c + n * r
        # filling: each face swells in its middle, fading to the edges
        # measured on the full half-size (not the flat face) so the swelling fades smoothly over the rounded edge —
        # stopping it at the face boundary left a fine crease line along the edges (user 2026-11-28: «saliências»)
        ux = max(0.0, 1 - abs(q.x / hx) ** perfil)
        uy = max(0.0, 1 - abs(q.y / hy) ** perfil)
        uz = max(0.0, 1 - abs(q.z / hz) ** perfil)
        top = max(n.z, 0.0) * ux * uy * crown
        bot = max(-n.z, 0.0) * ux * uy * cb
        side = (abs(n.x) * uy * uz + abs(n.y) * ux * uz) * bulge
        # front roll: the front (−y) edge of a seat swells a little more than the back
        if frente:
            side += frente * max(-n.y, 0.0) * ux * (0.5 + 0.5 * uz)
        off = top + bot + side
        # seam groove where the top / bottom panel meets the boxing (half-way round the edge arc)
        if seam > 0:
            horiz = math.hypot(n.x, n.y)
            if horiz > 0.15 and abs(n.z) > 0.15 and (seam_baixo or n.z > 0):
                ang = math.atan2(abs(n.z), horiz)
                g = (ang - math.pi / 4) / (seam_largura * 4)
                # a plain sewn groove — no puff beside it (the puffs read as lips, user 2026-11-28)
                off -= seam * math.exp(-g * g)
        if rugas > 0:
            w = (noise.noise(pos * 7.0 + seed) * 0.6 + noise.noise(pos * 19.0 + seed) * 0.3
                 + noise.noise(pos * 45.0 + seed) * 0.1)
            # creases gather towards the corners of the boxing, flatter on the panels
            canto = (1 - ux * 0.7) * (1 - uy * 0.7)
            off += rugas * w * (0.35 + 0.65 * (1 - abs(n.z))) * (0.6 + 0.8 * canto)
        if segs and n.z > 0:
            for (x0, y0, dx, dy, L, s, wv) in segs:
                px, py = pos.x - x0, pos.y - y0
                tt = px * dx + py * dy
                if 0.0 < tt < L:
                    dd = -px * dy + py * dx
                    off -= vinco_prof * s * math.sin(math.pi * tt / L) * math.exp(-(dd / wv) ** 2) * n.z
        if afundo and n.z > 0:   # where people sit: a broad, shallow dent towards the front
            off -= afundo * n.z * math.exp(-(((pos.x - dente[0]) / (hx * 0.55)) ** 2 + ((pos.y - dente[1]) / (hy * 0.5)) ** 2))
        if pregas:   # vertical puckers on the boxing, like the gathered front of a filled seat cushion (REF-CQ-04)
            pl = noise.noise(Vector((pos.x * 38.0, pos.y * 38.0, pos.z * 3.0)) + seed * 1.7)
            off += pregas * pl * (1 - abs(n.z)) * (0.5 + 0.5 * uz)
        p2 = pos + n * off
        if cair:     # the upper end of a standing cushion slumps forward under its own weight
            p2.z += cair * max(0.0, q.y / hy) ** 2
        if repuxo:   # pillows: the edges pull in between the corners as the belly fills (concave sides, 'ears')
            p2.x *= 1 - repuxo * (1 - (c.y / iy) ** 2 if iy > 1e-6 else 1)
            p2.y *= 1 - repuxo * (1 - (c.x / ix) ** 2 if ix > 1e-6 else 1)
        v.co = p2 + Vector((0, 0, hz))
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    for f in me.polygons:
        f.use_smooth = True
    ob = bpy.data.objects.new(nome, me)
    (colecao or bpy.context.scene.collection).objects.link(ob)
    if subdiv:
        m = ob.modifiers.new("subdiv", "SUBSURF")
        m.levels = subdiv
        m.render_levels = subdiv
    return ob


def bloco(nome, sx, sy, sz, r, colecao=None, crown=0.0, res=10):
    """A rounded solid block (wood post, plinth, stone): like the cushion without seams or wrinkles."""
    return almofada(nome, sx, sy, sz, r, crown=crown, crown_baixo=0.0, res=res, edge_frac=0.4,
                    colecao=colecao, subdiv=1)


def caminho_u(largura, prof, raio, frente_y, tras_y, z, seg=18):
    """Points of a U-shaped rail seen from above: open at the front (y = frente_y), rounded corners at the back."""
    hw = largura / 2
    s = 1.0 if tras_y > frente_y else -1.0          # direction from the front to the back
    cy = tras_y - s * raio                           # y of the two corner centres (inside the U)
    pts = [Vector((-hw, frente_y, z)), Vector((-hw, cy, z))]
    for i in range(1, seg):
        t = (math.pi / 2) * i / seg
        pts.append(Vector((-hw + raio - raio * math.cos(t), cy + s * raio * math.sin(t), z)))
    pts += [Vector((-hw + raio, tras_y, z)), Vector((hw - raio, tras_y, z))]
    for i in range(1, seg):
        t = (math.pi / 2) * i / seg
        pts.append(Vector((hw - raio + raio * math.sin(t), tras_y - s * raio * (1 - math.cos(t)), z)))
    pts += [Vector((hw, cy, z)), Vector((hw, frente_y, z))]
    return pts


def tubo(nome, pontos, raio, colecao=None, perfil=None, res=4):
    """A rail along a polyline: round section of radius `raio`, or the section of the curve object `perfil`."""
    cu = bpy.data.curves.new(nome, "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("POLY")
    sp.points.add(len(pontos) - 1)
    for p, v in zip(sp.points, pontos):
        p.co = (v.x, v.y, v.z, 1.0)
    if perfil is not None:
        cu.bevel_mode = "OBJECT"
        cu.bevel_object = perfil
    else:
        cu.bevel_depth = raio
        cu.bevel_resolution = res
    cu.use_fill_caps = True
    ob = bpy.data.objects.new(nome, cu)
    (colecao or bpy.context.scene.collection).objects.link(ob)
    return ob


def perfil_retangulo_arredondado(nome, largura, altura, raio, seg=4, colecao=None):
    """A rounded-rectangle section (for rails), as a closed 2D curve object (hidden)."""
    hw, hh = largura / 2, altura / 2
    r = min(raio, hw, hh)
    pts = []
    for cx, cy, a0 in ((hw - r, hh - r, 0), (-hw + r, hh - r, 90), (-hw + r, -hh + r, 180), (hw - r, -hh + r, 270)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    cu = bpy.data.curves.new(nome, "CURVE")
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, (x, y) in zip(sp.points, pts):
        p.co = (x, y, 0, 1)
    sp.use_cyclic_u = True
    ob = bpy.data.objects.new(nome, cu)
    (colecao or bpy.context.scene.collection).objects.link(ob)
    ob.hide_render = True
    ob.hide_viewport = True
    return ob


def juntar(nome, objetos):
    """Parent parts to an empty at the floor so the piece moves as one (origin: bottom centre)."""
    raiz = bpy.data.objects.new(nome, None)
    bpy.context.scene.collection.objects.link(raiz)
    for o in objetos:
        o.parent = raiz
    return raiz


def corpo_unico(nome, blocos, voxel=0.007, suavizar=6, colecao=None):
    """One seamless upholstered body from several overlapping rounded blocks (e.g. a sofa's arms + back + deck):
    the blocks are merged into one mesh and fused by a voxel remesh, then lightly smoothed so the inside corners
    soften like padded fabric — no visible joints (user 2026-11-28, lesson L8).
    blocos: list of (sx, sy, sz, r, (x, y, z)) — size, edge radius, location of the block's bottom centre."""
    bm = bmesh.new()
    for i, (sx, sy, sz, r, loc) in enumerate(blocos):
        tmp = almofada(f"{nome}_tmp{i}", sx, sy, sz, r, res=24, edge_frac=0.4, subdiv=0, colecao=colecao)
        me = tmp.data
        for v in me.vertices:
            v.co += Vector(loc)
        bm.from_mesh(me)
        bpy.data.objects.remove(tmp, do_unlink=True)
        bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(nome, me)
    (colecao or bpy.context.scene.collection).objects.link(ob)
    rm = ob.modifiers.new("uniao", "REMESH")
    rm.mode = "VOXEL"
    rm.voxel_size = voxel
    rm.use_smooth_shade = True
    sm = ob.modifiers.new("suavizar", "SMOOTH")
    sm.factor = 0.6
    sm.iterations = suavizar
    return ob


def prisma_arredondado(nome, sx, sy, sz, r_planta, r_aresta, colecao=None, seg=12):
    """A solid with a rounded-rectangle plan (corner radius r_planta) and rounded edges (radius r_aresta) — stone tops,
    slabs, plinths. Built as a filled 2D curve, extruded and bevelled; origin at the bottom centre."""
    r_aresta = min(r_aresta, sz / 2 * 0.98)
    w, d = sx - 2 * r_aresta, sy - 2 * r_aresta
    rp = max(0.0005, min(r_planta - r_aresta, w / 2 * 0.98, d / 2 * 0.98))
    pts = []
    for cx, cy, a0 in ((w / 2 - rp, d / 2 - rp, 0), (-w / 2 + rp, d / 2 - rp, 90), (-w / 2 + rp, -d / 2 + rp, 180),
                       (w / 2 - rp, -d / 2 + rp, 270)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            pts.append((cx + rp * math.cos(a), cy + rp * math.sin(a)))
    cu = bpy.data.curves.new(nome, "CURVE")
    cu.dimensions = "2D"
    cu.fill_mode = "BOTH"
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, (x, y) in zip(sp.points, pts):
        p.co = (x, y, 0, 1)
    sp.use_cyclic_u = True
    cu.extrude = max(0.0, sz / 2 - r_aresta)
    cu.bevel_depth = r_aresta
    cu.bevel_resolution = 5
    ob = bpy.data.objects.new(nome, cu)
    (colecao or bpy.context.scene.collection).objects.link(ob)
    ob.location.z = sz / 2
    return ob

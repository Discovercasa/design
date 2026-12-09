"""Real 360° photos (equirectangular, Cycles) from a saved scene, for the navigation page's tour (stage 5).

  blender -b <cena.blend> --factory-startup -P ferramentas/apartamentos/render_360.py -- --saida <dir>
          --ponto <nome> X Y [rumo [exposicao]] [--ponto ...] [--olho 1.60] [--res 4096x2048] [--amostras 128]
          [--previa] [--textura 2048] [--exposicao -0.25] [--temperatura 4800] [--esconder teto_difuso,...]
          [--sitio <site.glb> --sitio-pos E0,N0,U0,K,cx,cz [--sitio-sem predio_,...]
           [--sitio-recorte x0,x1,y0,y1,z0,z1 ...] [--sitio-descer 0.012]]

X, Y: the camera in the scene's own frame (metres); rumo: the image centre's direction in that frame (radians,
anticlockwise from +X; default 0); exposicao: this photo's own exposure (a room lit only by its lamps, like the
review stills' bathroom views). The scene keeps its light and colour management (the approved review look:
AgX Medium High Contrast); --exposicao overrides the exposure. --previa: 1536 x 768, 24 samples (a check of where the
camera stands and of the light, ~1-3 min on a GTX 1050 Ti). --textura: the render's texture size limit (the whole T3
fills the 4 GB card: 2048 keeps it on the GPU). Writes <saida>/<nome>.jpg (quality 92) and a lighter <nome>_2048.jpg
(--leve), and prints one line per photo.

The page's frame: plan (x, z) -> library room scenes X = x - cx, Y = cz - z (cx, cz: the scene's origin in the plan);
apartamento_real.py X = x, Y = -z. The page turns the photo so its centre looks along `rumo` (see pagina_navegacao.py).

--sitio: the site around the apartment (the page's exterior GLB, glTF Y-up = (E, U, -N)) put into the scene, so a
balcony or a window sees the street, the trees and the neighbours instead of a bare ground plane. The page places an
apartment's plan (x, y, z) at E = E0 + K z, N = N0 + K x, U = U0 + y (pagina_navegacao.py); inverted for the scene frame:
X = (N - N0)/K - cx, Y = cz - (E - E0)/K, Z = U - U0 (apartamento_real.py: cx = cz = 0). --sitio-sem: top nodes left out
(the apartments' markers, the sketch's camera and light). --sitio-recorte: boxes in the scene's frame where the site
gives way to the scene (the building's own window panes, balconies and volumes over the room's opening): the building's
volumes (predio_*) get a boolean cut, every other site mesh loses the faces whose centre is inside. --sitio-descer: the
site a little lower, so its balcony floors do not fight the scene's own floor.
"""
import argparse
import math
import os
import sys
import time

import bmesh
import bpy
from mathutils import Vector


def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--saida", required=True)
    ap.add_argument("--ponto", nargs="+", action="append", required=True, metavar="NOME X Y [RUMO [EXPOSICAO]]")
    ap.add_argument("--olho", type=float, default=1.60)
    ap.add_argument("--res", default="4096x2048")
    ap.add_argument("--amostras", type=int, default=128)
    ap.add_argument("--previa", action="store_true")
    ap.add_argument("--textura", default=None, help="texture size limit for the render: 1024, 2048, 4096")
    ap.add_argument("--exposicao", type=float, default=None)
    ap.add_argument("--temperatura", type=float, default=None,
                    help="white balance (Blender 4.3+ view settings): the colour temperature that reads as white, e.g. "
                         "4800 takes about half the amber of 2700 K lamps away (13-pagina-3d-realista.md §3)")
    ap.add_argument("--leve", type=int, default=2048, help="also a lighter copy <nome>_<px>.jpg this wide (0: none) "
                                                             "for a page that must stay small (phone, e-mail)")
    ap.add_argument("--esconder", default=None, help="objects (lights too) whose names start with these, comma-separated, "
                                                      "left out of the render (e.g. a review still's fill light)")
    ap.add_argument("--sitio", default=None, help="the site GLB to put around the scene (the page's exterior)")
    ap.add_argument("--sitio-pos", default=None, help="E0,N0,U0,K,cx,cz: the apartment's place in the site, the scene's "
                                                       "origin in the plan")
    ap.add_argument("--sitio-sem", default="apartamento_,Camera,Light,Cube,linhas",
                    help="top-level site nodes left out, by name prefix, comma-separated")
    ap.add_argument("--sitio-recorte", action="append", default=[], help="x0,x1,y0,y1,z0,z1 (scene frame)")
    ap.add_argument("--sitio-descer", type=float, default=0.0)
    return ap.parse_args(a)


def sitio(sc, glb, pos, sem, recortes=(), descer=0.0):
    """Import the site GLB under an empty that carries it into the scene's frame (see the module notes)."""
    E0, N0, U0, K, cx, cz = map(float, pos.split(","))
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=glb)
    novos = [o for o in bpy.data.objects if o not in antes]
    fora = tuple(p for p in sem.split(",") if p)
    for o in [o for o in novos if o.parent is None and o.name.startswith(fora)]:
        for c in list(o.children_recursive) + [o]:
            bpy.data.objects.remove(c, do_unlink=True)
    novos = [o for o in bpy.data.objects if o not in antes]
    raiz = bpy.data.objects.new("sitio_raiz", None)
    sc.collection.objects.link(raiz)
    # Blender's glTF import: (x, y, z) = (E, N, U); scene X = N/K - N0/K - cx, Y = -E/K + E0/K + cz, Z = U - U0
    raiz.rotation_euler = (0.0, 0.0, -math.pi / 2)
    raiz.scale = (1 / K, 1 / K, 1.0)
    raiz.location = (-N0 / K - cx, E0 / K + cz, -U0 - descer)
    for o in novos:
        if o.parent is None:
            o.parent = raiz
    bpy.context.view_layer.update()
    cortes = 0
    for r in recortes:
        x0, x1, y0, y1, z0, z1 = map(float, r.split(","))
        dentro = lambda v: x0 <= v.x <= x1 and y0 <= v.y <= y1 and z0 <= v.z <= z1
        faca = None
        for o in novos:
            if o.type != "MESH":
                continue
            mw = o.matrix_world
            bb = [mw @ Vector(c) for c in o.bound_box]
            if (max(v.x for v in bb) < x0 or min(v.x for v in bb) > x1 or max(v.y for v in bb) < y0
                    or min(v.y for v in bb) > y1 or max(v.z for v in bb) < z0 or min(v.z for v in bb) > z1):
                continue
            if o.name.startswith("predio_"):              # a closed volume: cut the box out of it
                if faca is None:
                    me = bpy.data.meshes.new("sitio_faca")
                    bm = bmesh.new()
                    bmesh.ops.create_cube(bm, size=1.0)
                    bm.to_mesh(me)
                    bm.free()
                    faca = bpy.data.objects.new("sitio_faca", me)
                    sc.collection.objects.link(faca)
                    faca.location = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
                    faca.scale = (x1 - x0, y1 - y0, z1 - z0)
                    faca.hide_render = True
                    faca.display_type = "BOUNDS"
                if o.data.users > 1:
                    o.data = o.data.copy()
                md = o.modifiers.new("recorte", "BOOLEAN")
                md.operation, md.object, md.solver = "DIFFERENCE", faca, "EXACT"
                cortes += 1
                continue
            if o.data.users > 1:
                o.data = o.data.copy()
            bm = bmesh.new()
            bm.from_mesh(o.data)
            fora_ = [f for f in bm.faces if dentro(mw @ f.calc_center_median())]
            if fora_:
                bmesh.ops.delete(bm, geom=fora_, context="FACES")
                bm.to_mesh(o.data)
                cortes += len(fora_)
            bm.free()
    print(f"SITIO {len(novos)} objetos, raiz em {tuple(round(v, 2) for v in raiz.location)}, {cortes} cortes")


def gpu(sc):
    try:
        pr = bpy.context.preferences.addons["cycles"].preferences
        for tipo in ("OPTIX", "CUDA"):
            try:
                pr.compute_device_type = tipo
                pr.get_devices()
                if any(d.type == tipo for d in pr.devices):
                    break
            except TypeError:
                continue
        for d in pr.devices:
            d.use = d.type != "CPU"
        sc.cycles.device = "GPU" if any(d.use for d in pr.devices) else "CPU"
    except Exception as e:  # CPU fallback
        print("GPU:", e)


def main():
    a = args()
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    gpu(sc)
    rx, ry = (1536, 768) if a.previa else map(int, a.res.lower().split("x"))
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = rx, ry, 100
    sc.cycles.samples = 24 if a.previa else a.amostras
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.02 if a.previa else 0.01
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    if not sc.cycles.sample_clamp_indirect:              # 0 = unclamped: fireflies through the glass
        sc.cycles.sample_clamp_indirect = 6.0
    if a.textura:
        sc.render.use_simplify = True
        sc.cycles.texture_limit_render = str(a.textura)
    if a.exposicao is not None:
        sc.view_settings.exposure = a.exposicao
    if a.temperatura and hasattr(sc.view_settings, "use_white_balance"):
        sc.view_settings.use_white_balance = True
        sc.view_settings.white_balance_temperature = a.temperatura
        sc.view_settings.white_balance_tint = 0.0
    if a.sitio:
        sitio(sc, a.sitio, a.sitio_pos, a.sitio_sem, a.sitio_recorte, a.sitio_descer)
    if a.esconder:
        pref = tuple(a.esconder.split(","))
        for o in sc.objects:
            if o.name.startswith(pref):
                o.hide_render = True
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 92
    cam = bpy.data.cameras.new("pano360")
    cam.type = "PANO"
    for alvo in (cam, getattr(cam, "cycles", None)):     # 4.x: on the camera; older: cycles settings
        try:
            alvo.panorama_type = "EQUIRECTANGULAR"
            break
        except Exception:
            continue
    cam.clip_start = 0.03
    cam.clip_end = 3000
    ob = bpy.data.objects.new("pano360", cam)
    sc.collection.objects.link(ob)
    sc.camera = ob
    os.makedirs(a.saida, exist_ok=True)
    expo = sc.view_settings.exposure
    for p in a.ponto:
        if len(p) not in (3, 4, 5):
            sys.exit(f"--ponto NOME X Y [RUMO [EXPOSICAO]]: {p}")
        nome, x, y = p[0], float(p[1]), float(p[2])
        rumo = float(p[3]) if len(p) >= 4 else 0.0
        sc.view_settings.exposure = float(p[4]) if len(p) == 5 else expo
        ob.location = (x, y, a.olho)
        ob.rotation_euler = Vector((math.cos(rumo), math.sin(rumo), 0)).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(os.path.abspath(a.saida), nome + ".jpg")
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"PANO {nome} {rx}x{ry} {sc.cycles.samples} amostras exp {sc.view_settings.exposure:g} "
              f"{time.time() - t0:.0f} s -> {sc.render.filepath}")
        if a.leve and not a.previa and a.leve < rx:
            im = bpy.data.images.load(sc.render.filepath)
            im.scale(a.leve, a.leve // 2)
            leve = os.path.join(os.path.abspath(a.saida), f"{nome}_{a.leve}.jpg")
            im.file_format = "JPEG"
            try:                                       # the photo's own bytes (save_render would apply AgX again)
                im.save(filepath=leve, quality=85)
            except TypeError:
                im.filepath_raw = leve
                im.save()
            bpy.data.images.remove(im)


if __name__ == "__main__":
    main()

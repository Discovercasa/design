"""Style boards of an apartment project (stage 3): per apartment the idea, the palette, the materials with their real CC0
textures (from the local asset library), the hero pieces and the decoration per room (the local CC0 models rendered as
thumbnails, else a swatch of the item's colour) — one self-contained page for the user's approval of the style.

    blender -b --factory-startup --python ferramentas/apartamentos/quadro_estilos.py -- <projeto>
      reads   <projeto>/dados/estilos.json (designer-interiores: per apartment estilo, ideia, paleta, materiais with
              "textura" = a folder of BOB/_trabalho/assets/polyhaven or "falta" = a CC0 asset still to download,
              pecas with "modelo" = text naming a local CC0 model (the first name found in the asset manifest is
              rendered), "nosso…" (we model it) or "falta: <id>", luz)
      writes  <projeto>/modelos/estilos/Quadros_estilo.html (+ the thumbnails tex_*.jpg, peca_*.jpg, cached)

The page shows the client's apartments: never in Git, never published.
"""
import base64
import html
import json
import math
import os
import re
import sys

import bpy
from mathutils import Vector

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PROJ = os.path.abspath(ARGV[0])
AQUI = os.path.dirname(os.path.abspath(__file__))
ATIVOS = os.path.join(AQUI, "..", "..", "_trabalho", "assets", "polyhaven")
SAIDA = os.path.join(PROJ, "modelos", "estilos")
os.makedirs(SAIDA, exist_ok=True)
E = json.load(open(os.path.join(PROJ, "dados", "estilos.json"), encoding="utf-8"))
MAN = json.load(open(os.path.join(ATIVOS, "manifesto.json"), encoding="utf-8"))
NOMES = {"t3": "T3 · R/C", "t2": "T2 · 2.º andar", "t1": "T1 · 5.º andar"}
_pl = os.path.join(PROJ, "dados", "plantas.json")
SALAS = {k: {d["id"]: d["nome"] for d in a["divisoes"]} for k, a in json.load(open(_pl, encoding="utf-8"))["apartamentos"].items()} if os.path.exists(_pl) else {}


def difusa(ativo):
    for rel in ("Diffuse.jpg", os.path.join("4k", "Diffuse.jpg"), os.path.join("2k", "Diffuse.jpg")):
        p = os.path.join(ATIVOS, ativo, rel)
        if os.path.exists(p):
            return p
    pasta = os.path.join(ATIVOS, ativo)
    for raiz, _, fs in os.walk(pasta) if os.path.isdir(pasta) else []:
        for f in fs:
            if "diff" in f.lower() and f.lower().endswith((".jpg", ".png")):
                return os.path.join(raiz, f)
    return None


def miniatura_textura(ativo, lado=320, cor=None):
    """A square sample of the texture; with cor (#RRGGBB) re-tinted to that colour, keeping the texture's relief
    (its luminance around the mean, softened)."""
    out = os.path.join(SAIDA, f"tex_{ativo}{'_' + cor.lstrip('#').lower() if cor else ''}.jpg")
    if os.path.exists(out):
        return out
    src = difusa(ativo)
    if not src:
        return None
    im = bpy.data.images.load(src)
    im.scale(lado, lado)
    if cor:
        import numpy as np
        a = np.empty(lado * lado * 4, dtype=np.float32)
        im.pixels.foreach_get(a)
        a = a.reshape(-1, 4)
        L = a[:, :3] @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
        rel = np.clip(L / max(float(L.mean()), 1e-3), 0.55, 1.45)
        alvo = np.array([int(cor.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)], dtype=np.float32)
        a[:, :3] = np.clip(alvo[None, :] * (1 + 0.55 * (rel[:, None] - 1)), 0, 1)
        im.pixels.foreach_set(a.ravel())
    im.filepath_raw = out
    im.file_format = "JPEG"
    im.save()
    bpy.data.images.remove(im)
    return out


def miniatura_peca(modelo):
    out = os.path.join(SAIDA, f"peca_{modelo}.jpg")
    if os.path.exists(out):
        return out
    pasta = os.path.join(ATIVOS, modelo)
    gl = next((os.path.join(pasta, f) for f in sorted(os.listdir(pasta)) if f.endswith((".gltf", ".glb"))), None) if os.path.isdir(pasta) else None
    if not gl:
        return None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    cena = bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=gl)
    obs = [o for o in cena.objects if o.type == "MESH"]
    pts = [o.matrix_world @ Vector(c) for o in obs for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    centro, tam = (lo + hi) / 2, max((hi - lo).length, 0.1)
    cd = bpy.data.cameras.new("c")
    cd.lens = 60
    cam = bpy.data.objects.new("c", cd)
    cena.collection.objects.link(cam)
    d = Vector((math.sin(math.radians(35)), -math.cos(math.radians(35)), 0.45)).normalized()
    cam.location = centro + d * tam * 2.1
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cena.camera = cam
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.86, 0.84, 0.81, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.2
    cena.world = w
    sd = bpy.data.lights.new("s", "SUN")
    sd.energy = 3.0
    so = bpy.data.objects.new("s", sd)
    so.rotation_euler = (math.radians(50), 0, math.radians(30))
    cena.collection.objects.link(so)
    cena.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
    cena.view_settings.view_transform = "AgX"
    cena.render.resolution_x, cena.render.resolution_y = 400, 300
    cena.render.image_settings.file_format = "JPEG"
    cena.render.filepath = out
    bpy.ops.render.render(write_still=True)
    return out


def uri(p):
    return "data:image/jpeg;base64," + base64.b64encode(open(p, "rb").read()).decode("ascii") if p and os.path.exists(p) else ""


def esc(s):
    return html.escape(str(s or ""))


blocos, faltas = [], []
for k in ("t3", "t1", "t2"):
    A = E.get(k)
    if not A:
        continue
    pal = "".join(f'<div class=cor><i style="background:{esc(c["hex"])}"></i><b>{esc(c["nome"])}</b><span>{esc(c.get("onde"))}</span></div>' for c in A.get("paleta", []))
    mats = []
    for m in A.get("materiais", []):
        t = m.get("textura")
        img = uri(miniatura_textura(t, cor=m.get("cor"))) if t else ""
        dim = (MAN.get(t) or {}).get("dimensoes_mm") if t else None
        nota = f"amostra ≈ {dim[0] / 1000:.1f} × {dim[1] / 1000:.1f} m".replace(".", ",") if dim else ""
        if m.get("falta"):
            faltas.append((k, m.get("superficie"), m["falta"]))
        mats.append(f'<div class=mat>{"<img alt=" + chr(34) + esc(t) + chr(34) + " src=" + chr(34) + img + chr(34) + ">" if img else "<div class=sem>" + ("a descarregar" if m.get("falta") else "—") + "</div>"}'
                    f'<b>{esc(m.get("superficie"))}</b><span>{esc(m.get("material"))}</span><em>{esc(nota)}</em></div>')
    pecas = []
    for p in A.get("pecas", []):
        mod = (p.get("modelo") or "").strip()
        locais = [n for n in re.findall(r"[a-z][a-z0-9_]+", mod) if MAN.get(n, {}).get("tipo") == "modelo"]
        img = uri(miniatura_peca(locais[0])) if locais and not mod.startswith("nosso") else ""
        if mod.startswith("falta"):
            faltas.append((k, p.get("peca"), mod.split(":", 1)[-1].strip()))
        etiqueta = ("a modelar por nós" if mod.startswith("nosso") else ("a descarregar" if mod.startswith("falta") else "—"))
        pecas.append(f'<div class=peca>{"<img alt=" + chr(34) + esc(p.get("peca")) + chr(34) + " src=" + chr(34) + img + chr(34) + ">" if img else "<div class=sem>" + esc(etiqueta) + "</div>"}'
                     f'<b>{esc(p.get("peca"))} <small>· {esc(p.get("divisao"))}</small></b><span>{esc(p.get("descricao"))}</span></div>')
    deco, salas = [], []
    for d in A.get("decoracao", []):
        if d.get("divisao") not in salas:
            salas.append(d.get("divisao"))
    for s in salas:
        itens = []
        for d in (x for x in A.get("decoracao", []) if x.get("divisao") == s):
            mod = (d.get("modelo") or "").strip()
            locais = [n for n in re.findall(r"[a-z][a-z0-9_]+", mod) if MAN.get(n, {}).get("tipo") == "modelo"]
            img = uri(miniatura_peca(locais[0])) if locais and not mod.startswith("nosso") else ""
            if mod.startswith("falta"):
                faltas.append((k, d.get("peca"), mod.split(":", 1)[-1].strip()))
            cor = esc(d.get("cor") or "#ece8e1")
            vis = (f'<img alt="{esc(d.get("peca"))}" src="{img}">' if img else
                   f'<div class=sem style="background:{cor}"><span class=etq>{"a modelar" if mod.startswith("nosso") else ("a descarregar" if mod.startswith("falta") else "")}</span></div>')
            itens.append(f'<div class=peca>{vis}<b>{esc(d.get("peca"))}</b><span>{esc(d.get("descricao"))}</span>'
                         f'<em>{esc(d.get("onde"))}</em></div>')
        deco.append(f'<h4>{esc(SALAS.get(k, {}).get(s, s))}</h4><div class=grelha>{"".join(itens)}</div>')
    blocos.append(f'<section><h2>{esc(NOMES.get(k, k))} — {esc(A.get("estilo"))}</h2><p class=ideia>{esc(A.get("ideia"))}</p>'
                  f'<h3>Paleta</h3><div class=paleta>{pal}</div><h3>Materiais</h3><div class=grelha>{"".join(mats)}</div>'
                  f'<h3>Peças que definem o ambiente</h3><div class=grelha>{"".join(pecas)}</div>'
                  f'{"<h3>Decoração</h3>" + "".join(deco) if deco else ""}'
                  f'<h3>Luz</h3><p>{esc(A.get("luz"))}</p></section>')
lista_faltas = "".join(f"<li>{esc(NOMES.get(k, k))} · {esc(s)}: {esc(f)}</li>" for k, s, f in faltas)
pag = f"""<!doctype html><html lang=pt><head><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1">
<title>Quadros de estilo</title><style>
:root{{--fundo:#f4f2ee;--cartao:#fff;--texto:#23221f;--suave:#6c6962;--linha:#dedad2}}*{{box-sizing:border-box}}
body{{margin:0;background:var(--fundo);color:var(--texto);font:15px/1.5 system-ui,sans-serif}}main{{max-width:1180px;margin:0 auto;padding:16px}}
h1{{font-size:22px;margin:4px 0}}section{{background:var(--cartao);border:1px solid var(--linha);border-radius:12px;padding:16px;margin:16px 0}}
h2{{font-size:19px;margin:0 0 6px}}h3{{font-size:15px;margin:16px 0 8px;color:#4a463f}}.ideia{{color:#3d3a35;margin:0}}
.paleta{{display:flex;flex-wrap:wrap;gap:10px}}.cor{{width:130px;font-size:12px}}.cor i{{display:block;height:58px;border-radius:8px;border:1px solid #0001}}
.cor b{{display:block;margin-top:4px}}.cor span{{color:var(--suave)}}
.grelha{{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:12px}}.mat,.peca{{font-size:12.5px}}
.mat img,.peca img,.sem{{width:100%;aspect-ratio:1;object-fit:cover;border-radius:8px;display:grid;place-items:center;background:#ece8e1;color:var(--suave)}}
.peca img,.peca .sem{{aspect-ratio:4/3}}.mat b,.peca b{{display:block;margin-top:5px}}.mat span,.peca span{{display:block;color:#3d3a35}}.mat em{{color:var(--suave);font-style:normal}}
.nota{{color:var(--suave)}}h4{{font-size:13.5px;margin:12px 0 6px;color:#6c6962}}
.peca em{{display:block;color:var(--suave);font-style:normal;font-size:12px}}.etq{{background:#fffc;border-radius:4px;padding:1px 6px;font-size:11px;color:#3d3a35}}</style></head><body><main><h1>Apartamentos Senhora da Hora · Fase 3 — quadros de estilo</h1>
<p class=nota>Texturas reais (digitalizações CC0) e modelos CC0 da nossa biblioteca; as peças marcadas «a modelar por nós» fazem-se na fase 4.
Para aprovar o estilo antes da sala-piloto.</p>{"".join(blocos)}
{"<section><h2>Materiais e peças ainda a descarregar (CC0)</h2><ul>" + lista_faltas + "</ul></section>" if faltas else ""}</main></body></html>"""
open(os.path.join(SAIDA, "Quadros_estilo.html"), "w", encoding="utf-8").write(pag)
print("quadros:", os.path.join(SAIDA, "Quadros_estilo.html"), "faltas:", len(faltas))

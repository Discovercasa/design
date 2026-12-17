"""Navigation test page (a dry run of stage 6's single page): ONE self-contained HTML file (opens offline, also on a
phone). The building on its site (the stage 1 sketch); tap an apartment to enter it: the building is cut at that
floor and the apartment's grey 3D (walls with openings, floors, furniture boxes from plantas.json + mobiliario.json)
stands in place; then a simulated 360° view per room at eye height (the final page puts the baked 360° photos there).
Where <projeto>/modelos/navegacao/web/ holds the apartment's interior exported by exportar_web.py (the Cycles scenes'
meshes and baked finishes: t2_*.glb, t1_*.glb, t3_proposta.glb), that interior replaces the grey boxes, decoded only
when the apartment is entered.

    python ferramentas/apartamentos/pagina_navegacao.py <projeto> [<saida.html>] [--leve] [--esboco] [--com-atual]
      reads   <projeto>/dados/sitio.json, plantas.json, mobiliario.json, estilos.json; modelos/esboco/exterior_real.glb
              (the realistic site, baked light, unlit: sitio_blender.py --realista) or else the sketch esboco.glb
      writes  <projeto>/modelos/navegacao/Navegacao_teste.html (default)
      360° photos: <projeto>/modelos/navegacao/360/<variante>_<divisão>.jpg (render_360.py), shown in the room's 360° view
      baked light: web/<nome>_lm.jpg + <nome>_luz.json beside a GLB (exportar_web.py --luz), drawn colour x light

Plan axes (plantas.json _eixos): x along the building (north), z in depth (east). Site (sitio.json): E, N, U.
E = E0 + K z, N = N0 + K x, U = U0 + y, with E0, N0 putting the slab corner (laje x0, z0) on the corner of the
apartment's box in sitio.json (K: the plan's scale, T3 1,0149) and U0 = 0,4 + 2,9 piso. three.js: (x, y, z) = (E, U, -N),
so each apartment is a group turned +90° about y, scaled (K, 1, K), at (E0, U0, -N0).
The page holds the client's building and plans: internal review only — never in Git, never published.
"""
import base64
import datetime
import gzip
import json
import os
import math
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "pagina"))
import gerar_pagina as gp  # noqa: E402  (its three.js bundler)

gp.ENTRADAS = ["build/three.module.js", "examples/jsm/controls/OrbitControls.js", "examples/jsm/loaders/GLTFLoader.js",
               "examples/jsm/environments/RoomEnvironment.js", "examples/jsm/loaders/DRACOLoader.js"]
TINTA = {"sofa": "#cdbfac", "poltrona": "#cdbfac", "cama": "#e2dace", "roupeiro": "#c9bba8", "tapete": "#e9e2d4",
         "bancada": "#c3c9cb", "ilha": "#c3c9cb", "armario_alto": "#c3c9cb", "armario_suspenso": "#c3c9cb",
         "frigorifico": "#b8bec0", "sanita": "#f1f3f4", "lavatorio": "#f1f3f4", "base_duche": "#dfe7ea", "banheira": "#eef2f3",
         "bide": "#f1f3f4", "planta": "#8fa57e", "tv": "#3a3d40", "espelho": "#cfdde3", "cortinado": "#efece4"}
OLHO = 1.60          # eye height of the simulated 360° views (the final 360° cameras: 1,55-1,65)
PISO = ["R/C", "1.º andar", "2.º andar", "3.º andar", "4.º andar", "5.º andar", "6.º andar"]


def r2(v):
    return round(v, 3)


def paredes(ap, modo):
    """The walls as boxes [x0, z0, x1, z1, y0, y1] (apartamento_blender.construir, whole height)."""
    H, caixas = ap.get("pe_direito", 2.5), []
    for w in ap["paredes"]:
        if w.get("mode") not in (None, modo):
            continue
        (ax, az), (bx, bz), t = w["a"], w["b"], w["t"]
        horiz = abs(az - bz) < 1e-6
        x0, z0, x1, z1 = (min(ax, bx), az - t / 2, max(ax, bx), az + t / 2) if horiz else (ax - t / 2, min(az, bz), ax + t / 2, max(az, bz))
        s, fim = (x0, x1) if horiz else (z0, z1)

        def seg(p, q, y0, y1):
            if q - p > 1e-4 and y1 - y0 > 1e-4:
                caixas.append([r2(v) for v in ((p, z0, q, z1) if horiz else (x0, p, x1, q))] + [r2(y0), r2(y1)])
        for o in sorted(w.get("o", []), key=lambda o: o["r"][0]):
            a, b = o["r"]
            seg(s, a, 0, H)
            if o["k"] == "win":
                seg(a, b, 0, o.get("sill", 0.9))
            seg(a, b, o.get("head", 2.1 if o["k"] != "open" else 2.25), H)
            s = b
        seg(s, fim, 0, H)
    return caixas


def paredes_exteriores(ap, modo, folga=0.006):
    """The outer walls (ids E…) for an interior made of room scenes, which carry only the inner faces: boxes as
    `paredes` with both faces and every opening pulled back by `folga`, so the scenes' own faces, reveals and frames stay
    in front; the top 6 mm above the ceiling line, level with the caps of the inner walls."""
    H, caixas = ap.get("pe_direito", 2.5), []
    topo = H + 0.006
    for w in ap["paredes"]:
        if not w["id"].startswith("E") or w.get("mode") not in (None, modo):
            continue
        (ax, az), (bx, bz), t = w["a"], w["b"], w["t"] / 2 - folga
        horiz = abs(az - bz) < 1e-6
        x0, z0, x1, z1 = (min(ax, bx), az - t, max(ax, bx), az + t) if horiz else (ax - t, min(az, bz), ax + t, max(az, bz))
        s, fim = (x0, x1) if horiz else (z0, z1)

        def seg(p, q, y0, y1):
            if q - p > 1e-4 and y1 - y0 > 1e-4:
                caixas.append([r2(v) if abs(v - round(v, 2)) < 1e-9 else round(v, 4)
                               for v in ((p, z0, q, z1) if horiz else (x0, p, x1, q))] + [round(y0, 4), round(y1, 4)])
        for o in sorted(w.get("o", []), key=lambda o: o["r"][0]):
            a, b = o["r"][0] - folga, o["r"][1] + folga
            seg(s, a, 0, topo)
            if o["k"] == "win":
                seg(a, b, 0, o.get("sill", 0.9) - folga)
            seg(a, b, o.get("head", 2.1 if o["k"] != "open" else 2.25) + folga, topo)
            s = b
        seg(s, fim, 0, topo)
    return caixas


def modulos():
    """gp._modulos(), with DRACOLoader's default decoder URLs (resolved against import.meta.url, a blob: URL in a
    one-file page, which throws) pinned to a dummy origin: the page gives the decoder its own blob URLs."""
    m = gp._modulos()
    k = "examples/jsm/loaders/DRACOLoader.js"
    if k in m:
        src = gzip.decompress(base64.b64decode(m[k])).decode("utf-8")
        src = src.replace("import.meta.url", "'https://pagina.invalid/examples/jsm/loaders/DRACOLoader.js'")
        m[k] = base64.b64encode(gzip.compress(src.encode("utf-8"), 9, mtime=0)).decode("ascii")
    return m


def area(poly):
    return abs(sum(x0 * z1 - x1 * z0 for (x0, z0), (x1, z1) in zip(poly, poly[1:] + poly[:1]))) / 2


def dentro(x, z, poly):
    d = False
    for (x0, z0), (x1, z1) in zip(poly, poly[1:] + poly[:1]):
        if (z0 > z) != (z1 > z) and x < x0 + (z - z0) * (x1 - x0) / (z1 - z0):
            d = not d
    return d


def dist_seg(x, z, a, b):
    (ax, az), (bx, bz) = a, b
    dx, dz = bx - ax, bz - az
    t = max(0.0, min(1.0, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz or 1)))
    return math.hypot(x - ax - t * dx, z - az - t * dz)


def ponto_360(poly, pecas):
    """Where the 360° camera stands: inside the room, as far as it can from the walls and from what stands at body
    height (rugs and what hangs above 1,8 m do not count), nudged towards the room's middle; it looks towards the
    farthest corner (the longest view)."""
    xs, zs = [p[0] for p in poly], [p[1] for p in poly]
    cx, cz = sum(xs) / len(xs), sum(zs) / len(zs)
    obst = [p for p in pecas if p["y"][1] > 0.3 and p["y"][0] < 1.8]
    melhor, P = -1e9, (cx, cz)
    passo = 0.1
    x = min(xs) + passo / 2
    while x < max(xs):
        z = min(zs) + passo / 2
        while z < max(zs):
            if dentro(x, z, poly):
                d = min(dist_seg(x, z, a, b) for a, b in zip(poly, poly[1:] + poly[:1]))
                for p in obst:
                    ex = max(p["x"][0] - x, 0, x - p["x"][1])
                    ez = max(p["z"][0] - z, 0, z - p["z"][1])
                    d = min(d, math.hypot(ex, ez))
                nota = min(d, 0.9) - 0.08 * math.hypot(x - cx, z - cz)
                if nota > melhor:
                    melhor, P = nota, (x, z)
            z += passo
        x += passo
    longe = max(poly, key=lambda q: math.hypot(q[0] - P[0], q[1] - P[1]))
    return [r2(P[0]), r2(P[1])], r2(math.atan2(longe[1] - P[1], longe[0] - P[0]))


def variante(ap, var, mob):
    modo = "cur" if var.endswith("atual") else "pro"
    pecas = mob[var]
    divs = []
    for d in ap["divisoes"]:
        poly = [[r2(x), r2(z)] for x, z in d["contorno"]]
        cor = "#d9cdb9" if "Deck" in str(d.get("piso_atual")) and modo == "cur" else (
            "#e3e1dc" if "Gr" in str(d.get("piso_proposta")) or "Cer" in str(d.get("piso_atual")) else "#e6dccb")
        P, rumo = ponto_360(poly, pecas)
        divs.append({"id": d["id"], "nome": d.get("nome", d["id"]), "contorno": poly, "cor": cor, "area": round(area(poly), 1),
                     "p360": P, "rumo": rumo})
    varanda = []
    if ap.get("varanda") and modo == "pro":
        v, e = ap["varanda"], 0.10
        h = v.get("parapeito", 1.1)
        varanda = [[v["x"][0], v["z"][0], v["x"][1], v["z"][1], -0.2, 0.0],
                   [v["x"][0], v["z"][1] - e, v["x"][1], v["z"][1], 0.0, h],
                   [v["x"][0], v["z"][0], v["x"][0] + e, v["z"][1] - e, 0.0, h],
                   [v["x"][1] - e, v["z"][0], v["x"][1], v["z"][1] - e, 0.0, h]]
    return {
        "paredes": paredes(ap, modo), "exteriores": paredes_exteriores(ap, modo), "divisoes": divs, "varanda": varanda,
        "pecas": [{"x": [r2(v) for v in p["x"]], "z": [r2(v) for v in p["z"]], "y": [r2(v) for v in p["y"]],
                   "cor": TINTA.get(p["peca"], "#d6d0c6"), "r": 1 if p.get("forma") == "redonda" else 0,
                   "nome": p.get("nome", p["peca"])} for p in pecas],
    }


ESBOCO = False    # --esboco: the stage 1 sketch even where the realistic exterior exists
VISTAS = {}       # modelos/navegacao/360/vistas.json (fotos_360.py --vistas)
WEBP = False      # --webp: the WebP copies of the 360° photos (para_webp.py) instead of the JPEGs
COM_ATUAL = "--com-atual" in sys.argv     # show the T3 «Estado atual» (grey test model) again
LEVE = False      # --leve: the 2048-wide copies of the 360° photos (a page small enough for a phone or an e-mail)
# the 3D's own exposure step per room (EV, the 3D only; the photo's exposure stays as rendered): the T2 and T1 photos come
# from the library's room scenes (fotos_360.py CENAS), each lit on its own, while the 3D bakes the whole apartment's scene,
# so a room can read darker or lighter as a whole than its photo. Measured on the page, 3D vs photo from the same point
# (T2 final 2026-12-15: bedroom 1 −20 levels on walls, ceiling and bed alike, hall −10). Bedroom 1 at +1 EV: walls 230 vs
# 229, ceiling 227 vs 227, bed 235 vs 233 — its room scene simply had twice the light; hall at +0,3: walls 218 vs 218
# T1 (files of 11/12, the version the user approved, 2026-12-17): the whole frame read 8–19 levels darker than the
# photos in every room (sala −13, cozinha −15, hall −13, quarto −9, wc −8); measured at 0 / 0,2 / 0,4 EV on the page:
# sala, cozinha and hall within −5…+1 at 0,4, quarto at 0,3, wc at 0,2 (−4…+2)
AJUSTE_3D = {("t2", "q1"): 1.0, ("t2", "hall"): 0.3,
             ("t1", "sala"): 0.4, ("t1", "coz"): 0.4, ("t1", "hall"): 0.4, ("t1", "q1"): 0.3, ("t1", "wc"): 0.2}


def main(proj, saida=None):
    proj = Path(proj)
    S = json.loads((proj / "dados" / "sitio.json").read_text(encoding="utf-8"))
    P = json.loads((proj / "dados" / "plantas.json").read_text(encoding="utf-8"))["apartamentos"]
    MOB = json.loads((proj / "dados" / "mobiliario.json").read_text(encoding="utf-8"))
    EST = json.loads((proj / "dados" / "estilos.json").read_text(encoding="utf-8"))
    pr = S["predio"]
    apts = []
    for A in S["apartamentos"]:
        ap = P[A["id"]]
        K = ap.get("K", 1.0)
        x0, z0, x1, z1 = ap["laje"]
        E0, N0 = A["E"][0] - K * z0, A["N"][0] - K * x0
        erro = max(abs(E0 + K * z1 - A["E"][1]), abs(N0 + K * x1 - A["N"][1]))
        if erro > 0.05:
            print(f"aviso: {A['nome']} — a laje da planta não bate com a caixa do sítio ({erro:.2f} m)")
        U0 = pr["piso_rc"] + A["piso"] * pr["pe_direito"]
        vars_ = [k for k in MOB if not k.startswith("_") and isinstance(MOB[k], list) and k.split("_")[0] == A["id"]
                 and (COM_ATUAL or not k.endswith("atual"))]   # the current state is a grey test model: hidden (user 2026-12-11)
        vars_.sort(key=lambda k: (not k.endswith("atual"), k))
        estilo = EST.get(A["id"], {}).get("estilo", "").split(" — ")[0]
        apts.append({
            "id": A["id"], "nome": A["nome"], "piso": A["piso"], "pisoNome": PISO[A["piso"]], "cor": A["cor"],
            "E0": r2(E0), "N0": r2(N0), "U0": r2(U0), "K": K, "H": ap.get("pe_direito", 2.5),
            "fachada": "poente" if A["E"][0] <= 0.01 else "nascente", "estilo": estilo,
            "centro": [r2((x0 + x1) / 2), r2((z0 + z1) / 2)], "extensao": r2(max(x1 - x0, z1 - z0) * K),
            "variantes": {v: dict(variante(ap, v, MOB), nome=("Estado atual" if v.endswith("atual") else
                                                               "Proposta" if v.endswith("proposta") else "Proposta"))
                          for v in vars_},
        })
    fv = proj / "modelos" / "navegacao" / "360" / "vistas.json"
    VISTAS.update(json.loads(fv.read_text(encoding="utf-8")) if fv.exists() else {})
    web, blocos = proj / "modelos" / "navegacao" / "web", []
    pmq = Path(os.environ.get("MAQUETE_DIR") or proj / "modelos" / "navegacao" / "maquete")   # env: a test set
    for a in apts:
        for v, V in a["variantes"].items():
            fj = pmq / f"{v}_maquete.json"
            M = json.loads(fj.read_text(encoding="utf-8")) if fj.exists() else None
            if M and all((pmq / f"{v}_f{k:02d}.webp").exists() for k in range(M["frames"])):
                # maquete.py: the cut-open apartment rendered from N angles replaces the live interior (user 2026-12-10)
                V["maquete"] = {"frames": M["frames"], "res": M["res"], "vistas": M["vistas"],
                                "quadros": [{"pontos": q["pontos"]} for q in M["quadros"]]}
                tam = 0
                for k in range(M["frames"]):
                    f = pmq / f"{v}_f{k:02d}.webp"
                    tam += f.stat().st_size
                    blocos.append(f'<script id="mq_{v}_{k}" type="text/plain">{base64.b64encode(f.read_bytes()).decode("ascii")}</script>')
                print(f"maquete {v}: {M['frames']} ângulos {M['res'][0]}x{M['res'][1]}, {tam / 2**20:.1f} MiB")
                # beside the maquette, the 3D you can enter and walk through (user 2026-12-11): the WHOLE apartment's
                # export (one scene, exportar_web.py on modelos/real/<var>/cena.blend), never the room-by-room ones
                fich = [f for f in [web / f"{v}.glb"] if f.exists()]
                if not fich:
                    print(f"AVISO {v}: sem o 3D do apartamento inteiro (web/{v}.glb): só a maquete")
            else:
                fich = sorted(web.glob(f"{v}.glb")) + sorted(web.glob(f"{v}_*.glb")) if "_" in v else sorted(web.glob(f"{v}_*.glb"))
            V["glb"] = [f.stem for f in fich]
            V["glb_paredes"] = any(f.stem == v for f in fich)     # apartamento_real.py: whole walls; room scenes: inner faces
            for f in fich:
                b64 = base64.b64encode(gzip.compress(f.read_bytes(), 6, mtime=0)).decode("ascii")
                blocos.append(f'<script id="glb_{f.stem}" type="text/plain">{b64}</script>')
                print(f"interior {f.stem}: {f.stat().st_size / 2**20:.1f} MiB")
                lm, luz = f.with_name(f.stem + "_lm.jpg"), f.with_name(f.stem + "_luz.json")
                if lm.exists() and luz.exists() and lm.stat().st_mtime >= f.stat().st_mtime - 600:
                    L = json.loads(luz.read_text(encoding="utf-8"))   # exportar_web.py --luz: the baked Cycles light
                    V.setdefault("luz", {})[f.stem] = {"K": L["K"], "exp": L.get("exposicao", 0.0), "look": L.get("look", "None")}
                    blocos.append(f'<script id="lm_{f.stem}" type="text/plain">{base64.b64encode(lm.read_bytes()).decode("ascii")}</script>')
                    print(f"  luz cozida {f.stem}: {lm.stat().st_size / 2**20:.1f} MiB, K {L['K']}")
            # the 3D drawn as its photos: the photos' exposure / white balance (fotos_360.py AJUSTES) must be the light
            # file's (exportar_web.py --exposicao --temperatura), and a room with its own exposure keeps it (EXPO_DIV)
            if str(AQUI) not in sys.path:
                sys.path.insert(0, str(AQUI))
            import fotos_360 as f360
            aj = f360.AJUSTES.get(v, [])
            for stem, L in V.get("luz", {}).items():
                Lj = json.loads((web / f"{stem}_luz.json").read_text(encoding="utf-8"))
                if Lj.get("wb"):
                    L["wb"] = Lj["wb"]
                fb = web / f"{stem}_brilho.json"       # brilho_web.py: the real gloss, drawn live over the baked light
                if fb.exists():
                    L["brilho"] = json.loads(fb.read_text(encoding="utf-8"))
                else:
                    print(f"AVISO {stem}: sem {fb.name} (brilho_web.py): lacados, madeiras e cerâmicas sem reflexo")
                for opc, chave in (("--exposicao", "exposicao"), ("--temperatura", "temperatura")):
                    if opc in aj and abs(float(aj[aj.index(opc) + 1]) - float(Lj.get(chave, -99))) > 1e-3:
                        print(f"AVISO {stem}: a luz cozida tem {chave} {Lj.get(chave)} e as fotos 360° {aj[aj.index(opc) + 1]}"
                              f" (exportar_web.py {opc}): o 3D não fica como as fotos")
            for d in V["divisoes"]:
                if (v, d["id"]) in f360.EXPO_DIV:
                    d["exp"] = f360.EXPO_DIV[(v, d["id"])]
                if (v, d["id"]) in AJUSTE_3D:
                    d["exp3d"] = AJUSTE_3D[(v, d["id"])]
            for d in V["divisoes"]:                  # the real 360° photo of the room (render_360.py), when made
                f = proj / "modelos" / "navegacao" / "360" / f"{v}_{d['id']}.jpg"
                if LEVE and f.with_name(f"{f.stem}_2048.jpg").exists():
                    f = f.with_name(f"{f.stem}_2048.jpg")
                elif WEBP and f.with_suffix(".webp").exists():   # --webp (para_webp.py): about 40 % fewer bytes; by
                    f = f.with_suffix(".webp")                     # default the JPEG q92 (user 2026-12-10: size is no limit)
                if f.exists():
                    d["pano"] = "image/webp" if f.suffix == ".webp" else "image/jpeg"
                    d["vistas"] = VISTAS.get(v, {}).get(d["id"], {})   # fotos_360.py --vistas: markers over the photo
                    blocos.append(f'<script id="pano_{v}_{d["id"]}" type="text/plain">'
                                  f'{base64.b64encode(f.read_bytes()).decode("ascii")}</script>')
                    print(f"360° {v}_{d['id']}: {f.stat().st_size / 2**20:.1f} MiB")
            faltam = [d["id"] for d in V["divisoes"] if not d.get("pano")]
            if faltam and (V.get("maquete") or len(faltam) < len(V["divisoes"])):
                # never silent: a room without its final photo opens the simplified live 3D (2026-12-10 lesson)
                print(f"AVISO {v}: sem fotografia 360° final em {', '.join(faltam)} (fotos_360.py)")
    if True:                                     # always (interiors and the realistic exterior): Draco decoder (three's examples/jsm/libs/draco/gltf, Apache-2.0)
        dr = gp.THREE / "examples" / "jsm" / "libs" / "draco" / "gltf"
        for nome, fich in (("draco_js", "draco_wasm_wrapper.js"), ("draco_wasm", "draco_decoder.wasm")):
            b64 = base64.b64encode(gzip.compress((dr / fich).read_bytes(), 9, mtime=0)).decode("ascii")
            blocos.append(f'<script id="{nome}" type="text/plain">{b64}</script>')
    dados = {"apartamentos": apts, "contorno": pr["contorno"], "olho": OLHO,
             "geral": {"pos": [-62, 72, 58], "alvo": [10, 6, -14], "fov": 40},
             "data": f"{datetime.date.today():%d/%m/%Y}"}
    ext = next(f for f in (proj / "modelos" / "esboco" / "exterior_real.glb", proj / "modelos" / "esboco" / "esboco.glb")
               if f.exists() and (f.name == "esboco.glb" or not ESBOCO))
    print(f"exterior: {ext.name} {ext.stat().st_size / 2**20:.1f} MiB")
    glb = base64.b64encode(gzip.compress(ext.read_bytes(), 9, mtime=0)).decode("ascii")
    tpl = (AQUI / "modelo_navegacao.html").read_text(encoding="utf-8")
    html = (tpl.replace("__DADOS__", json.dumps(dados, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))
               .replace("__MODULOS__", json.dumps(modulos(), separators=(",", ":")))
               .replace("__GLB__", glb)
               .replace("<!--__INTERIORES__-->", "\n".join(blocos)))
    saida = Path(saida) if saida else proj / "modelos" / "navegacao" / "Navegacao_teste.html"
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(html, encoding="utf-8")
    for a in apts:
        for v, V in a["variantes"].items():
            print(f"{v}: {len(V['paredes'])} troços de parede, {len(V['pecas'])} peças, "
                  + ", ".join(f"{d['nome']} {d['area']} m²" for d in V["divisoes"]))
    print(f"{saida}  {saida.stat().st_size / 2**20:.2f} MiB")


if __name__ == "__main__":
    LEVE, ESBOCO, WEBP = "--leve" in sys.argv, "--esboco" in sys.argv, "--webp" in sys.argv
    argv = [a for a in sys.argv[1:] if a not in ("--leve", "--esboco", "--webp")]
    if len(argv) not in (1, 2):
        sys.exit(__doc__)
    main(*argv)

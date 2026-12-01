"""The site sketch's page: ONE self-contained HTML file (opens offline, also on a phone) with the sketch in 3D (orbit,
the same viewpoints as the reference captures, the three apartments highlighted, trees and neighbours on/off) and the
comparisons reference | sketch with a slider, plus what was corrected and the open questions.

    python ferramentas/apartamentos/pagina_esboco.py <projeto> [<saida.html>]
      <projeto>  the project folder: dados/sitio.json, modelos/esboco/ (sitio_blender.py), referencias/ (the captures)
      saida      default <projeto>/modelos/esboco/Esboco_sitio.html

three.js (MIT) travels inside, gzipped (gerar_pagina.py's bundler); the GLB gzipped; the images as JPEG data URIs.
The page holds Google imagery and the client's building: for internal review only — never in Git, never published.
"""
import base64
import datetime
import gzip
import json
import math
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "pagina"))
import gerar_pagina as gp  # noqa: E402  (its three.js bundler)

gp.ENTRADAS = ["build/three.module.js", "examples/jsm/controls/OrbitControls.js", "examples/jsm/loaders/GLTFLoader.js"]
TITULOS = {"mapa": "De cima — mapa de ruas (Google Maps)", "satelite": "De cima — satélite (Google Maps)", "ge_sul": "De sul — Google Earth 3D",
           "ge_nascente": "De nascente — Google Earth 3D", "sv_poente": "Fachada poente — Street View",
           "sv_nascente": "Fachada nascente — Street View"}


def tres(p):
    """(E, N, U) -> three.js (x, y, z) = (E, U, -N)."""
    return [round(p[0], 2), round(p[2], 2), round(-p[1], 2)]


def vista_ge(c):
    h, t = math.radians(c["rumo"]), math.radians(c["inclinacao"])
    d = (math.sin(t) * math.sin(h), math.sin(t) * math.cos(h), -math.cos(t))
    pos = [c["alvo"][i] - c["distancia"] * d[i] for i in range(3)]
    return {"pos": tres(pos), "alvo": tres(c["alvo"]), "fov": c["vfov"]}


def main(proj, saida=None):
    proj = Path(proj)
    pasta = proj / "modelos" / "esboco"
    D = json.loads((proj / "dados" / "sitio.json").read_text(encoding="utf-8"))
    cam = D["camaras"]
    vistas = {
        "Geral": {"pos": tres((-62, -58, 72)), "alvo": tres((10, 14, 6)), "fov": 40},
        "Sul": vista_ge(cam["ge_sul"]), "Nascente": vista_ge(cam["ge_nascente"]),
        "Poente": {"pos": tres((-48, 6, 14)), "alvo": tres((4, 17, 10)), "fov": 45},
        "Cima": {"pos": tres((11.2, 16.8, 260)), "alvo": tres((11.2, 17.8, 0)), "fov": 40},
    }
    for A in D["apartamentos"]:
        u = 0.4 + A["piso"] * 2.9 + 1.5
        cn = sum(A["N"]) / 2
        if A["E"][0] <= 0.01:      # west facade
            v = {"pos": tres((-26, cn - 6, u + 6)), "alvo": tres((0, cn, u)), "fov": 45}
        else:                      # east facade, seen along the parking strip (the garden trees hide it otherwise)
            v = {"pos": tres((32, cn - 16, u + 9)), "alvo": tres((18.3, cn, u)), "fov": 50}
        vistas[A["nome"]] = dict(v, semArvores=True)
    comp = []
    for nome, c in cam.items():
        ref, ren = proj / "referencias" / c["ref"], pasta / f"render_{nome}.jpg"
        if ref.exists() and ren.exists():
            comp.append({"titulo": TITULOS.get(nome, nome), "ref": gp_uri(ref), "esb": gp_uri(ren)})
    dados = {
        "vistas": vistas,
        "apartamentos": [{"nome": A["nome"], "piso": A["piso"], "cor": A["cor"], "id": A["id"]} for A in D["apartamentos"]],
        "comparacoes": comp, "pendentes": D.get("_pendentes", []), "resumo": D.get("_resumo", []),
        "data": f"{datetime.date.today():%d/%m/%Y}",
    }
    glb = base64.b64encode(gzip.compress((pasta / "esboco.glb").read_bytes(), 9, mtime=0)).decode("ascii")
    tpl = (AQUI / "modelo_esboco.html").read_text(encoding="utf-8")
    html = (tpl.replace("__DADOS__", json.dumps(dados, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))
               .replace("__MODULOS__", json.dumps(gp._modulos(), separators=(",", ":")))
               .replace("__GLB__", glb))
    saida = Path(saida) if saida else pasta / "Esboco_sitio.html"
    saida.write_text(html, encoding="utf-8")
    print(f"{saida}  {saida.stat().st_size / 2**20:.2f} MiB, {len(comp)} comparações")


def gp_uri(p):
    return "data:image/jpeg;base64," + base64.b64encode(Path(p).read_bytes()).decode("ascii")


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    main(*sys.argv[1:])

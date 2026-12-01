"""Read a "volumetria" page (a building and its surroundings in simple volumes, with apartment pages embedded as base64)
and write its data as metric JSON, plus each embedded apartment page decoded next to it.

    python -I ferramentas/apartamentos/extrair_volumetria.py <volumetria.html> <pasta_saida>

Output (<pasta_saida>):
  volumetria.json   site: building outline, floors, floor height, neighbours, roads, parking, green, trees, entrance
                    (metres; x = north, z = east, origin = the building's SW corner, as in the page); apartments:
                    id, name, level, footprint in the building, and their own data (rooms, walls with openings,
                    ideas, views) read from each embedded page
  <id>.html         each embedded apartment page, decoded
Standard library only. The pages carry client data: keep the output out of Git (the project's dados/ is ignored).
"""
import base64
import json
import re
import sys
from pathlib import Path


def _num_list(txt):
    return json.loads(re.sub(r"(?<=[\[,])\s*\.", "0.", txt.replace("'", '"')))


def _apt_json(html):
    m = re.search(r"const M=(\{.*?\});\n", html, re.S)
    return json.loads(m.group(1)) if m else None


def main(src, out):
    t = Path(src).read_text(encoding="utf-8")
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    S, OX, OY = (float(v) for v in re.search(r"const S=([\d.]+),OX=([\d.]+),OY=([\d.]+)", t).groups())
    LV, BASE = (float(v) for v in re.search(r"const LV=([\d.]+),BASE=([\d.]+)", t).groups())
    px = lambda x, y: [round((x - OX) / S, 3), round((y - OY) / S, 3)]
    main_p = _num_list(re.search(r"const MAIN=\{p:(\[\[.*?\]\])\.map", t).group(1))
    floors = int(re.search(r"const MAIN=\{p:.*?floors:(\d+)\}", t).group(1))
    roof_txt = re.search(r"const ROOF=(\[\[.*?\]\])\.map", t).group(1)   # entries like 1217-380: evaluate a-b
    roof = _num_list(re.sub(r"(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)", lambda q: repr(float(q.group(1)) - float(q.group(2))), roof_txt))
    nb = re.search(r"const NB=\[(.*?)\];\n", t, re.S).group(1)
    vizinhos = []
    for m in re.finditer(r"\[(\d+),(\d+),(\d+),(\d+),(\d+)(?:,'(\w+)')?\]", nb):
        x0, y0, x1, y1, pisos = (int(v) for v in m.groups()[:5])
        vizinhos.append({"min": px(x0, y0), "max": px(x1, y1), "pisos": pisos, "cobertura": m.group(6) or "plana"})
    ruas = [{"largura": float(m.group(1)), "eixo": [px(*p) for p in _num_list(m.group(2))]}
            for m in re.finditer(r"\{w:([\d.]+),p:(\[\[.*?\]\])\}", re.search(r"const ROADS=\[(.*?)\];\n", t, re.S).group(1))]
    park = [{"contorno": [px(*p) for p in _num_list(m.group(1))], "linhas": m.group(2)}
            for m in re.finditer(r"\{p:(\[\[.*?\]\]),dir:'(\w)'\}", re.search(r"const PARK=\[(.*?)\];\n", t, re.S).group(1))]
    verde = [[px(*p) for p in poly] for poly in _num_list(re.search(r"const GREEN=(\[.*?\]);\n", t, re.S).group(1))]
    arvores = [{"centro": px(x, y), "raio": r} for x, y, r in _num_list(re.search(r"const TREES=(\[.*?\]);\n", t, re.S).group(1))]
    ex, ey = (float(v) for v in re.search(r"const ENTR=PX\(([\d.]+),([\d.]+)\)", t).groups())
    data = {
        "fonte": Path(src).name,
        "eixos": "x = norte, z = nascente; origem no canto SW do prédio; metros",
        "escala_px_m": S, "pe_direito_piso": LV, "base": BASE,
        "predio": {"contorno": [px(*p) for p in main_p], "pisos": floors, "cobertura_tecnica": [px(*p) for p in roof]},
        "entrada": px(ex, ey), "vizinhos": vizinhos, "ruas": ruas, "estacionamento": park, "verde": verde,
        "arvores": arvores, "apartamentos": [],
    }
    K = float(re.search(r"const K=([\d.]+)", t).group(1))
    zE = px(0, float(re.search(r"\[,zE\]=PX\(0,([\d.]+)\)", t).group(1)))[1]

    def valor(expr):     # x0/x1/z0/z1 are small JS expressions (numbers, K, zE, PX(a,b)[i]); evaluated safely
        e = re.sub(r"PX\(([\d.]+),([\d.]+)\)\[(\d)\]", lambda q: repr(px(float(q.group(1)), float(q.group(2)))[int(q.group(3))]), expr)
        e = e.replace("zE", repr(zE)).replace("K", repr(K))
        if not re.fullmatch(r"[\d.+\-*/() e]+", e):
            raise ValueError(f"expressão inesperada: {expr}")
        return round(eval(e, {"__builtins__": {}}), 3)   # noqa: S307 (digits and operators only, checked above)

    E = r"(PX\([^)]*\)\[\d\](?:[+\-*/][\d.]+)?|[^,]+)"
    for m in re.finditer(r"\{id:'(\w+)',name:'([^']*)',tag:'([^']*)'.*?lvl:(\d+),x0:" + E + ",x1:" + E + ",z0:" + E + ",z1:" + E + r",b64:'([A-Za-z0-9+/=]+)'", t):
        aid, nome, tag, lvl = m.group(1), m.group(2), m.group(3), int(m.group(4))
        html = base64.b64decode(m.group(9)).decode("utf-8")
        (out / f"{aid}.html").write_text(html, encoding="utf-8")
        x0, x1, z0, z1 = (valor(m.group(k)) for k in range(5, 9))
        data["apartamentos"].append({"id": aid, "nome": nome, "etiqueta": tag, "piso": lvl,
                                     "no_predio": {"x": [x0, x1], "z": [z0, z1], "y0": round(BASE + lvl * LV, 3)},
                                     "dados": _apt_json(html)})
    (out / "volumetria.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("predio", len(data["predio"]["contorno"]), "vertices,", floors, "pisos; vizinhos", len(vizinhos), "; ruas", len(ruas),
          "; arvores", len(arvores), "; apartamentos", [a["id"] for a in data["apartamentos"]])


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])

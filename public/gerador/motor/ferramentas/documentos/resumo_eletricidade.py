"""A house's electrical points per room as text (or JSON): the data of the Mapa de Eletricidade without the PDF, for
the agent `eletricista` to check against `conhecimento/eletricidade.md`.

    python -m ferramentas.documentos.resumo_eletricidade <house>/config.json [--json] [--sem-reconstruir]

Run from the `BOB` folder. It rebuilds the house's model first: the model files live in a work folder
named after the obra, so another house of the same name may have overwritten them; --sem-reconstruir only when the
house was just generated."""
import argparse
import contextlib
import io
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from ferramentas.documentos import gerar as G  # noqa: E402


def vaos(casa, salas):
    """Per room id, its openings from the model's wall modules: [{"largura", "altura", "peitoril", "exterior",
    "ao_chao"}] (metres above the finished floor; "ao_chao" = down to the floor: a door or a sliding window)."""
    fin = casa.S.get("pavimentos", {}).get("piso0", {}).get("acabado_z", 0.0)
    out = {s_["id"]: [] for s_ in salas}
    for m in casa.modulos:
        for ab in m.aberturas:
            u0, u1, v0, v1 = ab[:4]
            z0, z1 = max(0.0, m.o[2] + v0 - fin), m.o[2] + v1 - fin
            v = {"largura": round(u1 - u0, 2), "altura": round(z1 - z0, 2), "peitoril": round(z0, 2),
                 "exterior": m.exterior, "ao_chao": z0 < 0.05}
            for d in (-(m.t / 2 + 0.15), m.t / 2 + 0.15):
                x, y, _z = m.mundo((u0 + u1) / 2, 0.0, d)
                s_ = next((s_ for s_ in salas if G._em(x, y, s_["rects"])), None)
                if s_ is not None:
                    out[s_["id"]].append(v)
    return out


def resumo(casa):
    """{"salas": [{"nome", "teto_m2", "perimetro_m", "portas", "portas_ext", "janelas", "estores", "vaos", "pontos"}],
    "exterior", "gerais", "notas", "total"} by the JSON `mapa_eletricidade` (gerar.pontos_eletricos)."""
    salas, ext, gerais = G.pontos_eletricos(casa)
    vs = vaos(casa, salas)
    out = {"salas": [], "exterior": ext, "gerais": gerais,
           "notas": list((casa.S.get("mapa_eletricidade") or {}).get("notas", [])), "total": {}}
    for s_ in salas:
        a = s_["aberturas"]
        out["salas"].append({"nome": s_["nome"], "teto_m2": round(s_["teto"], 2), "perimetro_m": round(s_["perim"], 2),
                             "portas": a["portas"], "portas_ext": a["portas_ext"], "janelas": a["janelas"],
                             "estores": a["estores"], "vaos": vs[s_["id"]], "pontos": s_["eletrico"]})
    for it in [s_["pontos"] for s_ in out["salas"]] + [ext, gerais]:
        for k, v in it.items():
            out["total"][k] = out["total"].get(k, 0) + v
    return out


def texto(r):
    ls = []
    for s_ in r["salas"]:
        ls.append(f"{s_['nome']}  ({s_['teto_m2']:.2f} m², perímetro {s_['perimetro_m']:.2f} m; portas {s_['portas']}"
                  f" (exteriores {s_['portas_ext']}), janelas {s_['janelas']}, estores {s_['estores']})")
        ls += [f"  vão {'exterior' if v['exterior'] else 'interior'} {v['largura']:.2f} × {v['altura']:.2f}"
               + (" até ao chão" if v["ao_chao"] else f", peitoril {v['peitoril']:.2f}") for v in s_["vaos"]]
        ls += [f"  {n} × {k}" for k, n in s_["pontos"].items()]
    ls.append("EXTERIOR")
    ls += [f"  {n} × {k}" for k, n in r["exterior"].items()] or ["  -"]
    ls.append("GERAIS")
    ls += [f"  {n} × {k}" for k, n in r["gerais"].items()] or ["  -"]
    ls.append("TOTAL")
    ls += [f"  {n} × {k}" for k, n in sorted(r["total"].items())]
    ls.append("NOTAS")
    ls += [f"  {n}" for n in r["notas"]]
    return "\n".join(ls)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("config")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--sem-reconstruir", action="store_true", help="use the model files as they are")
    a = ap.parse_args()
    with contextlib.redirect_stdout(io.StringIO()):
        casa = G.Casa(a.config, reconstruir=not a.sem_reconstruir)
    r = resumo(casa)
    print(json.dumps(r, ensure_ascii=False, indent=1) if a.json else texto(r))


if __name__ == "__main__":
    main()

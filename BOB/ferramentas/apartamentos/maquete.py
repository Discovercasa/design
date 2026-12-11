"""The cut-open model of each apartment rendered from N angles (maquete_blender.py), for the navigation page.

    python ferramentas/apartamentos/maquete.py <projeto> [--so t1,t2,t3_proposta] [--frames 24] [--res 1920x1080]
           [--amostras 128] [--previa] [--quadros 0,6] [--posto D:\\BOB-posto\\senhora\\BOB] [--mostrar] [--montar]

--montar: for the variants made of room scenes (T1, T2), join them into ONE whole-apartment scene,
modelos/real/<var>/cena.blend (built-ins kept, the plan's walls, ceilings kept), like T3's: from then on the maquette and
the web 3D (exportar_web.py) both read that file, so they show the same apartment (user 2026-12-11: T1/T2 lost kitchens,
doors, window frames and corners when the rooms were joined inside the maquette run).

Writes modelos/navegacao/maquete/<var>_fNN.png and <var>_maquete.json (or maquete_previa/ with --previa: 640 x 360,
32 samples, quick checks of the framing and the light). The scenes are the 360° photos' (fotos_360.CENAS). --posto: the
commands for the render station (paths moved to its copy of BOB; config JSONs written next to this project's, to copy).
"""
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
BOB = AQUI.parent.parent
sys.path.insert(0, str(AQUI))
import fotos_360 as f3  # noqa: E402
import pagina_navegacao as pn  # noqa: E402

# per variant: the look of the open model (the ceilings are off, so the sky lights the rooms from above: a lower
# exposure than the 360° photos); T3: 6000 K, as the sky lights it here (its 360° photos: 5000 K, the lamps)
AJUSTE = {"t3_proposta": {"temperatura": 6000, "exposicao": 0.6, "textura": 2048, "excluir_col": ["exterior"]},
          "t2": {"exposicao": -1.0}, "t1": {"exposicao": -1.0}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("projeto")
    ap.add_argument("--so", default="t1,t2,t3_proposta")
    ap.add_argument("--frames", type=int, default=24)
    ap.add_argument("--res", default="1920x1080")
    ap.add_argument("--amostras", type=int, default=128)
    ap.add_argument("--previa", action="store_true")
    ap.add_argument("--quadros", default=None)
    ap.add_argument("--posto", default=None)
    ap.add_argument("--exposicao", type=float, default=None)
    ap.add_argument("--mostrar", action="store_true")
    ap.add_argument("--montar", action="store_true")
    ap.add_argument("--montada", action="store_true", help="use modelos/real/<var>/cena.blend even if it is only at the station")
    a = ap.parse_args()
    proj = Path(a.projeto).resolve()
    P = json.loads((proj / "dados" / "plantas.json").read_text(encoding="utf-8"))["apartamentos"]
    MOB = json.loads((proj / "dados" / "mobiliario.json").read_text(encoding="utf-8"))
    S = json.loads((proj / "dados" / "sitio.json").read_text(encoding="utf-8"))
    pasta = proj / "modelos" / "navegacao" / ("maquete_previa" if a.previa else "maquete")
    pasta.mkdir(parents=True, exist_ok=True)
    trocar = (lambda s: s.replace(str(BOB), a.posto)) if a.posto else (lambda s: s)
    cmds = []
    for var in a.so.split(","):
        apid = var.split("_")[0]
        V = pn.variante(P[apid], var, MOB)
        A = next(x for x in S["apartamentos"] if x["id"] == apid)
        salas = f3.CENAS[var]
        blends = []
        for d in V["divisoes"]:
            b, o = salas[d["id"]]
            b = str(BOB / b.format(proj=proj.relative_to(BOB).as_posix()))
            if (b, o) not in blends:
                blends.append((b, o))
        inteira = all(o is None for _, o in blends)
        montada = proj / "modelos" / "real" / var / "cena.blend"
        if not inteira and not a.montar and (montada.exists() or a.montada):
            blends, inteira = [(str(montada), None)], True     # the joined apartment (--montar)
        rx, ry = (640, 360) if a.previa else map(int, a.res.lower().split("x"))
        cfg = {"var": var, "H": P[apid].get("pe_direito", 2.5), "lado": -1 if A["E"][0] <= 0.01 else 1,
               "divisoes": [{k: d[k] for k in ("id", "nome", "p360", "contorno")} for d in V["divisoes"]],
               "paredes": V["paredes"], "varanda": V["varanda"], "frames": a.frames, "res": [rx, ry],
               "amostras": 32 if a.previa else a.amostras, "previa": a.previa, "olho": f3.pn.OLHO,
               "saida": trocar(str(pasta)),
               "so": [int(q) for q in a.quadros.split(",")] if a.quadros else None,
               "cenas": None if inteira else [{"blend": trocar(b), "origem": list(o)} for b, o in blends]}
        cfg.update(AJUSTE.get(var, {}))
        if a.montar:
            if inteira:
                continue
            cfg["montar"] = trocar(str(montada))
        if a.previa and "textura" in cfg:
            cfg["textura"] = 1024                 # the office card (4 GB)
        if a.exposicao is not None:
            cfg["exposicao"] = a.exposicao
        fc = pasta / f"{var}_{'montar' if a.montar else 'config'}.json"
        fc.write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
        exe = r"D:\Blender\blender.exe" if a.posto else f3.blender()
        cmd = [exe, "-b"] + ([trocar(blends[0][0])] if inteira else []) + [
            "--factory-startup", "-P", trocar(str(AQUI / "maquete_blender.py")), "--", trocar(str(fc))]
        if a.posto and inteira:
            cmd[4:4] = ["-P", a.posto + r"\_trabalho\posto_envio\remap.py"]
        cmds.append(cmd)
    if a.posto or a.mostrar:
        out = pasta / ("comandos_montar.json" if a.montar else "comandos_maquete.json")
        out.write_text(json.dumps(cmds, ensure_ascii=False, indent=0), encoding="utf-8")
        print(len(cmds), "comandos ->", out)
        for c in cmds:
            print(" ".join(c))
        return
    for c in cmds:
        t0 = time.time()
        r = subprocess.run(c, capture_output=True, text=True, encoding="utf-8", errors="replace")
        print("\n".join(ln for ln in r.stdout.splitlines() if ln.startswith("MAQUETE") or "Error" in ln
                        or "Traceback" in ln or ln.startswith("  File")) or r.stdout[-2500:], flush=True)
        if r.returncode:
            print(r.stderr[-2500:], flush=True)
        print(f"{c[-1]}: {time.time() - t0:.0f} s, código {r.returncode}", flush=True)


if __name__ == "__main__":
    main()

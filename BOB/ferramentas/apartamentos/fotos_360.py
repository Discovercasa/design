"""The real 360° photos of every room (stage 5), from the same Cycles scenes as the review renders and the web 3D.

    python ferramentas/apartamentos/fotos_360.py <projeto> [--so t2_sala,t3_proposta_q1,...] [--previa]
           [--res 4096x2048] [--amostras 128] [--mostrar]

For each room of each variant the camera stands where the page puts its 360° point (pagina_navegacao.ponto_360: as far
as it can from the walls and the furniture, at 1,60) and the photo's centre looks along the page's `rumo` (the longest
view). The room is rendered in the scene that holds it (CENAS below: the library's room scenes for T2/T1, the whole
apartment for T3), one Blender run per scene. --previa: 1536 x 768, 24 samples, into modelos/navegacao/360_previa/
(check the camera and the light first: user 2026-11-21, «mostra-me um preview ... dos renders 360 para aprovar»);
otherwise into modelos/navegacao/360/, which pagina_navegacao.py embeds. --mostrar: only print the commands.
--vistas: no photos; in each scene, which other rooms each photo sees and where their markers go (vistas_360.py), into
modelos/navegacao/360/vistas.json (the page puts a circle and the room's name there, over the photo — 2026-12-10).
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
import pagina_navegacao as pn  # noqa: E402

# variant -> room -> (scene .blend relative to BOB, origin of the scene in the plan (cx, cz) or None = X = x, Y = -z)
BIB, BIB1 = "_trabalho/biblioteca", "_trabalho/biblioteca_t1"
T3 = "{proj}/modelos/real/t3_proposta/cena.blend"
CENAS = {
    "t2": {"sala": (f"{BIB}/mq_sala.blend", (8.0, 3.3)), "hall": (f"{BIB}/mq_hall.blend", (4.0, 1.1)),
           "wc": (f"{BIB}/mq_wc.blend", (1.0, 1.1)), "q1": (f"{BIB}/mq_q1.blend", (1.75, 4.4)),
           "q2": (f"{BIB}/mq_q2.blend", (4.75, 4.4)), "varanda": (f"{BIB}/mq_varanda.blend", (1.85, 7.4))},
    "t1": {"sala": (f"{BIB1}/t1_sala.blend", (2.3, 3.3)), "coz": (f"{BIB1}/t1_sala.blend", (2.3, 3.3)),
           "hall": (f"{BIB1}/t1_sala.blend", (2.3, 3.3)), "q1": (f"{BIB1}/t1_q1.blend", (6.1, 2.0)),
           "wc": (f"{BIB1}/t1_wc.blend", (6.1, 5.3))},
    "t3_proposta": {d: (T3, None) for d in ("sala", "coz", "hall", "corr", "q1", "q2", "q3", "wc1", "wc2")},
}
# variant -> extra render_360.py options, set after the previews. T3: its 2700 K lamps at exposure 3,2 read peach all
# over (walls included); tests 6500/4300/5500 K × 3,2/2,8 (2026-12-09): 5000 K at 2,8 keeps the warm style, the walls
# read warm white and the room gains depth (13-pagina-3d-realista.md §3, white balance)
AJUSTES = {"t3_proposta": ["--temperatura", "5000", "--exposicao", "2.8"]}
# rooms with their own exposure: the T3 bathrooms have no window, lit by downlights and mirrors (apartamento_real.py
# CAMARAS wc1/wc2: −0,25, the approved review stills); at the daylight rooms' 2,8 they came out washed white
EXPO_DIV = {("t3_proposta", "wc1"): -0.25, ("t3_proposta", "wc2"): -0.25}
TEXTURA = {"cena.blend": "2048"}
# rooms that look out into the open: the site goes around their scene (render_360.py --sitio), the realistic exterior
# when it exists, else the sketch; the scene's bare ground plane is left out. The T2 balcony: the site gives way over
# the bedroom door (its window pane, the building volume) and over the scene's own balcony (slab, floor and solid
# parapet, cenas_mq.cena_mq_varanda), keeping the balcony above as the ceiling — boxes in the scene frame (render_360.py)
SITIO = {("t2", "varanda"): {"esconder": ["chao_rua"], "recorte": ["-0.85,0.75,0.3,3.0,0.02,2.2",
                                                                  "-1.25,1.25,-0.8,0.56,-0.4,1.2"], "descer": 0.012}}
SITIO_GLB = ("modelos/esboco/exterior_real.glb", "modelos/esboco/esboco.glb")


def lugar(proj, var):
    """E0, N0, U0, K: where the page puts the apartment's plan in the site (as pagina_navegacao.main)."""
    S = json.loads((proj / "dados" / "sitio.json").read_text(encoding="utf-8"))
    P = json.loads((proj / "dados" / "plantas.json").read_text(encoding="utf-8"))["apartamentos"]
    A = next(a for a in S["apartamentos"] if a["id"] == var.split("_")[0])
    ap = P[A["id"]]
    K = ap.get("K", 1.0)
    x0, z0 = ap["laje"][0], ap["laje"][1]
    U0 = S["predio"]["piso_rc"] + A["piso"] * S["predio"]["pe_direito"]
    return A["E"][0] - K * z0, A["N"][0] - K * x0, U0, K   # apartamento_real.py's whole T3 fills the 4 GB card: cap its textures


def dentro(P, x, z):
    ins = False
    for i in range(len(P)):
        (a, b), (c, e) = P[i], P[(i + 1) % len(P)]
        if (b > z) != (e > z) and x < a + (z - b) * (c - a) / (e - b):
            ins = not ins
    return ins


def amostras(contorno, passo=0.25):
    """Points over a room's floor (plan x, z), inside its outline."""
    xs, zs = [p[0] for p in contorno], [p[1] for p in contorno]
    r, z = [], min(zs) + passo / 2
    while z < max(zs):
        x = min(xs) + passo / 2
        while x < max(xs):
            if dentro(contorno, x, z):
                r.append((x, z))
            x += passo
        z += passo
    return r


def vistas(proj, por_cena, origens, Vs):
    """fotos_360.py --vistas: vistas_360.py in each scene; plan coordinates into modelos/navegacao/360/vistas.json."""
    pasta = proj / "modelos" / "navegacao" / "360"
    pasta.mkdir(parents=True, exist_ok=True)
    fj = pasta / "vistas.json"
    tudo = json.loads(fj.read_text(encoding="utf-8")) if fj.exists() else {}
    for (blend, var, com_sitio), pontos in por_cena.items():
        (cx, cz), cfg = origens[(blend, var, com_sitio)]
        V = Vs[var]
        ped = {"olho": 1.6, "esconder": cfg.get("esconder", []), "pontos": []}
        for p in pontos:
            did = p[0][len(var) + 1:]
            ped["pontos"].append({"nome": p[0], "X": float(p[1]), "Y": float(p[2]), "outras": [
                {"id": o["id"], "alvo": [o["p360"][0] - cx, cz - o["p360"][1]],
                 "amostras": [[round(x - cx, 3), round(cz - z, 3)] for x, z in amostras(o["contorno"])]}
                for o in V["divisoes"] if o["id"] != did]})
        fp, fr = pasta / "_vistas_pedido.json", pasta / "_vistas_resposta.json"
        fp.write_text(json.dumps(ped), encoding="utf-8")
        t0 = time.time()
        r = subprocess.run([blender(), "-b", blend, "--factory-startup", "-P", str(AQUI / "vistas_360.py"), "--",
                            str(fp), str(fr)], capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode or not fr.exists():
            print(r.stdout[-2000:], r.stderr[-2000:], flush=True)
            sys.exit(f"{Path(blend).name}: vistas falharam")
        res = json.loads(fr.read_text(encoding="utf-8"))
        for nome, ve in res.items():
            tudo.setdefault(var, {})[nome[len(var) + 1:]] = {k: [round(X + cx, 3), round(cz - Y, 3)]
                                                              for k, (X, Y) in ve.items()}
        print(f"{Path(blend).name}: " + "; ".join(f"{n[len(var) + 1:]} -> {', '.join(v) or '-'}" for n, v in res.items())
              + f"  ({time.time() - t0:.0f} s)", flush=True)
        fp.unlink(); fr.unlink()
    fj.write_text(json.dumps(tudo, ensure_ascii=False, indent=1), encoding="utf-8")
    print(fj)


def blender():
    exe = os.environ.get("BLENDER_EXE")
    if exe:
        return exe
    for v in ("4.5", "4.4"):
        p = Path(rf"C:\Program Files\Blender Foundation\Blender {v}\blender.exe")
        if p.exists():
            return str(p)
    return "blender"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("projeto")
    ap.add_argument("--so", default=None)
    ap.add_argument("--previa", action="store_true")
    ap.add_argument("--res", default="4096x2048")
    ap.add_argument("--amostras", type=int, default=128)
    ap.add_argument("--mostrar", action="store_true")
    ap.add_argument("--vistas", action="store_true", help="no photos: the markers of the rooms each photo sees")
    ap.add_argument("--extra", default="", help="more render_360.py options for every photo, e.g. \"--temperatura 4800\"")
    a = ap.parse_args()
    proj = Path(a.projeto).resolve()
    P = json.loads((proj / "dados" / "plantas.json").read_text(encoding="utf-8"))["apartamentos"]
    MOB = json.loads((proj / "dados" / "mobiliario.json").read_text(encoding="utf-8"))
    so = set(a.so.split(",")) if a.so else None
    saida = proj / "modelos" / "navegacao" / ("360_previa" if a.previa else "360")
    por_cena, origens, Vs = {}, {}, {}
    for var, salas in CENAS.items():
        V = Vs[var] = pn.variante(P[var.split("_")[0]], var, MOB)
        for d in V["divisoes"]:
            nome = f"{var}_{d['id']}"
            if d["id"] not in salas or (so and nome not in so):
                continue
            blend, origem = salas[d["id"]]
            blend = str(BOB / blend.format(proj=proj.relative_to(BOB).as_posix()))
            (x, z), rumo = d["p360"], d["rumo"]
            X, Y = (x - origem[0], origem[1] - z) if origem else (x, -z)
            chave = (blend, var, (var, d["id"]) in SITIO)
            ponto = [nome, f"{X:.3f}", f"{Y:.3f}", f"{-rumo:.4f}"]
            if (var, d["id"]) in EXPO_DIV:
                ponto.append(f"{EXPO_DIV[(var, d['id'])]:g}")
            por_cena.setdefault(chave, []).append(ponto)
            origens[chave] = (origem or (0.0, 0.0), SITIO.get((var, d["id"]), {}))
    if not por_cena:
        sys.exit("nenhuma divisão escolhida")
    if a.vistas:
        return vistas(proj, por_cena, origens, Vs)
    for (blend, var, com_sitio), pontos in por_cena.items():
        cmd = [blender(), "-b", blend, "--factory-startup", "-P", str(AQUI / "render_360.py"), "--",
               "--saida", str(saida), "--res", a.res, "--amostras", str(a.amostras)]
        if a.previa:
            cmd.append("--previa")
        cmd += AJUSTES.get(var, []) + a.extra.split()
        if com_sitio:
            glb = next((proj / g for g in SITIO_GLB if (proj / g).exists()), None)
            (cx, cz), cfg = origens[(blend, var, com_sitio)]
            esconder = cfg.get("esconder", [])
            if glb:
                E0, N0, U0, K = lugar(proj, var)
                cmd += ["--sitio", str(glb), "--sitio-pos", f"{E0:.3f},{N0:.3f},{U0:.3f},{K},{cx},{cz}",
                        "--sitio-descer", str(cfg.get("descer", 0.0))]
                for r in cfg.get("recorte", []):
                    cmd.append(f"--sitio-recorte={r}")      # "=": a value starting with "-" is not an option
                if esconder:
                    i = cmd.index("--esconder") + 1 if "--esconder" in cmd else None
                    if i:
                        cmd[i] += "," + ",".join(esconder)
                    else:
                        cmd += ["--esconder", ",".join(esconder)]
        tex = TEXTURA.get(Path(blend).name)
        if tex:
            cmd += ["--textura", tex]
        for p in pontos:
            cmd += ["--ponto", *p]
        print(Path(blend).name, "  ".join(" ".join(p) for p in pontos), flush=True)
        if a.mostrar:
            continue
        t0 = time.time()
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        linhas = [ln for ln in r.stdout.splitlines() if ln.startswith(("PANO", "SITIO")) or "Error" in ln or "Traceback" in ln]
        print("\n".join(linhas) or r.stdout[-2000:], flush=True)
        if r.returncode:
            print(r.stderr[-2000:], flush=True)
        print(f"{Path(blend).name}: {len(pontos)} fotos, {time.time() - t0:.0f} s, código {r.returncode}", flush=True)


if __name__ == "__main__":
    main()

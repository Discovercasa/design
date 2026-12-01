"""Apartment plans with furniture: automatic checks and dimensioned drawings (stage 2 of an apartment project).

    python ferramentas/apartamentos/plantas.py <projeto>
      reads   <projeto>/dados/plantas.json (rooms, walls with openings, per apartment) and dados/mobiliario.json (pieces
              per variant: t3_atual, t3_proposta, t2, t1 ...; a variant 't3_*' uses apartment 't3', walls with mode
              'cur' for *_atual and 'pro' otherwise)
      writes  <projeto>/modelos/plantas/: <variante>.svg, Plantas.html (every plan with its findings, parts list and the
              grey 3D views 3d_<variante>_a/b.jpg of apartamento_blender.py when present), verificacao.txt; exit code 1
              when a check fails

Checks (the quality gates of the project's estado.md, at plan level): each piece inside its room and off the walls'
thickness; no two pieces intersecting (2 mm; a piece resting on another, rugs, and a chair tucked <= 0,15 m under a
table are allowed); nothing floating (floor / wall face / ceiling / its support); door swings free; the clearance in
front of each piece's used side ("frente", "livre") free; window sills free of tall pieces (curtains excepted); every
door reachable from the entrance through free space >= 0,60 m wide (doors included).
Axes: the plans' local metres, x along the building, z in depth (see plantas.json "_eixos"). Standard library only.
"""
import base64
import html
import json
import math
import sys
from pathlib import Path

TOL = 0.002
MOLES = {"tapete", "cortinado", "almofadas", "quadro", "espelho", "candeeiro_suspenso"}
CADEIRAS = {"cadeira", "banco_alto", "cadeira_escritorio", "banco"}
MESAS = {"mesa_jantar", "mesa_centro", "ilha", "bancada", "secretaria", "mesa_cabeceira"}
CORES = {"sofa": "#c9b9a3", "poltrona": "#c9b9a3", "cama": "#d8cfc2", "roupeiro": "#bfae98", "tapete": "#efe6d6",
         "bancada": "#b9c2c4", "ilha": "#b9c2c4", "armario_alto": "#b9c2c4", "frigorifico": "#b9c2c4",
         "sanita": "#e6eef0", "lavatorio": "#e6eef0", "base_duche": "#dbe7ea", "banheira": "#dbe7ea", "bide": "#e6eef0"}


# ------------------------------------------------------------------ geometry
def ret_parede(w):
    (ax, az), (bx, bz), t = w["a"], w["b"], w["t"]
    if abs(az - bz) < 1e-6:          # along x
        return "x", (min(ax, bx), az - t / 2, max(ax, bx), az + t / 2)
    return "z", (ax - t / 2, min(az, bz), ax + t / 2, max(az, bz))


def passagem(o):
    """An opening one walks through (doors, passages down to the floor); a window or a pass-through above a counter
    (sill > 0) keeps the wall below it."""
    return o["k"] != "win" and (o.get("sill") or 0) <= 0.05


def solidos(w):
    """The wall's solid parts in plan: its rectangle minus the full-height openings (doors, passages)."""
    eixo, (x0, z0, x1, z1) = ret_parede(w)
    cortes = sorted(o["r"] for o in w.get("o", []) if passagem(o))
    out, s = [], (x0 if eixo == "x" else z0)
    fim = x1 if eixo == "x" else z1
    for a, b in cortes + [(fim, fim)]:
        if a - s > 1e-4:
            out.append((s, z0, a, z1) if eixo == "x" else (x0, s, x1, a))
        s = max(s, b)
    return out


def sobrepoe(a, b, tol=TOL):
    return min(a[2], b[2]) - max(a[0], b[0]) > tol and min(a[3], b[3]) - max(a[1], b[1]) > tol


def dentro_pol(px, pz, pol):
    ins = False
    for i in range(len(pol)):
        (x1, z1), (x2, z2) = pol[i], pol[(i + 1) % len(pol)]
        if (z1 > pz) != (z2 > pz) and px < (x2 - x1) * (pz - z1) / (z2 - z1) + x1:
            ins = not ins
    return ins


def na_aresta(px, pz, pol, tol=0.006):
    for i in range(len(pol)):
        (x1, z1), (x2, z2) = pol[i], pol[(i + 1) % len(pol)]
        if min(x1, x2) - tol <= px <= max(x1, x2) + tol and min(z1, z2) - tol <= pz <= max(z1, z2) + tol:
            if abs((x2 - x1) * (pz - z1) - (z2 - z1) * (px - x1)) <= tol * max(abs(x2 - x1), abs(z2 - z1), 1e-9):
                return True
    return False


def ret_dentro(r, pol):
    for px, pz in ((r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3]), ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)):
        if not (dentro_pol(px, pz, pol) or na_aresta(px, pz, pol)):
            return False
    return not any(r[0] + 0.006 < vx < r[2] - 0.006 and r[1] + 0.006 < vz < r[3] - 0.006 for vx, vz in pol)


def num(v, d=2):
    return f"{v:.{d}f}".replace(".", ",")


def area(pol):
    return abs(sum(pol[i][0] * pol[(i + 1) % len(pol)][1] - pol[(i + 1) % len(pol)][0] * pol[i][1] for i in range(len(pol)))) / 2


def zona_frente(p):
    r, f, L = (p["x"][0], p["z"][0], p["x"][1], p["z"][1]), p.get("frente"), p.get("livre", 0) or 0
    if not f or L <= 0:
        return None
    return {"x-": (r[0] - L, r[1], r[0], r[3]), "x+": (r[2], r[1], r[2] + L, r[3]),
            "z-": (r[0], r[1] - L, r[2], r[1]), "z+": (r[0], r[3], r[2], r[3] + L)}[f]


def arco_porta(w, o):
    """(hinge point, radius, swing direction along the wall, swing side normal) of a door leaf, at the wall face."""
    eixo, (x0, z0, x1, z1) = ret_parede(w)
    a, b = o["r"]
    raio = b - a
    lado = o.get("side", 1) or 1
    dobr = a if o.get("hinge", 0) == 0 else b
    sent = 1 if o.get("hinge", 0) == 0 else -1
    if eixo == "x":
        face = z1 if lado > 0 else z0
        return (dobr, face), raio, (sent, 0), (0, lado)
    face = x1 if lado > 0 else x0
    return (face, dobr), raio, (0, sent), (lado, 0)


# ------------------------------------------------------------------ checks
def paredes_da_variante(ap, var):
    modo = "cur" if var.endswith("atual") else "pro"
    return [w for w in ap["paredes"] if w.get("mode") in (None, modo)]


def verificar(ap, var, pecas):
    achados = []
    paredes = paredes_da_variante(ap, var)
    sol = [s for w in paredes for s in solidos(w)]
    salas = {d["id"]: d for d in ap["divisoes"]}
    por_id = {p["id"]: p for p in pecas}
    rr = {p["id"]: (p["x"][0], p["z"][0], p["x"][1], p["z"][1]) for p in pecas}
    H = ap.get("pe_direito", 2.5)
    for p in pecas:
        r, i = rr[p["id"]], p["id"]
        d = salas.get(p["divisao"])
        if not d:
            achados.append((i, f"divisão '{p['divisao']}' não existe"))
        elif not ret_dentro(r, d["contorno"]):
            achados.append((i, f"sai da divisão {d['nome']}"))
        for s in sol:
            if sobrepoe(r, s):
                achados.append((i, "entra na espessura de uma parede"))
                break
        ap_ = p.get("apoio", "chao")
        if ap_ == "chao":
            if not (-TOL <= p["y"][0] <= 0.013 + TOL):
                achados.append((i, f"flutua: assenta a {p['y'][0]:.3f} m (apoio no chão)"))
        elif ap_ == "teto":
            if abs(p["y"][1] - H) > 0.02:
                achados.append((i, f"não toca no teto ({p['y'][1]:.2f} m, pé-direito {H})"))
        elif ap_ == "parede":
            enc = any(abs(r[0] - s[2]) <= 0.02 or abs(r[2] - s[0]) <= 0.02 or abs(r[1] - s[3]) <= 0.02 or abs(r[3] - s[1]) <= 0.02
                      for s in sol if sobrepoe((r[0] - 0.03, r[1] - 0.03, r[2] + 0.03, r[3] + 0.03), s, 0))
            enc = enc or (d and any(na_aresta(px, pz, d["contorno"], 0.02) and na_aresta(qx, qz, d["contorno"], 0.02)
                                    for (px, pz), (qx, qz) in (((r[0], r[1]), (r[0], r[3])), ((r[2], r[1]), (r[2], r[3])),
                                                                ((r[0], r[1]), (r[2], r[1])), ((r[0], r[3]), (r[2], r[3])))))
            if not enc:
                achados.append((i, "suspensa mas não encosta a nenhuma parede"))
        else:
            s = por_id.get(ap_)
            if not s:
                achados.append((i, f"apoio '{ap_}' não existe"))
            else:
                if abs(p["y"][0] - s["y"][1]) > 0.004:
                    achados.append((i, f"não assenta em {ap_} (base {p['y'][0]:.3f}, topo do apoio {s['y'][1]:.3f})"))
                rs = rr[ap_]
                if r[0] < rs[0] - 0.01 or r[2] > rs[2] + 0.01 or r[1] < rs[1] - 0.01 or r[3] > rs[3] + 0.01:
                    achados.append((i, f"sai da base de {ap_}"))
    for k, a in enumerate(pecas):
        for b in pecas[k + 1:]:
            if "tapete" in (a["peca"], b["peca"]) or a.get("apoio") == b["id"] or b.get("apoio") == a["id"]:
                continue
            ra, rb = rr[a["id"]], rr[b["id"]]
            if not sobrepoe(ra, rb) or min(a["y"][1], b["y"][1]) - max(a["y"][0], b["y"][0]) <= TOL:
                continue
            tipos = {a["peca"], b["peca"]}
            if tipos & CADEIRAS and tipos & MESAS:
                prof = min(min(ra[2], rb[2]) - max(ra[0], rb[0]), min(ra[3], rb[3]) - max(ra[1], rb[1]))
                if prof <= 0.15 + TOL:
                    continue
            achados.append((a["id"], f"colide com {b['id']}"))
    for w in paredes:
        for o in w.get("o", []):
            if o["k"] not in ("door", "entry", "glass"):
                continue
            (hx, hz), R, (sx, sz), (nx, nz) = arco_porta(w, o)
            n = 14
            for ia in range(n + 1):
                for ir in range(1, n + 1):
                    ang, rad = (math.pi / 2) * ia / n, R * ir / n
                    px = hx + rad * (math.cos(ang) * sx + math.sin(ang) * nx)
                    pz = hz + rad * (math.cos(ang) * sz + math.sin(ang) * nz)
                    for p in pecas:
                        if p["peca"] in MOLES or p["y"][0] > 2.0:
                            continue
                        r = rr[p["id"]]
                        if r[0] + TOL < px < r[2] - TOL and r[1] + TOL < pz < r[3] - TOL:
                            achados.append((p["id"], f"no arco da porta {w['id']} {o['r']}"))
                            break
                    else:
                        continue
                    break
                else:
                    continue
                break
    for p in pecas:
        z = zona_frente(p)
        if not z:
            continue
        for q in pecas:
            if q is p or q["peca"] in MOLES or q.get("apoio") == p["id"] or p.get("apoio") == q["id"]:
                continue
            if {p["peca"], q["peca"]} & CADEIRAS and {p["peca"], q["peca"]} & MESAS:
                continue
            if q["y"][0] < 1.0 and sobrepoe(z, rr[q["id"]], 0.01):
                achados.append((p["id"], f"afastamento de uso ({p['livre']:.2f} m, lado {p['frente']}) ocupado por {q['id']}"))
        for s in sol:
            if sobrepoe(z, s, 0.01):
                achados.append((p["id"], f"afastamento de uso ({p['livre']:.2f} m) bate numa parede"))
                break
    for w in paredes:
        eixo, (x0, z0, x1, z1) = ret_parede(w)
        for o in w.get("o", []):
            if o["k"] != "win":
                continue
            a, b = o["r"]
            zonas = ([(a, z1, b, z1 + 0.35), (a, z0 - 0.35, b, z0)] if eixo == "x" else [(x1, a, x1 + 0.35, b), (x0 - 0.35, a, x0, b)])
            for p in pecas:
                if p["peca"] in ("cortinado", "tapete", "planta", "candeeiro_suspenso"):
                    continue
                if any(sobrepoe(zz, rr[p["id"]], 0.01) for zz in zonas) and p["y"][1] > o.get("sill", 0.9) + 0.02 and p["y"][0] < o.get("head", 2.2):
                    achados.append((p["id"], f"tapa a janela {w['id']} {o['r']} (mais alta que o peitoril {o.get('sill', 0.9)})"))
    achados += circulacao(ap, paredes, pecas, rr)
    vistos, out = set(), []
    for a in achados:
        if a not in vistos:
            vistos.add(a)
            out.append(a)
    return out


def circulacao(ap, paredes, pecas, rr, passo=0.05, meia=0.30):
    """Free space (rooms minus walls minus pieces lower than 1 m that stand on the floor) eroded by 0,30 m: every door
    must connect to the entrance."""
    xs = [v[0] for d in ap["divisoes"] for v in d["contorno"]]
    zs = [v[1] for d in ap["divisoes"] for v in d["contorno"]]
    X0, Z0 = min(xs) - 0.3, min(zs) - 0.3
    nx, nz = int((max(xs) + 0.3 - X0) / passo) + 1, int((max(zs) + 0.3 - Z0) / passo) + 1
    livre = [[False] * nx for _ in range(nz)]
    sol = [s for w in paredes for s in solidos(w)]
    obst = [rr[p["id"]] for p in pecas if p["peca"] not in MOLES and p["y"][0] < 0.5]
    for j in range(nz):
        pz = Z0 + (j + 0.5) * passo
        for i in range(nx):
            px = X0 + (i + 0.5) * passo
            dentro = any(dentro_pol(px, pz, d["contorno"]) for d in ap["divisoes"])
            vao = any(passagem(o) and _no_vao(px, pz, w, o) for w in paredes for o in w.get("o", []))
            if not (dentro or vao):
                continue
            if not vao and any(s[0] < px < s[2] and s[1] < pz < s[3] for s in sol):
                continue
            if any(r[0] < px < r[2] and r[1] < pz < r[3] for r in obst):
                continue
            livre[j][i] = True
    k = int(round(meia / passo))
    ok = [[livre[j][i] and all(0 <= j + dj < nz and 0 <= i + di < nx and livre[j + dj][i + di]
                                 for dj in range(-k, k + 1, max(1, k // 3)) for di in range(-k, k + 1, max(1, k // 3)))
           for i in range(nx)] for j in range(nz)]
    portas = [(w, o) for w in paredes for o in w.get("o", []) if o["k"] in ("door", "entry", "glass", "open", "balc") and passagem(o)]
    ent = [(w, o) for w, o in portas if o["k"] == "entry"]
    if not ent:
        return []

    def celulas(w, o):
        eixo, (x0, z0, x1, z1) = ret_parede(w)
        a, b = o["r"]
        m = (a + b) / 2
        pts = [(m, z0 - 0.4), (m, z1 + 0.4)] if eixo == "x" else [(x0 - 0.4, m), (x1 + 0.4, m)]
        return [(int((pz - Z0) / passo), int((px - X0) / passo)) for px, pz in pts]
    alc = set()
    fila = [c for c in celulas(*ent[0]) if 0 <= c[0] < nz and 0 <= c[1] < nx and ok[c[0]][c[1]]]
    alc.update(fila)
    while fila:
        j, i = fila.pop()
        for dj, di in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (j + dj, i + di)
            if 0 <= q[0] < nz and 0 <= q[1] < nx and q not in alc and ok[q[0]][q[1]]:
                alc.add(q)
                fila.append(q)
    out = []
    for w, o in portas:
        if o["k"] == "entry":
            continue
        cs = [c for c in celulas(w, o) if 0 <= c[0] < nz and 0 <= c[1] < nx]
        salas = [d for d in ap["divisoes"] if not (o["k"] == "balc" and d["id"] == "varanda")]   # a balcony: reach its door
        dentro = [c for c in cs if any(dentro_pol(X0 + (c[1] + 0.5) * passo, Z0 + (c[0] + 0.5) * passo, d["contorno"]) for d in salas)]
        if dentro and not all(c in alc for c in dentro):
            out.append((f"{w['id']} {o['r']}", "não se chega lá da entrada com uma passagem de 0,60 m"))
    return out


def _no_vao(px, pz, w, o):
    eixo, (x0, z0, x1, z1) = ret_parede(w)
    a, b = o["r"]
    return (a < px < b and z0 - 0.01 <= pz <= z1 + 0.01) if eixo == "x" else (a < pz < b and x0 - 0.01 <= px <= x1 + 0.01)


# ------------------------------------------------------------------ drawing
def svg(ap, var, pecas, achados, esc=90):
    paredes = paredes_da_variante(ap, var)
    pts = [v for d in ap["divisoes"] for v in d["contorno"]] + [w["a"] for w in paredes] + [w["b"] for w in paredes]
    pts += [(p["x"][i], p["z"][j]) for p in pecas for i in (0, 1) for j in (0, 1)]
    X0, Z0 = min(p[0] for p in pts) - 1.2, min(p[1] for p in pts) - 1.2
    X1, Z1 = max(p[0] for p in pts) + 0.6, max(p[1] for p in pts) + 0.6
    W, H = (X1 - X0) * esc, (Z1 - Z0) * esc
    X = lambda x: (x - X0) * esc
    Z = lambda z: (z - Z0) * esc
    maus = {a[0] for a in achados}
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" width="{W:.0f}" height="{H:.0f}" '
         'font-family="system-ui, sans-serif">', f'<rect width="{W:.0f}" height="{H:.0f}" fill="#fff"/>']
    for d in ap["divisoes"]:
        o.append('<polygon points="' + " ".join(f"{X(x):.1f},{Z(z):.1f}" for x, z in d["contorno"]) + '" fill="#f6f3ee"/>')
    for p in sorted(pecas, key=lambda p: (p["peca"] != "tapete", p["y"][0])):
        x0, z0, x1, z1 = p["x"][0], p["z"][0], p["x"][1], p["z"][1]
        cor = CORES.get(p["peca"], "#ddd5c8")
        st = "#d0312d" if p["id"] in maus else "#6b6257"
        sw = 2.2 if p["id"] in maus else 0.9
        if p.get("forma") == "redonda":
            o.append(f'<ellipse cx="{X((x0 + x1) / 2):.1f}" cy="{Z((z0 + z1) / 2):.1f}" rx="{(x1 - x0) / 2 * esc:.1f}" ry="{(z1 - z0) / 2 * esc:.1f}" '
                     f'fill="{cor}" fill-opacity="{0.45 if p["peca"] == "tapete" else 0.85}" stroke="{st}" stroke-width="{sw}"/>')
        else:
            o.append(f'<rect x="{X(x0):.1f}" y="{Z(z0):.1f}" width="{(x1 - x0) * esc:.1f}" height="{(z1 - z0) * esc:.1f}" '
                     f'fill="{cor}" fill-opacity="{0.45 if p["peca"] == "tapete" else 0.85}" stroke="{st}" stroke-width="{sw}"'
                     f'{" stroke-dasharray=" + chr(34) + "4 3" + chr(34) if p.get("apoio") in ("teto",) or p["y"][0] > 1.2 else ""}/>')
        if (x1 - x0) * esc > 34 and (z1 - z0) * esc > 12 and p["peca"] not in ("tapete", "almofadas"):
            o.append(f'<text x="{X((x0 + x1) / 2):.1f}" y="{Z((z0 + z1) / 2) + 3:.1f}" font-size="8.5" text-anchor="middle" fill="#3b352e">'
                     f'{html.escape(p["peca"].replace("_", " "))}</text>')
    for w in paredes:
        for s in solidos(w):
            o.append(f'<rect x="{X(s[0]):.1f}" y="{Z(s[1]):.1f}" width="{(s[2] - s[0]) * esc:.1f}" height="{(s[3] - s[1]) * esc:.1f}" fill="#3d3a36"/>')
        eixo, (x0, z0, x1, z1) = ret_parede(w)
        for op in w.get("o", []):
            a, b = op["r"]
            if op["k"] == "win":
                if eixo == "x":
                    o.append(f'<rect x="{X(a):.1f}" y="{Z(z0):.1f}" width="{(b - a) * esc:.1f}" height="{(z1 - z0) * esc:.1f}" fill="#fff" stroke="#3d3a36" stroke-width="0.8"/>')
                    o.append(f'<line x1="{X(a):.1f}" y1="{Z((z0 + z1) / 2):.1f}" x2="{X(b):.1f}" y2="{Z((z0 + z1) / 2):.1f}" stroke="#4a90b8" stroke-width="1.6"/>')
                else:
                    o.append(f'<rect x="{X(x0):.1f}" y="{Z(a):.1f}" width="{(x1 - x0) * esc:.1f}" height="{(b - a) * esc:.1f}" fill="#fff" stroke="#3d3a36" stroke-width="0.8"/>')
                    o.append(f'<line x1="{X((x0 + x1) / 2):.1f}" y1="{Z(a):.1f}" x2="{X((x0 + x1) / 2):.1f}" y2="{Z(b):.1f}" stroke="#4a90b8" stroke-width="1.6"/>')
            elif op["k"] in ("door", "entry", "glass"):
                (hx, hz), R, (sx, sz), (nx, nz) = arco_porta(w, op)
                ex, ez = hx + R * nx, hz + R * nz
                fx, fz = hx + R * sx, hz + R * sz
                varr = 1 if (sx * nz - sz * nx) > 0 else 0
                o.append(f'<line x1="{X(hx):.1f}" y1="{Z(hz):.1f}" x2="{X(ex):.1f}" y2="{Z(ez):.1f}" stroke="#3d3a36" stroke-width="{2 if op["k"] == "entry" else 1.4}"/>')
                o.append(f'<path d="M{X(fx):.1f},{Z(fz):.1f} A{R * esc:.1f},{R * esc:.1f} 0 0 {varr} {X(ex):.1f},{Z(ez):.1f}" fill="none" stroke="#8a8378" stroke-width="0.8" stroke-dasharray="3 2"/>')
            elif op["k"] == "balc":
                if eixo == "x":
                    o.append(f'<line x1="{X(a):.1f}" y1="{Z((z0 + z1) / 2):.1f}" x2="{X(b):.1f}" y2="{Z((z0 + z1) / 2):.1f}" stroke="#4a90b8" stroke-width="2.4"/>')
    if ap.get("varanda"):
        v = ap["varanda"]
        o.append(f'<rect x="{X(v["x"][0]):.1f}" y="{Z(v["z"][0]):.1f}" width="{(v["x"][1] - v["x"][0]) * esc:.1f}" height="{(v["z"][1] - v["z"][0]) * esc:.1f}" fill="#eef2f3" stroke="#3d3a36" stroke-width="2.5"/>')
    for d in ap["divisoes"]:
        c = d["contorno"]
        cx, cz = sum(p[0] for p in c) / len(c), sum(p[1] for p in c) / len(c)
        xs, zs = [p[0] for p in c], [p[1] for p in c]
        o.append(f'<text x="{X(cx):.1f}" y="{Z(cz) - 4:.1f}" font-size="12" font-weight="600" text-anchor="middle" fill="#1f1d1a" '
                 f'paint-order="stroke" stroke="#fff" stroke-width="3">{html.escape(d["nome"])}</text>')
        o.append(f'<text x="{X(cx):.1f}" y="{Z(cz) + 10:.1f}" font-size="10" text-anchor="middle" fill="#4b463f" paint-order="stroke" '
                 f'stroke="#fff" stroke-width="3">{num(area(c), 1)} m² · {num(max(xs) - min(xs))} × {num(max(zs) - min(zs))}</text>')
    xs = sorted({round(v[0], 3) for d in ap["divisoes"] for v in d["contorno"]})
    zs = sorted({round(v[1], 3) for d in ap["divisoes"] for v in d["contorno"]})
    yz, xz = Z(Z0 + 0.45), X(X0 + 0.45)
    o.append(f'<line x1="{X(xs[0]):.1f}" y1="{yz:.1f}" x2="{X(xs[-1]):.1f}" y2="{yz:.1f}" stroke="#555" stroke-width="0.8"/>')
    o.append(f'<line x1="{xz:.1f}" y1="{Z(zs[0]):.1f}" x2="{xz:.1f}" y2="{Z(zs[-1]):.1f}" stroke="#555" stroke-width="0.8"/>')
    for a, b in zip(xs, xs[1:]):
        o.append(f'<line x1="{X(a):.1f}" y1="{yz - 4:.1f}" x2="{X(a):.1f}" y2="{yz + 4:.1f}" stroke="#555" stroke-width="0.8"/>')
        if (b - a) * esc > 22:
            o.append(f'<text x="{X((a + b) / 2):.1f}" y="{yz - 5:.1f}" font-size="9" text-anchor="middle" fill="#333">{num(b - a)}</text>')
    for a, b in zip(zs, zs[1:]):
        o.append(f'<line x1="{xz - 4:.1f}" y1="{Z(a):.1f}" x2="{xz + 4:.1f}" y2="{Z(a):.1f}" stroke="#555" stroke-width="0.8"/>')
        if (b - a) * esc > 22:
            o.append(f'<text x="{xz - 6:.1f}" y="{Z((a + b) / 2) + 3:.1f}" font-size="9" text-anchor="end" fill="#333">{num(b - a)}</text>')
    o.append(f'<line x1="{X(xs[-1]):.1f}" y1="{yz - 4:.1f}" x2="{X(xs[-1]):.1f}" y2="{yz + 4:.1f}" stroke="#555" stroke-width="0.8"/>')
    o.append(f'<line x1="{xz - 4:.1f}" y1="{Z(zs[-1]):.1f}" x2="{xz + 4:.1f}" y2="{Z(zs[-1]):.1f}" stroke="#555" stroke-width="0.8"/>')
    o.append(f'<g transform="translate({W - 46:.0f},{H - 30:.0f})"><line x1="-18" y1="0" x2="18" y2="0" stroke="#222" stroke-width="1.5"/>'
             '<path d="M18,0 l-7,-4 l0,8 z" fill="#222"/><text x="0" y="-8" font-size="11" text-anchor="middle">N</text></g>')
    o.append("</svg>")
    return "\n".join(o)


def main(proj):
    proj = Path(proj)
    P = json.loads((proj / "dados" / "plantas.json").read_text(encoding="utf-8"))["apartamentos"]
    MOB = json.loads((proj / "dados" / "mobiliario.json").read_text(encoding="utf-8"))
    saida = proj / "modelos" / "plantas"
    saida.mkdir(parents=True, exist_ok=True)
    relat, blocos, total = [], [], 0
    for var, pecas in MOB.items():
        if var.startswith("_") or not isinstance(pecas, list):
            continue
        ap = P[var.split("_")[0]]
        ach = verificar(ap, var, pecas)
        total += len(ach)
        s = svg(ap, var, pecas, ach)
        (saida / f"{var}.svg").write_text(s, encoding="utf-8")
        relat.append(f"== {var}: {len(pecas)} peças, {len(ach)} achados")
        relat += [f"   {i}: {m}" for i, m in ach]
        linhas = "".join(f"<tr><td>{html.escape(p['divisao'])}</td><td>{html.escape(p['nome'])}</td>"
                         f"<td class=n>{(p['x'][1] - p['x'][0]) * 100:.0f} × {(p['z'][1] - p['z'][0]) * 100:.0f} × {(p['y'][1] - p['y'][0]) * 100:.0f}</td></tr>"
                         for p in sorted(pecas, key=lambda p: p["divisao"]))
        lista = "".join(f"<li><b>{html.escape(i)}</b>: {html.escape(m)}</li>" for i, m in ach) or "<li>Sem achados.</li>"
        nota = html.escape((MOB.get("_notas") or {}).get(var, ""))
        vistas = "".join(f'<img alt="3D {var}" src="data:image/jpeg;base64,{base64.b64encode((saida / f"3d_{var}_{k}.jpg").read_bytes()).decode()}">'
                         for k in "ab" if (saida / f"3d_{var}_{k}.jpg").exists())
        blocos.append(f'<section><h2>{html.escape(var.replace("_", " ").upper())}</h2><p class=nota>{nota}</p>'
                      f'<div class=planta>{s}</div>{"<div class=vistas>" + vistas + "</div>" if vistas else ""}'
                      f'<h3>Verificação</h3><ul>{lista}</ul>'
                      f'<details><summary>Peças ({len(pecas)}) — medidas em cm (comprimento × profundidade × altura)</summary>'
                      f'<table>{linhas}</table></details></section>')
    (saida / "verificacao.txt").write_text("\n".join(relat), encoding="utf-8")
    pag = ("<!doctype html><html lang=pt><head><meta charset=utf-8><meta name=viewport content='width=device-width, initial-scale=1'>"
           "<title>Plantas e mobiliário</title><style>body{margin:0;background:#f4f2ee;color:#23221f;font:15px/1.5 system-ui,sans-serif}"
           "main{max-width:1200px;margin:0 auto;padding:16px}section{background:#fff;border:1px solid #dedad2;border-radius:10px;padding:14px;margin:16px 0}"
           ".planta{overflow-x:auto}.planta svg{max-width:100%;height:auto}.vistas{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:8px;margin-top:10px}.vistas img{width:100%;border-radius:8px}h1{font-size:22px}h2{font-size:18px;margin:0 0 6px}.nota{color:#6c6962}"
           "table{border-collapse:collapse;font-size:13px}td{border-bottom:1px solid #eee;padding:3px 8px}td.n{text-align:right;white-space:nowrap}</style></head>"
           f"<body><main><h1>Plantas e mobiliário — fase 2</h1><p class=nota>Medidas em metros; paredes a escuro, janelas a azul, arcos das portas a tracejado; "
           f"peças com problema a vermelho. Verificação automática: {total} achados.</p>{''.join(blocos)}</main></body></html>")
    (saida / "Plantas.html").write_text(pag, encoding="utf-8")
    print("\n".join(relat))
    return total


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(1 if main(sys.argv[1]) else 0)

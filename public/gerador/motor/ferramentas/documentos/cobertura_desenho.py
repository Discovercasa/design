"""The roof plan read from the drawing: how many slopes, which way each one falls, its slope and the ridge.

User 2026-12-15 (Vila Real ARQ.8): «a cobertura ficou mal feita porque no ficheiro DWFX a orientação da cobertura não é a
que utilizaste!! e são apenas duas àguas … faz com que o nosso gerador tenha sempre esses detalhes que são
importantissimos, numero de aguas e orientação das mesmas!!» — the number of slopes and the way each falls are the
drawing's (geometry), how they are built stays the DiscoverCasa method.

How it reads (any sheet, the roof plan's own name first):
  - the slope marks: a short text "8%" next to a small filled isosceles triangle, the arrow head (the slope falls from
    the triangle's base to its apex — checked on Vila Real against section Bb: the ridge between, both slopes falling
    to the parapets);
  - the roof plan's position: the house outline of the floor plan (metres) laid over the sheet's lines — the sheet's
    main direction (the roof plan is often drawn turned, at another scale), then the scale, the quarter turn / mirror
    and the shift that put most of the outline on the sheet's lines;
  - the ridge: the longest line across the roof, square to the fall, between two marks falling away from it (not a
    parapet line).
Everything returned is in the floor plan's frame (metres); None when the drawing has no roof plan that fits."""
import math
import re

PCT = re.compile(r"(\d+(?:[.,]\d+)?)\s*%")
ESCALAS = (50, 100, 150, 200, 250, 500)


def _segmentos(paths):
    """Straight stroked segments of a sheet: (x0, y0, x1, y1, largura_traco)."""
    out = []
    for p in paths:
        if not p.get("stroke"):
            continue
        for pts, _cl in p["subs"]:
            for a, b in zip(pts, pts[1:]):
                if math.dist(a, b) > 0.05:
                    out.append((a[0], a[1], b[0], b[1], p.get("sw", 0.0)))
    return out


def _setas(paths, linhas):
    """Slope marks: [(x, y, dx, dy, pct)] — a filled isosceles triangle (0,3-4 mm) next to a "N%" text."""
    pcts = []
    for l in linhas:
        t = l["text"].strip()
        m = PCT.search(t)
        if m and len(t) <= 10:
            pcts.append((l["x"], l["y"], float(m.group(1).replace(",", "."))))
    if not pcts:
        return []
    tris = []
    for p in paths:
        f = (p.get("fill") or "").upper()
        if not f or f in ("#FFFFFF", "#FFFFFFFF") or p.get("stroke"):
            continue
        for pts, _cl in p["subs"]:
            q = [tuple(v) for v in pts]
            if len(q) == 4 and math.dist(q[0], q[3]) < 0.02:
                q = q[:3]
            if len(q) != 3:
                continue
            ls = [math.dist(q[(i + 1) % 3], q[(i + 2) % 3]) for i in range(3)]  # side opposite vertex i
            if not 0.3 < max(ls) < 4.0:
                continue
            for i in range(3):  # the apex: the vertex between the two equal sides
                a, b = ls[(i + 1) % 3], ls[(i + 2) % 3]
                if abs(a - b) < 0.08 * max(a, b):
                    bx, by = [(q[(i + 1) % 3][k] + q[(i + 2) % 3][k]) / 2 for k in (0, 1)]
                    dx, dy = q[i][0] - bx, q[i][1] - by
                    n = math.hypot(dx, dy)
                    if n > 1e-6:
                        tris.append(((q[0][0] + q[1][0] + q[2][0]) / 3, (q[0][1] + q[1][1] + q[2][1]) / 3, dx / n, dy / n))
                    break
    out = []
    for x, y, dx, dy in tris:
        perto = min(pcts, key=lambda t: math.hypot(t[0] - x, t[1] - y))
        if math.hypot(perto[0] - x, perto[1] - y) < 6.0:
            out.append((x, y, dx, dy, perto[2]))
    return out


def _angulo(segs, cx, cy, raio):
    """The sheet's main direction near (cx, cy): length-weighted angle mod 90°, in radians."""
    hist = [0.0] * 180
    for x0, y0, x1, y1, _w in segs:
        if math.hypot((x0 + x1) / 2 - cx, (y0 + y1) / 2 - cy) > raio:
            continue
        a = math.degrees(math.atan2(y1 - y0, x1 - x0)) % 90.0
        hist[int(a * 2) % 180] += math.hypot(x1 - x0, y1 - y0)
    k = max(range(180), key=lambda i: hist[i - 1] + hist[i] + hist[(i + 1) % 180])
    # refine: the weighted mean in the 3 bins
    tot = sum(hist[(k + j) % 180] for j in (-1, 0, 1)) or 1.0
    a = sum(((k + j) * 0.5 + 0.25) * hist[(k + j) % 180] for j in (-1, 0, 1)) / tot
    return math.radians(a)


def _lados(cont):
    n = len(cont)
    return [(cont[i], cont[(i + 1) % n]) for i in range(n)]


def ler(d, folhas, contorno, nomes=None, cache=None):
    """The roof of the drawing in the plan's frame, or None. `d` a leitor.Dwfx, `folhas` the sheets to try, `contorno`
    the house's outline in plan metres (de_desenhos.contorno_exterior), `nomes` {folha: name}."""
    from ferramentas.dwfx.leitor import linhas as linhas_texto
    nomes = nomes or {}
    ordem = sorted(folhas, key=lambda f: ("COBERT" not in (nomes.get(f) or "").upper(), f))
    xs, ys = [p[0] for p in contorno], [p[1] for p in contorno]
    diag = math.hypot(max(xs) - min(xs), max(ys) - min(ys))
    for folha in ordem:
        if cache is not None and folha in cache:
            paths, setas = cache[folha]
        else:
            try:
                paths = d.paths(folha)
                setas = _setas(paths, linhas_texto(d.glyphs(folha)))
            except Exception:
                paths, setas = None, []
            if not setas:
                paths = None  # keep no sheet's lines for nothing
            if cache is not None:
                cache[folha] = (paths, setas)
        if not setas:
            continue
        r = _registar(paths, setas, contorno, diag)
        if r:
            r["folha"] = folha
            r["nome_folha"] = nomes.get(folha, "")
            return r
    return None


def _registar(paths, setas, cont, diag):
    segs = _segmentos(paths)
    cx = sum(s[0] for s in setas) / len(setas)
    cy = sum(s[1] for s in setas) / len(setas)
    raio = diag * 1000.0 / 50 * 0.75  # mm: the house at 1:50 at most
    perto = [s for s in segs if math.hypot((s[0] + s[2]) / 2 - cx, (s[1] + s[3]) / 2 - cy) < raio]
    th = _angulo(perto, cx, cy, raio)
    c, s_ = math.cos(-th), math.sin(-th)

    def rot(x, y):  # sheet -> sheet turned square (u, v)
        return x * c - y * s_, x * s_ + y * c

    # the sheet's square lines, turned: horizontal [(v, u0, u1)] and vertical [(u, v0, v1)], by thickness
    hor, ver = [], []
    for x0, y0, x1, y1, w in perto:
        u0, v0 = rot(x0, y0)
        u1, v1 = rot(x1, y1)
        L = math.hypot(u1 - u0, v1 - v0)
        if L < 0.3:
            continue
        if abs(v1 - v0) < 0.015 * L:
            hor.append(((v0 + v1) / 2, min(u0, u1), max(u0, u1), w))
        elif abs(u1 - u0) < 0.015 * L:
            ver.append(((u0 + u1) / 2, min(v0, v1), max(v0, v1), w))
    if len(hor) + len(ver) < 4:
        return None

    def cantos(hs, vs):
        """corners of the given lines: ends of a horizontal on a vertical (the outline's corners, not hatch ends)"""
        out = set()
        for v, a, b, _w in hs:
            for e in (a, b):
                if any(abs(u - e) < 0.3 and v0 - 0.3 <= v <= v1 + 0.3 for u, v0, v1, _w2 in vs):
                    out.add((round(e, 1), round(v, 1)))
        return list(out)

    def cobertura(T, hs, vs, tol):
        """fraction of the outline's length lying on the given lines (T: plan metres -> (u, v))."""
        tot = ok = 0.0
        for p, q in _lados(cont):
            L = math.dist(p, q)
            n = max(2, int(L / 0.25))
            pu, pv = T(*p)
            qu, qv = T(*q)
            horiz = abs(qv - pv) < abs(qu - pu)
            for k in range(n):
                t = (k + 0.5) / n
                u, v = pu + (qu - pu) * t, pv + (qv - pv) * t
                tot += L / n
                if horiz:
                    if any(abs(v - vv) < tol and a - tol <= u <= b + tol for vv, a, b, _w in hs):
                        ok += L / n
                elif any(abs(u - uu) < tol and a - tol <= v <= b + tol for uu, a, b, _w in vs):
                    ok += L / n
        return ok / tot if tot else 0.0

    # the roof's outline is drawn with the sheet's thickest lines (parapets): try the thickest classes first, all
    # lines last; a fit needs 80 % of the outline on the lines at 8 cm (thin hatching fits anything at a loose tolerance)
    larguras = sorted({round(w, 2) for _v, _a, _b, w in hor + ver}, reverse=True)
    classes = [w_ for w_ in larguras[:3] if w_ > 0] + [None]
    melhor = None
    for w_min in classes:
        hs = [h for h in hor if w_min is None or h[3] >= w_min - 1e-6]
        vs = [v for v in ver if w_min is None or v[3] >= w_min - 1e-6]
        if len(hs) < 2 or len(vs) < 2 or (w_min is None and len(hs) + len(vs) > 4000):
            continue
        pontas = cantos(hs, vs)
        if len(pontas) < 3:
            continue
        for esc in ESCALAS:
            k = 1000.0 / esc
            for rq in range(4):
                for esp in (1, -1):
                    def lin(x, y, rq=rq, esp=esp, k=k):  # plan metres -> sheet mm, square (no shift)
                        x *= esp
                        for _ in range(rq):
                            x, y = -y, x
                        return x * k, -y * k  # the sheet's v grows downwards
                    # the shift: votes of every outline corner on every corner of the lines (0,5 mm bins)
                    votos = {}
                    cs = [lin(*p) for p in cont]
                    for pu, pv in pontas:
                        for au, av in cs:
                            b = (round((pu - au) * 2), round((pv - av) * 2))
                            votos[b] = votos.get(b, 0) + 1
                    for (bu, bv), nv in sorted(votos.items(), key=lambda kv: -kv[1])[:3]:
                        if nv < 3:
                            break
                        tu, tv = bu / 2, bv / 2

                        def T(x, y, lin=lin, tu=tu, tv=tv):
                            a, b = lin(x, y)
                            return a + tu, b + tv
                        f = cobertura(T, hs, vs, max(0.25, 0.08 * k))
                        if melhor is None or f > melhor[0] + 1e-9:
                            melhor = (f, esc, rq, esp, tu, tv)
        if melhor and melhor[0] >= 0.8:
            break
    if not melhor or melhor[0] < 0.8:
        return None
    f, esc, rq, esp, tu, tv = melhor
    k = 1000.0 / esc

    def plano(u, v):  # turned sheet mm -> plan metres (the inverse of T)
        x, y = (u - tu) / k, -(v - tv) / k
        for _ in range(rq):
            x, y = y, -x
        return x * esp, y

    def vec(du, dv):
        x, y = du, -dv
        for _ in range(rq):
            x, y = y, -x
        return x * esp, y

    aguas = []
    for x, y, dx, dy, pct in setas:
        u, v = rot(x, y)
        du, dv = rot(dx, dy)
        px, py = plano(u, v)
        vx, vy = vec(du, dv)
        if not (min(p[0] for p in cont) - 0.5 < px < max(p[0] for p in cont) + 0.5 and
                min(p[1] for p in cont) - 0.5 < py < max(p[1] for p in cont) + 0.5):
            continue  # a mark outside the house (a terrace, a ramp)
        if abs(vx) > 0.95:
            cai = [1 if vx > 0 else -1, 0]
        elif abs(vy) > 0.95:
            cai = [0, 1 if vy > 0 else -1]
        else:
            continue  # not square to the house
        aguas.append({"ponto": [round(px, 3), round(py, 3)], "cai": cai, "pct": pct})
    if not aguas:
        return None
    out = {"aguas": aguas, "inclinacao_pct": max(a["pct"] for a in aguas), "escala": esc,
           "ajuste": round(f, 3)}
    # the ridge: two marks falling away from each other along one axis
    for ax in (0, 1):
        mais = [a["ponto"][ax] for a in aguas if a["cai"][ax] > 0]
        menos = [a["ponto"][ax] for a in aguas if a["cai"][ax] < 0]
        if not mais or not menos or min(mais) <= max(menos):
            continue
        lo, hi = max(menos), min(mais)
        # candidate lines square to the fall (constant coordinate ax), not a parapet line (0,4 m off a parallel side)
        cand = {}
        for linhas_, eixo_u in ((hor, True), (ver, False)):
            for w_, a_, b_, _w in linhas_:
                pa = plano(a_, w_) if eixo_u else plano(w_, a_)
                pb = plano(b_, w_) if eixo_u else plano(w_, b_)
                if abs(pa[ax] - pb[ax]) > 0.02:
                    continue  # along the fall
                pos = (pa[ax] + pb[ax]) / 2
                if not lo < pos < hi:
                    continue
                s0, s1 = sorted((pa[1 - ax], pb[1 - ax]))
                livre = s1 - s0
                for p, q in _lados(cont):
                    if abs(p[ax] - q[ax]) < 1e-6 and abs(p[ax] - pos) < 0.4:
                        r0, r1 = sorted((p[1 - ax], q[1 - ax]))
                        livre -= max(0.0, min(s1, r1) - max(s0, r0))
                if livre > 0.5:
                    kpos = round(pos / 0.05)
                    tot_, soma_ = cand.get(kpos, (0.0, 0.0))
                    cand[kpos] = (tot_ + livre, soma_ + livre * pos)
        if cand:
            kpos = max(cand, key=lambda k_: cand[k_][0])
            out["cumeeira"] = {"eixo": "y" if ax == 0 else "x", "pos": round(cand[kpos][1] / cand[kpos][0], 3),
                               "comprimento": round(cand[kpos][0], 2)}
        else:
            out["cumeeira"] = {"eixo": "y" if ax == 0 else "x", "pos": round((lo + hi) / 2, 3), "comprimento": 0.0,
                               "estimada": True}
    n_dir = len({tuple(a["cai"]) for a in aguas})
    out["n_aguas"] = n_dir
    out["resumo"] = (f"{'uma água' if n_dir == 1 else f'{n_dir} águas'} a {out['inclinacao_pct']:g} %".replace(".", ",") +
                     (" com cumeeira" if out.get("cumeeira") else ""))
    return out

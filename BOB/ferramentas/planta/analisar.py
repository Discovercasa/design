"""Floor-plan analysis of ANY architecture drawing: walls, openings, outside, rooms. Pure Python (runs in the browser).

    python ferramentas/planta/analisar.py "<drawing>.dwfx|.pdf" [--folha N] [--regiao X0 Y0 X1 Y1] [--escala 100]
           [--saida plan.json] [--png check.png]

User 2026-11-11: «cada projeto pode ter cores diferentes ou então simplesmente não usar o vermelho, tens de conseguir
ler qualquer documento e construir qualquer casa» and «leitura de qualquer tipo de parede e conseguires analisar
qualquer tipo de planta». So nothing here depends on a colour or a layer convention: a wall is recognised by its SHAPE.

1. The region of the sheet is drawn into a binary image at 2 cm per pixel (every stroke and every small fill; texture
   strokes shorter than 6 cm — floor stipple — are left out; thick strokes are drawn with their width).
2. Wall mask: what stays solid after closing the image (hatching, insulation crosses and poché merge) and opening it
   (thin lines — furniture, door swings, dimensions, text — go away), plus the empty cores of walls drawn as two lines
   only (thin, long, empty bands bounded by two lines; stacked bands — stairs, decking, hatching — are rejected),
   minus solid blobs too thick to be a wall (hatched floors).
3. Wall faces: the drawing's own straight lines (any angle) that have the wall mask on one side and free space on the
   other; a wall = two facing faces 5–50 cm apart with the mask between. Collinear pieces of the same thickness are
   joined across junctions; a gap of 0,40–3,60 m between them is an opening: a DOOR when a swing (an arc centred on a
   jamb, or the leaf) is drawn beside it, a WINDOW when glazing lines (or a thinner band) run inside the wall, else a
   passage.
4. With the openings bridged, the outside is flooded from the border: walls with outside on one side are exterior,
   the enclosed free regions of at least 1 m² are the rooms.
5. Scale: when not given, the plausible ones for the region's size are tried (1:20 … 1:500) and the one giving the
   most coherent house wins (closed outline, rooms, wall thicknesses, doors).

Output: {"escala", "regiao", "paredes" (any angle: p0, p1 in metres, y up, origin at the bottom-left of the walls),
"divisoes", "contorno", "nota"} and, when every wall follows two perpendicular directions, "eixos": the same plan
turned to them in the format of modelo/planta_arquitetura.py (eixo x|y, s0, s1, c, espessura, exterior,
lado_exterior, aberturas), which the configurator chain (documentos/de_desenhos.py) builds the house from.
"""
import bisect
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from ferramentas.planta.mascara import Mascara, profundidade  # noqa: E402

RES = 0.02                 # m per pixel
ESP = (0.05, 0.50)         # m: wall thickness
VAO = (0.40, 3.60)         # m: opening width
COMP_TEXTURA = 0.06        # m: shorter subpaths are texture (stipple), not drawing
FECHO, ABERTURA = 2, 2     # px: closing joins hatching up to ~8 cm, opening drops lines thinner than ~10 cm
FACE_MIN = 0.20            # m: shortest face run
ANG_TOL = math.radians(1.0)
ESCALAS = (20, 50, 75, 100, 150, 200, 250, 500)
PERTO_PAREDE = 0.50        # m: solid ink this close to a wall found still counts as wall when the outside is flooded


# ============================================================================ 1. the drawing as primitives
def _comprimento(pts):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))


def _area(pts):
    a = 0.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        a += x0 * y1 - x1 * y0
    return abs(a) / 2


def _tracejado_unido(subs, folga_mm=0.5):
    """A line plotted as dashes (AutoCAD linetypes: 0,6 mm dashes 0,3 mm apart, even for lines that look solid) as one
    polyline: consecutive open pieces in line with each other and less than `folga_mm` apart (and closer than their
    own length, so floor stipple stays dots) are joined. Without it every piece is shorter than the texture limit and
    the walls vanish (Vila Real 2026-12-10)."""
    out = []
    for sp, cl in subs:
        if out and not cl and not out[-1][1] and len(sp) >= 2 and len(out[-1][0]) >= 2:
            a, b = out[-1][0][-2], out[-1][0][-1]
            c, d = sp[0], sp[1]
            gap = math.hypot(c[0] - b[0], c[1] - b[1])
            la, lb = math.hypot(b[0] - a[0], b[1] - a[1]), math.hypot(d[0] - c[0], d[1] - c[1])
            if gap <= folga_mm and gap < min(la, lb) and la > 1e-9 and lb > 1e-9:
                cos = ((b[0] - a[0]) * (d[0] - c[0]) + (b[1] - a[1]) * (d[1] - c[1])) / (la * lb)
                lat = abs((c[0] - b[0]) * (b[1] - a[1]) - (c[1] - b[1]) * (b[0] - a[0])) / la   # off the line
                if cos > math.cos(math.radians(5)) and lat <= 0.1:
                    out[-1] = (out[-1][0] + list(sp), False)
                    continue
        out.append((list(sp), cl))
    return out


def _escuro(cor):
    """Whether a fill colour is dark like wall poché (black, mid grey, a strong colour such as Ribamar's orange timber
    fills), not a light mask, lawn or paving (Vila Real's #A3AA8D, #BABABA): luminance up to 150 of 255."""
    c = str(cor or "").lstrip("#")
    if len(c) == 8:                 # #AARRGGBB
        c = c[2:]
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    try:
        r, g, b = (int(c[i:i + 2], 16) for i in (0, 2, 4))
        return 0.299 * r + 0.587 * g + 0.114 * b <= 150
    except ValueError:
        return False


def _estreito(pts, largura=0.6):
    """Whether a small figure (metres) is no wider than a wall across: its narrower side, or its height over the
    longest edge for a slanted triangle, within `largura`."""
    xs = [x for x, _ in pts]
    ys = [y for _, y in pts]
    if min(max(xs) - min(xs), max(ys) - min(ys)) <= largura:
        return True
    a = 0.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        a += x0 * y1 - x1 * y0
    lado = max(math.hypot(x1 - x0, y1 - y0) for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))
    return lado > 0 and abs(a) / lado <= largura


def primitivas(paths, regiao, escala):
    """Strokes and fills of the region in metres, image frame (x right, y down, origin at the region's corner).
    Returns (tracos [(pts, largura_m, cor)], preenchimentos [(pts, cor)])."""
    x0, y0, x1, y1 = regiao
    k = escala / 1000.0
    tracos, cheios = [], []
    for p in paths:
        for sp, cl in (_tracejado_unido(p["subs"]) if p.get("stroke") and not p.get("fill") else p["subs"]):
            if len(sp) < 2 or not any(x0 <= x <= x1 and y0 <= y <= y1 for x, y in sp):
                continue
            pts = [((x - x0) * k, (y - y0) * k) for x, y in sp]
            # a wall's poché split into open triangles (3–4 points, no wider than a wall, dark) is closed (Ribamar
            # 2026-12-17: every black wall was dropped and the house read as a few strips); light fills (masks, lawn,
            # paving split into slivers) and wider ones stay open, as before (Vila Real: closed, they hid the south facade)
            if (cl or (p.get("fill") and len(pts) <= 4 and _escuro(p["fill"]) and _estreito(pts))) and pts[0] != pts[-1]:
                pts.append(pts[0])
            if p.get("fill") and len(pts) >= 4:
                cheios.append((pts, p["fill"]))
            if p.get("stroke"):
                tracos.append((pts, (p.get("sw") or 0) * k, p["stroke"]))
    return tracos, cheios


# ============================================================================ 2. the image and the wall mask
def imagem(tracos, cheios, largura_m, altura_m):
    """The drawing as ink (Mascara) at RES. Small or thin fills are solid; big fills (floors, terrain) only outlined.
    The solid fills are also kept apart (m.preenchido): poché is the strongest sign of a wall."""
    w, h = int(largura_m / RES) + 1, int(altura_m / RES) + 1
    m = Mascara(w, h)
    pre = Mascara(w, h)
    escuro = Mascara(w, h)
    for pts, cor in cheios:
        a = _area(pts)
        per = _comprimento(pts) or 1e-9
        if a <= 1.0 or 2 * a / per <= ESP[1]:     # poché pieces, hatch fills, a wall drawn as one filled outline
            pre.poligono([(x / RES, y / RES) for x, y in pts])
            if _escuro(cor):
                escuro.poligono([(x / RES, y / RES) for x, y in pts])
    m.r = list(pre.r)
    m.preenchido = pre
    m.poche = escuro
    for pts, larg, cor in tracos:
        if _comprimento(pts) < COMP_TEXTURA:
            continue
        if larg >= 2 * RES:                       # a heavy stroke: drawn with its width (walls drawn as one thick line)
            for a, b in zip(pts, pts[1:]):
                L = math.hypot(b[0] - a[0], b[1] - a[1])
                if L < 1e-9:
                    continue
                nx, ny = -(b[1] - a[1]) / L * larg / 2, (b[0] - a[0]) / L * larg / 2
                m.poligono([((a[0] + nx) / RES, (a[1] + ny) / RES), ((b[0] + nx) / RES, (b[1] + ny) / RES),
                            ((b[0] - nx) / RES, (b[1] - ny) / RES), ((a[0] - nx) / RES, (a[1] - ny) / RES)])
        for a, b in zip(pts, pts[1:]):
            m.segmento(a[0] / RES, a[1] / RES, b[0] / RES, b[1] / RES)
    return m


def _dilatar_esparso(linhas, n, w):
    cheia = (1 << w) - 1
    cur = dict(linhas)
    for _ in range(n):
        hh = {y: (b | (b << 1) | (b >> 1)) & cheia for y, b in cur.items()}
        novo = {}
        for y, b in hh.items():
            for yy in (y - 1, y, y + 1):
                if yy >= 0:
                    novo[yy] = novo.get(yy, 0) | b
        cur = novo
    return cur


def nucleos_de_parede(tinta, fora_px, solido=None):
    """Empty cores of walls drawn as two lines only: thin (5–45 cm), long (>= 3 x thickness, >= 0,5 m) free regions,
    not stacked between other such bands (stairs, decking, hatching are). Returns {row: bits}."""
    livre = tinta.inverso()
    # only the thin parts of the free space: a wall core open at one end (a passage without jambs) would otherwise run
    # into the room and stop looking like a band
    largo = livre.abrir(int(0.25 / RES))
    fino = livre.menos(largo.dilatar(1))
    cands = []
    for c in fino.componentes(area_min=int(0.04 / RES / RES)):
        x0, y0, x1, y1 = c["caixa"]
        if (x0 <= 0 or y0 <= 0 or x1 >= tinta.w - 1 or y1 >= tinta.h - 1) or c["area"] * RES * RES > 12:
            continue
        d = profundidade(c["linhas"])
        esp = (2 * d + 1) * RES
        comp = c["area"] * RES * RES / max(esp, RES)
        if ESP[0] <= esp <= 0.45 and comp >= max(0.5, 3 * esp):
            c["esp"] = esp
            cands.append(c)
    # the candidates merged per band width (widths come in steps of 2 px): one union per width, not one per pair — a
    # site's lawn hatching gives thousands of candidates (Caes 2026-12-17: 8 minutes, now seconds)
    por_esp = {}
    for c in cands:
        u = por_esp.setdefault(c["esp"], {})
        for y, b in c["linhas"].items():
            u[y] = u.get(y, 0) | b
    out = {}
    for c in cands:
        # bands of about the same width around it: a pattern (stairs, decking, hatching), not a wall. A wall's core
        # beside decking has bands on one side only, and of another width. (Its own pixels are inside `perto`.)
        uns = [u for e, u in por_esp.items() if abs(e - c["esp"]) <= 0.35 * c["esp"]]
        perto = _dilatar_esparso(c["linhas"], 1, tinta.w)
        anel = _dilatar_esparso(c["linhas"], 4, tinta.w)
        n_anel = n_banda = 0
        for y, b in anel.items():
            r = b & ~perto.get(y, 0)
            n_anel += r.bit_count()
            ig = 0
            for u in uns:
                ig |= u.get(y, 0)
            n_banda += (r & ig).bit_count()
        if n_anel and n_banda / n_anel > 0.3:
            continue
        if solido is not None:
            # the strip between a solid wall and a line drawn alongside it (ETICS, render, eaves, a dimension) is not
            # a wall drawn as two lines: a real core is bounded by thin lines, not by a wall already solid (Vila Real
            # 2026-12-10: wall + strip became one band too thick for a wall and the facade was lost)
            borda = {y: b & ~c["linhas"].get(y, 0) for y, b in _dilatar_esparso(c["linhas"], 2, tinta.w).items()}
            n_b = sum(b.bit_count() for b in borda.values())
            n_s = sum((b & solido.r[y]).bit_count() for y, b in borda.items() if 0 <= y < tinta.h)
            if n_b and n_s / n_b > 0.25:
                continue
        for y, b in _dilatar_esparso(c["linhas"], 1, tinta.w).items():
            if y < tinta.h:
                out[y] = out.get(y, 0) | b
    return out


def mascara_paredes(tinta):
    """The wall mask (see the module docstring)."""
    solido = tinta.fechar(FECHO).abrir(ABERTURA)
    nuc = nucleos_de_parede(tinta, None, solido)
    r = list(solido.r)
    for y, b in nuc.items():
        if y < len(r):
            r[y] |= b & solido.cheia
    S = Mascara(tinta.w, tinta.h, r)
    raio = int(0.30 / RES) + 1                    # a 60 cm square fits: a hatched floor or decking, not a wall
    grosso = S.abrir(raio)
    if not grosso.vazia():
        S = S.menos(grosso.dilatar(1))
    pre = getattr(tinta, "preenchido", None)
    if pre is not None:                           # poché stays a wall even beside a merged hatching
        poche = pre.abrir(1)
        poche = poche.menos(poche.abrir(raio))
        S = S.ou(poche)
    return sem_listras(S)


LISTRA = (0.46, 0.30, 5)   # m, m, n: bands thinner than 46 cm, at most 30 cm apart, 5 or more side by side: a pattern


def sem_listras(S):
    """The mask without patterns of parallel bands: decking boards, pergola slats and beams, railing posts, louvres,
    stair treads — five or more bands side by side, each thinner than a wall, each at most 30 cm from the next. A wall
    is never one of five such bands (Fernão Ferro 2026-12-17: the deck boards touching the living room's wall hid its
    face, so the wall was lost, and the pergola's slats and beams were read as walls). Rows and columns (any angle up to
    about 60°, so rotated plans too)."""
    n, g, k = int(LISTRA[0] / RES), int(LISTRA[1] / RES), LISTRA[2]
    lst, p_lst = _listras_nas_linhas(S, n, g, k)
    col, p_col = _listras_nas_colunas(S, n, g, k)
    tira = [a | b for a, b in zip(lst, col)]
    if not any(tira):
        return S
    out = Mascara(S.w, S.h, [r & ~t for r, t in zip(S.r, tira)])
    # the bands at a pattern's ends stay (one may be a wall the decking runs beside); sem_pontas_de_listras drops
    # those read as walls without texture
    out.pontas = Mascara(S.w, S.h, [a | b for a, b in zip(p_lst, p_col)])
    return out


def _listras_nas_linhas(M, n, g, k):
    """Per row: the pixels of row runs shorter than n px that lie inside a chain of k or more such runs (not at
    its ends), each at most g px from the next. A wall beside decking parallel to it is the chain's end, so it stays."""
    cheia = M.cheia
    out, pontas = [0] * M.h, [0] * M.h
    for y, a in enumerate(M.r):
        if not a:
            continue
        e = a
        for i in range(1, n):
            e &= a >> i
            if not e:
                break
        d = e
        if e:
            for i in range(1, n):
                d |= e << i
        T = a & ~d & cheia
        ini = T & ~(T << 1)
        if ini.bit_count() < k:
            continue
        fim = T & ~(T >> 1)
        L, R = [T], [T]
        for _ in range(k - 1):
            pl = pr = 0
            for i in range(2, g + 1):
                pl |= L[-1] << i
                pr |= R[-1] >> i
            L.append(M._horizontal(ini & pl, T))
            R.append(M._horizontal(fim & pr, T))
        res = 0
        for j in range(1, k - 1):     # inside the chain: the band at either end may be a wall the pattern touches
            res |= L[j] & R[k - 1 - j]
        out[y] = res & cheia
        pontas[y] = ((R[k - 1] & ~L[1]) | (L[k - 1] & ~R[1])) & cheia
    return out, pontas


def _listras_nas_colunas(M, n, g, k):
    """_listras_nas_linhas along the columns (bands stacked down the sheet)."""
    h, r = M.h, M.r
    e = [0] * h
    for y in range(h - n + 1):
        v = r[y]
        for i in range(1, n):
            if not v:
                break
            v &= r[y + i]
        e[y] = v
    T = []
    for y in range(h):
        v = 0
        for i in range(max(0, y - n + 1), y + 1):
            v |= e[i]
        T.append(r[y] & ~v)
    if not any(T):
        return [0] * h, [0] * h
    ini = [T[y] & ~(T[y - 1] if y else 0) for y in range(h)]
    fim = [T[y] & ~(T[y + 1] if y + 1 < h else 0) for y in range(h)]
    L, R = [T], [T]
    for _ in range(k - 1):
        pl, pr = L[-1], R[-1]
        A = [0] * h
        for y in range(h):
            if not ini[y]:
                A[y] = (A[y - 1] & T[y]) if y else 0
                continue
            v = 0
            for i in range(2, g + 1):
                if y - i >= 0:
                    v |= pl[y - i]
            A[y] = (ini[y] & v) | ((A[y - 1] & T[y]) if y else 0)
        B = [0] * h
        for y in range(h - 1, -1, -1):
            seg = (B[y + 1] & T[y]) if y + 1 < h else 0
            if not fim[y]:
                B[y] = seg
                continue
            v = 0
            for i in range(2, g + 1):
                if y + i < h:
                    v |= pr[y + i]
            B[y] = (fim[y] & v) | seg
        L.append(A)
        R.append(B)
    out = [0] * h
    for y in range(h):
        v = 0
        for j in range(1, k - 1):
            v |= L[j][y] & R[k - 1 - j][y]
        out[y] = v
    pontas = [(R[k - 1][y] & ~L[1][y]) | (L[k - 1][y] & ~R[1][y]) for y in range(h)]
    return out, pontas


# ============================================================================ 3. wall faces and walls
_SEGS = [None]               # the last drawing's segments (the reader asks for them several times per reading)


def _segmentos(tracos, cheios, internas=False):
    """Straight pieces of the drawing (strokes and fill edges), in metres, image frame: [(x0, y0, x1, y1)]. An edge two
    pieces of one fill share is inside it, not drawn: a poché split into triangles has its diagonals there, which read
    as hatching and made a solid wall an opening (Ribamar 2026-12-17, the fireplace wall). internas=True keeps them
    (casas_na_regiao's second try). The list is shared between calls on the same drawing: read it, do not change it."""
    m = _SEGS[0]
    if m and m[0] is tracos and m[1] is cheios and m[2] == internas:
        return m[3]
    out = []
    for pts, _l, _c in tracos:
        out += [(a[0], a[1], b[0], b[1]) for a, b in zip(pts, pts[1:])]
    pecas = []
    vezes = {}
    for pts, cor in cheios:
        ks = [(int(round(x * 1000)), int(round(y * 1000))) for x, y in pts]
        ch = [((ka, kb) if ka <= kb else (kb, ka), cor) for ka, kb in zip(ks, ks[1:])]
        for k in ch:
            vezes[k] = vezes.get(k, 0) + 1
        pecas.append((pts, ch))
    for pts, ch in pecas:
        out += [(a[0], a[1], b[0], b[1]) for a, b, k in zip(pts, pts[1:], ch) if internas or vezes[k] < 2]
    out = [s for s in out if math.hypot(s[2] - s[0], s[3] - s[1]) >= 0.02]
    if cheios:                   # strokes alone (a door's leaves) are quick: the fills' reading stays kept
        _SEGS[0] = (tracos, cheios, internas, out)
    return out


def linhas_retas(segs, cx, cy):
    """Collinear segments merged into lines: [(theta, c, [(s0, s1)])], theta in [0, pi), c = offset along the normal
    (-sin, cos) from (cx, cy), s along (cos, sin)."""
    itens = []
    for x0, y0, x1, y1 in segs:
        th = math.atan2(y1 - y0, x1 - x0) % math.pi
        u, n = (math.cos(th), math.sin(th)), (-math.sin(th), math.cos(th))
        a, b = (x0 - cx, y0 - cy), (x1 - cx, y1 - cy)
        c = (a[0] * n[0] + a[1] * n[1] + b[0] * n[0] + b[1] * n[1]) / 2
        sa, sb = a[0] * u[0] + a[1] * u[1], b[0] * u[0] + b[1] * u[1]
        itens.append((th, c, min(sa, sb), max(sa, sb)))
    # angles near pi wrap to 0
    itens = [(th - math.pi, -c, -s1, -s0) if th > math.pi - ANG_TOL / 2 else (th, c, s0, s1) for th, c, s0, s1 in itens]
    itens.sort()
    grupos, g = [], []
    for it in itens:
        if g and it[0] - g[-1][0] > ANG_TOL / 2:
            grupos.append(g)
            g = []
        g.append(it)
    if g:
        grupos.append(g)
    out = []
    for g in grupos:
        th = sum(i[0] * (i[3] - i[2]) for i in g) / max(1e-9, sum(i[3] - i[2] for i in g))
        u, n = (math.cos(th), math.sin(th)), (-math.sin(th), math.cos(th))
        # re-project on the common angle
        proj = []
        for th0, c0, s0, s1 in g:
            u0, n0 = (math.cos(th0), math.sin(th0)), (-math.sin(th0), math.cos(th0))
            pa = (c0 * n0[0] + s0 * u0[0], c0 * n0[1] + s0 * u0[1])
            pb = (c0 * n0[0] + s1 * u0[0], c0 * n0[1] + s1 * u0[1])
            c = ((pa[0] + pb[0]) * n[0] + (pa[1] + pb[1]) * n[1]) / 2
            sa, sb = pa[0] * u[0] + pa[1] * u[1], pb[0] * u[0] + pb[1] * u[1]
            proj.append((c, min(sa, sb), max(sa, sb)))
        proj.sort()
        bloco = []
        for c, s0, s1 in proj + [(1e18, 0, 0)]:
            if bloco and c - bloco[-1][0] > 0.01:
                cm = sum(b[0] * (b[2] - b[1]) for b in bloco) / max(1e-9, sum(b[2] - b[1] for b in bloco))
                iv = []
                for _c, a, b in sorted(bloco, key=lambda t: t[1]):
                    if iv and a <= iv[-1][1] + 0.02:
                        iv[-1][1] = max(iv[-1][1], b)
                    else:
                        iv.append([a, b])
                iv = [(a, b) for a, b in iv if b - a >= 0.05]
                if iv:
                    out.append((th, cm, iv))
                bloco = []
            bloco.append((c, s0, s1))
    return out


class Plano:
    """Image-frame geometry helpers around the region centre (cx, cy) for one wall mask."""

    def __init__(self, S, cx, cy):
        self.S, self.cx, self.cy = S, cx, cy

    def ponto(self, th, c, s):
        u, n = (math.cos(th), math.sin(th)), (-math.sin(th), math.cos(th))
        return (self.cx + c * n[0] + s * u[0], self.cy + c * n[1] + s * u[1])

    def em(self, x, y, M=None):
        M = M or self.S
        return bool(M.bit(int(x / RES), int(y / RES)))

    def poche(self, th, c, esp, a, b, minimo=0.8):
        """Dark poché fills the strip [a, b] across the wall (centre and +-35 %): solid wall, not an opening, however
        its edges and texture break there (Ribamar 2026-12-17: black walls with an opening read where their
        triangles' edges stopped)."""
        M = getattr(self, "poche_m", None)
        if M is None or b - a < RES:
            return False
        for dc in (0.0, -0.35 * esp, 0.35 * esp):
            n = n_ok = 0
            s = a
            while s <= b:
                x, y = self.ponto(th, c + dc, s)
                n += 1
                n_ok += self.em(x, y, M)
                s += RES
            if not n or n_ok / n < minimo:
                return False
        return True

    def cheio(self, th, c, esp, a, b, minimo=0.9):
        """The wall mask fills the strip [a, b] across the wall's whole thickness (centre and +-35 %): a junction
        where another wall crosses, not an opening (a window's glazing band is thinner than the wall)."""
        for dc in (0.0, -0.35 * esp, 0.35 * esp):
            n = n_ok = 0
            s = a
            while s <= b:
                x, y = self.ponto(th, c + dc, s)
                n += 1
                n_ok += self.em(x, y)
                s += RES
            if not n or n_ok / n < minimo:
                return False
        return True


def faces(P, linhas):
    """Runs of the lines that have the wall mask on exactly one side: [(theta, c, s0, s1, lado)], lado +1 when the
    wall lies on the +normal side."""
    out = []
    d = 2.5 * RES
    passo = RES
    for th, c, ivs in linhas:
        n = (-math.sin(th), math.cos(th))
        for a, b in ivs:
            if b - a < FACE_MIN:
                continue
            k = int((b - a) / passo)
            run, ini = None, a
            marcas = []
            for i in range(k + 1):
                s = a + i * passo
                x, y = P.ponto(th, c, s)
                mais = P.em(x + n[0] * d, y + n[1] * d)
                menos = P.em(x - n[0] * d, y - n[1] * d)
                marcas.append(1 if mais and not menos else (-1 if menos and not mais else 0))
            # runs, bridging one-sample breaks
            i = 0
            while i < len(marcas):
                v = marcas[i]
                if v == 0:
                    i += 1
                    continue
                j = i
                while j + 1 < len(marcas) and (marcas[j + 1] == v or (j + 2 < len(marcas) and marcas[j + 2] == v)):
                    j += 1
                s0, s1 = a + i * passo, a + j * passo
                if s1 - s0 >= FACE_MIN:
                    out.append((th, c, s0, s1, v))
                i = j + 1
    return out


def faces_exteriores(fs, junto=0.06):
    """Of parallel faces on the same side less than 6 cm apart (finish, render, ETICS lines of one wall surface) only
    the outermost stays, over the length they share."""
    out = []
    for f in fs:
        th, c, s0, s1, lado = f
        livre = [(s0, s1)]
        for g in fs:
            if g is f or g[4] != lado or abs(g[0] - th) > ANG_TOL:
                continue
            # g is further out when it lies on the side away from the wall (wall on +n: smaller c is further out)
            fora = (g[1] < c) if lado == 1 else (g[1] > c)
            if not fora or abs(g[1] - c) > junto:
                continue
            novos = []
            for a, b in livre:
                lo, hi = max(a, g[2]), min(b, g[3])
                if hi - lo <= 0:
                    novos.append((a, b))
                    continue
                if lo - a >= FACE_MIN:
                    novos.append((a, lo))
                if b - hi >= FACE_MIN:
                    novos.append((hi, b))
            livre = novos
        out += [(th, c, a, b, lado) for a, b in livre]
    return out


def paredes_de_faces(P, fs):
    """Pairs of facing faces with the mask between: wall pieces [(theta, c_mid, s0, s1, esp)]."""
    fs = faces_exteriores(fs)
    pecas = []
    por_ang = {}
    for f in fs:
        por_ang.setdefault(round(f[0] / ANG_TOL), []).append(f)

    def vizinhos(th):
        k = round(th / ANG_TOL)
        out = []
        for kk in (k - 1, k, k + 1):
            out += por_ang.get(kk, [])
        return out

    for th, c, s0, s1, lado in fs:
        if lado != 1:
            continue
        parceiros = sorted((g for g in vizinhos(th) if g[4] == -1 and abs(g[0] - th) <= ANG_TOL
                            and ESP[0] <= g[1] - c <= ESP[1] and min(s1, g[3]) - max(s0, g[2]) >= FACE_MIN),
                           key=lambda g: g[1] - c)
        livre = [(s0, s1)]
        for g in parceiros:
            t = g[1] - c
            novos = []
            for a, b in livre:
                lo, hi = max(a, g[2]), min(b, g[3])
                if hi - lo < FACE_MIN:
                    novos.append((a, b))
                    continue
                # the mask must fill the middle
                n_ok = n = 0
                s = lo
                while s <= hi:
                    x, y = P.ponto(th, c + t / 2, s)
                    n += 1
                    n_ok += P.em(x, y)
                    s += 2 * RES
                if n and n_ok / n >= 0.8:
                    pecas.append((th, c + t / 2, lo, hi, t))
                    if lo - a >= FACE_MIN:
                        novos.append((a, lo))
                    if b - hi >= FACE_MIN:
                        novos.append((hi, b))
                else:
                    novos.append((a, b))
            livre = novos
            if not livre:
                break
    return pecas


def paredes_de_textura(P, linhas, segs, pecas, cel=0.25):
    """Wall pieces found by their crosshatching: two drawn lines a wall's width apart with lines crossing between them
    in both diagonal directions (and the wall mask there). A wall whose face the mask cannot see — a washbasin, a
    toilet or a counter drawn against it fills the mask on both sides — is still found (Vila Real 2026-12-14: the
    entrance I.S. walls). Single 45° hatching counts too, dense and over at least 0,5 m (Fernão Ferro 2026-12-17: a
    facade whose face merged with a dimension line and the decking beside it); decks and paving are hatched along
    their boards, not at 45°, and are too wide to stay in the mask. [(theta, c_mid, s0, s1, esp)]."""
    diag = {}
    for x0, y0, x1, y1 in segs:
        dx, dy = x1 - x0, y1 - y0
        L_ = math.hypot(dx, dy)
        if L_ < 0.03 or L_ > 0.8:
            continue
        diag.setdefault((int((x0 + x1) / 2 / cel), int((y0 + y1) / 2 / cel)), []).append((x0, y0, x1, y1))
    if not diag:
        return []
    out = []
    # only along the directions the walls found by their faces already follow (most of the length)
    comp = {}
    for p_ in pecas:
        comp[round(p_[0] / ANG_TOL)] = comp.get(round(p_[0] / ANG_TOL), 0.0) + p_[3] - p_[2]
    total = sum(comp.values())
    dirs = {k for k, v in comp.items() if v >= 0.1 * total}
    por_th = {}
    for th, c, ivs in linhas:
        if any(abs(round(th / ANG_TOL) - k) <= 1 for k in dirs):
            por_th.setdefault(round(th / ANG_TOL), []).append((c, ivs, th))
    for k, grupo in por_th.items():
        grupo.sort(key=lambda g: g[0])
        cs = [g[0] for g in grupo]
        for i, (c, ivs, th) in enumerate(grupo):
            j = bisect.bisect_left(cs, c + ESP[0] + 0.02)
            while j < len(grupo) and grupo[j][0] - c <= 0.32:
                c2, ivs2, _ = grupo[j]
                j += 1
                for a, b in ivs:
                    for a2, b2 in ivs2:
                        lo, hi = max(a, a2), min(b, b2)
                        if hi - lo < 0.25:
                            continue
                        for r0, r1, duplo in _cruzado(P, th, (c + c2) / 2, c2 - c, lo, hi, diag, cel):
                            if r1 - r0 >= (0.2 if duplo else 0.5) and P.cheio(th, (c + c2) / 2, c2 - c, r0, r1, 0.6):
                                out.append((th, (c + c2) / 2, r0, r1, c2 - c))
    return out


def _cruzado(P, th, c, esp, s0, s1, diag, cel):
    """Runs of [s0, s1] where the band (th, c, esp) is crossed by diagonals in both directions (crosshatching)."""
    u, n = (math.cos(th), math.sin(th)), (-math.sin(th), math.cos(th))
    lim = esp / 2 - 0.01
    if lim <= 0.02:
        return []
    pts = [P.ponto(th, c + sg * esp / 2, s) for sg in (-1, 1) for s in (s0, s1)]
    xs, ys = [q[0] for q in pts], [q[1] for q in pts]
    nb = int((s1 - s0) / 0.05) + 1
    mais, menos = [0] * nb, [0] * nb
    for gx in range(int(min(xs) / cel) - 1, int(max(xs) / cel) + 2):
        for gy in range(int(min(ys) / cel) - 1, int(max(ys) / cel) + 2):
            for x0, y0, x1, y1 in diag.get((gx, gy), ()):
                a, b = (x0 - P.cx, y0 - P.cy), (x1 - P.cx, y1 - P.cy)
                sa, sb = a[0] * u[0] + a[1] * u[1], b[0] * u[0] + b[1] * u[1]
                ca, cb = a[0] * n[0] + a[1] * n[1] - c, b[0] * n[0] + b[1] * n[1] - c
                ds, dc = sb - sa, cb - ca
                ang = math.degrees(math.atan2(abs(dc), abs(ds)))
                if not (20 <= ang <= 70) or max(ca, cb) < -lim or min(ca, cb) > lim:
                    continue
                t0, t1 = 0.0, 1.0
                ta, tb = (-lim - ca) / dc, (lim - ca) / dc
                t0, t1 = max(t0, min(ta, tb)), min(t1, max(ta, tb))
                if t1 <= t0:
                    continue
                m = sa + ds * (t0 + t1) / 2
                if not (s0 <= m <= s1):
                    continue
                conta = mais if ds * dc > 0 else menos
                conta[min(nb - 1, int((m - s0) / 0.05))] += 1
    out = []
    for duplo in (True, False):
        runs = []
        for i in range(nb):
            if duplo:   # crosshatching: each direction seen within 10 cm (its lines are a few cm apart)
                ok = any(mais[max(0, i - 1):i + 2]) and any(menos[max(0, i - 1):i + 2])
            else:       # single 45° hatching, the commonest wall poché (Fernão Ferro 2026-12-17): one direction, dense
                ok = any(mais[max(0, i - 2):i + 3]) or any(menos[max(0, i - 2):i + 3])
            if not ok:
                continue
            a, b = s0 + i * 0.05, min(s1, s0 + (i + 1) * 0.05)
            if runs and a <= runs[-1][1] + 0.06:
                runs[-1][1] = b
            else:
                runs.append([a, b])
        if duplo and runs:
            return [(a, b, True) for a, b in runs]
        out = [(a, b, False) for a, b in runs]
    return out


def juntar(P, pecas):
    """Collinear pieces of the same thickness joined (across junctions the mask fills); gaps kept for openings.
    Returns walls [{"th", "c", "esp", "trocos": [(s0, s1)]}] sorted by length."""
    pecas = sorted(pecas, key=lambda p: (round(p[0] / ANG_TOL), p[1]))
    grupos = []
    for p in pecas:
        for g in grupos:
            if abs(g["th"] - p[0]) <= ANG_TOL and abs(g["c"] - p[1]) <= 0.025 and abs(g["esp"] - p[4]) <= 0.03:
                g["pp"].append(p)
                break
        else:
            grupos.append({"th": p[0], "c": p[1], "esp": p[4], "pp": [p]})
    out = []
    for g in grupos:
        tot = sum(p[3] - p[2] for p in g["pp"])
        g["c"] = sum(p[1] * (p[3] - p[2]) for p in g["pp"]) / tot
        g["esp"] = sum(p[4] * (p[3] - p[2]) for p in g["pp"]) / tot
        iv = sorted((p[2], p[3]) for p in g["pp"])
        trocos = []
        for a, b in iv:
            if trocos and a <= trocos[-1][1] + 0.02:
                trocos[-1] = (trocos[-1][0], max(trocos[-1][1], b))
                continue
            if trocos and P.cheio(g["th"], g["c"], g["esp"], trocos[-1][1], a):
                # a gap the mask fills across the whole thickness: a junction where another wall crosses
                trocos[-1] = (trocos[-1][0], max(trocos[-1][1], b))
                continue
            trocos.append((a, b))
        out.append({"th": g["th"], "c": g["c"], "esp": g["esp"], "trocos": trocos})
    return _camadas(_mesma_faixa(out))


def _camadas(ws, folga=0.04, esp_max=0.45):
    """A wall drawn as layers side by side (the structure and its insulation or cladding, each with its own hatch):
    two parallel readings whose faces touch (a gap up to 4 cm), along the same stretch (80 % of the longer, 1 m or
    more), are one wall as thick as both, solid where either layer is. Sobral 2026-12-17: a 0,25 m facade read as a
    0,15 m outer band and a 0,10 m inner one; the outer one was then dropped as a site wall and the house kept a
    0,10 m facade."""
    ws = list(ws)
    junto = True
    while junto:
        junto = False
        for w in ws:
            for o in ws:
                if o is w or abs(o["th"] - w["th"]) > ANG_TOL:
                    continue
                if not -0.01 <= abs(o["c"] - w["c"]) - (o["esp"] + w["esp"]) / 2 <= folga:
                    continue
                a0, a1 = w["trocos"][0][0], w["trocos"][-1][1]
                b0, b1 = o["trocos"][0][0], o["trocos"][-1][1]
                comum = min(a1, b1) - max(a0, b0)
                if comum < 1.0 or comum < 0.8 * max(a1 - a0, b1 - b0):
                    continue
                f0 = min(w["c"] - w["esp"] / 2, o["c"] - o["esp"] / 2)
                f1 = max(w["c"] + w["esp"] / 2, o["c"] + o["esp"] / 2)
                if f1 - f0 > esp_max:
                    continue
                trocos = []
                for x0, x1 in sorted(w["trocos"] + o["trocos"]):
                    if trocos and x0 <= trocos[-1][1] + 0.02:
                        trocos[-1] = (trocos[-1][0], max(trocos[-1][1], x1))
                    else:
                        trocos.append((x0, x1))
                w.update(c=(f0 + f1) / 2, esp=f1 - f0, trocos=trocos)
                ws.remove(o)
                junto = True
                break
            if junto:
                break
    return sorted(ws, key=lambda w: -sum(b - a for a, b in w["trocos"]))


def _mesma_faixa(ws):
    """Readings of one physical wall in the same band (a sill, a lining or a frame line moved a face) become one: the
    longest keeps its line and thickness and takes the others' length. A much thinner reading inside the band is
    glazing or a lining, not a wall of its own."""
    ws = sorted(ws, key=lambda w: -sum(b - a for a, b in w["trocos"]))
    aceites = []
    for w in ws:
        for A_ in aceites:
            if abs(w["th"] - A_["th"]) > ANG_TOL:
                continue
            sobre = (w["esp"] + A_["esp"]) / 2 - abs(w["c"] - A_["c"])
            if sobre < 0.02:
                continue
            ini, fim = A_["trocos"][0][0], A_["trocos"][-1][1]      # A's whole extent: a reading in its gap counts
            perto = any(min(b, fim) - max(a, ini) > -0.05 for a, b in w["trocos"])
            if not perto:
                continue
            if A_["esp"] < 0.6 * w["esp"] and sum(b - a for a, b in w["trocos"]) >= 1.0 and \
                    w["trocos"][0][0] <= ini + 0.1 and w["trocos"][-1][1] >= fim - 0.1:
                # the longer reading is the thin one and it lies between the pieces of a thick wall: glazing drawn as
                # thin outlines along a glazed side, read as a 10 cm wall that took the real wall's pieces in (a
                # synthetic glazed facade, 2026-12-17); the wall's own reading wins and the glazing is left as a gap.
                # A thick reading inside a thin wall's length (a wardrobe or a lining against it) does not (Fernão
                # Ferro: two bedroom walls got doors at both ends)
                A_["c"], A_["esp"], A_["trocos"] = w["c"], w["esp"], list(w["trocos"])
            elif w["esp"] >= 0.6 * A_["esp"]:
                iv = sorted(A_["trocos"] + w["trocos"])
                novo = []
                for a, b in iv:
                    if novo and a <= novo[-1][1] + 0.02:
                        novo[-1] = (novo[-1][0], max(novo[-1][1], b))
                    else:
                        novo.append((a, b))
                A_["trocos"] = novo
            break
        else:
            aceites.append(w)
    return aceites


# ============================================================================ 4. openings
class Pontos:
    """Every stroke of the drawing as points (dashes included, long lines every 5 cm) in a 0,25 m grid, plus the
    dots: fills smaller than 3 cm (a swing plotted as filled dots; Vila Real 2026-12-14, every door swing)."""

    def __init__(self, tracos, passo=0.05, cheios=()):
        self.g = {}
        vistos = set()
        for pts, _c in cheios:
            xs, ys = [q[0] for q in pts], [q[1] for q in pts]
            if not xs or max(xs) - min(xs) > 0.03 or max(ys) - min(ys) > 0.03:
                continue
            x, y = sum(xs) / len(xs), sum(ys) / len(ys)
            chave = (round(x, 3), round(y, 3))
            if chave in vistos:
                continue
            vistos.add(chave)
            self.g.setdefault((int(x // 0.25), int(y // 0.25)), []).append((x, y))
        for pts, _l, _c in tracos:
            for a, b in zip(pts, pts[1:]):
                L = math.hypot(b[0] - a[0], b[1] - a[1])
                n = max(1, int(L / passo))
                for i in range(n + 1):
                    x, y = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n
                    self.g.setdefault((int(x // 0.25), int(y // 0.25)), []).append((x, y))

    def perto(self, x, y, r):
        out = []
        for i in range(int((x - r) // 0.25), int((x + r) // 0.25) + 1):
            for j in range(int((y - r) // 0.25), int((y + r) // 0.25) + 1):
                out += self.g.get((i, j), [])
        return out


def _arco_em(pontos, jx, jy, r, contraste=3):
    """A swing of radius r drawn around (jx, jy): points on the circle (solid or dashed) spanning at least 40 degrees,
    clearly more than on the circles 12 cm inside and outside (floor stipple and hatching are everywhere)."""
    hw = max(0.025, 0.04 * r)
    anel, dentro, fora_, angs = 0, 0, 0, []
    for x, y in pontos.perto(jx, jy, r + 0.2):
        d = math.hypot(x - jx, y - jy)
        if abs(d - r) <= hw:
            anel += 1
            angs.append(math.atan2(y - jy, x - jx))
        elif abs(d - (r - 0.12)) <= hw:
            dentro += 1
        elif abs(d - (r + 0.12)) <= hw:
            fora_ += 1
    # 3x the rings beside it; 2x where the door is searched at a wall's end, the best swing kept (a swing plotted as
    # dots beside hatching or a counter; Vila Real 2026-12-14: 122 dots on the ring, 41 on the ring outside)
    if anel < 6 or anel < contraste * (max(dentro, fora_) + 1):
        return False
    angs.sort()
    # the largest empty angular gap; the swing covers the rest. A straight line passing at distance r (a dimension line, a facade
    # line beside a window) touches the ring over up to ~36 degrees: a swing must cover more.
    vaz = max([b - a for a, b in zip(angs, angs[1:])] + [angs[0] + 2 * math.pi - angs[-1]])
    return 2 * math.pi - vaz >= math.radians(50)


def _e_porta(P, pontos, folhas, th, c, esp, a, b):
    """A swing beside the opening [a, b] of a wall: an arc (solid or dashed) centred on one of the four jamb corners
    with the opening's width as radius (or half of it: double doors), or a straight leaf of that length leaving a jamb."""
    larg = b - a
    jambas = [P.ponto(th, c + sg * esp / 2, s) for s in (a, b) for sg in (-1, 1)]
    raios = ([larg] if larg <= 1.30 else []) + ([larg / 2] if 1.0 <= larg <= 2.0 else [])   # one leaf, or two
    # the opening's width is measured within a few cm (where a hatching stops): the swing a little smaller or larger
    rs = [r_ + dr for r_ in raios for dr in (0.0, -0.04, 0.04)]
    for jx, jy in jambas:
        for r in rs:
            if _arco_em(pontos, jx, jy, r):
                return True
    # only the quarter the leaf sweeps, from a jamb into the opening and away from the wall: the whole ring also
    # crosses the hatched wall beside the door, whose dense hatching hides a dotted swing; drawn all along the quarter
    # (Ribamar 2026-12-18: lines along and across the wall, 0–8° and 89°, read as a swing in an open passage)
    u = (math.cos(th), math.sin(th))
    nrm = (-u[1], u[0])
    for s, sg in ((a, 1), (b, -1)):
        for e in (-1, 1):
            jx, jy = P.ponto(th, c + e * esp / 2, s)
            for r in rs:
                if r <= 1.30 and _arco_quadrante(pontos, jx, jy, sg * u[0], sg * u[1], e * nrm[0], e * nrm[1], r,
                                                 cobertura=0.6):
                    return True
    for x0, y0, x1, y1 in folhas:
        L = math.hypot(x1 - x0, y1 - y0)
        if larg > 1.30 or not (0.6 * larg <= L <= 1.25 * larg):
            continue
        for jx, jy in jambas:
            if min(math.hypot(x0 - jx, y0 - jy), math.hypot(x1 - jx, y1 - jy)) <= 0.08:
                ang = abs(math.atan2(y1 - y0, x1 - x0) % math.pi - th % math.pi)
                ang = min(ang, math.pi - ang)
                if ang >= math.radians(20):
                    return True
    return False


def _linhas_de_vidro(linhas, th, c, esp, a, b, cobre=0.6):
    """How many lines run along the opening [a, b] strictly inside the wall's thickness (glazing, the window frame),
    each over `cobre` of it. The wall's faces do not count: they often run on across a door too (lintel, lining)."""
    n = 0
    for t2, c2, ivs in linhas:
        if abs(t2 - th) > ANG_TOL or abs(c2 - c) > esp / 2 - 0.03:
            continue
        if sum(max(0.0, min(b, s1) - max(a, s0)) for s0, s1 in ivs) >= cobre * (b - a):
            n += 1
    return n


def _e_janela(P, linhas, pecas_finas, th, c, esp, a, b):
    """Glazing inside the opening: "forte" for a thinner wall piece over half of it, or two lines along it strictly
    inside the wall's thickness (glazing, a window frame); "fraco" for two lines counting the wall's faces (a door's
    lintel or lining runs on across it too: Sobral, Gaia 2026-12-18); else False."""
    larg = b - a
    cob = 0.0
    for t2, c2, s0, s1, e2 in pecas_finas:
        if abs(t2 - th) <= ANG_TOL and abs(c2 - c) <= esp / 2 and e2 < 0.75 * esp:
            cob += max(0.0, min(b, s1) - max(a, s0))
    if cob >= 0.5 * larg or _linhas_de_vidro(linhas, th, c, esp, a, b) >= 2:
        return "forte"
    n = 0
    for t2, c2, ivs in linhas:
        if abs(t2 - th) > ANG_TOL or abs(c2 - c) > esp / 2 + 0.01:
            continue
        if sum(max(0.0, min(b, s1) - max(a, s0)) for s0, s1 in ivs) >= 0.7 * larg:
            n += 1
    return "fraco" if n >= 2 else False


def _cobertura_textura(P, w, segs, com_marcas=False):
    """Where a wall is drawn with texture (lines across it: hatching, insulation crosses, studs, poché triangles):
    [(s0, s1)] runs along it, [] for a wall drawn with faces only. com_marcas=True also returns the marks themselves
    ([(s0, s1)] of each diagonal inside the band), for where a run really ends (the runs are in 5 cm steps)."""
    th, c, esp = w["th"], w["c"], w["esp"]
    u, n = (math.cos(th), math.sin(th)), (-math.sin(th), math.cos(th))
    lim = esp / 2 - 0.02
    if lim <= 0.01:
        return ([], []) if com_marcas else []
    marcas, bordas = [], []
    for x0, y0, x1, y1 in segs:
        a = (x0 - P.cx, y0 - P.cy)
        b = (x1 - P.cx, y1 - P.cy)
        sa, sb = a[0] * u[0] + a[1] * u[1], b[0] * u[0] + b[1] * u[1]
        ca, cb = a[0] * n[0] + a[1] * n[1] - c, b[0] * n[0] + b[1] * n[1] - c
        if max(sa, sb) < w["s0"] or min(sa, sb) > w["s1"] or max(ca, cb) < -lim or min(ca, cb) > lim:
            continue
        ds, dc = sb - sa, cb - ca
        ang = math.degrees(math.atan2(abs(dc), abs(ds)))
        if not (20 <= ang <= 70):      # hatching, insulation crosses, poché triangles are diagonal; frames are square
            continue
        # the part inside the band
        t0, t1 = 0.0, 1.0
        if abs(dc) > 1e-12:
            ta, tb = (-lim - ca) / dc, (lim - ca) / dc
            t0, t1 = max(t0, min(ta, tb)), min(t1, max(ta, tb))
        if t1 <= t0:
            continue
        marcas.append((min(sa + ds * t0, sa + ds * t1), max(sa + ds * t0, sa + ds * t1)))
        if com_marcas:          # the same mark up to the faces: where the hatching meets a jamb
            e0, e1 = 0.0, 1.0
            if abs(dc) > 1e-12:
                ta, tb = (-esp / 2 - ca) / dc, (esp / 2 - ca) / dc
                e0, e1 = max(e0, min(ta, tb)), min(e1, max(ta, tb))
            bordas.append((min(sa + ds * e0, sa + ds * e1), max(sa + ds * e0, sa + ds * e1)))
    if not marcas:
        return ([], []) if com_marcas else []
    # 5 cm bins crossed by at least two diagonal marks: texture (a lone diagonal of a frame detail is not)
    b0 = w["s0"]
    nb = int((w["s1"] - b0) / 0.05) + 1
    conta = [0] * nb
    for a, b in marcas:
        for i in range(max(0, int((a - b0) / 0.05)), min(nb, int((b - b0) / 0.05) + 1)):
            conta[i] += 1
    cobertas = []
    for i, n_ in enumerate(conta):
        if n_ < 2:
            continue
        a, b = b0 + i * 0.05, b0 + (i + 1) * 0.05
        if cobertas and a <= cobertas[-1][1] + 0.08:     # hatching lines are a few cm apart
            cobertas[-1][1] = b
        else:
            cobertas.append([a, b])
    return (cobertas, bordas) if com_marcas else cobertas


def _bordas_textura(marcas, s0, s1, folga=0.08):
    """An opening [s0, s1] of a hatched wall moved to where the hatching really stops: the last mark ending near s0 and
    the first starting near s1 (within `folga`). The hatching stops at the jambs; the texture runs, in 5 cm steps, read
    a window up to 10 cm too wide or narrow (synthetic 0,40 m window read as 0,50; Sobral 2026-12-18: a 0,40 m
    bathroom window read as 0,35 and dropped, the 0,95 south windows read as 0,90)."""
    esq = [m[1] for m in marcas if m[0] < s0 - 0.01 and abs(m[1] - s0) <= folga]
    dir_ = [m[0] for m in marcas if m[1] > s1 + 0.01 and abs(m[0] - s1) <= folga]
    a = max(esq) if esq else s0
    b = min(dir_) if dir_ else s1
    return (a, b) if b - a >= 0.25 else (s0, s1)


def _vaos_por_textura(P, w, segs, pontos, folhas, linhas=()):
    """Openings inside a wall the mask shows as solid: where a wall drawn WITH texture (hatching, insulation crosses,
    studs, poché triangles: lines across the wall) has 0,40–3,60 m with only lines along it (frames, glazing).
    Nothing is said for walls drawn without texture (two faces only)."""
    cobertas, marcas = _cobertura_textura(P, w, segs, com_marcas=True)
    if not cobertas:
        return []
    tot = sum(min(b, w["s1"]) - max(a, w["s0"]) for a, b in cobertas)
    # a quarter is enough: a facade with big windows is mostly glazing (Vila Real 2026-12-10: a bedroom wall with
    # 2,5 + 1,0 m windows had 2,0 m of hatching in 5,5 m and lost both windows at 50 %)
    if tot < 0.25 * (w["s1"] - w["s0"]) or len(cobertas) < 2:
        return []
    w["textura"] = [(a, b) for a, b in cobertas if b - a >= 0.15]   # where the wall is surely solid
    w["marcas"] = marcas
    out = []
    for (a0, a1), (b0, b1) in zip(cobertas, cobertas[1:]):
        if b0 - a1 > VAO[1] or a1 < w["s0"] or b0 > w["s1"]:
            continue
        a1, b0 = _bordas_textura(marcas, a1, b0)       # between the jambs
        if b0 - a1 < 0.30 or P.poche(w["th"], w["c"], w["esp"], a1, b0):
            continue
        tipo = _tipo_vao_textura(P, w, linhas, pontos, folhas, a1, b0)
        # 0,30–0,40 m: a small window (a bathroom's), only with its glazing drawn
        if b0 - a1 >= VAO[0] - 0.01 or tipo == "janela":
            out.append({"s0": a1, "s1": b0, "tipo": tipo})
    return out


def _tipo_vao_textura(P, w, linhas, pontos, folhas, a, b):
    """A break in a textured wall: a window when two lines or more run along it inside the wall's thickness (glazing
    and frame: a window drawn closed), else a door when a swing leaves a jamb (even drawn faint and dotted), a sliding
    door when its leaves are drawn, a window with one line along it, else a passage. The wall's own faces often run
    on across an opening (lintel, ETICS lines), so they do not count."""
    th, c, esp = w["th"], w["c"], w["esp"]
    n = _linhas_de_vidro(linhas, th, c, esp, a, b)
    if n >= 2:                 # glazing drawn inside the wall: a window, even with its sashes' swings beside it
        return "janela"
    # a swing leaving a jamb: a door, though one line (its frame) runs along it (Gaia 2026-12-18: a door with a dotted
    # swing read as a window); a swing is surer than a strip of two close lines (a sliding leaf, or a door's frame)
    if _e_porta(P, pontos, folhas, th, c, esp, a, b):
        return "porta"
    if _e_correr(linhas, th, c, esp, a, b):
        return "correr"
    return "janela" if n else "vao"


def _e_correr(linhas, th, c, esp, a, b):
    """A sliding door or sliding glazing in the opening [a, b]: (1) leaves drawn inside the wall, lines along it
    at two offsets or more, each over part of the opening and together over nearly all of it; (2) one leaf drawn
    inside the wall from a jamb over 35–65 % of the opening (the other half fixed); or (3) a leaf parked beside the
    opening, a strip of two lines 1–8 cm apart about the opening's width, in the wall or along a face, that overlaps
    the opening or ends at a jamb (Vila Real 2026-12-14: the living room's sliding door, the wardrobes, the 2,45 m
    glass doors)."""
    larg = b - a
    dentro, todas = [], []
    for t2, c2, ivs in linhas:
        if abs(t2 - th) > ANG_TOL:
            continue
        d = abs(c2 - c)
        if d > esp / 2 + 0.15:
            continue
        for s0, s1 in ivs:
            todas.append((c2, s0, s1))
            cob = max(0.0, min(b, s1) - max(a, s0))
            if d <= esp / 2 - 0.02 and 0.25 * larg <= cob and s1 - s0 <= 0.85 * larg + 0.1:
                dentro.append((c2, max(a, s0), min(b, s1)))
    if len({round(x[0], 2) for x in dentro}) >= 2:
        iv = sorted((x[1], x[2]) for x in dentro)
        uni, fim = 0.0, a
        for s0, s1 in iv:
            if s1 > fim:
                uni += s1 - max(s0, fim)
                fim = s1
        if uni >= 0.85 * larg:
            return True
    for _c2, s0, s1 in dentro:
        if 0.35 * larg <= s1 - s0 <= 0.65 * larg and s1 - s0 >= 0.4 and min(abs(s0 - a), abs(s1 - b)) <= 0.1:
            return True
    for c1, s0, s1 in todas:
        L_ = s1 - s0
        if not (0.6 * larg <= L_ <= 1.3 * larg):
            continue
        if not (min(abs(s1 - a), abs(s0 - b)) <= 0.12 or min(b, s1) - max(a, s0) >= 0.3 * larg):
            continue
        for c2, t0, t1 in todas:
            if 0.01 <= abs(c2 - c1) <= 0.08 and min(s1, t1) - max(s0, t0) >= 0.8 * L_ and abs((t1 - t0) - L_) <= 0.2 * L_:
                return True
    return False


def _algo_no_vao(linhas, w, a, b, cobre=0.5):
    """A line along the gap [a, b] within the wall's band (the room boundary drawn across a passage, a threshold, a
    lintel, a frame) over at least half of it."""
    for t2, c2, ivs in linhas:
        if abs(t2 - w["th"]) <= ANG_TOL and abs(c2 - w["c"]) <= w["esp"] / 2 + 0.02:
            if sum(max(0.0, min(b, s1) - max(a, s0)) for s0, s1 in ivs) >= cobre * (b - a):
                return True
    return False


def _folhas(P, tracos, linhas):
    """Straight lines long enough to be a door leaf drawn open: strokes, and lines made of pieces (a leaf plotted as
    dashes)."""
    folhas = [s for s in _segmentos(tracos, []) if math.hypot(s[2] - s[0], s[3] - s[1]) >= VAO[0] * 0.6]
    for th, c, ivs in linhas:
        for s0, s1 in ivs:
            if s1 - s0 >= VAO[0] * 0.6:
                folhas.append((*P.ponto(th, c, s0), *P.ponto(th, c, s1)))
    return folhas


def vaos(P, paredes, linhas, tracos, pecas, cheios=()):
    """Openings between the pieces of each wall, and inside walls drawn with texture (see _vaos_por_textura)."""
    arcos = Pontos(tracos, cheios=cheios)
    folhas = _folhas(P, tracos, linhas)
    for w in paredes:
        tr = []
        for a, b in sorted(w["trocos"]):
            if tr and a <= tr[-1][1] + 0.02:
                tr[-1] = (tr[-1][0], max(tr[-1][1], b))
            else:
                tr.append((a, b))
        w["aberturas"] = []
        juntos = [list(tr[0])]
        for (a0, a1), (b0, b1) in zip(tr, tr[1:]):
            g = b0 - a1
            # the same wall measured with another thickness there (an extra lining line on one side): not an opening
            mesma = sum(max(0.0, min(b0, p[3]) - max(a1, p[2])) for p in pecas
                        if abs(p[0] - w["th"]) <= ANG_TOL and abs(p[1] - w["c"]) <= w["esp"] / 2 and p[4] >= 0.6 * w["esp"])
            if g < VAO[0] or mesma >= 0.7 * g or P.poche(w["th"], w["c"], w["esp"], a1, b0):
                # a short break, the same wall read with another thickness, or solid poché across the gap
                juntos[-1][1] = max(juntos[-1][1], b1)
            elif VAO[0] <= g <= VAO[1]:
                jan = _e_janela(P, linhas, pecas, w["th"], w["c"], w["esp"], a1, b0)
                # a window read only from lines that may be the wall's faces running on (lintel, lining) gives way to a
                # swing arc leaving a jamb (Sobral 2026-12-18: a door with a dashed swing read as a window); a straight
                # "leaf" line is not enough there (Ribamar: the patio's paving lines leaving a window's jamb)
                porta = jan != "forte" and _e_porta(P, arcos, () if jan else folhas, w["th"], w["c"], w["esp"], a1, b0)
                if not (jan or porta or _algo_no_vao(linhas, w, a1, b0)):
                    # nothing drawn in the gap: two walls in line across a room (or across a garden), not an opening
                    # (Vila Real 2026-12-10: the wardrobes' walls joined across the bathroom and across a courtyard)
                    juntos.append([b0, b1])
                    continue
                tipo = "porta" if porta else "janela" if jan else \
                    "correr" if _e_correr(linhas, w["th"], w["c"], w["esp"], a1, b0) else "vao"
                w["aberturas"].append({"s0": a1, "s1": b0, "tipo": tipo})
                juntos[-1][1] = b1
            else:
                juntos.append([b0, b1])
        # a wall cut in separate parts (gaps too big): each part a wall of its own
        w["trocos"] = [tuple(j) for j in juntos]
    segs = _segmentos(tracos, cheios)
    out = []
    for w in paredes:
        for a, b in w["trocos"]:
            ab = [o for o in w["aberturas"] if a - 1e-6 <= o["s0"] and o["s1"] <= b + 1e-6]
            nw = {"th": w["th"], "c": w["c"], "esp": w["esp"], "s0": a, "s1": b, "aberturas": ab}
            tex = _vaos_por_textura(P, nw, segs, arcos, folhas, linhas)
            # a gap between wall pieces across hatching is not an opening there: the hatching says where the wall is
            # (Vila Real 2026-12-10: a door, a 0,6 m pier and a 2,45 m window read as one 1,44 m opening)
            solido = nw.pop("textura", [])
            marcas = nw.pop("marcas", [])
            ab[:] = [x for x in ab if sum(max(0.0, min(x["s1"], t1) - max(x["s0"], t0)) for t0, t1 in solido) < 0.2]
            for x in ab:            # a gap between wall pieces in a hatched wall: its edges where the hatching stops
                x["s0"], x["s1"] = _bordas_textura(marcas, x["s0"], x["s1"])
            for o in tex:
                sob = [x for x in ab if min(o["s1"], x["s1"]) - max(o["s0"], x["s0"]) > 0]
                # a gap between pieces that sits inside a longer unhatched stretch is part of it: the mask closed
                # over the rest (sliding glazing drawn as thin leaves; Vila Real 2026-12-14, the 2,45 m glass door
                # read as a 0,64 m window)
                if sob and all(o["s0"] - 0.05 <= x["s0"] and x["s1"] <= o["s1"] + 0.05 for x in sob) and \
                        (o["s1"] - o["s0"]) >= 1.5 * sum(x["s1"] - x["s0"] for x in sob):
                    for x in sob:
                        ab.remove(x)
                    sob = []
                if not sob:
                    ab.append(o)
            ab.sort(key=lambda o: o["s0"])
            out.append(nw)
    return out


# ============================================================================ 5. outside, exterior walls, rooms
def _poligono_parede(P, w, s0, s1, mais=0.0):
    u, n = (math.cos(w["th"]), math.sin(w["th"])), (-math.sin(w["th"]), math.cos(w["th"]))
    e = w["esp"] / 2 + mais
    pts = []
    for s, sg in ((s0, -1), (s1, -1), (s1, 1), (s0, 1)):
        x, y = P.ponto(w["th"], w["c"] + sg * e, s)
        pts.append((x / RES, y / RES))
    return pts


def _manchas(paths, regiao, escala, S):
    """Big areas of one fill colour (terrain, lawn, paving, a coloured floor), as masks: the fills merged per colour
    (DWFx splits a fill into triangles, often open figures, which a fill closes: Vila Real's garden 2026-12-10), parts
    of at least 2 m² that are not thin bands (walls' poché)."""
    x0, y0, x1, y1 = regiao
    k = escala / 1000.0
    por_cor = {}
    for p in paths:
        cor = (p.get("fill") or "").upper()
        if not cor or cor in ("#FFFFFF", "#FFF"):
            continue
        for sp, _cl in p["subs"]:
            if len(sp) < 3 or max(x for x, _ in sp) < x0 or min(x for x, _ in sp) > x1 \
                    or max(y for _, y in sp) < y0 or min(y for _, y in sp) > y1:
                continue
            pts = [((x - x0) * k, (y - y0) * k) for x, y in sp]
            if _area(pts + [pts[0]]) < 0.01:
                continue
            por_cor.setdefault(cor, Mascara(S.w, S.h)).poligono([(x / RES, y / RES) for x, y in pts])
    out = []
    for M in por_cor.values():
        M = M.abrir(int(0.25 / RES))              # bands thinner than 0,5 m (walls' poché, kerbs) are left out
        for c in M.componentes(area_min=int(2.0 / RES / RES)):
            out.append(Mascara(S.w, S.h, [c["linhas"].get(y, 0) for y in range(S.h)]))
    return out


def fora_e_divisoes(P, paredes):
    """Bridge the openings, flood the outside from the border; exterior side of each wall; rooms >= 1 m²."""
    C = Mascara(P.S.w, P.S.h)
    for w in paredes:
        C.poligono(_poligono_parede(P, w, w["s0"], w["s1"], 0.5 * RES))
    # the walls, plus the solid ink close to them (a wall piece the faces missed); solid ink farther out — a site
    # drawn around the house: paths, parking hatch, terrain bands — does not wall the outside off (Vila Real
    # 2026-12-10: a patio closed by the site's bands became a 70 m² "room" and the facade walls interior ones)
    # (a pattern's end bands — the last deck board — are not: Fernão Ferro 2026-12-17, the decking walled a facade in)
    pontas = getattr(P.S, "pontas", None)
    tinta = P.S.menos(pontas) if pontas is not None else P.S
    C = C.ou(tinta.e(C.dilatar(int(PERTO_PAREDE / RES))))
    livre = C.inverso()
    # the outside is flooded on the walls CLOSED by 1 m: an opening not recognised (an entrance, a glazed wall) does not
    # let it run into the house; the rooms are then taken on the walls as drawn
    R = int(1.0 / RES)
    m = R + 2                    # an empty margin, or the closing's erosion would eat the walls near the border
    largo = Mascara(C.w + 2 * m, C.h + 2 * m, [0] * m + [b << m for b in C.r] + [0] * m)
    fechado = largo.fechar(R).inverso()
    fora_l = fechado.preencher({0: fechado.r[0]})
    fora = Mascara(C.w, C.h, [(fora_l.get(y + m, 0) >> m) & C.cheia for y in range(C.h)])
    # a fill mostly outside (the garden, the terrain) is outside all of it: a courtyard cut into the house narrower than
    # the 1 m closing is not a room (Vila Real 2026-12-10: the bathroom's courtyard became a room)
    for M in getattr(P, "manchas", ()):
        # touching the outside directly, not through a wall (a floor's colour stops at the walls)
        if M.dilatar(5).menos(C).e(fora).contar() >= 100:
            fora = fora.ou(M.menos(C))
    for w in paredes:
        votos = {1: 0, -1: 0}
        n = 0
        # a wall that is all glazing votes across its openings
        cheia = any(o["s0"] - 0.05 > w["s0"] + 0.1 or o["s1"] + 0.05 < w["s1"] - 0.1 for o in w["aberturas"]) or \
            not w["aberturas"]
        s = w["s0"] + 0.1
        while s <= w["s1"] - 0.1:
            if not cheia or not any(o["s0"] - 0.05 <= s <= o["s1"] + 0.05 for o in w["aberturas"]):
                n += 1
                for sg in (1, -1):
                    # just past the face, or past the lines drawn against it (render, ETICS, a sill) up to 0,40 m out
                    votos[sg] += any(P.em(*P.ponto(w["th"], w["c"] + sg * (w["esp"] / 2 + d), s), fora)
                                     for d in (4 * RES, 10 * RES, 20 * RES))
            s += 0.1
        lado = 0
        if n:
            for sg in (1, -1):
                if votos[sg] >= 0.5 * n and votos[-sg] < 0.5 * n:
                    lado = sg
        w["lado_exterior"] = lado
        w["exterior"] = bool(lado)
    dentro = livre.menos(fora)
    divisoes = []
    salas = Mascara(C.w, C.h)
    for c in dentro.componentes(area_min=int(1.0 / RES / RES)):
        # a room has a wall between it and the outside; a small pocket the 1 m closing cut off touches the outside
        # directly (a big room behind an opening not recognised does too, and stays)
        if c["area"] * RES * RES < 3.0 and any(_dilatar_esparso({y: b}, 1, C.w).get(yy, 0) & fora.r[yy]
               for y, b in c["linhas"].items() for yy in (y - 1, y, y + 1) if 0 <= yy < C.h):
            continue
        if c["area"] * RES * RES <= 150:
            for y, b in c["linhas"].items():
                salas.r[y] |= b
        sx = sy = 0
        for y, b in c["linhas"].items():
            n = b.bit_count()
            sy += y * n
            bb, x = b, 0
            while bb:
                low = bb & -bb
                sx += low.bit_length() - 1
                bb ^= low
        divisoes.append({"area": round(c["area"] * RES * RES, 2),
                         "centro": [round(sx / c["area"] * RES, 3), round(sy / c["area"] * RES, 3)]})
    P.salas = salas
    return fora, sorted(divisoes, key=lambda d: -d["area"])


def vidros_finos(P, ps, linhas):
    """An outside wall thinner than 15 cm with three lines or more along it over most of its length is glazing (panes
    or frames drawn as thin outlines), not a wall: it takes the outside walls' usual thickness and its length becomes
    glazing (see _envidracar), flagged for the review (a synthetic glazed side, 2026-12-17)."""
    grossas = sorted(w["esp"] for w in ps if w.get("exterior") and w["esp"] >= 0.15)
    if not grossas:
        return ps
    esp = grossas[len(grossas) // 2]
    for w in list(ps):
        if not w.get("exterior") or w["esp"] >= 0.15 or w["aberturas"] or w["s1"] - w["s0"] < 1.0:
            continue
        cob = []
        for t2, c2, ivs in linhas:
            if abs(t2 - w["th"]) <= ANG_TOL and abs(c2 - w["c"]) <= w["esp"] / 2 + 0.03:
                v = sum(max(0.0, min(w["s1"], s1) - max(w["s0"], s0)) for s0, s1 in ivs)
                if v >= 0.7 * (w["s1"] - w["s0"]):
                    cob.append(round(c2, 2))
        if len(set(cob)) < 3:
            continue
        w["esp"] = esp
        a, b = w["s0"], w["s1"]
        for q in ps:
            if q is w:
                continue
            for fim in ("s0", "s1"):
                r = _cruza(P, w, q, fim, folga=0.1)
                if r is not None and abs(r[0]) <= q["esp"] / 2 + 0.1:
                    if fim == "s0":
                        a = max(a, r[1] + q["esp"] / 2)
                    else:
                        b = min(b, r[1] - q["esp"] / 2)
        if b - a >= VAO[0]:
            ps = _envidracar(P, ps, w, a, b)
    return ps


def aparar_pontas(P, ps, minimo=1.0):
    """A wall carried on past its last junction with no room on either side (a boundary wall drawn on from the house's
    facade, a fence, a retaining wall) is cut at that junction (Gaia 2026-12-17: the south facade ran on as the plot
    wall along the garage and the house read 26,7 m long instead of 18,2)."""
    salas = getattr(P, "salas", None)
    if salas is None:
        return ps
    for w in ps:
        juntas = []
        for q in ps:
            if q is w:
                continue
            for fim in ("s0", "s1"):
                r = _cruza(P, q, w, fim, folga=0.0)
                if r is not None and -w["esp"] / 2 - 0.1 <= r[0] <= w["esp"] / 2 + 0.1:
                    x, y = P.ponto(q["th"], q["c"], q[fim])
                    s_ = math.cos(w["th"]) * (x - P.cx) + math.sin(w["th"]) * (y - P.cy)
                    juntas.append((s_, q["esp"]))
            # crossing right through
            d = abs((q["th"] - w["th"]) % math.pi - math.pi / 2)
            if d <= math.radians(3):
                for fim in ("s0", "s1"):
                    r = _cruza(P, w, q, fim, folga=0.0)
                    if r is not None and r[0] < 0 and w["s0"] < r[1] < w["s1"]:
                        juntas.append((r[1], q["esp"]))
        juntas = [j for j in juntas if w["s0"] + 0.05 < j[0] < w["s1"] - 0.05]
        if not juntas:
            continue
        for fim in ("s0", "s1"):
            sg = 1 if fim == "s0" else -1           # inward
            j = min(juntas, key=lambda t: sg * (t[0] - w[fim]))
            corte = j[0]
            lo, hi = sorted((w[fim], corte - sg * j[1] / 2))
            if hi - lo < minimo:
                continue
            n = n_ok = 0
            s_ = lo + 0.05
            while s_ <= hi - 0.05:
                n += 1
                n_ok += any(P.em(*P.ponto(w["th"], w["c"] + sg2 * (w["esp"] / 2 + 4 * RES), s_), salas) for sg2 in (1, -1))
                s_ += 0.1
            if n and n_ok / n < 0.1:
                w[fim] = corte
                w["aberturas"] = [o for o in w["aberturas"] if o["s1"] > min(w["s0"], w["s1"]) and o["s0"] < max(w["s0"], w["s1"])]
    return ps


def junto_a_divisoes(P, paredes):
    """The walls with a room (<= 150 m²) on at least one side: the house, without the site's walls and fences."""
    out = []
    for w in paredes:
        n = n_ok = 0
        s = w["s0"] + 0.05
        while s <= w["s1"] - 0.05:
            n += 1
            for sg in (1, -1):
                x, y = P.ponto(w["th"], w["c"] + sg * (w["esp"] / 2 + 4 * RES), s)
                if P.em(x, y, P.salas):
                    n_ok += 1
                    break
            s += 0.1
        if n and n_ok / n >= 0.3:
            out.append(w)
    return out


# ============================================================================ 6. one region at one scale
def analisar(paths, regiao, escala):
    """The plan of one sheet region at one scale (1:escala), or None. See the module docstring for the output."""
    tracos, cheios = primitivas(paths, regiao, escala)
    if not tracos and not cheios:
        return None
    k = escala / 1000.0
    L, H = (regiao[2] - regiao[0]) * k, (regiao[3] - regiao[1]) * k
    if max(L, H) / RES > 4000:
        return None
    tinta = imagem(tracos, cheios, L, H)
    S = mascara_paredes(tinta)
    cx, cy = L / 2, H / 2
    P = Plano(S, cx, cy)
    P.poche_m = getattr(tinta, "poche", None)
    P.manchas = _manchas(paths, regiao, escala, S)
    linhas = linhas_retas(_segmentos(tracos, cheios), cx, cy)
    fs = faces(P, linhas)
    pecas = paredes_de_faces(P, fs)
    segs_ = _segmentos(tracos, cheios)
    pecas += paredes_de_textura(P, linhas, segs_, pecas)
    if not pecas:
        return None
    ps = vaos(P, juntar(P, pecas), linhas, tracos, pecas, cheios)
    ps = _rede_principal(P, sem_pontas_de_listras(P, estender(P, ps), segs_), linhas)
    if len(ps) < 3:
        return None
    ps = tipos_finais(P, ate_a_parede(P, sem_sobrepor(ps), linhas, tracos, cheios), linhas, tracos, cheios)
    ps = panos_envidracados(P, vaos_sem_parede_entre(P, ps, segs_, linhas), linhas)
    fora, divisoes = fora_e_divisoes(P, ps)
    reais = sem_textura_fora(P, ps, _segmentos(tracos, cheios))
    if 3 <= len(reais) < len(ps):
        ps = reais
        fora, divisoes = fora_e_divisoes(P, ps)
    casa = junto_a_divisoes(P, ps)
    if 3 <= len(casa) < len(ps):          # walls of the site (fences, retaining walls, decking) left out
        ps = casa
        fora, divisoes = fora_e_divisoes(P, ps)
    antes = [(w["s0"], w["s1"], w["esp"]) for w in ps]
    ps = vidros_finos(P, aparar_pontas(P, ps), linhas)
    if antes != [(w["s0"], w["s1"], w["esp"]) for w in ps]:
        fora, divisoes = fora_e_divisoes(P, ps)
    partidas = partir_por_lado(P, ps, fora)
    if len(partidas) > len(ps):
        ps = partidas
        fora, divisoes = fora_e_divisoes(P, ps)
    return _documento(P, ps, divisoes, regiao, escala, L, H)


def _cruza(P, w, q, fim, folga=0.05):
    """Where wall q's centre line crosses wall w's axis beyond w's end `fim` ("s0" or "s1"): (distance from the end,
    s on w's axis) or None. Only for q at right angles to w, crossing within q's length (give or take `folga`)."""
    d = abs((q["th"] - w["th"]) % math.pi - math.pi / 2)
    if d > math.radians(3):
        return None
    sg = 1 if fim == "s1" else -1
    ex, ey = P.ponto(w["th"], w["c"], w[fim])
    u = (math.cos(w["th"]) * sg, math.sin(w["th"]) * sg)
    nq = (-math.sin(q["th"]), math.cos(q["th"]))
    uq = (math.cos(q["th"]), math.sin(q["th"]))
    den = nq[0] * u[0] + nq[1] * u[1]
    if abs(den) < 1e-6:
        return None
    t = (q["c"] - (nq[0] * (ex - P.cx) + nq[1] * (ey - P.cy))) / den
    ix, iy = ex + u[0] * t, ey + u[1] * t
    sq = uq[0] * (ix - P.cx) + uq[1] * (iy - P.cy)
    if not (q["s0"] - folga <= sq <= q["s1"] + folga):
        return None
    return t, w[fim] + sg * t


def _arco_quadrante(pontos, jx, jy, ux, uy, nx, ny, r, cobertura=0.0):
    """Points of a door swing of radius r hinged at (jx, jy): on the quarter circle from the wall direction (ux, uy)
    to the room side (nx, ny). Returns the ring's count when it stands out (2x the quarter rings 12 cm inside and
    outside, at least 8 points, spread over 50 degrees or more), else 0. Looking only at the quarter the leaf sweeps
    keeps a washbasin or a counter beside the door out of the count (Vila Real 2026-12-14, the bathroom door).
    cobertura: the share of the 10° steps between the first and last point that must hold one (a swing is drawn all
    along; lines crossing the ring give a few clusters)."""
    hw = max(0.025, 0.04 * r)
    anel, dentro, fora_, angs = 0, 0, 0, []
    for x, y in pontos.perto(jx, jy, r + 0.2):
        dx, dy = x - jx, y - jy
        a_, b_ = dx * ux + dy * uy, dx * nx + dy * ny
        if a_ < -0.02 or b_ < -0.02:
            continue
        d = math.hypot(dx, dy)
        if abs(d - r) <= hw:
            anel += 1
            angs.append(math.atan2(b_, a_))
        elif abs(d - (r - 0.12)) <= hw:
            dentro += 1
        elif abs(d - (r + 0.12)) <= hw:
            fora_ += 1
    if anel < 8 or anel < 2 * (max(dentro, fora_) + 1) or max(angs) - min(angs) < math.radians(50):
        return 0
    if cobertura:
        passo = math.radians(10)
        n = int((max(angs) - min(angs)) / passo) + 1
        if len({int((g - min(angs)) / passo) for g in angs}) < cobertura * n:
            return 0
    return anel


def _porta_no_vao(P, arcos, w, a, b, pilar=0.30):
    """The door in the gap [a, b] of wall w (either order): a swing hinged on a face of the wall within 30 cm of
    either end of the gap (a pier the junction hid), the leaf as wide as the swing's radius and inside the gap.
    (s0, s1) of the door, or None."""
    lo, hi = min(a, b), max(a, b)
    u = (math.cos(w["th"]), math.sin(w["th"]))
    n = (-u[1], u[0])
    melhor = None
    for lado in (lo, hi):
        sg = 1 if lado == lo else -1
        d = 0.0
        while d <= pilar + 1e-9:
            j0 = lado + sg * d
            # the swing may reach a little past the far jamb (the leaf covers the frame's rebate)
            r = min(1.30, hi - lo - d + 0.08)
            while r >= VAO[0] + 0.15:
                for e in (-1, 1):
                    jx, jy = P.ponto(w["th"], w["c"] + e * w["esp"] / 2, j0)
                    k = _arco_quadrante(arcos, jx, jy, sg * u[0], sg * u[1], e * n[0], e * n[1], r)
                    if k and (melhor is None or k > melhor[0]):
                        melhor = (k, max(lo, min(j0, j0 + sg * r)), min(hi, max(j0, j0 + sg * r)))
                r -= 0.02
            d += 0.02
    return melhor and (melhor[1], melhor[2])


def ate_a_parede(P, ps, linhas, tracos, cheios=()):
    """A wall that stops 0,4 to 1,45 m short of the wall across its end, with nothing of its own in between, reaches
    it through an opening: a door when a swing or a leaf is drawn there, else a passage (a doorless opening, flagged
    for the review). The short pier between a door and the wall it meets is often lost to the junction, and the door
    with it (Vila Real 2026-12-14: the office, both bedrooms, the entrance I.S., the wardrobes' passages)."""
    arcos = Pontos(tracos, cheios=cheios)
    folhas = _folhas(P, tracos, linhas)
    for w in ps:
        for fim in ("s0", "s1"):
            sg = 1 if fim == "s1" else -1
            # already against a wall at this end
            if any(r is not None and r[0] <= q["esp"] / 2 + 0.06 and r[0] >= -q["esp"] / 2 - 0.06
                   for q in ps if q is not w for r in [_cruza(P, w, q, fim)]):
                continue
            alvo = None
            for q in ps:
                if q is w:
                    continue
                r = _cruza(P, w, q, fim)
                if r and 0 < r[0] and (alvo is None or r[0] < alvo[0][0]):
                    alvo = (r, q)
            if alvo is None:
                continue
            (t, s_eixo), q = alvo
            g = t - q["esp"] / 2
            if not (VAO[0] - 0.05 <= g <= 1.45):
                continue
            # nothing of another wall in line in the gap (that is vaos()' business)
            if any(abs(o["c"] - w["c"]) <= w["esp"] / 2 and abs(o["th"] - w["th"]) <= ANG_TOL and o is not w and
                   min(o["s1"], max(w[fim], w[fim] + sg * g)) > max(o["s0"], min(w[fim], w[fim] + sg * g)) for o in ps):
                continue
            a = w[fim]
            b_ = a + sg * g              # the face of the wall across
            porta = _porta_no_vao(P, arcos, w, a, b_)
            lo, hi = min(a, b_), max(a, b_)
            if porta is not None:
                (lo, hi), tipo = porta, "porta"
            elif _e_correr(linhas, w["th"], w["c"], w["esp"], lo, hi):
                tipo = "correr"
            elif _e_porta(P, arcos, folhas, w["th"], w["c"], w["esp"], lo, hi):
                tipo = "porta"
            else:
                if g > 1.30:
                    continue
                tipo = "janela" if _e_janela(P, linhas, [], w["th"], w["c"], w["esp"], lo, hi) else "vao"
            w["aberturas"] = sorted(w["aberturas"] + [{"s0": lo, "s1": hi, "tipo": tipo}], key=lambda o: o["s0"])
            w[fim] = s_eixo
    return ps


def _linhas_no_vao(linhas, th, c, esp, a, b):
    """The lines along [a, b] within a wall's band: {offset: length over [a, b]}."""
    out = {}
    for t2, c2, ivs in linhas:
        if abs(t2 - th) > ANG_TOL or abs(c2 - c) > esp / 2 + 0.05:
            continue
        cob = sum(max(0.0, min(b, s1) - max(a, s0)) for s0, s1 in ivs)
        if cob > 0:
            out[round(c2, 2)] = out.get(round(c2, 2), 0.0) + cob
    return out


def _vidro_no_vao(linhas, w, a, b):
    """Glazing drawn along the gap [a, b] on wall w's centre line: lines within the wall's band that together cover 80 %
    of it, drawn twice over on average (the glass and its frame, two sliding panes, a pane drawn as a thin outline),
    and not a striped pattern carried on beside the band (deck boards, a hatch parallel to the facade)."""
    g = b - a
    iv, tot = [], 0.0
    lados = {1: set(), -1: set()}
    for t2, c2, ivs in linhas:
        if abs(t2 - w["th"]) > ANG_TOL:
            continue
        d = c2 - w["c"]
        cob = sum(max(0.0, min(b, s1) - max(a, s0)) for s0, s1 in ivs)
        if cob <= 0:
            continue
        if abs(d) <= w["esp"] / 2 + 0.05:
            tot += cob
            iv += [(max(a, s0), min(b, s1)) for s0, s1 in ivs if min(b, s1) > max(a, s0)]
        elif abs(d) <= w["esp"] / 2 + 0.6 and cob >= 0.5 * g:
            lados[1 if d > 0 else -1].add(round(d, 2))
    uni, ate = 0.0, a
    for s0, s1 in sorted(iv):
        if s1 > ate:
            uni += s1 - max(s0, ate)
            ate = s1
    return uni >= 0.8 * g and tot >= 1.6 * g and max(len(v) for v in lados.values()) < 3


def _pilar(q):
    """A short piece (a column, a mullion drawn solid, up to 1 m): not a wall that stops a glazed side."""
    return max(q["s1"] - q["s0"], q["esp"]) <= 1.0


def _pano(P, ps, w, fim, linhas, maximo=12.0, ignorar=(), minimo=VAO[0]):
    """The glazed gap past wall w's end `fim`: (s on w's axis where it meets the next wall, a, b, the wall met) or None.
    The wall across its way (or the next wall in line) is 0,4 to `maximo` m on, past any columns standing in the glazing,
    and glazing is drawn along the gap."""
    sg = 1 if fim == "s1" else -1
    outros = [q for q in ps if q is not w and not any(q is o for o in ignorar)]
    if any(r is not None and -q["esp"] / 2 - 0.06 <= r[0] <= q["esp"] / 2 + 0.06
           for q in outros for r in [_cruza(P, w, q, fim)]):
        return None                      # already against a wall at this end
    if any(_toca(P, q, P.ponto(w["th"], w["c"], w[fim] + sg * 0.1), 0.05) for q in outros):
        return None                      # another wall goes on from this end
    alvos = []                           # (distance, s on w's axis, the end's gap to the wall's face, the wall)
    for q in outros:
        r = _cruza(P, w, q, fim, folga=w["esp"] / 2 + 0.3)
        if r and r[0] > 0:
            alvos.append((r[0], r[1], r[0] - q["esp"] / 2, q))
        elif abs(q["th"] - w["th"]) <= ANG_TOL and abs(q["c"] - w["c"]) <= 0.1:
            d = (q["s0"] - w["s1"]) if sg > 0 else (w["s0"] - q["s1"])
            if d > 0:
                alvos.append((d, w[fim] + sg * d, d, q))
    alvos.sort(key=lambda t: t[0])
    # the first real wall on the way; the columns before it are passed (glazing either side of them), or are where the
    # glazing stops when there is none past them
    k = next((i for i, t in enumerate(alvos) if not _pilar(t[3])), len(alvos))
    for _t, s_eixo, g, q in alvos[k:k + 1] + alvos[:k][::-1]:
        if not (VAO[0] <= g <= maximo):
            continue
        a, b = sorted((w[fim], w[fim] + sg * g))
        if g < minimo or any(o is not q and not _pilar(o) and abs(o["th"] - w["th"]) <= ANG_TOL and
                             abs(o["c"] - w["c"]) < (o["esp"] + w["esp"]) / 2 + 0.05 and
                             min(o["s1"], b) - max(o["s0"], a) > 0.1 for o in outros):
            # a wall in line in the gap (vaos()' business), or one alongside it: the lines there are its faces and the
            # paving beside it, not glazing (Fernão Ferro 2026-12-17: a "sliding door" read along the south wall)
            continue
        if _vidro_no_vao(linhas, w, a, b):
            return s_eixo, a, b, q
    return None


def _canto_envidracado(P, ps, w, fim, linhas, maximo=12.0):
    """A glazed side that starts at the corner of wall w's end and runs square to it (a room glazed from one wall to
    the wall parallel to it: Ribamar 2026-12-17, the bedroom's west side): the new wall along the glass, whose outer face
    is w's end, as (wall, the wall met) or None."""
    sg = 1 if fim == "s1" else -1
    th2 = (w["th"] + math.pi / 2) % math.pi
    if th2 > math.pi - ANG_TOL / 2:
        th2 -= math.pi
    fx, fy = P.ponto(w["th"], w["c"], w[fim] - sg * w["esp"] / 2)
    n2 = (-math.sin(th2), math.cos(th2))
    u2 = (math.cos(th2), math.sin(th2))
    c2 = n2[0] * (fx - P.cx) + n2[1] * (fy - P.cy)
    s2 = u2[0] * (fx - P.cx) + u2[1] * (fy - P.cy)
    for fim2 in ("s1", "s0"):
        v = {"th": th2, "c": c2, "s0": s2, "s1": s2, "esp": w["esp"], "aberturas": []}
        # a glazed side from corner to corner is 1,45 m or more: a shorter gap between two corners is a door or a
        # passage (ate_a_parede) — Fernão Ferro 2026-12-17: a 0,8 m "window" across the entrance hall
        r = _pano(P, ps, v, fim2, linhas, maximo, ignorar=(w,), minimo=1.45)
        # from corner to corner: the wall met is parallel to w and ends there (not a deck's edge met halfway)
        if r is not None and abs(r[3]["th"] - w["th"]) <= ANG_TOL and \
                any(_toca(P, {**r[3], "s0": r[3][e], "s1": r[3][e]}, P.ponto(th2, c2, r[0]), r[3]["esp"] / 2 + 0.4)
                    for e in ("s0", "s1")):
            s_eixo, a, b, q = r
            v["s0"], v["s1"] = (s2, s_eixo) if fim2 == "s1" else (s_eixo, s2)
            return v, a, b, q
    return None


def _envidracar(P, ps, w, a, b):
    """Glazing over [a, b] of wall w as openings of at most VAO[1] (a 10 cm post between them), sliding doors from
    2 m, flagged for the review (the plan does not say which panes open); the columns standing in it stay solid and
    leave the wall list."""
    solidos, fora = [], []
    for o in ps:
        if o is w or not _pilar(o):
            continue
        r = None
        if abs(o["th"] - w["th"]) <= ANG_TOL and abs(o["c"] - w["c"]) <= w["esp"] / 2 + 0.1:
            r = (o["s0"], o["s1"])
        else:
            for fim_ in ("s0", "s1"):
                x = _cruza(P, o, w, fim_, folga=0.0)
                if x is not None and abs(x[0]) <= o["s1"] - o["s0"]:
                    q = P.ponto(o["th"], o["c"], o[fim_])
                    sq = math.cos(w["th"]) * (q[0] - P.cx) + math.sin(w["th"]) * (q[1] - P.cy)
                    r = (sq - o["esp"] / 2, sq + o["esp"] / 2)
                    break
        if r and min(b, r[1]) - max(a, r[0]) > 0:
            solidos.append((max(a, r[0]), min(b, r[1])))
            fora.append(o)
    livres, ate = [], a
    for s0, s1 in sorted(solidos) + [(b, b)]:
        if s0 - ate >= VAO[0]:
            livres.append((ate, s0))
        ate = max(ate, s1)
    for lo, hi in livres:
        g = hi - lo
        n = math.ceil((g + 0.1) / (VAO[1] + 0.1))
        larg = (g - 0.1 * (n - 1)) / n
        for k in range(n):
            s0 = lo + k * (larg + 0.1)
            w["aberturas"].append({"s0": s0, "s1": s0 + larg, "tipo": "correr" if larg >= 2.0 else "janela", "duvida": True})
    w["aberturas"].sort(key=lambda o: o["s0"])
    return [o for o in ps if not any(o is f for f in fora)]


def panos_envidracados(P, ps, linhas, maximo=12.0):
    """A facade that is all glass between two of the house's walls. The plan draws no wall there, only the glass
    (Ribamar 2026-12-17: the living room's 7 m glazed side onto the deck with a column in it, the 2,7 m glazing beside
    the fireplace, the bedroom's glazed west side: the outside ran into the rooms and the house's outline never closed).
    (1) A wall stops and glazing runs on along its centre line to a wall across its way or the next wall in line: the
    wall is carried on across the gap. (2) Glazing runs square to a wall from its end corner to another wall: a wall is
    added along the glass. Either way the glazing becomes openings (see _envidracar)."""
    for w in list(ps):
        if not any(w is o for o in ps):
            continue
        for fim in ("s0", "s1"):
            r = _pano(P, ps, w, fim, linhas, maximo)
            if r is None:
                continue
            s_eixo, a, b, _q = r
            w[fim] = s_eixo
            ps = _envidracar(P, ps, w, a, b)
    for w in list(ps):
        if not any(w is o for o in ps) or _pilar(w):
            continue
        for fim in ("s0", "s1"):
            r = _canto_envidracado(P, ps, w, fim, linhas, maximo)
            if r is None:
                continue
            v, a, b, _q = r
            ps = _envidracar(P, ps + [v], v, a, b)
    return ps


def tipos_finais(P, ps, linhas, tracos, cheios=()):
    """Openings still untyped (passages) looked at once more: a sliding leaf makes a sliding door, a swing (the
    best one, at the looser contrast) a door. Vila Real 2026-12-14: the bathroom door, the sliding doors."""
    arcos = Pontos(tracos, cheios=cheios)
    for w in ps:
        for o in w["aberturas"]:
            if o["tipo"] != "vao":
                continue
            if _e_correr(linhas, w["th"], w["c"], w["esp"], o["s0"], o["s1"]):
                o["tipo"] = "correr"
            elif o["s1"] - o["s0"] <= 1.30 and _porta_no_vao(P, arcos, w, o["s0"], o["s1"], pilar=0.06):
                o["tipo"] = "porta"
    return ps


def vaos_sem_parede_entre(P, ps, segs, linhas):
    """Two openings with an unhatched piece of at most 1,5 m between them, in a wall hatched elsewhere, are one: the
    leaves of a sliding door overlap in the middle and close into a band of the wall's width (Fernão Ferro 2026-12-17:
    a 4 m sliding door read as two windows with a wall between)."""
    for w in ps:
        ab = sorted(w["aberturas"], key=lambda o: o["s0"])
        if len(ab) < 2:
            continue
        tex = _cobertura_textura(P, w, segs)

        def coberto(a, b):
            return sum(max(0.0, min(b, y) - max(a, x)) for x, y in tex)
        solido = w["s1"] - w["s0"] - sum(o["s1"] - o["s0"] for o in ab)
        if solido <= 0 or coberto(w["s0"], w["s1"]) < 0.5 * solido:
            continue
        novo = [ab[0]]
        for o in ab[1:]:
            q = novo[-1]
            g = o["s0"] - q["s1"]
            if 0 < g <= 1.5 and coberto(q["s1"], o["s0"]) < 0.2 * g and o["s1"] - q["s0"] <= VAO[1] + 0.5:
                tipo = "correr" if _e_correr(linhas, w["th"], w["c"], w["esp"], q["s0"], o["s1"]) else q["tipo"]
                novo[-1] = {**q, "s1": o["s1"], "tipo": tipo}
            else:
                novo.append(o)
        w["aberturas"] = novo
    return ps


def sem_sobrepor(ps):
    """Two walls in line that overlap (a facade and the thinner inside wall that carries on from it, each read with
    its own thickness): the thinner one starts where the thicker one ends."""
    for w in ps:
        for o in ps:
            if o is w or abs(o["th"] - w["th"]) > ANG_TOL or abs(o["c"] - w["c"]) > max(o["esp"], w["esp"]) / 2:
                continue
            if w["esp"] >= o["esp"] - 0.02:
                continue        # w is the thinner one
            lo, hi = max(w["s0"], o["s0"]), min(w["s1"], o["s1"])
            if hi - lo <= 0.01:
                continue
            if w["s0"] < o["s0"] < w["s1"] <= o["s1"] + 0.01 and o["s0"] - w["s0"] > 0.3:
                w["s1"] = o["s0"]
            elif o["s0"] - 0.01 <= w["s0"] < o["s1"] < w["s1"] and w["s1"] - o["s1"] > 0.3:
                w["s0"] = o["s1"]
            w["aberturas"] = [x for x in w["aberturas"] if x["s0"] >= w["s0"] - 1e-6 and x["s1"] <= w["s1"] + 1e-6]
    return ps


def sem_pontas_de_listras(P, ps, segs):
    """A pattern's end band (the last deck board, the last slat, kept by sem_listras since a wall beside decking is one)
    read as a wall is dropped when it has no texture in a drawing whose walls are textured (Fernão Ferro 2026-12-17: the
    decking's outer edge was read as a facade with windows)."""
    pontas = getattr(P.S, "pontas", None)
    if pontas is None or len(ps) < 4:
        return ps
    cob = [sum(b - a for a, b in _cobertura_textura(P, w, segs)) / max(w["s1"] - w["s0"], 1e-6) for w in ps]
    total = sum(w["s1"] - w["s0"] for w in ps)
    if sum(w["s1"] - w["s0"] for w, c in zip(ps, cob) if c >= 0.5) < 0.5 * total:
        return ps
    out = []
    for w, c in zip(ps, cob):
        if c < 0.1:
            n = n_ok = 0
            s = w["s0"]
            while s <= w["s1"]:
                n += 1
                n_ok += P.em(*P.ponto(w["th"], w["c"], s), pontas)
                s += 0.05
            if n and n_ok / n >= 0.3:     # the pattern's end band need not run the whole length (Fernão Ferro: 45 %)
                continue
        out.append(w)
    return out if len(out) >= 3 else ps


def sem_textura_fora(P, ps, segs):
    """In a drawing whose walls are textured (hatched), an interior 'wall' with almost no texture is two lines that
    happen to be a wall's width apart: a dimension line beside a counter, a furniture edge (Vila Real 2026-12-10: one
    in the laundry). Left out; untextured drawings are left as they are."""
    cob = [sum(b - a for a, b in _cobertura_textura(P, w, segs)) for w in ps]
    # furniture on its own (a kitchen island, a counter, a sofa's back: Fernão Ferro 2026-12-17) in any drawing: an
    # inside "wall" without texture or openings that touches no other wall at either end
    ps_ = [w for w, c in zip(ps, cob) if w["exterior"] or w["aberturas"] or c >= 0.25 * (w["s1"] - w["s0"])
           or any(_toca(P, o, P.ponto(w["th"], w["c"], w["s0"])) for o in ps if o is not w)
           or any(_toca(P, o, P.ponto(w["th"], w["c"], w["s1"])) for o in ps if o is not w)
           or w["s1"] - w["s0"] < 0.6]
    if len(ps_) >= 3:
        cob = [c for w, c in zip(ps, cob) if w in ps_]
        ps = ps_
    # the length that can carry texture: openings (glazing, doors) are never hatched (Fernão Ferro 2026-12-17: its
    # 4 m glazed walls kept a hatched drawing under the 60 % and a kitchen counter stayed a wall)
    cheio = [max(w["s1"] - w["s0"] - sum(o["s1"] - o["s0"] for o in w["aberturas"]), 0.05) for w in ps]
    if not sum(cheio) or sum(cob) < 0.6 * sum(cheio):
        return ps
    return [w for w, c, L in zip(ps, cob, cheio) if w["exterior"] or c >= 0.25 * L]


def _toca(P, w, p, folga=0.30):
    """Whether point p (image metres) is within `folga` of wall w's band."""
    th = w["th"]
    ax, ay = p[0] - P.cx, p[1] - P.cy
    s = ax * math.cos(th) + ay * math.sin(th)
    c = -ax * math.sin(th) + ay * math.cos(th)
    ao_longo = max(w["s0"] - s, 0.0, s - w["s1"])
    atraves = max(abs(c - w["c"]) - w["esp"] / 2, 0.0)
    return math.hypot(ao_longo, atraves) <= folga


def partir_por_lado(P, ps, fora, minimo=0.6):
    """A wall that is a facade over part of its length and an inside wall over the rest (the wall between a wing and
    the room beside it) is cut where it changes, so each part gets its own side: one facade over the whole length
    left the wing out of the house's outline (Vila Real 2026-12-10, the laundry)."""
    out = []
    for w in ps:
        marcas = []
        s = w["s0"] + 0.05
        while s <= w["s1"] - 0.05:
            if any(o["s0"] - 0.05 <= s <= o["s1"] + 0.05 for o in w["aberturas"]):
                marcas.append((s, None))           # an opening: no say
            else:
                lados = [sg for sg in (1, -1) if any(P.em(*P.ponto(w["th"], w["c"] + sg * (w["esp"] / 2 + d), s), fora)
                                                     for d in (4 * RES, 10 * RES, 20 * RES))]
                # inside only where there is a room on both sides; anything else (a porch, a closed terrace) has no say
                salas = all(P.em(*P.ponto(w["th"], w["c"] + sg * (w["esp"] / 2 + 6 * RES), s), P.salas) for sg in (1, -1))
                marcas.append((s, lados[0] if len(lados) == 1 else (0 if salas and not lados else None)))
            s += 0.05
        # runs of the same side (openings take the side around them), short runs merged into their neighbours
        runs = []
        for s, v in marcas:
            if v is None:
                continue
            if runs and runs[-1][2] == v:
                runs[-1][1] = s
            else:
                runs.append([s, s, v])
        changed = True
        while changed and len(runs) > 1:
            changed = False
            for i, r in enumerate(runs):
                if r[1] - r[0] < minimo:
                    j = i - 1 if i and (i + 1 >= len(runs) or runs[i - 1][1] - runs[i - 1][0] >= runs[i + 1][1] - runs[i + 1][0]) else i + 1
                    runs[j][0], runs[j][1] = min(runs[j][0], r[0]), max(runs[j][1], r[1])
                    del runs[i]
                    k = 0
                    while k + 1 < len(runs):
                        if runs[k][2] == runs[k + 1][2]:
                            runs[k][1] = runs[k + 1][1]
                            del runs[k + 1]
                        else:
                            k += 1
                    changed = True
                    break
        if len(runs) < 2 or not any(r[2] for r in runs) or all(r[2] for r in runs):
            out.append(w)
            continue
        cortes = [(runs[i][1] + runs[i + 1][0]) / 2 for i in range(len(runs) - 1)]
        # the change happens where a wall meets this one: the cut goes on that wall's centre line when one crosses
        # within 0,5 m (a cut 0,3 m off left the laundry's inside wall running into the courtyard, Vila Real 2026-12-14)
        cruz = []
        for q in ps:
            if q is w or abs((q["th"] - w["th"]) % math.pi - math.pi / 2) > math.radians(3):
                continue
            nq, uq, u = (-math.sin(q["th"]), math.cos(q["th"])), (math.cos(q["th"]), math.sin(q["th"])), (math.cos(w["th"]), math.sin(w["th"]))
            ox, oy = P.ponto(w["th"], w["c"], 0.0)
            den = nq[0] * u[0] + nq[1] * u[1]
            if abs(den) < 1e-6:
                continue
            t = (q["c"] - (nq[0] * (ox - P.cx) + nq[1] * (oy - P.cy))) / den
            ix, iy = ox + u[0] * t, oy + u[1] * t
            if q["s0"] - 0.1 <= uq[0] * (ix - P.cx) + uq[1] * (iy - P.cy) <= q["s1"] + 0.1:
                cruz.append(t)
        cortes = [min(cruz, key=lambda t: abs(t - c)) if cruz and min(abs(t - c) for t in cruz) <= 0.5 else c for c in cortes]
        # never cut through an opening
        cortes = [next((o["s1"] if c - o["s0"] > o["s1"] - c else o["s0"]) for o in w["aberturas"]
                       if o["s0"] < c < o["s1"]) if any(o["s0"] < c < o["s1"] for o in w["aberturas"]) else c for c in cortes]
        limites = [w["s0"]] + cortes + [w["s1"]]
        for a, b in zip(limites, limites[1:]):
            if b - a < 0.05:
                continue
            n = dict(w)
            n["s0"], n["s1"] = a, b
            n["aberturas"] = [o for o in w["aberturas"] if o["s0"] >= a - 1e-6 and o["s1"] <= b + 1e-6]
            out.append(n)
    return out


def estender(P, ps):
    """Each wall's ends carried on along its centre line while the wall mask goes on (up to 0,6 m): the faces stop
    short of corners and junctions, where the mask is wider; this makes the walls meet."""
    for w in ps:
        for fim, sg in (("s0", -1), ("s1", 1)):
            s = w[fim]
            andou = 0.0
            while andou < 0.6:
                if not P.cheio(w["th"], w["c"], w["esp"], s + sg * RES, s + sg * RES, 1.0):
                    break
                s += sg * RES
                andou += RES
            w[fim] = s
    return ps


def _rede_principal(P, ps, linhas=()):
    """Keep the walls that belong to the house: those on the wall-mask region(s) carrying most wall length, plus the
    walls joined to them by an opening (a wall between two doors) or by glazing (a wall between two glazed sides: the
    mask does not join it to the rest, Ribamar 2026-12-17). Furniture, text and symbols on their own go."""
    if not ps:
        return ps
    # on the mask grown by 2 px: a turned plan's thin walls alias into 1-px breaks at the junctions, which split the
    # house into parts and dropped a third of its walls depending on how the pixels fell (Ribamar 2026-12-17)
    comp = P.S.dilatar(2).componentes(area_min=4)
    rotulo = {}
    for i, c in enumerate(comp):
        for y, b in c["linhas"].items():
            rotulo.setdefault(y, []).append((b, i))

    def onde(x, y):
        px, py = int(x / RES), int(y / RES)
        for b, i in rotulo.get(py, []):
            if (b >> px) & 1:
                return i
        return None
    soma, de = {}, []
    for w in ps:
        ids = set()
        s = w["s0"]
        while s <= w["s1"]:
            i = onde(*P.ponto(w["th"], w["c"], s))
            if i is not None:
                ids.add(i)
            s += 0.1
        de.append(ids)
    # mask regions joined by glazing are one region
    pai = {}

    def raiz(i):
        while pai.get(i, i) != i:
            i = pai[i]
        return i
    for w, ids in zip(ps, de):
        for i in ids:
            pai[raiz(i)] = raiz(min(ids))
    if linhas:
        indice = {id(w): ids for w, ids in zip(ps, de)}
        for w, ids in zip(ps, de):
            if not ids or w["s1"] - w["s0"] < 0.6:
                continue
            for fim in ("s0", "s1"):
                r = _pano(P, ps, w, fim, linhas) or _canto_envidracado(P, ps, w, fim, linhas)
                if r and indice.get(id(r[3])):
                    pai[raiz(min(ids))] = raiz(min(indice[id(r[3])]))
    for w, ids in zip(ps, de):
        for i in {raiz(i) for i in ids}:
            soma[i] = soma.get(i, 0.0) + (w["s1"] - w["s0"])
    if not soma:
        return []
    top = max(soma.values())
    bons = {i for i, v in soma.items() if v >= 0.25 * top}
    out = [w for w, ids in zip(ps, de) if {raiz(i) for i in ids} & bons]
    return [w for w in out if w["s1"] - w["s0"] >= 0.3 or w["aberturas"]]


def _documento(P, ps, divisoes, regiao, escala, L, H):
    """Walls in metres, y UP, origin at the bottom-left corner of the walls' box."""
    pts = []
    for w in ps:
        for s in (w["s0"], w["s1"]):
            for sg in (-1, 1):
                pts.append(P.ponto(w["th"], w["c"] + sg * w["esp"] / 2, s))
    ox, oy_baixo = min(p[0] for p in pts), max(p[1] for p in pts)   # image y down: the bottom is the max y

    def m(p):
        return [round(p[0] - ox, 3), round(oy_baixo - p[1], 3)]
    paredes = []
    for i, w in enumerate(sorted(ps, key=lambda w: -(w["s1"] - w["s0"])), 1):
        p0, p1 = P.ponto(w["th"], w["c"], w["s0"]), P.ponto(w["th"], w["c"], w["s1"])
        # image y down -> y up flips the sides: +normal (image) is -normal (y up) for the same p0 -> p1
        paredes.append({"id": f"P{i:02d}", "p0": m(p0), "p1": m(p1), "espessura": round(w["esp"], 3),
                        "exterior": w["exterior"], "lado_exterior": -w["lado_exterior"],
                        "aberturas": [{"t0": round(o["s0"] - w["s0"], 3), "t1": round(o["s1"] - w["s0"], 3), "tipo": o["tipo"]}
                                      for o in w["aberturas"]]})
    for d in divisoes:
        d["centro"] = m(d["centro"])
    Lw = max(p[0] for p in pts) - ox
    Dw = oy_baixo - min(p[1] for p in pts)
    k = escala / 1000.0
    caixa = [regiao[0] + min(p[0] for p in pts) / k, regiao[1] + min(p[1] for p in pts) / k,
             regiao[0] + max(p[0] for p in pts) / k, regiao[1] + max(p[1] for p in pts) / k]
    doc = {"escala": escala, "regiao": [round(v, 1) for v in regiao], "paredes": paredes, "divisoes": divisoes,
           "contorno": [0.0, round(Lw, 3), 0.0, round(Dw, 3)], "caixa_folha": [round(v, 1) for v in caixa]}
    doc["nota"] = round(nota(doc), 1)
    doc["_folha"] = [regiao[0], regiao[1], k, ox, oy_baixo]    # sheet mm -> these metres (for em_eixos' drawing map)
    eix = em_eixos(doc)
    if eix:
        doc["eixos"] = eix
    return doc


# ============================================================================ 7. how plausible, and the axis format
def nota(doc):
    """How plausible as a house plan (0 = not a house)."""
    ps, dv = doc["paredes"], doc["divisoes"]
    ext = [p for p in ps if p["exterior"]]
    L, D = doc["contorno"][1], doc["contorno"][3]
    area = sum(d["area"] for d in dv)
    if len(ext) < 3 or not dv or not (3.0 <= max(L, D) <= 60.0) or min(L, D) < 2.0 or area < 8.0:
        return 0.0
    if area > 1.05 * L * D:
        return 0.0
    esp_ext = sum(0.12 <= p["espessura"] <= 0.50 for p in ext) / len(ext)
    larguras = [o["t1"] - o["t0"] for p in ps for o in p["aberturas"]]
    portas = [l_ for p in ps for o in p["aberturas"] if o["tipo"] == "porta" for l_ in [o["t1"] - o["t0"]]]
    preench = area / (L * D)      # rooms fill the box (not a frame or a title block)
    base = len(ps) * 0.5 + 2 * len(dv) + 3 * len(portas) + len(larguras) + 10 * preench
    # plausibility of the scale: outside walls 12–50 cm, doors 0,6–1,3 m, openings 0,4–3,6 m, rooms 1,5–80 m², a house
    # 6–35 m long
    f = 0.2 + 0.8 * esp_ext
    if portas:
        f *= 0.5 + 0.5 * sum(0.6 <= l_ <= 1.3 for l_ in portas) / len(portas)
    if larguras:
        f *= 0.6 + 0.4 * sum(0.5 <= l_ <= 3.0 for l_ in larguras) / len(larguras)
    f *= 0.4 + 0.6 * sum(1.5 <= d["area"] <= 80 for d in dv) / len(dv)
    if not (6.0 <= max(L, D) <= 35.0):
        f *= 0.4
    if not (40.0 <= L * D <= 500.0):      # a house's footprint box
        f *= 0.5
    return base * f


def em_eixos(doc, tol=math.radians(1.5)):
    """The plan turned to its two perpendicular wall directions, in planta_arquitetura.py's format, or None when a
    wall follows another direction (oblique walls: the configurator chain does not build them yet)."""
    ps = doc["paredes"]
    angs = []
    for p in ps:
        (x0, y0), (x1, y1) = p["p0"], p["p1"]
        angs.append((math.atan2(y1 - y0, x1 - x0) % (math.pi / 2), math.hypot(x1 - x0, y1 - y0)))
    # dominant direction (mod 90): length-weighted circular mean on 4*angle
    sx = sum(L * math.cos(4 * a) for a, L in angs)
    sy = sum(L * math.sin(4 * a) for a, L in angs)
    a0 = (math.atan2(sy, sx) / 4) % (math.pi / 2)
    if a0 > math.pi / 4:          # turn by the smaller angle (89,9° is -0,1°: the plan keeps its orientation)
        a0 -= math.pi / 2
    tortas = []
    for i, (a, L) in enumerate(angs):
        d = abs(a - a0) % (math.pi / 2)
        if min(d, math.pi / 2 - d) > tol:
            tortas.append(i)
    if tortas:
        # a short oblique piece without openings (a stair's string, a furniture edge) among square walls is a misreading,
        # not an oblique wall: left out when such pieces are under 10 % of the length (Ribamar 2026-12-17: 1,46 m at 5°)
        total = sum(L for _a, L in angs)
        if any(angs[i][1] >= 2.0 or ps[i]["aberturas"] for i in tortas) or sum(angs[i][1] for i in tortas) > 0.1 * total:
            return None
        ps = [p for i, p in enumerate(ps) if i not in tortas]
    ca, sa = math.cos(-a0), math.sin(-a0)

    def rod(p):
        return (p[0] * ca - p[1] * sa, p[0] * sa + p[1] * ca)
    paredes = []
    for p in ps:
        a, b = rod(p["p0"]), rod(p["p1"])
        horiz = abs(b[1] - a[1]) < abs(b[0] - a[0])
        ax = 0 if horiz else 1
        s0, s1 = a[ax], b[ax]
        c = (a[1 - ax] + b[1 - ax]) / 2
        sentido = 1 if s1 >= s0 else -1
        # lado_exterior is relative to p0->p1's left normal (y up); in the axis format it is +1 when outside is at +c
        if horiz:
            lado = p["lado_exterior"] * sentido
        else:
            lado = -p["lado_exterior"] * sentido
        ab = []
        for o in p["aberturas"]:
            t0, t1 = (s0 + o["t0"] * sentido, s0 + o["t1"] * sentido)
            # an opening neither window nor door (a passage, or a gap the reader could not type) is built as a door
            # and flagged for the review step (user 2026-12-10: every opening identified)
            ab.append({"s0": min(t0, t1), "s1": max(t0, t1), "tipo": o["tipo"] if o["tipo"] in ("janela", "correr") else "porta",
                       **({"duvida": True} if o["tipo"] not in ("janela", "porta", "correr") else {})})
        paredes.append({"eixo": "x" if horiz else "y", "s0": min(s0, s1), "s1": max(s0, s1), "c": c,
                        "espessura": p["espessura"], "exterior": p["exterior"], "lado_exterior": lado,
                        "aberturas": sorted(ab, key=lambda o: o["s0"])})
    xs, ys = [], []
    for w in paredes:
        lo, hi = (w["c"] - w["espessura"] / 2, w["c"] + w["espessura"] / 2)
        if w["eixo"] == "x":
            xs += [w["s0"], w["s1"]]
            ys += [lo, hi]
        else:
            ys += [w["s0"], w["s1"]]
            xs += [lo, hi]
    ox, oy = min(xs), min(ys)
    for w in paredes:   # interior walls stop at the inner face of the exterior wall they run into
        if w["exterior"]:
            continue
        for e in paredes:
            if not e["exterior"] or e["eixo"] == w["eixo"]:
                continue
            e0, e1 = e["c"] - e["espessura"] / 2, e["c"] + e["espessura"] / 2
            if not (e["s0"] - 0.01 <= w["c"] <= e["s1"] + 0.01):
                continue
            if e0 - 0.01 < w["s1"] < e1 + 0.05 and w["s0"] < e0:
                w["s1"] = e0
            if e0 - 0.05 < w["s0"] < e1 + 0.01 and w["s1"] > e1:
                w["s0"] = e1
    out = []
    for i, w in enumerate(sorted(paredes, key=lambda w: (w["eixo"], round(w["c"], 2), w["s0"])), 1):
        dc, ds = (oy, ox) if w["eixo"] == "x" else (ox, oy)
        out.append({"id": f"P{i:02d}", "eixo": w["eixo"], "s0": round(w["s0"] - ds, 3), "s1": round(w["s1"] - ds, 3),
                    "c": round(w["c"] - dc, 3), "espessura": round(w["espessura"], 3), "exterior": w["exterior"],
                    "lado_exterior": w["lado_exterior"],
                    "aberturas": [{"s0": round(o["s0"] - ds, 3), "s1": round(o["s1"] - ds, 3), "tipo": o["tipo"],
                                   **({"duvida": True} if o.get("duvida") else {})} for o in w["aberturas"]]})
    eix = {"rotacao_graus": round(math.degrees(a0), 2), "contorno": [0.0, round(max(xs) - ox, 3), 0.0, round(max(ys) - oy, 3)],
           "paredes": out}
    if doc.get("_folha"):
        # sheet mm (X, Y) -> this plan's metres: x = a X + b Y + c, y = d X + e Y + f (to draw the sheet under the walls
        # in the generator's review step)
        X0, Y0, k, dx, dy = doc["_folha"]
        # doc metres: (X - X0) k - dx, dy - (Y - Y0) k; then turned by -a0 and moved by (-ox, -oy)
        a, b, c = k, 0.0, -X0 * k - dx
        d, e, f = 0.0, -k, dy + Y0 * k
        eix["folha_para_planta"] = [round(v, 6) for v in (ca * a - sa * d, ca * b - sa * e, ca * c - sa * f - ox,
                                                         sa * a + ca * d, sa * b + ca * e, sa * c + ca * f - oy)]
    return eix


# ============================================================================ 8. where the plans are, and their scale
def regioes(paths, passo_mm=0.25):
    """Where the drawings with walls are on a sheet: [(x0, y0, x1, y1)] in sheet mm, the biggest first. The whole sheet
    is drawn at 0,25 mm per pixel; what stays solid after closing and opening by one pixel (poché, hatched or heavy
    walls; thin lines, dimensions and text go) is grouped when less than 5 mm apart, and each group with enough solid
    is a view to analyse. Frames and title blocks give little solid; the scoring rejects what is not a house."""
    xs = [x for p in paths for sp, _ in p["subs"] for x, _y in sp]
    ys = [y for p in paths for sp, _ in p["subs"] for _x, y in sp]
    if not xs:
        return []
    X0, Y0, X1, Y1 = min(xs), min(ys), max(xs), max(ys)
    W, H = X1 - X0, Y1 - Y0
    w, h = int(W / passo_mm) + 2, int(H / passo_mm) + 2
    if w * h > 16_000_000:
        passo_mm = math.sqrt(W * H / 16_000_000)
        w, h = int(W / passo_mm) + 2, int(H / passo_mm) + 2
    m = Mascara(w, h)
    for p in paths:
        for sp, _cl in p["subs"]:
            pts = [((x - X0) / passo_mm, (y - Y0) / passo_mm) for x, y in sp]
            if p.get("fill") and len(pts) >= 3 and _area(sp) <= 400:
                m.poligono(pts)
            if p.get("stroke"):
                for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                    if abs(bx - ax) * passo_mm > 0.4 * W or abs(by - ay) * passo_mm > 0.4 * H:
                        continue
                    m.segmento(ax, ay, bx, by)
    solido = m.fechar(1).abrir(1)
    grupos = solido.dilatar(int(2.5 / passo_mm))
    out = []
    for c in grupos.componentes(area_min=int((10 / passo_mm) ** 2)):
        x0, y0, x1, y1 = c["caixa"]
        bw, bh = (x1 - x0) * passo_mm, (y1 - y0) * passo_mm
        if bw < 15 or bh < 15 or (bw > 0.9 * W and bh > 0.9 * H):
            continue
        so = {y: solido.r[y] & b for y, b in c["linhas"].items() if solido.r[y] & b}
        n_sol = sum(b.bit_count() for b in so.values())
        if n_sol * passo_mm * passo_mm < 30:          # less than 30 mm² of solid: not a drawing with walls
            continue
        # typical thickness of its solid bands (sheet mm), weighted by their area: the scale follows from it
        partes = sorted(Mascara(w, h, [so.get(y, 0) for y in range(h)]).componentes(area_min=8), key=lambda k: -k["area"])[:25]
        esp = []
        for k in partes:
            e_px = 2 * profundidade(k["linhas"]) + 1
            if k["area"] < 6 * e_px * e_px:            # not band-like: a merged hatching or a blob, not a wall
                continue
            esp += [e_px * passo_mm] * max(1, k["area"] // 50)
        esp.sort()
        out.append((X0 + x0 * passo_mm - 3, Y0 + y0 * passo_mm - 3, X0 + x1 * passo_mm + 3, Y0 + y1 * passo_mm + 3, n_sol,
                    esp[len(esp) // 2] if esp else None))
    out.sort(key=lambda r: -r[4])
    return [(r[0], r[1], r[2], r[3], r[5]) for r in out]


def raio_portas_mm(paths, regiao):
    """Median radius (sheet mm) of the quarter-circle arcs of a region: door swings (a leaf ≈ 0,85 m), or None."""
    x0, y0, x1, y1 = regiao
    rs = []
    for p in paths:
        if not p.get("stroke"):
            continue
        for sp, _cl in p["subs"]:
            if len(sp) < 5 or not all(x0 <= x <= x1 and y0 <= y <= y1 for x, y in (sp[0], sp[-1])):
                continue
            (ax, ay), (bx, by), (cx_, cy_) = sp[0], sp[len(sp) // 2], sp[-1]
            d = 2 * (ax * (by - cy_) + bx * (cy_ - ay) + cx_ * (ay - by))
            if abs(d) < 1e-9:
                continue
            ux = ((ax * ax + ay * ay) * (by - cy_) + (bx * bx + by * by) * (cy_ - ay) + (cx_ * cx_ + cy_ * cy_) * (ay - by)) / d
            uy = ((ax * ax + ay * ay) * (cx_ - bx) + (bx * bx + by * by) * (ax - cx_) + (cx_ * cx_ + cy_ * cy_) * (bx - ax)) / d
            r = math.hypot(ax - ux, ay - uy)
            if r < 0.5 or any(abs(math.hypot(x - ux, y - uy) - r) > 0.03 * r for x, y in sp):
                continue
            varre = abs(math.atan2((ax - ux) * (cy_ - uy) - (ay - uy) * (cx_ - ux), (ax - ux) * (cx_ - ux) + (ay - uy) * (cy_ - uy)))
            if math.radians(70) <= varre <= math.radians(100):
                rs.append(r)
    if len(rs) < 2:
        return None
    rs.sort()
    return rs[len(rs) // 2]


def escala_alvo(paths, regiao, esp_mm=None):
    """The scale the region suggests: door leaves ≈ 0,85 m, else walls ≈ 0,25 m thick."""
    pelas_paredes = 250.0 / esp_mm if esp_mm else None
    r = raio_portas_mm(paths, regiao)
    pelas_portas = 850.0 / r if r else None
    # door leaves vary far less than walls (0,7–0,9 m against 0,10–0,45 m): they decide when they agree with the walls
    # (arcs are also drawn by fixtures — a toilet seat, a shower — hence the check)
    if pelas_portas and (not pelas_paredes or 0.4 <= pelas_portas / pelas_paredes <= 2.5):
        return pelas_portas
    return pelas_paredes


def escalas_plausiveis(regiao, esp_mm=None, alvo=None):
    """Scales that make the region 4–45 m long on its longer side; when the typical thickness of its solid bands is
    known, only the three standard scales nearest to the one that makes them ≈ 0,25 m thick (a usual wall)."""
    lado = max(regiao[2] - regiao[0], regiao[3] - regiao[1])
    ok = [e for e in ESCALAS if 4.0 <= lado * e / 1000 <= 45.0]
    alvo = alvo or (250.0 / esp_mm if esp_mm else None)
    if alvo:
        ok = sorted(ok, key=lambda e: abs(math.log(e / alvo)))[:3]
    return ok


def melhor(paths, regiao, escalas=None, esp_mm=None):
    """The best reading of a region over the plausible scales (or the given ones), or None. Each scale's score is
    weighed by how close it is to the scale the walls and the door swings suggest."""
    alvo = escala_alvo(paths, regiao, esp_mm)
    top, top_v = None, 0.0
    for e in escalas or escalas_plausiveis(regiao, esp_mm, alvo):
        try:
            d = analisar(paths, regiao, e)
            if (d and d["nota"] < 40) or (not d and escalas):
                # a weak reading is tried again half a pixel off: a turned plan's thin walls fall differently on the
                # pixel grid (Ribamar 2026-12-17: the same view scored 0 to 33 by where the pixels fell); no reading
                # at all only at a scale the sheet gives (at the guessed ones most scales read nothing)
                px = RES * 1000.0 / e
                for dx, dy in ((0.5, 0.0), (0.0, 0.5)):
                    d2 = analisar(paths, (regiao[0] + dx * px, regiao[1] + dy * px, regiao[2], regiao[3]), e)
                    if d2 and (not d or d2["nota"] > d["nota"]):
                        d = d2
        except (ValueError, ZeroDivisionError, IndexError):
            continue
        if not d or d["nota"] <= 0:
            continue
        v = d["nota"] * (math.exp(-2 * abs(math.log(e / alvo))) if alvo else 1.0)
        d["escala_sugerida"] = round(alvo) if alvo else None
        if v > top_v:
            top, top_v = d, v
    return _recortar(paths, regiao, top)


LIGA = 2.5                  # m: wall pieces this close are one building (casa_na_regiao)


def casa_na_regiao(paths, regiao, escala, lado_max=40.0, margem_m=4.0):
    """The likeliest house's box in a view drawn with its plot (casas_na_regiao's first), or None."""
    cs = casas_na_regiao(paths, regiao, escala, lado_max, margem_m)
    return cs[0] if cs else None


def casas_na_regiao(paths, regiao, escala, lado_max=40.0, margem_m=4.0, internas=False):
    """The house inside a view drawn with its plot (terrain, contours, boundary, paths, a second building): the view is
    too big for a house, so the wall pieces (pairs of faces, hatched bands) are found at the sheet's scale and grouped —
    pieces of the same pair of directions less than 2,5 m apart are one group (across doors and the gaps the faces
    miss), nearby groups of those directions join it — and the group with most wall, of a house's size, is the house;
    the group with most pieces (a house's rooms) too, when it is another (Ribamar 2026-12-17: the living room and its
    deck had more metres of wall than the rooms), so the caller reads both and keeps the better plan.
    A plot boundary drawn as a heavy line has no faces, so it does not chain the house to the plot (Ribamar, Caes
    2026-12-17: houses drawn turned inside their plots). Returns the boxes on the sheet plus a margin (4 m: far from
    the view's centre the faces miss walls, so the house may reach past its group; melhor crops to the walls it
    reads), best first, [] when none. internas=True keeps the edges inside the fills (a poché split into triangles):
    the second try when the first finds no plan (Caes 2026-12-17: without them only part of the house was boxed;
    Ribamar's house is boxed right only without them)."""
    k = escala / 1000.0
    L, H = (regiao[2] - regiao[0]) * k, (regiao[3] - regiao[1]) * k
    if max(L, H) / RES > 4500:
        return []
    tracos, cheios = primitivas(paths, regiao, escala)
    if not tracos and not cheios:
        return []
    S = mascara_paredes(imagem(tracos, cheios, L, H))
    P = Plano(S, L / 2, H / 2)
    segs = _segmentos(tracos, cheios, internas=internas)
    linhas = linhas_retas(segs, P.cx, P.cy)
    pecas = paredes_de_faces(P, faces(P, linhas))
    pecas += paredes_de_textura(P, linhas, segs, pecas)
    pecas = [q for q in pecas if 0.3 <= q[3] - q[2] <= lado_max]
    if len(pecas) < 4:
        return []

    def paralelas(t1, t2):          # the same pair of perpendicular directions (a house's walls; a plot's boundary,
        d = abs(t1 - t2) % (math.pi / 2)     # paths and contours turn every way)
        return min(d, math.pi / 2 - d) <= math.radians(3)
    pts = [(P.ponto(q[0], q[1], q[2]), P.ponto(q[0], q[1], q[3])) for q in pecas]
    pai = list(range(len(pecas)))

    def raiz(i):
        while pai[i] != i:
            pai[i] = pai[pai[i]]
            i = pai[i]
        return i
    caixas = [(min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])) for a, b in pts]
    ordem = sorted(range(len(pecas)), key=lambda i: caixas[i][0])
    for n_, i in enumerate(ordem):
        for j in ordem[n_ + 1:]:
            if caixas[j][0] > caixas[i][2] + LIGA:
                break
            if caixas[j][1] > caixas[i][3] + LIGA or caixas[i][1] > caixas[j][3] + LIGA:
                continue
            if paralelas(pecas[i][0], pecas[j][0]) and \
                    _dist_segmentos(*pts[i], *pts[j]) - (pecas[i][4] + pecas[j][4]) / 2 <= LIGA:
                pai[raiz(i)] = raiz(j)
    grupos = {}
    for i in range(len(pecas)):
        grupos.setdefault(raiz(i), []).append(i)
    gs = []
    for ids in grupos.values():
        gs.append([min(caixas[i][0] for i in ids), min(caixas[i][1] for i in ids), max(caixas[i][2] for i in ids),
                   max(caixas[i][3] for i in ids), sum(pecas[i][3] - pecas[i][2] for i in ids), len(ids),
                   pecas[ids[0]][0]])
    gs.sort(key=lambda g: -g[4])
    casa = [g for g in gs if g[5] >= 3 and max(g[2] - g[0], g[3] - g[1]) <= lado_max]
    tops = casa[:1] + [g for g in sorted(casa, key=lambda g: -g[5])[:1] if casa and g is not casa[0]]

    def crescer(top):
        # the house's other groups (the faces miss stretches of wall: Ribamar's rooms came as three groups) join it
        # when they lie wholly within 2 x LIGA of its box and the box stays a house's size; a long site line (a
        # terrace edge, a garden wall) reaching further away does not join, nor chain the house to the plot
        x0, y0, x1, y1, v = top[:5]
        usados = {id(top)}
        juntou = True
        while juntou:
            juntou = False
            for g in gs:
                if id(g) in usados or not paralelas(g[6], top[6]):
                    continue
                if g[0] < x0 - 2 * LIGA or g[2] > x1 + 2 * LIGA or g[1] < y0 - 2 * LIGA or g[3] > y1 + 2 * LIGA:
                    continue
                n0, n1, n2, n3 = min(x0, g[0]), min(y0, g[1]), max(x1, g[2]), max(y1, g[3])
                if max(n2 - n0, n3 - n1) > lado_max:
                    continue
                x0, y0, x1, y1, v = n0, n1, n2, n3, v + g[4]
                usados.add(id(g))
                juntou = True
        if v < 8.0 or max(x1 - x0, y1 - y0) < 4.0:      # under 8 m of wall: no house
            return None
        m = margem_m
        return (regiao[0] + max(0.0, x0 - m) / k, regiao[1] + max(0.0, y0 - m) / k,
                regiao[0] + min(L, x1 + m) / k, regiao[1] + min(H, y1 + m) / k)
    out = []
    for t in tops:
        c = crescer(t)
        if c and c not in out:
            out.append(c)
    return out


def _dist_segmentos(a, b, c, d):
    """Shortest distance between segments ab and cd (2D)."""
    def ponto_seg(p, q, r):
        qx, qy, rx, ry = q[0], q[1], r[0], r[1]
        dx, dy = rx - qx, ry - qy
        L2 = dx * dx + dy * dy
        t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((p[0] - qx) * dx + (p[1] - qy) * dy) / L2))
        return math.hypot(p[0] - qx - t * dx, p[1] - qy - t * dy)

    def cruzam(p1, p2, p3, p4):
        def orient(a_, b_, c_):
            return (b_[0] - a_[0]) * (c_[1] - a_[1]) - (b_[1] - a_[1]) * (c_[0] - a_[0])
        return (orient(p1, p2, p3) * orient(p1, p2, p4) < 0) and (orient(p3, p4, p1) * orient(p3, p4, p2) < 0)
    if cruzam(a, b, c, d):
        return 0.0
    return min(ponto_seg(a, c, d), ponto_seg(b, c, d), ponto_seg(c, a, b), ponto_seg(d, a, b))


def _recortar(paths, regiao, doc, margem_m=1.5):
    """When the walls found fill only part of the region (a site drawn around the house: terrain, paths, parking,
    boundary walls), the house is read again on its own box plus a margin, at the same scale, and the better of the
    two readings is kept (Vila Real 2026-12-10)."""
    if not doc or not doc.get("caixa_folha"):
        return doc
    c, m = doc["caixa_folha"], margem_m * 1000.0 / doc["escala"]
    r2 = (max(regiao[0], c[0] - m), max(regiao[1], c[1] - m), min(regiao[2], c[2] + m), min(regiao[3], c[3] + m))
    if (r2[2] - r2[0]) * (r2[3] - r2[1]) > 0.7 * (regiao[2] - regiao[0]) * (regiao[3] - regiao[1]):
        return doc
    try:
        d2 = analisar(paths, r2, doc["escala"])
    except (ValueError, ZeroDivisionError, IndexError):
        return doc
    if d2 and d2["nota"] > doc["nota"] and (d2.get("eixos") or not doc.get("eixos")):
        d2["escala_sugerida"] = doc.get("escala_sugerida")
        return d2
    return doc


def plantas(paths):
    """Every floor plan found on a sheet, best first."""
    out = []
    for r in regioes(paths)[:10]:
        d = melhor(paths, r[:4], esp_mm=r[4])
        if d:
            out.append(d)
    return sorted(out, key=lambda d: -d["nota"])


def main():
    import argparse
    import json
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from ferramentas.dwfx.leitor import Dwfx
    from ferramentas.dwfx.leitor_pdf import Pdf
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("desenho")
    ap.add_argument("--folha", type=int)
    ap.add_argument("--regiao", type=float, nargs=4)
    ap.add_argument("--escala", type=float)
    ap.add_argument("--saida")
    a = ap.parse_args()
    d = Pdf(a.desenho) if a.desenho.lower().endswith(".pdf") else Dwfx(a.desenho)
    folhas = [a.folha] if a.folha else range(1, len(d.pages) + 1)
    res = []
    for f in folhas:
        paths = d.paths(f, curvas=True)
        if a.regiao:
            doc = analisar(paths, a.regiao, a.escala) if a.escala else melhor(paths, a.regiao)
            docs = [doc] if doc else []
        else:
            docs = plantas(paths)
        for doc in docs:
            doc["folha"] = f
            res.append(doc)
            ab = sum(len(p["aberturas"]) for p in doc["paredes"])
            print(f"folha {f}  regiao {doc['regiao']}  1:{doc['escala']}  {doc['contorno'][1]:.2f} x {doc['contorno'][3]:.2f} m  "
                  f"{len(doc['paredes'])} paredes ({sum(p['exterior'] for p in doc['paredes'])} ext)  {ab} vãos  "
                  f"{len(doc['divisoes'])} divisões  nota {doc['nota']}{'  eixos' if doc.get('eixos') else ''}")
    if a.saida:
        Path(a.saida).write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()

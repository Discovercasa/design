"""Planta de eletricidade: every electrical point of a house at its place on the plan, drawn as the company's
electrical plan C2503 (Torres Vedras 'Esquema elétrico', 2025-09). User 2026-12-17: "quero que mostres a distribuição
de todos os elementos e os identifiques na planta tal como nesse PDF ... nas legendas encontras todas as informações
que quero ter no nosso mapa de eletricidade e a imagem da planta quero que esteja exatamente no mesmo estilo".

C2503's style: walls hatched in grey between dark outlines, doors with their swing, windows as thin lines, the
kitchen units, room names in a narrow font, the legend symbols and colours (sockets coloured by their height above
the finished floor), lighting circuits as dotted grey lines (exterior lights in magenta), telecom conduits (Ø25)
dashed from the ATI, the legend and notes in a strip under the plan.

The positions are a PROPOSAL by rules (to confirm; the electrician's project decides):
- focos on a regular grid of the ceiling, cells of `focos_m2` (the tables count the grid);
- switches at each door on the handle side (a door opens into the room - not the hall - hinged at the nearer corner);
  stair switches (comutadores) one group per door, or at the door and on the far side of a room with one door;
  «(p/ext)» outside the door; a shutter switch beside each window with a shutter; in a bathroom the simple switch is
  the mechanical ventilation's (C2503 note 1);
- the kitchen along its worktop, as C2503: frigorífico 30 cm, forno (box 110 cm) + micro-ondas 160 cm, placa (box
  60 cm) + exaustor 200 cm, M.L.L. 60 cm, worktop sockets 110 cm; ceiling points over the island / table;
- lavandaria: machine sockets at 60 cm (M.L.R., TQ) and one at 110 cm; bathroom sockets at 110 cm and the towel
  rail's waterproof socket (T.E.); the wall light over the washbasin;
- AC socket at 200 cm with its AC box; other sockets at 30 cm spread along the free walls; each telecom outlet group
  (Cx coaxial, Px copper pair RJ45, Fx fibre) beside a socket;
- quadro elétrico, ATI and the video door phone by the main entrance; exterior wall lights beside each outside door
  and along the facades.
"""
import math
import re

from ferramentas.documentos.pdf import hexcor, largura

AMARELO, CIANO, LARANJA = hexcor("#FFBF00"), hexcor("#00DDA5"), hexcor("#FF7F00")
FOCO, MAGENTA, OLIVA = hexcor("#FF3F00"), hexcor("#B800B8"), hexcor("#959500")
VERMELHO, ROXO = hexcor("#B80000"), hexcor("#5C00B8")
PAREDE, TRAMA, MOBILIA, LINHA, TEXTO = (hexcor(h) for h in ("#545454", "#939598", "#BABABA", "#989898", "#333333"))
BRANCO = (1.0, 1.0, 1.0)
COR_ALTURA = {30: AMARELO, 60: OLIVA, 110: LARANJA, 160: VERMELHO, 180: MAGENTA, 200: ROXO}  # C2503 legend
EST = 0.82  # Helvetica at 82 % width ~ Arial Narrow (C2503's font)
ESP = 0.2   # symbol line width (mm)

SANIT = r"I\.\s*S\.?|\bIS\b|\bWC\b|BANH|SANIT|DUCHE"
CIRC = r"HALL|ENTRADA|CIRCULA|CORREDOR|VEST"
LAVAND = r"LAVANDARIA|ENGOMAR|T[ÉE]CNICA"
INTERRUPTORES = ("int_simples", "int_duplo", "int_vent", "comutador", "com_duplo")


# ============================================================================ symbols (paper mm)
def _local(x, y, ang):
    """Local frame of a wall point: u along the wall, v into the room (inward normal at angle `ang`, radians)."""
    n = (math.cos(ang), math.sin(ang))
    return lambda u, v: (x + u * n[1] + v * n[0], y - u * n[0] + v * n[1])


def _arco(L, cu, cv, r, a0=0.0, a1=2 * math.pi, n=24):
    return [L(cu + r * math.cos(a0 + (a1 - a0) * i / n), cv + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def _texto_c(pg, p, txt, tam, cor, ang_graus=0.0, negrito=False):
    """Text centred on the point p, along ang_graus, turned to read from the bottom or the right."""
    a = (ang_graus + 180) % 360 - 180
    if a > 90.01:
        a -= 180
    elif a <= -90.01:
        a += 180
    r = math.radians(a)
    d = tam * 0.36
    pg.texto(p[0] + math.sin(r) * d, p[1] - math.cos(r) * d, txt, tam, cor, negrito=negrito, alinh="c", ang=a,
             estreito=EST)


def s_foco(pg, x, y):
    L = _local(x, y, math.pi / 2)
    pg.poli(_arco(L, 0, 0, 0.85), True, esp=ESP, cor=FOCO, preench=BRANCO)
    k = 0.85 * 0.68
    pg.linha(*L(-k, -k), *L(k, k), ESP, FOCO)
    pg.linha(*L(-k, k), *L(k, -k), ESP, FOCO)


def s_teto(pg, x, y):
    pg.poli(_arco(_local(x, y, math.pi / 2), 0, 0, 0.5, n=16), True, esp=0.1, cor=AMARELO, preench=AMARELO)


def s_parede(pg, x, y, ang, cor):
    """Wall light: half circle on the wall with a V (C2503)."""
    L = _local(x, y, ang)
    r = 1.25
    pg.poli(_arco(L, 0, 0, r, 0, math.pi, 16), True, esp=ESP, cor=cor, preench=BRANCO)
    pg.poli([L(-r * 0.72, 0), L(0, r * 0.82), L(r * 0.72, 0)], False, esp=ESP, cor=cor)


def s_tomada(pg, x, y, ang, cor, te=False, saliente=False):
    """Socket (C2503): stem from the wall, cup and earth bar; T.E. = waterproof, saliente = surface (boxed)."""
    L = _local(x, y, ang)
    pg.linha(*L(0, 0), *L(0, 2.2), ESP, cor)
    pg.poli(_arco(L, 0, 2.2, 0.8, math.pi, 2 * math.pi, 12), False, esp=ESP, cor=cor)
    pg.linha(*L(-0.55, 1.05), *L(0.55, 1.05), ESP, cor)
    if saliente:
        pg.poli([L(-1.3, 0.15), L(1.3, 0.15), L(1.3, 2.75), L(-1.3, 2.75)], True, esp=ESP, cor=cor)
    if te:
        _texto_c(pg, L(0, 3.3), "T.E.", 1.2, cor)


def s_interruptor(pg, x, y, cor, bracos, riscos=1):
    """Switch (C2503), drawn upright: a circle and its arm(s) ending in a tick (two ticks: double)."""
    r = 0.6
    pg.poli(_arco(_local(x, y, math.pi / 2), 0, 0, r, n=18), True, esp=ESP, cor=cor, preench=BRANCO)
    for a in bracos:
        d = (math.cos(math.radians(a)), math.sin(math.radians(a)))
        p0 = (x + r * d[0], y + r * d[1])
        p1 = (p0[0] + 1.5 * d[0], p0[1] + 1.5 * d[1])
        pg.linha(*p0, *p1, ESP, cor)
        sx = 1 if d[0] >= 0 else -1
        for k in range(riscos):
            q = (p1[0] - 0.38 * k * d[0], p1[1] - 0.38 * k * d[1])
            pg.linha(*q, q[0] + 0.75 * sx, q[1], ESP, cor)


SWITCH = {"int_simples": (AMARELO, (60,), 1), "int_duplo": (AMARELO, (60, 120), 1), "int_vent": (CIANO, (60,), 1),
          "int_estore": (CIANO, (60, 120), 1), "comutador": (AMARELO, (60, 240), 1), "com_duplo": (AMARELO, (60, 240), 2)}


def s_caixa(pg, x, y, ang, cor):
    """Flush box for an appliance (C2503: yellow at 60 cm, orange at 110 cm)."""
    L = _local(x, y, ang)
    pg.poli([L(-0.75, 0.2), L(0.75, 0.2), L(0.75, 1.7), L(-0.75, 1.7)], True, esp=0.1, cor=cor, preench=cor)


def s_rotulo(pg, x, y, ang, txt, tam=1.45, pequena=False):
    """A yellow box with its code (AC, VP, ATI, PCVE, CAM; Cx / Px / Fx small) along the wall."""
    L = _local(x, y, ang)
    w = 2.0 if pequena else largura(txt, tam, estreito=EST) + 1.2
    h = 2.0 if pequena else 2.4
    pg.poli([L(-w / 2, 0.15), L(w / 2, 0.15), L(w / 2, 0.15 + h), L(-w / 2, 0.15 + h)], True, esp=ESP, cor=AMARELO,
            preench=BRANCO)
    _texto_c(pg, L(0, 0.15 + h / 2), txt, 0.95 if pequena else tam, TEXTO, math.degrees(ang) - 90)


def s_quadro(pg, x, y, ang):
    L = _local(x, y, ang)
    pg.poli([L(-2.0, 0.15), L(2.0, 0.15), L(2.0, 2.15), L(-2.0, 2.15)], True, esp=ESP, cor=AMARELO, preench=BRANCO)
    pg.poli([L(-2.0, 0.15), L(2.0, 0.15), L(2.0, 2.15)], True, esp=0.1, cor=AMARELO, preench=AMARELO)


def simbolo(pg, p, x, y, ang):
    """Draws the placed point p (tipo, alt, txt) at paper (x, y) on a wall with inward normal `ang`."""
    t = p["tipo"]
    if t == "foco":
        s_foco(pg, x, y)
    elif t == "teto":
        s_teto(pg, x, y)
    elif t in ("parede_int", "parede_ext"):
        s_parede(pg, x, y, ang, AMARELO if t == "parede_int" else CIANO)
    elif t in ("tomada", "te", "saliente"):
        s_tomada(pg, x, y, ang, COR_ALTURA.get(p.get("alt", 30), AMARELO), te=t == "te", saliente=t == "saliente")
    elif t in SWITCH or t == "int_estore":
        cor, br, ri = SWITCH[t]
        s_interruptor(pg, x, y, cor, br, ri)
    elif t == "caixa":
        s_caixa(pg, x, y, ang, COR_ALTURA.get(p.get("alt", 60), AMARELO))
    elif t == "quadro":
        s_quadro(pg, x, y, ang)
    elif t in ("cx", "px", "fx"):
        s_rotulo(pg, x, y, ang, t.capitalize() + ".", pequena=True)
    elif t in ("es", "pat"):  # conduits: drawn as their lines (desenhar_planta)
        return
    else:  # ac, vp, ati, pcve, cam, any other: its code in a box
        s_rotulo(pg, x, y, ang, p.get("txt") or t.upper())


# ============================================================================ geometry
class Borda:
    """One straight piece of a room's outline (axis-aligned): p0 -> p1 (increasing x or y), n the inward normal;
    `livre` the free intervals (metres from p0) where a point can still go."""

    def __init__(self, p0, p1, n):
        self.p0, self.p1, self.n = p0, p1, n
        self.L = math.dist(p0, p1)
        self.d = ((p1[0] - p0[0]) / self.L, (p1[1] - p0[1]) / self.L) if self.L else (1.0, 0.0)
        self.horiz = abs(self.d[0]) > 0.5
        self.base = p0[0] if self.horiz else p0[1]     # world coordinate along the wall at s = 0
        self.coord = p0[1] if self.horiz else p0[0]    # the face's fixed coordinate
        self.ang = math.atan2(n[1], n[0])
        self.vaos, self.livre = [], [(0.0, self.L)]

    def pt(self, s, dentro=0.0):
        return (self.p0[0] + self.d[0] * s + self.n[0] * dentro, self.p0[1] + self.d[1] * s + self.n[1] * dentro)

    def tirar(self, s0, s1):
        out = []
        for a, b in self.livre:
            if b <= s0 or a >= s1:
                out.append((a, b))
                continue
            if a < s0:
                out.append((a, s0))
            if b > s1:
                out.append((s1, b))
        self.livre = [(a, b) for a, b in out if b - a > 1e-6]

    def perto(self, s, meia):
        """The free position nearest s with room for ±meia (None: none)."""
        best = None
        for a, b in self.livre:
            if b - a < 2 * meia - 1e-9:
                continue
            ss = min(max(s, a + meia), b - meia)
            if best is None or abs(ss - s) < abs(best - s):
                best = ss
        return best


def _dentro(p, rects, tol=0.02):
    return any(min(q[0] for q in r) - tol <= p[0] <= max(q[0] for q in r) + tol and
               min(q[1] for q in r) - tol <= p[1] <= max(q[1] for q in r) + tol for r in rects)


def bordas_sala(rects, tol=0.02):
    """A room's outline from its ceiling boards (rectangles): axis-aligned Borda pieces, inward normals, in order
    around the room."""
    caixas = [(min(q[0] for q in r), max(q[0] for q in r), min(q[1] for q in r), max(q[1] for q in r)) for r in rects]
    if not caixas:
        return []

    def junta(vs):
        out = []
        for v in sorted(vs):
            if not out or v - out[-1] > tol:
                out.append(v)
        return out
    xs = junta([c[0] for c in caixas] + [c[1] for c in caixas])
    ys = junta([c[2] for c in caixas] + [c[3] for c in caixas])
    nx, ny = len(xs) - 1, len(ys) - 1
    occ = [[any(c[0] - tol <= (xs[i] + xs[i + 1]) / 2 <= c[1] + tol and c[2] - tol <= (ys[j] + ys[j + 1]) / 2 <= c[3] + tol
                for c in caixas) for j in range(ny)] for i in range(nx)]

    def ok(i, j):
        return 0 <= i < nx and 0 <= j < ny and occ[i][j]
    segs = []
    for i in range(nx):
        for j in range(ny):
            if not occ[i][j]:
                continue
            if not ok(i - 1, j):
                segs.append(("v", (1, 0), xs[i], ys[j], ys[j + 1]))
            if not ok(i + 1, j):
                segs.append(("v", (-1, 0), xs[i + 1], ys[j], ys[j + 1]))
            if not ok(i, j - 1):
                segs.append(("h", (0, 1), ys[j], xs[i], xs[i + 1]))
            if not ok(i, j + 1):
                segs.append(("h", (0, -1), ys[j + 1], xs[i], xs[i + 1]))
    segs.sort()
    junt = []
    for s in segs:
        o = junt[-1] if junt else None
        if o and o[:3] == s[:3] and abs(o[4] - s[3]) < 1e-6:
            junt[-1] = (o[0], o[1], o[2], o[3], s[4])
        else:
            junt.append(s)
    out = [Borda((c, a), (c, b), n) if k == "v" else Borda((a, c), (b, c), n) for k, n, c, a, b in junt]
    cx = sum((c[0] + c[1]) / 2 for c in caixas) / len(caixas)
    cy = sum((c[2] + c[3]) / 2 for c in caixas) / len(caixas)
    out.sort(key=lambda b: math.atan2((b.p0[1] + b.p1[1]) / 2 - cy, (b.p0[0] + b.p1[0]) / 2 - cx))
    return out


def grelha_focos(s_, focos_m2):
    """The focos of a room on a regular grid of its ceiling (cells of focos_m2, the cell centres inside the room),
    row by row from the top, alternate rows reversed (the circuit's order)."""
    x0, x1, y0, y1 = s_["caixa"]
    W, D = x1 - x0, y1 - y0
    a = math.sqrt(max(focos_m2, 0.1))
    nc, nr = max(1, round(W / a)), max(1, round(D / a))
    pts = []
    for j in range(nr):
        y = y1 - (j + 0.5) * D / nr
        fila = [(x0 + (i + 0.5) * W / nc, y) for i in range(nc)]
        fila = [p for p in fila if _dentro(p, s_["rects"], 0.0)]
        pts += fila[::-1] if j % 2 else fila
    return pts or [tuple(s_["centro"])]


def paredes_desenho(pl):
    """The plan's walls (config `planta`) for drawing: axis, centre line c, thickness t, extent a..b (each end carried
    to the far face of the wall it meets, so corners close), exterior side, openings [(a, b, tipo)] in world metres."""
    ws = []
    for w in pl.get("paredes", []):
        ab = []
        for o in w.get("aberturas", []):
            a, b = o["s0"], o["s1"]
            if not (w["s0"] - 0.01 <= a and b <= w["s1"] + 0.01):  # along the wall from its start
                a, b = a + w["s0"], b + w["s0"]
            ab.append((a, b, o.get("tipo", "")))
        ws.append({"id": w.get("id"), "eixo": w["eixo"], "c": w["c"], "t": w["espessura"], "a": w["s0"], "b": w["s1"],
                   "ext": bool(w.get("exterior")), "lado": w.get("lado_exterior", 0) or 0, "ab": ab})
    novos = []
    for w in ws:
        ends = []
        for e, corpo in ((w["a"], 1), (w["b"], -1)):
            best = e
            for q in ws:
                if q["eixo"] == w["eixo"] or abs(q["c"] - e) > q["t"] / 2 + 0.02:
                    continue
                if not (q["a"] - w["t"] / 2 - 0.02 <= w["c"] <= q["b"] + w["t"] / 2 + 0.02):
                    continue
                far = q["c"] - corpo * q["t"] / 2
                if (far - best) * corpo < 0:
                    best = far
            ends.append(best)
        novos.append(ends)
    for w, (a, b) in zip(ws, novos):
        w["a"], w["b"] = a, b
    return ws


def _ret(w, a, b, t0=None, t1=None):
    """World rectangle of wall w between a and b along it (across from c+t0 to c+t1)."""
    t0 = -w["t"] / 2 if t0 is None else t0
    t1 = w["t"] / 2 if t1 is None else t1
    if w["eixo"] == "x":
        return [(a, w["c"] + t0), (b, w["c"] + t0), (b, w["c"] + t1), (a, w["c"] + t1)]
    return [(w["c"] + t0, a), (w["c"] + t1, a), (w["c"] + t1, b), (w["c"] + t0, b)]


def _pt_parede(w, s, d):
    """World point at s along wall w, d across from its centre line."""
    return (s, w["c"] + d) if w["eixo"] == "x" else (w["c"] + d, s)


# ============================================================================ placing the points
def distribuir(salas, ext, gerais, vaos, paredes, bancadas, V, E):
    """Every point of the electricity map at its place: (pontos, ligacoes, extra).
    pontos: dicts tipo, x, y (world: on the wall face, or the ceiling), ang (into the room / out of the house), item
    (the table's item: the counts), sala, alt, txt, lig (the link end, world); ligacoes: (kind, p, q) world;
    extra: door swings, worktops and their labels, room outlines (for the drawing)."""
    mm = 1.0 / V.k            # metres per paper mm
    meia = 1.7 * mm           # half a symbol along the wall
    passo = 3.8 * mm          # between symbols side by side
    P, LIG = [], []
    B = {s_["id"]: bordas_sala(s_["rects"]) for s_ in salas}
    S = {s_["id"]: s_ for s_ in salas}
    for bs in B.values():  # each edge on its wall's face (the ceiling boards may run to the wall's centre line)
        for b in bs:
            ws = [w for w in paredes if (w["eixo"] == "x") == b.horiz and abs(b.coord - w["c"]) <= w["t"] / 2 + 0.1 and
                  min(w["b"], b.base + b.L) - max(w["a"], b.base) > 0.1]
            if ws:
                w = min(ws, key=lambda w: abs(b.coord - w["c"]))
                f = w["c"] + (b.n[1] if b.horiz else b.n[0]) * w["t"] / 2
                b.p0 = (b.p0[0], f) if b.horiz else (f, b.p0[1])
                b.p1 = (b.p1[0], f) if b.horiz else (f, b.p1[1])
                b.coord = f
    for bs in B.values():
        for b in bs:
            b.tirar(0, 0.15)
            b.tirar(b.L - 0.15, b.L)
    for v in vaos:  # the openings on each room's outline
        v["em"] = {}
        for i, bs in B.items():
            for b in bs:
                if (v["eixo"] == "x") != b.horiz or abs(b.coord - v["c"]) > v["t"] / 2 + 0.08:
                    continue
                s0, s1 = max(v["a"] - b.base, 0.0), min(v["b"] - b.base, b.L)
                if s1 - s0 > 0.05:
                    b.vaos.append((s0, s1, v))
                    v["em"].setdefault(i, (b, s0, s1))
                    b.tirar(s0 - 0.1, s1 + 0.1)

    def circ(i):
        return bool(re.search(CIRC, S[i]["nome"].upper()))
    portas = [v for v in vaos if v["tipo"] == "porta"]
    for v in portas:  # the room it opens into (not the hall; else the smaller), hinge at the nearer corner
        lados = list(v["em"])
        if len(lados) > 1:
            lados.sort(key=lambda i: (circ(i), S[i]["teto"]))
        v["abre"] = lados[0] if lados else None
        if v["abre"] is None:
            v["dob"], v["fecho"] = v["a"], v["b"]
            continue
        b, s0, s1 = v["em"][v["abre"]]
        if s0 <= b.L - s1:
            v["dob"], v["fecho"] = b.base + s0, b.base + s1
        else:
            v["dob"], v["fecho"] = b.base + s1, b.base + s0

    def por(i, item, tipo, b, s, dentro=0.0, **kw):
        x, y = b.pt(s, dentro)
        lig = b.pt(s, dentro if tipo in INTERRUPTORES or tipo == "int_estore" else 1.6 * mm)
        P.append(dict(sala=i, item=item, tipo=tipo, x=x, y=y, ang=b.ang, lig=lig, _b=b, _s=s, **kw))
        return P[-1]

    def livre_ponto(i, alvo, longe=0.0, evitar=()):
        """The free wall position of room i nearest the point alvo, at least `longe` from it: (borda, s)."""
        best = None
        for b in B[i]:
            if b in evitar:
                continue
            for a, c in b.livre:
                if c - a < 2 * meia:
                    continue
                s = a + meia
                while s <= c - meia + 1e-9:
                    dd = math.dist(b.pt(s), alvo)
                    if dd >= longe and (best is None or dd < best[0]):
                        best = (dd, b, s)
                    s += 0.05
        if best is None:  # nothing free: the middle of the longest wall
            b = max(B[i], key=lambda b: b.L)
            return b, b.L / 2
        return best[1], best[2]

    def maior_livre(i, evitar_portas=True):
        cand = []
        for b in B[i]:
            portas_b = any(v["tipo"] == "porta" for _a, _b, v in b.vaos)
            for a, c in b.livre:
                cand.append((c - a - (0.5 if evitar_portas and portas_b else 0.0), b, (a + c) / 2))
        if not cand:
            b = max(B[i], key=lambda b: b.L)
            return b, b.L / 2
        _l, b, s = max(cand, key=lambda t: t[0])
        return b, s

    def grupo(i, b, s0, dirc, itens, dentro0=1.6 * mm, por_fila=4):
        """Side-by-side symbols from s0 along b (direction dirc), rows of por_fila; returns the placed points."""
        out = []
        for k, (item, tipo, kw) in enumerate(itens):
            s = s0 + dirc * (k % por_fila) * passo
            s = min(max(s, 0.05), b.L - 0.05)
            out.append(por(i, item, tipo, b, s, dentro0 + (k // por_fila) * 3.6 * mm, **kw))
        if itens:
            sa, sb = s0, s0 + dirc * (min(len(itens), por_fila) - 1) * passo
            b.tirar(min(sa, sb) - meia, max(sa, sb) + meia)
        return out

    def junto_porta(i, v, n):
        """Where n switches go on room i's side of door v: (borda, start, direction), on the handle side."""
        b, s0, s1 = v["em"][i]
        sl = v["fecho"] - b.base
        gap = 0.1 + meia
        lados = [(s1 + gap, 1), (s0 - gap, -1)] if abs(sl - s1) <= abs(sl - s0) else [(s0 - gap, -1), (s1 + gap, 1)]
        for st, dirc in lados:
            fim = st + dirc * (min(n, 4) - 1) * passo
            if 0.05 <= min(st, fim) and max(st, fim) <= b.L - 0.05:
                return b, st, dirc
        return (b,) + lados[0]

    # the main entrance: an outside door of the hall / entrance, else of the sala, else any
    exts = [v for v in portas if v["ext"] and v["abre"]]
    entrada = None
    for rx in (CIRC, "SALA", "."):
        entrada = next((v for v in exts if re.search(rx, S[v["abre"]]["nome"].upper())), None)
        if entrada:
            break
    ati_pt, clusters_ext = None, []
    obs = {"portas": portas, "bancadas": [], "rotulos": []}

    for s_ in salas:
        i, nm, it = s_["id"], s_["nome"].upper(), dict(s_.get("eletrico", {}))
        if not B[i]:
            continue
        resto = dict(it)

        def usar(item, n=1):
            k = min(n, resto.get(item, 0))
            resto[item] = resto.get(item, 0) - k
            return k
        sanit, kitchen = bool(re.search(SANIT, nm)), any(k.startswith("Caixa de aparelhagem") for k in it)
        dps = sorted([v for v in portas if i in v["em"]],
                     key=lambda v: (0 if v["ext"] or any(circ(j) for j in v["em"] if j != i) else 1, v["a"]))
        # -- switches
        sw, fora = [], []
        for item, n in it.items():
            t = tipo_de(item, sanit)
            if t not in INTERRUPTORES:
                continue
            for _ in range(n):
                (fora if "(p/ext" in item.lower() else sw).append((item, t))
            resto[item] = 0
        com = [x for x in sw if x[1] in ("comutador", "com_duplo")]
        simples = [x for x in sw if x[1] not in ("comutador", "com_duplo")]
        locais = list(dps)
        cl = {k: [] for k in range(max(1, len(locais)))}
        for x in simples:
            cl[0].append(x)
        if com:
            if len(locais) >= 2:
                for k, x in enumerate(com):
                    cl[k % len(locais)].append(x)
            else:
                metade = (len(com) + 1) // 2
                cl[0] += com[:metade]
                cl.setdefault("longe", []).extend(com[metade:])
        grupos_sw = []
        for k, itens in cl.items():
            if not itens:
                continue
            if k == "longe" or not dps:
                if dps:
                    b0, s0_, _s1 = dps[0]["em"][i]
                    alvo = b0.pt((s0_ + _s1) / 2)
                    cx_, cy_ = (s_["caixa"][0] + s_["caixa"][1]) / 2, (s_["caixa"][2] + s_["caixa"][3]) / 2
                    alvo = (2 * cx_ - alvo[0], 2 * cy_ - alvo[1])
                    b, s = livre_ponto(i, alvo)
                else:
                    b, s = maior_livre(i)
                grupos_sw.append(grupo(i, b, s - (min(len(itens), 4) - 1) * passo / 2, 1,
                                       [(it_, t, {}) for it_, t in itens]))
            else:
                b, st, dirc = junto_porta(i, dps[k], len(itens))
                grupos_sw.append(grupo(i, b, st, dirc, [(it_, t, {}) for it_, t in itens]))
        for item, t in fora:  # «(p/ext)»: outside the room, at the door
            v = dps[0] if dps else None
            j = next((j for j in (v["em"] if v else {}) if j != i), None)
            if v is None or j is None:
                b, s = maior_livre(i)
                grupos_sw.append(grupo(i, b, s, 1, [(item, t, {})]))
            else:
                b, st, dirc = junto_porta(j, v, 1)
                grupos_sw.append(grupo(j, b, st, dirc, [(item, t, {"de": i})]))
                P[-1]["sala"] = i
        if dps and dps[0]["ext"]:
            clusters_ext += [g for g in grupos_sw if g and g[0]["sala"] == i][:1]
        # -- shutter switches beside each window with a shutter
        n_est = it.get(E.get("estore", "Interruptor para estore"), 0)
        for v in [v for v in vaos if v["tipo"] != "porta" and v.get("estore") and i in v["salas"]][:n_est]:
            if i in v["em"]:
                b, s0, s1 = v["em"][i]
                s = b.perto(s1 + 0.1 + meia, meia)
                if s is None or abs(s - (s1 + 0.1 + meia)) > 0.6:
                    s = b.perto(s0 - 0.1 - meia, meia)
            else:
                b, s = livre_ponto(i, v["centro"])
            if s is None:
                b, s = livre_ponto(i, v["centro"])
            por(i, E.get("estore", "Interruptor para estore"), "int_estore", b, s, 1.6 * mm)
            b.tirar(s - meia, s + meia)
            usar(E.get("estore", "Interruptor para estore"))
        for k in [k for k in resto if tipo_de(k, sanit) == "int_estore"]:
            while resto[k] > 0:  # windows not matched on the outline
                b, s = maior_livre(i)
                por(i, k, "int_estore", b, s, 1.6 * mm)
                b.tirar(s - meia, s + meia)
                resto[k] -= 1
        # -- by the main entrance: video door phone beside the door, quadro and ATI on the nearest free wall
        if entrada is not None and entrada["abre"] == i:
            b, s0, s1 = entrada["em"][i]
            sh = entrada["dob"] - b.base
            for item in gerais:
                t = tipo_de(item, False)
                if t == "vp":
                    st = s0 - 0.15 - meia if abs(sh - s0) <= abs(sh - s1) else s1 + 0.15 + meia
                    s = b.perto(st, meia * 1.2)
                    bb, ss = (b, s) if s is not None else livre_ponto(i, b.pt(sh))
                    por(i, item, "vp", bb, ss, txt="VP")
                    bb.tirar(ss - meia * 1.3, ss + meia * 1.3)
            for item in gerais:
                t = tipo_de(item, False)
                if t in ("quadro", "ati"):
                    alvo = b.pt((s0 + s1) / 2)
                    bb, ss = livre_ponto(i, alvo, longe=0.8)
                    p = por(i, item, t, bb, ss, txt="ATI" if t == "ati" else "")
                    bb.tirar(ss - 2.6 * mm, ss + 2.6 * mm)
                    if t == "ati":
                        ati_pt = p
        # -- the kitchen along its worktop (C2503)
        if kitchen:
            bc = [bc for bc in bancadas if _dentro(bc["dentro"], s_["rects"])]
            bc = max(bc, key=lambda bc: math.dist(bc["de"], bc["ate"])) if bc else None
            bb = None
            if bc:
                horiz = abs(bc["de"][1] - bc["ate"][1]) < abs(bc["de"][0] - bc["ate"][0])
                lin = bc["de"][1] if horiz else bc["de"][0]
                cand = [b for b in B[i] if b.horiz == horiz and abs(b.coord - lin) < 0.4]
                bb = min(cand, key=lambda b: abs(b.coord - lin)) if cand else None
            if bb is None:  # no worktop read: the longest wall
                bb = max(B[i], key=lambda b: b.L)
                wa, wb = 0.15, bb.L - 0.15
            else:
                k = 0 if bb.horiz else 1
                wa = max(0.15, min(bc["de"][k], bc["ate"][k]) - bb.base)
                wb = min(bb.L - 0.15, max(bc["de"][k], bc["ate"][k]) - bb.base)
            Lw = wb - wa
            obs["bancadas"].append((bb, wa, wb))
            cx_item = next((k for k in it if k.startswith("Caixa de aparelhagem")), None)
            # the appliances in their order along the free parts of the worktop (a window over it takes its width);
            # fewer sockets in the standard: the plain worktop ones go first
            plano = [("FRIGORÍFICO", [("tomada", 30)]), ("FORNO + MICROONDAS", [("caixa", 110), ("tomada", 160)]),
                     ("", [("tomada", 110)]), ("PLACA + EXAUSTOR", [("caixa", 60), ("tomada", 200)]),
                     ("", [("tomada", 110)]), ("M.L.L.", [("tomada", 60)])]
            n_cx = resto.get(cx_item, 0) if cx_item else 0
            n_tm = resto.get("Tomada", 0)
            essenciais = sum(1 for rot, g in plano if rot for t, _a in g if t == "tomada")
            sobra = max(0, n_tm - essenciais)
            grupos = []
            for rot, g in plano:
                if not rot:
                    if sobra <= 0:
                        continue
                    sobra -= 1
                g2 = []
                for t, alt in g:
                    if t == "caixa":
                        if n_cx <= 0:
                            continue
                        n_cx -= 1
                    else:
                        if n_tm <= 0:
                            continue
                        n_tm -= 1
                    g2.append((t, alt))
                if g2:
                    grupos.append((rot, g2))
            # tall units and the hood need wall: packed side by side on the worktop wall's free parts; the sink
            # (M.L.L.) and the plain worktop sockets may go under a window over the worktop (sill above them)
            altos = [g for g in grupos if g[0] in ("FRIGORÍFICO", "FORNO + MICROONDAS", "PLACA + EXAUSTOR")]
            baixos = [g for g in grupos if g not in altos]
            janelas = [(max(a, wa), min(c, wb)) for a, c, v in bb.vaos if v["tipo"] != "porta" and min(c, wb) - max(a, wa) > 0.3]
            lugares = empacotar(bb, wa, wb, altos if janelas else grupos, passo)
            if janelas:
                Lj = sum(c - a for a, c in janelas)
                for k, g in enumerate(baixos):
                    t = (k + 0.5) * Lj / len(baixos)
                    for a, c in janelas:
                        if t <= c - a + 1e-9:
                            lugares.append((g, a + t))
                            break
                        t -= c - a
            for (rot, g2), ss in lugares:
                b2 = bb
                if ss is None:  # no room left on the worktop wall: the nearest free wall beside the worktop
                    b2, ss = livre_ponto(i, bb.pt(wa if len(lugares) % 2 else wb))
                w2 = len(g2) * passo / 2
                for k, (t, alt) in enumerate(g2):
                    item_k = cx_item if t == "caixa" else "Tomada"
                    usar(item_k)
                    por(i, item_k, t, b2, ss + (k - (len(g2) - 1) / 2) * passo, alt=alt)
                b2.tirar(ss - w2 - meia / 2, ss + w2 + meia / 2)
                if rot:
                    obs["rotulos"].append((b2, ss, rot))
        # -- bathroom: wall light over the washbasin, its socket at 110 cm, the towel rail's T.E.
        if sanit:
            bc = [bc for bc in bancadas if _dentro(bc["dentro"], s_["rects"])]
            if bc:
                bc = bc[0]
                b, s = livre_ponto(i, ((bc["de"][0] + bc["ate"][0]) / 2, (bc["de"][1] + bc["ate"][1]) / 2))
            else:
                b0 = dps[0]["em"][i][0] if dps else B[i][0]
                cx_, cy_ = (s_["caixa"][0] + s_["caixa"][1]) / 2, (s_["caixa"][2] + s_["caixa"][3]) / 2
                m = b0.pt(b0.L / 2)
                b, s = livre_ponto(i, (2 * cx_ - m[0], 2 * cy_ - m[1]))
            for item in [k for k in it if tipo_de(k, True) == "parede_int"]:
                while usar(item):
                    por(i, item, "parede_int", b, s)
                    b.tirar(s - meia * 1.3, s + meia * 1.3)
                    s2 = b.perto(s + 0.45, meia)
                    if s2 is not None and usar("Tomada"):
                        por(i, "Tomada", "tomada", b, s2, alt=110)
                        b.tirar(s2 - meia, s2 + meia)
        # -- AC (200 cm) with its box, PCVE, lavandaria machines
        for item in [k for k in it if tipo_de(k, sanit) == "ac"]:
            while usar(item):
                b, s = maior_livre(i)
                por(i, item, "tomada", b, s - 0.25, alt=200)
                por(i, item + " #caixa", "ac", b, s + 0.12, txt="AC")
                b.tirar(s - 0.25 - meia, s + 0.12 + 2.6 * mm)
        for item in [k for k in it if tipo_de(k, sanit) == "pcve"]:
            while usar(item):
                b, s = maior_livre(i)
                por(i, item, "pcve", b, s, txt="PCVE")
                b.tirar(s - 3 * mm, s + 3 * mm)
        if re.search(LAVAND, nm):
            b, s = maior_livre(i)
            for k, (alt, rot) in enumerate(((60, "M.L.R."), (60, "TQ"), (110, ""))):
                if not usar("Tomada"):
                    break
                ss = b.perto(s + (k - 1) * 0.7, meia)
                if ss is None:
                    resto["Tomada"] += 1
                    break
                por(i, "Tomada", "tomada", b, ss, alt=alt)
                b.tirar(ss - meia, ss + meia)
                if rot:
                    obs["rotulos"].append((b, ss, rot))
        # -- the rest: wall lights, sockets (30 cm; 110 cm in a bathroom), boxes of any other item
        tomadas = []
        for item in list(resto):
            t = tipo_de(item, sanit)
            if resto[item] <= 0 or t in ("foco", "teto", "cx", "px", "fx"):
                continue
            for b, s in espalhar(B[i], resto[item], meia):
                kw = {"alt": 110 if sanit else 30} if t == "tomada" else ({"alt": 110} if t == "te" else {})
                if t not in ("tomada", "te", "parede_int", "parede_ext", "caixa", "quadro") and t not in SWITCH:
                    kw["txt"] = t.upper() if t != "outro" else item.split()[0][:5].upper()
                p = por(i, item, t, b, s, **kw)
                b.tirar(s - meia, s + meia)
                if t == "tomada" and kw.get("alt") == 30:
                    tomadas.append(p)
            resto[item] = 0
        # -- telecom groups (Cx, Px, Fx) beside the sockets
        tel = {t: sum(n for k, n in it.items() if tipo_de(k, sanit) == t) for t in ("cx", "px", "fx")}
        nome_tel = {t: next((k for k in it if tipo_de(k, sanit) == t), t) for t in tel}
        ng = max(tel.values()) if tel else 0
        base_pts = tomadas or [p for p in P if p["sala"] == i and p["tipo"] == "tomada"]
        for g in range(ng):
            itens = [(nome_tel[t], t, {}) for t in ("cx", "px", "fx") if g < tel[t]]
            if base_pts:
                p0 = base_pts[min(len(base_pts) - 1, int((g + 0.5) * len(base_pts) / ng))]
                b, s0 = p0["_b"], p0["_s"]
                w = len(itens) * 2.3 * mm
                s = b.perto(s0 + meia + w / 2 + 0.3 * mm, w / 2)
                if s is None or abs(s - s0) > 0.8:
                    s = b.perto(s0 - meia - w / 2 - 0.3 * mm, w / 2)
                if s is None:
                    b, s = livre_ponto(i, (p0["x"], p0["y"]))
            else:
                b, s = maior_livre(i)
                w = len(itens) * 2.3 * mm
            gp = []
            for k, (item, t, kw) in enumerate(itens):
                gp.append(por(i, item, t, b, s - w / 2 + (k + 0.5) * 2.3 * mm))
            b.tirar(s - w / 2 - 0.3 * mm, s + w / 2 + 0.3 * mm)
            if gp:
                gp[0]["tubo"] = True
        # -- focos (grid) and ceiling points; the circuits
        fc = s_.get("focos_pts") or grelha_focos(s_, s_.get("focos_m2", 3.0))
        for p in fc[:it.get("Focos", len(fc))]:
            P.append(dict(sala=i, item="Focos", tipo="foco", x=p[0], y=p[1], ang=0.0, lig=p))
        for a_, b_ in zip(fc, fc[1:]):
            LIG.append(("circ", a_, b_))
        tetos = [k for k in it if tipo_de(k, sanit) == "teto"]
        n_teto = sum(it[k] for k in tetos)
        if n_teto:
            cx_, cy_ = (s_["caixa"][0] + s_["caixa"][1]) / 2, (s_["caixa"][2] + s_["caixa"][3]) / 2
            if obs["bancadas"] and obs["bancadas"][-1][0] in B[i]:  # over the island, in front of the worktop
                bb, wa, wb = obs["bancadas"][-1]
                c0, dd = bb.pt((wa + wb) / 2, 1.9), bb.d
            else:
                c0, dd = (cx_, cy_), (1.0, 0.0) if (s_["caixa"][1] - s_["caixa"][0]) >= (s_["caixa"][3] - s_["caixa"][2]) else (0.0, 1.0)
            tp = [(c0[0] + dd[0] * (k - (n_teto - 1) / 2) * 0.9, c0[1] + dd[1] * (k - (n_teto - 1) / 2) * 0.9) for k in range(n_teto)]
            for k, p in enumerate(tp):
                P.append(dict(sala=i, item=tetos[0] if len(tetos) == 1 else tetos[min(k, len(tetos) - 1)], tipo="teto",
                              x=p[0], y=p[1], ang=0.0, lig=p))
            for a_, b_ in zip(tp, tp[1:]):
                LIG.append(("circ", a_, b_))
            if fc:
                LIG.append(("curva", tp[0], min(fc, key=lambda q: math.dist(q, tp[0]))))
        for g in grupos_sw:
            if g and fc:
                q = g[0]["lig"]
                LIG.append(("curva", q, min(fc, key=lambda f: math.dist(f, q))))
        for p in [p for p in P if p["sala"] == i and p["tipo"] == "parede_int"]:
            sws = [g[0]["lig"] for g in grupos_sw if g]
            if sws:
                LIG.append(("curva", p["lig"], min(sws, key=lambda q: math.dist(q, p["lig"]))))

    # gerais with no main entrance (no outside door): on the largest room's longest free wall
    for item, n in gerais.items():
        falta = n - sum(1 for p in P if p["item"] == item)
        t = tipo_de(item, False)
        if t in ("es", "pat", "cam"):  # the ITED entries: below, from the ATI
            continue
        for _ in range(max(0, falta)):
            i = max(salas, key=lambda s_: s_["teto"])["id"]
            b, s = maior_livre(i)
            p = por(i, item, t, b, s, txt={"ati": "ATI", "vp": "VP"}.get(t, ""))
            b.tirar(s - 2.6 * mm, s + 2.6 * mm)
            if t == "ati":
                ati_pt = p
    # -- exterior wall lights: beside each outside door (handle side), the rest spread along the facades
    item_ext = next(iter(ext), None)
    n_ext = ext.get(item_ext, 0) if item_ext else 0
    exteriores = [w for w in paredes if w["ext"] and w["lado"]]
    luzes = []
    por_porta = (E.get("exterior") or {}).get("por_porta", 1)
    for v in [v for v in portas if v["ext"]]:
        w = next((w for w in exteriores if w["eixo"] == v["eixo"] and abs(w["c"] - v["c"]) < 0.05 and
                  w["a"] - 0.01 <= v["a"] and v["b"] <= w["b"] + 0.01), None)
        if w is None:
            continue
        for k in range(por_porta):
            if len(luzes) >= n_ext:
                break
            dirc = 1 if v["fecho"] >= (v["a"] + v["b"]) / 2 else -1
            s = (v["b"] if dirc > 0 else v["a"]) + dirc * (0.35 + k * 0.5)
            luzes.append((w, s))
    faces = []
    for w in exteriores:
        livres = [(w["a"] + 0.3, w["b"] - 0.3)]
        for a, b, _t in w["ab"]:
            nl = []
            for x0, x1 in livres:
                if b + 0.3 <= x0 or a - 0.3 >= x1:
                    nl.append((x0, x1))
                    continue
                if a - 0.3 > x0:
                    nl.append((x0, a - 0.3))
                if b + 0.3 < x1:
                    nl.append((b + 0.3, x1))
            livres = nl
        for w2, s in luzes:
            if w2 is w:
                livres = [seg for x0, x1 in livres for seg in ((x0, min(x1, s - 1.0)), (max(x0, s + 1.0), x1)) if seg[1] - seg[0] > 0.05]
        faces += [(w, a, b) for a, b in livres if b - a > 0.05]
    cxh = sum((w["a"] + w["b"]) / 2 if w["eixo"] == "x" else w["c"] for w in exteriores) / max(1, len(exteriores))
    cyh = sum(w["c"] if w["eixo"] == "x" else (w["a"] + w["b"]) / 2 for w in exteriores) / max(1, len(exteriores))
    faces.sort(key=lambda f: math.atan2(_pt_parede(f[0], (f[1] + f[2]) / 2, 0)[1] - cyh, _pt_parede(f[0], (f[1] + f[2]) / 2, 0)[0] - cxh))
    n_portas = len(luzes)
    n_f = n_ext - len(luzes)
    Lf = sum(b - a for _w, a, b in faces)
    for k in range(max(0, n_f)):
        t = (k + 0.5) * Lf / n_f
        for w, a, b in faces:
            if t <= b - a:
                luzes.append((w, a + t))
                break
            t -= b - a
    sws = [p["lig"] for p in P if p["tipo"] in INTERRUPTORES]
    ext_pts = []
    for k, (w, s) in enumerate(luzes):
        d = w["lado"] * w["t"] / 2
        x, y = _pt_parede(w, s, d)
        ang = (math.pi / 2 if w["lado"] > 0 else -math.pi / 2) if w["eixo"] == "x" else (0.0 if w["lado"] > 0 else math.pi)
        lig = _pt_parede(w, s, d + w["lado"] * 1.6 * mm)
        P.append(dict(sala=None, item=item_ext, tipo="parede_ext", x=x, y=y, ang=ang, lig=lig, porta=k < n_portas))
        ext_pts.append(P[-1])
    linhas = {}
    for p in ext_pts:  # the lights on one facade line (same face, same side)
        linhas.setdefault((round(p["ang"], 3), round(p["y"] if abs(math.sin(p["ang"])) > 0.5 else p["x"], 2)), []).append(p)
    for ps in linhas.values():
        ps.sort(key=lambda p: p["x"] + p["y"])
        for a_, b_ in zip(ps, ps[1:]):
            if math.dist(a_["lig"], b_["lig"]) < 7.0:
                LIG.append(("ext", a_["lig"], b_["lig"]))
        # the line's nearest light to a switch at an outside door (C2503: «p/exterior»), else to a switch close by
        for alvos_, lim in (([g[0]["lig"] for g in clusters_ext], 6.0), (sws, 3.0)):
            if alvos_:
                d, p, q = min(((math.dist(q, p["lig"]), p, q) for p in ps for q in alvos_), key=lambda t: t[0])
                if d < lim:
                    LIG.append(("ext", p["lig"], q))
                    break
    # -- telecom conduits from the ATI
    if ati_pt is not None:
        for p in P:
            if p.get("tubo"):
                LIG.append(("tubo", ati_pt["lig"], p["lig"]))
    # -- ITED entries (C2503 legend: ES, PAT, CAM). A fixed rule of the standard (user 2026-12-17 «Regra fixa no
    # padrão», «mas depois pode estar sujeita a alterações se assim foi decidi ou indicado»): a house changes it in its
    # config «camadas» -> mapa_eletricidade (ited positions, or an item set to null to leave it out).
    # ES: the underground entry conduit, from the ATI straight out through the nearest exterior wall to the CAM (the
    # multi-operator access box, outside: at the lot boundary on site); PAT: the top aerial passage conduit, from the
    # ATI to where the antennas go (by default the far wall of the largest room), as C2503 draws them.
    obs["ited"] = []
    IT = E.get("ited") or {}
    itens = {tipo_de(k): k for k in gerais if tipo_de(k) in ("es", "pat", "cam")}
    if itens and ati_pt is not None:
        a0 = ati_pt["lig"]
        lim = getattr(V, "lim", None)

        def na_folha(q):
            if not lim:
                return True
            x, y = V.p(*q)
            return lim[0] <= x <= lim[2] and lim[1] <= y <= lim[3]

        best = None
        for w in paredes:
            if not (w["ext"] and w["lado"]) or w["b"] - w["a"] < 0.5:
                continue
            u, v = (a0[0], a0[1]) if w["eixo"] == "x" else (a0[1], a0[0])
            face = w["c"] + w["lado"] * w["t"] / 2
            if (face - v) * w["lado"] < -0.01:  # the ATI must be on the wall's inner side
                continue
            s = min(max(u, w["a"] + 0.25), w["b"] - 0.25)
            d = abs(face - v) + abs(s - u)
            if best is None or d < best[0]:
                best = (d, w, s)
        es_cfg, cam_cfg, pat_cfg = IT.get("es") or {}, IT.get("cam") or {}, IT.get("pat") or {}
        if best and ("es" in itens or "cam" in itens):
            _d, w, s = best
            ang = (math.pi / 2 if w["lado"] > 0 else -math.pi / 2) if w["eixo"] == "x" else (0.0 if w["lado"] > 0 else math.pi)
            if cam_cfg.get("em"):
                p_cam = tuple(cam_cfg["em"])
            else:
                f = es_cfg.get("fora_m", 1.5)
                p_cam = _pt_parede(w, s, w["lado"] * (w["t"] / 2 + f))
                while not na_folha(p_cam) and f > 0.6:
                    f -= 0.1
                    p_cam = _pt_parede(w, s, w["lado"] * (w["t"] / 2 + f))
            p_in = _pt_parede(w, s, -w["lado"] * w["t"] / 2)
            if "es" in itens:
                obs["ited"].append(([a0, p_in, p_cam], es_cfg.get("rotulo", "ES / 1XØ50")))
                P.append(dict(sala=None, item=itens["es"], tipo="es", x=p_cam[0], y=p_cam[1], ang=ang, lig=p_cam))
            if "cam" in itens:
                P.append(dict(sala=None, item=itens["cam"], tipo="cam", x=p_cam[0], y=p_cam[1], ang=ang, lig=p_cam,
                              txt="CAM"))
        if "pat" in itens:
            if pat_cfg.get("ate"):
                p_pat = tuple(pat_cfg["ate"])
            else:
                i = max(salas, key=lambda s_: s_["teto"])["id"]
                bc = {id(bb) for bb, _wa, _wb in obs["bancadas"]}  # not over the kitchen worktop (the hood's duct)
                b = max([b for b in B[i] if id(b) not in bc and b.L > 0.6] or B[i], key=lambda b: math.dist(b.pt(b.L / 2), a0))
                p_pat = b.pt(b.L / 2, 1.6 * mm)
            obs["ited"].append(([a0, p_pat], pat_cfg.get("rotulo", "PAT / 1XØ40")))
            P.append(dict(sala=None, item=itens["pat"], tipo="pat", x=p_pat[0], y=p_pat[1], ang=0.0, lig=p_pat))
    obs["bordas"] = B
    return P, LIG, obs


def empacotar(b, wa, wb, grupos, passo):
    """Groups [(rot, [(tipo, alt)])] side by side, in order, on the free parts of b between wa and wb:
    [((rot, g), s centre or None when it does not fit)]."""
    partes = [(max(a, wa), min(c, wb)) for a, c in b.livre if min(c, wb) - max(a, wa) > passo * 0.9]
    out, k = [], 0
    cur = partes[0][0] if partes else None
    for g in grupos:
        w = len(g[1]) * passo
        lugar = None
        while k < len(partes):
            a, c = partes[k]
            st = max(cur, a)
            if st + w <= c + 1e-9:
                lugar, cur = st + w / 2, st + w + passo * 0.35
                break
            k += 1
            cur = partes[k][0] if k < len(partes) else None
        out.append((g, lugar))
    return out


def ao_longo(b, wa, wb, n, meia):
    """n positions in order along b between wa and wb, evenly over its free parts (all of wa..wb if none is free)."""
    segs = [(max(a, wa) + meia, min(c, wb) - meia) for a, c in b.livre]
    segs = [(a, c) for a, c in segs if c >= a]
    L = sum(c - a for a, c in segs)
    if n <= 0:
        return []
    if L <= 1e-6:
        return [wa + (k + 0.5) * (wb - wa) / n for k in range(n)]
    out = []
    for k in range(n):
        t = (k + 0.5) * L / n
        for a, c in segs:
            if t <= c - a + 1e-9:
                out.append(a + t)
                break
            t -= c - a
    return out


def espalhar(bordas, n, meia):
    """n positions spread evenly along the free parts of a room's outline: [(borda, s)]."""
    segs = [(b, a + meia, c - meia) for b in bordas for a, c in b.livre if c - a >= 2 * meia]
    L = sum(c - a for _b, a, c in segs)
    if n <= 0:
        return []
    if L <= 0:
        b = max(bordas, key=lambda b: b.L)
        return [(b, b.L * (k + 0.5) / n) for k in range(n)]
    out = []
    for k in range(n):
        t = (k + 0.5) * L / n
        for b, a, c in segs:
            if t <= c - a + 1e-9:
                out.append((b, a + t))
                break
            t -= c - a
    return out


def tipo_de(item, sanit=False):
    """The C2503 symbol of a table item."""
    k = item.lower()
    if k.startswith("focos") or k.startswith("foco"):
        return "foco"
    if "ponto de luz na parede" in k:
        return "parede_ext" if "ext" in k else "parede_int"
    if "luz no teto" in k or "luz de teto" in k:
        return "teto"
    if "estore" in k:
        return "int_estore"
    if "ventila" in k:
        return "int_vent"
    if k.startswith("comutador de escada duplo"):
        return "com_duplo"
    if k.startswith("comutador"):
        return "comutador"
    if k.startswith("interruptor duplo"):
        return "int_duplo"
    if k.startswith("interruptor"):
        return "int_vent" if sanit and "(p/ext" not in k else "int_simples"
    if "coaxial" in k:
        return "cx"
    if "rj45" in k or "par de cobre" in k:
        return "px"
    if "fibra" in k:
        return "fx"
    if k.startswith("caixa de aparelhagem"):
        return "caixa"
    if "toalheiro" in k or "(t.e.)" in k or "estanque" in k:
        return "te"
    if "(p/ac)" in k:
        return "ac"
    if "saliente" in k:
        return "saliente"
    if k.startswith("tomada"):
        return "tomada"
    if k.startswith("es ") or k.startswith("es(") or "entrada subterr" in k:
        return "es"
    if k.startswith("pat") or "passagem a" in k:
        return "pat"
    for pref, t in (("pcve", "pcve"), ("quadro", "quadro"), ("ati", "ati"), ("vp", "vp"), ("cam", "cam")):
        if k.startswith(pref):
            return t
    return "outro"


# ============================================================================ drawing
def _hachura(r, passo=0.85):
    """45° hatch segments of the paper rectangle r [(x, y)...], in a global phase (pieces that overlap match)."""
    X0, X1 = min(p[0] for p in r), max(p[0] for p in r)
    Y0, Y1 = min(p[1] for p in r), max(p[1] for p in r)
    segs = []
    k = math.ceil((X0 - Y1) / passo) * passo
    while k <= X1 - Y0:
        a, b = max(X0, Y0 + k), min(X1, Y1 + k)
        if b > a:
            segs.append(((a, a - k), (b, b - k)))
        k += passo
    return segs


def _curva(p, q, f=0.18, n=14, longe_de=None):
    """Quadratic arc p -> q bulging by f of its length (to the side away from longe_de, when given)."""
    mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
    dx, dy = q[0] - p[0], q[1] - p[1]
    c = (mx - dy * f, my + dx * f)
    if longe_de is not None and math.dist((mx + dy * f, my - dx * f), longe_de) > math.dist(c, longe_de):
        c = (mx + dy * f, my - dx * f)
    return [((1 - t) ** 2 * p[0] + 2 * (1 - t) * t * c[0] + t ** 2 * q[0],
             (1 - t) ** 2 * p[1] + 2 * (1 - t) * t * c[1] + t ** 2 * q[1]) for t in (i / n for i in range(n + 1))]


def _aparar(pts, a, b):
    """The polyline without its first a and last b millimetres (lines stop at the symbols)."""
    def corta(pts, d):
        out = list(pts)
        while len(out) > 1 and d > 0:
            l = math.dist(out[0], out[1])
            if l > d:
                f = d / l
                out[0] = (out[0][0] + (out[1][0] - out[0][0]) * f, out[0][1] + (out[1][1] - out[0][1]) * f)
                return out
            d -= l
            out.pop(0)
        return out
    pts = corta(pts, a)
    return corta(pts[::-1], b)[::-1]


def desenhar_planta(pg, V, salas, paredes, vaos, pontos, ligacoes, obs):
    """The plan in C2503's style with every point."""
    k = V.k
    # worktops (kitchen units every 60 cm) and their labels
    for bb, wa, wb in obs["bancadas"]:
        r = [V.p(*bb.pt(wa)), V.p(*bb.pt(wb)), V.p(*bb.pt(wb, 0.6)), V.p(*bb.pt(wa, 0.6))]
        pg.poli(r, True, esp=0.13, cor=MOBILIA)
        s = wa + 0.6
        while s < wb - 0.05:
            pg.linha(*V.p(*bb.pt(s)), *V.p(*bb.pt(s, 0.6)), 0.1, MOBILIA)
            s += 0.6
    for bb, s, rot in obs["rotulos"]:
        partes = rot.split(" + ")
        partes = [partes[0] + " +", partes[1]] if len(partes) == 2 else partes
        for j, pt_ in enumerate(partes):
            _texto_c(pg, V.p(*bb.pt(s, 0.3 + j * 2.0 / V.k)), pt_, 1.2, LINHA, math.degrees(bb.ang) - 90)
    # room names (narrow, grey), clear of the focos
    for s_ in salas:
        x0, x1, y0, y1 = s_["caixa"]
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if not _dentro((cx, cy), s_["rects"], 0.0):
            cx, cy = s_["centro"]
        tam = 3.4
        while tam > 1.6 and largura(s_["nome"], tam, estreito=0.78) > (x1 - x0) * k * 0.7:
            tam -= 0.2
        fc = [(p["x"], p["y"]) for p in pontos if p["sala"] == s_["id"] and p["tipo"] in ("foco", "teto")]
        hw = largura(s_["nome"], tam, estreito=0.78) / k / 2 + 0.15
        for _ in range(6):  # off the focos and the dotted line of their row
            perto = [q for q in fc if abs(q[1] - cy) < tam / k * 0.9 and (abs(q[0] - cx) < hw or
                     sum(1 for r in fc if abs(r[1] - q[1]) < 0.05) > 1)]
            if not perto:
                break
            cy += (0.45 if cy >= perto[0][1] else -0.45)
            cy = min(max(cy, y0 + 0.3), y1 - 0.3)
        x, y = V.p(cx, cy)
        pg.texto(x, y - tam * 0.36, s_["nome"], tam, PAREDE, alinh="c", estreito=0.78)
    # circuits under the walls and symbols (the outside ones bulging away from the house)
    we = [w for w in paredes if w["ext"]] or paredes
    centro = V.p(sum((w["a"] + w["b"]) / 2 if w["eixo"] == "x" else w["c"] for w in we) / max(1, len(we)),
                 sum(w["c"] if w["eixo"] == "x" else (w["a"] + w["b"]) / 2 for w in we) / max(1, len(we)))
    for kind, p, q in ligacoes:
        a, b = V.p(*p), V.p(*q)
        if math.dist(a, b) < 1.0:
            continue
        if kind == "circ":
            pts = [a, b]
        else:
            pts = _curva(a, b, {"tubo": 0.08, "ext": 0.1}.get(kind, 0.16), longe_de=centro if kind == "ext" else None)
        pts = _aparar(pts, 1.0, 1.0)
        if len(pts) < 2:
            continue
        if kind == "tubo":
            pg.poli(pts, False, esp=0.22, cor=MOBILIA, tracejado=[1.4, 0.9])
            m = pts[len(pts) // 2]
            pg.texto(m[0] + 0.6, m[1] + 0.6, "Ø25", 1.2, LINHA, estreito=EST)
        else:
            pg.poli(pts, False, esp=0.3, cor=MAGENTA if kind == "ext" else LINHA, tracejado=[0.01, 0.95], ponta=1)
    for pts_w, rot in obs.get("ited", []):
        pts = _aparar([V.p(*q) for q in pts_w], 1.2, 0.0)
        if len(pts) < 2:
            continue
        pg.poli(pts, False, esp=0.25, cor=MOBILIA, tracejado=[3.2, 1.0])
        a, b = max(zip(pts, pts[1:]), key=lambda ab: math.dist(*ab))
        ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        m = (a[0] + (b[0] - a[0]) * 0.55, a[1] + (b[1] - a[1]) * 0.55)
        nx, ny = -math.sin(math.radians(ang)), math.cos(math.radians(ang))
        _texto_c(pg, (m[0] + nx * 1.4, m[1] + ny * 1.4), rot, 1.5, MOBILIA, ang)
    # walls: outlines, white, hatch (pieces between the openings)
    pecas = []
    for w in paredes:
        cortes = sorted((a, b) for a, b, _t in w["ab"])
        s = w["a"]
        for a, b in cortes:
            if a > s + 1e-6:
                pecas.append(_ret(w, s, a))
            s = max(s, b)
        if w["b"] > s + 1e-6:
            pecas.append(_ret(w, s, w["b"]))
    pp = [[V.p(*q) for q in r] for r in pecas]
    for r in pp:
        pg.poli(r, True, esp=0.55, cor=PAREDE)
    for r in pp:
        pg.poli(r, True, esp=0.0, cor=None, preench=BRANCO)
    pg.segmentos([sg for r in pp for sg in _hachura(r)], 0.1, TRAMA)
    # windows (thin lines across the opening) and doors (leaf and swing)
    for w in paredes:
        for a, b, t in w["ab"]:
            if t == "porta":
                p0, p1 = V.p(*_pt_parede(w, a, 0)), V.p(*_pt_parede(w, b, 0))
                pg.linha(*p0, *p1, 0.1, LINHA, tracejado=[0.8, 0.5])
                continue
            for d, e_, cor in ((-w["t"] / 2, 0.16, PAREDE), (w["t"] / 2, 0.16, PAREDE), (-0.025, 0.1, LINHA), (0.025, 0.1, LINHA)):
                pg.linha(*V.p(*_pt_parede(w, a, d)), *V.p(*_pt_parede(w, b, d)), e_, cor)
    for v in vaos:
        if v["tipo"] != "porta" or not v.get("abre") or v["abre"] not in v["em"]:
            continue
        b, _s0, _s1 = v["em"][v["abre"]]
        h, l = v["dob"] - b.base, v["fecho"] - b.base
        larg = abs(l - h)
        H, Lp = b.pt(h), b.pt(l)
        F = b.pt(h, larg)
        pg.linha(*V.p(*H), *V.p(*F), 0.13, LINHA)
        a0 = math.atan2(Lp[1] - H[1], Lp[0] - H[0])
        a1 = math.atan2(F[1] - H[1], F[0] - H[0])
        da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        pg.poli([V.p(H[0] + larg * math.cos(a0 + da * i / 16), H[1] + larg * math.sin(a0 + da * i / 16)) for i in range(17)],
                False, esp=0.1, cor=LINHA)
    # the points
    for p in pontos:
        x, y = V.p(p["x"], p["y"])
        if p["tipo"] in INTERRUPTORES or p["tipo"] == "int_estore":
            x, y = V.p(*p["lig"])
        simbolo(pg, p, x, y, p["ang"])


LEGENDA = [
    [("foco", "Foco - 2700K"), ("parede_int", "Ponto de luz na parede - interior"),
     ("parede_ext", "Ponto de luz na parede - exterior"), ("teto", "Ponto de luz no teto")],
    [("tomada30", "Tomada a 30cm do pav. acabado"), ("tomada60", "Tomada a 60cm do pav. acabado"),
     ("tomada110", "Tomada a 110cm do pav. acabado"), ("tomada160", "Tomada a 160cm do pav. acabado")],
    [("tomada180", "Tomada a 180cm do pav. acabado"), ("tomada200", "Tomada a 200cm do pav. acabado"),
     ("te", "Tomada estanque (T.E.) a 110cm do pav. acabado"), ("saliente", "Tomada saliente a 30cm do pav. acabado")],
    [("int_simples", "Interruptor simples"), ("int_duplo", "Interruptor duplo"),
     ("int_vent", "Interruptor ventilação mecânica"), ("int_estore", "Interruptor para estore")],
    [("comutador", "Comutador de escada"), ("com_duplo", "Comutador de escada duplo"),
     ("caixa60", "Caixa de aparelhagem embebida a 60cm do pav. acabado"),
     ("caixa110", "Caixa de aparelhagem embebida a 110cm do pav. acabado")],
    [("pcve", "Posto de carregamento de veículos elétricos"), ("cx", "Caixa de aparelhagem para tomada coaxial"),
     ("px", "Caixa de aparelhagem p/ tomada dupla de par de cobre (RJ45)"),
     ("fx", "Caixa de aparelhagem para tomada fibra óptica")],
    [("ati", "Armário de telecomunicações individual"), ("quadro", "Quadro elétrico"),
     ("vp", "Caixa de aparelhagem para vídeo porteiro"), ("cam", "Caixa de acesso multioperador")],
    [("ac", "Pré-instalação para ar condicionado"), ("ES", "Entrada subterrânea"),
     ("PAT", "Passagem aérea de topo, com ligação ao local da instalação das antenas"),
     ("circ", "Circuito de iluminação (tubo Ø25 tracejado: telecomunicações)")],
]


def legenda(pg, x0, y0, x1, y1, notas):
    """The strip under the plan: the notes, then the C2503 legend in columns of four."""
    from ferramentas.documentos.folha import _quebrar
    pg.linha(5, y1, x0 + (x1 - x0), y1, 0.25, (0, 0, 0))
    y = y1 - 4.0
    wn = 84.0
    for nota in notas:
        cab, _, corpo = nota.partition(":") if nota.upper().startswith("NOTA") else ("", "", nota)
        cab = (cab + ":") if cab else ""
        xc = x0 + 2
        if cab:
            pg.texto(xc, y, cab, 1.75, TEXTO, negrito=True, estreito=EST)
            xc += largura(cab + " ", 1.75, True, EST)
        linhas = _quebrar(corpo.strip(), 1.75 * EST, wn - (xc - x0))
        for j, ln in enumerate(linhas):
            pg.texto(xc if j == 0 else x0 + 2, y, ln, 1.75, TEXTO, estreito=EST)
            y -= 2.45
        y -= 0.6
    xl = x0 + wn + 4
    wcol = (x1 - xl) / len(LEGENDA)
    for c, col in enumerate(LEGENDA):
        for r_, (cod, txt) in enumerate(col):
            xs, ys = xl + c * wcol + 3.0, y1 - 6.0 - r_ * 8.4
            _icone(pg, cod, xs, ys)
            linhas = _quebrar(txt, 1.6 * EST, wcol - 8.5)[:2]
            for j, ln in enumerate(linhas):
                pg.texto(xs + 4.2, ys - 0.55 + (len(linhas) - 1) * 1.15 - j * 2.3, ln, 1.6, TEXTO, estreito=EST)


def _icone(pg, cod, x, y):
    up = math.pi / 2
    if cod.startswith("tomada"):
        s_tomada(pg, x, y - 1.3, up, COR_ALTURA[int(cod[6:])])
    elif cod in ("te", "saliente"):
        s_tomada(pg, x, y - 1.6, up, LARANJA if cod == "te" else AMARELO, te=cod == "te", saliente=cod == "saliente")
    elif cod.startswith("caixa"):
        s_caixa(pg, x, y - 0.95, up, COR_ALTURA[int(cod[5:])])
    elif cod in ("parede_int", "parede_ext"):
        s_parede(pg, x, y + 0.5, -up, AMARELO if cod == "parede_int" else CIANO)
    elif cod == "foco":
        s_foco(pg, x, y)
    elif cod == "teto":
        s_teto(pg, x, y)
    elif cod in SWITCH:
        cor, br, ri = SWITCH[cod]
        s_interruptor(pg, x - 0.4, y - 0.4, cor, br, ri)
    elif cod == "quadro":
        s_quadro(pg, x, y - 1.15, up)
    elif cod in ("cx", "px", "fx"):
        s_rotulo(pg, x, y - 1.15, up, cod.capitalize() + ".", pequena=True)
    elif cod in ("ES", "PAT"):
        pg.texto(x, y - 0.6, cod, 1.8, AMARELO, alinh="c", estreito=EST)
    elif cod == "circ":
        pg.poli([(x - 2.2, y), (x + 2.2, y)], False, esp=0.3, cor=LINHA, tracejado=[0.01, 0.95], ponta=1)
        pg.poli([(x - 2.2, y - 1.4), (x + 2.2, y - 1.4)], False, esp=0.22, cor=MOBILIA, tracejado=[1.0, 0.6])
    else:
        s_rotulo(pg, x, y - 1.25, up, {"pcve": "PCVE", "ati": "ATI", "vp": "VP", "cam": "CAM", "ac": "AC"}.get(cod, cod.upper()))

"""Black texels in a baked light map: find them and fill them from the lit texels around them (numpy only).

Cycles bakes each texel at its centre on the surface. Where a piece runs into a neighbour (a cushion against the next
cushion, piping inside the seat, a window frame set into the wall, a skirting into the floor) the texels whose centre
lies inside the neighbour see nothing and bake black; drawn with bilinear filtering they show as black specks and
lines along every edge where two pieces meet (T2 final, user 2026-12-15: «linhas pretas nas arestas dos objetos e das
paredes e janelas»). Real interior light is never black (some bounce reaches every visible point), so a texel far
below its surroundings is a hole, not a shadow: it takes the mean light of the lit texels nearest to it (push-pull),
(only near the lit texels: a piece that bakes black as a whole stays black, see buracos_cru).

Used by exportar_web.cozer_luz on the raw bake (before denoising) and by preencher_luz.py on finished _lm.jpg files.
"""
import numpy as np


def _crescer(m, n):
    """The mask grown by n texels (8-neighbourhood)."""
    for _ in range(n):
        g = m.copy()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dy or dx:
                    g |= np.roll(np.roll(m, dy, 0), dx, 1)
        m = g
    return m


def _canal(v, mau, fonte=None):
    """One channel: each bad texel takes the mean of the good texels (fonte; default: all but the bad) in the smallest
    2^k block around it that has one."""
    h, w = v.shape
    niveis = []
    fonte = ~mau if fonte is None else fonte
    s = np.where(fonte, v, 0.0).astype(np.float32)
    c = fonte.astype(np.float32)
    while True:
        niveis.append((s, c))
        hh, ww = s.shape
        if hh == 1 and ww == 1:
            break
        if hh % 2 or ww % 2:                       # odd side: pad with an empty row / column
            s = np.pad(s, ((0, hh % 2), (0, ww % 2)))
            c = np.pad(c, ((0, hh % 2), (0, ww % 2)))
            hh, ww = s.shape
        s = s.reshape(hh // 2, 2, ww // 2, 2).sum(axis=(1, 3))
        c = c.reshape(hh // 2, 2, ww // 2, 2).sum(axis=(1, 3))
    s, c = niveis[-1]
    val = s / np.maximum(c, 1e-9)
    for s, c in reversed(niveis[:-1]):
        hh, ww = s.shape
        cima = np.repeat(np.repeat(val, 2, axis=0), 2, axis=1)[:hh, :ww]
        val = np.where(c > 0, s / np.maximum(c, 1e-9), cima)
    return np.where(mau, val[:h, :w], v)


def preencher(px, mau, fonte=None):
    """px: H x W x C (C >= 3, changed in place on the first three channels); mau: H x W bool, the texels to refill;
    fonte: the texels to take from (default: all the others). Returns how many texels were refilled."""
    for k in range(3):
        px[..., k] = _canal(px[..., k], mau, fonte)
    return int(mau.sum())


def _encolher(m, n):
    """The mask shrunk by n texels."""
    return ~_crescer(~m, n)


def _alvo(escuro, aceso, raio, fino, cobre=None):
    """The black texels to refill: those within raio of a lit texel (a contact line pulled onto the visible side by
    bilinear filtering) and those of a black patch thinner than 2 x fino + 1 texels (piping sunk between two cushions,
    a strip that bakes black as a whole but still shows as a black line). A black patch wider than that (a piece black
    as a whole: a black shower head filled from the islands beside it turned grey, T2 2026-12-15) keeps its black: the
    gate's business (LUZ PRETA), not a hole's. cobre (the texels the faces cover): the width is measured on the
    pieces only — a black strip sits in the empty (black) map and would read wide with it — and the empty map is left
    as it is."""
    if cobre is not None:
        escuro = escuro & cobre
    largo = _crescer(_encolher(escuro, fino), fino)
    return escuro & (_crescer(aceso, raio) | ~largo), largo


def buracos_cru(px, rel=1e-3, raio=2, fino=3, cobre=None):
    """Holes in a raw float bake. Returns (escuro, furos): escuro, every texel below rel x the bright end of the map
    (no lit interior point is that dark: inside a neighbour, the empty map, a whole piece that bakes black); furos, the
    ones to refill (_alvo)."""
    lum = px[..., :3].mean(axis=2)
    ref = float(np.percentile(lum[lum > 0], 99.7)) if (lum > 0).any() else 1.0
    escuro = lum < rel * ref
    return escuro, _alvo(escuro, lum > 3 * rel * ref, raio, fino, cobre)[0]


def buracos_jpg(px, limiar=10 / 255, luz=12 / 255, raio=2, fino=3, margem=1, cobre=None):
    """Holes in a finished light map (sRGB 0..1), as buracos_cru: texels at or below limiar on every channel (~0.3 % of
    K in linear light: the denoiser leaves the black strips at 4-10/255; a dim corner of a dark bathroom sits there
    too, but wide, so _alvo keeps it), the ones _alvo picks, grown by margem over the dark fringe (<= luz) the JPEG and
    the denoiser leave, never into a wide black patch (nor, with cobre, into the empty map)."""
    m = px[..., :3].max(axis=2)
    aceso = m > luz
    alvo, largo = _alvo(m <= limiar, aceso, raio, fino, cobre)
    r = _crescer(alvo, margem) & ~aceso & ~(largo & ~alvo)
    return r & cobre if cobre is not None else r


def _filtro(v, n, f):
    """Separable n x n max / min filter (f = np.maximum or np.minimum)."""
    r = n // 2
    for eixo in (0, 1):
        o = v.copy()
        for d in range(1, r + 1):
            o = f(o, np.roll(v, d, eixo))
            o = f(o, np.roll(v, -d, eixo))
        v = o
    return v


def pontos_jpg(px, tam=5, razao=1.6, margem=1, limiar=3 / 255, cobre=None):
    """Specks in a finished light map (sRGB 0..1): a hole of one or two texels that the denoiser softened to a dark
    grey instead of black. A grey closing (max then min filter, tam x tam) lifts every dark feature smaller than tam
    texels and keeps the larger ones (a shadow, a dark corner: a step edge comes back unchanged); a texel the closing
    lifts by more than razao is a speck. Grown by margem; never a pure black texel (the empty map between the islands,
    a piece black as a whole: buracos_jpg's)."""
    lum = px[..., :3].mean(axis=2)
    fecho = _filtro(_filtro(lum, tam, np.maximum), tam, np.minimum)
    r = _crescer(fecho > razao * np.maximum(lum, 1e-4), margem) & (px[..., :3].max(axis=2) > limiar)
    return r & cobre if cobre is not None else r


def caixas(uv, H, W, folga=8):
    """H x W bool: the texel boxes of triangles given by their UVs (T x 3 x 2, 0..1), grown by folga texels (the bake
    margin). Marks what must keep its baked value: the pieces that bake no diffuse light at all (metals, glass, lamps
    are drawn by the page with their own material; their light is 0 by design, not a hole)."""
    m = np.zeros((H, W), dtype=bool)
    P = np.stack([uv[..., 0] * W - 0.5, uv[..., 1] * H - 0.5], axis=-1)
    lo = np.floor(P.min(axis=1) - folga).astype(int)
    hi = np.ceil(P.max(axis=1) + folga).astype(int)
    lo = np.maximum(lo, 0)
    hi = np.minimum(hi, [W - 1, H - 1])
    for (x0, y0), (x1, y1) in zip(lo, hi):
        if x1 >= x0 and y1 >= y0:
            m[y0:y1 + 1, x0:x1 + 1] = True
    return m


def cobertura(uv, H, W, folga=0.5, bloco=200000):
    """H x W bool: the texels the triangles cover (UVs T x 3 x 2, 0..1; a texel counts when its centre lies within folga
    texels of the triangle), small triangles in vectorised batches by box size, the big ones one by one."""
    m = np.zeros((H, W), dtype=bool)
    P = np.stack([uv[..., 0] * W - 0.5, uv[..., 1] * H - 0.5], axis=-1).astype(np.float64)
    lo = np.clip(np.floor(P.min(axis=1) - folga).astype(np.int64), 0, [W - 1, H - 1])
    hi = np.clip(np.ceil(P.max(axis=1) + folga).astype(np.int64), 0, [W - 1, H - 1])
    tam = (hi - lo + 1).max(axis=1)
    feito = np.zeros(len(P), dtype=bool)

    def dentro(Pt, X, Y):
        a, b, c = Pt[:, 0, None, :], Pt[:, 1, None, :], Pt[:, 2, None, :]
        area = (b[..., 0] - a[..., 0]) * (c[..., 1] - a[..., 1]) - (b[..., 1] - a[..., 1]) * (c[..., 0] - a[..., 0])
        sg = np.where(area >= 0, 1.0, -1.0)
        ok = np.ones(X.shape, dtype=bool)
        for e0, e1 in ((b, c), (c, a), (a, b)):
            ev = e1 - e0
            ln = np.hypot(ev[..., 0], ev[..., 1])
            d = sg * (ev[..., 0] * (Y - e0[..., 1]) - ev[..., 1] * (X - e0[..., 0])) / np.maximum(ln, 1e-9)
            ok &= (d >= -folga) | (ln < 1e-9)
        return ok | (np.abs(area) < 1e-6)       # a sliver: its box
    for s in (1, 2, 3, 4, 6, 8, 12, 16, 24, 32):
        sel = np.nonzero(~feito & (tam <= s))[0]
        feito[sel] = True
        gy, gx = np.meshgrid(np.arange(s), np.arange(s), indexing="ij")
        gx, gy = gx.ravel(), gy.ravel()
        for i in range(0, len(sel), max(1, bloco // (s * s))):
            k = sel[i:i + max(1, bloco // (s * s))]
            X = lo[k, 0, None] + gx[None, :]
            Y = lo[k, 1, None] + gy[None, :]
            ok = (X <= hi[k, 0, None]) & (Y <= hi[k, 1, None]) & dentro(P[k], X, Y)
            m[Y[ok], X[ok]] = True
    for k in np.nonzero(~feito)[0]:
        X, Y = np.meshgrid(np.arange(lo[k, 0], hi[k, 0] + 1), np.arange(lo[k, 1], hi[k, 1] + 1))
        X, Y = X.ravel()[None, :], Y.ravel()[None, :]
        ok = dentro(P[k:k + 1], X, Y)
        m[Y[ok], X[ok]] = True
    return m


def _caixa(v, r):
    """Box mean of side 2r+1 along both axes (cumulative sums; edges clamped)."""
    for eixo in (0, 1):
        c = np.cumsum(np.pad(v, [(r + 1, r) if a == eixo else (0, 0) for a in (0, 1)], mode="edge"), axis=eixo, dtype=np.float64)
        n = v.shape[eixo]
        hi = np.take(c, np.arange(2 * r + 1, n + 2 * r + 1), axis=eixo)
        lo = np.take(c, np.arange(0, n), axis=eixo)
        v = ((hi - lo) / (2 * r + 1)).astype(np.float32)
    return v


def alisar(px, m, raio=4, passos=2):
    """Smooths the light inside mask m only (a plain lacquer's blotches, a denoiser's marbling on narrow islands): a
    normalised box blur, twice, that takes no texel outside m — the light of the next piece never comes in. Changes px
    in place; returns the number of texels changed."""
    ys, xs = np.nonzero(m)
    if not len(ys):
        return 0
    y0, y1 = max(ys.min() - raio, 0), min(ys.max() + raio + 1, m.shape[0])
    x0, x1 = max(xs.min() - raio, 0), min(xs.max() + raio + 1, m.shape[1])
    mm = m[y0:y1, x0:x1].astype(np.float32)
    den = mm
    for _ in range(passos):
        den = _caixa(den, raio)
    for c in range(3):
        v = px[y0:y1, x0:x1, c] * mm
        for _ in range(passos):
            v = _caixa(v, raio)
        bloco = px[y0:y1, x0:x1, c]
        sel = mm > 0
        bloco[sel] = (v[sel] / np.maximum(den[sel], 1e-6))
    return int(m.sum())


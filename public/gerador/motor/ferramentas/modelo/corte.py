"""Cutting plans from the supplier's bar lengths (lameladas: 8 and 13,5 m, user 2026-12-15): used by the
documents (Cobertura sheet 1, as D2503) and by the configurator (which interior wall a long lamelada zone is split on)."""


def _soma_max(cm, cap):
    """Indices of the pieces (cm) whose sum is the largest <= cap (subset sum on a bitset)."""
    if cap < 0:
        return None
    alc = [1]  # alc[i]: the sums reachable with the first i pieces, as bits
    for v in cm:
        alc.append((alc[-1] | (alc[-1] << v)) & ((1 << (cap + 1)) - 1))
    soma, sel = alc[-1].bit_length() - 1, []
    for k in range(len(cm), 0, -1):
        if not (alc[k - 1] >> soma) & 1:  # not reachable without piece k-1: it is in
            sel.append(k - 1)
            soma -= cm[k - 1]
    return sel


def _plano_barras(pecas, stocks, criterio):
    """One cutting plan: bar by bar, the longest piece left plus the pieces that fill each stock best; the bar
    whose stock is best by `criterio` (least waste / fullest / longest), then bought in the shortest stock that
    holds its pieces."""
    resto, out = sorted(pecas, reverse=True), []
    while resto:
        c0, outros = resto[0], resto[1:]
        cm = [round(c * 100) for c in outros]
        melhor = None
        for st in sorted(stocks, reverse=True):
            sel = _soma_max(cm, round((st - c0) * 100))
            if sel is None:
                continue
            cheio = c0 + sum(outros[k] for k in sel)
            nota = {"sobra": st - cheio, "uso": -cheio / st, "maior": -st}[criterio]
            if melhor is None or nota < melhor[0] - 1e-9:
                melhor = (nota, sel, cheio)
        if melhor is None:  # longer than every bar (lameladas over comprimento_max are split on a wall before)
            melhor = (0, [], c0)
        _n, sel, cheio = melhor
        st = min((s_ for s_ in stocks if s_ >= cheio - 1e-6), default=max(stocks))
        out.append((st, sorted([c0] + [outros[k] for k in sel], reverse=True), st - cheio))
        resto = [c for k, c in enumerate(outros) if k not in set(sel)]
    return out


def barras_corte(pecas, stocks):
    """Cutting plan of pieces from bar lengths (D2503 sheet 1: "Lamelada 13,5 m", 8,5 m, "Desperdício = 5 m"):
    the plan with the least waste (then the fewest bars) of: first fit decreasing into the longest bar, and bar by
    bar best fill (subset sum) for the least waste / the fullest / the longest stock; each bar bought in the
    shortest stock that holds its pieces. With 8 and 13,5 m bars (the supplier's, user 2026-12-15) the first
    fit alone wasted 8 m bars: 6,5 + 1,5 fill one exactly. [(stock, [pieces], waste)]."""
    smax, ffd = max(stocks), []
    for c in sorted(pecas, reverse=True):
        for b in ffd:
            if sum(b) + c <= smax + 1e-6:
                b.append(c)
                break
        else:
            ffd.append([c])
    planos = [[(st, sorted(b, reverse=True), st - sum(b))
               for b in ffd for st in [min((s_ for s_ in stocks if s_ >= sum(b) - 1e-6), default=smax)]]]
    planos += [_plano_barras(pecas, stocks, k) for k in ("sobra", "uso", "maior")]
    return min(planos, key=lambda pl: (round(sum(w for *_r, w in pl), 6), len(pl)))


def pecas_fiada(comprimento, barra, peca_min=0.0):
    """Pieces of one ceiling-profile row cut from bars (perfis de teto in 3 m bars, user 2026-12-17): whole bars, then
    the rest; a rest shorter than peca_min takes length from the last whole bar, so no end piece is too short to join
    (3,10 m from 3 m bars with 0,30 minimum: 2,80 + 0,30). Lengths to the cm."""
    L = round(comprimento, 2)
    if L <= 0:
        return []
    n = int((L + 1e-6) // barra)
    r = round(L - n * barra, 2)
    if n == 0:
        return [L]
    if r < 0.01:
        return [barra] * n
    if r < peca_min:
        return [barra] * (n - 1) + [round(barra - (peca_min - r), 2), peca_min]
    return [barra] * n + [r]

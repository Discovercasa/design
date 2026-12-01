"""Measuring an existing site from Google captures (method: conhecimento/levantamento-sitio.md). Standard library only.

    escala_satelite(lat, zoom, css_por_px)   metres per screenshot pixel of a Google Maps satellite view
    sv_no_plano(u, v, rumo, pitch, fov, cam, e0=None, n0=None)
                                             a Street View thumbnail pixel -> the point on a vertical facade plane
                                             E = e0 (or N = n0): (N, U) or (E, U), local metres
    ge_projetar(alvo, f, rumo, inclinacao, distancia, X, cu, cv)
                                             a local point X (E, N, U) -> pixel of a Google Earth 3D view
    ge_camara(obs, rumo_incl_dist, chute, cu, cv)
                                             solve the look-at point (E, N, U) and focal f of Google Earth views from
                                             known points seen in them (Gauss-Newton)

Local frame: E = east, N = north, U = up, metres, origin at a corner of the building. Never store the site's real
coordinates in the repo: keep the captures and the measured data in the project's git-ignored folders.
"""
import math


def escala_satelite(lat, zoom, css_por_px=1024 / 800):
    """Web Mercator ground resolution (156543.034 m per CSS px at zoom 0, times cos(lat)), times the CSS pixels per
    screenshot pixel (the browser pane at 1024 CSS px saves 800 px screenshots). Check: the Maps URL turns 'NNz' into
    'MMm' = the viewport's height in metres."""
    return 156543.03392 * math.cos(math.radians(lat)) / 2 ** zoom * css_por_px


def _raio(u, v, rumo, pitch, fov, W=800, H=450):
    """Direction (E, N, U) of a thumbnail pixel. rumo = yaw (degrees from north); pitch = the thumbnail API's
    (negative looks UP); fov = thumbfov, horizontal."""
    psi, th = math.radians(rumo), math.radians(-pitch)
    f = (W / 2) / math.tan(math.radians(fov) / 2)
    x, y, z = u - W / 2, -(v - H / 2), f
    fw = (math.sin(psi) * math.cos(th), math.cos(psi) * math.cos(th), math.sin(th))
    rt = (math.cos(psi), -math.sin(psi), 0.0)
    up = (-math.sin(psi) * math.sin(th), -math.cos(psi) * math.sin(th), math.cos(th))
    return [x * rt[i] + y * up[i] + z * fw[i] for i in range(3)]


def sv_no_plano(u, v, rumo, pitch, fov, cam, e0=None, n0=None, W=800, H=450):
    r = _raio(u, v, rumo, pitch, fov, W, H)
    if e0 is not None:
        t = (e0 - cam[0]) / r[0]
        return round(cam[1] + t * r[1], 2), round(cam[2] + t * r[2], 2)
    t = (n0 - cam[1]) / r[1]
    return round(cam[0] + t * r[0], 2), round(cam[2] + t * r[2], 2)


def ge_projetar(alvo, f, rumo, inclinacao, distancia, X, cu=400, cv=257):
    """Google Earth web camera from its URL '@lat,lon,Aa,Dd,Fy,Hh,Tt': look-at point, D = distance along the view
    ray, H = heading, T = tilt from vertical, F = vertical field of view on the whole screenshot."""
    h, t = math.radians(rumo), math.radians(inclinacao)
    d = (math.sin(t) * math.sin(h), math.sin(t) * math.cos(h), -math.cos(t))
    C = [alvo[i] - distancia * d[i] for i in range(3)]
    R = (math.cos(h), -math.sin(h), 0.0)
    U = (R[1] * d[2] - R[2] * d[1], R[2] * d[0] - R[0] * d[2], R[0] * d[1] - R[1] * d[0])
    p = [X[i] - C[i] for i in range(3)]
    xc, yc, zc = (sum(p[i] * a[i] for i in range(3)) for a in (R, U, d))
    return cu + f * xc / zc, cv - f * yc / zc


def ge_camara(obs, chute=(0.0, 0.0, 0.0, 800.0), cu=400, cv=257, iteracoes=40):
    """obs: [((rumo, inclinacao, distancia), (E, N, U), (u, v)), ...] -> ([E, N, U] of the look-at point, f, rms px).
    Compare f with the URL's field of view: f = (height / 2) / tan(F / 2)."""
    def res(q):
        out = []
        for (h, t, d), X, (u, v) in obs:
            pu, pv = ge_projetar(q[:3], q[3], h, t, d, X, cu, cv)
            out += [pu - u, pv - v]
        return out
    q, n = list(chute), 4
    for _ in range(iteracoes):
        r0 = res(q)
        J = []
        for k in range(n):
            dq = q[:]
            dq[k] += 1e-4
            J.append([(a - b) / 1e-4 for a, b in zip(res(dq), r0)])
        A = [[sum(J[i][m] * J[j][m] for m in range(len(r0))) for j in range(n)] for i in range(n)]
        g = [-sum(J[i][m] * r0[m] for m in range(len(r0))) for i in range(n)]
        for i in range(n):
            for j in range(i + 1, n):
                k = A[j][i] / A[i][i]
                A[j] = [a - k * b for a, b in zip(A[j], A[i])]
                g[j] -= k * g[i]
        x = [0.0] * n
        for i in reversed(range(n)):
            x[i] = (g[i] - sum(A[i][j] * x[j] for j in range(i + 1, n))) / A[i][i]
        q = [a + b for a, b in zip(q, x)]
    r0 = res(q)
    return q[:3], q[3], math.sqrt(sum(v * v for v in r0) / len(r0))

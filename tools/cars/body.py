# Carrosserie : lignes de style → surface dense, zones et creux. Un modèle = un dictionnaire S (voir cars.py).
import numpy as np
from scipy.interpolate import BSpline, PchipInterpolator
from carkit import *

def resample(C, n):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; t = np.linspace(0, d[-1], n); return np.stack([np.interp(t, d, C[:, k]) for k in range(C.shape[1])], 1)

def plan(xf, xr, W, pf, pr, xm=.95, xn=-.95, NF=150, NS=230, NR=150, bow=.02, cof=1., cor=1.):
    """ligne de niveau vue de dessus : milieu avant → flanc → milieu arrière. pf, pr = (exposant z, exposant x) : arrondi des angles"""
    a = np.linspace(0, np.pi / 2, 900); q = lambda p: (np.sin(a) ** (2 / p[0]), np.cos(a) ** (2 / p[1]))
    side = lambda x: W * (1 - bow * ((x + .1) / 1.6) ** 2)
    zs, cs = q(pf); f = np.stack([xm + (xf - xm) * cs, zs * side(xm)], 1); f = resample(f, NF)
    x = np.linspace(xm, xn, NS)[1:-1]; s = np.stack([x, side(x)], 1)
    zs, cs = q(pr); r = np.stack([xn + (xr - xn) * cs, zs * side(xn)], 1)[::-1]; r = resample(r, NR); return np.vstack([f, s, r])

def blend_y(x, yf, ys, yr, xa=1.72, xb=1.0, xc=-1.0, xd=-1.75):
    return yr + (ys - yr) * sm(xd, xc, x) + (yf - ys) * sm(xb, xa, x)

def body_surface(S, NV=330):
    """levels : (nom, xf, xr, W, yf, ys, yr, pf, pr, poids) de bas en haut ; renvoie Mesh + paramètres"""
    rings = []
    for L in S['levels']:
        n, xf, xr, W, yf, ys, yr, pf, pr, k = L; g = n[0] == 'g'; c = plan(xf, xr, W, pf, pr, xf - S['wsd'] if g else S['xm'], xr + S['rsd'][int(n[1])] if g else S['xn'], bow=S['bowg'] if g else S['bow']); x = c[:, 0]
        y = blend_y(x, yf, ys, yr) if n[0] != 'g' else S['gy'][n](x, c[:, 1])
        rings.append((np.stack([x, y, c[:, 1]], 1), k))
    # pavillon : anneaux resserrés vers une ligne médiane
    top = rings[-1][0]; xa, xb = S['roofline']; X = np.clip(top[:, 0], xb, xa)
    for t in (.35, .7, 1.0):
        P = top.copy(); P[:, 0] = top[:, 0] * (1 - t) + X * t; P[:, 2] = top[:, 2] * (1 - t); P[:, 1] = S['roofy'](P[:, 0]) - S['crown'] * (P[:, 2] / top[:, 2].max()) ** 2; rings.append((P, 1))
    Cp = [];
    for P, k in rings: Cp += [P] * k                                     # k = 2 ou 3 : arête plus vive
    Cp = np.array(Cp); n = len(Cp); deg = 3; kn = np.r_[np.zeros(deg), np.linspace(0, 1, n - deg + 1), np.ones(deg)]; bs = BSpline(kn, Cp, deg)
    # échantillonnage régulier en longueur (mesuré sur quelques sections)
    tt = np.linspace(0, 1, 2400); Q = bs(tt); idx = [0, 90, 150, 260, 380, 440, Q.shape[1] - 1]; ln = np.mean([np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q[:, i], axis=0), axis=1))] / np.linalg.norm(np.diff(Q[:, i], axis=0), axis=1).sum() for i in idx], 0)
    tv = np.interp(np.linspace(0, 1, NV), ln, tt); P = bs(tv)                                   # (NV, NU, 3)
    NU = P.shape[1]; P = P.transpose(1, 0, 2); U, V = np.meshgrid(np.arange(NU), tv, indexing='ij')
    # abscisse curviligne depuis le milieu avant / arrière, à la hauteur de la ligne d'épaule
    ref = rings[S['ref']][0]; d = np.r_[0, np.cumsum(np.hypot(np.diff(ref[:, 0]), np.diff(ref[:, 2])))]
    m = Mesh(P.reshape(-1, 3), grid_faces(NU, NV), {'sf': d[U.ravel()], 'sr': (d[-1] - d)[U.ravel()], 'v': V.ravel(), 'u': U.ravel().astype(float)}); m.normals(); m.rings = rings
    if (m.N[:, 2] * m.P[:, 2]).sum() < 0: m.F = m.F[:, ::-1]; m.normals()
    # position (en t) de chaque niveau, pour repérer les zones verticalement
    m.tl = {}; i = 0
    for (L, (_, k)) in zip(S['levels'], rings): m.tl[L[0]] = (i + (k - 1) / 2) / (n - 1); i += k
    return m

# ---------- outils de découpe
def recess(m, zone, d, wall=None):
    """enfonce une zone de d (> 0 vers l'intérieur) et ferme les bords par des parois (zone `wall`)"""
    if m.lod >= 2 and zone != 7: wall = None
    if m.lod >= 3: return m
    sel = m.R == zone
    if not sel.any(): return m
    f = m.F[sel]; u, inv = np.unique(f, return_inverse=True); base = len(m.P); nb = np.full(len(m.P), -1); nb[u] = base + np.arange(len(u))
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); key = np.sort(e, 1); _, ix, ct = np.unique(key, axis=0, return_index=True, return_counts=True); b = e[ix[ct == 1]]; b = b[~((m.P[b[:, 0], 2] < 1e-6) & (m.P[b[:, 1], 2] < 1e-6))]
    ga = np.concatenate([m.F[:, [0, 1]], m.F[:, [1, 2]], m.F[:, [2, 0]]]); K = len(m.P); _, ii, cc = np.unique(np.sort(ga, 1) @ [K, 1], return_inverse=True, return_counts=True); op = set((np.sort(ga, 1) @ [K, 1])[cc[ii.ravel()] == 1].tolist()); b = b[[q not in op for q in (np.sort(b, 1) @ [K, 1]).tolist()]]   # pas de paroi sur un bord libre
    dv = d[u] if isinstance(d, np.ndarray) else d
    m.P = np.vstack([m.P, m.P[u] - m.N[u] * np.reshape(dv, (-1, 1) if np.ndim(dv) else ())]); m.N = np.vstack([m.N, m.N[u]])
    for a in m.A: m.A[a] = np.concatenate([m.A[a], m.A[a][u]])
    m.F[sel] = nb[f]
    # parois : sommets propres, normale perpendiculaire à l'arête
    if wall is not None:
        # parois à sommets partagés (la simplification peut les réduire), normale lissée le long du bord
        w, bi = np.unique(b, return_inverse=True); bi = bi.reshape(-1, 2); k = len(w); q0, q1 = m.P[w], m.P[nb[w]]; n = np.cross(q0[bi[:, 1]] - q0[bi[:, 0]], (q1 - q0)[bi[:, 0]]); W = np.zeros((k, 3)); np.add.at(W, bi[:, 0], n); np.add.at(W, bi[:, 1], n); W /= np.maximum(1e-12, np.linalg.norm(W, axis=1))[:, None]; o = len(m.P)
        m.P = np.vstack([m.P, q0, q1]); m.N = np.vstack([m.N, W, W])
        for t in m.A: m.A[t] = np.concatenate([m.A[t], m.A[t][w], m.A[t][w]])
        i, j = o + bi[:, 0], o + bi[:, 1]; m.F = np.vstack([m.F, np.stack([i, j, j + k], 1), np.stack([i, j + k, i + k], 1)]); m.R = np.concatenate([m.R, np.full(2 * len(bi), wall)])
    return m

def coords(m, how):
    """front / rear / side : coordonnées du dessin de référence (les graphismes suivent les proportions) ; sideA / zy / top : mètres réels"""
    P, A = m.P, m.A; Y = m.yinv(P[:, 1])
    return {'side': lambda: np.stack([m.xinv(P[:, 0]), Y], 1), 'sideA': lambda: P[:, :2], 'front': lambda: np.stack([A['sf'] / m.ks, Y], 1), 'rear': lambda: np.stack([A['sr'] / m.ks, Y], 1), 'zy': lambda: P[:, [2, 1]], 'xz': lambda: np.stack([P[:, 0], np.abs(P[:, 2])], 1), 'top': lambda: np.stack([m.xinv(P[:, 0]), P[:, 2] / m.ks], 1)}[how]()

def zone(m, how, poly, z, r=0., only=(0,), mask=None, band=None):
    """poly : contour dans le plan `how` ; band : bande de largeur `band` centrée sur le contour"""
    if m.lod >= 3 and only[0] in (4, 7, 13, 15): return m
    f = poly(coords(m, how)) if callable(poly) else sd_poly(coords(m, how), poly, r)
    if band: f = band / 2 - np.abs(f)
    if mask is not None: f = np.minimum(f, mask(m))
    return m.split(f, z, list(only))

def line(pts, how, w, m, z, only=(0,), mask=None):
    """fente le long d'une polyligne ouverte : on coupe d'abord sur l'axe (la fente est plus fine que la maille), puis aux deux bords"""
    if m.lod >= 2: return m
    V = np.asarray(pts, float); V = V[np.r_[True, np.linalg.norm(np.diff(V, axis=0), axis=1) > 1e-6]]
    def dist():
        C = coords(m, how); d = np.full(len(C), 1e9); s = np.ones(len(C))
        for a, b in zip(V[:-1], V[1:]):
            e = b - a; r = C - a; t = np.clip((r @ e) / (e @ e), 0, 1); q = np.linalg.norm(r - t[:, None] * e, axis=1); k = q < d - 1e-9; d[k] = q[k]; s[k] = np.sign(e[0] * r[k, 1] - e[1] * r[k, 0]) 
        return d, s
    d, s = dist(); k = np.ones(len(d)) if mask is None else mask(m); f = np.where((d < .03) & (k > -.05), d * np.where(s == 0, 1, s), 1.); m.split(f, 0, [-1])
    d, _ = dist(); f = w / 2 - d
    if mask is not None: f = np.minimum(f, mask(m))
    return m.split(f, z, list(only))

def hem(m, S, R, z, col_zone, liner_zone):
    """retour de tôle et doublure des passages de roue, tirés du bord réel de la découpe"""
    e = np.concatenate([m.F[:, [0, 1]], m.F[:, [1, 2]], m.F[:, [2, 0]]]); key = np.sort(e, 1); _, ix, ct = np.unique(key, axis=0, return_index=True, return_counts=True); b = e[ix[ct == 1]]
    for a in S['ax']:
        r = np.hypot(m.P[:, 0] - a, m.P[:, 1] - S['wr']); on = (np.abs(np.where(m.P[:, 1] > S['wr'], r, np.abs(m.P[:, 0] - a)) - R) < .004) & (m.P[:, 2] > .47) & (m.N[:, 1] > -.45); q = b[on[b].all(1)]
        if not len(q): continue
        for z0, z1, zn in ((0, .035, col_zone), (.035, None, liner_zone)):
            w, qi = np.unique(q, return_inverse=True); qi = qi.reshape(-1, 2); k = len(w); p = m.P[w] - [0, 0, z0]; p2 = p.copy(); p2[:, 2] = p[:, 2] - z1 if z1 else z; o = len(m.P); Q = np.vstack([p, p2]); n = np.array([a, S['wr'], 0]) - Q; n[:, 2] = 0; n[:, 1] = np.where(Q[:, 1] < S['wr'], 0, n[:, 1]); n /= np.linalg.norm(n, axis=1)[:, None]
            m.P = np.vstack([m.P, Q]); m.N = np.vstack([m.N, n])
            for t in m.A: m.A[t] = np.concatenate([m.A[t], m.A[t][w], m.A[t][w]])
            i, j = o + qi[:, 0], o + qi[:, 1]; F = np.vstack([np.stack([i, j, j + k], 1), np.stack([i, j + k, i + k], 1)]); g = np.cross(m.P[F[:, 1]] - m.P[F[:, 0]], m.P[F[:, 2]] - m.P[F[:, 0]]); fl = (g * m.N[F[:, 0]]).sum(1) < 0; F[fl] = F[fl][:, ::-1]
            m.F = np.vstack([m.F, F]); m.R = np.concatenate([m.R, np.full(len(F), zn)])

def curve(pts, n=40, closed=False):
    """courbe lisse passant par les points (Catmull-Rom centripète simplifiée)"""
    from scipy.interpolate import CubicSpline
    p = np.asarray(pts, float); 
    if closed: p = np.vstack([p, p[:1]])
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1) ** .5)]; cs = CubicSpline(d, p, bc_type='periodic' if closed else 'natural'); q = cs(np.linspace(0, d[-1], n)); return q[:-1] if closed else q

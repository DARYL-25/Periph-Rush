# Flotte v45 — dessins originaux, proportions et codes de style des voitures françaises / européennes actuelles. Aucun logo.
# python3 cars.py <modèle|all> [dossier] [niveaux 0123]
import numpy as np, sys, os
from carkit import *
from body import *
from scipy.interpolate import PchipInterpolator as PI
from scipy.interpolate import interp1d
K = (.018, .018, .02); K2 = (.045, .046, .05); GR = (.30, .31, .32); DK = (.010, .010, .011)
# zones : 0 peinture, 1 vitre, 2 plastique noir, 3 fente, 4 optique (boîtier), 5 feu jour, 6 feu arrière, 7 calandre (fond), 8 chrome, 9 évidement, 10 noir satiné, 11 élargisseur, 12 catadioptre, 13 boîtier de feu arrière, 14 lames, 15 chrome fin, 16 doublure, 17 gris alu, 18.. livrées
XR = [-2.4, -2.022, -1.325, -.345, .60, 1.235, 2.022, 2.4]          # abscisses du dessin de référence
YR = [0, .185, .285, .50, .66, .77, .87, .96]                        # hauteurs du dessin de référence

def lin(a, b): return interp1d(a, b, bounds_error=False, fill_value='extrapolate')

def shape(p):
    """p : proportions d'un modèle → lignes de niveau"""
    S = dict(p); S.setdefault('tw', .205); S.setdefault('rim', .234); hw = S['hw']; xf, xr = S['xf'], S['xr']; a0 = S['a0']; a1 = a0 - S['wb']; S['ax'] = (a0, a1)
    X = [xr - .38, xr, a1, S['bp'], S['cowl'], a0, xf, xf + .38]; S['X'] = lin(XR, X); S['Xi'] = lin(X, XR); Y = [0] + list(S['Y']); S['Yf'] = lin(YR, Y); S['Yi'] = lin(Y, YR); Yf = lambda v: float(S['Yf'](v)); S['ks'] = hw / .885
    S['xm'] = a0 - .055; S['xn'] = a1 + .105; S['ref'] = 6; S.setdefault('bow', .022); S.setdefault('bowg', .05); S.setdefault('wsd', .36); S.setdefault('crown', .05)
    b, c = S.get('pf', (2.7, 2.3)), S.get('pr', (2.4, 2.4)); nf, nr = S.get('nose', 1.), S.get('tail', 1.); S.setdefault('rsd', (.67, .52, .38, .26))
    of = [.322, .117, .047, .017, 0, .002, .027, .072, .162]; ore = [.362, .142, .057, .017, 0, .004, .032, .067, .097]; iw = [.20, .060, .026, .022, .018, .004, 0, .022, .050]
    if S.get('galbe'): iw = [iw[0], iw[1]] + [q * S['galbe'] for q in iw[2:]]
    yf = [.190, .185, .250, .370, .485, .585, .660, .728, .790]; ys = [.185, .180, .245, .370, .500, .625, .715, .795, .868]; yr = S.get('yr', [.235, .250, .330, .430, .540, .660, .775, .880, .955]); kk = [2, 2, 1, 1, 1, 1, 2, 1, 2]
    pf = [(2.4, 2.6), b, b, b, b, b, b, (b[0] - .1, b[1] - .05), (b[0] - .2, b[1] - .2)]; pr = [(2.4, 2.6)] + [c] * 7 + [(c[0], c[1])]; hd = S.get('hood', 0)
    L = [('l%d' % i, xf - of[i] * (nf if i > 4 else 1), xr + ore[i] * (nr if i > 4 else 1), hw - iw[i], Yf(yf[i]) + hd * (0, 0, 0, 0, 0, 0, .3, .7, 1)[i], Yf(ys[i]), Yf(yr[i]), pf[i], pr[i], kk[i]) for i in range(9)]
    gp = [((3.0, 2.2), (2.4, 2.4), 2), ((3.0, 2.2), (2.5, 2.6), 1), ((3.0, 2.2), (2.7, 3.0), 1), ((3.0, 2.2), (2.7, 3.0), 2)]
    if S.get('prg'): gp = [(q[0], S['prg'], q[2]) for q in gp]
    L += [('g%d' % i, g[0], g[1], hw - g[2], 0, 0, 0) + gp[i] for i, g in enumerate(S['g'])]; S['levels'] = L
    belt = PI(*zip(*S['belt_pts'])); edge = PI(*zip(*S['edge_pts'])); S['belt'], S['edge'] = belt, edge; bx, ex = [q[0] for q in S['belt_pts']], [q[0] for q in S['edge_pts']]
    k = lambda w: (lambda x, z: belt(np.clip(x, bx[0], bx[-1])) * (1 - w) + edge(np.clip(x, ex[0], ex[-1])) * w)
    S['gy'] = {'g0': k(0), 'g1': k(.33), 'g2': k(.70), 'g3': k(1)}; ry = PI(*zip(*S['roof_pts'])); rx = [q[0] for q in S['roof_pts']]; S['roofy'] = lambda x: ry(np.clip(x, rx[0], rx[-1])); return S

def flank(m, S):
    """galbe des flancs : ailes marquées, creux de bas de portes, ligne de caractère"""
    P, N = m.P, m.N; x, y = P[:, 0], m.yinv(P[:, 1]); side = sm(.5, .85, N[:, 2]); a0, a1 = S['ax']; d = np.zeros(len(P)); t = (a0 - x) / 2.5; F = S.get('flank', {}); g = lambda k, v: F.get(k, v)
    mid = sm(a1 + .40, a1 + .62, x) * (1 - sm(a0 - .62, a0 - .40, x)); yl = g('yl', .40) + g('sl', .05) * t
    d -= g('creux', .030) * mid * np.exp(-((y - yl) / .085) ** 2); d += .010 * mid * np.exp(-((y - yl + .15) / .05) ** 2)
    for a in S['ax']: r = np.hypot(x - a, P[:, 1] - S['wr']); d += g('aile', .022) * np.exp(-(np.clip(r - S['wr'] - .05, 0, 9) / .075) ** 2) * (P[:, 1] > S['wr'] - .3)
    yc = g('yc', .735) + g('sc', .030) * t; e = y - yc
    d += g('ar', .010) * np.where(e > 0, np.exp(-(e / .022) ** 2), np.exp(-(e / .07) ** 2)) * sm(a1 - .5, a1 - .1, x) * (1 - sm(a0 - .1, a0 + .35, x))
    m.P = P + N * (d * side)[:, None]
    if g('bosse', 0):                                                    # capot bombé : deux nervures
        z = np.abs(P[:, 2]) / S['ks']; k = sm(S['cowl'] + .25, S['cowl'] + .55, x) * (1 - sm(S['xf'] - .45, S['xf'] - .15, x)) * sm(.6, .85, N[:, 1]); m.P[:, 1] += g('bosse', 0) * k * np.exp(-((z - .30) / .085) ** 2)
    m.normals()

def build(S):
    lod = S['lod']; m = body_surface(S, 330 if lod < 2 else 200); m.lod = lod; m.yinv, m.xinv, m.ks = S['Yi'], S['Xi'], S['ks']; flank(m, S); hw = S['hw']; wr = S['wr']; a0, a1 = S['ax']
    C = Car(); vitrage(m, S); S['av'](m, S); S['ar'](m, S); flancs(m, S)
    if S.get('panneaux'): emboutis(m, S)
    if S.get('livree'): S['livree'](m, S)
    if S.get('feux_seuls'): return extraire_feux(m, S, True)
    recess(m, 1, .004, 10); recess(m, 4, .012, 10); recess(m, 7, .045, 7); recess(m, 14, .014, 7); recess(m, 15, .004, 7); recess(m, 13, .003, 13)
    hole = lambda R: (lambda a: lambda Q: np.where(Q[:, 1] > wr, R - np.hypot(Q[:, 0] - a, Q[:, 1] - wr), R - np.abs(Q[:, 0] - a))); zm = lambda m: m.P[:, 2] - .45; ga = S.get('garde', .048); la = S.get('arch', 0)
    for a in S['ax']:
        zone(m, 'sideA', hole(wr + ga)(a), 9, only=range(0, 40), mask=zm)
        if la: zone(m, 'sideA', hole(wr + ga + la)(a), 11, only=(0, 2, 3), mask=lambda m: np.minimum(m.P[:, 2] - .45, m.N[:, 1] + .75))
    if S.get('coupe') is not None: m.split(S['coupe'] - m.P[:, 0], 9)              # châssis-cabine : on ne garde que la cabine
    m.drop(9)
    if la: recess(m, 11, -.006, 22)
    hem(m, S, wr + ga, .42, 21 if la else 0, 16); recess(m, 3, .010, 3)
    ZM = {0: ('paint', None), 1: ('glass', None), 2: ('det', K2), 3: ('det', (.006, .006, .007)), 4: ('glass', None), 5: ('lensF', None), 6: ('lensR', None), 7: ('det', (.008, .008, .009)), 8: ('bright', None), 10: ('det', K), 11: ('det', K2), 21: ('det', K2), 22: ('det', K2), 12: ('det', (.16, .006, .005)), 13: ('glass', None), 14: ('det', DK), 15: ('bright', None), 16: ('det', DK), 23: ('paint', None), 24: ('paint', None), 17: ('det', GR), **S.get('couleurs', {})}
    if lod >= 3: ZM[13] = ('lensR', None); ZM[4] = ('lensF', None)
    for z, (mat, col) in ZM.items():
        f = m.F[m.R == z]
        if len(f): C.add(mat, (m.P, m.N, f), col, w=0, mirror=True)
    if S.get('hero'): interior(C, m, S)
    for a in S['ax']:                                                   # fond des passages de roue
        R = wr + ga; t = np.linspace(.02, np.pi - .02, 26); p = np.stack([a + R * np.cos(t), wr + R * np.sin(t)], 1)
        q = np.vstack([[a, wr, .42], np.c_[p, np.full(len(p), .42)]]); F = np.array([[0, i, i + 1] for i in range(1, len(p))]); n = smooth(q, F, 60); n = n if n[1][0, 2] > 0 else (n[0], -n[1], n[2][:, ::-1]); C.add('det', n, DK, mirror=True, lod=1)
    yb = S['Y'][0]; C.add('det', rbox(((S['xf'] + S['xr']) / 2, yb + .05, 0), (S['xf'] - S['xr'] - 1.0, .05, 1.16), .02, 1), DK, lod=1)
    wheels(C, S); details(C, S, m)
    if S.get('marquage'): S['marquage'](C, S, m)
    return C

def wheels(C, S):
    R, w = S['wr'], S['tw']; rr = S['rim']; h = w / 2; lod = S['lod']; sg = (56, 34, 18, 12)[lod]; st = S.get('jante', {}); sw = st.get('w', .036); ns = st.get('n', 5); tw = st.get('twin', .16); cb = st.get('courbe', 0.); ev = st.get('evase', .30)
    tp = [(rr - .004, -h + .012), (rr + .012, -h + .004), (rr + .035, -h - .004), (R - .045, -h - .002), (R - .016, -h + .012), (R - .004, -h + .026), (R, -h + .042)]
    for g in ((-.034, 0, .034) if lod == 0 else ()): tp += [(R, g - .005), (R - .007, g - .004), (R - .007, g + .004), (R, g + .005)]
    tp += [(r, -z) for r, z in tp[:7][::-1]]; tire = revolve(tp if lod == 0 else [tp[i] for i in (0, 2, 3, 4, 6)] + [tp[-1 - i] for i in (6, 4, 3, 2, 0)] if lod == 1 else [tp[2], tp[4], tp[-5], tp[-3], tp[-1]], sg, crease=50 if lod else 30)
    bar = revolve([(rr - .003, h - .010), (rr + .004, h - .004), (rr + .002, h - .001), (rr - .008, h - .004), (rr - .014, h - .016), (rr - .022, h - .06), (rr - .035, -h + .03), (rr - .004, -h + .012)][:: 1 if lod == 0 else 2], sg, crease=30)
    disc = revolve([(.06, h - .085), (.140, h - .085), (.140, h - .105), (.06, h - .105)][:4 if lod == 0 else 2], sg); back = revolve([(.001, h - .115), (rr - .03, h - .115)], sg)
    disc, back = face(disc, 2), face(back, 2)
    hub = face(revolve([(.0005, h - .016), (.024, h - .016), (.029, h - .020), (.030, h - .034), (.052, h - .036), (.062, h - .046), (.062, h - .09)][:: 1 if lod == 0 else 2], (40, 20, 10, 8)[lod], crease=25), 2)
    parts = []; nx = (6, 4, 2, 2)[lod]
    if lod >= 3: hub = face(revolve([(.001, h - .030), (rr * .86, h - .024)], sg), 2); ns = 0
    for k in range(ns):
        for sgn in ((-1, 1) if tw else (0,)):
            prof = np.array([(-.5, -.5), (-.5, .30), (-.36, .5), (.36, .5), (.5, .30), (.5, -.5)] if lod < 2 else [(-.5, -.5), (-.4, .5), (.4, .5), (.5, -.5)]) * [sw, .030]; V = np.array([[x, y, z] for x in np.linspace(0, 1, nx) for y, z in prof]); t = V[:, 0]
            wd = (.95 - ev * t) if tw else (1.6 - ev * 1.7 * t); V = np.stack([.050 + t * (rr - .058), V[:, 1] * wd + sgn * (.010 + (tw * rr - .016) * t) + cb * t * t * rr, V[:, 2] - .004 - .012 * np.sin(np.pi * t) + .010 * t + h - .030], 1)
            P, N, F = smooth(V @ rot('z', 360 / ns * k + 90).T, grid_faces(nx, len(prof)), 25); parts.append((P, N, F) if N[:, 2].mean() > 0 else (P, -N, F[:, ::-1]))
    if st.get('plein') and lod < 3: parts.append(face(revolve([(.05, h - .036), (rr * .55, h - .032), (rr * .62, h - .036)], sg, crease=40), 2))
    L = [bar, hub] + parts; rim = (np.vstack([p[0] for p in L]), np.vstack([p[1] for p in L]), np.vstack([p[2] + o for p, o in zip(L, np.cumsum([0] + [len(p[0]) for p in L[:-1]]))]))
    for (nm, ax, s) in (('FL', 0, 1), ('FR', 0, -1), ('RL', 1, 1), ('RR', 1, -1)):
        c = np.array([S['ax'][ax], R, s * -(S['hw'] - S.get('voie', .045) - h)]); q = np.array([1, 1, -s])       # gauche = −z
        for mat, p in (('tire', tire), ('rim', rim), ('rim', disc), ('tire', back))[:4 if lod < 3 else 2]: nr = st.get('noir') if p is rim else None; C.add('det' if nr else mat, (p[0] * q + c, p[1] * q, p[2] if -s > 0 else p[2][:, ::-1]), nr, wheel='Wheel' + nm, w=99.)

def vitrage(m, S):
    e = S['edge']; bl = S['belt']; side = lambda m: m.N[:, 2] - .35; fr = lambda m: np.minimum(m.N[:, 0] - .1, m.P[:, 0] - S['g'][3][0] + .42); re = lambda m: np.minimum(-m.N[:, 0] - .10, S['g'][3][1] + .55 - m.P[:, 0])
    fb, ft, rt, rb, tip = S['dlo']; b = S.get('mont', .034)                 # bas avant, haut avant, haut arrière, bas arrière, pointe
    dlo = np.array([(x, float(e(x)) - b) for x in np.linspace(rt, ft - .08, 24)] + [(ft, float(e(ft)) - b - .006), (fb + .06, float(bl(fb + .06)) + .026)] + [(x, float(bl(x)) + .016) for x in np.linspace(fb, rb, 30)] + ([tip] if tip else []))
    if S.get('panneau'): 
        px = S['panneau']; dlo = np.array([(x, float(e(x)) - b) for x in np.linspace(px, ft - .08, 14)] + [(ft, float(e(ft)) - b - .006), (fb + .06, float(bl(fb + .06)) + .026)] + [(x, float(bl(x)) + .016) for x in np.linspace(fb, px, 14)])
    zone(m, 'sideA', dlo, 10, r=.012, mask=side); inn = lambda Q: sd_poly(Q, dlo, .012) - .016; bp = S['bp']
    zone(m, 'sideA', (lambda Q: inn(Q)) if S.get('panneau') else (lambda Q: np.minimum(inn(Q), np.maximum(Q[:, 0] - bp - .015, bp - .055 - Q[:, 0]))), 1, only=(10,), mask=side)
    for x0, k in S.get('mt', ()): zone(m, 'sideA', lambda Q: .010 - np.abs(Q[:, 0] - x0 + (Q[:, 1] - 1.0) * k), 10, only=(1,), mask=side)
    if S.get('jonc'): zone(m, 'sideA', lambda Q: np.minimum(.0055 - np.abs(sd_poly(Q, dlo, .012) - .006), .02 + bl(np.clip(Q[:, 0], -2, 1)) + .03 - Q[:, 1]), 8, only=(10,), mask=side)
    ws = S['ws']; zone(m, 'zy', ws, 10, r=.03, mask=fr); zone(m, 'zy', lambda Q: sd_poly(Q, ws, .03) - .018, 1, only=(10,), mask=fr)
    if S.get('rw'): rw = S['rw']; zone(m, 'zy', rw, 10, r=.03, mask=re); zone(m, 'zy', lambda Q: sd_poly(Q, rw, .03) - .020, 1, only=(10,), mask=re)
    if S.get('montant'): a, b = S['montant']; zone(m, 'sideA', lambda Q: np.minimum(np.minimum(Q[:, 0] - a, b - Q[:, 0] + (Q[:, 1] - 1.2) * .3), Q[:, 1] - bl(np.clip(Q[:, 0], -2.3, 1)) - .02), 10, mask=lambda m: np.minimum(m.N[:, 2] - .2, .72 - m.N[:, 1]))
    if S.get('toit'): zone(m, 'sideA', lambda Q: Q[:, 1] - e(np.clip(Q[:, 0], *[S['edge_pts'][i][0] for i in (0, -1)])) - .006, S['toit'], mask=lambda m: np.minimum(m.N[:, 1] - .3, S['g'][3][0] + .02 - m.P[:, 0]))

def emboutis(m, S):
    """fourgons : panneaux emboutis des flancs et des portes arrière, rail de porte, baies vitrées en option"""
    e, bl = S['edge'], S['belt']; side = lambda m: m.N[:, 2] - .55
    for x0, x1 in S['panneaux']:
        xs = np.linspace(x0 + .02, x1 - .02, 8); p = np.array([(x, float(e(x)) - .13) for x in xs] + [(x, float(bl(x)) - .02) for x in xs[::-1]])
        if S.get('vitre'): zone(m, 'sideA', lambda Q: sd_poly(Q, p + [0, .02], .05) - .012, 10, mask=side); zone(m, 'sideA', lambda Q: sd_poly(Q, p + [0, .02], .05) - .034, 1, only=(10,), mask=side)
        else: zone(m, 'sideA', p, 23, r=.06, mask=side)
    r = S.get('rail'); 
    if r: zone(m, 'sideA', lambda Q: np.minimum(.013 - np.abs(Q[:, 1] - bl(np.clip(Q[:, 0], -2.4, 1)) + .085), np.minimum(Q[:, 0] - r[0], r[1] - Q[:, 0])), 3, mask=side)
    re = lambda m: -m.N[:, 0] - .75; zt = S['hw'] - S['g'][3][2]; yt = float(e(S['xr'] + .3)) - .10; yb = float(S['Yf'](.88)); zz = zt - .16
    for a, b in ((yb + .06, yt), (float(S['Yf'](.55)), yb - .04)): zone(m, 'zy', [(.075, a), (zz, a), (zz, b), (.075, b)], 23, r=.05, mask=re)
    if S.get('poignee', 1): zone(m, 'zy', [(.05, yb - .01), (.26, yb - .01), (.26, yb + .035), (.05, yb + .035)], 10, only=(0, 23), r=.012, mask=re)
    recess(m, 23, .009, 24)

def flancs(m, S):
    b = S.get('bas', .285); zone(m, 'side', lambda Q: np.minimum(b - Q[:, 1], 1.1 - np.abs(Q[:, 0] + .05)), 2)
    g = .0055; sd = lambda m: np.minimum(m.N[:, 2] - .30, m.yinv(m.P[:, 1]) - .20); yt = .955; l = lambda pts, how, mask=None: line(pts, how, g, m, 3, only=(0, 2, 23, 30, 31, 32, 33), mask=mask)
    l([(.76, .22), (.80, .40), (.815, .60), (.79, .80), (.70, .94)], 'side', sd); l([(-.345, .22), (-.345, yt)], 'side', sd); l([(-.62, b - .02), (.768, b - .02)], 'side', sd)
    if S.get('lisse'): l([(-.345, yt), (-.345, yt + .75)], 'side', sd)   # v61 : tôlerie des utilitaires dessinée par le matériau (js/livrees.js)
    elif S.get('panneau'): xs = float(S['Xi'](S.get('coulisse', S['bp'] - 1.15))); l([(xs, b + .02), (xs, yt + .75)], 'side', sd); l([(-.345, yt), (-.345, yt + .75)], 'side', sd)
    else: l([(-.62, .22), (-.74, .33)] + [tuple(q) for q in curve([(-.74, .33), (-.86, .56), (-1.03, .73), (-1.17, .84), (-1.235, .97)], 24)], 'side', sd)
    l(curve(S.get('capot', [(1.86, 0), (1.845, .30), (1.76, .52), (1.55, .655), (1.2, .715), (.86, .742)]), 40), 'top', lambda m: np.minimum(m.N[:, 1] - .2, m.P[:, 0] - S['X'](.75)))
    c = lambda m: np.minimum(m.N[:, 2] - .3, .1 - np.abs(m.yinv(m.P[:, 1]) - .72)); q = np.array([(-1.50, .69), (-1.36, .69), (-1.36, .80), (-1.50, .80)]); q[:, 0] += S.get('trappe', 0)
    if not S.get('panneau'): l([(q[i % 4][0], q[i % 4][1]) for i in range(5)], 'side', c)

# ---------- faces avant (coordonnées du dessin de référence : s = arc depuis l'axe, y)
seg = lambda Q, y, h, a, b: np.minimum(h - np.abs(Q[:, 1] - y), np.minimum(Q[:, 0] - a, b - Q[:, 0]))
def bouclier(m, y=.262): zone(m, 'front', lambda Q: np.minimum(y - Q[:, 1], 1.3 - Q[:, 0]), 2)
def modules(m, xs, y0=.643, h=.032, w=.052):
    for q in xs: zone(m, 'front', [(q, y0), (q + w, y0 + .002), (q + w + .005, y0 + h + .004), (q + .006, y0 + h)], 15, only=(4,), r=.004)
    for q in xs: zone(m, 'front', [(q + .010, y0 + .007), (q + w - .008, y0 + .008), (q + w - .005, y0 + h - .003), (q + .015, y0 + h - .006)], 5, only=(15,), r=.004)

def av_lame(m, S):
    """optiques effilées réunies par une fine calandre"""
    zone(m, 'front', [(.42, .640), (.44, .700), (.72, .748), (1.02, .790), (1.06, .768), (.98, .690), (.80, .632), (.60, .622)], 4, r=.012)
    zone(m, 'front', [(-1, .634), (.395, .640), (.415, .694), (-1, .680)], 7, r=.010); zone(m, 'front', [(-1, .275), (.50, .275), (.60, .330), (.56, .455), (-1, .455)], 7, r=.02); zone(m, 'front', [(.74, .30), (.86, .31), (.90, .56), (.84, .56)], 7, r=.012); bouclier(m)
    zone(m, 'front', lambda Q: np.minimum(.0055 - np.abs(Q[:, 1] - (.700 + (Q[:, 0] - .45) * .150 - .013)), .27 - np.abs(Q[:, 0] - .735)), 5, only=(4,)); zone(m, 'front', lambda Q: np.minimum(.0055 - np.abs(Q[:, 0] - (.468 - (Q[:, 1] - .65) * .15)), .024 - np.abs(Q[:, 1] - .669)), 5, only=(4,))
    modules(m, (.53, .60, .67))
    for y in (.316, .364, .412): zone(m, 'front', lambda Q: np.minimum(.0085 - np.abs(Q[:, 1] - y), .70 - Q[:, 0]), 14, only=(7,))
    zone(m, 'front', lambda Q: np.minimum(.004 - np.abs(Q[:, 1] - (.659 + Q[:, 0] * .02)), .385 - Q[:, 0]), 15, only=(7,)); line([(1.10, .60), (1.32, .60)], 'front', .0055, m, 3)

def av_retro(m, S):
    """petite citadine : optiques rondes-carrées à anneau lumineux, calandre pleine"""
    P = [(.50, .610), (.50, .735), (.78, .760), (.86, .745), (.86, .625), (.80, .605)]; zone(m, 'front', P, 4, r=.050)
    zone(m, 'front', lambda Q: .008 - np.abs(sd_poly(Q, P, .050) - .016), 5, only=(4,)); zone(m, 'front', lambda Q: .034 - np.hypot(Q[:, 0] - .68, (Q[:, 1] - .682)), 15, only=(4,)); zone(m, 'front', lambda Q: .024 - np.hypot(Q[:, 0] - .68, (Q[:, 1] - .682)), 5, only=(15,))
    zone(m, 'front', [(-1, .655), (.44, .655), (.44, .715), (-1, .715)], 10, r=.02); zone(m, 'front', lambda Q: seg(Q, .685, .0035, -1, .41), 8, only=(10,))
    zone(m, 'front', [(-1, .285), (.62, .285), (.70, .33), (.66, .42), (-1, .42)], 7, r=.03); bouclier(m, .272)
    for y in (.330, .375): zone(m, 'front', lambda Q: seg(Q, y, .008, -1, .8), 14, only=(7,))
    zone(m, 'front', [(.755, .335), (.835, .345), (.835, .372), (.755, .362)], 5, r=.008)

def av_sport(m, S):
    """compacte : optiques très fines, grande calandre basse, lames lumineuses verticales"""
    zone(m, 'front', [(.40, .668), (.44, .712), (.80, .755), (1.04, .775), (1.05, .752), (.92, .705), (.66, .668)], 4, r=.008); zone(m, 'front', lambda Q: np.minimum(.0055 - np.abs(Q[:, 1] - (.690 + (Q[:, 0] - .44) * .125)), .25 - np.abs(Q[:, 0] - .73)), 5, only=(4,)); modules(m, (.56, .625, .69), .677, .022, .046)
    zone(m, 'front', [(-1, .300), (.50, .300), (.60, .47), (.52, .605), (-1, .625)], 7, r=.02)
    for i in range(6): y = .335 + i * .050; zone(m, 'front', lambda Q: np.minimum(.0065 - np.abs(Q[:, 1] - y), .74 - Q[:, 0]), 14, only=(7,))
    zone(m, 'front', lambda Q: np.minimum(.005 - np.abs(sd_poly(Q, [(-1, .300), (.50, .300), (.60, .47), (.52, .605), (-1, .625)], .02) - .007), Q[:, 1] - .31), 15, only=(7,))
    zone(m, 'front', [(.70, .300), (.92, .320), (.90, .600), (.79, .590)], 7, r=.012); bouclier(m, .275)
    zone(m, 'front', lambda Q: np.minimum(.0065 - np.abs(Q[:, 0] - (.80 + (Q[:, 1] - .45) * .22)), .115 - np.abs(Q[:, 1] - .455)), 5, only=(7,))

def av_calandre(m, S):
    """berline / familiale : calandre large à filets chromés dans le prolongement des optiques"""
    G = [(-1, .505), (.44, .515), (.50, .60), (.46, .700), (-1, .690)]; zone(m, 'front', G, 7, r=.012)
    for i in range(6): y = .535 + i * .028; zone(m, 'front', lambda Q: np.minimum(.0055 - np.abs(Q[:, 1] - y - Q[:, 0] * .02), .6 - Q[:, 0]), 15, only=(7,))
    zone(m, 'front', [(.515, .640), (.50, .705), (.78, .745), (1.06, .782), (1.08, .755), (.96, .690), (.76, .640)], 4, r=.010); zone(m, 'front', lambda Q: np.minimum(.0055 - np.abs(Q[:, 1] - (.652 + np.clip(Q[:, 0] - .72, 0, 9) * .26)), .23 - np.abs(Q[:, 0] - .76)), 5, only=(4,)); modules(m, (.58, .65, .72), .672, .030)
    zone(m, 'front', [(-1, .285), (.60, .285), (.66, .33), (.62, .420), (-1, .420)], 7, r=.015); bouclier(m, .270); zone(m, 'front', lambda Q: seg(Q, .350, .009, -1, .8), 14, only=(7,)); zone(m, 'front', lambda Q: seg(Q, .296, .004, -1, .57), 15, only=(7,))
    zone(m, 'front', [(.74, .33), (.96, .36), (.96, .43), (.78, .42)], 7, r=.012); zone(m, 'front', [(.78, .372), (.93, .385), (.93, .397), (.78, .384)], 5, only=(7,), r=.003)

def av_suv(m, S):
    """SUV : signature haute très fine, optique principale dans un bloc noir, calandre à pavés, sabot alu"""
    zone(m, 'front', [(.36, .700), (.38, .735), (.80, .768), (1.10, .800), (1.10, .775), (.86, .738)], 4, r=.006); zone(m, 'front', lambda Q: np.minimum(.007 - np.abs(Q[:, 1] - (.719 + (Q[:, 0] - .38) * .100)), .31 - np.abs(Q[:, 0] - .73)), 5, only=(4,))
    zone(m, 'front', [(.64, .500), (.62, .650), (.92, .672), (.95, .560), (.88, .500)], 4, r=.02); modules(m, (.68, .76), .545, .060, .066)
    zone(m, 'front', [(-1, .455), (.52, .465), (.56, .56), (.52, .690), (-1, .690)], 7, r=.015)
    for r in range(5):
        for k in range(9): x = .03 + k * .062 + (r % 2) * .031; y = .487 + r * .043; zone(m, 'front', [(x - .021, y - .010), (x + .021, y - .010), (x + .021, y + .010), (x - .021, y + .010)], 15 if r > 2 else 14, only=(7,), r=.003)
    zone(m, 'front', [(-1, .300), (.66, .300), (.72, .35), (.66, .410), (-1, .410)], 7, r=.015); bouclier(m, .36); zone(m, 'front', [(-1, .200), (.42, .200), (.50, .262), (-1, .262)], 17, only=(2,), r=.01)
    zone(m, 'front', lambda Q: seg(Q, .355, .008, -1, .8), 14, only=(7,))

def av_ruban(m, S):
    """électrique : nez plein, ruban lumineux continu, blocs optiques bas en bout de bouclier, fentes d'air"""
    B = [(-1, .690), (.60, .700), (1.06, .748), (1.08, .722), (.62, .660), (-1, .652)]; zone(m, 'front', B, 4, r=.008); zone(m, 'front', lambda Q: np.minimum(sd_poly(Q, B, .008) - .0135, 1.03 - Q[:, 0]), 5, only=(4,))
    P = [(.60, .470), (.58, .565), (.90, .600), (.94, .520), (.88, .470)]; zone(m, 'front', P, 4, r=.018); modules(m, (.63, .71, .79), .497, .046, .058)
    zone(m, 'front', [(-1, .290), (.60, .290), (.68, .335), (.62, .400), (-1, .400)], 7, r=.015)
    for i in range(9): zone(m, 'front', lambda Q, x=.035 + i * .072: np.minimum(.006 - np.abs(Q[:, 0] - x), np.minimum(Q[:, 1] - .30, .39 - Q[:, 1])), 14, only=(7,))
    zone(m, 'front', [(.95, .33), (1.00, .33), (1.02, .58), (.985, .58)], 7, r=.010); bouclier(m, .278); line([(-1, .625), (1.05, .690)], 'front', .0055, m, 3)

def av_masque(m, S):
    """petit crossover : masque noir pleine largeur, optiques à trois traits, sabot"""
    M = [(-1, .575), (.40, .580), (.52, .560), (.98, .590), (1.08, .700), (1.04, .745), (.62, .725), (.40, .700), (-1, .690)]; zone(m, 'front', M, 4, r=.015)
    for i in range(3): zone(m, 'front', lambda Q, y=.610 + i * .036: np.minimum(.0062 - np.abs(Q[:, 1] - y - (Q[:, 0] - .6) * .07), .165 - np.abs(Q[:, 0] - .79 + i * .02)), 5, only=(4,))
    for k in range(6): zone(m, 'front', lambda Q, x=.04 + k * .078: np.minimum(.0045 - np.abs(Q[:, 0] - x - (Q[:, 1] - .635) * .5), .032 - np.abs(Q[:, 1] - .635)), 15, only=(4,))
    zone(m, 'front', [(-1, .310), (.52, .310), (.62, .37), (.56, .470), (-1, .470)], 7, r=.02); bouclier(m, .33); zone(m, 'front', [(-1, .205), (.40, .205), (.48, .275), (-1, .275)], 17, only=(2,), r=.01)
    for y in (.350, .390, .430): zone(m, 'front', lambda Q: seg(Q, y, .008, -1, .8), 14, only=(7,))
    zone(m, 'front', [(.76, .36), (.92, .37), (.92, .45), (.78, .44)], 7, r=.015); zone(m, 'front', lambda Q: .022 - np.hypot(Q[:, 0] - .845, Q[:, 1] - .405), 5, only=(7,))

def av_fourgon(m, S):
    """grand fourgon : grille noire haute, optiques verticales, gros bouclier"""
    G = [(-1, .520), (.50, .530), (.56, .60), (.54, .735), (-1, .750)]; zone(m, 'front', G, 7, r=.02)
    for i in range(4): zone(m, 'front', lambda Q, y=.560 + i * .050: np.minimum(.013 - np.abs(Q[:, 1] - y - Q[:, 0] * .01), .7 - Q[:, 0]), 14, only=(7,))
    P = [(.62, .555), (.61, .790), (.74, .850), (.92, .885), (.95, .83), (.88, .62), (.80, .555)]; zone(m, 'front', P, 4, r=.025); zone(m, 'front', lambda Q: np.minimum(.0065 - np.abs(sd_poly(Q, P, .025) - .016), np.maximum(.66 - Q[:, 0], .60 - Q[:, 1])), 5, only=(4,)); modules(m, (.69,), .640, .062, .085); modules(m, (.71,), .725, .050, .080)
    bouclier(m, .50); zone(m, 'front', [(-1, .29), (.50, .29), (.55, .40), (-1, .40)], 7, only=(2,), r=.02); zone(m, 'front', lambda Q: seg(Q, .345, .010, -1, .8), 14, only=(7,)); zone(m, 'front', [(.70, .33), (.86, .34), (.86, .41), (.70, .40)], 7, only=(2,), r=.02); zone(m, 'front', lambda Q: .024 - np.hypot(Q[:, 0] - .78, Q[:, 1] - .370), 5, only=(7,))

# ---------- faces arrière
def ar_ruban(m, S):
    """ruban fin pleine largeur souligné de pavés"""
    B = [(-1, .800), (1.10, .800), (1.14, .826), (1.10, .852), (-1, .852)]; zone(m, 'rear', B, 13, r=.010); zone(m, 'rear', lambda Q: np.minimum(.0085 - np.abs(Q[:, 1] - .836), 1.08 - Q[:, 0]), 6, only=(13,))
    for k in range(7): x = .50 + k * .082; zone(m, 'rear', [(x, .806), (x + .062, .806), (x + .062, .822), (x, .822)], 6, only=(13,), r=.003)
    bas_ar(m, .42); hayon(m, .58, .58, .795)

def ar_brigade(m, S):
    """SUV sept places : feux en deux blocs carrés reliés par un jonc, seuil haut"""
    tl = [(.56, .790), (.56, .905), (.84, .915), (1.12, .900), (1.10, .800), (.84, .785)]; zone(m, 'rear', tl, 13, r=.016)
    for a, b in ((.585, .70), (.725, .86)): zone(m, 'rear', lambda Q: np.minimum(.007 - np.abs(sd_poly(Q, [(a, .806), (b, .806), (b, .892), (a, .892)], .01) - .009), .3 - 0 * Q[:, 0]), 6, only=(13,))
    zone(m, 'rear', lambda Q: np.minimum(.012 - np.abs(Q[:, 1] - .85), np.minimum(Q[:, 0] - .885, 1.07 - Q[:, 0])), 6, only=(13,)); zone(m, 'rear', lambda Q: seg(Q, .868, .008, -1, .545), 10)
    bas_ar(m, .45, False); zone(m, 'rear', [(.62, .385), (.90, .385), (.90, .415), (.62, .415)], 12, only=(2,), r=.004); hayon(m, .57, .46, .78)

def av_brigade(m, S):
    """SUV sept places : optiques rectangulaires à double trait, calandre à lames verticales"""
    L = [(.50, .640), (.49, .745), (.82, .775), (1.08, .785), (1.06, .690), (.84, .645)]; zone(m, 'front', L, 4, r=.014)
    for y in (.660, .735): zone(m, 'front', lambda Q: np.minimum(.0062 - np.abs(Q[:, 1] - y - (Q[:, 0] - .5) * .075), .24 - np.abs(Q[:, 0] - .765)), 5, only=(4,))
    modules(m, (.56, .65, .74), .688, .028, .064)
    zone(m, 'front', [(-1, .555), (.44, .560), (.47, .64), (.455, .745), (-1, .735)], 7, r=.012)
    for i in range(8): zone(m, 'front', lambda Q, x=.028 + i * .056: np.minimum(.0165 - np.abs(Q[:, 0] - x), .115 - np.abs(Q[:, 1] - .648)), 14, only=(7,))
    zone(m, 'front', [(-1, .300), (.62, .300), (.68, .35), (.64, .430), (-1, .430)], 7, r=.015); bouclier(m, .37); zone(m, 'front', [(-1, .205), (.46, .205), (.54, .265), (-1, .265)], 17, only=(2,), r=.01)
    for y in (.345, .388): zone(m, 'front', lambda Q: seg(Q, y, .008, -1, .8), 14, only=(7,))
    zone(m, 'front', [(.78, .40), (.95, .41), (.95, .50), (.80, .49)], 7, r=.015); zone(m, 'front', lambda Q: .024 - np.hypot(Q[:, 0] - .87, Q[:, 1] - .45), 5, only=(7,))

def av_van2(m, S):
    """fourgon moyen, seconde face : optiques trapézoïdales, calandre fine sous capot, bouclier brut en deux étages"""
    P = [(.58, .590), (.55, .735), (.80, .775), (1.02, .800), (1.03, .720), (.90, .600)]; zone(m, 'front', P, 4, r=.022); zone(m, 'front', lambda Q: np.minimum(.0070 - np.abs(Q[:, 1] - .612 - np.clip(Q[:, 0] - .86, 0, 9) * .75), .17 - np.abs(Q[:, 0] - .775)), 5, only=(4,)); modules(m, (.64, .745), .655, .050, .076)
    zone(m, 'front', [(-1, .655), (.52, .655), (.51, .725), (-1, .735)], 7, r=.012); zone(m, 'front', lambda Q: seg(Q, .694, .008, -1, .48), 15, only=(7,))
    bouclier(m, .53); zone(m, 'front', [(-1, .30), (.62, .30), (.68, .43), (-1, .43)], 7, only=(2,), r=.02)
    for i in range(3): zone(m, 'front', lambda Q, y=.325 + i * .038: seg(Q, y, .009, -1, .8), 14, only=(7,))
    zone(m, 'front', [(.78, .33), (.94, .34), (.94, .43), (.80, .43)], 7, only=(2,), r=.02); zone(m, 'front', lambda Q: .026 - np.hypot(Q[:, 0] - .865, Q[:, 1] - .385), 5, only=(7,))

def ar_masque(m, S):
    M = [(-1, .745), (.42, .745), (.52, .715), (.98, .730), (1.08, .800), (1.04, .855), (.55, .860), (-1, .835)]; zone(m, 'rear', M, 13, r=.012)
    for i in range(3): zone(m, 'rear', lambda Q, y=.745 + i * .040: np.minimum(.0125 - np.abs(Q[:, 1] - y), np.minimum(sd_poly(Q, M, .012) - .006, Q[:, 0] - .56 - i * .03)), 6, only=(13,))
    bas_ar(m, .47); zone(m, 'rear', [(-1, .27), (.42, .27), (.48, .35), (-1, .35)], 17, only=(2,), r=.01); hayon(m, .58, .60, .73)

def bas_ar(m, y=.425, cata=True):
    if cata: zone(m, 'rear', [(.62, .465), (.86, .468), (.86, .490), (.62, .485)], 12, r=.004)
    zone(m, 'rear', lambda Q: np.minimum(y - Q[:, 1], 1.35 - Q[:, 0]), 2)
def hayon(m, x0=.62, y0=.60, haut=.80): line([(x0, .40), (x0 + .025, .60), (x0 + .04, haut)], 'rear', .0055, m, 3, only=(0, 2, 23, 30, 31, 32, 33)); line([(-1, y0), (x0 + .025, y0)], 'rear', .0055, m, 3, only=(0, 2, 23, 30, 31, 32, 33))

def ar_lame(m, S):
    tl = [(.50, .905), (.52, .815), (.78, .800), (1.12, .835), (1.17, .880), (1.02, .925), (.78, .925)]; zone(m, 'rear', tl, 13, r=.012)
    for i in range(4): zone(m, 'rear', lambda Q: np.minimum(sd_poly(Q, tl, .012) - .007, .0112 - np.abs(Q[:, 1] - (.828 + i * .026 + (Q[:, 0] - .8) * .03))), 6, only=(13,))
    zone(m, 'rear', [(-1, .850), (.49, .850), (.485, .895), (-1, .895)], 10, r=.006); bas_ar(m); hayon(m)

def ar_retro(m, S):
    tl = [(.62, .660), (.62, .860), (.86, .870), (.90, .84), (.90, .690), (.84, .655)]; zone(m, 'rear', tl, 13, r=.040); zone(m, 'rear', lambda Q: sd_poly(Q, tl, .040) - .009, 6, only=(13,)); zone(m, 'rear', lambda Q: .010 - np.abs(sd_poly(Q, tl, .040) - .042), 13, only=(6,))
    zone(m, 'rear', [(-1, .735), (.60, .735), (.60, .785), (-1, .785)], 10, r=.02); bas_ar(m, .415); hayon(m, .56, .58, .80)

def ar_bandeau(m, S):
    """bandeau lumineux pleine largeur, trois barrettes obliques à chaque bout"""
    tl = [(-1, .800), (.56, .800), (.80, .785), (1.12, .815), (1.18, .860), (1.02, .890), (.56, .870), (-1, .865)]; zone(m, 'rear', tl, 13, r=.010); zone(m, 'rear', lambda Q: np.minimum(.0060 - np.abs(Q[:, 1] - .834), .60 - Q[:, 0]), 6, only=(13,))
    for x in (.68, .80, .92): zone(m, 'rear', lambda Q: np.minimum(sd_poly(Q, tl, .01) - .008, .040 - np.abs(Q[:, 0] - x + (Q[:, 1] - .835) * .6)), 6, only=(13,))
    bas_ar(m, .44); hayon(m, .60, .60, .78)

def ar_fin(m, S):
    """berline : feux horizontaux fins à double lame"""
    tl = [(.40, .775), (.38, .850), (.80, .865), (1.14, .860), (1.18, .820), (.92, .775)]; zone(m, 'rear', tl, 13, r=.010)
    for y in (.798, .838): zone(m, 'rear', lambda Q: np.minimum(sd_poly(Q, tl, .01) - .007, .0135 - np.abs(Q[:, 1] - y)), 6, only=(13,))
    zone(m, 'rear', lambda Q: seg(Q, .812, .006, -1, .375), 8); bas_ar(m, .40); zone(m, 'rear', lambda Q: seg(Q, .372, .004, -1, .75), 15, only=(2,)); hayon(m, .57, .62, .77)

def ar_suv(m, S):
    tl = [(.52, .800), (.50, .875), (.80, .905), (1.13, .900), (1.16, .860), (1.02, .820), (.92, .690), (.84, .690), (.82, .795)]; zone(m, 'rear', tl, 13, r=.010); zone(m, 'rear', lambda Q: .0125 - np.abs(sd_poly(Q, tl, .01) - .022), 6, only=(13,)); zone(m, 'rear', lambda Q: seg(Q, .850, .008, .60, 1.05), 6, only=(13,))
    zone(m, 'rear', [(-1, .830), (.49, .830), (.485, .868), (-1, .868)], 10, r=.006); bas_ar(m, .47, False); zone(m, 'rear', [(-1, .27), (.46, .27), (.52, .34), (-1, .34)], 17, only=(2,), r=.01); zone(m, 'rear', [(.70, .42), (.92, .42), (.92, .443), (.70, .443)], 12, only=(2,), r=.004); hayon(m, .60, .60, .79)

def ar_van(m, S):
    a, b = S.get('feux', (.640, 1.02)); tl = [(.815, a), (.815, b), (.945, b + .02), (.965, a)]; zone(m, 'rear', tl, 13, only=(0, 23), r=.018); h = (b - a) / 4
    zone(m, 'rear', lambda Q: np.minimum(sd_poly(Q, tl, .018) - .010, np.maximum(np.abs(Q[:, 1] - a - h * .5) * -1 + h * .42, np.minimum(b - Q[:, 1], Q[:, 1] - a - h * 1.75))), 6, only=(13,)); zone(m, 'rear', lambda Q: np.minimum(sd_poly(Q, tl, .018) - .012, h * .30 - np.abs(Q[:, 1] - a - h * 1.35)), 15, only=(13,))
    bas_ar(m, .47); line([(0.003, .47), (0.003, 1.62)], 'rear', .009, m, 3); line([(-1, .50), (.785, .50), (.79, 1.62)], 'rear', .0055, m, 3)

def ar_util(m, S):
    """utilitaires v58 : portes battantes, feux verticaux posés sur l'arête (mesurés depuis l'angle réel, à toute hauteur)"""
    P = m.P; k = P[:, 0] < S['ax'][1] - S['wr'] - .05; b = np.clip((P[:, 1] / .04).astype(int), 0, 99); xm = np.full(100, 9.); zm = np.zeros(100); np.minimum.at(xm, b[k], P[k, 0]); np.maximum.at(zm, b[k], P[k, 2]); ok = zm > .5; yy = (np.arange(100) + .5) * .04
    f = lambda A: (lambda y: np.interp(y, yy[ok], np.convolve(np.pad(A[ok], 2, 'edge'), np.ones(5) / 5, 'valid'))); fx, fz = f(xm), f(zm); d0 = lambda: (m.P[:, 0] - fx(m.P[:, 1])) + (fz(m.P[:, 1]) - m.P[:, 2]); q = d0(); dm = np.full(100, 9.); np.minimum.at(dm, b[k], q[k]); fm = f(dm); d = lambda: d0() - fm(m.P[:, 1]); a, h = S['feux']; w = .088; S['fx'] = fx
    c = lambda y0, y1, e: (lambda Q: np.minimum(np.minimum(w - e - d(), np.minimum(Q[:, 1] - y0 - e, y1 - e - Q[:, 1])), 9)); R = lambda m: S['ax'][1] - S['wr'] - .08 - m.P[:, 0]; t = (h - a)
    if S.get('angle'): y0, y1 = S['angle']; zone(m, 'sideA', lambda Q: np.minimum(w + .032 - d(), np.minimum(Q[:, 1] - y0, y1 - Q[:, 1])), 10, only=(0, 23), mask=R)   # v91 : montant d'angle noir
    zone(m, 'sideA', c(a, h, 0), 13, only=(0, 10, 23), mask=R); zone(m, 'sideA', c(a, a + t * .30, .010), 6, only=(13,), mask=R); zone(m, 'sideA', c(a + t * .30, a + t * .50, .006), 15, only=(13,), mask=R); zone(m, 'sideA', c(a + t * .50, h, .010), 6, only=(13,), mask=R)
    yb = S.get('ybas', .60); zone(m, 'sideA', lambda Q: yb - Q[:, 1], 2, only=(0,), mask=lambda m: np.minimum(S['ax'][1] + .9 - m.P[:, 0], 1.)); ry = float(S['roofy'](S['xr'] + .3)); g = lambda y: float(S['Yi'](y))
    S['fz'] = fz
    if S.get('lisse'): return
    line([(0.003, g(yb)), (0.003, g(ry - .10))], 'rear', .009, m, 3); z = float(fz(1.5)) - .175; mk = lambda m: -m.N[:, 0] - .6; line([(-.1, yb + .035), (z + .02, yb + .035), (z, ry - .16), (z - .06, ry - .10), (-.1, ry - .10)], 'zy', .0065, m, 3, mask=mk)

def extraire_feux(m, S, van=False):
    """optiques seules (coté droit) : stop, clignotant arrière, clignotant avant — le jeu les allume à leur vraie place"""
    out = {}; c = m.F
    def prendre(nom, sel, bud=170):
        if not sel.any(): return
        F = simplify(m.P, m.N, m.F[sel], bud, wn=.05); u, i = np.unique(F, return_inverse=True); P = m.P[u] + m.N[u] * .006; out[nom] = {'p': np.round((P - [(S['xf'] + S['xr']) / 2, 0, 0]) * 1000).astype(int).ravel().tolist(), 'f': i.ravel().tolist()}
    ar = m.P[c].mean(1)[:, 0] < 0
    if van: prendre('stop', ar & (m.R == 6), 120); prendre('cr', ar & (m.R == 15), 60)
    else:
        u = m.A['sr']; k = np.isin(m.R, (13, 6)) & ar; q = u[c[k]]; lo, hi = q.min(), q.max(); cut = hi - .34 * min(hi - lo, .62); m.split(np.where(m.P[:, 0] < 0, u - cut, -1.), 41, [13, 6]); ar = m.P[m.F].mean(1)[:, 0] < 0; prendre('stop', np.isin(m.R, (13, 6)) & ar, 220); prendre('cr', m.R == 41, 90)
    u = m.A['sf']; F = m.F; av = m.P[F].mean(1)[:, 0] > 0; k = np.isin(m.R, (4, 5, 15)) & av & (m.P[F].mean(1)[:, 1] > .52 if not van else np.isin(m.R, (4, 5, 15)) & (m.P[F].mean(1)[:, 1] > .75)); q = u[F[k]]; lo, hi = q.min(), q.max(); cut = hi - .42 * min(hi - lo, .60)
    yc = .52 if not van else .75; m.split(np.where((m.P[:, 0] > 0) & (m.P[:, 1] > yc), u - cut, -1.), 42, [4, 5, 15]); prendre('cf', m.R == 42, 110); return out

# ---------- éléments rapportés
def surf(m, x, y): f = m.F[m.R == 0]; c = m.P[f].mean(1); i = np.argmin((c[:, 0] - x) ** 2 + (c[:, 1] - y) ** 2 + 9 * (c[:, 2] < .5)); return c[i], m.N[f[i]].mean(0)

def handle(C, S, m, x, y, L=.165):
    p, n = surf(m, x, y); R = rot('x', -np.degrees(np.arctan2(n[1], n[2])))
    def tp(P): t = P[:, 0] / (L / 2); P = P.copy(); P[:, 2] -= .012 * t ** 4; P[:, 1] *= 1 - .25 * np.abs(t) ** 3; return P
    C.add('bright' if S.get('jonc') else 'paint', outw(rbox(p + n * .024, (L, .032, .017), .008, 3, R, tp)), mirror=True, lod=2); C.add('det', outw(rbox(p + n * .001, (L * .74, .054, .006), .003, 1, R)), DK, mirror=True, lod=2)

def mirror(C, S, m, x, y, s=1.0):
    p, n = surf(m, x, y - .05); z = p[2] + .115 * s; mat, col = S.get('retro', ('paint', None))
    def tp(P): t = P[:, 2] / (.105 * s); P = P.copy(); f = np.clip(P[:, 0] / (.06 * s), -1, 1); P[:, 1] *= (1 - .10 * t) * (1 - .22 * np.clip(f, 0, 1) ** 2); P[:, 0] -= .030 * (t + 1) * .5 * (f > 0) * f; P[:, 0] -= .012 * t; P[:, 1] += .008 * t; return P
    C.add(mat, outw(rbox((x, y, z), (.125 * s, .135 * s, .215 * s), .040, 5, None, tp)), col, mirror=True); C.add('det', outw(rbox((x - .004, y - .052 * s, z - .005), (.118 * s, .045, .200 * s), .018, 2, None, tp)), K, mirror=True, lod=2)
    C.add('bright', outw(rbox((x - .060 * s, y + .004, z), (.008, .098 * s, .170 * s), .0035, 1)), mirror=True, lod=2); C.add('det', outw(rbox((x + .01, y - .055 * s, (z + p[2]) / 2 - .03), (.075, .030, .16), .012, 2, rot('x', -12))), K, mirror=True, lod=2)

def details(C, S, m):
    if S.get('coupe') is not None: return S['chassis'](C, S, m)
    X, Yf = S['X'], lambda v: float(S['Yf'](v))
    for x, y in ((S['xf'] - .010, S['plF']), (S['xr'] + .008, S['plR'])): C.add('det', outw(rbox((x, y, 0), (.036, .135, .55), .008, 2)), K, lod=2)
    yh = S.get('poi', .80); handle(C, S, m, float(X(-.345)) + .145, Yf(yh)); 
    if not S.get('panneau'): handle(C, S, m, float(X(-.98)) + .01, Yf(yh + .025))
    mirror(C, S, m, S['cowl'] - .10, float(S['belt'](S['cowl'] - .1)) + .088 * S.get('ret', 1), S.get('ret', 1))
    # béquet et troisième feu stop
    q = S.get('bequet')
    if q:
        x, y, w = q; sp = lambda P: np.stack([P[:, 0] + .10 * (P[:, 2] / .56) ** 2, P[:, 1] * (.55 + .45 * np.clip((P[:, 0] + .11) / .22, 0, 1)) - .035 * (P[:, 2] / .56) ** 2 + .10 * P[:, 0], P[:, 2]], 1); mt, cl = S.get('bqm', ('paint', None))
        C.add(mt, outw(rbox((x, y, 0), (.24, .030, w), .010, 2, None, sp)), cl); C.add('lensR', outw(rbox((x - .123, y - .014, 0), (.006, .012, .30), .002, 1)), lod=2)
    b0 = S['g'][0][0]; ws = S['ws']; y0 = ws[0][1]; sl = (S['g'][3][0] - b0) / (float(S['roofy'](S['g'][3][0])) - y0)
    for z0, z1 in ((-.52, .10), (.08, .60)): C.add('det', tube([(b0 - .24 * abs(z) ** 2.2 + .012 + sl * .022, y0 + .034, z) for z in np.linspace(z0, z1, 7)], .006, 5), K, lod=2)
    f = S.get('antenne', (-1.30, 1.428))
    if f: fin = lambda P: np.stack([P[:, 0] * (1 - .55 * np.clip((P[:, 1] + .03) / .06, 0, 1)) - .035 * (P[:, 1] + .03) / .06, P[:, 1], P[:, 2] * (1 - .75 * np.clip((P[:, 1] + .03) / .06, 0, 1))], 1); C.add('det', outw(rbox((f[0], f[1], 0), (.15, .056, .045), .010, 2, None, fin)), K, lod=1)
    if S.get('barres'):                                                  # barres de toit
        xa, xb = S['barres']; xs = np.linspace(xa, xb, 13); z = S['hw'] - S['g'][3][2] - .045; t = np.abs(np.linspace(-1, 1, 13)); ys = [float(S['roofy'](x)) - .042 + .036 * (1 - k ** 8) for x, k in zip(xs, t)]; C.add('bright', tube(np.stack([xs, ys, np.full(13, z)], 1), .013, 7), mirror=True, lod=2)
    if S.get('extra'): S['extra'](C, S, m)

def av_van(m, S):
    """fourgon : grandes optiques hautes, calandre pleine à joncs, bouclier noir"""
    zone(m, 'front', [(.56, .600), (.54, .700), (.72, .800), (.98, .860), (1.02, .820), (.96, .690), (.84, .605)], 4, r=.02); zone(m, 'front', lambda Q: np.minimum(.007 - np.abs(Q[:, 0] - (.565 + (Q[:, 1] - .6) * .1)), .036 - np.abs(Q[:, 1] - .650)), 5, only=(4,)); zone(m, 'front', lambda Q: np.minimum(.007 - np.abs(Q[:, 1] - (.614 + np.clip(Q[:, 0] - .84, 0, 9) * .7)), .15 - np.abs(Q[:, 0] - .71)), 5, only=(4,)); modules(m, (.63, .73), .650, .050, .070)
    zone(m, 'front', [(-1, .590), (.50, .600), (.49, .680), (-1, .690)], 7, r=.015)
    for y in (.618, .650): zone(m, 'front', lambda Q: np.minimum(.007 - np.abs(Q[:, 1] - y - Q[:, 0] * .02), .6 - Q[:, 0]), 15 if y > .63 else 14, only=(7,))
    bouclier(m, .47); zone(m, 'front', [(-1, .27), (.60, .27), (.64, .40), (-1, .40)], 7, only=(2,), r=.02)
    for y in (.305, .345): zone(m, 'front', lambda Q: seg(Q, y, .008, -1, .8), 14, only=(7,))
    zone(m, 'front', lambda Q: .030 - np.hypot(Q[:, 0] - .80, Q[:, 1] - .36), 5, only=(2,))

def enseigne(col, dy=0, base=K, size=(.17, .13, .46)):
    def f(C, S, m): y = float(S['roofy'](.0)); C.add('det', outw(rbox((-.10, y + .022, 0), (.16, .04, .40), .015, 2)), base); C.add('det', outw(rbox((-.10, y + .10 + dy, 0), size, .025, 2)), col)
    return f

def interior(C, m, S):
    """fond des optiques, garnissage intérieur, sièges, planche de bord, volant (voiture du joueur : vitres transparentes)"""
    for zn, col, d in ((4, (.012, .012, .014), .010), (13, (.012, .010, .010), .010)):
        f = simplify(m.P, m.N, m.F[m.R == zn], 500); q = np.array([1, 1, -1.]); P = m.P - m.N * d; C.add('det', (P, m.N, f), col); C.add('det', (P * q, m.N * q, f[:, ::-1]), col)
    c = m.P[m.F].mean(1); k = np.isin(m.R, (0, 2, 10)) & (c[:, 1] > .45) & (c[:, 0] < S.get('xgarn', 1.05)); f = simplify(m.P, m.N, m.F[k], 1800, wn=.1)
    for q in (1, -1): P = (m.P - m.N * .022) * [1, 1, q]; C.add('det', (P, -m.N * [1, 1, q], f[:, ::-1] if q > 0 else f), (.05, .05, .054))
    if S.get('coque_seule'): return                                       # habitacle détaillé à part (habitacle.py)
    sx, h = S.get('seat', (S['cowl'] - .70, float(S['belt'](S['cowl'])) - .915)); g = (.030, .031, .035); g2 = (.055, .056, .062)
    def back(P): t = P[:, 1] / .32; P = P.copy(); P[:, 2] *= 1 - .22 * np.clip(t, 0, 1) ** 2; P[:, 0] += .035 * (P[:, 2] / .24) ** 2; return P
    for x, w in (((sx, .50),) if S.get('panneau') else ((sx, .50), (sx - .86, .50))):
        for z in (.36, -.36):
            C.add('det', outw(rbox((x - .27, .86 + h, z), (.13, .62, w), .05, 3, rot('z', 14), back)), g); C.add('det', outw(rbox((x - .27 - .045, .86 + h, z), (.06, .50, w * .55), .03, 2, rot('z', 14), None)), g2)
            C.add('det', outw(rbox((x, .56 + h, z), (.52, .16, w), .05, 2, rot('z', 5))), g); C.add('det', outw(rbox((x - .375, 1.235 + h, z), (.09, .17, .25), .04, 3, rot('z', 12))), g)
    d = S.get('dash', (S['cowl'] + .02, float(S['belt'](S['cowl'])) - .055)); C.add('det', outw(rbox((d[0] + .10, d[1], 0), (.62, .14, 1.32), .05, 3)), (.020, .021, .023)); C.add('det', outw(rbox((d[0] - .16, d[1] + .11, -.37), (.03, .11, .28), .01, 2, rot('z', 12))), (.012, .013, .016)); C.add('det', outw(rbox((d[0] - .18, d[1] + .09, 0), (.02, .15, .26), .01, 2, rot('z', 12))), (.02, .03, .045))
    t = np.linspace(0, 2 * np.pi, 28, endpoint=False); R = rot('z', 24); C.add('det', tube(np.stack([0 * t, .18 * np.sin(t), .185 * np.cos(t)], 1) @ R.T + [d[0] - .34, d[1] + .05, -.37], .014, 8, True), (.015, .015, .016)); C.add('det', outw(rbox((d[0] - .33, d[1] + .05, -.37), (.04, .10, .34), .015, 2, R)), (.02, .02, .022))
    C.add('det', outw(rbox((S['g'][3][0] + .26, float(S['roofy'](S['g'][3][0])) - .145, 0), (.03, .06, .22), .012, 2)), (.015, .015, .016))

from modeles import MODELS                                              # noqa : proportions de chaque modèle

def make(name, out, levels='0123'):
    res = []; import modeles, gros, deux
    for mod in (gros, deux):
        if name in mod.MODELS: return mod.make(name, out, levels)
    for lv, sfx, body, ratio in ((0, '_hi', 40000, 1.), (1, '', 8200, .42), (2, '_far', 2600, .16), (3, '_ufar', 950, .05)):
        if str(lv) not in levels: continue
        S = shape(MODELS[name](sys.modules[__name__])); S['lod'] = lv; S['hero'] = lv == 0; C = build(S); dx = (S['xf'] + S['xr']) / 2; C.parts = [(*q[:2], q[2] - [dx, 0, 0], *q[3:]) for q in C.parts]; f = f'{out}/{name}{sfx}.glb'; n = C.export(f, body, ratio, lv); res.append((sfx, n, os.path.getsize(f) // 1024))
    print(name, res)

JOUEUR = ('u6', 'u10', 'u14', 'u17', 'lutece', 'mistral', 'aurore', 'concorde', 'riviera', 'atlas', 'odyssee', 'furia', 'cargo', 'tramontane', 'meridien')   # conduisibles : version _hi avec habitacle

if __name__ == '__main__':
    out = sys.argv[2] if len(sys.argv) > 2 else '/tmp/cars'
    from modeles import MODELS
    import gros, deux
    for n in ([q for q in MODELS if q not in ('fourgon', 'brigade')] + list(gros.MODELS) + list(deux.MODELS) if sys.argv[1] == 'all' else sys.argv[1].split(',')): make(n, out, sys.argv[3] if len(sys.argv) > 3 else ('0123' if n in JOUEUR else '123'))

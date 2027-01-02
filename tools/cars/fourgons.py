# Utilitaires réalistes : caisse en volume implicite (flanc, capot, pare-brise, pavillon, portes arrière), tôlerie réellement emboutie,
# une carrosserie par famille, habillage découpé dans la tôle (aucune texture). Dessins originaux, ni nom ni logo.
# python3 fourgons.py <dossier> <noms|all> [niveaux]
import sys, os
import numpy as np, moderne as M, cars as c
from carkit import *
from body import zone, line, recess, hem, curve
from moderne import smin, smax, pc, brise, sp
K, K2, DK = (.018, .018, .02), (.050, .051, .055), (.010, .010, .011); GRIS = (.30, .31, .32); BLANC = (.86, .87, .875)
rb = lambda ce, s, r=.01, n=2, R=None, t=None: outw(rbox(ce, s, r, n, R, t))
rect = lambda a, b, d, e: [(a, b), (d, b), (d, e), (a, e)]

def volume(D):
    S = dict(yb=.26, tum=.050, dome=.02, cf=.30, pf=2.5, cr=.035, prr=5., k_nez=.10, k_av=.20, k_toit=.16, k_mont=.10, k_ar=.055, k_front=.14, bw=.20, voie=.02, tw=.215, rim=.215, garde=.045, lev=.014, pav=.10, par=.015, crt=.060, aile=0, hanche=0, flanc=1, emb=(), plis=(), tuck=.030, emb_ar=(), nerv=1); S.update(D)
    L, W, H = S['L'], S['W'], S['H']; hw = S['hw'] = W / 2 + S.get('dw', 0); xf, xr = L / 2, -L / 2; a0 = xf - S['fo']; a1 = a0 - S['wb']; S.update(xf=xf, xr=xr, a0=a0, ax=(a0, a1)); xw = S['xw'] = a0 - S['recul']; yw = S['cowl_y']; S['cowl'] = xw - .05
    yh = S['tete']; xh = S['xh'] = xw - (yh - yw) * S['cot']; nez = S['nez']; hood = pc([(xf + .2, nez - .16), (xf - .02, nez - .05), (xf - .10, nez), (xf - .28, nez + .46 * (yw - nez)), (xw + .18, yw - .035), (xw - .05, yw + .02), (xw - 2, yw + .05)]); S['top'] = hood
    roof = S['roofy'] = pc([(xh + .6, yh - .34), (xh + .10, yh - .015), (xh - .02, yh + .030), *[(xh - a, yh + b * (H - yh)) for a, b in S.get('galbe', ((.28, .42), (.62, .80), (1.05, .97), (1.5, 1.)))], (a1, H), (xr + .5, H - .004), (xr, H - S.get('chute', .030))])
    prof = pc([(y + S.get('dnez', 0) * np.clip((y - .3) / .5, 0, 1), d) for y, d in S.get('pfa', [(.15, -.10), (.27, -.045), (.36, -.004), (.48, 0), (.60, -.004), (.66, -.020), (.72, -.050), (.90, -.072), (1.02, -.105), (1.15, -.17), (1.4, -.34)])])
    bu = S.get('ybu', .60); prr = pc([(.15, .09), (.27, .05), (.34, .006), (.42, 0), (bu - .035, 0), (bu, .006), (bu + .012, .070), (bu + .06, .078), (H * .55, .082), (H - .25, .105), (H - .05, .125), (H + .1, .14)]); S['belt'] = lambda x: np.full(np.shape(x), S['ceinture'], float); R = S['wr'] + S['garde']; nk = np.hypot(1, S['cot'])
    yt0 = S.get('ytum', 1.10)
    def Zs(x, y):
        u = np.clip((x - a0 + .30) / (xf - a0 + .30), 0, 1.3); v = np.clip((a1 - .2 - x) / (a1 - .2 - xr), 0, 1.3); h = np.maximum(y - yt0, 0)
        z = hw - S['pav'] * u ** 2.4 - S['par'] * v ** 2 - S['tum'] * h - .018 * h ** 2 - .045 * np.clip(yt0 - y, 0, 1) ** 1.7 - S['tuck'] * sm(.52, .30, y) - S.get('cabt', .10) * np.maximum(y - S['ceinture'] + .05, 0) * sm(xh - .9, xh + .2, x)
        for a in (a0, a1):                                                    # lèvre d'aile emboutie
            r = np.hypot(x - a, np.maximum(y - S['wr'], -.02 if 1 else 0)) - R; z = z + S['lev'] * (1 - sm(S.get('la', .055), S.get('la', .055) + .036, r)) * sm(.30, .36, y)
        for P, r, d, e in S['emb']: Q = np.stack([x.ravel(), y.ravel()], 1); z = z - d * sm(-e, e, sd_poly(Q, P, r)).reshape(np.shape(x))
        for f, d, e, x0, x1 in S['plis']: t = y - f(x); z = z + d * np.exp(-(t / e) ** 2) * sm(x0 - .06, x0 + .06, x) * (1 - sm(x1 - .06, x1 + .06, x))
        return z
    def comps(P):
        x, y, z = P[..., 0], P[..., 1], np.abs(P[..., 2]); q = z / hw; f = {}
        f['ls'] = Zs(x, y) - z; f['lt'] = hood(x) - .085 * np.clip(q, 0, 1.2) ** 2.4 + S['dome'] * (1 - sm(.40, .50, z + .25 * (xf - x - .3))) * sm(xf - .06, xf - .30, x) - y
        f['lf'] = xf + prof(y) - S['cf'] * np.clip(q, 0, 1.25) ** S['pf'] - x
        lr = x - (xr + prr(y) + S['cr'] * np.clip(q, 0, 1.25) ** S['prr'])
        for G, r, d, e in S['emb_ar']: lr = lr - d * sm(-e, e, sd_poly(np.stack([z.ravel(), y.ravel()], 1), G, r)).reshape(np.shape(x))
        if S.get('coupe'): lr = x - S['coupe']
        f['lr'] = lr; f['gw'] = (xw - (y - yw) * S['cot'] - S['bw'] * np.clip(z / .8, 0, 1.3) ** 2.3 - x) / nk; gr = roof(x) - S['crt'] * np.clip(q, 0, 1.2) ** 2.4 - y
        if S['nerv']: gr = gr - .007 * sm(-.25, .25, np.cos(z * 2 * np.pi / .21)) * (1 - sm(hw - .30, hw - .22, z)) * (1 - sm(xh - .75, xh - .60, x)) * sm(xr + .14, xr + .24, x)
        f['gr'] = gr; f['gs'] = f['ls']; f['gb'] = lr
        av = smin(f['lt'], f['lf'], S['k_nez']); cab = np.minimum(smin(f['gw'], gr, S['k_front']), xw + .12 - x); pr = smax(av, cab, .022); w = sm(xw - .10, xw + .25, x) * (1 - sm(yw, yw + .15, y)); wm = np.exp(-(np.clip(f['gw'], 0, 9) / .10) ** 2) * sm(yw - .05, yw + .1, y) * (1 - w)
        k = S['k_toit'] + (S['k_av'] - S['k_toit']) * w + (S['k_mont'] - S['k_toit']) * wm; F = smin(smin(f['ls'], pr, k), lr, S['k_ar']); f['F'] = f['lo'] = F; f['up'] = cab; return f
    S['comps'] = comps; S['Zs'] = Zs; return S

def jantes(C, S):
    """roue en tôle : voile embouti percé de trous ronds ou oblongs, cabochon, écrous ; ou enjoliveur à branches (S['enjo'])"""
    R, w, rr = S['wr'], S['tw'], S['rim']; h = w / 2; lod = S['lod']; sg = (60, 34, 18, 12)[lod]; col = S.get('tole', GRIS)
    pr = [(rr - .004, -h + .014), (rr + .010, -h + .005), (rr + .016, -h + .009), (rr + .034, -h - .003), (R - .040, -h - .003), (R - .020, -h + .008), (R - .007, -h + .020), (R - .001, -h + .036)]; tp = list(pr)
    if lod == 0:
        for g in (-.062, -.021, .021, .062): tp += [(R, g - .006), (R - .008, g - .0045), (R - .008, g + .0045), (R, g + .006)]
    tp += [(r, -z) for r, z in pr[::-1]]; tire = revolve(tp if lod == 0 else [pr[i] for i in (0, 3, 4, 6, 7)] + [(pr[i][0], -pr[i][1]) for i in (7, 6, 4, 3, 0)] if lod == 1 else [pr[3], pr[4], (pr[7][0], -pr[7][1]), (pr[4][0], -pr[4][1]), (pr[0][0], -pr[0][1])], sg, crease=50 if lod else 28)
    bar = revolve([(rr - .003, h - .012), (rr + .005, h - .005), (rr + .003, h - .001), (rr - .010, h - .003), (rr - .015, h - .014), (rr - .022, h - .06), (rr - .035, -h + .03), (rr - .004, -h + .012)][:: 1 if lod == 0 else 2], sg, crease=30); parts = [('rim' if col[0] > .1 else 'det', bar, col)]
    fond = face(revolve([(.001, h - .125), (rr - .03, h - .125)], sg), 2); enj = S.get('enjo')
    if lod < 3:
        nr, na = ((30, 180), (10, 60), (4, 18))[lod]; r = np.linspace(.001, rr - .014, nr); a = np.linspace(0, 2 * np.pi, na, endpoint=False); A, Q = np.meshgrid(a, r, indexing='ij'); t = Q / rr
        if enj: z = h - .020 - .016 * np.exp(-((t - .55) / .30) ** 2) + .006 * np.exp(-(t / .18) ** 2)
        else: z = np.interp(t, [0, .26, .33, .44, .56, .70, .80, .90, 1], np.array([-.012, -.012, -.040, -.046, -.034, -.024, -.034, -.052, -.056]) + h)
        P = np.stack([Q * np.cos(A), Q * np.sin(A), z], -1).reshape(-1, 3); m = Mesh(P, grid_faces(na, nr, True)); m.normals()
        if lod < 2:
            n = enj or S.get('trous', 12); th = np.arctan2(m.P[:, 1], m.P[:, 0]); dth = (th + np.pi / n) % (2 * np.pi / n) - np.pi / n; ra = np.hypot(m.P[:, 0], m.P[:, 1])
            if enj: u = np.clip((ra / rr - .42) / .44, 0, 1); f = np.minimum(np.radians(360 / n * .5) * ra - .016 - .020 * u - np.abs((np.abs(dth) - 0) * ra), np.minimum(ra - rr * .46, rr * .84 - ra))
            else: f = S.get('dt', .017) - np.hypot((ra - rr * .755) * S.get('ov', 1.), dth * ra)
            m.split(f, 1); m.drop(1)
        g = face((m.P, m.N, m.F), 2); clair = col[0] > .1; parts.append(('rim' if clair else 'det', g, col))
        if lod == 0 and not enj:
            for b in np.linspace(.3, 2 * np.pi + .3, S.get('ecrous', 5), endpoint=False): parts.append(('rim', rb((rr * .40 * np.cos(b), rr * .40 * np.sin(b), h - .040), (.022, .022, .026), .006, 1), (.40, .41, .42)))
            parts.append(('det', face(revolve([(.0005, h + .006), (rr * .18, h + .004), (rr * .23, h - .004), (rr * .24, h - .04)], 32, crease=30), 2), S.get('cabo', (.03, .03, .032))))
    else: parts.append(('rim' if col[0] > .1 else 'det', face(revolve([(.001, h - .030), (rr * .96, h - .030)], sg), 2), col))
    for (nm, ax, s) in (('FL', 0, 1), ('FR', 0, -1), ('RL', 1, 1), ('RR', 1, -1)):
        ct = np.array([S['ax'][ax], R, s * -(S['hw'] - S['voie'] - h)]); q = np.array([1, 1, -s])
        for mat, p, cc in [('tire', tire, None)] + parts + ([('det', fond, (.008, .008, .009))] if lod < 3 else []): C.add(mat, (p[0] * q + ct, p[1] * q, p[2] if -s > 0 else p[2][:, ::-1]), cc, wheel='Wheel' + nm, w=99.)

def retroviseur(C, S, m):
    """grand rétroviseur d'utilitaire : bras, coque noire, deux miroirs, répétiteur"""
    x = S['a0'] - S.get('dretro', .33); y = S['ceinture'] + S.get('hretro', .20); z0 = float(S['Zs'](np.array([x]), np.array([y - .10]))[0]); k = S.get('kretro', 1.); z = z0 + .175 * k
    def tp(P): t = np.clip(P[:, 0] / (.07 * k), -1, 1); P = P.copy(); g = 1 - .20 * np.clip(t, 0, 1) ** 1.6; P[:, 1] *= g; P[:, 2] *= g; P[:, 0] -= .05 * (P[:, 2] / .11) * (t > 0) * .5; return P
    C.add('det', rb((x, y, z), (.15 * k, .335 * k, .205 * k), .050, 5, None, tp), S.get('colretro', K), mirror=True); C.add('det', rb((x + .010, y - .115 * k, z0 + .055), (.085, .065, .19), .022, 2, rot('x', -10)), K, mirror=True, lod=2)
    C.add('bright', rb((x - .073 * k, y + .045 * k, z), (.008, .205 * k, .165 * k), .003, 1), mirror=True, lod=2); C.add('bright', rb((x - .073 * k, y - .110 * k, z), (.008, .070 * k, .165 * k), .003, 1), mirror=True, lod=1); C.add('det', rb((x + .040 * k, y + .02, z + .088 * k), (.05, .018, .012), .004, 1), (.75, .28, .02), mirror=True, lod=1)

def poignee(C, S, x, y, L=.17, col=K, vert=False):
    z = float(S['Zs'](np.array([x]), np.array([y]))[0]); s = (.036, L, .020) if vert else (L, .036, .020); C.add('det', rb((x, y, z + .018), s, .010, 3), col, mirror=True, lod=2); C.add('det', rb((x, y, z + .002), (s[0] * (1 if vert else .7) + .02, s[1] * (.7 if vert else 1) + .02, .006), .003, 1), DK, mirror=True, lod=1)

def _ray(S, xc, t, y):
    lo = np.zeros(len(t)); hi = np.full(len(t), 2.2); d = np.stack([np.cos(t), 0 * t, np.sin(t)], 1); o = np.stack([xc + 0 * t, y, 0 * t], 1)
    for _ in range(36): mi = (lo + hi) / 2; v = S['comps'](o + d * mi[:, None])['F'] > 0; lo = np.where(v, mi, lo); hi = np.where(v, hi, mi)
    return lo
def construire(D, lod, hero):
    S = volume(D); g = np.meshgrid(np.linspace(S['a0'] - 3.2, S['a0'] + .2, 200), np.linspace(.3, 1.4, 90)); S = volume(dict(D, dw=S['W'] / 2 - float(S['Zs'](*g).max()))); S['lod'] = lod; S['hero'] = hero; m = M.maillage(S, .0125 if lod < 2 else .025); S['rm'] = m; m.lod = lod; m.yinv = m.xinv = lambda v: v; m.ks = 1.
    hw, wr, H, xr, xf, a0, a1, xh, xw = (S[k] for k in ('hw', 'wr', 'H', 'xr', 'xf', 'a0', 'ax', 'xh', 'xw')); a1 = a1[1]; A = m.A; C = Car(); sd = lambda m: m.N[:, 2] - .45; fr = lambda m: np.minimum(m.P[:, 0] - a0 - .02, 1.); re = lambda m: np.minimum(-m.N[:, 0] - .5, a1 - .15 - m.P[:, 0]); bord = lambda m: a1 - S['wr'] - .05 - m.P[:, 0]
    k = np.where((np.abs(m.P[:, 1] - 1.25) < .05) & (m.P[:, 0] < xr + .30) & (m.P[:, 2] > hw - .25))[0]; k = k[np.argsort(np.abs(-m.N[k, 0] - m.N[k, 2]))[:16]]; S['sc'] = sc = float(A['sr'][k].mean()) if len(k) else 0.; col = S.setdefault('couleurs', {})
    # --- vitrage
    V = S['vitre']; zone(m, 'sideA', V, 10, r=.05, mask=sd); zone(m, 'sideA', lambda Q: sd_poly(Q, V, .05) - .016, 1, only=(10,), mask=sd)
    for a, b, e in S.get('montants', ()): zone(m, 'sideA', lambda Q: brise(Q, [a, b], e), 10, only=(1,))
    ws = lambda Q: np.minimum(np.minimum(A['ls'] - S.get('mpb', .075) if len(A['ls']) == len(m.P) else 1., .060 - A['gw']), smin(S['tete'] - .035 - .05 * (Q[:, 0] / .8) ** 2 - Q[:, 1], Q[:, 1] - S['cowl_y'] + .035 - .02 * (np.abs(Q[:, 0]) / .8) ** 2, .03)); av_ = lambda m: np.minimum(m.N[:, 0] - .12, xw + .10 - m.P[:, 0])
    zone(m, 'zy', ws, 10, mask=av_); zone(m, 'zy', lambda Q: np.minimum(ws(Q) - .022, Q[:, 1] - S['cowl_y'] - .030), 1, only=(10,), mask=av_)
    zone(m, 'top', lambda Q: np.minimum(xw + .085 - .16 * np.abs(Q[:, 1]) ** 2.2 - Q[:, 0], .74 - np.abs(Q[:, 1])), 10, only=(0,), mask=lambda m: np.minimum(np.minimum(m.N[:, 1] - .2, S['cowl_y'] + .10 - m.P[:, 1]), m.P[:, 0] - xw + .12))
    # --- face avant
    F = S['av']; F['drl'] = F.get('drl2') or [([(x + (.030 if i == 0 else 0), y - .024) for i, (x, y) in enumerate(F['phare'][1:1 + F.get('nd', 3)])], .0078)] if not F.get('chrome') else (); L_ = lambda P, z, r=.012, only=(0,): zone(m, 'front', P, z, r=r, only=only, mask=fr); yb_ = S.get('bouclier')
    if yb_: zone(m, 'front', yb_, 2, r=.05, mask=fr)
    for P, r in F.get('noir', ()): L_(P, 10, r, (0, 2))
    if F.get('lisse'): F['phare'] = curve(F['phare'], 44, True)
    L_(F['phare'], 4, F.get('rp', .03) if not F.get('lisse') else 0., (0, 2, 10))
    if F.get('chrome'): zone(m, 'front', lambda Q: sd_poly(Q, F['phare'], F.get('rp', .03)) - .010, 8, only=(4,), mask=fr); [zone(m, 'front', lambda Q: F['chrome'] + .012 - np.hypot(Q[:, 0] - x, Q[:, 1] - y), 4, only=(8,), mask=fr) for x, y in F['bulbes']]
    if lod >= 2:
        for P, e in F.get('drl', ()): zone(m, 'front', lambda Q: brise(Q, P, e), 5, only=(4, 10), mask=fr)
    for P, e in F.get('cligno', ()): zone(m, 'front', lambda Q: brise(Q, P, e), 17, only=(4, 8), mask=fr)
    for G, r, ys, e, z in F['grilles']:
        L_(G, 7, r, (0, 2, 10))
        for y in ys: zone(m, 'front', lambda Q: np.minimum(e - np.abs(Q[:, 1] - y), sd_poly(Q, G, r) - .004), z, only=(7,))
    for P, r in F.get('ouies', ()): L_(P, 7, r, (0, 2, 10))
    for P, e, z in F.get('traits', ()): zone(m, 'front', lambda Q: brise(Q, P, e), z, only=(0, 2, 7, 10), mask=fr)
    zone(m, 'front', lambda Q: S.get('lame', .335) - Q[:, 1], 10, only=(0, 2), mask=fr)
    xo = a0 - .25; th = np.linspace(0, np.pi / 2, 400); rayon = lambda t, y: _ray(S, xo, t, y); q_ = np.array([np.cos(th), np.sin(th)]).T * rayon(th, np.full(400, .66))[:, None]; s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q_, axis=0), axis=1))]
    def pose(u, v): t = np.interp(u, s_, th); r = rayon(t, np.asarray(v, float)); return np.stack([xo + r * np.cos(t), np.asarray(v, float), r * np.sin(t)], 1)
    S['pose'] = pose
    # --- arrière : pare-chocs à marchepied, feux d'angle
    bu = S.get('ybu', .60); cp = S.get('coupe')
    if not cp:
        zone(m, 'sideA', lambda Q: np.minimum(bu + .010 - Q[:, 1], a1 - wr - S.get('xbu', .12) - Q[:, 0]), 2); Ar = S['ar']
        for P, r, z in Ar.get('fonds', ()): zone(m, 'rear', [(sc + u, v) for u, v in P], z, r=r, only=(0, 2), mask=bord)
        zone(m, 'rear', [(sc + u, v) for u, v in Ar['feu']], 13, r=Ar.get('rf', .012), only=(0, 2, 10), mask=bord)
        for z, L0 in ((6, Ar['rouges']), (18, Ar.get('clairs', ())), (17, Ar.get('ambre', ()))):
            for P in L0: zone(m, 'rear', lambda Q: np.minimum(sd_poly(Q, [(sc + u, v) for u, v in P], .008), sd_poly(Q, [(sc + u, v) for u, v in Ar['feu']], Ar.get('rf', .012)) - .007), z, only=(13,), mask=bord)
    # --- bas de caisse, baguettes, rail
    for P, r, z in S.get('bas', ()): zone(m, 'sideA', P, z, r=r, only=(0,), mask=sd)
    if S.get('rail') and lod < 3: x0, x1, y = S['rail']; zone(m, 'sideA', rect(x0, y - .020, x1, y + .020), 19, r=.012, mask=sd); zone(m, 'sideA', rect(x0 + .01, y - .006, x1 - .02, y + .006), 15, only=(19,), mask=sd)
    # --- joints
    J = lambda P, how='sideA', mask=sd, w=.0070: line(P, how, w, m, 3, only=(0, 2, 10), mask=mask)
    for P in S['joints']: J(P)
    yp0, yp1, zp = S['portes']; J = (lambda *a, **k: None) if cp and False else J; cp or J([(0, yp0), (0, yp1)], 'zy', re, .010); cp or J([(0, yp0), (zp - .05, yp0), (zp, yp0 + .05), (zp - S.get('incl', .03), yp1 - .07), (zp - S.get('incl', .03) - .07, yp1), (0, yp1)], 'zy', re, .009)
    J(curve(S.get('capot', [(xf - .125, 0), (xf - .130, .25), (xf - .150, .46), (xf - .205, .64), (xf - .32, .755), (xw + .03, .82)]), 60), 'top', lambda m: np.minimum(np.minimum(m.N[:, 1] - .25, m.P[:, 0] - xw - .03), S['cowl_y'] + .05 - m.P[:, 1]))
    # --- habillage
    def teinte(how, f, rgb, only=(0,), mask=None, r=0.):
        z = next((q for q, v in col.items() if v == ('paint', rgb)), 30 + len(col)); col[z] = ('paint', rgb); zone(m, how, f, z, r=r, only=only, mask=mask); return z
    S['teinte'] = teinte; S['m_re'] = lambda m: np.minimum(-m.N[:, 0] - .45, a1 - .15 - m.P[:, 0]); S['m_sd'] = sd
    if S.get('deco'): S['deco'](teinte, S, m, lod)
    pj = []                                                                   # projecteurs : centre et normale sur la tôle
    for x, y in F.get('bulbes', ()): a_, b_, c_ = pose(np.array([x, x + .02, x]), np.array([y, y, y + .02])); n = np.cross(c_ - a_, b_ - a_); n = n * np.sign(n[0]); pj.append((a_, n / np.linalg.norm(n)))
    # --- creux, passages de roue, parties
    recess(m, 1, .004, 10); recess(m, 4, .008, 10); recess(m, 8, .004, 10); recess(m, 7, .045, 7); recess(m, 14, .012, 7); recess(m, 13, .003, 13); recess(m, 19, .016, 19)
    ga = S['garde']; 
    for a in S['ax'][:1 if cp else 2]: zone(m, 'sideA', lambda Q: np.where(Q[:, 1] > wr, wr + ga - np.hypot(Q[:, 0] - a, Q[:, 1] - wr), wr + ga - np.abs(Q[:, 0] - a)), 9, only=range(0, 60), mask=lambda m: m.P[:, 2] - .45)
    m.drop(9); hem(m, S, wr + ga, .42, 0, 16); recess(m, 3, .010, 3)
    ZM = {0: ('paint', None), 1: ('glass', None), 2: ('det', S.get('plast', K2)), 3: ('det', (.006, .006, .007)), 4: ('glass', None), 5: ('lensF', None), 6: ('lensR', None), 7: ('det', (.008, .008, .009)), 8: ('bright', None), 10: ('det', K), 12: ('det', (.16, .006, .005)), 13: ('lensR' if lod >= 3 else 'glass', None), 14: ('det', DK), 15: ('bright', None), 16: ('det', DK), 17: ('det', (.72, .24, .02)), 18: ('det', (.62, .63, .64)), 19: ('det', (.02, .02, .022))}; ZM.update(col)
    if S.get('base'): ZM[0] = ('paint', S['base'])
    if lod >= 3: ZM[4] = ('lensF', None)
    for z, (mat, cc) in ZM.items():
        f = m.F[m.R == z]
        if len(f): C.add(mat, (m.P, m.N, f), cc, w=0, mirror=True)
    if S.get('feux_seuls'):                                                  # optiques seules (stop, clignotants), allumées par le jeu
        out = {}; ce = m.P[m.F].mean(1); u = A['sf'] if len(A['sf']) == len(m.P) else m.A['sf']; k = np.isin(m.R, (4, 5, 8)) & (ce[:, 0] > 0); q = u[m.F[k]]; m.split(np.where(m.P[:, 0] > a0, u - q.max() + .17, -1.), 42, [4, 5, 8, 17])
        for nm, sel, bud in (('stop', (m.R == 6) & (ce[:, 0] < 0) if len(ce) == len(m.R) else (m.R == 6), 160), ('cr', (m.R == 17) & (m.P[m.F].mean(1)[:, 0] < 0), 70), ('cf', m.R == 42, 110)):
            f = simplify(m.P, m.N, m.F[sel], bud, wn=.05); w, i = np.unique(f, return_inverse=True); out[nm] = {'p': np.round((m.P[w] + m.N[w] * .006) * 1000).astype(int).ravel().tolist(), 'f': i.ravel().tolist()}
        return out
    S['g'] = [(xw, 0, 0)] * 3 + [(xh - .05, xr + .3, .25)]; S['panneau'] = 1
    if hero:
        S['seat'] = (a0 - .98, S['siege']); S['dash'] = (a0 - .52, S['cowl_y'] - .17); S['xgarn'] = xw - .05; C.add('det', rb(((xw + a0 - .30) / 2, S['cowl_y'] - .085, 0), (xw - a0 + .36, .05, W_(S) * 1.50), .02, 2), (.020, .021, .023)); c.interior(C, m, S); xc = S['cloison']; C.add('det', rb((xc, (float(S['roofy'](xc)) + .42) / 2, 0), (.03, float(S['roofy'](xc)) - .62, W_(S) * 1.62), .02, 1), (.16, .165, .17))
        C.add('det', rb((a0 - .94, .86 + S['siege'], 0), (.13, .62, .36), .05, 3, rot('z', 14)), (.030, .031, .035))
    for a in S['ax']:
        R = wr + ga; t = np.linspace(.02, np.pi - .02, 26); p = np.stack([a + R * np.cos(t), wr + R * np.sin(t)], 1); q = np.vstack([[a, wr, .42], np.c_[p, np.full(len(p), .42)]]); Fq = np.array([[0, i, i + 1] for i in range(1, len(p))]); C.add('det', face(smooth(q, Fq, 60), 2), DK, mirror=True, lod=1)
    for P, e in (F.get('drl', ()) if lod < 2 else ()):
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(P), axis=0), axis=1))]; t = np.linspace(0, d[-1], (28, 8)[lod]); q = pose(np.interp(t, d, [a[0] for a in P]), np.interp(t, d, [a[1] for a in P])); C.add('lensF', tube(q - [.004, 0, .002], .0085, (8, 4)[lod]), mirror=True, lod=1)
    for i, (p, n) in enumerate(pj if lod < 2 else ()):
        r = F.get('rb') or F.get('chrome') or .036; n = n * [1, .3, 1]; n /= np.linalg.norm(n); u = np.cross([0, 1, 0], n); u /= np.linalg.norm(u); B = np.stack([u, np.cross(n, u), n], 1); p = p - n * .004; sg = (40, 14)[lod]; put = lambda q: face((q[0] @ B.T + p, q[1] @ B.T, q[2]), 0)
        C.add('bright', put(revolve([(r * .30, -.006), (r * .62, -.004), (r * .84, .002), (r * .90, .006), (r, .005), (r * 1.06, -.006)], sg, crease=40)), mirror=True, lod=1); C.add('lensF', put(revolve([(.0005, .004), (r * .20, .002), (r * .34, -.006)], sg, crease=60)), mirror=True, lod=1)
    C.add('det', rb(((xf + xr) / 2, S['yb'] + .06, 0), (xf - xr - .9, .07, 1.30), .02, 1), DK, lod=1); jantes(C, S); retroviseur(C, S, m)
    def bout(y, sg, z=0.):
        lo, hi = .5, 5.
        for _ in range(40): mi = (lo + hi) / 2; v = S['comps'](np.array([[sg * mi, y, z]]))['F'][0] > 0; lo, hi = (mi, hi) if v else (lo, mi)
        return sg * lo
    S['bout'] = bout; S['bouts'] = (bout(S['plF'], 1), bout(S['plR'], -1, .05))
    for y, sg, xx in ((S['plF'], 1, S['bouts'][0]), (S['plR'], -1, S['bouts'][1]))[:1 if cp else 2]: C.add('det', rb((xx - sg * .004, y, 0), (.030, .130, .545), .006, 2), K, lod=2)
    if not cp:
        C.add('det', rb((S['bouts'][1] - .018, S['plR'] + .088, 0), (.050, .034, S.get('lpl', .60)), .012, 2), K, lod=2)
        # portes arrière : charnières, poignée, troisième feu ; marchepied
        for y in S.get('charn', (.78, 1.30, H - .48)): x = bout(y, -1, hw - .11); C.add('det', rb((x - .010, y, zc_(S, y) + .012), (.060, .085, .050), .010, 2), S.get('colch', (.50, .51, .52)), mirror=True, lod=1)
        yy, zz = S.get('poar', (1.12, -.16)); x = bout(yy, -1, abs(zz)); C.add('det', rb((x - .020, yy, zz), (.030, .045, .20) if S.get('poh', 1) else (.030, .20, .045), .012, 3), K, lod=2); C.add('bright', rb((x - .010, yy + .11, zz + .03), (.012, .03, .03), .010, 2), lod=0)
        x = bout(H - .085, -1); C.add('lensR', rb((x - .006, H - .085, 0), (.022, .026, .34), .008, 2), lod=2)
        C.add('det', rb((xr + .045, bu + .006, 0), (.10, .014, 1.30), .005, 1), (.03, .03, .032), lod=1)
        for z in np.linspace(-.6, .6, 13): C.add('det', rb((xr + .045, bu + .014, z), (.085, .006, .012), .002, 1), K2, lod=0)
        C.add('det', rb((bout(.47, -1, .74) - .003, .47, .74), (.010, .045, .15), .004, 1), (.30, .010, .008), mirror=True, lod=2)
    for x in S.get('gabarit', ()): z = float(S['Zs'](np.array([x]), np.array([S.get('ygab', .70)]))[0]); C.add('det', rb((x, S.get('ygab', .70), z + .003), (.075, .030, .012), .005, 2), (.72, .24, .02), mirror=True, lod=1)
    for x, y, L0, v in S['poignees']: poignee(C, S, x, y, L0, S.get('colpoi', K), v)
    # essuie-glaces, antenne, caméra
    for z0, z1 in ((-.66, .08), (.02, .70)):
        z = np.linspace(z0, z1, 7); yy = S['cowl_y'] + .030 + .035 * np.linspace(0, 1, 7); C.add('det', tube(np.stack([xw - (yy - S['cowl_y']) * S['cot'] - S['bw'] * (np.abs(z) / .8) ** 2.3 + .018, yy, z], 1), .008, 5), K, lod=2)
    if S.get('ant', 1): x = xh - .10; y = float(S['roofy'](x)); C.add('det', tube([(x, y - .02, 0), (x - .10, y + .12, 0), (x - .22, y + .30, 0)], .0045, 5), K, lod=0); C.add('det', rb((x, y + .004, 0), (.07, .030, .045), .012, 2), K, lod=1)
    if S.get('extra'): S['extra'](C, S, m)
    return S, C
W_ = lambda S: S['W'] / 2
def zc_(S, y): lo = S['portes'][2] - S.get('incl', .03) * np.clip((y - .7) / 1.6, 0, 1); return lo

# ---------- gabarits
def grand(L, W, H, wb, fo, gen=0, **k):
    """grand fourgon tôlé à toit surélevé, avant court presque monocorps"""
    k = {**{q: v for q, v in k.items() if q not in ('recul', 'nez', 'cowl_y', 'cot', 'tete', 'cf', 'k_nez', 'pfa')}, **dict(recul=-.30, nez=1.16, cowl_y=1.405, cot=.97, tete=2.07, cf=.25, pf=2.8, k_nez=.085, k_av=.15, pav=.075), **k.get('vr', {})}
    xf = L / 2; a0 = xf - fo; a1 = a0 - wb; xr = -L / 2; recul = k.get('recul', .10); cb = k.get('ceinture', 1.33); xw = a0 - recul; cy = k.get('cowl_y', 1.34); cot = k.get('cot', .86); th = k.get('tete', 2.05); xh = xw - (th - cy) * cot; xb = k.get('xb', a0 - 1.36); xs = xb - 1.30; yv = k.get('yv', 1.98); xp = a0 - .50
    hh = H - .30; em = []
    xq = xr + .17; nb = max(1, round((xs - xq) / 1.5)); P = [(xb - .10, xs + .09)] + [(xs - .07 - (xs - xq - .07) * i / nb - .03, xs - .07 - (xs - xq - .07) * (i + 1) / nb + .03) for i in range(nb)]
    for x1, x0 in P: em += [(rect(x0, 1.44, x1, hh), .07, .015, .014)]
    em += [(rect(xs + .09, .80, xb - .10, 1.20), .06, .010, .014)]
    if a1 + wr_(k) + .30 < xs - .25: em += [(rect(a1 + wr_(k) + .26, .80, xs - .10, 1.20), .06, .010, .014)]
    D = dict(L=L, W=W, H=H, wb=wb, fo=fo, wr=.345, recul=recul, cot=cot, cowl_y=cy, tete=th, ceinture=cb, nez=1.06, ybu=.60, emb=em, plis=((lambda x: 1.33 + 0 * x, .006, .022, xr + .12, xb - .03),), siege=.36, cloison=xb - .10, portes=(.68, H - .17, W / 2 - .115), plR=.80, plF=.52,
        vitre=[(xw - .03, cb + .01), (xh - .02, yv - .05), (xh - .10, yv), (xb + .10, yv), (xb + .08, cb - .03), (xp + .12, cb - .05)], montants=(((xp + .13, cb - .2), (xp + .165, yv + .1), .030),),
        joints=[curve([(xp - .02, .50), (xp + .03, .72), (xp + .06, .95), (xp + .08, 1.18), (xp + .10, 1.28)], 16), [(xp + .10, 1.28), (xp + .13, cb - .06)], [(xb, .44), (xb, yv + .07)], [(xb, yv + .07), (xp + .20, yv + .07)], [(xp + .20, yv + .07), (xp + .155, yv - .01)], [(xp - .02, .50), (xp - .08, .44), (xb, .44)],
                [(xb - .025, .46), (xb - .025, H - .22)], [(xb - .025, H - .22), (xs, H - .22)], [(xs, H - .22), (xs, .46)], [(xs, .46), (xb - .025, .46)]],
        rail=(xr + .20, xs + .02, 1.33), poignees=((xb + .12, 1.12, .17, False), (xb - .13, 1.12, .17, False)), gabarit=(xs + .30, xr + .42),
        emb_ar=((rect(.10, 1.36, W / 2 - .26, H - .36), .06, .014, .014), (rect(.10, .94, W / 2 - .26, 1.24), .05, .010, .014)),
        bas=((rect(xb - .9 * 4, .42, a0 - .30, .66), .0, 2),))
    D['bas'] = (([(a1 + .42, .25), (a0 - .42, .25), (a0 - .42, .64), (a1 + .42, .64)], .0, 2),); D['ref'] = dict(xb=xb, xs=xs, xr=xr, a0=a0, a1=a1, H=H, W=W, xp=xp); D.update({q: v for q, v in k.items()}); return D
wr_ = lambda k: k.get('wr', .345)
def moyen(L, W, H, wb, fo, **k):
    """fourgon compact, avant court presque monocorps"""
    k = {**{q: v for q, v in k.items() if q not in ('recul', 'nez', 'cowl_y', 'cot', 'tete', 'cf', 'k_nez', 'pfa')}, **dict(recul=-.35, nez=1.035, cowl_y=1.245, cot=1.38, tete=1.795, cf=.24, pf=2.8, k_nez=.080, k_av=.14, pav=.075), **k.get('vr', {})}
    xf = L / 2; a0 = xf - fo; a1 = a0 - wb; xr = -L / 2; recul = k.get('recul', .14); cb = k.get('ceinture', 1.13); xw = a0 - recul; cy = k.get('cowl_y', 1.12); cot = k.get('cot', 1.22); th = k.get('tete', 1.78); xh = xw - (th - cy) * cot; xb = k.get('xb', a0 - 1.36); xs = xb - k.get('lcoul', 1.06); yv = k.get('yv', 1.70); xp = a0 - .47; xq = xr + .16
    em = [(rect(xs + .08, 1.20, xb - .09, H - .27), .07, .012, .014), (rect(xq, 1.20, xs - .07, H - .27), .07, .012, .014), (rect(xs + .08, .66, xb - .09, 1.00), .06, .009, .014)]
    D = dict(L=L, W=W, H=H, wb=wb, fo=fo, wr=.335, rim=.212, recul=recul, cot=cot, cowl_y=cy, tete=th, ceinture=cb, nez=.92, ybu=.56, ytum=1.0, tum=.085, emb=em, yb=.235, lame=.290, dnez=-.06, galbe=((.28, .46), (.62, .82), (1.05, .97), (1.5, 1.)), crt=.055, k_toit=.14, plis=((lambda x: 1.095 + 0 * x, .006, .022, xr + .12, xb - .03),), siege=.17, cloison=xb - .10, portes=(.62, H - .15, W / 2 - .125), plR=.74, plF=.45, charn=(.72, 1.12, H - .36), poar=(1.02, -.15), kretro=.80, hretro=.13,
        vitre=[(xw - .06, cb + .02), (xh - .02, yv - .04), (xh - .10, yv), (xb + .09, yv), (xb + .075, cb - .02), (xp + .10, cb - .04)], montants=(((xp + .12, cb - .2), (xp + .165, yv + .1), .027),),
        joints=[curve([(xp - .02, .42), (xp + .03, .62), (xp + .07, .85), (xp + .09, 1.02), (xp + .10, 1.08)], 16), [(xp + .10, 1.08), (xp + .11, cb - .05)], [(xb, .36), (xb, yv + .06)], [(xb, yv + .06), (xp + .20, yv + .06)], [(xp + .20, yv + .06), (xp + .155, yv - .01)], [(xp - .02, .42), (xp - .08, .36), (xb, .36)],
                [(xb - .022, .38), (xb - .022, yv + .05)], [(xb - .022, yv + .05), (xs, yv + .05)], [(xs, yv + .05), (xs, .70), (xs + .12, .38)], [(xs + .12, .38), (xb - .022, .38)]],
        rail=(xr + .18, xs + .02, 1.095), poignees=((xb + .12, .97, .16, False), (xb - .13, .97, .16, False)), gabarit=(xr + .36,), ygab=.62,
        emb_ar=((rect(.09, 1.16, W / 2 - .28, H - .30), .06, .012, .014),))
    D['bas'] = (([(a1 + .40, .22), (a0 - .40, .22), (a0 - .40, .42), (a1 + .40, .42)], 0., 2),); D['ref'] = dict(xb=xb, xs=xs, xr=xr, a0=a0, a1=a1, H=H, W=W, xp=xp); D.update(k); return D

# ---------- motifs d'habillage (généraux : feuillages, câble, aplats)
def feuille(x, y, l, a, w=.34):
    t = np.linspace(0, 1, 9); h = l * w * np.sin(np.pi * t ** .85) * .5; P = np.r_[np.c_[t * l, h], np.c_[t[::-1] * l, -h[::-1]][1:-1]]; co, si = np.cos(a), np.sin(a); return [(x + u * co - v * si, y + u * si + v * co) for u, v in P]
def rameau(x, y, l, a, n=4, k=.42):
    """branche à feuilles alternées"""
    P = []; co, si = np.cos(a), np.sin(a)
    for i in range(n):
        u = l * (.18 + .68 * i / max(1, n - 1)); s = k * l * (1 - .35 * i / n)
        for sg in (1, -1): P.append(feuille(x + u * co, y + u * si, s, a + sg * .95))
    P.append(feuille(x + l * .86 * co, y + l * .86 * si, k * l, a)); return P
def feuillage(t, how, R, rgb, only, mask):
    for P in R: t(how, lambda Q: sd_poly(Q, P), rgb, only, mask)
def portes_ar(t, S, rgb, marge=.0):
    a, b, z = S['portes']; t('zy', lambda Q: np.minimum(np.minimum(Q[:, 1] - a - marge, b - marge - Q[:, 1]), z - marge - S.get('incl', .03) * np.clip((Q[:, 1] - a) / (b - a), 0, 1) - Q[:, 0]), rgb, (0,), S['m_re'])
def prise(x, y, k=1., s=1):
    """fiche électrique et son câble : [(polyligne, demi-largeur)]"""
    return [([(x - .026 * k, y), (x + .026 * k, y)], .034 * k), ([(x - .045 * k, y + .018 * k), (x + .045 * k, y + .018 * k)], .016 * k), ([(x - .026 * k, y + .03 * k), (x - .026 * k, y + .085 * k)], .0095 * k), ([(x + .026 * k, y + .03 * k), (x + .026 * k, y + .085 * k)], .0095 * k)]
CIELV = (.008, .30, .68)
# décalcomanies lisibles des deux côtés : repère local de 100 unités, u vers la droite du lecteur, v vers le haut
def pose_motif(C, S, face, cx, cy, d, couches, box=(50, 50), surf=None, lod=2):
    """couches [(contour ou fonction(Q), rgb)] empilées ; face 'cote' (les deux flancs) ou 'ar' (cx en z) ; surf : position de la paroi"""
    if S['lod'] > lod: return
    k = d / 100; pas = (1.0, 2.2, 4.0)[S['lod']]; u = np.arange(-box[0] - pas, box[0] + 2 * pas, pas); v = np.arange(-box[1] - pas, box[1] + 2 * pas, pas); U, W = np.meshgrid(u, v, indexing='ij'); Q0 = np.stack([U.ravel(), W.ravel()], 1)
    m = Mesh(np.c_[Q0, 0 * Q0[:, 0]], grid_faces(len(u), len(v))); m.N = np.tile([0, 0, 1.], (len(Q0), 1)); up = (.0022, .005, .012)[S['lod']]
    for i, (G, cc) in enumerate(couches): Q = m.P[:, :2]; m.split(G(Q) if callable(G) else sd_poly(Q, G), 1 + i, None if i < 0 else list(range(0, 1 + i)))
    for s in ((1, -1) if face == 'cote' else (1,)):
        a, b = m.P[:, 0] * k, cy + m.P[:, 1] * k
        if face == 'cote':
            x = cx + s * a; zf = surf or (lambda x, y: S['Zs'](x, y)); h = .004; z = zf(x, b); nx, ny = -(zf(x + h, b) - zf(x - h, b)) / (2 * h), -(zf(x, b + h) - zf(x, b - h)) / (2 * h); N = np.stack([nx, ny, np.ones(len(x))], 1); N /= np.linalg.norm(N, axis=1)[:, None]; P = (np.stack([x, b, z], 1) + N * up) * [1, 1, s]; N = N * [1, 1, s]
        else:
            z = cx + a
            if surf: x = np.full(len(z), surf); N = np.tile([-1., 0, 0], (len(z), 1))
            else:
                def xf_(z, y):
                    lo = np.full(len(z), S['xr'] - .05); hi = np.full(len(z), S['xr'] + .40)
                    for _ in range(26): mi = (lo + hi) / 2; f = S['comps'](np.stack([mi, y, z], 1))['F'] > 0; hi = np.where(f, mi, hi); lo = np.where(f, lo, mi)
                    return hi
                h = .004; x = xf_(z, b); N = np.stack([-np.ones(len(z)), (xf_(z, b + h) - xf_(z, b - h)) / (2 * h), (xf_(z + h, b) - xf_(z - h, b)) / (2 * h)], 1); N /= np.linalg.norm(N, axis=1)[:, None]
            P = np.stack([x, b, z], 1) + N * up
        for i, (G, cc) in enumerate(couches):
            F = m.F[m.R == 1 + i]
            if not len(F): continue
            F = simplify(P, N, F, (1500, 260, 60)[S['lod']], wn=.05, err=.004); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]).sum(0) @ N.mean(0); C.add('paint', (P, N, F if g > 0 else F[:, ::-1]), cc, w=99., lod=lod)
def nom_(C, S, face, cx, cy, h, rgb):
    f, l = lettres('Quickpost', 100); pose_motif(C, S, face, cx, cy, h, [(f, rgb)], box=(l + 6, 86))
def carre(r=15, d=50): return lambda Q: sd_poly(Q, rect(-d, -d, d, d), r)
def lettres(txt, h, cx=0., cy=0., st='quick'):
    """texte centré, h = hauteur de capitale ; renvoie (fonction, demi-largeur)"""
    import livrees as V; from scipy.ndimage import map_coordinates
    V.POLICES.setdefault('quick', POLICE); d, w, H, pad = V.champ(txt, st); return (lambda Q: map_coordinates(d, [(.5 - (Q[:, 1] - cy) / h) * H + pad, ((Q[:, 0] - cx) / h + w / 2) * H + pad], order=1, cval=-1) * h), w * h / 2
POLICE = ('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
K1, K2_, K3, K4 = (.56, .34, .155), (.36, .20, .085), (.21, .11, .045), (.085, .045, .020)   # carton : clair, moyen, ombre, intérieur
BLANCS = ((.90, .905, .91), (.60, .615, .635), (.40, .415, .44), None, (.76, .77, .785))   # carton blanc ombré
def carton_ouvert(ruban, fonce):
    """carton ouvert vu de trois quarts, rabats écartés"""
    K1, K2_, K3, _, K5 = BLANCS; K4 = fonce
    return [([(-33, 8), (-4, -1), (-4, -37), (-33, -26)], K2_), ([(-4, -1), (32, 10), (32, -24), (-4, -37)], K1), ([(-33, 8), (-1, 19), (32, 10), (-4, -1)], K4), ([(-33, 8), (-1, 19), (-9, 33), (-42, 22)], K3), ([(-1, 19), (32, 10), (42, 24), (8, 34)], K2_),
            ([(-33, 8), (-4, -1), (-11, -13), (-43, -3)], K1), ([(-4, -1), (32, 10), (41, -1), (4, -13)], K5), ([(11, -22), (25, -17.5), (25, -25.5), (11, -30.5)], ruban), ([(-23, -11), (-17, -13), (-17, -31.8), (-23, -29.5)], ruban)]
def cube():
    """cube blanc uni, trois faces ombrées, vu de trois quarts en légère plongée"""
    P = lambda *q: [((x + 1) * 1.16, (y + 7) * 1.16) for x, y in q]
    return [(P((-36, 14), (-8, 2), (-8, -38), (-36, -22)), (.42, .435, .46)), (P((-8, 2), (34, 12), (34, -23), (-8, -38)), (.70, .71, .73)), (P((-36, 14), (6, 24), (34, 12), (-8, 2)), (.95, .955, .96))]
def enseigne(C, S, face, x, y, d, rond, rgb):
    """pastille puis « location », lisible des deux côtés"""
    f, l = lettres('location', 42); t_ = l + 56; o = t_ - 48; pose_motif(C, S, face, x, y, d, [((lambda Q, G=G: G(Q + [o, 0])), cc) for G, cc in rond] + [((lambda Q: f(Q - [t_ - l, 0])), rgb)], box=(t_ + 2, 50))
def pastille_c(fond, lettre): f, l = lettres('C', 56); return [(lambda Q: 46 - np.hypot(Q[:, 0], Q[:, 1]), fond), (lambda Q: np.where(np.hypot(Q[:, 0], Q[:, 1]) < 46, f(Q), -1.), lettre)]
def carton_express(ruban, trait=None):
    """carton fermé qui file : trois quarts, ruban adhésif, traits de vitesse"""
    K1, K2_, K3, _, K5 = BLANCS; trait = trait or K1
    a = np.radians(-9); ro = lambda P: [(7 + x * np.cos(a) - y * np.sin(a), y * np.cos(a) + x * np.sin(a)) for x, y in P]
    L = [(ro([(-27, 11), (-5, 3), (-5, -33), (-27, -23)]), K2_), (ro([(-5, 3), (35, 12), (35, -21), (-5, -33)]), K5), (ro([(-27, 11), (12, 20), (35, 12), (-5, 3)]), (.97, .975, .98)), (ro([(-18, 7.8), (21, 17), (26, 15), (-13, 5.8)]), ruban), (ro([(-18, 7.8), (-13, 5.9), (-13, -2), (-18, 0)]), ruban), (ro([(10, -15), (26, -11), (26, -19.5), (10, -24)]), ruban)]
    return L + [(lambda Q: np.max([brise(Q, [(x0, y), (x1, y)], 1.9) for x0, x1, y in ((-41, -27, 16), (-45, -26, 3), (-41, -25, -10), (-36, -25, -23))], 0), trait)]
def parachute(tissu, bande, colis):
    """parachute et petit colis"""
    dome = lambda Q: np.minimum(40 - np.hypot(Q[:, 0], (Q[:, 1] - 8) * 1.12), Q[:, 1] - 8 - 4.5 * np.abs(np.sin(Q[:, 0] / 40 * 2 * np.pi)) * 1.)
    fus = lambda Q: np.minimum(dome(Q), np.max([np.minimum(1.5, 1.5 - np.abs(Q[:, 0] / np.maximum(.25, np.sqrt(np.clip(1 - ((Q[:, 1] - 8) / 36) ** 2, .02, 1))) - c_)) for c_ in (-24, -8, 8, 24)], 0))
    fil = lambda Q: np.max([brise(Q, [(x, 10), (x * .16, -24)], .95) for x in (-38, -20, 0, 20, 38)], 0)
    return [(fil, tissu), (dome, tissu), (fus, bande), (rect(-11, -45, 11, -24), colis), (rect(-1.6, -45, 1.6, -24), bande)]
def repere(rouge, blanc, trou=True):
    """repère de carte ; trou : pastille blanche au centre"""
    g = lambda Q, e=0.: smax(33 + e - np.hypot(Q[:, 0], Q[:, 1] - 14), np.minimum(np.minimum(Q[:, 1] + 48 + e * 1.6, 14 - Q[:, 1]), 30 + e - np.abs(Q[:, 0]) - (6 - Q[:, 1]) * .56), 4.)
    return [(lambda Q: g(Q, 4.5), blanc), (g, rouge)] + ([(lambda Q: 12.5 - np.hypot(Q[:, 0], Q[:, 1] - 14), blanc)] if trou else [])
def cle(rouge, blanc):
    """pastille ronde et clé de contact"""
    a = np.radians(38); loc = lambda Q: np.stack([Q[:, 0] * np.cos(a) + Q[:, 1] * np.sin(a), -Q[:, 0] * np.sin(a) + Q[:, 1] * np.cos(a)], 1)
    f = lambda Q: (lambda q: np.maximum(np.minimum(15 - np.hypot(q[:, 0] - 17, q[:, 1]), np.hypot(q[:, 0] - 21, q[:, 1]) - 5), np.max([brise(q, [(5, 0), (-31, 0)], 3.8), brise(q, [(-29, 0), (-29, -9)], 3.), brise(q, [(-20, 0), (-20, -7.5)], 3.)], 0)))(loc(Q))
    return [(lambda Q: 48 - np.hypot(Q[:, 0], Q[:, 1]), rouge), (f, blanc)]
def globe(or_, fond):
    """globe doré à méridiens, ceint d'une trajectoire"""
    r = lambda Q: np.hypot(Q[:, 0], Q[:, 1]); el = lambda Q, a: np.abs(np.hypot(Q[:, 0] * 34 / a, Q[:, 1]) - 34) * a / 34; b = np.radians(24)
    lig = lambda Q: np.minimum(33 - r(Q), np.max([1.3 - np.abs(Q[:, 0]), 1.3 - np.abs(Q[:, 1]), 1.2 - el(Q, 18), 1.2 - np.abs(Q[:, 1] - 17), 1.2 - np.abs(Q[:, 1] + 17)], 0))
    q = lambda Q: np.stack([Q[:, 0] * np.cos(b) + Q[:, 1] * np.sin(b), -Q[:, 0] * np.sin(b) + Q[:, 1] * np.cos(b)], 1); orb = lambda Q, e: (lambda p: np.minimum(e - np.abs(np.hypot(p[:, 0], p[:, 1] * 3.3) - 47) * np.where(np.abs(p[:, 0]) > 38, .8, .36), np.where(r(Q) < 34, -p[:, 1], 9.)))(q(Q))
    return [(lambda Q: 34 - r(Q), or_), (lig, fond), (lambda Q: orb(Q, 4.2), fond), (lambda Q: orb(Q, 2.2), or_)]
def elan(t, x, L0, e, rgb, mask):
    """traits de vitesse derrière la pastille : (hauteur, longueur)"""
    for y, l in L0: t('sideA', lambda Q: np.minimum(brise(Q, [(x - e, y), (x - l, y)], e), 1.), rgb, (0,), mask)
VERT, ROUGE, BLEU, CIEL, MARINE, VIOLET, BRUN, OR, GRISF = (.012, .235, .045), (.60, .010, .018), (.010, .205, .56), (.010, .300, .62), (.012, .035, .20), (.115, .055, .40), (.040, .021, .011), (.62, .36, .075), (.055, .060, .068); BL = (.80, .81, .815)

def visage(genre, n, b, g=3):
    """faces actuelles : optiques fines, masque noir, signature lumineuse propre à chaque modèle ; n : haut du nez, b : haut du bouclier"""
    bas = lambda x, y0, y1, k, r=.02, z=14: ([(-1, y0), (x, y0), (x + .07, (y0 + y1) / 2), (x - .05, y1), (-1, y1)], r, tuple(np.linspace(y0, y1, k + 2)[1:-1]), .0068, z); y0 = b - .30; A = dict(rp=.018, rb=.029)
    if genre == 'bandeau': A.update(phare=[(.60, n - .215), (.58, n - .105), (.95, n - .075), (1.17, n - .060), (1.22, n - .11), (1.14, n - .205)], noir=[([(-1, n - .200), (.64, n - .200), (.64, n - .108), (-1, n - .112)], .008)], drl2=[([(0, n - .124), (.60, n - .120), (.95, n - .094), (1.165, n - .080)], .008), ([(1.165, n - .080), (1.145, n - .175)], .008)], bulbes=((.75, n - .165), (.92, n - .153)), grilles=[bas(.68, y0, b - .07, g)], ouies=[([(.95, y0 + .02), (1.05, y0 + .03), (1.10, b - .03), (1.02, b - .03)], .015)])
    if genre == 'pixels': A.update(phare=[(.54, n - .265), (.54, n - .095), (1.14, n - .070), (1.20, n - .105), (1.15, n - .25)], noir=[([(-1, n - .265), (.58, n - .265), (.58, n - .095), (-1, n - .100)], .010)], drl2=[([(a, n - .122 + .03 * (a - .6)), (a + .125, n - .118 + .03 * (a - .6))], .010) for a in (.585, .745, .905)] + [([(a, n - .237), (a + .125, n - .235)], .010) for a in (.585, .745, .905)], bulbes=((.74, n - .178), (.95, n - .172)), grilles=[bas(.74, y0 + .02, b - .09, g - 1)], ouies=[], traits=[([(-.1, n - .182), (.48, n - .182)], .007, 15)])
    if genre == 'vertical': A.update(phare=[(.88, n - .375), (.84, n - .11), (1.14, n - .075), (1.21, n - .12), (1.13, n - .365)], drl2=[([(.915, n - .345), (.878, n - .135), (1.16, n - .102)], .009)], bulbes=((1.02, n - .185), (1.02, n - .285)), rb=.036, grilles=[([(-1, n - .36), (.70, n - .36), (.77, n - .25), (.73, n - .125), (-1, n - .118)], .03, tuple(np.linspace(n - .36, n - .12, g + 3)[1:-1]), .0085, 14), bas(.60, y0, y0 + .10, 1)], ouies=[([(.90, y0 + .02), (1.05, y0 + .03), (1.06, y0 + .12), (.92, y0 + .11)], .03)])
    if genre == 'equerre': A.update(phare=[(.62, n - .190), (.60, n - .10), (1.14, n - .070), (1.21, n - .11), (1.12, n - .36), (1.00, n - .37), (.95, n - .205)], drl2=[([(.64, n - .122), (1.14, n - .096), (1.065, n - .335)], .009)], bulbes=((.78, n - .158), (.95, n - .150)), grilles=[([(-1, n - .195), (.52, n - .195), (.52, n - .115), (-1, n - .118)], .012, (n - .156,), .0085, 15), bas(.72, y0, b - .07, g)], ouies=[])
    return A
FEU_H = dict(feu=[(-.085, 1.00), (.075, 1.00), (.075, 1.66), (-.045, 1.66), (-.085, 1.58)], rf=.018, rouges=[rect(-.2, 1.36, .2, 1.70), rect(-.2, .98, .2, 1.13)], clairs=[rect(-.2, 1.145, .2, 1.215)], ambre=[rect(-.2, 1.23, .2, 1.345)])
def urbain():
    """1 — grand fourgon électrique blanc, portes vertes à feuillages"""
    def deco(t, S, m, lod):
        portes_ar(t, S, VERT); q = (next(z for z, v in S['couleurs'].items() if v[1] == VERT),); r = S['ref']; sc = S['portes'][2]
        pass; pass; 0 and elan(t, r['xs'] - .10, ((2.10, .95), (1.86, 1.30), (1.62, .70)), .026, BLEU, S['m_sd'])
        if lod < 3:
            f = S['m_re']; feuillage(t, 'zy', rameau(sc - .02, 2.02, .40, 2.75, 4) + rameau(sc - .02, 1.30, .34, 2.5, 3) + rameau(sc + .01, .80, .36, 2.3, 3), BL, q, f)
            feuillage(t, 'sideA', rameau(r['xr'] + .12, 2.02, .44, .35, 4) + rameau(r['xr'] + .12, 1.50, .36, .1, 3), VERT, (0,), S['m_sd'])
            y = .735; xp = r['a0'] - .78; P = curve([(r['a1'] + .60, y), (r['a1'] + 1.2, y), (xp - .30, y), (xp - .10, y + .02), (xp - .09, y + .13), (xp, y + .15), (xp + .01, y + .25)], 60); t('sideA', lambda Q: np.max([brise(Q, P, .010)] + [brise(Q, q, e) for q, e in prise(xp + .01, y + .29)], 0), VERT, (0,), S['m_sd'])
    def motifs(C, S, m):
        r = S['ref']; xb, xs = r['xb'], r['xs']; xm = (xb + xs) / 2 - .01
        M_ = [(carre(), BLEU)] + cube(); pose_motif(C, S, 'cote', xm, 1.86, .92, M_); pose_motif(C, S, 'ar', -.42, 1.66, .50, cube()); nom_(C, S, 'cote', (xs + S['xr']) / 2 + .16, 1.80, .235, GRISF); nom_(C, S, 'ar', .30, 1.66, .095, BL)
    av = visage('bandeau', 1.16, .665)
    return grand(5.93, 2.02, 2.64, 3.665, 1.010, av=av,  ar=FEU_H, bouclier=[(-1, .1), (1.7, .1), (1.7, .665), (1.0, .69), (.62, .735), (-1, .735)], deco=deco, extra=motifs, trous=14, dt=.0165, tole=(.36, .37, .38))
def coursier():
    """2 — grand fourgon blanc de l'ancienne génération, portes rouges, pastille colis rouge"""
    def deco(t, S, m, lod):
        portes_ar(t, S, ROUGE); r = S['ref']; xb, xs = r['xb'], r['xs']; q = (next(z for z, v in S['couleurs'].items() if v[1] == ROUGE),)
        pass; pass; pass
        elan(t, xs - .10, ((2.12, 1.15), (1.86, 1.55), (1.60, .85)), .040, GRISF, S['m_sd'])
    def motifs(C, S, m):
        r = S['ref']; xb, xs = r['xb'], r['xs']; xm = (xb + xs) / 2 - .01
        M_ = [(carre(), ROUGE)] + cube(); pose_motif(C, S, 'cote', xm, 1.845, .98, M_); pose_motif(C, S, 'cote', xb + .40, 1.06, .22, M_); pose_motif(C, S, 'ar', -.45, 1.76, .68, cube())
    av = visage('vertical', 1.16, .665)
    F = dict(feu=[(-.080, .86), (.070, .86), (.070, 1.44), (-.080, 1.44)], rf=.014, rouges=[rect(-.2, 1.24, .2, 1.50), rect(-.2, .99, .2, 1.10)], clairs=[rect(-.2, 1.11, .2, 1.235)], ambre=[rect(-.2, .84, .2, .98)]); xf = 5.91 / 2; a0 = xf - 1.0; a1 = a0 - 3.665
    D = grand(5.91, 1.99, 2.56, 3.665, 1.000, av=av,  ar=F, nez=1.10, cowl_y=1.37, cot=.80, tete=2.03, bouclier=[(-1, .1), (1.7, .1), (1.7, .62), (1.05, .66), (.60, .70), (-1, .70)], deco=deco, extra=motifs, tole=(.030, .031, .034), cabo=(.05, .05, .052), trous=16, dt=.0135, rim=.212, colretro=K, crt=.075)
    D['bas'] = ((rect(a1 + .43, .64, a0 - .43, .80), .0, 2), (rect(-xf + .05, .64, a1 - .43, .80), .0, 2)); D['gabarit'] = (D['ref']['xs'] + .1, -xf + .22); D['ygab'] = .72; return D
def express():
    """3 — grand fourgon blanc à portes bleues"""
    def deco(t, S, m, lod):
        portes_ar(t, S, BLEU); r = S['ref']; xb, xs = r['xb'], r['xs']; q = (next(z for z, v in S['couleurs'].items() if v[1] == BLEU),)
        pass; pass; pass; 0 and elan(t, xs - .10, ((2.12, 1.15), (1.86, 1.55), (1.60, .85)), .036, GRISF, S['m_sd'])
        if lod < 3:
            P = curve([(.10, .86), (.22, .84), (.32, .92), (.42, .86), (.52, .84), (.60, .90), (.60, 1.00)], 50); t('zy', lambda Q: np.max([brise(Q, P, .010)] + [brise(Q, q, e) for q, e in prise(.60, 1.04)], 0), BL, q, S['m_re'])
    def motifs(C, S, m):
        r = S['ref']; xb, xs = r['xb'], r['xs']; xm = (xb + xs) / 2 - .01
        M_ = [(carre(), BLEU)] + cube(); pose_motif(C, S, 'cote', xm, 1.845, .98, M_); pose_motif(C, S, 'cote', xb + .40, 1.02, .22, M_); pose_motif(C, S, 'ar', -.47, 1.76, .66, cube()); nom_(C, S, 'cote', (xs + S['xr']) / 2 + .01, 1.84, .245, GRISF); nom_(C, S, 'ar', .44, 1.76, .105, BL)
    av = visage('pixels', 1.18, .68)
    F = dict(feu=[(-.095, .96), (.065, .96), (.065, 1.50), (-.095, 1.50)], rf=.010, rouges=[rect(-.2, 1.24, .2, 1.55), rect(-.2, .95, .2, 1.05)], clairs=[rect(-.2, 1.06, .2, 1.13)], ambre=[rect(-.2, 1.14, .2, 1.23)])
    return grand(5.99, 2.04, 2.59, 3.640, 1.020, av=av, vr=dict(nez=1.18, cowl_y=1.41, recul=-.32),  ar=F, nez=1.085, k_av=.16, k_ar=.045, k_toit=.13, cowl_y=1.33, cot=.88, bouclier=[(-1, .1), (1.7, .1), (1.7, .70), (1.10, .72), (.66, .64), (-1, .64)], deco=deco, extra=motifs, tole=(.33, .34, .35), trous=10, dt=.021, lev=.018, la=.07)
def azur_h():
    """7 — grand fourgon bleu ciel, face courte, feux arrière bas"""
    def deco(t, S, m, lod):
        r = S['ref']; xb, xs = r['xb'], r['xs']; t('sideA', rect(xs - .62, 1.72, xs + .55, 2.14), BL, (0,), S['m_sd'], .05)
    def motifs(C, S, m):
        r = S['ref']; xb, xs = r['xb'], r['xs']; xm = (xb + xs) / 2 - .01
        pose_motif(C, S, 'cote', xs + .93, 1.90, .56, parachute(BL, CIELV, BL)); pose_motif(C, S, 'ar', -.44, 1.86, .1, [(rect(-260, -105, 260, 105), BL)], box=(260, 105)); pose_motif(C, S, 'ar', .44, 1.86, .46, parachute(BL, CIELV, BL))
    av = visage('equerre', 1.17, .66)
    F = dict(feu=[(-.10, .74), (.060, .74), (.060, 1.18), (.045, 1.36), (-.02, 1.44), (-.10, 1.30)], rf=.018, rouges=[rect(-.2, 1.13, .2, 1.5), rect(-.2, .72, .2, .84)], clairs=[rect(-.2, .955, .2, 1.12)], ambre=[rect(-.2, .85, .2, .945)]); L = 5.413; xf = L / 2; a0 = xf - .948; a1 = a0 - 3.45
    D = grand(L, 2.05, 2.522, 3.45, .948, av=av, vr=dict(nez=1.17, recul=-.36, cot=.92, cowl_y=1.42),  ar=F, nez=1.17, recul=.02, cowl_y=1.40, cot=.80, tete=2.06, ceinture=1.30, base=CIELV, cf=.34, k_nez=.16, tum=.030, k_ar=.05, k_toit=.12, bouclier=[(-1, .1), (1.7, .1), (1.7, .66), (1.08, .68), (.74, .66), (.66, .60), (-1, .62)], deco=deco, extra=motifs, tole=(.40, .41, .42), trous=12, dt=.018, ov=.72, xb=a0 - 1.30,
        pfa=[(.15, -.10), (.27, -.045), (.36, -.004), (.48, 0), (.62, -.006), (.72, -.018), (.95, -.030), (1.08, -.050), (1.20, -.095), (1.34, -.18), (1.6, -.36)], plast=(.032, .033, .036), poh=0, poar=(1.20, -.07))
    D['bas'] = ((rect(a1 + .46, .66, a0 - .50, .80), .012, 2),); D['gabarit'] = (); return D
def navette_xl():
    """9 — très long fourgon blanc, panneau bleu roi et filets"""
    def deco(t, S, m, lod):
        r = S['ref']; xb, xs = r['xb'], r['xs']; roi = (.010, .085, .36); t('sideA', rect(xs - 1.05, 1.56, xs + .62, 2.16), roi, (0,), S['m_sd'], .03); q = (next(z for z, v in S['couleurs'].items() if v[1] == roi),)
        if lod < 3: t('sideA', lambda Q: .010 - np.abs(sd_poly(Q, rect(xs - 1.05, 1.56, xs + .62, 2.16), .03) - .045), BL, q, S['m_sd'])
        for y, cc in ((1.02, ROUGE), (.965, roi)):
            t('sideA', lambda Q: np.minimum(.013 - np.abs(Q[:, 1] - y), r['a0'] - .55 - Q[:, 0]), cc, (0,), S['m_sd'])
        t('zy', rect(.12, 1.90, .62, 2.14), roi, (0,), S['m_re'], .02)
    def motifs(C, S, m):
        r = S['ref']; xb, xs = r['xb'], r['xs']; xm = (xb + xs) / 2 - .01
        pose_motif(C, S, 'cote', xs - .215, 1.86, .50, repere(ROUGE, BL)); f, l = lettres('29 €', 21, 0, 14); pose_motif(C, S, 'cote', r['a1'] + .02, 1.70, .60, repere(ROUGE, BL, False) + [(f, BL)], box=(44, 62)); pose_motif(C, S, 'ar', .42, 1.50, .46, repere(ROUGE, BL, False) + [(f, BL)], box=(44, 62))
        for z in (-.37, .37): pose_motif(C, S, 'ar', z, 2.02, .18, repere(ROUGE, BL))
    av = visage('equerre', 1.15, .66, 4)
    xf = 6.945 / 2; a0 = xf - 1.0; a1 = a0 - 4.325; D = grand(6.945, 1.993, 2.82, 4.325, 1.000, av=av, vr=dict(nez=1.15, cot=1.0),  ar=dict(FEU_H, feu=[(-.080, .90), (.070, .90), (.070, 1.52), (-.080, 1.52)], rf=.014, rouges=[rect(-.2, 1.30, .2, 1.56), rect(-.2, 1.03, .2, 1.14)], clairs=[rect(-.2, 1.15, .2, 1.29)], ambre=[rect(-.2, .88, .2, 1.02)]), nez=1.10, cowl_y=1.36, cot=.80, tete=2.04, bouclier=[(-1, .1), (1.7, .1), (1.7, .62), (1.05, .66), (.62, .70), (-1, .70)], deco=deco, extra=motifs, enjo=7, rim=.215, crt=.075, galbe=((.28, .34), (.62, .66), (1.05, .90), (1.55, 1.)))
    D['bas'] = ((rect(a1 + .43, .64, a0 - .43, .80), .0, 2), (rect(-xf + .05, .64, a1 - .43, .80), .0, 2)); D['ygab'] = .72; D['gabarit'] = (-.2, 1.0, -xf + .22); return D
# ---- compacts
FM = lambda y0, y1, **k: dict(dict(feu=[(-.075, y0), (.085, y0), (.085, y1 - .03), (.05, y1), (-.075, y1)], rf=.016, rouges=[rect(-.2, y1 - .26, .2, y1 + .1), rect(-.2, y0 - .1, .2, y0 + .12)], clairs=[rect(-.2, y0 + .135, .2, y0 + .215)], ambre=[rect(-.2, y0 + .23, .2, y1 - .275)]), **k)
def citadin():
    """5 — fourgon compact blanc à face arrière bleue"""
    def deco(t, S, m, lod):
        portes_ar(t, S, BLEU); r = S['ref']; t('sideA', lambda Q: np.minimum(r['xr'] + .62 + .38 * (Q[:, 1] - .6) - Q[:, 0], 9.), BLEU, (0,), lambda m: np.minimum(m.N[:, 2] - .0, .75 - m.N[:, 1])); q = (next(z for z, v in S['couleurs'].items() if v[1] == BLEU),); t('sideA', lambda Q: .020 - np.abs((r['xr'] + .74 + .38 * (Q[:, 1] - .6) - Q[:, 0]) * .93), CIEL, (0,), S['m_sd']); t('zy', lambda Q: 1. + 0 * Q[:, 0], BLEU, (0,), lambda m: np.minimum(np.minimum(-m.N[:, 0] - .30, m.P[:, 1] - .57), r['a1'] - .2 - m.P[:, 0]))
        pass; pass; pass
    def motifs(C, S, m):
        r = S['ref']; xb, xs = r['xb'], r['xs']; xm = (xb + xs) / 2 - .01
        M_ = [(carre(), BLEU)] + cube(); pose_motif(C, S, 'cote', xm, 1.44, .48, M_); pose_motif(C, S, 'ar', -.45, 1.39, .60, cube()); nom_(C, S, 'ar', .41, 1.39, .098, BL); nom_(C, S, 'cote', xm, .82, .112, GRISF)
    av = visage('pixels', 1.03, .57)
    return moyen(4.805, 1.895, 1.942, 3.000, .980, av=av,  ar=FM(.80, 1.38), cot=1.28, bouclier=[(-1, .1), (1.7, .1), (1.7, .50), (1.0, .56), (.70, .64), (-1, .64)], deco=deco, extra=motifs, tole=(.30, .31, .32), trous=14, dt=.015, nez=.90, rail=None) | {}
def bleuet():
    """6 — fourgon compact bleu ciel, feux arrière hauts"""
    def deco(t, S, m, lod):
        r = S['ref']; xb, xs = r['xb'], r['xs']; t('sideA', rect(xs - .42, 1.34, xs + .46, 1.62), BL, (0,), S['m_sd'], .05)
    def motifs(C, S, m):
        r = S['ref']; xb, xs = r['xb'], r['xs']; xm = (xb + xs) / 2 - .01
        pose_motif(C, S, 'cote', xs + .74, 1.45, .44, parachute(BL, CIELV, BL)); pose_motif(C, S, 'ar', -.45, 1.48, .1, [(rect(-240, -95, 240, 95), BL)], box=(240, 95)); pose_motif(C, S, 'ar', .43, 1.48, .42, parachute(BL, CIELV, BL))
    av = visage('vertical', 1.05, .55)
    F = dict(feu=[(-.055, .88), (.055, .80), (.095, .92), (.085, 1.62), (.03, 1.70), (-.055, 1.62)], rf=.016, rouges=[rect(-.2, 1.34, .2, 1.8), rect(-.2, .7, .2, .98)], clairs=[rect(-.2, 1.16, .2, 1.33)], ambre=[rect(-.2, .995, .2, 1.145)]); L = 4.972; xf = L / 2; a0 = xf - 1.00; a1 = a0 - 2.933
    D = moyen(L, 1.986, 2.000, 2.933, 1.000, av=av, vr=dict(nez=1.05, cowl_y=1.255),  ar=F, base=CIELV, nez=.985, cowl_y=1.17, cot=1.24, tete=1.84, ceinture=1.17, yv=1.75, bouclier=[(-1, .1), (1.7, .1), (1.7, .50), (-1, .50)], deco=deco, extra=motifs, enjo=5, wr=.342, rim=.214, tum=.095, lev=.016, la=.085, charn=(.74, 1.16, 1.66), colretro=K); D['bas'] = ((rect(a1 + .50, .56, a0 - 1.30, .66), .03, 2), ); return D
def longiligne():
    """8 — fourgon compact long blanc, panneaux violets, grand bouclier gris"""
    def deco(t, S, m, lod):
        r = S['ref']; xb, xs = r['xb'], r['xs']; t('sideA', rect(xs - .95, 1.28, xs + .30, 1.66), VIOLET, (0,), S['m_sd'], .05); t('zy', rect(.10, 1.36, .56, 1.60), VIOLET, (0,), S['m_re'], .04); q = (next(z for z, v in S['couleurs'].items() if v[1] == VIOLET),)
        if lod < 3: t('sideA', rect(xs - .92, .86, xs - .58, 1.02), VIOLET, (0,), S['m_sd'], .03)
    def motifs(C, S, m):
        r = S['ref']; xb, xs = r['xb'], r['xs']; xm = (xb + xs) / 2 - .01
        K_ = pastille_c(BL, VIOLET); enseigne(C, S, 'cote', xs - .325, 1.47, .29, K_, BL)
        for z in (-.33, .33): enseigne(C, S, 'ar', z, 1.48, .112, K_, BL)
    av = visage('bandeau', 1.04, .60)
    L = 5.399; xf = L / 2; a0 = xf - .933; a1 = a0 - 3.498; D = moyen(L, 1.956, 1.967, 3.498, .933, av=av, vr=dict(nez=1.04),  ar=FM(.76, 1.36), nez=.945, lcoul=1.10, bouclier=[(-1, .1), (1.7, .1), (1.7, .66), (1.10, .70), (.62, .715), (.52, .695), (-1, .695)], deco=deco, extra=motifs, enjo=6, plast=(.060, .063, .070)); D['bas'] = (([(a1 + .40, .22), (a0 - .40, .22), (a0 - .40, .62), (a0 - .55, .60), (a0 - .90, .50), (a1 + .40, .50)], 0., 2),); return D
def littoral():
    """10 — fourgon compact long blanc à vague bleue"""
    def deco(t, S, m, lod):
        r = S['ref']; xb, xs, x0 = r['xb'], r['xs'], r['xr']; u = lambda x: (x - x0) / (xb + .35 - x0); f = lambda x: 1.42 - .52 * np.sin(np.clip(u(x), 0, 1) * np.pi) ** 1.3 + .30 * np.clip(u(x), 0, 1) ** 3; ep = lambda x: .010 + .052 * np.sin(np.clip(u(x), 0, 1) * np.pi)
        g = lambda Q: np.minimum(ep(Q[:, 0]) - np.abs(Q[:, 1] - f(Q[:, 0])), xb + .30 - Q[:, 0]); t('sideA', g, CIEL, (0,), S['m_sd'])
        if lod < 3: t('sideA', lambda Q: np.minimum(.011 - np.abs(Q[:, 1] - f(Q[:, 0]) + ep(Q[:, 0]) + .030), xb + .18 - Q[:, 0]), (.010, .085, .30), (0,), S['m_sd'])
        t('zy', lambda Q: .052 - np.abs(Q[:, 1] - 1.42), CIEL, (0,), S['m_re'])
    def motifs(C, S, m):
        r = S['ref']; xb, xs = r['xb'], r['xs']; xm = (xb + xs) / 2 - .01
        K_ = cle(ROUGE, BL); N_ = (.010, .085, .30); enseigne(C, S, 'cote', xs - .76, 1.47, .36, K_, N_); enseigne(C, S, 'ar', -.43, 1.22, .165, K_, N_); pose_motif(C, S, 'cote', xb + .40, .78, .17, K_)
    av = visage('equerre', 1.03, .56, 2)
    L = 5.309; xf = L / 2; a0 = xf - .92; a1 = a0 - 3.275; D = moyen(L, 1.920, 1.935, 3.275, .920, av=av, vr=dict(nez=1.03, cot=1.42),  ar=FM(.78, 1.34), nez=.935, cot=1.26, lcoul=1.08, bouclier=[(-1, .1), (1.7, .1), (1.7, .56), (1.06, .58), (.66, .56), (-1, .56)], deco=deco, extra=motifs, tole=(.34, .35, .36), trous=16, dt=.014, kretro=.82); D['bas'] = ((rect(a1 + .42, .40, a0 - .55, .54), .03, 2),); return D

# ---- caisse intégrée et semi-remorque
def plaque(C, S, P, z, zones=(), trous=(), axe='z', pas=.03, base=BL, n=None, budget=900, lod=3):
    """tôle plane découpée au contour P, avec aplats de couleur [(fonction ou contour, rgb)] ; axe z : flancs (les deux), axe x : arrière"""
    P = np.asarray(P, float); u = np.arange(P[:, 0].min() - pas, P[:, 0].max() + 2 * pas, pas); v = np.arange(P[:, 1].min() - pas, P[:, 1].max() + 2 * pas, pas); U, W = np.meshgrid(u, v, indexing='ij'); Q = np.stack([U.ravel(), W.ravel()], 1)
    m = Mesh(np.c_[Q, np.zeros(len(Q))], grid_faces(len(u), len(v))); m.N = np.tile([0, 0, 1.], (len(Q), 1)); f = lambda G, q: G(q) if callable(G) else sd_poly(q, G); m.split(f(P, m.P[:, :2]), 1, [0])
    for a, b, r in trous: m.split(np.where(m.P[:, 1] > b, r - np.hypot(m.P[:, 0] - a, m.P[:, 1] - b), r - np.abs(m.P[:, 0] - a)), 0, [1])
    for i, (G, cc) in enumerate(zones): m.split(f(G, m.P[:, :2]), 2 + i, list(range(1, 2 + i)))
    for i, cc in enumerate([base] + [q[1] for q in zones]):
        F = m.F[m.R == 1 + i]
        if not len(F): continue
        F = simplify(m.P, m.N, F, int(budget * (1, .5, .2, .1)[S['lod']]), wn=0., err=.01); g = np.cross(m.P[F[0, 1]] - m.P[F[0, 0]], m.P[F[0, 2]] - m.P[F[0, 0]])[2]; F = F if g > 0 else F[:, ::-1]
        if axe == 'z':
            for s in (1, -1): C.add('paint', (m.P * [1, 1, 0] + [0, 0, s * z], m.N * s, F if s > 0 else F[:, ::-1]), cc, w=99., lod=lod)
        else: C.add('paint', (np.stack([np.full(len(m.P), z), m.P[:, 1], m.P[:, 0]], 1), np.tile([-1., 0, 0], (len(m.P), 1)), F), cc, w=99., lod=lod)
def caisse_brune(C, S, m):
    r = S['ref']; x1, x0, y0, y1, w = r['xb'] - .05, S['xr'] + .10, .72, 2.98, 2.16; h = w / 2; lod = S['lod']; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; BR, BR2, AC = BRUN, (.026, .0135, .007), (.35, .36, .37); a1 = S['ax'][1]
    C.add('paint', rb((cx, cy, 0), (x1 - x0, y1 - y0, w), .045, 5), BR, w=3.)
    t = lambda P: np.stack([P[:, 0] - .34 * np.clip(P[:, 1] / .5 + .5, 0, 1) ** 1.3 * (P[:, 0] > 0), P[:, 1], P[:, 2] * (1 - .10 * np.clip(P[:, 0] / .5 + .5, 0, 1))], 1); C.add('paint', rb((x1 + .34, 2.52, 0), (.86, .90, w - .06), .11, 6, None, t), BR, w=3.)     # carénage au-dessus de la cabine
    # flancs : jupe, porte coulissante en saillie, longerons, filet doré
    J = [(x0, .44), (x1, .44), (x1, .80), (x0, .80)]; plaque(C, S, J, h + .004, (), ((a1, S['wr'], S['wr'] + .09),), base=BR)
    xd1, xd0 = x1 - .22, x1 - 1.52; C.add('paint', rb(((xd0 + xd1) / 2, 1.80, h + .012), (xd1 - xd0, 2.10, .035), .014, 3), BR, mirror=True, w=2.)
    for y, xa, xb_, e in ((2.84, x0 + .05, x1 - .02, .050), (.84, x0 + .05, x1 - .02, .055), (1.34, x0 + .06, xd0 - .05, .060), (1.06, x0 + .06, xd0 - .05, .060)): C.add('det', rb(((xa + xb_) / 2, y, h + .012), (xb_ - xa, e, .034), .012, 2), BR2, mirror=True, lod=2)
    C.add('paint', rb(((x0 + .9 + x1 - .30) / 2, 1.475, h + .0315), (x1 - x0 - 1.2, .030, .004), .0015, 1), OR, mirror=True, lod=2); C.add('paint', rb(((x0 + .9 + xd0) / 2, 1.475, h + .003), (xd0 - x0 - .9, .030, .008), .0015, 1), OR, mirror=True, lod=2)
    C.add('bright', rb((xd1 - .13, 1.50, h + .040), (.19, .12, .012), .010, 2), mirror=True, lod=1); C.add('det', rb((xd1 - .13, 1.50, h + .050), (.12, .030, .016), .008, 2), K, mirror=True, lod=1)
    for x in np.arange(x0 + .55, xd0 - .2, .62): C.add('det', rb((x, 2.10, h + .003), (.018, 1.40, .010), .004, 1), BR2, mirror=True, lod=1)
    C.add('det', rb(((xd0 + xd1) / 2, .40, h - .06), (1.05, .045, .20), .012, 2), AC, mirror=True, lod=2)
    # arrière : cadre, rideau à lames, feux, mains courantes, marchepied en tôle larmée
    xr = x0 - .006; C.add('det', rb((xr, cy, 0), (.040, y1 - y0 - .02, w - .03), .014, 2), BR2, lod=3)
    n = 15
    for i in range(n if lod < 2 else 0): y = 1.10 + (i + .5) * (1.66 / n); C.add('det', rb((xr - .020, y, 0), (.024, 1.66 / n - .008, 1.62), .010, 2), (.046, .025, .013), lod=1)
    if lod >= 2: C.add('det', rb((xr - .020, 1.93, 0), (.024, 1.66, 1.62), .010, 1), (.046, .025, .013))
    C.add('det', rb((xr - .022, .94, 0), (.016, .26, 1.60), .006, 1), (.42, .43, .44), lod=2)
    if lod == 0:
        for i in range(24):
            for k in range(4): C.add('det', rb((xr - .032, .85 + k * .06, -.75 + i * .065 + (k % 2) * .03), (.004, .010, .032), .0015, 1, rot('x', 45 if (i + k) % 2 else -45)), (.52, .53, .54), lod=0)
    for z in (1, -1):
        C.add('det', rb((xr - .020, 1.42, z * .955), (.030, .46, .125), .015, 3), K, lod=2)
        for y, cc, mt in ((1.55, None, 'lensR'), (1.42, (.72, .24, .02), 'det'), (1.29, (.62, .63, .64), 'det')): C.add(mt, face_r(revolve([(.0005, .016), (.035, .012), (.048, 0), (.050, -.01)], (28, 14, 8, 8)[lod]), (xr - .036, y, z * .955)), cc, lod=3)
        C.add('det', tube(curve([(xr - .02, 1.16, z * 1.03), (xr - .13, 1.10, z * 1.03), (xr - .15, .90, z * 1.03), (xr - .15, .62, z * 1.03), (xr - .15, .50, z * 1.03)], 24), .016, 8), (.55, .56, .57), lod=2)
        for y in (2.86,): C.add('lensR', rb((xr - .026, y, z * .55), (.014, .030, .10), .005, 1), lod=2)
    C.add('det', rb((xr - .10, .47, 0), (.26, .05, w - .05), .016, 2), AC, lod=3); C.add('det', rb((xr - .235, .47, 0), (.012, .085, w - .05), .005, 1), K, lod=2); C.add('det', rb((xr - .04, .62, 0), (.06, .16, 1.9), .02, 2), DK, lod=2)
    C.add('det', rb((xr - .030, .94, 0), (.016, .130, .545), .006, 2), K, lod=2); C.add('det', rb((cx, .58, 0), (x1 - x0 - .1, .24, .95), .03, 1), DK, lod=2)
    for x in (x0 + .25, x1 - .15): C.add('lensF' if x > 0 else 'lensR', rb((x, 2.94, h + .010), (.09, .028, .018), .006, 1), mirror=True, lod=1)
def motifs_bruns(C, S, m):
    caisse_brune(C, S, m); r = S['ref']; x1 = r['xb'] - .05; G_ = globe(OR, BRUN); pose_motif(C, S, 'cote', x1 - .87, 2.14, .74, G_, surf=lambda x, y: np.full(np.shape(x), 1.08 + .0295)); pose_motif(C, S, 'cote', r['xb'] + .42, 1.10, .24, G_); pose_motif(C, S, 'ar', -.42, 2.32, .46, G_, surf=S['xr'] + .10 - .006 - .0325)
def face_r(q, ce): R = rot('y', -90); return outw((q[0] @ R.T + ce, q[1] @ R.T, q[2]), np.array(ce) + [.05, 0, 0])
def messager():
    """4 — camion brun à caisse intégrée, filet doré"""
    D = coursier(); xf = 6.62 / 2; a0 = xf - 1.0; xb = a0 - 1.36; D2 = grand(6.62, 1.95, 2.56, 3.95, 1.000, **{k: D[k] for k in ('av', 'ar', 'bouclier', 'cabo', 'trous', 'dt', 'rim', 'colretro', 'crt')})
    r = D2['ref']; D2.update(ant=0, tole=(.30, .31, .32), base=BRUN, coupe=xb - .18, extra=motifs_bruns, bas=((rect(xb + .05, .25, a0 - .40, .46), 0., 2),), rail=None, emb=(), plis=(), gabarit=(), plR=.94, plateXR=6.62 / 2 - .040, deco=None, H_=2.98); D2['joints'] = D2['joints'][:6]; D2['poignees'] = D2['poignees'][:1]; D2['plast'] = K; D2['bouclier'] = [(-1, .1), (1.7, .1), (1.7, .55), (-1, .55)]; return D2

def semi_basse(lod):
    """11 — tracteur bleu et semi-remorque blanche à double plancher, arrière vert"""
    import gros as G
    S = dict(lod=lod, wr=.50, lw=.31); C = Car(); L = 16.5; X0 = L / 2; xr = -L / 2; G.tracteur(C, S, X0); C.parts = [(q[0], MARINE2 if q[0] == 'paint' else q[1], *q[2:]) for q in C.parts]
    xa = X0 - 2.95; xg = X0 - 6.30; y0, yg, y1 = .48, 1.20, 4.0; w = 2.55; h = w / 2; AL = (.50, .51, .52); ax = [xr + 2.45, xr + 3.80]; R = .50
    P = [(xr + .04, y0), (xg, y0), (xg, yg), (xa, yg), (xa, y1), (xr + .04, y1)]; cl = (.045, .26, .60); nv = (.010, .030, .200)
    sl = lambda x0, l, yb=1.62, yt=3.62, k=.30: [(x0, yb), (x0 + l, yb), (x0 + l + k * (yt - yb), yt), (x0 + k * (yt - yb), yt)]
    Z = [(sl(-5.2, 1.5, .40 + .86, 4.1), cl), (sl(-3.55, 5.2, .40 + .86, 4.1), nv)]
    plaque(C, S, P, h, Z, [(a, R, R + .10) for a in ax], budget=2600, pas=.04)
    C.add('paint', rb(((xa + xr) / 2, y1 - .012, 0), (xa - xr - .06, .03, w - .01), .012, 2), BL); C.add('paint', rb((xa - .01, (yg + y1) / 2, 0), (.03, y1 - yg, w - .01), .012, 2), BL); C.add('det', rb(((xg + xr) / 2, y0 + .02, 0), (xg - xr - .2, .05, w - .5), .01, 1), DK); C.add('det', rb(((xa + xg) / 2, yg + .02, 0), (xa - xg, .05, w - .1), .01, 1), DK); C.add('paint', rb((xg, (y0 + yg) / 2, 0), (.03, yg - y0, w - .01), .01, 1), BL)
    for s in (1, -1):
        for x in np.arange(xr + .9, xa - .4, 1.22): C.add('det', rb((x, 2.72, s * (h + .0012)), (.006, 2.5, .003), .001, 1), (.55, .56, .57), lod=1)
        for a, b, y, e in ((xr + .06, xa - .04, y1 - .05, .09), (xr + .06, xg, 1.27, .028), (xg, xa, yg + .04, .07), (xr + .06, ax[0] - .62, y0 + .03, .06), (ax[1] + .62, xg, y0 + .03, .06)): C.add('det', rb(((a + b) / 2, y, s * (h + .006)), (b - a, e, .022), .008, 1), (.66, .67, .68), lod=2)
        for x in (xg - 1.1, xg - 2.35): C.add('det', rb((x, .88, s * (h + .002)), (.010, .74, .004), .001, 1), (.25, .25, .26), lod=1)
        for x in np.linspace(xr + .7, xa - .8, 7): yy = .70 if x < xg - .2 and min(abs(x - a) for a in ax) > .8 else 1.34; C.add('det', rb((x, yy, s * (h + .010)), (.075, .030, .014), .005, 2), (.72, .24, .02), lod=1)
        for a in ax: t = np.linspace(.02, np.pi - .02, 24); q = np.stack([a + (R + .10) * np.cos(t), R + (R + .10) * np.sin(t)], 1); V = np.array([[x, y, z] for x, y in q for z in (s * h, s * .62)]); C.add('det', outw(smooth(V, grid_faces(24, 2), 60), np.array([a, .9, s])), DK, lod=2); D = np.vstack([[a, R, s * .62], np.c_[q, np.full(24, s * .62)]]); C.add('det', face(smooth(D, np.array([[0, i, i + 1] for i in range(1, 24)]), 60), 2, s), DK, lod=2)
    # arrière
    C.add('det', rb((xr + .035, (y0 + .22 + y1) / 2, 0), (.05, y1 - y0 - .22, w), .012, 2), AL); xe = xr + .004; z_ = h - .14; RR = (.60, .012, .015)
    plaque(C, S, rect(-z_, 1.20, z_, 3.62), xe, [(rect(-z_ + .05, 1.26, z_ - .05, 3.54), VERT), ([(-z_ + .05, 2.72), (z_ - .22, 2.72), (z_ - .07, 3.20), (-z_ + .05, 3.20)], BL)], axe='x', budget=700, base=RR)
    for i in range(8): C.add('det', rb((xr - .004, 3.66 + i * .036, 0), (.018, .030, 2 * z_), .006, 1), (.74, .75, .76), lod=1)
    for s in (1, -1):
        C.add('det', rb((xr - .004, 1.50, s * (z_ - .14)), (.012, .50, .13), .003, 1), (.80, .30, .02), lod=2); C.add('det', rb((xr - .008, 1.50, s * (z_ - .14)), (.010, .44, .07), .002, 1), (.80, .55, .03), lod=2); C.add('lensR', rb((xr - .004, 3.90, s * (h - .05)), (.03, .10, .05), .01, 1), lod=2)
        for j, (z, y, mt, cc) in enumerate(((1.10, 1.02, 'lensR', None), (.95, 1.02, 'lensR', None), (1.10, .86, 'det', (.72, .24, .02)), (.95, .86, 'det', (.62, .63, .64)))): C.add('det', face_r(revolve([(.066, .010), (.074, .006), (.076, -.02)], (28, 16, 8, 8)[lod]), (xr - .010, y, s * z)), K, lod=1); C.add(mt, face_r(revolve([(.0005, .018), (.045, .013), (.066, .002), (.066, -.02)], (28, 16, 8, 8)[lod]), (xr - .010, y, s * z)), cc)
        if lod < 2:
            C.add('det', face_r(revolve([(.0005, 0), (.090, 0), (.092, -.01)], 30), (xr - .012, .95, s * .74)), BL, lod=1); C.add('det', face_r(revolve([(.072, .0025), (.094, .0025), (.095, -.01)], 30), (xr - .012, .95, s * .74)), RR, lod=1); G.plan(C, S, '80' if s > 0 else '60', -1, s * .74, .950, .075, K, xr - .017, lod=1, axe='x', st='large')
            T = np.array([[xr - .012, 1.13, s * .97], [xr - .012, 1.13, s * .81], [xr - .012, 1.27, s * .89]]); C.add('lensR', face(smooth(T, np.array([[0, 1, 2]]), 30), 0, -1), lod=1)
    C.add('det', rb((xr + .020, .94, 0), (.05, .42, w - .04), .014, 2), (.70, .71, .72)); C.add('det', rb((xr - .012, .84, 0), (.03, .14, .56), .006, 2), K, lod=2); C.add('det', rb((xr + .00, .60, 0), (.10, .20, w - .04), .02, 2), (.74, .75, .76)); C.add('det', rb((xr - .05, .52, 0), (.16, .05, w - .06), .012, 1), (.30, .31, .32), lod=2)
    for s in (1, -1): C.add('det', rb((xg + .55, .78, s * .80), (.14, .84, .14), .02, 1), AL, lod=2)
    G.roues(C, S, [X0 - 1.42, X0 - 5.10] + ax, R, 1.25, jumele=(X0 - 5.10,)); return C
MARINE2 = (.010, .060, .30)
MODELES = dict(urbain=urbain, coursier=coursier, express=express, messager=messager, citadin=citadin, bleuet=bleuet, azur_h=azur_h, longiligne=longiligne, navette_xl=navette_xl, littoral=littoral)
def make(n, out, levels='0'):
    res = []
    for lv, sfx, body, ratio in ((0, '_hi', 110000, 1.), (1, '', 9500, .42), (2, '_far', 3600, .16), (3, '_ufar', 1100, .05)):
        if str(lv) not in levels: continue
        if n == 'semi_basse': S, C = None, semi_basse(lv)
        else: S, C = construire(MODELES[n](), lv, lv == 0)
        f = f'{out}/{n}{sfx}.glb'; k = C.export(f, body, ratio, lv); res.append((sfx, k, os.path.getsize(f) // 1024))
    print(n, res, flush=True); return S
RONDS = dict(messager=(-3.272, .955))
# feux ronds de la caisse brune et de la semi (absents de la coque) : stop = lentilles rouges du bas, clignotant = pastille orange
def ronds(J):
    def d(x, L, r, n=20):
        p, f = [], []
        for y, z in L:
            b = len(p); p.append((x, y, z)); p += [(x + .004, y + r * np.cos(a), z + r * np.sin(a)) for a in np.arange(n) / n * 2 * np.pi]; f += [q for i in range(n) for q in (b, b + 1 + (i + 1) % n, b + 1 + i)]
        return dict(p=[int(round(v * 1000)) for q in p for v in q], f=f)
    J['messager'].update(stop=d(RONDS['messager'][0], [(1.55, RONDS['messager'][1])], .046), cr=d(RONDS['messager'][0], [(1.42, RONDS['messager'][1])], .046))
    J['semi_basse'] = dict(stop=d(-8.282, [(1.02, 1.10), (1.02, .95)], .062), cr=d(-8.282, [(.86, 1.10)], .062), cf=dict(p=[], f=[]))
def feux(f, noms):
    import json; J = json.load(open(f)); J.update({n: construire(dict(MODELES[n](), feux_seuls=1), 1, False) for n in noms}); ronds(J); json.dump(J, open(f, 'w'), separators=(',', ':')); print({n: {k: len(v['f']) // 3 for k, v in J[n].items()} for n in noms})
if __name__ == '__main__' and sys.argv[1] == 'feux': feux(sys.argv[2], list(MODELES))
elif __name__ == '__main__':
    for n in (list(MODELES) + ['semi_basse'] if sys.argv[2] == 'all' else sys.argv[2].split(',')): make(n, sys.argv[1], sys.argv[3] if len(sys.argv) > 3 else '0')

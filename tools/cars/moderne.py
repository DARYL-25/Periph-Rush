# Carrosseries modernes (v55) : volume implicite. La caisse basse et le pavillon sont deux blocs définis par leurs vraies faces
# (flanc, capot, bouclier, pare-brise, toit, lunette) raccordées par des rayons choisis ; un pli reste un pli, un rayon reste un rayon.
# Proportions actuelles : capot court et haut, nez droit, pare-brise avancé, ceinture haute, grandes roues à fleur. Dessins originaux, aucun logo.
import numpy as np
from scipy.interpolate import PchipInterpolator as PI
from carkit import *
from body import zone, line, recess, hem, curve

def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * h * k / 6
def smax(a, b, k): return -smin(-a, -b, k)
def sp(x, r): return r * np.logaddexp(0, x / r)                          # rampe adoucie : un pli de rayon r
def pc(pts): p = sorted(pts); f = PI(*zip(*p)); a, b = p[0][0], p[-1][0]; return lambda x: f(np.clip(x, a, b))

BASE = dict(tw=.225, rim=.248, voie=.006, garde=.026, k_nez=.13, k_coin=.22, k_aile=.085, k_ep=.045, k_mont=.055, k_toit=.085, k_lun=.05,
    cot=1.86, bw=.17, cf=.265, pf=2.35, cr=.17, prr=2.7, tum=.36, led=.022, yb=.175, pli=(.775, .070, .008), pente=.62, creux=.026, bas=.024, aile=.026, dome=.014,
    nez=.845, capot=.990, cowl_y=1.045, ceint=(.980, 1.000, 1.050), berline=0)

def volume(D):
    S = dict(BASE); S.update(D); L, W, H = S['L'], S['W'], S['H']; hw = S['hw'] = W / 2 + S.get('dw', 0); xf, xr = L / 2, -L / 2; a0 = xf - S['fo']; a1 = a0 - S['wb']; wr = S['wr']
    S.update(xf=xf, xr=xr, a0=a0, ax=(a0, a1)); xw = S['xw'] = a0 - S['recul']; S['cowl'] = xw - .02; yw = S['cowl_y']; b0, b1, b2 = S['ceint']; ber = S['berline']
    xt = S['xt'] = xw - (H - .05 - yw) * S['cot']
    top = [(xf + .2, S['nez'] - .115), (xf - .03, S['nez'] - .030), (xf - .15, S['nez'] + .034), (xf - .36, S['nez'] + .088), (a0 + .10, S['capot'] - .012), (a0 - .10, S['capot'] + .018), (xw + .10, S['cowl_y'] - .012), (xw - .10, b0), (-.35, b1), (a1 - .05, b2)]
    top += [(xr + .30, b2 + .010), (xr, b2 + .012)] if not ber else [(a1 - .25, S['malle'] - .012), (xr + .17, S['malle'] - .006), (xr + .05, S['malle'] + S.get('becquet', .022)), (xr - .1, S['malle'] + S.get('becquet', .022) - .004)]
    S['top'] = top = pc(top); S['belt'] = pc([(xw + .3, b0 - .01), (xw - .10, b0), (-.35, b1), (a1 - .05, b2), (xr, b2 + .012)])
    S['roofy'] = roof = pc([(xt + .5, H - .20), (xt + .02, H - .052), (xt - .22, H - .014), (xt - .55, H), *S['toitr']])
    _f = pc(S.get('pfa', [(.10, -.060), (.185, -.022), (.225, -.002), (.262, -.004), (.300, -.026), (.42, -.022), (.545, -.002), (.60, 0), (.645, -.010), (.685, -.034), (.76, -.046), (.84, -.085), (.93, -.17), (1.02, -.30)]))
    dn = S['nez'] - .845; da = b2 - 1.05; dy = S['yb'] - .175; haut = abs(dn) > .03                 # carrosseries hautes : les profils de bouclier sont étirés d'autant
    mf = pc([(0, 0), (.175 + dy, .175), (.60 + dn * .75, .60), (.76 + dn, .76), (1.02 + dn, 1.02), (2, 2 - dn)]) if haut else (lambda y: y); mr = pc([(0, 0), (.175 + dy, .175), (.60 + da * .8, .60), (.95 + da, .95), (2, 2 - da)]) if haut else (lambda y: y)
    prof = lambda y: _f(mf(y)); _r = pc(S.get('pra', [(.10, .10), (.22, .055), (.32, .012), (.42, 0), (.555, .004), (.600, .018), (.640, .058), (.76, .064), (.815, .040), (.865, .036), (.93, .066), (1.05, .110), (1.2, .17)]))
    prr = lambda y: _r(mr(y)); lun = pc(S['lun']); y0c, sl, rc = S['pli']; R = wr + S['garde']
    def Zs(x, y):
        if S.get('flanc'): return S['flanc'](S, x, y)
        t = (a0 - x) / 2.6; yc = y0c + sl * t; u = np.clip((x - a0 + .25) / (xf - a0 + .25), 0, 1.3); v = np.clip((a1 + .15 - x) / (a1 + .15 - xr), 0, 1.3)
        z = hw - S.get('pav', .075) * u ** 2.2 - S.get('par', .055) * v ** 2.2 - .012 * np.clip((x - S.get('mil', -.2)) / 1.4, -1, 1) ** 2
        z = z - S['pente'] * sp(y - yc, rc) + .10 * sp(y - yc - .16, .03) * 0 - .055 * np.clip(yc - y, 0, 1)
        mid = sm(a1 + .30, a1 + .62, x) * (1 - sm(a0 - .62, a0 - .30, x)); yl = .435 + dy * 1.6 + S.get('mont_bas', .075) * t
        z = z - S['creux'] * mid * np.exp(-((y - yc + .125) / .075) ** 2) + S['bas'] * mid * (1 - sm(-.012, .030, y - yl)) - S.get('rentre', .30) * sp(.265 + dy - y, .014)
        for a in (a0, a1):
            r = np.hypot(x - a, y - wr) - R; z = z + S['aile'] * np.exp(-(np.clip(r, 0, 9) / S.get('la', .115)) ** 2) * (1 - sm(-.01, .07, y - yc)) * sm(.14, .30, y)
        z = z + S.get('hanche', .020) * np.exp(-((x - a1) / .42) ** 2) * np.exp(-((y - yc - .02) / .11) ** 2)
        return z
    def comps(P):
        x, y, z = P[..., 0], P[..., 1], P[..., 2]; q = z / hw; f = {}
        f['ls'] = (Zs(x, y) - z); cr = sm(xw - .14, xw + .12, x); dz = S.get('zd', .43) + .10 * np.clip((xw + .2 - x) / 1., -1, 1)
        yt = top(x) - cr * (.075 * np.clip(q, 0, 1.2) ** 2.2) + cr * S['dome'] * (1 - sm(-.035, .035, z - dz)) * sm(xf - .10, xf - .45, x)
        if ber: rr = 1 - sm(a1 - .30, a1 - .05, x); yt = yt - rr * .030 * np.clip(q, 0, 1.2) ** 3
        f['lt'] = (yt - y); (z0, y0), (z1, y1), am, lg = S.get('arete', ((.55, .60), (.80, .30), 0., .10)); dl = np.hypot(z1 - z0, y1 - y0); tt = np.clip(((z - z0) * (z1 - z0) + (y - y0) * (y1 - y0)) / dl ** 2, 0, 1); dd = np.hypot(z - z0 - tt * (z1 - z0), y - y0 - tt * (y1 - y0))
        jo = S.get('joue', .020) * np.exp(-((z - .78) / .10) ** 2 - ((y - .47) / .10) ** 2); f['lf'] = xf + prof(y) + am * np.exp(-(dd / lg) ** 2) - jo - S['cf'] * np.clip(q, 0, 1.2) ** S['pf'] - x; f['lr'] = x - (xr + prr(y) + S['cr'] * np.clip(q, 0, 1.2) ** S['prr'])
        lo = smin(smin(f['ls'], f['lf'], S['k_coin']), f['lr'], S.get('k_coin_ar', .15)); kt = S['k_ep'] + (S['k_aile'] - S['k_ep']) * cr + (S['k_nez'] - S['k_aile']) * sm(xf - .35, xf - .1, x) + (S.get('k_malle', .03) - S['k_ep']) * (1 - sm(xr + .1, xr + .5, x)) * ber
        lo = smin(lo, f['lt'], kt)
        if S.get('benne'):                                                    # pick-up : caisse ouverte à l'arrière
            xa, xb, zb, yb_ = S['benne']; lo = smin(lo, np.maximum(np.maximum(np.maximum(xa - x, x - xb), z - zb), yb_ - y), .025)
        f['lo'] = lo
        be = S['belt'](x); f['gs'] = Zs(x, be) - S['led'] - S['tum'] * (y - be) - .10 * np.clip(y - be, 0, 1) ** 2 - S.get('gav', .10) * np.clip((x - xt + .15) / 1., 0, 1) ** 1.6 - S.get('gar', .11) * np.clip((-.55 - x) / 1.45, 0, 1.2) ** 2 - z
        f['gw'] = (xw - (y - yw) * S['cot'] - S['bw'] * np.clip(z / .7, 0, 1.3) ** 2.2 - x) * .47; f['gr'] = roof(x) - .046 * np.clip(z / .62, 0, 1.4) ** 2.3 - y
        f['gb'] = (x - (xr + lun(y) + S.get('bl', .10) * np.clip(z / .65, 0, 1.3) ** 2.4)) * S.get('kb', .85)
        up = smin(smin(smin(f['gs'], f['gw'], S['k_mont']), f['gr'], S['k_toit']), f['gb'], S['k_lun']); f['up'] = up; f['F'] = smax(lo, smin(up, y - S.get('ybas', .80), .02), S.get('k_joint', .022)); return f
    S['comps'] = comps; S['Zs'] = Zs; return S

def maillage(S, h=.0125):
    from skimage.measure import marching_cubes
    yb = S['yb']; X = np.arange(S['xr'] - .05, S['xf'] + .05, h); Y = np.arange(yb, S['H'] + .03, h); Z = np.arange(0, max(S['hw'] + .06 + max(0, S['aile'] + S.get('hanche', .020) - .06), S['W'] / 2 + .035 if S.get('flanc') else 0), h); F = np.empty((len(X), len(Y), len(Z)), np.float32); g = np.stack(np.meshgrid(Y, Z, indexing='ij'), -1)
    for i in range(0, len(X), 24):
        xs = X[i:i + 24]; P = np.empty((len(xs),) + g.shape[:2] + (3,)); P[..., 0] = xs[:, None, None]; P[..., 1:] = g; F[i:i + 24] = S['comps'](P)['F']
    V, T, _, _ = marching_cubes(F, 0.); V = V * h + [X[0], yb, 0]; fz = V[:, 2] < 1e-6; fy = V[:, 1] < yb + 1e-6; e = 2e-4
    def grad(P):
        G = np.empty_like(P)
        for k in range(3): d = np.zeros(3); d[k] = e; A = P + d; B = P - d; B[:, 2] = np.abs(B[:, 2]); G[:, k] = (S['comps'](A)['F'] - S['comps'](B)['F']) / (2 * e)
        G[fz, 2] = 0; return G
    for _ in range(4):
        G = grad(V); f = S['comps'](V)['F']; Gm = G.copy(); Gm[fy, 1] = 0; st = np.clip(f / np.maximum(.05, (Gm ** 2).sum(1)), -.01, .01); V = V - Gm * st[:, None]; V[fz, 2] = 0
    G = grad(V); N = -G / np.maximum(1e-9, np.linalg.norm(G, axis=1))[:, None]
    a, b, c = (V[T[:, i]] for i in range(3)); n = np.cross(b - a, c - a); ok = np.linalg.norm(n, axis=1) > 1e-10; T = T[ok]; n = n[ok]
    if (n * N[T[:, 0]]).sum() < 0: T = T[:, ::-1]
    m = Mesh(V, T); m.N = N; C = S['comps'](V)
    for k in ('ls', 'lt', 'lf', 'lr', 'lo', 'gs', 'gw', 'gr', 'gb', 'up'): m.A[k] = C[k]
    # abscisse curviligne avant / arrière à hauteur des optiques
    for nm, xc, yy, sg in (('sf', S['a0'] - .25, .66, 1), ('sr', S['ax'][1] + .25, .70 if S.get('benne') else .84, -1)):
        th = np.linspace(0, np.pi / 2, 400); d = np.stack([sg * np.cos(th), 0 * th, np.sin(th)], 1); lo = np.zeros(400); hi = np.full(400, 2.)
        for _ in range(40): mi = (lo + hi) / 2; v = S['comps'](np.array([xc, yy, 0]) + d * mi[:, None])['lo'] > 0; lo = np.where(v, mi, lo); hi = np.where(v, hi, mi)
        q = d * lo[:, None]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; dx = (V[:, 0] - xc) * sg; t = np.arctan2(V[:, 2], np.maximum(dx, 1e-6)); m.A[nm] = np.where(dx > 0, np.interp(t, th, s), s[-1] - dx)
    return m

# ---------- découpes communes
def vitres(m, S):
    A = m.A; o = lambda k: A[k]; xt, xw = S['xt'], S['xw']; belt = S['belt']; bp = S['bp']; xc, pc_ = S['custode']          # custode : abscisse au bas, pente
    up = lambda: np.where(o('up') > o('lo') - .004, 1., -1.) * .02
    def cote(Q): 
        x, y = Q[:, 0], Q[:, 1]; f = smin(o('gw') / .47 - .085, o('gr') - .050, .05); f = smin(f, x - xc - (y - belt(x)) * pc_, .05)
        if S.get('arc'): f = smin(o('gw') / .47 - .085, S['arc'](x) - y, .06)
        f = smin(f, y - belt(x) - S.get('vb', .036), .02); return np.minimum(f, m.N[:, 2] - .30)
    zone(m, 'sideA', lambda Q: cote(Q) + .014, 10); zone(m, 'sideA', lambda Q: np.minimum(cote(Q), np.maximum(np.maximum(Q[:, 0] - bp - .020, bp - .050 - Q[:, 0]) , -1)), 1, only=(10,))
    for x0, k in S.get('mt', ()): zone(m, 'sideA', lambda Q: .009 - np.abs(Q[:, 0] - x0 - (Q[:, 1] - 1.0) * k), 10, only=(1,))
    if S.get('jonc'): zone(m, 'sideA', lambda Q: np.minimum(cote(Q) + .020, .0045 - np.abs(Q[:, 1] - belt(Q[:, 0]) - .024)), 8, only=(10, 0), mask=lambda m: m.N[:, 2] - .4)
    ws = lambda: np.minimum(np.minimum(np.minimum(o('gs') - .026, m.P[:, 1] - .85), o('gr') - .016), np.minimum(S['xw'] + .022 - S['bw'] * (np.abs(m.P[:, 2]) / .7) ** 2.2 - m.P[:, 0] if S.get('basenette') else o('up') - o('lo') + .012, .030 - o('gw'))); zone(m, 'zy', lambda Q: ws(), 10, mask=lambda m: m.N[:, 0] - .04); zone(m, 'zy', lambda Q: np.minimum(ws() - .012, Q[:, 1] - S['cowl_y'] - .035 + .05 * Q[:, 0] ** 2), 1, only=(10,), mask=lambda m: m.N[:, 0] - .04)
    y0, y1 = S['lunette']; rw = lambda Q: smin(smin(o('gs') - S.get('mc', .045), Q[:, 1] - y0 - .02 * Q[:, 0] ** 2, .06), y1 - .03 * Q[:, 0] ** 2 - Q[:, 1], .04)
    zone(m, 'zy', lambda Q: rw(Q), 10, mask=lambda m: np.minimum(-m.N[:, 0] - S.get('nlun', .18), S['ax'][1] + .75 - m.P[:, 0])); zone(m, 'zy', lambda Q: rw(Q) - .022, 1, only=(10,), mask=lambda m: np.minimum(-m.N[:, 0] - S.get('nlun', .18), S['ax'][1] + .75 - m.P[:, 0]))
    if S.get('toitnoir'): zone(m, 'sideA', lambda Q: np.minimum(o('gs') - .02, .03 - o('gr')), 10, mask=lambda m: m.N[:, 1] - .3)

def joints(m, S):
    a0, a1 = S['ax']; bp = S['bp']; belt = S['belt']; w = .0052; ok = (0, 10); R = S['wr'] + S['garde']; sd = lambda m: np.minimum(m.N[:, 2] - .30, m.P[:, 1] - .235); L = lambda P, how='sideA', mask=sd: line(P, how, w, m, 3, only=(0,), mask=mask)
    xd = a0 - R - .115; xe = S['xw'] - .20
    L(curve([(xd + .02, .23), (xd - .004, .42), (xd, .62), (xd - .02, .80), (xd - .06, float(belt(xd)) + .02)], 24)); L([(bp - .015, .23), (bp - .015, float(belt(bp)) + .02)]); L([(a1 + R + .10, .262), (xd + .02, .262)])
    q = a1 + R
    if S.get('porte_ar'): x = S['porte_ar']; L([(x, .23), (x, float(belt(x)) + .02)]); 
    elif S.get('portes', 4) == 4: L(curve([(q + .10, .262), (q + .085, .40), (q + .02, .58), (a1 + .235, .735), (a1 + .13, .86), (a1 + .085, float(belt(a1)) + .02)], 34))
    # capot : bord latéral le long de l'aile, bord avant au-dessus de la face
    nz = S['xf'] - S.get('bc', .135); L(curve([(nz, 0), (nz - .012, .25), (nz - .070, .50), (nz - .20, .685), (a0 - .05, .735), (S['xw'] + .02, .755)], 50), 'top', lambda m: np.minimum(m.N[:, 1] - .35, m.P[:, 0] - S['xw'] - .015))
    # trappe à carburant
    x, y = a1 - .10, S['pli'][0] + S['pli'][1] + .050; 
    # hayon / malle
    zh, yh = S.get('hay', (.60, .615)); L([(zh + .10, 1.02), (zh + .035, .88), (zh, yh + .05), (zh - .03, yh), (-1, yh)], 'rear', lambda m: np.minimum(-m.N[:, 0] - .25, S['ax'][1] - .3 - m.P[:, 0]))

def trait(Q, a, b, e): a, b = np.array(a, float), np.array(b, float); d = b - a; r = Q - a; t = np.clip((r @ d) / (d @ d), 0, 1); return e - np.linalg.norm(r - t[:, None] * d, axis=1)
def brise(Q, P, e): return np.max([trait(Q, a, b, e) for a, b in zip(P[:-1], P[1:])], 0)
def seg(Q, y, h, a, b): return np.minimum(h - np.abs(Q[:, 1] - y), np.minimum(Q[:, 0] - a, b - Q[:, 0]))

def face_av(m, S):
    dn = S['nez'] - .765; m.yinv = pc([(0, 0), (.27 + (S['yb'] - .175) * 1.3, .27), (.55 + dn * .75, .55), (.70 + dn, .70), (.90 + dn * 1.15, .88), (1.6, 1.5)])
    A = S['av']; mk = lambda m: m.P[:, 0] - S['a0'] - .08; lim = lambda P, z, r, only=(0,): zone(m, 'front', P, z, r=r, only=only, mask=mk)
    noir = A.get('noir')
    if noir: lim(noir, 10, A.get('rn', .02))
    for P in A.get('phares') or [A['phare']]: lim(P, 4, A.get('rp', .012), (0, 10))
    if A.get('reflet'):                                                      # optique ancienne : réflecteur chromé, cerclage sombre autour des ampoules
        G = A['phare']; zone(m, 'front', lambda Q: sd_poly(Q, G, A.get('rp', .012)) - .009, 8, only=(4,), mask=mk)
        for P, e in A['drl']: zone(m, 'front', lambda Q: brise(Q, P, e + .009), 4, only=(8,), mask=mk)
    for P, e in A['drl']: zone(m, 'front', lambda Q: brise(Q, P, e), 5, only=(4,) if A.get('dans', 1) else (4, 10, 0), mask=mk)
    for x, y, w, h, k in A.get('mod', ()):
        zone(m, 'front', [(x, y), (x + w, y + k * w), (x + w, y + k * w + h), (x, y + h)], 15, only=(4,), r=.005); zone(m, 'front', [(x + .008, y + .007), (x + w - .008, y + k * w + .007), (x + w - .008, y + k * w + h - .007), (x + .008, y + h - .007)], 5, only=(15,), r=.004)
    for G, r, ys, e, z in A.get('grilles', ()):
        zone(m, 'front', G, 7, r=r, only=(0, 10, 2), mask=mk)
        if z == 'nid':
            for i in range(9):
                for k in range(22): x = k * .044 + (i % 2) * .022; y = ys[0] + i * .026; zone(m, 'front', lambda Q: np.minimum(np.abs(np.hypot((Q[:, 0] - x) * .80, Q[:, 1] - y) - .0135) * -1 + .0032, sd_poly(Q, G, r) - .008), 14, only=(7,)) if y < ys[1] and x < ys[2] else None
        else:
            for y in ys: zone(m, 'front', lambda Q: np.minimum(e - np.abs(Q[:, 1] - y), sd_poly(Q, G, r) - .003), z, only=(7,))
    for P, r in A.get('ouies', ()): zone(m, 'front', P, 7, r=r, only=(0, 2, 10), mask=mk)
    for P, e, z in A.get('traits', ()): zone(m, 'front', lambda Q: brise(Q, P, e), z, only=(0, 2, 7, 10), mask=mk)
    zone(m, 'front', lambda Q: np.minimum(S.get('lame', .245) - Q[:, 1], 1.3 - Q[:, 0]), 10, mask=mk)

def face_ar(m, S):
    da = S['ceint'][2] - 1.015; m.yinv = pc([(0, 0), (.25 + (S['yb'] - .175) * 1.3, .25), (.60 + da * .8, .60), (.95 + da, .95), (1.6, 1.6 - da)])
    A = S['ar']; mk = lambda m: np.minimum(S['ax'][1] - .10 - m.P[:, 0], np.maximum(m.P[:, 2] - S['benne'][2] - .01, S['xr'] + .055 - m.P[:, 0]) if S.get('benne') else 9.)
    if A.get('noir'): zone(m, 'rear', A['noir'], 10, r=A.get('rn', .012), mask=mk)
    for P in A.get('feux') or [A['feu']]: zone(m, 'rear', P, 13, r=A.get('rf', .012), only=(0, 10), mask=mk)
    if A.get('plein'): zone(m, 'rear', lambda Q: sd_poly(Q, A['feu'], A.get('rf', .012)) - .007, 6, only=(13,), mask=mk)   # feu rouge plein
    for P, e in A.get('sombre', ()): zone(m, 'rear', lambda Q: brise(Q, P, e), 13, only=(6,), mask=mk)
    for P, e in A['trait']: zone(m, 'rear', lambda Q: brise(Q, P, e), 6, only=(13, 10) if A.get('noir') else (13,), mask=mk)
    zone(m, 'rear', A['bas'], 2, r=A.get('rb', .03), mask=mk)
    for P, r, z in A.get('decoupes', ()): zone(m, 'rear', P, z, r=r, only=(0, 2), mask=mk)
    for P, e, z in A.get('traits', ()): zone(m, 'rear', lambda Q: brise(Q, P, e), z, only=(0, 2, 7), mask=mk)
    x, y = A.get('cata', (.80, .43)); zone(m, 'rear', lambda Q: seg(Q, y, .008, x, x + .16), 12, only=(0, 2), mask=mk)

def construire(D, lod, hero):
    import cars as c
    S = volume(D); g = np.meshgrid(np.linspace(S['a0'] - 3.2, S['a0'] + .2, 240), np.linspace(.2, .95, 80)); S = volume(dict(D, dw=S['W'] / 2 - float(S['Zs'](*g).max()))); S['lod'] = lod; S['hero'] = hero; m = maillage(S, .0125 if lod < 2 else .020); S['rm'] = m; m.lod = lod; m.yinv = lambda y: y; m.xinv = lambda x: x; m.ks = 1.
    S.update(Yi=m.yinv, Xi=m.xinv, g=[(S['xw'], 0, 0)] * 3 + [(S['xt'], S['xr'] + .3, .25)]); hw, wr = S['hw'], S['wr']; C = Car(); vitres(m, S); face_av(m, S); face_ar(m, S); joints(m, S); m.yinv = lambda y: y
    if S.get('feux_seuls'): return c.extraire_feux(m, S)
    if S.get('garni'):                                                        # SUV : protections noires d'ailes et de bas de caisse
        R = wr + S['garde'] + S['garni']; dyy = S['yb'] - .175; zone(m, 'sideA', lambda Q: np.maximum(np.maximum(R - np.hypot(Q[:, 0] - S['a0'], Q[:, 1] - wr), R - np.hypot(Q[:, 0] - S['ax'][1], Q[:, 1] - wr)), np.minimum(.325 + dyy * 1.5 - Q[:, 1], 1.45 - np.abs(Q[:, 0] - .05))), 2, r=0, only=(0,), mask=lambda m: np.minimum(m.N[:, 2] - .15, S.get('garnih', .75) - m.P[:, 1]))
    if S.get('livree'): S['livree'](m, S)
    S['X'] = lambda x: x
    zone(m, 'sideA', lambda Q: np.minimum(S.get('seuil', .245 + S['yb'] - .175) - Q[:, 1], 1.2 - np.abs(Q[:, 0])), 10)
    recess(m, 1, .003, 10); recess(m, 4, .008, 10); recess(m, 7, .050, 7); recess(m, 14, .012, 7); recess(m, 15, .003, 7); recess(m, 13, .002, 13)
    ga = S['garde']; hole = lambda a: (lambda Q: np.where(Q[:, 1] > wr, wr + ga - np.hypot(Q[:, 0] - a, Q[:, 1] - wr), wr + ga - np.abs(Q[:, 0] - a)))
    for a in S['ax']: zone(m, 'sideA', hole(a), 9, only=range(0, 40), mask=lambda m: m.P[:, 2] - .45)
    if S.get('affleur'): S['affleur'](m, S)
    m.drop(9); hem(m, S, wr + ga, .42, 0, 16); recess(m, 3, .009, 3)
    K, K2, DK = c.K, c.K2, c.DK; ZM = {0: ('paint', None), 1: ('glass', None), 2: ('det', K2), 3: ('det', (.006, .006, .007)), 4: ('glass', None), 5: ('lensF', None), 6: ('lensR', None), 7: ('det', (.008, .008, .009)), 8: ('bright', None), 10: ('det', K), 12: ('det', (.16, .006, .005)), 13: ('glass', None), 14: ('det', DK), 15: ('bright', None), 16: ('det', DK)}
    ZM.update({18: ('det', K2), 19: ('det', K2)}); ZM.update(S.get('couleurs', {}))
    if lod >= 3: ZM[13] = ('lensR', None); ZM[4] = ('lensF', None)
    for z, (mat, col) in ZM.items():
        f = m.F[m.R == z]
        if len(f): C.add(mat, (m.P, m.N, f), col, w=0, mirror=True)
    if hero: S['dash'] = (S['cowl'] - .27, float(S['belt'](S['cowl'])) - .085); S['seat'] = (S['cowl'] - .86, float(S['belt'](0)) - .955 + S.get('siege', 0)); (S.get('habitacle') or c.interior)(C, m, S)
    for a in S['ax']:
        R = wr + ga; t = np.linspace(.02, np.pi - .02, 26); p = np.stack([a + R * np.cos(t), wr + R * np.sin(t)], 1); q = np.vstack([[a, wr, .42], np.c_[p, np.full(len(p), .42)]]); F = np.array([[0, i, i + 1] for i in range(1, len(p))]); n = smooth(q, F, 60); n = n if n[1][0, 2] > 0 else (n[0], -n[1], n[2][:, ::-1]); C.add('det', n, DK, mirror=True, lod=1)
    C.add('det', rbox(((S['xf'] + S['xr']) / 2, S['yb'] + .045, 0), (S['xf'] - S['xr'] - .75, .05, 1.16), .02, 1), DK, lod=1); (S.get('jantes') or c.wheels)(C, S)
    # éléments rapportés
    def bout(y, sg): lo, hi = 0., 3.; 
    def nez(y, sg):
        lo, hi = .5, 3.
        for _ in range(40): mi = (lo + hi) / 2; v = S['comps'](np.array([[sg * mi, y, 0.]]))['lo'][0] > 0; lo, hi = (mi, hi) if v else (lo, mi)
        return sg * lo
    for y, sg in ((S['plF'], 1), (S['plR'], -1)): C.add('det', outw(rbox((nez(y, sg) - sg * .004, y, 0), (.030, .130, .545), .006, 2)), K, lod=2)
    S['bouts'] = (nez(S['plF'], 1), nez(S['plR'], -1)); yh = S['pli'][0] + S['pli'][1] * .35 + S.get('dpoi', .035)
    if not S.get('affleur'): c.handle(C, S, m, S['bp'] + .10, yh, .19); S.get('portes', 4) == 4 and c.handle(C, S, m, S['ax'][1] + .30, yh + S['pli'][1] * .33, .19)
    xm = S['xw'] - .30; (S.get('retroviseur') or c.mirror)(C, S, m, xm, float(S['belt'](xm)) + .062, .96)
    x, y = S['aileron']; C.add('lensR', outw(rbox((x, y, 0), (.008, .011, .34), .002, 1)), lod=2)
    for z0, z1 in ((-.56, .08), (.06, .60)):
        z = np.linspace(z0, z1, 7); yy = S['cowl_y'] + .030; C.add('det', tube(np.stack([S['xw'] - .030 * S['cot'] - S['bw'] * (np.abs(z) / .7) ** 2.2 + .014, 0 * z + yy, z], 1), .006, 5), K, lod=2)
    ax = S.get('xant') or (S['xr'] + .62 if not S['berline'] else S['xr'] + 1.35); ay = float(S['roofy'](ax)); fin = lambda P: np.stack([P[:, 0] * (1 - .55 * np.clip((P[:, 1] + .03) / .06, 0, 1)) - .035 * (P[:, 1] + .03) / .06, P[:, 1], P[:, 2] * (1 - .75 * np.clip((P[:, 1] + .03) / .06, 0, 1))], 1); C.add('det', outw(rbox((ax, ay + .020, 0), (.15, .056, .045), .010, 2, None, fin)), K, lod=1)
    if S.get('barres'):                                                       # barres de toit
        x0, x1 = S['barres']; X = np.linspace(x0, x1, 9); zz = []
        for x in X:
            lo, hi = .3, 1.
            for _ in range(24): mi = (lo + hi) / 2; f = S['comps'](np.array([[x, float(S['roofy'](x)) - .062, mi]])); lo, hi = (mi, hi) if f['up'][0] > 0 else (lo, mi)
            zz.append(lo - .055)
        ht = .028 * np.clip(np.minimum(np.arange(9), 8 - np.arange(9)) / 1., 0, 1) ** .5; C.add('det' if S.get('barresnoires') else 'bright', tube(np.stack([X, S['roofy'](X) - .036 + ht, np.array(zz)], 1), .012, 6), *((K,) if S.get('barresnoires') else ()), mirror=True, lod=2)
    if S.get('marquage'): S['marquage'](C, S, m)
    if S.get('extra'): S['extra'](C, S, m)
    for z, y, rx, ry in S.get('pots', ()):
        t = np.linspace(0, 2 * np.pi, 26, endpoint=False); lo, hi = .5, 3.
        for _ in range(40): mi = (lo + hi) / 2; v = S['comps'](np.array([[-mi, y, z]]))['lo'][0] > 0; lo, hi = (mi, hi) if v else (lo, mi)
        x0 = -lo - .030; se = lambda a: (np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .7 * rx * a, np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .7 * ry * a); (u, v), (u2, v2) = se(1.), se(.82); n = len(t); f1 = np.full(n, x0)
        P = np.vstack([np.stack([f1, y + v, z + u], 1), np.stack([f1 + .10, y + v, z + u], 1), np.stack([f1, y + v2, z + u2], 1), np.stack([f1 + .05, y + v2, z + u2], 1)]); F = []
        for a, b in ((0, 1), (2, 0), (3, 2)): F += [[a * n + j, a * n + (j + 1) % n, b * n + j] for j in range(n)] + [[a * n + (j + 1) % n, b * n + (j + 1) % n, b * n + j] for j in range(n)]
        g = smooth(P, np.array(F), 40); fl = g[1][np.unique(g[2][-1])]; q = g if g[1][:n, 0].sum() <= 0 or True else g; ce = np.array([x0 + .05, y, z]); k = ((g[0] - ce) * g[1]).sum(1).mean() > 0; q = g if k else (g[0], -g[1], g[2][:, ::-1]); C.add('bright', q, mirror=True, lod=2)
        P = np.vstack([[[x0 + .045, y, z]], np.stack([f1 + .045, y + v2, z + u2], 1)]); F = np.array([[0, 1 + j, 1 + (j + 1) % n] for j in range(n)]); g = smooth(P, F, 50); C.add('det', g if g[1][0, 0] < 0 else (g[0], -g[1], g[2][:, ::-1]), (.004, .004, .004), mirror=True, lod=2)
    return S, C

# ---------- modèles
def compacte(**k):
    D = dict(recul=.29, bp=-.19, custode=(-1.40, .50), mt=((-1.12, .10),), hay=(.60, .62), chute=(.052, .125, .160)); D.update(k); L, H = D['L'], D['H']; xr = -L / 2; c0, c1, c2 = D['chute']; la = D.get('laisse', .195)
    D['toitr'] = [(xr + .66, H - c0), (xr + .30, H - c1), (xr + .08, H - c2)]; yt = H - c1 - .012
    cb = D.get('ceint', BASE['ceint'])[2]; D.setdefault('lun', [(.70, .05), (cb - .07, .105), (yt - .075, la + .165), (yt - .045, la + .125), (yt - .020, la + .015), (H, la)]); D.setdefault('lunette', (D.get('ceint', BASE['ceint'])[2] + .026, yt - .062)); D.setdefault('aileron', (xr + la + .012, yt - .022)); return D
def droite(xs, y, k=0.): return [(x, y + k * x) for x in xs]
def symb(P): return P
_bas = [(-1, .10), (1.15, .10), (1.15, .300), (.86, .330), (.66, .400), (-1, .400)]
_dif = ([(-1, .236), (.42, .236), (.48, .335), (-1, .335)], .012, 7)
_aile = lambda x: [([(x + .015, .200), (x, .325)], .008, 14)]
def ailettes(): return [([(x, .245), (x, .326)], .0065, 14) for x in (.10, .21, .32)]

def azur():                                                              # citadine : courte, ceinture qui remonte, visage souriant
    av = dict(phare=[(.47, .640), (.455, .700), (.74, .752), (1.05, .792), (1.12, .775), (1.03, .690), (.84, .640), (.66, .626)], rp=.020,
        drl=[([(.480, .690), (.76, .738), (1.06, .776)], .0085), ([(.505, .655), (.60, .650)], .0065), ([(.90, .672), (1.02, .708)], .0065)], mod=[(.655, .655, .075, .040, .06), (.765, .662, .075, .040, .08)],
        noir=[(-1, .655), (.47, .650), (.46, .690), (-1, .694)], grilles=[([(-1, .290), (.62, .290), (.72, .345), (.62, .470), (.50, .500), (-1, .505)], .014, (.330, .365, .400, .435, .470), .0045, 14)],
        ouies=[([(.86, .330), (.94, .338), (.975, .500), (.925, .505)], .010)], traits=[])
    ar = dict(feu=[(.46, .800), (.455, .868), (.72, .900), (1.02, .905), (1.09, .880), (1.02, .800), (.78, .780)], rf=.020, trait=[([(.480, .850), (.72, .880), (1.03, .888)], .0095), ([(.62, .806), (.80, .800), (.98, .812)], .0095)], bas=_bas, decoupes=[_dif], traits=[], noir=[(-1, .826), (.47, .822), (.46, .848), (-1, .852)])
    return compacte(L=4.050, W=1.798, H=1.440, wb=2.583, fo=.822, wr=.318, recul=.27, bp=-.17, plF=.40, plR=.70, cot=1.72, chute=(.060, .140, .180), custode=(-1.34, .42), mt=((-1.08, .12),), ceint=(.975, 1.003, 1.066), pli=(.770, .080, .010), aile=.032, hanche=.030, nez=.840, k_coin=.24, cf=.285, av=av, ar=ar, jante=dict(n=5, w=.060, twin=0, evase=.32, courbe=.04), k_nez=.14)

def garance():                                                           # berline compacte élancée : custode très inclinée, regard à double trait
    av = dict(phare=[(.46, .672), (.45, .722), (.78, .768), (1.12, .812), (1.19, .800), (1.09, .725), (.86, .672)], rp=.010,
        drl=[([(.475, .708), (.80, .752), (1.15, .796)], .0070), ([(.92, .690), (1.06, .732)], .0070)], mod=[(.53, .682, .058, .024, .08), (.62, .690, .058, .024, .10), (.71, .698, .058, .024, .12)],
        noir=[(-1, .600), (.36, .600), (.465, .670), (.455, .715), (-1, .712)], grilles=[([(-1, .612), (.345, .612), (.430, .672), (.425, .698), (-1, .698)], .010, (.632, .655, .678), .0035, 14), ([(-1, .285), (.70, .285), (.78, .330), (.72, .430), (-1, .455)], .020, (.325, .365, .405), .006, 14)],
        ouies=[([(.86, .310), (1.00, .325), (1.045, .540), (.985, .560), (.90, .440)], .014)], traits=[([(.90, .345), (.985, .510)], .006, 15)])
    ar = dict(feu=[(-1, .822), (-1, .862), (.45, .866), (.80, .905), (1.14, .918), (1.20, .892), (1.08, .825), (.80, .800), (.45, .818)], rf=.008, trait=[([(-.1, .842), (.45, .843), (.80, .868), (1.14, .896)], .0085), ([(.72, .822), (1.02, .838)], .0070)], bas=_bas, decoupes=[_dif], traits=[])
    return compacte(L=4.359, W=1.814, H=1.447, wb=2.669, fo=.868, wr=.326, recul=.30, bp=-.21, plF=.44, plR=.71, cot=1.84, chute=(.066, .155, .205), custode=(-1.52, .85), mt=((-1.20, .20),), pli=(.768, .088, .008), av=av, ar=ar, jante=dict(n=5, w=.032, twin=.18, evase=.25, courbe=.08), hanche=.026, jonc=1, dome=.018)

def onyx():                                                              # arêtes nettes, regard segmenté, calandre basse et large
    av = dict(phare=[(.50, .668), (.49, .716), (.80, .752), (1.12, .790), (1.18, .776), (1.12, .712), (.94, .690), (.92, .664)], rp=.005,
        drl=[([(.520 + .118 * i, .690 + .013 * i), (.602 + .118 * i, .699 + .013 * i)], .0115) for i in range(5)],
        noir=[(-1, .650), (.50, .672), (.49, .706), (-1, .698)], grilles=[([(-1, .290), (.60, .290), (.655, .335), (.610, .455), (-1, .465)], .010, (.312, .455, .62), .006, 'nid')],
        ouies=[([(.78, .290), (1.02, .318), (1.07, .575), (1.02, .580), (.94, .430), (.76, .350)], .008)], traits=[([(.81, .325), (.97, .372), (1.03, .530)], .006, 14)])
    ar = dict(feu=[(.44, .815), (.44, .872), (.80, .892), (1.12, .908), (1.19, .890), (1.14, .826), (.92, .812)], rf=.005, trait=[([(.470 + .125 * i, .858 + .006 * i), (.560 + .125 * i, .862 + .006 * i)], .0120) for i in range(5)], bas=_bas, decoupes=[_dif], traits=[], noir=[(-1, .838), (.45, .838), (.45, .852), (-1, .852)])
    return compacte(L=4.343, W=1.816, H=1.430, wb=2.636, fo=.878, wr=.328, recul=.32, bp=-.20, plF=.44, plR=.71, cot=1.82, chute=(.056, .138, .175), custode=(-1.45, .62), pli=(.790, .055, .004), pente=.70, creux=.034, bas=.030, mont_bas=.10, arete=((.60, .600), (.70, .300), .014, .07), av=av, ar=ar, jante=dict(n=10, w=.022, twin=0, evase=.20, courbe=.05), jonc=1, k_coin=.17, k_nez=.10, dome=.020)

def tornade():                                                           # capot un peu plus long, porte-à-faux court, face en trapèze
    av = dict(phare=[(.52, .648), (.50, .712), (.80, .752), (1.10, .800), (1.17, .792), (1.10, .720), (.92, .658), (.74, .640)], rp=.008,
        drl=[([(.525, .700), (.70, .722), (.665, .664)], .0080), ([(.775, .733), (1.04, .778), (.955, .690)], .0080)], mod=[(.555, .660, .070, .034, .02), (.80, .670, .080, .036, .10)],
        noir=[(-1, .560), (.40, .560), (.525, .655), (.505, .705), (-1, .712)], grilles=[([(-1, .575), (.385, .575), (.480, .655), (.470, .692), (-1, .698)], .012, (.600, .628, .656, .684), .0042, 14), ([(-1, .280), (.46, .280), (.40, .455), (-1, .465)], .018, (.320, .360, .400, .435), .0060, 14)],
        ouies=[([(.56, .285), (.96, .315), (1.03, .500), (.94, .545), (.86, .420), (.54, .380)], .012)], traits=[([(.60, .330), (.88, .358), (.975, .500)], .0075, 14)])
    ar = dict(feu=[(.42, .800), (.41, .868), (.74, .892), (1.08, .912), (1.17, .895), (1.06, .830), (.80, .790), (.60, .784)], rf=.010, trait=[([(.440, .850), (.72, .874), (.70, .812), (.60, .806)], .0100), ([(.79, .880), (1.12, .897), (1.02, .834), (.84, .820)], .0100)], bas=[(-1, .10), (1.15, .10), (1.15, .330), (.92, .380), (.62, .440), (-1, .440)], decoupes=[([(-1, .236), (.36, .236), (.42, .370), (-1, .370)], .012, 7), ([(.97, .30), (1.03, .31), (1.09, .53), (1.05, .55)], .008, 7)], traits=[])
    return compacte(L=4.319, W=1.799, H=1.434, wb=2.670, fo=.822, wr=.328, recul=.37, bp=-.24, plF=.50, plR=.71, cot=1.80, chute=(.058, .142, .182), custode=(-1.50, .70), mt=((-1.20, .16),), pli=(.770, .078, .006), pente=.66, creux=.030, arete=((.42, .640), (.50, .280), .020, .055), av=av, ar=ar, jante=dict(n=5, w=.030, twin=.24, evase=.10, courbe=0), hanche=.032, cf=.245, k_coin=.18, dome=.022, pots=((.62, .262, .058, .040),))

def zephyr():                                                            # la plus droite : montant arrière épais, dessin calme
    av = dict(phare=[(.46, .640), (.45, .700), (.72, .742), (1.00, .782), (1.12, .790), (1.15, .765), (1.06, .690), (.86, .645), (.66, .630)], rp=.018,
        drl=[([(.475 + .64 * t, .648 + .030 * t * t + .100 * t * t * t) for t in np.linspace(0, 1, 9)], .0080)], mod=[(.555, .680, .070, .034, .14), (.66, .697, .070, .034, .14), (.765, .714, .070, .034, .14)],
        noir=[(-1, .650), (.46, .646), (.455, .676), (-1, .680)], grilles=[([(-1, .285), (.74, .285), (.88, .325), (.93, .400), (.84, .485), (-1, .500)], .016, (.318, .350, .382, .414, .446, .475), .0045, 14)],
        traits=[([(.76, .335), (.86, .360), (.86, .420), (.80, .455)], .006, 15)])
    ar = dict(feu=[(.44, .790), (.425, .862), (.70, .892), (1.04, .905), (1.13, .888), (1.10, .820), (.92, .785), (.66, .775)], rf=.018, trait=[([(.450, .842), (.72, .872), (1.10, .886)], .0085), ([(.470 + .58 * t, .802 + .026 * t * t) for t in np.linspace(0, 1, 6)], .0085)], bas=_bas, decoupes=[_dif], traits=[([(-.1, .368), (.72, .362)], .0045, 15)])
    return compacte(L=4.284, W=1.789, H=1.456, wb=2.619, fo=.838, wr=.324, plF=.44, plR=.71, recul=.28, chute=(.054, .130, .165), custode=(-1.36, .30), mt=(), pli=(.782, .050, .006), av=av, ar=ar, jante=dict(n=5, w=.034, twin=.17, evase=.25, courbe=.05))

def alize():                                                             # nez en coin, prise d'air en aile, toit noir
    av = dict(phare=[(.44, .690), (.45, .722), (.78, .762), (1.14, .812), (1.24, .812), (1.12, .738), (.82, .690)], rp=.006,
        drl=[([(.462, .705), (.80, .712), (1.10, .756), (1.19, .800)], .0088)], mod=[(.56, .722, .052, .020, .12), (.64, .731, .052, .020, .12), (.72, .740, .052, .020, .12), (.80, .749, .052, .020, .12)],
        noir=[(-1, .680), (.44, .692), (.45, .718), (-1, .712)], grilles=[([(-1, .280), (.86, .280), (1.00, .345), (.94, .400), (.70, .440), (.46, .545), (-1, .560)], .018, (.315, .355, .395, .435, .475, .515), .0050, 14)],
        traits=[([(.80, .335), (.94, .350)], .0085, 5)])
    ar = dict(feu=[(.40, .835), (.40, .868), (.76, .900), (1.16, .930), (1.24, .915), (1.06, .840), (.76, .815)], rf=.006, trait=[([(.420, .851), (.78, .872), (1.19, .912)], .0080), ([(.74, .832), (1.04, .850), (1.14, .884)], .0065)], noir=[(-1, .838), (.41, .838), (.41, .864), (-1, .864)], bas=[(-1, .10), (1.15, .10), (1.15, .310), (1.02, .420), (.92, .430), (.80, .345), (.60, .390), (-1, .390)], decoupes=[_dif], traits=[])
    return compacte(L=4.370, W=1.790, H=1.435, wb=2.640, fo=.920, wr=.322, recul=.29, bp=-.21, plF=.44, plR=.70, cot=1.86, chute=(.066, .152, .198), custode=(-1.46, .74), mt=((-1.18, .18),), nez=.830, pli=(.765, .092, .006), creux=.032, av=av, ar=ar, toitnoir=1, retro=('det', (.018, .018, .02)), jante=dict(n=5, w=.036, twin=.13, evase=.35, courbe=.10), dome=.020, hanche=.028)

def foudre():                                                            # berline V8 : large, basse, quatre sorties
    H, L = 1.426, 4.756; xr = -L / 2
    av = dict(phare=[(.50, .640), (.48, .706), (.80, .752), (1.12, .800), (1.20, .790), (1.10, .708), (.88, .650)], rp=.010,
        drl=[([(.500, .694), (.84, .742), (.80, .700), (1.14, .764)], .0080)], mod=[(.56, .656, .075, .032, .06), (.68, .663, .075, .032, .06)],
        noir=[(-1, .480), (.44, .480), (.53, .580), (.50, .650), (.44, .690), (-1, .700)], grilles=[([(-1, .492), (.430, .492), (.512, .580), (.434, .678), (-1, .688)], .012, (.520, .552, .584, .616, .648, .676), .0055, 14), ([(-1, .262), (.54, .262), (.50, .425), (-1, .440)], .015, (.300, .342, .384, .420), .0065, 14)],
        ouies=[([(.62, .265), (1.02, .300), (1.10, .520), (1.02, .575), (.90, .440), (.60, .390)], .012)], traits=[([(.66, .305), (.95, .335), (1.05, .510)], .0080, 14), ([(.64, .350), (.90, .390), (.99, .525)], .0060, 14)])
    ar = dict(feu=[(.36, .838), (.35, .900), (.76, .922), (1.12, .930), (1.19, .908), (1.08, .855), (.80, .832)], rf=.008, trait=[([(.375, .884), (.80, .905), (.77, .862), (1.14, .894)], .0095)], noir=[(-1, .862), (.36, .862), (.36, .880), (-1, .880)],
        bas=[(-1, .10), (1.20, .10), (1.20, .310), (1.00, .350), (.84, .440), (-1, .440)], decoupes=[([(-1, .236), (.42, .236), (.48, .375), (-1, .375)], .012, 7), ([(1.00, .28), (1.06, .29), (1.13, .55), (1.09, .57)], .008, 7)], traits=[])
    return dict(L=L, W=1.839, H=H, wb=2.840, fo=.838, wr=.336, tw=.250, recul=.39, bp=-.20, plF=.45, plR=.70, cot=1.90, berline=1, malle=1.065, capot=.970, cowl_y=1.022, ceint=(.962, .985, 1.030), nez=.825, custode=(-1.50, .95), mt=((-1.18, .10),), hay=(.60, .600),
        toitr=[(xr + 1.62, H - .040), (xr + 1.32, H - .098), (xr + 1.05, H - .165)], lun=[(.90, .42), (1.03, .46), (1.12, .665), (1.22, .905), (1.33, 1.21), (1.43, 1.55)], kb=.42, lunette=(1.085, 1.315), bl=.16, aileron=(xr + 1.24, H - .125),
        pra=[(.10, .11), (.22, .050), (.32, .008), (.42, 0), (.55, .004), (.60, .016), (.64, .040), (.78, .046), (.90, .034), (1.00, .030), (1.10, .030)], arete=((.40, .660), (.60, .270), .024, .055), av=av, ar=ar, pli=(.765, .080, .006), pente=.62, creux=.030, bas=.034, aile=.040, la=.13, hanche=.040, dome=.030, zd=.36, cf=.255, k_coin=.18, retro=('det', (.018, .018, .02)), rim=.264, jante=dict(n=5, w=.034, twin=.15, evase=.10, courbe=0), garde=.022,
        pots=((.555, .245, .050, .038), (.675, .247, .050, .038)))
# ---------- trafic (v57) : dix gabarits supplémentaires et leurs livrées. Visages recomposés : aucun ne reprend celui d'une voiture jouable
def visage(ph, bas, **k):
    """ph : dessin d'optique ; bas : prise d'air"""
    P = dict(
        lame=dict(phare=[(.48, .672), (.47, .712), (.80, .752), (1.14, .796), (1.18, .772), (1.06, .712), (.80, .676)], rp=.008, drl=[([(.495, .698), (.82, .735), (1.14, .780)], .0080)], mod=[(.60, .686, .090, .022, .10), (.74, .700, .090, .022, .12)], noir=[(-1, .674), (.48, .678), (.475, .706), (-1, .702)]),
        carre=dict(phare=[(.50, .640), (.50, .725), (.84, .755), (1.08, .770), (1.12, .690), (1.02, .645)], rp=.022, drl=[([(.525, .655), (.525, .708), (.82, .734), (1.06, .750)], .0085)], mod=[(.60, .665, .080, .042, .04), (.73, .670, .080, .042, .04), (.86, .675, .080, .042, .04)], noir=[(-1, .650), (.50, .650), (.50, .715), (-1, .715)]),
        deux=dict(phare=[(.52, .690), (.51, .722), (.82, .758), (1.14, .798), (1.17, .778), (1.06, .735), (.82, .705)], rp=.006, drl=[([(.535, .706), (.82, .738), (1.13, .780)], .0085)], noir=[(-1, .560), (.62, .560), (.86, .590), (.88, .640), (.52, .700), (-1, .706)], mod=[]),
        rond=dict(phare=[(.52, .640), (.49, .690), (.56, .742), (.80, .770), (1.02, .785), (1.08, .740), (1.00, .670), (.78, .630)], rp=.040, drl=[([(.56 + .23 * (1 - np.cos(t)), .705 + .040 * np.sin(t)) for t in np.linspace(.2, 2.9, 8)], .0085)], mod=[(.70, .665, .085, .046, .03), (.83, .672, .085, .046, .03)], noir=[(-1, .668), (.50, .668), (.50, .690), (-1, .690)]),
        croc=dict(phare=[(.46, .668), (.45, .716), (.82, .760), (1.16, .806), (1.21, .792), (1.09, .722), (.84, .672)], rp=.006, drl=[([(.475, .704), (.86, .752), (1.16, .794)], .0075), ([(.90, .690), (.90, .744)], .0070)], mod=[(.55, .682, .070, .026, .08), (.66, .690, .070, .026, .10)], noir=[(-1, .590), (.42, .590), (.465, .670), (.455, .708), (-1, .706)]))[ph]
    G = dict(
        large=dict(grilles=[([(-1, .290), (.78, .290), (.86, .350), (.74, .470), (-1, .490)], .014, (.325, .360, .395, .430, .465), .0050, 14)]),
        trapeze=dict(grilles=[([(-1, .285), (.52, .285), (.62, .345), (.54, .480), (-1, .495)], .014, (.325, .368, .410, .452), .0055, 14)], ouies=[([(.80, .305), (.97, .325), (1.02, .520), (.95, .540), (.88, .400)], .010)]),
        nid=dict(grilles=[([(-1, .290), (.60, .290), (.68, .340), (.60, .470), (-1, .480)], .012, (.312, .470, .64), .006, 'nid')], ouies=[([(.84, .320), (.92, .330), (.955, .500), (.905, .505)], .010)]),
        fente=dict(grilles=[([(-1, .295), (.88, .295), (.96, .335), (.86, .395), (-1, .405)], .012, (.325, .355, .385), .0050, 14)], traits=[([(.80, .318), (.94, .340)], .0070, 5)]))[bas]
    if ph in ('deux', 'croc'): y = (.605, .632, .660, .685); P['grilles'] = [([(-1, .574), (.56 if ph == 'deux' else .40, .574), (.50 if ph == 'deux' else .445, .672), (.44, .694), (-1, .694)], .010, y, .0042, 14)]
    A = dict(P); A['grilles'] = A.get('grilles', []) + G['grilles']
    for q in ('ouies', 'traits'): A[q] = G.get(q, [])
    A.update(k); return A
def poupe(f, **k):
    A = dict(
        barre=dict(feu=[(-1, .832), (-1, .866), (.50, .870), (.84, .896), (1.13, .906), (1.17, .880), (1.02, .822), (.50, .826)], rf=.008, trait=[([(-.1, .849), (.50, .849), (.84, .872), (1.12, .888)], .0085)]),
        bloc=dict(feu=[(.52, .770), (.51, .868), (.80, .894), (1.10, .900), (1.14, .860), (1.08, .780), (.82, .760)], rf=.018, trait=[([(.535, .852), (.80, .876), (1.10, .882)], .0090), ([(.535, .800), (.82, .788), (1.07, .802)], .0090)]),
        lame=dict(feu=[(.40, .828), (.395, .872), (.76, .898), (1.14, .914), (1.19, .892), (1.04, .834), (.76, .812)], rf=.007, trait=[([(.415, .856), (.78, .880), (1.14, .899)], .0085), ([(.70, .832), (.98, .842)], .0075)], noir=[(-1, .838), (.41, .838), (.41, .858), (-1, .858)]),
        haut=dict(feu=[(.62, .760), (.60, .880), (.72, .960), (.86, .975), (.95, .900), (1.05, .840), (1.02, .770), (.80, .748)], rf=.020, trait=[([(.660, .945), (.645, .870), (.80, .815), (1.00, .812)], .0095), ([(.690, .785), (.98, .792)], .0080)]))[f]
    A = dict(A, bas=_bas, decoupes=[_dif]); A.update(k); return A
_J = lambda n, w=.034, t=.17, e=.25: dict(n=n, w=w, twin=t, evase=e, courbe=.03)

def mistral(): return compacte(L=3.75, W=1.74, H=1.52, wb=2.50, fo=.70, wr=.312, rim=.232, recul=.20, bp=-.12, cot=1.55, nez=.875, capot=1.005, cowl_y=1.075, ceint=(1.010, 1.030, 1.095), pli=(.800, .070, .012), chute=(.050, .125, .165), custode=(-1.22, .35), mt=(), plF=.46, plR=.70, k_coin=.28, cf=.29, k_nez=.16, av=visage('rond', 'large'), ar=poupe('haut'), jante=_J(6, .050, 0, .15), aile=.034)
def lutece(): return compacte(L=4.04, W=1.78, H=1.45, wb=2.56, fo=.80, wr=.318, recul=.27, bp=-.17, nez=.842, cot=1.75, ceint=(.982, 1.006, 1.062), pli=(.772, .082, .010), chute=(.056, .130, .170), custode=(-1.32, .50), mt=(), plF=.44, plR=.70, k_coin=.25, cf=.275, av=visage('carre', 'fente'), ar=poupe('lame'), jante=_J(5, .046, 0, .3), hanche=.028)
def aurore(): return compacte(L=4.34, W=1.82, H=1.44, wb=2.67, fo=.855, wr=.326, recul=.31, bp=-.20, plF=.44, plR=.71, cot=1.84, custode=(-1.42, .66), pli=(.776, .076, .007), av=visage('croc', 'trapeze'), ar=poupe('barre'), jante=_J(5, .032, .19, .2), jonc=1, dome=.018)
def _berline(L, W, H, wb, fo, **k):
    xr = -L / 2; f = foudre(); f.update(L=L, W=W, H=H, wb=wb, fo=fo, wr=.332, tw=.225, rim=.250, recul=.37, bp=-.20, pots=(), aile=.026, hanche=.026, zd=.42, dome=.016, retro=None, becquet=.012, garde=.026, malle=1.050, toitr=[(xr + 1.62, H - .040), (xr + 1.30, H - .100), (xr + 1.04, H - .168)], lunette=(1.072, H - .112), aileron=(xr + 1.22, H - .125), plF=.44, plR=.70, jante=_J(5, .034, .17, .2), arete=((.55, .60), (.80, .30), 0., .10), jonc=1, nez=.835, capot=.978, cowl_y=1.030, ceint=(.968, .990, 1.036)); f.pop('retro'); f.update(k); return f
def concorde(): return _berline(4.68, 1.85, 1.44, 2.80, .86, av=visage('deux', 'large'), ar=poupe('barre'))
def riviera(): return compacte(L=4.62, W=1.83, H=1.47, wb=2.73, fo=.86, wr=.328, recul=.34, bp=-.20, plF=.44, plR=.71, cot=1.88, chute=(.030, .078, .115), custode=(-1.95, .75), mt=((-1.20, .10),), ceint=(.980, 1.000, 1.040), pli=(.778, .060, .007), av=visage('lame', 'trapeze'), ar=poupe('lame'), jante=_J(5, .030, .2, .15), jonc=1, barres=(-.10, -1.72), laisse=.170, hanche=.020)
def furia(): return _berline(4.74, 1.90, 1.37, 2.88, .90, wr=.345, tw=.250, rim=.270, recul=.46, bp=-.32, nez=.765, capot=.905, cowl_y=.955, ceint=(.905, .925, .990), malle=.995, vb=.075, jonc=0, siege=-.10, lunette=(1.020, 1.255), cot=2.05, pli=(.715, .085, .005), aile=.034, hanche=.022, dome=.026, plF=.40, av=visage('lame', 'nid'), ar=poupe('barre'), jante=_J(10, .022, 0, .1), arete=((.50, .62), (.66, .28), .020, .055), pots=((.62, .245, .060, .040),), garde=.020)
def _suv(**k):
    D = dict(yb=.215, nez=.935, capot=1.085, cowl_y=1.140, ceint=(1.075, 1.095, 1.150), garde=.042, garni=.052, pli=(.865, .070, .008), wr=.345, rim=.258, tw=.235, chute=(.040, .105, .145), lame=.300, k_nez=.12, dome=.018, barres=(-.05, -1.45)); D.update(k); return compacte(**D)
def tramontane(): return _suv(L=4.19, W=1.80, H=1.55, wb=2.62, fo=.80, wr=.338, recul=.28, bp=-.18, nez=.905, capot=1.050, cowl_y=1.105, ceint=(1.040, 1.062, 1.120), pli=(.835, .075, .008), custode=(-1.36, .55), mt=(), plF=.50, plR=.77, av=visage('deux', 'fente'), ar=poupe('barre'), jante=_J(5, .048, 0, .3), chute=(.050, .125, .165), hanche=.032, barres=(-.05, -1.28))
def atlas(): return _suv(L=4.45, W=1.86, H=1.65, wb=2.68, fo=.87, wr=.355, recul=.33, bp=-.18, cot=1.62, custode=(-1.48, .32), nez=.965, capot=1.125, cowl_y=1.185, ceint=(1.120, 1.140, 1.190), pli=(.905, .055, .006), plF=.54, plR=.80, av=visage('carre', 'large'), ar=poupe('bloc'), jante=_J(5, .040, .18, .2), bombe=0)
def meridien(): return _suv(L=4.51, W=1.87, H=1.58, wb=2.80, fo=.84, wr=.352, recul=.33, bp=-.20, nez=.920, capot=1.065, cowl_y=1.120, ceint=(1.055, 1.075, 1.125), pli=(.850, .080, .007), custode=(-1.52, .75), plF=.50, plR=.77, av=visage('croc', 'nid'), ar=poupe('lame'), jante=_J(5, .030, .2, .15), jonc=1, hanche=.032, barres=None)
def odyssee(): return compacte(L=4.55, W=1.86, H=1.66, wb=2.80, fo=.90, wr=.334, recul=.10, bp=-.02, cot=1.72, nez=.880, capot=1.055, cowl_y=1.120, ceint=(1.040, 1.060, 1.110), pli=(.820, .060, .009), chute=(.036, .095, .130), custode=(-1.72, .30), mt=((-1.12, .04),), plF=.45, plR=.74, av=visage('lame', 'large'), ar=poupe('haut'), jante=_J(7, .040, 0, .15), aile=.022)
def brigade(): return _suv(L=4.64, W=1.86, H=1.66, wb=2.84, fo=.87, wr=.356, recul=.34, bp=-.20, nez=.955, capot=1.112, cowl_y=1.170, ceint=(1.105, 1.125, 1.175), pli=(.895, .058, .006), custode=(-1.62, .38), plF=.53, plR=.80, av=visage('lame', 'trapeze'), ar=poupe('bloc'), jante=_J(5, .040, .19, .2), barres=None)
def _vieux():
    import modeles, livrees; return modeles, livrees
def _taxi57(num):
    M, V = _vieux(); VT = (.16, .50, .03)
    def T(C, S, m):
        c = __import__('cars'); M.lumineux(C, S, m, c, -.02 if S['roofline'][0] > -.09 else -.12); yb = .800
        V.forme(C, S, m, 'arriere', [(-.10, yb - .024), (.035, yb - .024), (.070, yb + .024), (-.065, yb + .024)], VT); V.texte(C, S, m, 'arriere', 'TAXIS', -.225, yb, .036, V.BC2, st='large', lod=1); V.texte(C, S, m, 'arriere', 'PARIS', -.014, yb, .030, (.02, .02, .02), st='large', lod=1, up=.006); V.texte(C, S, m, 'arriere', 'ECO', .20, yb, .036, V.BC2, st='large', lod=1)
        V.texte(C, S, m, 'cote', 'TAXI PARISIEN  ' + num, -.62, .885, .042, V.BC2, lod=1)
    return T
def taxi(): return dict(concorde(), marquage=_taxi57('2614'), roofline=(-.02, 0))
def taxi_b(): return dict(riviera(), marquage=_taxi57('7523'), roofline=(-.2, 0), barres=None)
def vtc():
    M, V = _vieux(); import cars as c; f = M.vtc(c)['marquage']
    def T(C, S, m): k = S['plR']; S['plR'] = .793 - .160; f(C, S, m); S['plR'] = k
    return dict(riviera(), marquage=T, jonc=0, barres=None)
def auto_ecole(): import cars as c; return dict(mistral(), extra=c.enseigne((.80, .80, .78), 0, (.05, .25, .08)))
def police_pn():
    M, V = _vieux()
    def T(C, S, m):
        a0, a1 = S['ax']
        V.mots(C, S, m, 'cote', -.04, .832, .145); V.drapeau(C, S, m, (-.70, .715), .205)
        V.coin(C, S, m, 'cote', [(a0 - .56, .995), (a0 + .02, 1.010), (a0 + .40, .915), (a0 + .32, .845), (a0 - .02, .875), (a0 - .30, .830)], V.BP)
        V.coin(C, S, m, 'cote', [(-.80, 1.010), (-1.36, 1.010), (-1.90, .900), (-1.82, .790), (-1.62, .845), (-1.42, .875), (-1.14, .845), (-.96, .76)], V.RP)
        V.mots(C, S, m, 'arriere', -.05, 1.005, .070, col2=V.GF); V.texte(C, S, m, 'arriere', '17', -.44, .800, .075, V.BP, lod=1, st='large'); V.drapeau(C, S, m, (.38, .745), .125, False); V.carres(C, S, m, .600, -.56, .16, .046)
        V.rampe(C, S, -.05, 1.16); V.dome(C, -1.30, float(S['roofy'](-1.30)) - .01, 0, (.35, .36, .38), .045, .09, False)
    return dict(brigade(), marquage=T)
def smur_vl():
    M, V = _vieux()
    def damier(C, S, m):
        b = lambda x0, x1, y0, y1: (lambda P: np.minimum(np.minimum(P[:, 0] - x0, x1 - P[:, 0]), np.minimum(P[:, 1] - y0, y1 - P[:, 1])))
        V.decal_sym(C, S, m, b(-1.80, 1.80, .56, .80), (0, .68), (1.80, .12), V.JA, lod=3)
        for i in range(30):
            x = -1.80 + .12 * i; y = .56 + .12 * (i % 2); V.decal_sym(C, S, m, b(x, x + .12, y, y + .12), (x + .06, y + .06), (.06, .06), V.VE, lod=2, up=.0036)
    def T(C, S, m): damier(C, S, m); V.texte(C, S, m, 'cote', 'SAMU', .22, .905, .095, V.BL); V.texte(C, S, m, 'arriere', 'SMUR', 0, .872, .060, V.BL); V.texte(C, S, m, 'avant', 'SMUR', 0, .625, .060, V.BL); V.rampe(C, S, -.10)
    return dict(meridien(), marquage=T, garni=0)
def basalte():                                                       # SUV coupé V8 : pavillon fuyant, hanches larges, bandeau arrière pleine largeur
    H, L = 1.645, 5.06; xr = -L / 2
    av = dict(phare=[(.54, .706), (.53, .742), (.88, .770), (1.24, .806), (1.33, .800), (1.22, .752), (.90, .720)], rp=.006,
        drl=[([(.548, .727), (.90, .752), (1.28, .792)], .0072)], mod=[(.62, .716, .070, .017, .08), (.72, .724, .070, .017, .08), (.82, .732, .070, .017, .08)],
        noir=[(-1, .585), (.36, .585), (.50, .690), (.52, .738), (-1, .730)],
        grilles=[([(-1, .598), (.345, .598), (.475, .692), (.485, .722), (-1, .716)], .010, (.622, .646, .670, .694), .0040, 14), ([(-1, .268), (.70, .268), (.78, .330), (.66, .500), (-1, .520)], .014, (.318, .372, .426, .478), .0045, 14)],
        ouies=[([(.90, .285), (1.14, .315), (1.25, .640), (1.12, .655), (1.02, .480), (.86, .400)], .012)], traits=[([(.985, .345), (1.135, .590)], .0085, 5), ([(.90, .335), (1.02, .500)], .0060, 14)])
    ar = dict(noir=[(-1, .800), (.50, .800), (1.10, .800), (1.32, .860), (1.26, .905), (.60, .888), (-1, .880)], rn=.010,
        feu=[(-1, .822), (.62, .824), (1.02, .816), (1.28, .862), (1.24, .893), (.62, .872), (-1, .862)], rf=.006,
        trait=[([(-.1, .850), (.62, .856), (1.23, .882)], .0085), ([(.74, .834), (1.02, .832), (1.22, .866)], .0065)],
        bas=[(-1, .10), (1.40, .10), (1.40, .330), (1.12, .345), (.96, .430), (.66, .470), (-1, .470)], rb=.02, cata=(.80, .515),
        decoupes=[([(-1, .215), (.40, .215), (.50, .390), (-1, .390)], .012, 7), ([(1.08, .40), (1.15, .41), (1.22, .66), (1.17, .68)], .010, 7)], traits=[([(x, .222), (x, .384)], .0075, 14) for x in (.12, .25, .38)])
    return dict(L=L, W=1.985, H=H, wb=3.000, fo=.935, yb=.235, wr=.400, rim=.312, tw=.300, recul=.44, bp=-.22, cot=1.78, berline=1, malle=1.215, becquet=.022,
        nez=.945, capot=1.090, cowl_y=1.150, ceint=(1.085, 1.125, 1.200), pli=(.880, .105, .006), pente=.62, creux=.030, bas=.034, mont_bas=.10, aile=.060, la=.17, hanche=.056, dome=.030, zd=.42, cf=.25, k_coin=.18, k_nez=.10,
        custode=(-1.78, 1.05), mt=((-1.24, .14),), hay=(.64, .640), toitr=[(xr + 1.80, H - .012), (xr + 1.20, H - .072), (xr + .72, H - .165)],
        lun=[(1.02, .13), (1.20, .17), (1.27, .285), (1.37, .485), (1.46, .665), (1.488, .700), (1.505, .640), (1.65, .56)], kb=.62, bl=.13, lunette=(1.245, 1.442), aileron=(xr + .665, H - .172),
        pra=[(.10, .11), (.22, .050), (.32, .010), (.42, 0), (.55, .004), (.60, .014), (.64, .036), (.78, .044), (.90, .030), (1.00, .026), (1.10, .026)],
        arete=((.46, .670), (.62, .280), .026, .055), joue=.026, garde=.034, garni=.050, lame=.300, plF=.52, plR=.805, av=av, ar=ar, retro=('det', (.018, .018, .02)), jante=dict(n=5, w=.030, twin=.22, evase=.05, courbe=0, noir=(.050, .052, .058)),
        pots=((.62, .300, .056, .044), (.755, .304, .056, .044)))

TRAFIC = dict(mistral=mistral, lutece=lutece, aurore=aurore, concorde=concorde, riviera=riviera, furia=furia, tramontane=tramontane, atlas=atlas, meridien=meridien, odyssee=odyssee)
SERVICE = dict(taxi=taxi, taxi_b=taxi_b, vtc=vtc, auto_ecole=auto_ecole, police_pn=police_pn, smur_vl=smur_vl)
MODELES = dict(azur=azur, garance=garance, onyx=onyx, tornade=tornade, foudre=foudre, zephyr=zephyr, alize=alize, basalte=basalte)
JOUABLES = list(MODELES); MODELES.update(TRAFIC); MODELES.update(SERVICE)

def _lyon(): import lyonnais; return lyonnais.SUV
MODELES.update(_lyon())

def make(name, out, levels='0123'):
    import os; res = []
    for lv, sfx, body, ratio in ((0, '_hi', 58000, 1.), (1, '', 9000, .42), (2, '_far', 3600, .16), (3, '_ufar', 1100, .05)):
        if str(lv) not in levels: continue
        S, C = construire(MODELES[name](), lv, lv == 0); f = f'{out}/{name}{sfx}.glb'; n = C.export(f, body, ratio, lv); res.append((sfx, n, os.path.getsize(f) // 1024))
    P = S['rm'].P; print(name, res, 'L %.3f l %.3f h %.3f' % (np.ptp(P[:, 0]), 2 * P[:, 2].max(), P[:, 1].max()), 'plaques', [round(q, 3) for q in S['bouts']]); return S
if __name__ == '__main__':
    import sys
    for n in (dict(all=MODELES, jouables=JOUABLES, trafic=TRAFIC, service=SERVICE).get(sys.argv[1]) or sys.argv[1].split(',')): make(n, sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else '0')

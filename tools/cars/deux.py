# Deux-roues et pilotes : volumes sculptés par champs de distance (unions lissées), puis maillés et allégés. Dessins originaux, sans marque.
import numpy as np, os
from skimage.measure import marching_cubes
from carkit import *
import gros as G
import livrees as V
NOIR, GOM, GRIS, ALU = (.016, .016, .018), (.028, .028, .03), (.075, .078, .085), (.40, .41, .43)
A = np.array
rb = G.rb

# ---------- champs de distance
def caps(P, a, b, ra, rb_=None):
    a, b = A(a, float), A(b, float); rb_ = ra if rb_ is None else rb_; e = b - a; t = np.clip(((P - a) @ e) / (e @ e), 0, 1); return np.linalg.norm(P - a - t[:, None] * e, axis=1) - (ra + (rb_ - ra) * t)
def ell(P, c, r, R=None):
    q = P - A(c, float); q = q if R is None else q @ R; r = A(r, float); k = np.linalg.norm(q / r, axis=1); return (k - 1) * r.min() * np.where(k > 1, 1, 1)
def bloc(P, c, h, r=.02, a=0., f=None):
    """boîte arrondie, inclinée de a° autour de z ; f(l) = facteur de largeur"""
    q = (P - A(c, float)) @ rot('z', a); h = A(h, float) - r; z = np.abs(q[:, 2]) / (1 if f is None else np.clip(f(q), .15, 3)); d = np.stack([np.abs(q[:, 0]) - h[0], np.abs(q[:, 1]) - h[1], z - h[2]], 1); return np.linalg.norm(np.maximum(d, 0), axis=1) + np.minimum(d.max(1), 0) - r
def U(k, *d):
    """union lissée de rayon k"""
    o = d[0]
    for e in d[1:]: h = np.clip(.5 + .5 * (e - o) / k, 0, 1); o = e * (1 - h) + o * h - k * h * (1 - h)
    return o
def moins(k, a, b): h = np.clip(.5 - .5 * (a + b) / k, 0, 1); return a * (1 - h) - b * h + k * h * (1 - h)
sym = lambda P: np.stack([P[:, 0], P[:, 1], np.abs(P[:, 2])], 1)

def mail(f, lo, hi, h, n):
    """isosurface f = 0 → (P, N, F) allégé à n triangles"""
    lo, hi = A(lo, float), A(hi, float); s = np.maximum(3, np.ceil((hi - lo) / h).astype(int) + 1); g = [lo[i] + h * np.arange(s[i]) for i in range(3)]; Q = np.stack(np.meshgrid(*g, indexing='ij'), -1).reshape(-1, 3); v = f(Q).reshape(s)
    P, F, _, _ = marching_cubes(v, 0.); P = P * h + lo; e = h * .7; N = np.stack([f(P + A([e if i == j else 0 for j in range(3)])) - f(P - A([e if i == j else 0 for j in range(3)])) for i in range(3)], 1); N /= np.maximum(1e-9, np.linalg.norm(N, axis=1))[:, None]
    a, b, c = (P[F[:, i]] for i in range(3)); fl = (np.cross(b - a, c - a) * N[F[:, 0]]).sum(1) < 0; F = F.copy(); F[fl] = F[fl][:, ::-1]; return P, N, simplify(P, N, F, n, wn=.12)

class Moto:
    def __init__(s, lod): s.C = Car(); s.lod = lod; s.q = (1.2, 1., .34, .14)[lod]; s.h = (.011, .013, .018, .024)[lod]
    def vol(s, mat, f, lo, hi, n, col=None, lod=3, sy=True):
        """volume sculpté ; sy : symétrique gauche-droite"""
        if s.lod > lod: return
        g = (lambda P: f(sym(P))) if sy else f; s.C.add(mat, mail(g, lo, hi, s.h, max(24, int(n * s.q))), col, w=99.)
    def tb(s, p, r, col=None, mat='det', lod=2, mir=False, n=8):
        if s.lod <= lod: s.C.add(mat, tube(p, r, (n, n, 5, 4)[s.lod]), col, w=99., mirror=mir)
    def bx(s, c, z, col=None, mat='det', r=.008, lod=2, mir=False, a=0):
        if s.lod <= lod: s.C.add(mat, rb(c, z, r, 1 if s.lod else 2, rot('z', a) if a else None), col, w=99., mirror=mir)

def roue_moto(M, x, R, w, nom, rr, br=5, col='rim'):
    lod = M.lod; sg = (44, 32, 16, 10)[lod]; h = w / 2
    tp = [(rr, -h * .70), (rr + (R - rr) * .45, -h), (R - .030, -h * .86), (R - .008, -h * .48), (R, 0), (R - .008, h * .48), (R - .030, h * .86), (rr + (R - rr) * .45, h), (rr, h * .70)]
    if lod >= 2: tp = tp[::2]
    L = [('tire', revolve(tp, sg, crease=60)), ('rim', revolve([(rr + .002, -h * .72), (rr + .004, -h * .5), (rr - .016, -h * .35), (rr - .016, h * .35), (rr + .004, h * .5), (rr + .002, h * .72)], sg, crease=30)), ('rim', outw(revolve([(.001, -h * .75), (.030, -h * .75), (.034, 0), (.030, h * .75), (.001, h * .75)], 14, crease=40)))]
    if lod < 3:
        for k in range(br):
            a = 2 * np.pi * k / br
            for d in (-.13, .13): p, q = A([np.cos(a) * .028, np.sin(a) * .028, 0]), A([np.cos(a + d) * (rr - .008), np.sin(a + d) * (rr - .008), 0]); L.append(('rim', tube([p, (p + q) / 2 + [0, 0, .0], q], .0115, 6 if lod < 2 else 4)))
        for s in ((1, -1) if nom == 'F' else (1,)): d = face(revolve([(R * .30, 0), (R * .50, 0)], 28), 2, s); L.append(('rim', (d[0] + [0, 0, s * (h * .75 + .02)], d[1], d[2]))); d = face(revolve([(R * .50, 0), (R * .30, 0)], 28), 2, -s); L.append(('rim', (d[0] + [0, 0, s * (h * .75 + .015)], d[1], d[2])))
    for mat, p in L: M.C.add(mat, (p[0] + [x, R, 0], p[1], p[2]), None, wheel='Wheel' + nom, w=99.)

def pilote(M, dx=0., dy=0., scoot=False, veste=(.03, .031, .035), pant=(.028, .032, .045), casque=(.03, .03, .033), penche=0., empi=(.42, 1.04, .33), acc=(.35, .36, .37), sac=None, mcas='det'):
    """motard équipé : blouson, pantalon, gants, bottes, casque intégral à visière"""
    o = A([dx, dy, 0]); pn = penche; pe = o + [-.25, .90, 0]; ch = o + [-.10 + pn * .7, 1.27 - pn * .12, 0]; ep = o + [-.09 + pn, 1.385 - pn * .2, .185]; te = o + [.005 + pn * 1.25, 1.60 - pn * .28, 0]; ma = A(empi, float); co = (ep + ma) / 2 + [-.03, -.085, .075]
    ha = o + [-.20, .87, .10]; ge = o + ([.20, .80, .205] if scoot else [.17, .79, .215]); ch2 = o + ([.24, .36 - dy, .17] if scoot else [-.12, .40 - dy, .195]); pt = ch2 + ([.17, -.045, .02] if scoot else [.17, -.05, .02])
    def torse(P): return U(.05, ell(P, pe + [.0, .05, 0], (.135, .13, .165)), caps(P, pe + [0, .06, .05], ch + [0, 0, .07], .115, .125), ell(P, ch + [0, .03, 0], (.135, .16, .19), rot('z', -14)), caps(P, ch + [.0, .11, .10], ep, .088, .078), caps(P, ep, co, .072, .058), caps(P, co, ma + (co - ma) * .20, .057, .044), caps(P, ch + [.01, .14, 0], te + [-.03, -.115, 0], .072, .062))
    def plis(P): d = torse(P); return d + .0035 * np.sin(P[:, 1] * 62 + 3 * np.sin(P[:, 0] * 21) + P[:, 2] * 17) * np.clip(1 - np.abs(P[:, 1] - pe[1] - .12) / .28, 0, 1)
    M.vol('det', plis if M.lod < 2 else torse, (pe[0] - .2, pe[1] - .1, -.52), (ma[0] + .06, te[1] + .03, .52), 2300, veste)
    M.vol('det', lambda P: U(.045, ell(P, pe + [.0, .0, 0], (.145, .115, .17)), caps(P, ha, ge, .092, .068), caps(P, ge, ch2 + [0, .06, 0], .066, .050), ell(P, ge + [.02, .01, 0], (.062, .075, .062))), (pe[0] - .2, .28, -.36), (ge[0] + .12, pe[1] + .13, .36), 1300, pant)
    M.vol('det', lambda P: U(.02, caps(P, ch2 + [0, .10, 0], ch2 + [0, -.01, 0], .056, .050), caps(P, ch2 + [-.03, -.045, 0], pt, .040, .036)), (ch2[0] - .12, ch2[1] - .12, -.30), (pt[0] + .08, ch2[1] + .18, .30), 420, NOIR)
    M.vol('det', lambda P: U(.02, caps(P, ma + (co - ma) * .24, ma + [-.02, .005, 0], .044, .040), ell(P, ma + [.005, .0, 0], (.050, .036, .052))), (ma[0] - .16, ma[1] - .10, -.48), (ma[0] + .09, ma[1] + .10, .48), 360, NOIR, lod=2)
    if acc is not None: M.vol('det', lambda P: np.maximum(torse(P) - .003, np.minimum(np.abs((P[:, 1] - ch[1] - .035) - .0 * P[:, 0]) - .018, np.abs(P[:, 1] - pe[1] - .14) - .014)), (pe[0] - .2, pe[1], -.30), (ch[0] + .2, ch[1] + .1, .30), 900, acc, lod=1)
    # casque : calotte, mentonnière, aileron ; la visière est découpée dans la coque
    R = rot('z', -6 - 40 * pn); loc = lambda P: (P - te) @ R
    cas = lambda P: U(.03, ell(P, te + [-.008, .015, 0], (.138, .142, .120), R), ell(P, te + [.045, -.055, 0], (.108, .078, .098), R), ell(P, te + [-.105, .035, 0], (.055, .040, .075), R))
    p, n, f = mail(lambda P: np.maximum(cas(P), -loc(P)[:, 1] - .125), te - [.22, .17, .17], te + [.19, .19, .17], M.h * .8, max(60, int(1500 * M.q))); m = Mesh(p, f); m.N = n; q = loc(m.P); vis = lambda q: np.minimum(np.minimum(q[:, 0] + .005 - .35 * np.abs(q[:, 2]) + .02, .058 - q[:, 1]), q[:, 1] + .035 - .12 * np.clip(q[:, 0], 0, 1)); m.split(vis(q), 1); m.split(.007 - np.abs(vis(loc(m.P))), 2, [0]) if M.lod < 2 else None
    for z, mt, c in ((0, mcas, casque), (1, 'glass', None), (2, 'det', NOIR)):
        if (m.R == z).any(): M.C.add(mt, (m.P, m.N, m.F[m.R == z]), c, w=99.)
    if sac == 'sac': M.vol('det', lambda P: U(.03, bloc(P, ch + [-.185, .0, 0], (.085, .20, .14), .05, -10), bloc(P, ch + [-.265, -.06, 0], (.035, .10, .11), .03, -10)), ch - [.36, .28, .2], ch + [.0, .26, .2], 420, (.02, .021, .024))
    return dict(ch=ch, te=te, pe=pe)

def commun(M, xf, xr, R, gx, gy, gz=.36, larg=.33, retro=True, fourche=ALU, haut=.92, plaque=(-.98, .60)):
    """fourche, guidon, rétroviseurs, support de plaque"""
    top = A([xf - .27, haut, 0])
    M.tb([(xf, R, .095), (xf - .10, R + (haut - R) * .42, .095), top + [0, 0, .095]], .026, fourche, mir=True); M.tb([(xf - .055, R + .22, .095), (xf - .13, R + .42, .095)], .034, GRIS, mir=True, lod=1)
    M.tb([top + [.0, .04, 0], (gx - .05, gy + .02, .13), (gx, gy + .01, .22), (gx, gy, gz + .06)], .012, NOIR, mir=True); M.tb([(gx - .0, gy, gz - .055), (gx, gy, gz + .075)], .019, NOIR, mir=True, lod=2)
    if retro: M.tb([(gx + .01, gy + .02, gz - .10), (gx + .03, gy + .15, gz - .04)], .006, NOIR, mir=True, lod=1); M.C.add('det', G.rb((gx + .035, gy + .185, gz + .0), (.028, .075, .13), .012, 2), NOIR, w=99., mirror=True, lod=2) if M.lod < 3 else None
    M.tb([(plaque[0] + .24, plaque[1] + .24, 0), (plaque[0] + .10, plaque[1] + .10, 0), (plaque[0] + .01, plaque[1], 0)], .016, NOIR, lod=2); M.bx((plaque[0], plaque[1] - .02, 0), (.012, .20, .19), NOIR, a=-12)

def moteur(M, x=0., y=.50, l=.40, h=.34):
    M.vol('det', lambda P: U(.03, bloc(P, (x, y - .06, 0), (l * .52, h * .32, .15), .05), bloc(P, (x + .10, y + .12, 0), (.11, .15, .13), .03, -18), ell(P, (x - .10, y - .06, .13), (.11, .11, .045)), ell(P, (x + .08, y - .08, .13), (.075, .075, .04))), (x - .35, y - .28, -.22), (x + .35, y + .34, .22), 900, GRIS)
    if M.lod < 2:
        for i in range(6): M.bx((x + .10 + i * .008, y + .04 + i * .033, 0), (.21, .010, .285), (.10, .104, .11), r=.003, a=-18, lod=1)
        M.tb([(x + .20, y + .16, .06), (x + .29, y + .02, .07), (x + .22, y - .20, .06), (x - .05, y - .235, .05), (x - .32, y - .20, .09)], .021, (.30, .24, .18), mir=True, lod=1)

def bras(M, xr, R, x=-.18, y=.46): M.tb([(x, y, .115), ((x + xr) / 2, (y + R) / 2 + .015, .12), (xr, R, .115)], .030, GRIS, mir=True); M.tb([(x - .06, y + .02, 0), (x - .16, y + .30, 0)], .035, (.55, .06, .03), lod=1)
def echap(M, a, b, r=.055, col=GRIS): M.vol('det', lambda P: np.maximum(caps(P, a, b, r * .82, r), 0 * P[:, 0] - 1), np.minimum(a, b) - .10, np.maximum(a, b) + .10, 260, col, sy=False); d = A(b, float) - A(a, float); d /= np.linalg.norm(d); M.tb([A(b) + d * r * .75, A(b) + d * (r * 1.12)], r * .55, NOIR, lod=1)

def roadster(M, S):
    xf, xr, R = .73, -.72, .312; roue_moto(M, xf, R, .125, 'F', .218); roue_moto(M, xr, R + .004, .185, 'R', .216); moteur(M); bras(M, xr, R); commun(M, xf, xr, R, .43, 1.06, plaque=(-.93, .64), fourche=(.50, .33, .08))
    M.vol('paint', lambda P: moins(.03, U(.05, ell(P, (.13, .95, .045), (.27, .145, .125), rot('z', 10)), bloc(P, (.27, .83, .10), (.12, .085, .10), .03, -28)), ell(P, (-.10, .84, .235), (.20, .12, .10))), (-.2, .7, -.26), (.45, 1.12, .26), 900)      # réservoir et écopes
    M.vol('paint', lambda P: U(.05, bloc(P, (-.60, .905, .0), (.235, .045, .098), .035, 14, lambda l: 1 + 1.5 * np.clip(l[:, 0], -.25, 0)), caps(P, (-.10, .80, .10), (-.52, .865, .085), .042, .050)), (-.95, .72, -.22), (.0, 1.05, .22), 620); M.tb([(-.05, .60, .10), (-.34, .74, .10), (-.60, .855, .07)], .015, (.50, .33, .08), mir=True)
    M.vol('det', lambda P: U(.04, bloc(P, (-.26, .865, 0), (.21, .035, .125), .03, 3, lambda l: 1 - 1.2 * np.clip(l[:, 0], 0, .3)), bloc(P, (-.54, .955, 0), (.13, .024, .088), .022, 13)), (-.75, .78, -.18), (.0, 1.02, .18), 420, GOM)
    M.vol('paint', lambda P: np.maximum(np.abs(np.hypot(P[:, 0] - xf, P[:, 1] - R) - R - .030) - .006, np.maximum(np.abs(P[:, 2]) - .062, np.maximum(.10 - (P[:, 1] - R) - .35 * np.abs(P[:, 0] - xf + .06), np.abs(P[:, 0] - xf + .06) - .22))), (.40, .45, -.09), (1.0, .72, .09), 260)
    M.vol('det', lambda P: U(.02, bloc(P, (.555, .925, 0), (.075, .075, .095), .035, -14, lambda l: 1 - .8 * np.clip(-l[:, 1], 0, .1)), bloc(P, (.50, 1.03, 0), (.045, .055, .085), .02, -50)), (.42, .82, -.13), (.67, 1.12, .13), 380, NOIR); M.C.add('lensF', G.rb((.626, .945, 0), (.014, .030, .135), .006, 1, rot('z', -14)), w=99.); M.C.add('lensF', G.rb((.622, .885, 0), (.014, .038, .075), .010, 1, rot('z', -14)), w=99.)
    echap(M, A([-.28, .36, .17]), A([-.60, .45, .20])); M.C.add('lensR', G.rb((-.832, .955, 0), (.022, .026, .115), .006, 1, rot('z', 14)), w=99.); M.bx((.31, .62, 0), (.05, .26, .27), NOIR, lod=2, a=-12)
    pilote(M, penche=.075, empi=(.41, 1.05, .335), casque=(.55, .03, .025), acc=(.42, .03, .03)); return dict(L=2.08, W=.82, H=1.72, wb=1.45, wr=.312)

def trail(M, S, police=False):
    xf, xr, R = .79, -.74, .33; roue_moto(M, xf, R + .012, .12, 'F', .25, 10 if not police else 5); roue_moto(M, xr, R, .17, 'R', .222, 10 if not police else 5); moteur(M, .02, .53); bras(M, xr, R, y=.48); commun(M, xf, xr, R, .43, 1.16, gz=.38, haut=1.02, plaque=(-1.05, .66))
    if M.lod < 3: M.vol('det', lambda P: ell(P, (.08, .50, .24), (.10, .075, .09)), (-.05, .4, -.36), (.22, .6, .36), 240, GRIS)
    if not police:
        M.vol('paint', lambda P: U(.05, ell(P, (.17, 1.0, .05), (.28, .15, .15), rot('z', 8)), bloc(P, (.36, .90, .14), (.13, .13, .055), .03, -24)), (-.2, .7, -.3), (.6, 1.2, .3), 900)
        M.vol('paint', lambda P: bloc(P, (.80, .90, 0), (.20, .026, .095), .02, -13, lambda l: 1 - 1.9 * np.clip(l[:, 0], -.05, .2)), (.5, .78, -.14), (1.08, 1.02, .14), 260)
        M.vol('det', lambda P: bloc(P, (.60, 1.02, 0), (.085, .095, .12), .03, -20), (.46, .88, -.16), (.76, 1.16, .16), 300, NOIR); M.C.add('lensF', G.rb((.690, 1.005, .055), (.014, .070, .075), .012, 1, rot('z', -20)), w=99., mirror=True)
        M.C.add('glass', G.rb((.555, 1.285, 0), (.008, .36, .33), .004, 1, rot('z', 28)), w=99.)
        M.bx((-.62, .74, .33), (.40, .33, .19), (.36, .37, .39), r=.022, mir=True, lod=3); M.bx((-.62, .905, .33), (.41, .03, .20), NOIR, r=.01, mir=True); M.bx((-.86, 1.12, 0), (.36, .27, .42), (.36, .37, .39), r=.022, lod=3); M.bx((-.86, 1.255, 0), (.37, .03, .43), NOIR, r=.01)
        for s in (1,): M.vol('det', lambda P: np.maximum(ell(P, (.485, 1.17, .38), (.06, .085, .10)), -ell(P, (.455, 1.165, .38), (.055, .075, .092))), (.4, 1.05, -.5), (.58, 1.28, .5), 200, NOIR, lod=1)
        M.tb([(.36, .30, .20), (.44, .52, .27), (.36, .74, .22)], .013, ALU, mir=True, lod=1)
    else:
        blanc = (.78, .79, .80)
        M.vol('paint', lambda P: moins(.03, U(.06, ell(P, (.17, .98, .05), (.29, .16, .15), rot('z', 8)), bloc(P, (.42, .83, .13), (.20, .27, .10), .07, -16), bloc(P, (.62, 1.03, 0), (.14, .13, .20), .07, -28, lambda l: 1 - 1.3 * np.clip(l[:, 0], 0, .15))), ell(P, (.02, .74, .30), (.20, .22, .14))), (-.2, .5, -.36), (.85, 1.25, .36), 1500)
        M.C.add('lensF', G.rb((.765, 1.015, .065), (.03, .060, .10), .014, 1, rot('z', -30)), w=99., mirror=True); M.C.add('glass', G.rb((.555, 1.35, 0), (.008, .46, .44), .004, 1, rot('z', 30)), w=99.)
        M.bx((-.64, .70, .33), (.52, .34, .22), blanc, r=.05, mir=True, lod=3); M.bx((-.86, 1.10, 0), (.38, .28, .44), blanc, r=.05, lod=3); Sx = {'lod': M.lod}
        for s in (1, -1): G.plan(M.C, Sx, 'POLICE', s, -.64, .74, .085, (.012, .05, .40), .443, st='large', lod=1); G.rect(M.C, Sx, s, -.64, .625, .46, .030, (.012, .05, .40), .442); G.rect(M.C, Sx, s, -.64, .590, .46, .022, (.56, .018, .02), .442)
        G.plan(M.C, Sx, 'POLICE', -1, 0, 1.12, .080, (.012, .05, .40), -1.053, st='large', lod=1, axe='x'); G.rect(M.C, Sx, 1, 0, 1.03, .38, .028, (.56, .018, .02), -1.052, 'x')
        M.bx((.66, .93, .30), (.05, .05, .07), (.02, .10, .75), mir=True, r=.015); M.tb([(-.98, .9, -.2), (-.98, 1.62, -.2)], .012, NOIR, lod=1); M.C.add('det', G.rb((-.98, 1.66, -.2), (.07, .10, .07), .025, 2), (.02, .10, .75), w=99.)
        M.vol('paint', lambda P: np.maximum(np.abs(np.hypot(P[:, 0] - xf, P[:, 1] - R) - R - .040) - .008, np.maximum(np.abs(P[:, 2]) - .075, np.maximum(.02 - (P[:, 1] - R), np.abs(P[:, 0] - xf + .08) - .26))), (.40, .35, -.1), (1.1, .78, .1), 260)
    M.vol('det', lambda P: U(.04, bloc(P, (-.22, .905, 0), (.22, .04, .15), .035, 3, lambda l: 1 - 1.2 * np.clip(l[:, 0], 0, .3)), bloc(P, (-.55, .96, 0), (.16, .035, .13), .03, 6)), (-.8, .8, -.2), (.05, 1.05, .2), 420, GOM); M.bx((-.72, .93, 0), (.34, .05, .26), NOIR, r=.02)
    echap(M, A([-.30, .40, .20]), A([-.74, .52, .235] if not police else [-.80, .40, .22]), .058, ALU); M.C.add('lensR', G.rb((-.93, .88 if police else .90, 0), (.02, .035, .16), .006, 1), w=99.)
    if police: pilote(M, dy=.055, empi=(.41, 1.145, .355), veste=(.018, .026, .070), pant=(.016, .020, .045), casque=(.78, .79, .80), acc=(.70, .72, .74)); G.plan(M.C, {'lod': M.lod}, 'POLICE', -1, 0, 1.36, .075, (.80, .81, .82), -.275, st='large', lod=0, axe='x')
    else: pilote(M, dy=.055, empi=(.41, 1.145, .355), veste=(.13, .135, .12), pant=(.05, .052, .05), casque=(.62, .63, .64), acc=(.55, .40, .03))
    return dict(L=2.24, W=1.0, H=1.80, wb=1.53, wr=.33)

def scooter(M, S, maxi=True, livreur=False):
    k = 1. if maxi else .90; xf, xr, R = .78 * k, -.74 * k, (.285 if maxi else .245); roue_moto(M, xf, R, .13 if maxi else .11, 'F', R * .66); roue_moto(M, xr, R, .16 if maxi else .125, 'R', R * .64); gx, gy = .42 * k, 1.05
    top = A([xf - .22, .86, 0]); M.tb([(xf, R, .085), (xf - .08, R + .22, .085), (xf - .13, .62, .085)], .024, GRIS, mir=True, lod=2)
    # tablier avant, ligne en flèche
    M.vol('paint', lambda P: moins(.02, U(.05, bloc(P, (.55 * k, .70, 0), (.105, .30, .215), .06, 20, lambda l: 1 - .9 * np.clip(-l[:, 1] - .02, 0, .3) - 1.6 * np.clip(l[:, 0], 0, .1)), bloc(P, (.60 * k, .90, 0), (.13, .085, .20), .045, -22, lambda l: 1 - 2.6 * np.clip(l[:, 0], 0, .13))), bloc(P, (.40 * k, .62, 0), (.08, .22, .17), .03, 20)), (.25 * k, .3, -.28), (.86 * k, 1.12, .28), 1200)
    M.vol('paint', lambda P: moins(.02, U(.07, caps(P, (.02 * k, .50, .12), (-.42 * k, .655, .115), .070, .115), caps(P, (-.42 * k, .655, .115), (-.84 * k, .815, .055), .115, .052), bloc(P, (-.46 * k, .70, 0), (.30 * k, .075, .14), .05, 11), caps(P, (.30 * k, .345, .15), (-.10 * k, .40, .165), .045, .055)), ell(P, (xr, R, .02), (R + .075, R + .085, .17))), (-1.0, .25, -.28), (.46, .95, .28), 1500)
    M.vol('det', lambda P: U(.04, bloc(P, (.08 * k, .44, 0), (.34 * k, .085, .15), .04, 3), bloc(P, (-.12 * k, .56, 0), (.16, .13, .11), .05), bloc(P, (xr + .25, R + .05, -.12), (.26, .075, .06), .04, 0)), (-.75, .2, -.24), (.5, .75, .24), 620, GRIS)
    M.vol('det', lambda P: U(.05, bloc(P, (-.24 * k, .80, 0), (.25 * k, .045, .155), .04, 2, lambda l: 1 - 1.1 * np.clip(l[:, 0], 0, .3)), bloc(P, (-.62 * k, .885, 0), (.20 * k, .042, .135), .038, 9), bloc(P, (-.44 * k, .87, 0), (.03, .06, .13), .025, -20)), (-.92, .7, -.2), (.08, 1.0, .2), 520, GOM)
    M.vol('paint', lambda P: np.maximum(np.abs(np.hypot(P[:, 0] - xf, P[:, 1] - R) - R - .028) - .008, np.maximum(np.abs(P[:, 2]) - .070, np.maximum(-.02 - (P[:, 1] - R) + .10, np.abs(P[:, 0] - xf + .04) - .22))), (.3, .3, -.1), (1.15, .66, .1), 260)
    for s in (1, -1): M.C.add('lensF', G.rb((.700 * k, .905, s * .085), (.07, .036, .145), .012, 1, rot('y', s * 26) @ rot('x', s * -16)), w=99.); M.C.add('lensF', G.rb((.690 * k, .845, s * .060), (.05, .046, .070), .012, 1, rot('y', s * 26)), w=99.) if M.lod < 2 else None
    if maxi or not livreur: M.C.add('glass', G.rb((.50 * k, 1.20 if maxi else 1.13, 0), (.008, .40 if maxi else .24, .40 if maxi else .32), .004, 1, rot('z', 32)), w=99.)
    M.vol('det', lambda P: bloc(P, (gx - .01, gy - .045, 0), (.055, .045, .15), .03, -20), (gx - .1, gy - .14, -.2), (gx + .1, gy + .05, .2), 200, NOIR, lod=1); M.tb([(gx, gy - .01, .10), (gx - .01, gy, .26), (gx - .03, gy, .42)], .015, NOIR, mir=True); M.tb([(gx, gy + .01, .24), (gx + .03, gy + .15, .29)], .006, NOIR, mir=True, lod=1); M.C.add('det', G.rb((gx + .035, gy + .18, .325), (.028, .075, .13), .012, 2), NOIR, w=99., mirror=True) if M.lod < 3 else None
    echap(M, A([xr + .30, .30, .19]), A([xr - .10, .40 if maxi else .34, .215]), .062 if maxi else .05, (.10, .10, .105)); M.C.add('lensR', G.rb((-.895 * k, .820, .050), (.026, .034, .10), .010, 1, rot('y', 12)), w=99., mirror=True)
    M.tb([(-.74 * k, .76, 0), (-.86 * k, .68, 0), (-.955 * k, .56, 0)], .018, NOIR, lod=2); M.bx((-.97 * k, .52, 0), (.012, .20, .19), NOIR, a=-12)
    if livreur:
        O = (.86, .28, .02); M.bx((-.72, 1.18, 0), (.50, .50, .50), O, r=.03, lod=3); M.bx((-.72, 1.435, 0), (.51, .02, .51), NOIR); Sx = {'lod': M.lod}
        for s in (1, -1): G.plan(M.C, Sx, 'REPAS', s, -.72, 1.24, .105, (.85, .86, .87), .2535, st='large', lod=2); G.plan(M.C, Sx, 'EN ROUTE', s, -.72, 1.09, .062, (.85, .86, .87), .2535, lod=1)
        G.plan(M.C, Sx, 'REPAS', -1, 0, 1.24, .105, (.85, .86, .87), -.9735, st='large', lod=2, axe='x'); G.plan(M.C, Sx, 'EN ROUTE', -1, 0, 1.09, .062, (.85, .86, .87), -.9735, lod=1, axe='x')
        pilote(M, dx=.10, dy=-.03, scoot=True, empi=(gx - .035, gy + .005, .345), veste=(.05, .052, .058), casque=(.70, .71, .72), acc=(.62, .20, .02))
    elif maxi: pilote(M, dx=.05, dy=-.02, scoot=True, empi=(gx - .035, gy + .005, .355), casque=(.03, .031, .034), sac='sac', acc=(.30, .31, .32))
    else: pilote(M, dx=.08, dy=-.03, scoot=True, empi=(gx - .035, gy + .005, .345), veste=(.03, .045, .085), pant=(.045, .058, .095), casque=(.72, .73, .74), acc=None)
    return dict(L=2.18 if maxi else 1.98, W=.82, H=1.66, wb=1.52 * k, wr=R)

MODELS = {'m_road': roadster, 'm_trail': trail, 'm_police': lambda M, S: trail(M, S, True), 'm_maxi': scooter, 'm_scoot': lambda M, S: scooter(M, S, False), 'm_livreur': lambda M, S: scooter(M, S, False, True)}
def make(name, out, levels):
    res = []
    for lv, sfx, ratio in ((1, '', 1.), (2, '_far', .5), (3, '_ufar', .22)):
        if str(lv) not in levels: continue
        M = Moto(lv); inf = MODELS[name](M, {'lod': lv}); f = f'{out}/{name}{sfx}.glb'; n = M.C.export(f, 1, 1., lv); res.append((sfx, n, os.path.getsize(f) // 1024))
    print(name, res, inf)

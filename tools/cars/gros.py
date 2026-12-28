# Bus, tracteurs, remorques, camions porteurs — dessins originaux, sans marque
import numpy as np, os
from carkit import *
from body import *
import livrees as V
import cars as K
DK, GR, AL = (.012, .012, .014), (.30, .31, .325), (.42, .43, .45); JADE = (.045, .36, .28); BLC = (.80, .81, .82); NOIR = (.016, .016, .018); AMB = (.75, .20, .01)
rb = lambda c, s, r=.02, n=2, R=None, t=None: outw(rbox(c, s, r, n, R, t))
side = lambda m: m.N[:, 2] - .5; fr = lambda m: m.N[:, 0] - .5; re = lambda m: -m.N[:, 0] - .5
R4 = lambda a, b, c, d: [(a, c), (b, c), (b, d), (a, d)]

def surface(S, NV=260):
    """caisse : niveaux (y, retrait latéral, x avant, x arrière, netteté) + pavillon bombé"""
    hw = S['hw']; pf, pr = S.get('pf', (5, 5)), S.get('pr', (6, 6)); S['levels'] = [('l%d' % i, q[2], q[3], hw - q[1], q[0], q[0], q[0], pf, pr, q[4]) for i, q in enumerate(S['niv'])]
    y1 = S['toit_y']; S.setdefault('crown', .04); S['roofy'] = lambda x: np.full(np.shape(x), y1, float); S['roofline'] = (S['niv'][-1][2] - .4, S['niv'][-1][3] + .4); S['ref'] = min(3, len(S['niv']) - 1); S.setdefault('bow', 0.); S['bowg'] = 0
    m = body_surface(S, NV if S['lod'] < 2 else 150); m.lod = S['lod']; m.yinv = m.xinv = lambda v: v; m.ks = 1.; return m

def finir(C, m, S, ZM, prof=.55):
    """passages de roue, retours de tôle, export des zones"""
    wr, ga = S['wr'], S.get('garde', .07)
    for a in S['ax']: zone(m, 'sideA', lambda Q: np.where(Q[:, 1] > wr, wr + ga - np.hypot(Q[:, 0] - a, Q[:, 1] - wr), wr + ga - np.abs(Q[:, 0] - a)), 9, only=range(0, 40), mask=lambda m: m.P[:, 2] - prof)
    m.drop(9); hem(m, S, wr + ga, prof - .05, S.get('zhem', 2), 16); recess(m, 3, .012, 3)
    base = {0: ('paint', None), 1: ('glass', None), 2: ('det', K.K2), 3: ('det', (.006, .006, .007)), 4: ('glass', None), 5: ('lensF', None), 6: ('lensR', None), 7: ('det', (.008, .008, .009)), 8: ('bright', None), 10: ('det', NOIR), 14: ('det', DK), 15: ('bright', None), 16: ('det', DK), 23: ('paint', None), 24: ('paint', None), 13: ('glass', None)}; base.update(ZM)
    if S['lod'] >= 3: base[4] = ('lensF', None)
    for z, (mat, col) in base.items():
        f = m.F[m.R == z]
        if len(f): C.add(mat, (m.P, m.N, f), col, w=0, mirror=True)
    for a in S['ax']:
        R = wr + ga; t = np.linspace(.02, np.pi - .02, 20); p = np.stack([a + R * np.cos(t), wr + R * np.sin(t)], 1); zz = prof - .05; q = np.vstack([[a, wr, zz], np.c_[p, np.full(len(p), zz)]]); n = face(smooth(q, np.array([[0, i, i + 1] for i in range(1, len(p))]), 60), 2); C.add('det', n, DK, mirror=True, lod=1)

def roues(C, S, axes, R, hw, jumele=(), rim=None):
    """roues de poids lourd : pneu, voile d'acier ajouré, moyeu ; `jumele` : essieux à roues jumelées"""
    lod = S['lod']; sg = (44, 28, 16, 10)[lod]; rr = rim or R * .575; k = 0
    for i, ax in enumerate(axes):
        dbl = ax in jumele; w = S.get('lw', .30) * (1.95 if dbl else 1); h = w / 2
        tp = [(rr, -h + .01), (rr + .03, -h), (R - .07, -h), (R - .015, -h + .02), (R, -h + .05), (R, h - .05), (R - .015, h - .02), (R - .07, h), (rr + .03, h), (rr, h - .01)]
        if lod >= 2: tp = [tp[1], tp[3], tp[6], tp[8], tp[9]]
        tire = revolve(tp, sg, crease=40); d0 = h - (.16 if dbl else .035)
        disc = face(revolve([(rr + .004, h - .006), (rr - .012, h - .004), (rr - .03, h - .03), (rr * .86, d0 - .02), (rr * .62, d0 - (.0 if dbl else .01)), (rr * .50, d0 + (.02 if dbl else .0)), (rr * .46, d0 + (.07 if dbl else .03)), (rr * .30, d0 + (.10 if dbl else .05)), (.001, d0 + (.105 if dbl else .055))][:: 1 if lod < 2 else 2], sg, crease=28), 2)
        ext = []
        if lod < 2:
            for a in np.linspace(0, 2 * np.pi, 10, endpoint=False): c, s = np.cos(a), np.sin(a); q = face(revolve([(.001, 0), (rr * .085, 0)], 8), 2); ext.append(('tire', (q[0] + [c * rr * .74, s * rr * .74, d0 - .004], q[1], q[2])))
            if lod == 0:
                for a in np.linspace(.3, 2 * np.pi + .3, 10, endpoint=False): c, s = np.cos(a), np.sin(a); ext.append(('rim', rb((c * rr * .40, s * rr * .40, d0 + (.085 if dbl else .045)), (.024, .024, .03), .006, 1)))
        for s in (1, -1):
            c = np.array([ax, R, s * (hw - .03 - h)]); q = np.array([1, 1, s]); k += 1; nm = 'Wheel%02d%s' % (i, 'R' if s > 0 else 'L')
            for mat, p in [('tire', tire), ('rim', disc)] + ext: C.add(mat, (p[0] * q + c, p[1] * q, p[2] if s > 0 else p[2][:, ::-1]), None, wheel=nm, w=99.)

def plan(C, S, txt, s, x, y, h, col, z, lod=2, st='étroit', f=None, box=None, axe='z', **k):
    """motif ou texte sur un panneau plan : axe z (flanc, s = ±1) ou x (arrière s = −1, avant s = +1)"""
    if S['lod'] > lod: return
    if f is None:
        d, w, H, pad = V.champ(txt, st); f = lambda u, v: map_c(d, (.5 - v / h) * H + pad, (u / h + w / 2) * H + pad) * h; box = (w * h / 2, h / 2)
    nu = max(3, int(box[0] * 2 / (h * .035 if txt else .05))); nv = max(3, int(box[1] * 2 / (h * .035 if txt else .05))); nu, nv = min(nu, 420), min(nv, 90); U, W = np.meshgrid(np.linspace(-box[0] - .02, box[0] + .02, nu), np.linspace(-box[1] - .02, box[1] + .02, nv), indexing='ij'); u, v = U.ravel(), W.ravel()
    if axe == 'z': P = np.stack([x + s * u, y + v, np.full(len(u), z * s)], 1); n = [0, 0, s]
    else: P = np.stack([np.full(len(u), z), y + v, x - s * u], 1); n = [s, 0, 0]
    m = Mesh(P, grid_faces(nu, nv)); m.N = np.tile(np.array(n, float), (len(P), 1)); m.split(f(u, v), 1); F = m.F[m.R == 1]
    if not len(F): return
    F = simplify(m.P, m.N, F, int(np.clip(900 * box[0], 60, 900) * (1.2, 1, .3, .1)[S['lod']]), wn=0., err=.02); g = np.cross(m.P[F[0, 1]] - m.P[F[0, 0]], m.P[F[0, 2]] - m.P[F[0, 0]]); C.add('det' if not isinstance(col, str) else col, (m.P, m.N, F if g @ m.N[0] > 0 else F[:, ::-1]), None if isinstance(col, str) else col, w=99., lod=lod)
from scipy.ndimage import map_coordinates
map_c = lambda d, Y, X: map_coordinates(d, [Y, X], order=1, cval=-1)
def rect(C, S, s, x, y, w, h, col, z, axe='z', lod=2, r=.0, mat='det'):
    """aplat rectangulaire"""
    t = .004; c = (x, y, z * s) if axe == 'z' else (z, y, x); C.add(mat, rb(c, (w, h, t) if axe == 'z' else (t, h, w), .001, 1), col if mat == 'det' else None, lod=lod)

# ---------------------------------------------------------------- BUS
def bus(S, nuit=False):
    S.update(hw=1.275, wr=.48, ax=(3.30, -2.60), xm=5.55, xn=-5.65, pf=(4.6, 3.6), pr=(6, 6), toit_y=2.93, crown=.05, garde=.085,
             niv=[(.30, .10, 5.86, -5.92, 2), (.36, .02, 5.97, -5.99, 1), (.90, 0, 6.0, -6.0, 1), (1.6, 0, 6.0, -6.0, 1), (2.30, .015, 5.955, -5.985, 1), (2.62, .035, 5.90, -5.965, 1), (2.80, .085, 5.84, -5.93, 2), (2.90, .22, 5.70, -5.82, 1)])
    m = surface(S, 300); C = Car(); J = (.10, .30, .55) if nuit else JADE; GS = (.035, .045, .11) if nuit else GR; col = {18: ('det', J), 19: ('det', GS), 20: ('det', BLC if not nuit else (.05, .07, .20)), 21: ('det', AMB)}
    y0, y1 = 1.14, 2.56
    zone(m, 'sideA', lambda Q: Q[:, 1] - 2.58, 18, mask=lambda m: np.minimum(2.845 - m.P[:, 1], .5 + 0 * m.P[:, 0]))                 # filet haut
    zone(m, 'sideA', lambda Q: .86 - Q[:, 1], 19); zone(m, 'sideA', lambda Q: .44 - Q[:, 1], 2, only=(19,))
    # flancs vitrés
    zone(m, 'sideA', R4(-5.62, 5.30, y0, y1), 10, r=.03, mask=side); B = [5.24, 3.92, 2.46, 1.0, -.46, -1.92, -3.38, -4.72]
    for a, b in zip(B[:-1], B[1:]):
        zone(m, 'sideA', R4(b + .035, a - .035, y0 + .05, y1 - .06), 1, only=(10,), r=.05, mask=side)
        if a < 4: zone(m, 'sideA', lambda Q: np.minimum(.010 - np.abs(Q[:, 1] - 2.16), np.minimum(Q[:, 0] - b - .035, a - .035 - Q[:, 0])), 10, only=(1,), mask=side)
    zone(m, 'sideA', R4(-5.52, -4.80, 1.2, 2.46), 7, only=(10,), r=.03, mask=side)
    for i in range(15): zone(m, 'sideA', lambda Q, y=1.25 + i * .083: np.minimum(.022 - np.abs(Q[:, 1] - y), .5 - 0 * Q[:, 0]), 14, only=(7,), mask=side)
    for x in (-3.55, -3.95, -4.35, -4.75, -5.15): zone(m, 'sideA', R4(x - .15, x + .15, .52, .80), 7, only=(19,), r=.02, mask=side)
    line([(-5.6, .86), (5.3, .86)], 'sideA', .008, m, 3, only=(0, 19), mask=side)
    for x in (4.9, 1.75, .4, -1.2, -3.35, -5.4): line([(x, .44), (x, 1.13)], 'sideA', .007, m, 3, only=(0, 19), mask=side)
    # face avant : pare-brise bombé, girouette, optiques
    zone(m, 'zy', [(-1, .98), (1.17, .98), (1.15, 2.845), (-1, 2.845)], 10, only=(0, 18, 19), r=.06, mask=fr); zone(m, 'zy', [(-1, 1.02), (1.13, 1.02), (1.11, 2.46), (-1, 2.46)], 1, only=(10,), r=.06, mask=fr); zone(m, 'zy', lambda Q: np.minimum(.012 - np.abs(Q[:, 0]), 2.46 - Q[:, 1]), 10, only=(1,), mask=fr)
    zone(m, 'zy', [(.60, .60), (.62, .80), (1.08, .83), (1.12, .74), (1.08, .60)], 4, only=(19, 0), r=.04, mask=lambda m: m.N[:, 0] - .3)
    for z, r in ((.72, .062), (.88, .062)): zone(m, 'zy', lambda Q: r - np.hypot(Q[:, 0] - z, Q[:, 1] - .705), 15, only=(4,), mask=fr); zone(m, 'zy', lambda Q: r - .018 - np.hypot(Q[:, 0] - z, Q[:, 1] - .705), 5, only=(15,), mask=fr)
    zone(m, 'zy', lambda Q: np.minimum(.010 - np.abs(Q[:, 1] - .795), np.minimum(Q[:, 0] - .64, 1.05 - Q[:, 0])), 5, only=(4,), mask=lambda m: m.N[:, 0] - .3)
    zone(m, 'zy', [(-1, .56), (.50, .56), (.50, .66), (-1, .66)], 7, only=(19,), r=.03, mask=fr)
    # face arrière : lunette, capot moteur, feux ronds
    zone(m, 'zy', R4(-1, 1.0, 2.08, 2.80), 10, only=(0, 18), r=.05, mask=re); zone(m, 'zy', R4(-1, .95, 2.13, 2.75), 1, only=(10,), r=.05, mask=re); zone(m, 'zy', lambda Q: np.minimum(Q[:, 0] - 1.0, Q[:, 1] - 2.02), 18, only=(0,), mask=re)
    zone(m, 'zy', R4(-1, 1.04, .92, 1.96), 23, only=(0, 19), r=.05, mask=re); recess(m, 23, .012, 24)
    for i in range(4): zone(m, 'zy', lambda Q, y=1.70 + i * .055: np.minimum(.015 - np.abs(Q[:, 1] - y), np.minimum(Q[:, 0] - .52, .94 - Q[:, 0])), 7, only=(23,), mask=re)
    for z, k in ((1.03, 21), (.885, 6), (.74, 6), (.595, 15)): zone(m, 'zy', lambda Q: .060 - np.hypot(Q[:, 0] - z, Q[:, 1] - .70), 10, only=(19,), mask=re); zone(m, 'zy', lambda Q: .050 - np.hypot(Q[:, 0] - z, Q[:, 1] - .70), k, only=(10,), mask=re)
    recess(m, 1, .004, 10); recess(m, 7, .02, 7); recess(m, 4, .008, 10); finir(C, m, S, col, .72); Z = (0, 10, 18, 19, 23)
    # portes à droite : cadre noir et vantaux vitrés
    for x in (4.58, .27, -4.05) if not S.get('x') else ():
        V.decal(C, S, m, 'cote', lambda u, v: sd_poly(np.stack([u, v], 1), R4(-.66, .66, -1.08, 1.08), .04), (x, 1.44, .66, 1.08), NOIR, 1., zones=(0, 1, 2, 10, 14, 19, 3, 7), up=.006, cotes=(1,), lod=3)
        for d in (-.32, .32): V.decal(C, S, m, 'cote', lambda u, v: sd_poly(np.stack([u, v], 1), R4(-.27, .27, -.98, .98), .06), (x + d, 1.46, .27, .98), 'glass', 1., zones=(0, 1, 2, 10, 14, 19, 3, 7), up=.010, cotes=(1,), lod=3)
    # affichage, numéros, publicité
    led = 'lensF'; V.texte(C, S, m, 'avant', 'N52' if nuit else 'PC3', .74, 2.655, .19, led, zones=(10,), st='large', cote1=True); V.texte(C, S, m, 'avant', 'GARE DE LYON' if nuit else 'PTE MAILLOT', -.22, 2.655, .15, led, zones=(10,)); V.texte(C, S, m, 'arriere', 'N52' if nuit else 'PC3', .62, 2.63, .17, led, zones=(1, 10), st='large')
    V.texte(C, S, m, 'cote', 'N52' if nuit else 'PC3', 3.18, 2.33, .16, led, zones=(1, 10), cotes=(1,), st='large')
    V.texte(C, S, m, 'cote', '4207', -5.15, 2.70, .10, BLC, zones=(18,), lod=1); V.texte(C, S, m, 'arriere', '4207', -.80, 2.00, .08, NOIR, zones=(0, 18), lod=1)
    V.decal(C, S, m, 'arriere', lambda u, v: .115 - np.hypot(u, v), (-.86, 1.10, .115, .115), BLC, .3, zones=(23,), lod=1); V.texte(C, S, m, 'arriere', '70', -.86, 1.10, .11, NOIR, zones=(23,), lod=1, up=.006, st='large')
    V.decal(C, S, m, 'arriere', lambda u, v: sd_poly(np.stack([u, v], 1), R4(-.60, .60, -.36, .36), .01), (-.02, 1.44, .60, .36), (.02, .035, .13), .5, zones=(23,)); V.decal(C, S, m, 'arriere', lambda u, v: .13 - np.hypot(u, v), (-.40, 1.52, .13, .13), (.85, .62, .12), .3, zones=(23,), up=.006); V.texte(C, S, m, 'arriere', 'PARIS', .16, 1.53, .17, BLC, zones=(23,), up=.006, st='large'); V.texte(C, S, m, 'arriere', 'AU PETIT MATIN', .10, 1.24, .10, (.85, .62, .12), zones=(23,), up=.006)
    if not nuit:
        V.decal(C, S, m, 'cote', lambda u, v: sd_poly(np.stack([u, v], 1), R4(-1.15, 1.15, -.27, .27), .01), (-.95, .835, 1.15, .27), (.72, .16, .03), .5, zones=(0, 3, 19), cotes=(-1,), up=.006); V.texte(C, S, m, 'cote', 'LE CINEMA EN PLEIN AIR', -.95, .87, .16, BLC, zones=(0, 3, 19), cotes=(-1,), up=.011); V.texte(C, S, m, 'cote', 'TOUT L\'ETE SUR LES QUAIS', -.95, .69, .09, (.95, .72, .25), zones=(0, 3, 19), cotes=(-1,), up=.011, lod=1)
    # toit, rétroviseurs, essuie-glaces, bouclier
    for x, l in ((1.6, 2.6), (-3.0, 2.9)): C.add('paint' if nuit else 'det', rb((x, 3.02, 0), (l, .20, 1.75), .07, 3), None if nuit else (.62, .63, .64))
    for s in (1, -1): C.add('det', tube([(5.70, 2.74, s * 1.10), (6.02, 2.78, s * 1.20), (6.22, 2.66, s * 1.30), (6.24, 2.40, s * 1.33)], .024, 6), NOIR, lod=2); C.add('det', rb((6.22, 2.20, s * 1.34), (.10, .42, .24), .045, 3), NOIR); C.add('bright', rb((6.165, 2.20, s * 1.34), (.01, .36, .19), .004, 1), lod=2)
    for z in (-.95, .15): C.add('det', tube([(6.03, 1.05, z), (6.03, 1.12, z + .40), (6.025, 1.16, z + .85)], .010, 5), NOIR, lod=1)
    C.add('det', rb((0, .40, 0), (10.8, .12, 1.9), .03, 1), DK, lod=2); roues(C, S, S['ax'], .48, 1.275, jumele=(-2.60,)); return C, dict(L=12.0, W=2.55, H=3.12, wb=5.9, wr=.48, plateR=.66, plateF=.47)

# ---------------------------------------------------------------- CABINES
def cabine(C, S, X0, k=1., prof=2.28, couleur=None, xa=1.42, basse=False):
    """cabine avancée : pare-brise vertical, calandre à lames, optiques basses en équerre ; k = échelle verticale"""
    Y = lambda y: .42 + (y - .42) * k; h2 = [3.10, 3.52, 3.74]; T = dict(S, hw=1.24 if k > .9 else 1.14, wr=S['wr'], ax=(X0 - xa,), xm=X0 - .42, xn=X0 - prof + .20, pf=(3.6, 3.2), pr=(8, 8), toit_y=Y(3.78), crown=.05, garde=.10)
    T['niv'] = [(Y(.42), .06, X0 - .06, X0 - prof, 2), (Y(.50), .0, X0, X0 - prof, 1), (Y(1.05), 0, X0 + .012, X0 - prof, 1), (Y(1.7), 0, X0, X0 - prof, 1), (Y(2.1), .008, X0 - .02, X0 - prof, 1), (Y(2.7), .02, X0 - .11, X0 - prof, 1), (Y(3.12), .045, X0 - .20, X0 - prof, 1), (Y(3.50), .085, X0 - .36, X0 - prof + .02, 1), (Y(3.70), .16, X0 - .55, X0 - prof + .08, 1)]
    m = surface(T, 260); hw = T['hw']; f = hw / 1.24
    # pare-brise et vitres
    zone(m, 'zy', [(-1, Y(1.98)), (1.13 * f, Y(1.98)), (1.10 * f, Y(3.12)), (-1, Y(3.16))], 10, r=.05, mask=fr); zone(m, 'zy', [(-1, Y(2.03)), (1.09 * f, Y(2.03)), (1.06 * f, Y(3.07)), (-1, Y(3.11))], 1, only=(10,), r=.05, mask=fr)
    D = [(X0 - .30, Y(2.02)), (X0 - .37, Y(2.98)), (X0 - 1.28, Y(2.98)), (X0 - 1.32, Y(2.30)), (X0 - .95, Y(2.12)), (X0 - .75, Y(2.00))]; zone(m, 'sideA', D, 10, r=.05, mask=side); zone(m, 'sideA', lambda Q: sd_poly(Q, D, .05) - .03, 1, only=(10,), mask=side)
    # calandre, marche-pied, bouclier, optiques
    G = [(-1, Y(1.02)), (.74 * f, Y(1.02)), (.80 * f, Y(1.45)), (.74 * f, Y(1.86)), (-1, Y(1.86))]; zone(m, 'zy', G, 7, r=.05, mask=fr)
    for i in range(6): zone(m, 'zy', lambda Q, y=Y(1.10 + i * .135): np.minimum(.040 * k - np.abs(Q[:, 1] - y), 1.), 14 if i != 5 else 15, only=(7,), mask=fr)
    zone(m, 'sideA', lambda Q: Y(.93) - Q[:, 1], 2); P = [(.60 * f, Y(.60)), (.60 * f, Y(.80)), (.86 * f, Y(.86)), (1.06 * f, Y(1.10)), (1.17 * f, Y(1.12)), (1.17 * f, Y(.66)), (1.10 * f, Y(.60))]; zone(m, 'zy', P, 4, only=(0, 2), r=.03, mask=lambda m: m.N[:, 0] - .25)
    zone(m, 'zy', lambda Q: np.minimum(.013 - np.abs(sd_poly(Q, P, .03) - .024), np.maximum(Q[:, 1] - Y(.80), Q[:, 0] - 1.02 * f)), 5, only=(4,), mask=lambda m: m.N[:, 0] - .25)
    for z in (.70, .85): zone(m, 'zy', lambda Q: sd_poly(Q, R4(z * f - .055, z * f + .055, Y(.65), Y(.76)), .012), 15, only=(4,), mask=fr); zone(m, 'zy', lambda Q: sd_poly(Q, R4(z * f - .040, z * f + .040, Y(.665), Y(.745)), .010), 5, only=(15,), mask=fr)
    zone(m, 'zy', R4(-1, .50 * f, Y(.56), Y(.84)), 7, only=(2,), r=.04, mask=fr)
    for y in (.62, .70, .78): zone(m, 'zy', lambda Q: .018 - np.abs(Q[:, 1] - Y(y)), 14, only=(7,), mask=fr)
    x1 = X0 - xa + T['wr'] + .12; 
    for y in (.60, .86): zone(m, 'sideA', R4(x1 + .02, X0 - .32, Y(y) - .05, Y(y) + .07), 7, only=(0, 2), r=.02, mask=side)
    sd = lambda m: m.N[:, 2] - .5; line([(X0 - .26, Y(.95)), (X0 - .28, Y(1.95)), (X0 - .36, Y(3.05)), (X0 - 1.34, Y(3.05)), (X0 - 1.38, Y(2.2)), (X0 - 1.38, Y(1.25))], 'sideA', .008, m, 3, mask=sd); line([(-1, Y(1.93)), (1.1 * f, Y(1.93))], 'zy', .008, m, 3, mask=fr)
    recess(m, 1, .005, 10); recess(m, 7, .05, 7); recess(m, 14, .015, 7); recess(m, 15, .004, 7); recess(m, 4, .015, 10)
    c = {0: ('det', couleur)} if couleur else {}; finir(C, m, T, c, .60)
    yp = Y(1.90); zh = hw + .012; C.add('det', rb((X0 - 1.16, yp, zh), (.20, .045, .03), .012, 2), NOIR, mirror=True, lod=2)
    # rétroviseurs, visière, feux de gabarit, avertisseurs
    C.add('det', rb((X0 - .16, Y(2.62), hw + .22), (.13, .62 * k, .24), .05, 3), NOIR, mirror=True); C.add('bright', rb((X0 - .23, Y(2.62), hw + .22), (.008, .54 * k, .19), .003, 1), mirror=True, lod=2)
    for y in (2.90, 2.36): C.add('det', rb((X0 - .22, Y(y), hw + .09), (.05, .04, .26), .012, 1), NOIR, mirror=True, lod=1)
    C.add('glass', rb((X0 - .13, Y(3.24), 0), (.26, .17 * k, 1.95 * f), .03, 2, rot('z', -28)), lod=2)
    for z in (-.8, -.27, .27, .8): C.add('lensF', rb((X0 - .33, Y(3.50), z * f), (.05, .035, .11), .012, 1), lod=1)
    for z in (-.85, 0.05): C.add('det', tube([(X0 + .01, Y(2.02), z), (X0 - .005, Y(2.09), z + .35), (X0 - .02, Y(2.13), z + .72)], .010, 5), NOIR, lod=1)
    return m, T, Y

def chassis(C, xa, xb, y=.92, w=.86):
    for s in (1, -1): C.add('det', rb(((xa + xb) / 2, y, s * w / 2), (abs(xa - xb), .24, .075), .012, 1), (.035, .036, .04), lod=2)
    for x in np.linspace(xa, xb, 7)[1:-1]: C.add('det', rb((x, y, 0), (.10, .16, w), .012, 1), (.035, .036, .04), lod=1)

def tracteur(C, S, X0, paint=True):
    cabine(C, S, X0); chassis(C, X0 - .6, X0 - 5.9); S0 = (.035, .036, .04)
    t = lambda P: np.stack([P[:, 0], P[:, 1] * np.where(P[:, 1] > 0, .25 + .75 * np.clip((.95 - P[:, 0]) / 1.5, 0, 1), 1), P[:, 2] * (1 - .10 * np.clip(P[:, 1] / .4, 0, 1))], 1); C.add('paint', rb((X0 - 1.42, 3.86, 0), (1.62, .56, 2.16), .12, 4, None, t))    # déflecteur
    for s in (1, -1): C.add('paint', rb((X0 - 2.42, 2.35, s * 1.20), (.34, 2.6, .05), .02, 2)); C.add('bright', face_x(revolve([(.001, -.55), (.29, -.55), (.31, -.52), (.31, .52), (.29, .55), (.001, .55)], 22, crease=40), (X0 - 3.15, .74, s * .96))); C.add('paint', rb((X0 - 2.62, .62, s * 1.18), (.55, .52, .06), .02, 2)); C.add('paint', rb((X0 - 4.02, .62, s * 1.20), (.42, .52, .05), .02, 2))
    for s in (1, -1): a = np.linspace(.15, np.pi - .15, 12); p = [(X0 - 5.1 + .60 * np.cos(q), .50 + .60 * np.sin(q)) for q in a]; P = np.array([[x, y, z] for x, y in p for z in (s * .66, s * 1.25)]); C.add('det', outw(smooth(P, grid_faces(12, 2), 60), np.array([X0 - 5.1, .5, s])), S0, lod=2)
    C.add('det', face_y(revolve([(.001, .05), (.46, .05), (.48, 0), (.48, -.05)], 20), (X0 - 5.0, 1.10, 0)), S0, lod=1)
def face_x(q, c): R = rot('y', 90); return outw((q[0] @ R.T + c, q[1] @ R.T, q[2]))
def face_y(q, c): R = rot('x', -90); return outw((q[0] @ R.T + c, q[1] @ R.T, q[2]))

def feux_ar(C, x, y, z, w=.40):
    """bloc de feux rectangulaire : rouge, orange, blanc"""
    C.add('det', rb((x + .06, y, 0), (.07, .10, 2 * z + w * .6), .015, 1), DK, lod=2)
    for s in (1, -1):
        C.add('det', rb((x + .03, y, s * z), (.08, .17, w + .03), .02, 1), NOIR, lod=2); C.add('lensR', rb((x - .012, y, s * (z + w * .22)), (.012, .13, w * .50), .005, 1)); C.add('det', rb((x - .012, y, s * (z - w * .14)), (.012, .13, w * .18), .005, 1), AMB, lod=2); C.add('det', rb((x - .012, y, s * (z - w * .36)), (.012, .13, w * .18), .005, 1), BLC, lod=2)

def trains(C, x0, x1, y0=.45, n=2, z=1.20, col=AL):
    """barres anti-encastrement latérales"""
    for i in range(n):
        for s in (1, -1): C.add('det', rb(((x0 + x1) / 2, y0 + i * .30, s * z), (abs(x1 - x0), .11, .03), .010, 1), col, lod=2)
    for x in np.linspace(min(x0, x1) + .15, max(x0, x1) - .15, 4):
        for s in (1, -1): C.add('det', rb((x, y0 + .35, s * (z - .04)), (.05, .85, .04), .008, 1), DK, lod=1)

def caisse(C, S, xa, xb, y0, y1, w, col, genre='bache', bandes=None, portes=True, mat='det'):
    """caisse de remorque ou de porteur ; xa avant, xb arrière"""
    L = xa - xb; cx = (xa + xb) / 2; hy = (y0 + y1) / 2; H = y1 - y0; lod = S['lod']
    if genre == 'bache':
        nx = (int(L / .11), int(L / .16), 2, 2)[lod]; x = np.linspace(xb + .06, xa - .06, nx); ys = np.array([y0 + .10, y0 + .30, hy, y1 - .14]); A = np.array([.006, .014, .010, .003])
        for s in (1, -1): P = np.array([[a, b, s * (w / 2 - .012 + (k * np.sin(a * 11.0 + .6 * np.sin(a * 3.1)) if lod < 2 else 0))] for a in x for b, k in zip(ys, A)]); C.add(mat, face(smooth(P, grid_faces(nx, 4), 70), 2, s), col, w=99.)
        if lod < 2:
            for a in np.arange(xb + .35, xa - .2, .62):
                for s in (1, -1): C.add('det', rb((a, y0 + .19, s * (w / 2 + .004)), (.045, .30, .010), .003, 1), NOIR, lod=1)
        C.add('det', rb((cx, y1 - .02, 0), (L - .04, .05, w - .06), .01, 1), (.62, .63, .64))
    else: C.add(mat, rb((cx, hy, 0), (L, H, w), .035, 3), col)
    for s in (1, -1):
        C.add('det', rb((cx, y0 + .05, s * w / 2), (L, .12, .03), .010, 1), AL); C.add('det', rb((cx, y1 - .05, s * (w / 2 - .004)), (L, .10, .03), .010, 1), AL)
        for x in (xa - .03, xb + .03): C.add('det', rb((x, hy, s * (w / 2 - .006)), (.075, H, .03), .010, 1), AL, lod=2)
        C.add('det', rb((cx, y0 + .125, s * (w / 2 + .012)), (L - .3, .022, .004), .001, 1), (.62, .02, .02), lod=1)
    if portes:
        for s in (1, -1):
            C.add('det', rb((xb - .008, hy, s * w * .245), (.03, H - .16, w * .47), .010, 1), (.66, .67, .68) if col[0] > .3 or mat == 'paint' else col, lod=3)
            for z in (.16, .40): C.add('bright', tube([(xb - .045, y0 + .10, s * w * z), (xb - .045, y1 - .10, s * w * z)], .014, 6), lod=1); C.add('det', rb((xb - .055, y0 + H * .34, s * w * (z - .03)), (.02, .035, .24), .008, 1), AL, lod=1)
            for y in np.linspace(y0 + .3, y1 - .3, 4): C.add('det', rb((xb - .03, y, s * (w / 2 - .05)), (.03, .07, .10), .008, 1), AL, lod=1)
            for a, b in (((xb - .026, hy, s * (w / 2 - .035)), (.004, H - .3, .035)), ((xb - .026, y1 - .13, s * w * .24), (.004, .035, w * .42))): C.add('det', rb(a, b, .001, 1), (.70, .02, .02), lod=1)

def semi(S, genre):
    L = {'citerne': 14.6}.get(genre, 16.5); X0 = L / 2; xr = -L / 2; S.update(wr=.50, lw=.31); C = Car(); tracteur(C, S, X0); xa = X0 - 2.80; axT = [xr + 1.75, xr + 3.06, xr + 4.37]; H = 4.0
    chassis(C, xa - .8, xr + .1, 1.02, 1.05)
    if genre in ('bache', 'frigo'):
        col = (.05, .10, .28) if genre == 'bache' else (.78, .79, .80); caisse(C, S, xa, xr + .02, 1.18, 3.98, 2.55, col, 'bache' if genre == 'bache' else 'lisse'); z = 1.297 if genre == 'bache' else 1.279
        for s in (1, -1):
            if genre == 'bache': plan(C, S, 'TRANSPORTS MERIDIENNE', s, (xa + xr) / 2, 2.82, .52, BLC, z, st='large'); plan(C, S, 'PARIS - LYON - MARSEILLE - TURIN', s, (xa + xr) / 2, 2.14, .24, (.85, .55, .06), z)
            else: rect(C, S, s, (xa + xr) / 2, 2.05, 13.0, .42, (.02, .20, .48), 1.279); rect(C, S, s, (xa + xr) / 2, 1.77, 13.0, .07, (.10, .42, .20), 1.279); plan(C, S, 'PRODUITS FRAIS', s, (xa + xr) / 2 + 1.2, 2.98, .62, (.02, .20, .48), 1.281, st='large'); plan(C, S, 'LIVRAISON TOUTES LES NUITS A RUNGIS', s, (xa + xr) / 2 + 1.2, 2.05, .22, BLC, 1.285)
        if genre == 'frigo': C.add('det', rb((xa + .20, 3.02, 0), (.40, 1.65, 2.0), .10, 3), (.72, .73, .74)); C.add('det', rb((xa + .41, 3.15, 0), (.02, .95, 1.5), .01, 1), NOIR, lod=2)
        plan(C, S, 'MERIDIENNE' if genre == 'bache' else 'FRAIS', -1, 0, 3.0, .24, (.05, .10, .28) if genre == 'bache' else (.02, .20, .48), xr - .012, st='large', axe='x')
    elif genre == 'citerne':
        xs = np.linspace(0, 1, 14); La = xa - xr - .35; prof = [(.001, 0)] + [(1.0 * np.sin(q), .28 * (1 - np.cos(q))) for q in np.linspace(.25, np.pi / 2, 7)] + [(1.0, La * f) for f in (.33, .335, .34, .66, .665, .67)] + [(1.0 * np.cos(q), La - .28 + .28 * np.sin(q)) for q in np.linspace(0, np.pi / 2 - .25, 7)] + [(.001, La)]
        prof = [(r * (1.012 if .33 < z / La < .345 or .655 < z / La < .675 else 1), z) for r, z in prof]; P, N, F = revolve(prof, (40, 32, 18, 12)[S['lod']], crease=35); R = rot('y', 90); q = P @ R.T * [1, 1.0, 1.24] + [xr + .20, 2.28, 0]; n = N @ R.T / [1, 1, 1.24]; n /= np.linalg.norm(n, axis=1)[:, None]; C.add('bright', outw((q, n, F)), w=99.)
        C.add('det', rb(((xa + xr) / 2, 3.32, 0), (La - 1.0, .05, .70), .01, 1), AL); 
        for x in np.linspace(xr + 2, xa - 2, 4): C.add('det', face_y(revolve([(.001, .12), (.24, .12), (.26, .08), (.26, 0)], 16), (x, 3.32, 0)), AL, lod=2)
        for s in (1, -1): C.add('det', tube([(xr + .8, 3.42, s * .42), (xr + 1.0, 3.66, s * .42), (xa - 1.0, 3.66, s * .42), (xa - .8, 3.42, s * .42)], .018, 5), AL, lod=1); C.add('det', rb((xr + 6.4, 1.05, s * 1.08), (1.9, .55, .34), .03, 2), (.60, .61, .62), lod=2); rect(C, S, s, xr + 5.0, 1.12, .42, .30, AMB, 1.262); plan(C, S, '1203', s, xr + 5.0, 1.06, .10, NOIR, 1.268, lod=1)
        rect(C, S, 1, .0, 1.62, .42, .30, AMB, xr + .10, 'x'); plan(C, S, '33', -1, 0, 1.68, .10, NOIR, xr + .094, lod=1, axe='x'); C.add('det', rb((xr + .12, 1.25, 0), (.12, .30, 2.4), .03, 2), DK)
    elif genre == 'autos':
        for y, xb1 in ((1.02, xr + .1), (2.52, xr + .5)):
            for s in (1, -1): C.add('det', rb(((xa + xb1) / 2, y, s * .82), (xa - xb1, .07, .52), .015, 1), (.18, .19, .21)); C.add('det', rb(((xa + xb1) / 2, y + .03, s * 1.20), (xa - xb1, .15, .07), .015, 1), (.55, .05, .04))
        for x in np.linspace(xr + .5, xa - .2, 5):
            for s in (1, -1): C.add('det', rb((x, 2.0, s * 1.21), (.12, 2.1, .08), .015, 1), (.55, .05, .04)); C.add('det', tube([(x, 2.95, s * 1.21), (x + .7, 2.95, s * 1.21)], .018, 5), AL, lod=1)
        cc = [(.60, .61, .63), (.02, .02, .025), (.42, .03, .03), (.05, .09, .20), (.75, .75, .74), (.30, .32, .34)]; i = 0
        for y, xs in ((1.06, np.linspace(xr + 2.3, xa - 2.3, 3)), (2.56, np.linspace(xr + 2.7, xa - 2.0, 3))):
            for x, nm in zip(xs, ('lutece', 'aurore', 'tramontane') if y < 2 else ('mistral', 'meridien', 'lutece')): auto(C, S, nm, x, y, cc[i % 6]); i += 1
        C.add('det', rb((xr + .05, .75, 0), (.10, .30, 2.45), .03, 2), DK); H = 4.1
    else:                                                          # convoi exceptionnel : porte-engins surbaissé et module hors gabarit
        C.add('det', rb(((xa + xr) / 2, .80, 0), (xa - xr, .28, 3.0), .03, 1), (.10, .10, .11)); W2 = 4.3; m0, m1 = xr + .4, xa - .4; C.add('det', rb(((m0 + m1) / 2, 2.6, 0), (m1 - m0, 3.2, W2), .05, 2), (.62, .60, .55))
        for x in np.arange(m0 + 1.2, m1 - .5, 1.6):
            for s in (1, -1): C.add('det', rb((x, 2.7, s * (W2 / 2 + .005)), (1.0, 1.1, .03), .02, 1), (.03, .04, .05), lod=2)
        rect(C, S, 1, 0, 1.55, 3.3, .5, (.80, .55, .02), xr + .38, 'x'); plan(C, S, 'CONVOI EXCEPTIONNEL', -1, 0, 1.55, .17, (.6, .02, .02), xr + .372, st='large', axe='x'); C.add('det', rb((X0 - 1.2, 4.42, 0), (.06, .40, 3.0), .02, 1), (.80, .55, .02)); plan(C, S, 'CONVOI EXCEPTIONNEL', 1, 0, 4.42, .155, (.6, .02, .02), X0 - 1.165, st='large', axe='x')
        axT = [xr + 1.4 + i * 1.32 for i in range(4)]; H = 4.6
    if genre != 'autres': feux_ar(C, xr + .02, .92, .98); C.add('det', rb((xr + .12, .55, 0), (.10, .14, 2.35), .02, 1), (.55, .56, .57))
    if genre in ('bache', 'frigo', 'citerne'): trains(C, axT[-1] + .75, xa - 3.35)
    for s in (1, -1): C.add('det', rb((xa - 3.0, .72, s * .78), (.14, .75, .14), .02, 1), AL, lod=2); C.add('det', rb((axT[0] - .72, .42, s * 1.0), (.02, .50, .48), .005, 1), DK, lod=1)
    roues(C, S, [X0 - 1.42, X0 - 5.10] + axT, .50, 1.26, jumele=(X0 - 5.10,)); return C, dict(L=L, W=2.55 if genre != 'convoi' else 4.3, H=H, wb=3.68, wr=.50, plateR=.72, plateF=.60)

def auto(C, S, nm, x, y, col):
    """voiture simplifiée posée sur un porteur (caisse la plus légère du générateur)"""
    T = K.shape(K.MODELS[nm](K)); T['lod'] = 3; T['hero'] = False; q = K.build(T); body = [p for p in q.parts if p[5] == 0]; off = 0
    P = np.vstack([p[2] for p in body]); N = np.vstack([p[3] for p in body]); O = np.concatenate([np.full(len(p[2]), i) for i, p in enumerate(body)]); F = []; 
    for p in body: F.append(p[4] + off); off += len(p[2])
    F = simplify(P, N, np.vstack(F), (1600, 900, 420, 200)[S['lod']], own=O)
    for i, p in enumerate(body):
        f = F[O[F[:, 0]] == i]; mt = p[0]; c = col if mt == 'paint' else (.02, .025, .03) if mt == 'glass' else (.5, .5, .5) if mt in ('bright', 'lensF') else (.30, .02, .02) if mt == 'lensR' else p[1]
        if len(f): C.add('det', (P + [x, y, 0], N, f), c, w=99.)
    if S['lod'] < 3:
        w = revolve([(.001, .10), (.20, .10), (.23, .08), (T['wr'], .07), (T['wr'], -.09)], 14, crease=30)
        for a in T['ax']:
            for s in (1, -1): C.add('det', ((w[0] * [1, 1, s]) + [x + a, y + T['wr'], s * (T['hw'] - .15)], w[1] * [1, 1, s], w[2] if s > 0 else w[2][:, ::-1]), (.05, .05, .055), w=99., lod=2)

# ---------------------------------------------------------------- PORTEURS LÉGERS (cabine du grand fourgon)
def porteur(S, genre):
    """châssis-cabine : on découpe la cabine du fourgon, puis caisse, benne, plateau…"""
    out = {}; L = {'plateau': 7.0, 'livraison': 6.6}.get(genre, 6.2); xr = 2.80 - L; xb = .50; ra = xr + 1.35 if genre != 'plateau' else xr + 1.75
    def ch(C, T, m):
        K.mirror(C, T, m, T['cowl'] - .10, float(T['belt'](T['cowl'] - .1)) + .13, 1.45); C.add('det', rb((T['xf'] - .010, T['plF'], 0), (.036, .135, .55), .008, 2), K.K, lod=2); K.handle(C, T, m, float(T['X'](-.345)) + .20, float(T['Yf'](.80)))
        chassis(C, 1.2, xr + .05, .62, .80); C.add('det', rb((xb + .02, 1.30, 0), (.05, 1.85, 1.86), .05, 2), (.05, .05, .055)); feux_ar(C, xr + .02, .72, .82, .34); C.add('det', rb((xr + .06, .46, 0), (.10, .12, 2.0), .02, 1), (.5, .51, .52), lod=2)
        for s in (1, -1): a = np.linspace(.1, np.pi - .1, 12); p = [(ra + .46 * np.cos(q), .36 + .46 * np.sin(q)) for q in a]; P = np.array([[x, y, z] for x, y in p for z in (s * .62, s * 1.06)]); C.add('det', outw(smooth(P, grid_faces(12, 2), 60), np.array([ra, .36, s * .8])), DK, lod=2)
        w = 2.16; y0 = .86
        if genre in ('caisse', 'livraison'):
            y1 = 3.12; caisse(C, T, xb - .05, xr + .02, y0, y1, w, (.76, .77, .78), 'lisse'); t = lambda P: np.stack([P[:, 0], P[:, 1] * (.35 + .65 * np.clip((.45 - P[:, 0]) / .9, 0, 1)), P[:, 2] * (1 - .12 * np.clip(P[:, 0] / .45, 0, 1))], 1); C.add('paint', rb((xb + .42, 2.62, 0), (.95, .85, 1.85), .10, 3, None, t)); z = w / 2 + .006; xc = (xb + xr) / 2
            for s in (1, -1):
                if genre == 'caisse': plan(C, T, 'LOCATION', s, xc, 2.40, .42, (.62, .03, .03), z, st='large'); plan(C, T, '20 M3 AVEC HAYON', s, xc, 1.86, .20, NOIR, z); rect(C, T, s, xc, 1.45, 3.2, .16, (.62, .03, .03), z)
                else: rect(C, T, s, xc, 1.55, 3.9, .62, (.03, .10, .36), z); plan(C, T, 'MESSAGERIE DE SEINE', s, xc, 2.46, .34, (.03, .10, .36), z, st='étroit'); plan(C, T, 'COLIS - PALETTES - 24 H', s, xc, 1.55, .22, BLC, z + .004)
            plan(C, T, 'LOCATION' if genre == 'caisse' else '24 H', -1, 0, 2.5, .22, (.62, .03, .03) if genre == 'caisse' else (.03, .10, .36), xr - .012, axe='x', st='large'); trains(C, xb - .25, ra + .62, .42, 1, 1.02)
        elif genre == 'plateau':
            C.add('det', rb(((xb + xr) / 2 - .02, .98, 0), (xb - xr - .1, .12, 2.18), .02, 1), (.50, .51, .53)); 
            for s in (1, -1): C.add('det', rb(((xb + xr) / 2 - .02, 1.07, s * 1.07), (xb - xr - .1, .12, .06), .02, 1), (.62, .63, .65)); C.add('det', rb(((xb + xr) / 2 + .1, .72, s * 1.0), (1.3, .38, .35), .03, 2), (.42, .43, .45), lod=2); C.add('det', rb((xb - .12, 1.75, s * .95), (.09, 1.55, .09), .02, 1), (.75, .55, .02))
            for y in (2.48, 1.75): C.add('det', rb((xb - .12, y, 0), (.09, .09, 1.95), .02, 1), (.75, .55, .02), lod=2)
            C.add('det', face_z(revolve([(.001, -.24), (.13, -.24), (.13, .24), (.001, .24)], 14), (xb - .42, 1.20, 0)), AL, lod=2); C.add('det', rb((xb - .42, 1.16, 0), (.42, .26, .66), .04, 2), NOIR, lod=2)
            for i in range(9): C.add('det', rb((xb - .9 - i * .42, 1.045, 0), (.05, .012, 1.9), .004, 1), (.30, .31, .32), lod=1)
            V.rampe(C, T, .95, 1.3, (.95, .32, .01)); K_txt = 'DEPANNAGE 24 / 24'
        elif genre == 'benne':
            G = None; C.add('paint', rb(((xb + xr) / 2 - .05, 1.86, 0), (xb - xr - .25, 1.85, 2.10), .12, 3)); z = 1.056; xc = (xb + xr) / 2
            for x in np.linspace(xr + .5, xb - .5, 5):
                for s in (1, -1): C.add('paint', rb((x, 1.80, s * 1.06), (.08, 1.6, .05), .02, 1), lod=2)
            for s in (1, -1): plan(C, T, 'PROPRETE', s, xc, 2.34, .26, BLC, 1.092, st='large'); rect(C, T, s, xc, 1.06, xb - xr - .4, .10, (.80, .62, .05), 1.092)
            C.add('det', rb((xr + .05, 1.9, 0), (.06, 1.3, 1.7), .03, 1), NOIR); V.rampe(C, T, .95, .60, (.95, .32, .01))
        roues(C, dict(T, lw=.22), [T['a0'], ra], .355, 1.02, jumele=(ra,), rim=.215)
    def mk(c):
        import modeles as M; p = M.fourgon(c); p = dict(p, coupe=xb, chassis=ch, sansroues=1, panneaux=None, rail=None)
        if genre == 'benne': p['livree'] = None
        return p
    T = K.shape(mk(K)); T['lod'] = S['lod']; T['hero'] = False; C = K.build(T); C.parts = [q for q in C.parts if not (q[6] and q[6][5:] in ('FL', 'FR', 'RL', 'RR'))]
    dx = -(2.80 + xr) / 2; C.parts = [(*q[:2], q[2] + [dx, 0, 0], *q[3:]) for q in C.parts]; return C, dict(L=L, W=2.18, H=3.12 if genre in ('caisse', 'livraison') else 2.8, wb=1.84 - ra, wr=.355, plateR=.52, plateF=.70, dx=dx)

def porteur_lourd(S, genre):
    """camion porteur à cabine avancée basse : pompiers, laveuse"""
    L = 7.2 if genre == 'pompiers' else 6.6; X0 = L / 2; xr = -L / 2; S.update(wr=.45, lw=.28); C = Car(); m, T, Y = cabine(C, S, X0, .76, 2.15 if genre == 'laveuse' else 2.55, xa=1.30); chassis(C, X0 - .6, xr + .1, .82); xa = X0 - (2.25 if genre == 'laveuse' else 2.65); ra = xr + 1.75; xc = (xa + xr) / 2
    if genre == 'pompiers':
        C.add('paint', rb((xc, 1.90, 0), (xa - xr - .06, 1.95, 2.40), .06, 3))
        for i in range(3):
            x = xa - .72 - i * 1.28
            for s in (1, -1):
                C.add('det', rb((x, 1.72, s * 1.205), (1.12, 1.35, .02), .01, 1), (.50, .51, .53), lod=3)
                for y in np.arange(1.10, 2.36, .09): C.add('det', rb((x, y, s * 1.217), (1.10, .014, .006), .002, 1), (.25, .26, .27), lod=0 if S['lod'] else 1)
        for s in (1, -1): rect(C, S, s, xc, .98, xa - xr - .1, .16, (.80, .62, .05), 1.206); plan(C, S, 'SAPEURS-POMPIERS', s, xc, 2.60, .24, BLC, 1.206, st='large'); C.add('det', rb((xc, 2.98, s * .42), (xa - xr - .5, .07, .05), .015, 1), AL, lod=2)
        for x in np.arange(xr + .5, xa - .3, .32): C.add('det', tube([(x, 2.98, -.42), (x, 2.98, .42)], .014, 5), AL, lod=1)
        plan(C, S, 'POMPIERS', -1, 0, 2.55, .24, BLC, xr + .022, st='large', axe='x'); C.add('det', rb((xr + .02, 1.6, 0), (.03, 1.5, 1.5), .01, 1), (.50, .51, .53)); yb = Y(3.80); C.add('det', rb((X0 - 1.0, yb + .02, 0), (.30, .035, 1.7), .012, 1), NOIR)
        for s in (1, -1): C.add('det', rb((X0 - 1.0, yb + .09, s * .60), (.26, .11, .48), .035, 2), (.02, .10, .75))
    else:
        P, N, F = revolve([(.001, 0), (.60, .02), (.84, .16), (.90, .34), (.90, 3.25), (.84, 3.45), (.60, 3.58), (.001, 3.6)], (36, 28, 16, 12)[S['lod']], crease=40); R = rot('y', 90); C.add('paint', outw((P @ R.T * [1, 1, 1.18] + [xr + .25, 1.98, 0], N @ R.T, F)), w=99.); C.add('det', rb((xc, 1.05, 0), (xa - xr - .1, .20, 2.2), .03, 1), DK)
        for s in (1, -1): plan(C, S, 'LAVAGE', s, xc, 1.05, .15, BLC, 1.106, st='large')
        C.add('det', rb((X0 + .24, .42, 0), (.09, .09, 2.3), .03, 1), AL); C.add('det', rb((xr + .1, 2.4, 0), (.05, .7, 1.3), .02, 1), NOIR); C.add('det', rb((X0 - 1.0, Y(3.80) + .05, 0), (.22, .09, 1.1), .03, 2), (.95, .32, .01))
    feux_ar(C, xr + .02, .78, .88); C.add('det', rb((xr + .10, .48, 0), (.10, .13, 2.2), .02, 1), (.55, .56, .57)); trains(C, xa - .3, ra + .75, .48, 1, 1.10)
    for s in (1, -1): a = np.linspace(.12, np.pi - .12, 12); p = [(ra + .56 * np.cos(q), .45 + .56 * np.sin(q)) for q in a]; Q = np.array([[x, y, z] for x, y in p for z in (s * .60, s * 1.16)]); C.add('det', outw(smooth(Q, grid_faces(12, 2), 60), np.array([ra, .45, s])), DK, lod=2)
    roues(C, S, [X0 - 1.30, ra], .45, 1.16, jumele=(ra,)); return C, dict(L=L, W=2.42, H=3.1, wb=X0 - 1.30 - ra, wr=.45, plateR=.60, plateF=.56)

MODELS = {'bus': lambda S: bus(S), 'bus_noct': lambda S: bus(S, True), 'semi': lambda S: semi(S, 'bache'), 'semi_frigo': lambda S: semi(S, 'frigo'), 'semi_cit': lambda S: semi(S, 'citerne'), 'semi_pv': lambda S: semi(S, 'autos'), 'convoi': lambda S: semi(S, 'convoi'),
          'fourgon': lambda S: porteur(S, 'caisse'), 'livraison': lambda S: porteur(S, 'livraison'), 'depanneuse': lambda S: porteur(S, 'plateau'), 'municipal': lambda S: porteur(S, 'benne'), 'pompiers': lambda S: porteur_lourd(S, 'pompiers'), 'laveuse': lambda S: porteur_lourd(S, 'laveuse')}
def face_z(q, c): return outw((q[0] + c, q[1], q[2]))

def make(name, out, levels):
    res = []
    for lv, sfx, body, ratio in ((1, '', 9000, .60), (2, '_far', 2800, .26), (3, '_ufar', 1000, .09)):
        if str(lv) not in levels: continue
        S = {'lod': lv}; C, inf = MODELS[name](S); f = f'{out}/{name}{sfx}.glb'; n = C.export(f, body, ratio, lv); res.append((sfx, n, os.path.getsize(f) // 1024))
    print(name, res, inf)

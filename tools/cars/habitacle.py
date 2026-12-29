# Habitacle détaillé (base commune v64) : un fichier <modèle>_int.glb partagé par la vue extérieure (à travers les vitres) et la vue intérieure.
# Repère de la voiture (x avant, y haut, z droite). Matières : cuir, tissu, grain, moquette (texturées), laque, alu, lueur, capot (peinture). Dessin original.
import numpy as np
from carkit import *
from body import curve
NOIR, ANTH, GRIS, SABLE, CLAIR = (.030, .031, .034), (.060, .062, .067), (.17, .175, .18), (.40, .355, .30), (.60, .59, .57)

def bloc(c, size, r=.02, n=3, div=(1, 1, 1), R=None, taper=None):
    """boîte arrondie dont les faces sont subdivisées (div) : permet galbes et capitonnage"""
    s = np.asarray(size, float) / 2; r = min(r, *(s * .98)); V, F = [], []
    def ts(h, d): a = np.linspace(0, np.pi / 2, n + 1); return np.unique(np.round(np.concatenate([-h + r * (1 - np.cos(a)), h - r * (1 - np.cos(a)), np.linspace(-h + r, h - r, d + 1)]), 7))
    for ax in range(3):
        u, v = (ax + 1) % 3, (ax + 2) % 3
        for sg in (-1, 1):
            U, W = np.meshgrid(ts(s[u], div[u]), ts(s[v], div[v]), indexing='ij'); P = np.zeros((U.size, 3)); P[:, ax] = sg * s[ax]; P[:, u] = U.ravel(); P[:, v] = W.ravel(); F.append(grid_faces(U.shape[0], U.shape[1], flip=sg < 0) + sum(len(q) for q in V)); V.append(P)
    P = np.vstack(V); F = np.vstack(F); q = np.clip(P, -(s - r), s - r); d = P - q; l = np.linalg.norm(d, axis=1); P = q + d / np.maximum(l, 1e-9)[:, None] * np.minimum(l, r)[:, None]
    if taper: P = taper(P)
    if R is not None: P = P @ np.asarray(R).T
    return outw(smooth(P + np.asarray(c), F, 48), None)

def nappe(X, crease=35, vers=None):
    """surface tendue sur une grille (nu, nv, 3), orientée vers un point ou une direction"""
    nu, nv = X.shape[:2]; P, N, F = smooth(X.reshape(-1, 3), grid_faces(nu, nv), crease)
    if vers is not None and ((np.asarray(vers) - P) * N).sum() < 0: N, F = -N, F[:, ::-1]
    return P, N, F

def profil(pts, zs, dx=lambda z: 0 * z, dy=lambda z: 0 * z, vers=(-.2, 1.2, 0), crease=35):
    pts = np.asarray(pts, float); Z = np.asarray(zs, float); X = np.zeros((len(Z), len(pts), 3)); X[..., 0] = pts[:, 0] + dx(Z)[:, None]; X[..., 1] = pts[:, 1] + dy(Z)[:, None]; X[..., 2] = Z[:, None]; return nappe(X, crease, vers)

def siege(C, x, y, z, w=.52, arriere=False, baquet=False, toit=None):
    """assise et dossier à renforts latéraux, coussins cousus, appuie-tête sur platine, coque arrière"""
    cou = lambda k, a: (lambda P: P - np.outer(np.abs(np.sin(P[:, 0 if a == 'x' else 1] * k)) ** 14 * .006, [0, 1, 0] if a == 'x' else [-1 * -1., 0, 0]) * ((P[:, 1] > 0) if a == 'x' else (P[:, 0] > 0))[:, None])
    wc = w * .60; ab = rot('z', 6)
    C.add('tissu', bloc((x + .02, y, z), (.50, .13, wc), .045, 3, (18, 1, 6), ab, cou(np.pi / .085, 'x')), SABLE)
    for q in (-1, 1):
        def bo(P, q=q): P = P.copy(); t = P[:, 0] / .26; P[:, 1] += .016 * (1 - t ** 2) - .030 * np.clip(t - .55, 0, 1); P[:, 2] += q * .012 * (P[:, 1] / .08); return P
        C.add('cuir', bloc((x + .015, y + .012, z + q * (wc / 2 + w * .095)), (.54, .155, w * .215), .045, 4, (8, 1, 1), ab, bo), ANTH)
    C.add('cuir', bloc((x + .275, y - .015, z), (.10, .12, wc + .03), .045, 4, (1, 1, 4), ab), ANTH)
    inc = rot('z', 14 if not arriere else 20); bx, by = x - .235, y + .085; h = .60 if not arriere else .56; ha = 1.
    if toit:                                                                 # hauteur calée sous le pavillon ; appuie-tête réduit si besoin
        a_ = np.radians(14 if not arriere else 20); libre = lambda k, e: float(toit(bx - (k + e) * np.sin(a_) - .06)) - .115 - (by + (k + e) * np.cos(a_))
        while h > .36 and libre(h, .10 + .135 * ha) < 0:
            if ha > .55: ha -= .05
            else: h -= .01
    at = lambda p: np.asarray(p) @ inc.T + [bx, by, z]
    C.add('tissu', bloc(at((0, h * .47, 0)), (.115, h * .92, wc), .042, 3, (1, 20, 6), inc, cou(np.pi / .092, 'y')), SABLE)
    for q in (-1, 1):
        def bd(P, q=q): P = P.copy(); t = P[:, 1] / (h / 2); P[:, 0] += .030 * (1 - np.clip(t, -1, 1) ** 2) ; P[:, 2] -= q * .035 * np.clip(t, 0, 1) ** 2; return P
        C.add('cuir', bloc(at((.018, h * .46, q * (wc / 2 + w * .09))), (.135, h * .93, w * .20), .045, 4, (1, 8, 1), inc, bd), ANTH)
    C.add('cuir', bloc(at((-.005, h * .965, 0)), (.110, .10, wc + .05), .045, 4, (1, 1, 4), inc), ANTH)
    if ha < .95 and not baquet: C.add('cuir', bloc(at((.012, h + .030 + .060 * ha, 0)), (.090, .150 * ha, .250), .036, 5, (1, 3, 6), inc), ANTH)
    elif baquet:                                                              # dossier d'un seul tenant, appuie-tête intégré et passages de sangle
        C.add('cuir', bloc(at((.004, h + .070 * ha, 0)), (.100, .240 * ha, .235), .045, 5, (1, 4, 5), inc), ANTH)
        for q in (-1, 1): C.add('laque', bloc(at((.030, h + .012, q * .150)), (.060, .034, .070), .012, 2, R=inc), (.010, .010, .011))
    else: C.add('cuir', bloc(at((.020, h + .150, 0)), (.090, .165, .255), .042, 5, (1, 3, 6), inc, lambda P: P - np.stack([-.020 * (P[:, 2] / .13) ** 2, 0 * P[:, 0], 0 * P[:, 0]], 1)), ANTH)
    for q in () if baquet or ha < .95 else (-.055, .055): C.add('alu', bloc(at((0, h + .045, q)), (.014, .10, .014), .006, 2, R=inc), GRIS)
    if not arriere:
        C.add('grain', bloc(at((-.066, h * .47, 0)), (.030, h * .86, w * .90), .014, 3, (1, 5, 5), inc, lambda P: P - np.stack([.020 * (1 - (P[:, 2] / (w * .46)) ** 2), 0 * P[:, 0], 0 * P[:, 0]], 1)), NOIR); C.add('laque', bloc(at((-.094, h * .80, 0)), (.008, .030, w * .52), .004, 2, R=inc), ANTH)
        C.add('grain', bloc((x, y - .115, z), (.46, .10, w * .86), .02, 2), NOIR)
        for q in (-1, 1): C.add('alu', bloc((x - .02, y - .185, z + q * .19), (.62, .025, .035), .006, 1), (.10, .10, .11))
        C.add('laque', bloc((x + .06, y - .085, z + (-1 if z < 0 else 1) * w * .455), (.20, .035, .014), .006, 2), ANTH)
    return h

def planche(C, S):
    xa = S['xw']; Z = np.linspace(.15 - S['hw'], S['hw'] - .15, 33); W = lambda z: -.060 * (np.abs(z) / .8) ** 2.6            # la planche s'enroule vers les portes
    b = float(S['belt'](.9)) - .06                                                                    # hauteur du dessus : ≈ 1,01
    top = curve([(xa + .02, b + .030), (xa - .10, b + .034), (xa - .28, b + .026), (xa - .385, b + .004), (xa - .418, b - .022), (xa - .405, b - .046), (xa - .372, b - .054)], 22)
    C.add('grain', profil(top, Z, W), NOIR)
    C.add('alu', profil([(xa - .374, b - .053), (xa - .386, b - .056), (xa - .387, b - .062), (xa - .374, b - .066)], Z, W, crease=20), CLAIR)
    C.add('lueur', profil([(xa - .3745, b - .0665), (xa - .3765, b - .0705)], Z, W), (.95, .80, .58))
    # bouche d'aération continue : fente sombre à lamelles
    C.add('laque', profil([(xa - .374, b - .066), (xa - .345, b - .068), (xa - .345, b - .096), (xa - .376, b - .098)], Z, W, crease=15), (.010, .010, .011))
    for k in (0, 1): C.add('laque', profil([(xa - .368, b - .075 - k * .010), (xa - .372, b - .0775 - k * .010), (xa - .352, b - .0785 - k * .010)], Z, W, crease=15), ANTH)
    for z in (-.66, -.50, .30, .46, .66): C.add('laque', bloc((xa - .366 + float(W(z)), b - .082, z), (.014, .024, .006), .002, 1), GRIS)
    C.add('tissu', profil(curve([(xa - .376, b - .098), (xa - .392, b - .112), (xa - .392, b - .150), (xa - .372, b - .190)], 10), Z, W), SABLE)
    C.add('grain', profil(curve([(xa - .372, b - .190), (xa - .398, b - .200), (xa - .402, b - .235), (xa - .360, b - .330), (xa - .270, b - .420), (xa - .10, b - .47)], 16), Z, W), ANTH)
    C.add('laque', bloc((xa - .404, b - .262, .47), (.010, .008, .30), .003, 1, R=rot('z', 14)), (.012, .012, .013)); C.add('alu', bloc((xa - .400, b - .222, .47), (.008, .012, .070), .004, 2), GRIS)   # boîte à gants
    # combiné numérique devant le conducteur et écran central flottant : cadres laqués ; les images viennent du jeu
    E = S['ecrans'] = dict(combine=[xa - .452, b - .022, -.37, .300, .1125, 15.], central=[xa - .470, b + .012, .035, .360, .180, 13., 7.])
    x, y, z, l, h, i = E['combine']; C.add('laque', bloc((x + .013, y, z), (.018, h + .018, l + .020), .007, 3, R=rot('z', -i)), (.008, .008, .009)); C.add('grain', bloc((x + .055, y - .010, z), (.09, .07, .20), .02, 2), NOIR)
    x, y, z, l, h, i, v = E['central']; R = rot('y', v) @ rot('z', -i); C.add('laque', bloc((x + .011, y, z), (.014, h + .020, l + .022), .006, 3, R=R), (.008, .008, .009)); C.add('alu', bloc((x + .022, y, z), (.010, h + .012, l + .014), .005, 2, R=R), GRIS); C.add('grain', bloc((x + .065, y - .045, z), (.11, .05, .14), .02, 2), NOIR)
    C.add('laque', bloc((xa - .400, b - .1725, .035), (.030, .016, .26), .006, 2), (.012, .012, .013))                # barre de commandes réelles : volume, température, dégivrage
    for z in (-.065, .135): C.add('alu', face_x(revolve([(.0005, .012), (.0135, .012), (.0150, .009), (.0150, 0)], 24), (xa - .415, b - .1725, z)), CLAIR, w=2.2)
    for z in (-.02, .012, .044, .076): C.add('grain', bloc((xa - .417, b - .1725, z), (.006, .010, .024), .002, 1), GRIS)

def face_x(PNF, c, sg=-1):
    """pièce de révolution (axe z) tournée vers l'arrière (−x)"""
    P, N, F = PNF; M_ = np.array([[0, 0, sg], [0, 1, 0], [1, 0, 0]], float); P, N = P @ M_.T, N @ M_.T; q = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); F = F if (q * N[F[:, 0]]).sum() > 0 else F[:, ::-1]; return P + np.asarray(c), N, F
def debout_x(PNF, c):
    """disque plat tourné vers le conducteur"""
    P, N, F = face_x(PNF, c); return (P, N, F) if N[:, 0].mean() < 0 else (P, -N, F[:, ::-1])
def debout(PNF, c):
    P, N, F = PNF; M_ = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); return P @ M_.T + np.asarray(c), N @ M_.T, F

def console(C, S, sol):
    xa = S['xw']; y = sol + .315; x0, x1 = xa - .47, xa - 1.36
    tp = lambda P: np.stack([P[:, 0], P[:, 1] + .060 * np.clip(P[:, 0] / .445, 0, 1) ** 2, P[:, 2] * (1 - .10 * np.clip(-P[:, 0] / .445, 0, 1))], 1)
    C.add('grain', bloc(((x0 + x1) / 2, y - .055, 0), (x0 - x1, .090, .250), .030, 4, (14, 1, 1), None, tp), ANTH)
    C.add('laque', bloc(((x0 + x1) / 2 + .10, y - .0085, 0), (x0 - x1 - .30, .010, .205), .004, 2, (12, 1, 1), None, lambda P: np.stack([P[:, 0], P[:, 1] + .060 * np.clip((P[:, 0] + .10) / .445, 0, 1) ** 2, P[:, 2]], 1)), (.010, .010, .011))
    for z in (-.108, .108): C.add('alu', bloc(((x0 + x1) / 2 + .10, y - .006, z), (x0 - x1 - .30, .008, .006), .002, 1, (12, 1, 1), None, lambda P: np.stack([P[:, 0], P[:, 1] + .060 * np.clip((P[:, 0] + .10) / .445, 0, 1) ** 2, P[:, 2]], 1)), CLAIR)
    for z in (-.048, .048):                                                                               # porte-gobelets
        C.add('alu', debout(face(revolve([(.0365, 0), (.0385, .004), (.0420, .004), (.0430, 0)], 28), 2), (x1 + .40, y - .002, z)), GRIS, w=2.7); P, N, F = revolve([(.0370, .003), (.0355, -.002), (.0005, -.0015)], 28); C.add('laque', debout(face((P, N, F), 2), (x1 + .40, y - .001, z)), (.004, .004, .004))
    C.add('moquette', bloc((x0 - .17, y + .016, 0), (.17, .010, .165), .004, 2, R=rot('z', 14)), ANTH)          # tablette à induction
    C.add('cuir', bloc((x1 + .12, y + .012, 0), (.32, .062, .225), .028, 5, (6, 1, 4), None, lambda P: P + np.stack([0 * P[:, 0], .010 * (1 - (P[:, 2] / .11) ** 2) * (P[:, 1] > 0), 0 * P[:, 0]], 1)), ANTH)
    C.add('grain', bloc(((x0 + x1) / 2 - .12, sol + .11, 0), (.55, .22, .20), .03, 2), NOIR)                    # support : la console est ajourée à l'avant

def volant(C, lz=.182, ly=.166, e=2 / 2.5, bas=1):
    """origine au moyeu, face vers le conducteur (−x) ; jante aplatie en haut et en bas, deux branches"""
    n = 60; t = np.linspace(0, 2 * np.pi, n, endpoint=False); c_, s_ = np.cos(t), np.sin(t); z = lz * np.sign(c_) * np.abs(c_) ** e; y = ly * np.sign(s_) * np.abs(s_) ** e
    C.add('cuir', tube(np.stack([0 * t, y, z], 1), .0165, 12, True), NOIR, w=2.7, wheel='Volant')
    for q in (-1, 1): C.add('alu', tube([(-.0120, yy, q * (lz - .010 * abs(yy) / .05)) for yy in np.linspace(-.05, .05, 7)], .0062, 6), CLAIR, wheel='Volant')
    C.add('grain', bloc((.004, -.006, 0), (.050, .112, .150), .030, 5, (1, 4, 4), None, lambda P: P - np.stack([.012 * (1 - (P[:, 2] / .08) ** 2) * (P[:, 0] < 0), 0 * P[:, 0], 0 * P[:, 0]], 1)), ANTH, wheel='Volant')
    C.add('alu', bloc((-.034, -.010, 0), (.004, .006, .060), .002, 1), CLAIR, wheel='Volant')                  # trait neutre : aucun emblème
    for q in (-1, 1):
        C.add('laque', bloc((.004, -.002, q * .118), (.024, .046, .110), .010, 3, (1, 1, 4), None, lambda P, q=q: P * [1, 1, 1] + np.stack([-.004 * (1 - (P[:, 2] / .055) ** 2), .004 * P[:, 2] * q / .055, 0 * P[:, 0]], 1)), (.012, .012, .013), wheel='Volant')
        for k in (-1, 1): C.add('grain', bloc((-.0125, .001 + k * .010, q * .118), (.004, .013, .052), .003, 2), GRIS, wheel='Volant')
        C.add('alu', bloc((.024, .020, q * .115), (.010, .060, .030), .005, 2), GRIS, wheel='Volant')
    if bas: C.add('laque', bloc((.006, -.110, 0), (.020, .110, .060), .009, 3), (.012, .012, .013), wheel='Volant')

def portes(C, S, sol):
    """contre-portes : pan haut grainé, médaillon tissu, accoudoir, bac, haut-parleur"""
    Zs, belt = S['Zs'], S['belt']; vit = S['bp']; a1 = S['ax'][1]
    for xa, xb, av in ((S['xw'] - .24, vit - .03, True), (vit - .10, S['hab'].get('finporte', a1 + .30), False)):
        X = np.linspace(xa, xb, 34); cx, L = (xa + xb) / 2, (xa - xb) / 2
        def z0(x, y): be = belt(x); zz = np.minimum(Zs(x, np.minimum(y, be - .03)), Zs(x, ya + .065 + 0 * y)); return np.minimum(zz - .085, S['hw'] - .115)
        def pan(ys, d, mat, col, crease=35):
            Y = np.asarray(ys, float); G = np.zeros((len(X), len(Y), 3)); xx, yy = np.meshgrid(X, Y, indexing='ij'); f = belt(xx) - float(belt(cx)); w = np.clip((yy - ya + .185) / .5, 0, 1); G[..., 0] = xx; G[..., 1] = yy + f * w; G[..., 2] = z0(xx, G[..., 1]) - d(xx, yy); C.add(mat, nappe(G, crease, (cx, ya + .1, 0)), col, mirror=True)
        b = float(belt(cx)); bord = lambda x: sm(1, .93, np.abs((x - cx) / L)); ya = S['hab'].get('ya', .735)
        acc = lambda x, y: .070 * bord(x) * sm(ya - .050, ya - .012, y) * (1 - sm(ya + .004, ya + .022, y)) * (.65 + .35 * np.cos((x - cx) / L * 1.4))
        pan(np.r_[b + .024, b + .020, np.linspace(b + .008, b - .085, 7)], lambda x, y: .012 + .010 * np.cos(np.clip((y - b + .03) / .055, -1, 1) * 1.57) - .030 * (y > b + .021), 'grain', NOIR)
        pan([b - .085, b - .092, b - .094], lambda x, y: .012 - 0 * y, 'alu', CLAIR); pan([b - .0945, b - .0985], lambda x, y: .0115 + 0 * y, 'lueur', (.95, .80, .58))
        pan(np.linspace(b - .0985, ya + .024, 8), lambda x, y: .004 - .010 * np.sin(np.clip((b - .10 - y) / (b - .10 - ya - .024), 0, 1) * np.pi) * bord(x), 'tissu', SABLE)
        pan(np.r_[np.linspace(ya + .024, ya - .060, 14)], lambda x, y: .004 + acc(x, y), 'cuir', ANTH)
        pan(np.linspace(ya - .060, sol - .010, 14), lambda x, y: .004 + .034 * bord(x) * (1 - sm(ya - .245, ya - .215, y)) * sm(sol + .05, sol + .10, y), 'grain', ANTH)
        C.add('laque', bloc((cx + .10 * (1 if av else .6), ya + .012, float(z0(np.array(cx), np.array(ya))) - .052), (.24 if av else .10, .008, .050), .003, 1), (.010, .010, .011), mirror=True)
        for k in range(4 if av else 1): C.add('grain', bloc((cx + .035 + k * .045, ya + .018, float(z0(np.array(cx), np.array(ya))) - .052), (.026, .008, .018), .003, 1), GRIS, mirror=True)
        C.add('alu', bloc((cx + (.27 if av else .16), ya + .085, float(z0(np.array(cx + .2), np.array(ya + .085))) - .012), (.115, .020, .016), .007, 3), CLAIR, mirror=True)
        g = revolve([(.0005, .006), (.060, .004), (.072, .002), (.078, -.004)], 32); P, N, F = g; C.add('grain', (P * [1, 1, -1] + [cx + L * .55, ya - .280, float(z0(np.array(cx + L * .55), np.array(ya - .280))) - .040], N * [1, 1, -1], F[:, ::-1]), GRIS, mirror=True)

def ciel(C, S, sol):
    xt = S['xt']; roof = S['roofy']; X = np.linspace(xt - .02, S['xr'] + S.get('finciel', .62), 26); Zv = np.linspace(-1, 1, 21)
    def bz(x, y):                                                          # demi-largeur intérieure du pavillon à la hauteur y
        lo, hi = 0., 1.
        for _ in range(26): mi = (lo + hi) / 2; f = S['comps'](np.array([[x, y, mi]]))['up'][0]; lo, hi = (mi, hi) if f > .045 else (lo, mi)
        return lo
    G = np.zeros((len(X), 21, 3)); bw = []
    for i, x in enumerate(X): yb = float(roof(x)) - .115; w = bz(x, yb); bw.append(w); G[i, :, 0] = x; G[i, :, 2] = Zv * w; G[i, :, 1] = float(roof(x)) - .050 - .065 * np.abs(Zv) ** 3.2
    C.add('tissu', nappe(G, 40, (0, .2, 0)), CLAIR)
    # montants : avant, milieu, arrière ; pare-soleil, plafonnier
    yb = S['cowl_y']; P = []
    for y in np.linspace(yb - .10, float(roof(xt)) - .055, 12):               # à la rencontre du pare-brise et de la vitre latérale
        z = .7
        for _ in range(8): x = S['xw'] - (y - yb) * S['cot'] - S['bw'] * (z / .7) ** 2.2 - .105; z = z + float(S['comps'](np.array([[x, y, z]]))['gs'][0]) - .058
        P.append((x, y, z))
    C.add('grain', tube(P, .034, 10), GRIS, mirror=True)
    bp = S['bp'] - .035; hy = float(roof(bp)) - .105; bl_ = float(S['belt'](bp)); y = np.linspace(sol + .085, hy, 14); pz = [min(bz(bp, max(q, bl_ + .045)), float(S['Zs'](np.array(bp), np.array(min(q, bl_ - .075)))) - .10) for q in y]
    C.add('grain', nappe(np.array([[(bp + dx, q, z + dz) for dx, dz in ((.062, .03), (.050, -.004), (0, -.012), (-.050, -.004), (-.062, .03))] for q, z in zip(y, pz)]), 40, (bp, 1, 0)), GRIS, mirror=True)
    C.add('moquette', nappe(np.array([[(bp + dx, q, z - .022 - .10 * max(0, (hy - .20 - q)) ** 1.2) for dx in (.024, -.024)] for q, z in zip(y[3:-1], pz[3:-1])]), 40, (bp, 1, 0)), NOIR, mirror=True); C.add('laque', bloc((bp, hy - .165, pz[-3] - .024), (.060, .085, .020), .007, 2), NOIR, mirror=True)
    for z in (-.36, .36): C.add('tissu', bloc((xt - S.get('soleil', (.085, .085, -16))[0], float(roof(xt)) - S.get('soleil', (.085, .085, -16))[1], z), (.15, .014, .36), .006, 2, R=rot('z', S.get('soleil', (.085, .085, -16))[2])), GRIS)
    C.add('laque', bloc((xt - .10, float(roof(xt - .1)) - .066, 0), (.14, .026, .13), .010, 3), ANTH); C.add('lueur', bloc((xt - .10, float(roof(xt - .1)) - .080, 0), (.05, .004, .08), .002, 1), (.95, .85, .70))

def plancher(C, S, sol):
    xa = min(S['xw'], S['ax'][0] - S['wr'] + .045); prof = curve([(xa - .02, sol + .46), (xa - .06, sol + .26), (xa - .16, sol + .08), (xa - .34, sol + .008), (-.3, sol), (S['ax'][1] - .065, sol)], 26); C.add('moquette', profil(prof, np.linspace(.07 - S['hw'], S['hw'] - .07, 9), vers=(-.3, 2, 0)), NOIR)
    C.add('grain', nappe(np.array([[(x, y, min(S['hw'] - .105, float(S['Zs'](np.array(x), np.array(max(y, sol + .165)))) - .06)) for y in np.linspace(sol - .01, float(S['belt'](xa - .2)) - .03, 6)] for x in np.linspace(xa + .02, xa - .27, 5)]), 40, (xa - .2, .7, 0)), NOIR, mirror=True)
    for z, h, l in ((-.30, .125, .058), (-.44, .060, .090)): C.add('alu', bloc((xa - .235, sol + .115 if h > .1 else sol + .150, z), (.014, h, l), .006, 2, R=rot('z', -34)), GRIS); C.add('grain', bloc((xa - .19, sol + .22, z), (.10, .018, .018), .006, 1, R=rot('z', -40)), NOIR)
    C.add('grain', bloc((xa - .24, sol + .10, -.62), (.030, .22, .085), .01, 2, R=rot('z', -38)), NOIR)
    for z in (-.40, .40): C.add('moquette', bloc((xa - .60, sol + .012, z), (.52, .014, .46), .006, 2), ANTH)

def capot(C, S, m):
    """capot, base de pare-brise et coques de rétroviseurs vus du volant"""
    P, N = m.P, m.N; c = P[m.F].mean(1); n = N[m.F].mean(1); k = np.isin(m.R, (0, 3)) & (c[:, 0] > S['xw'] - .02) & (n[:, 1] > .30); f = simplify(P, N, m.F[k], 2600, wn=.6); C.add('capot', (P, N, f), None, mirror=True)
    b = float(S['belt'](.9)) - .06; yc = S['cowl_y']; C.add('base', profil([(-.03, b + .026), (.030, b + .030), (.045, yc - .012), (.10, yc - .012), (.20, yc - .035)], np.linspace(.17 - S['hw'], S['hw'] - .17, 25), lambda z: S['xw'] - S['bw'] * (np.abs(z) / .7) ** 2.2, vers=(-1, 1.5, 0)), NOIR)
    if S.get('retroviseur'):                                                 # coques extérieures, sans le miroir (image rendue par le jeu)
        n0 = len(C.parts); xm = S['xw'] - .30; S['retroviseur'](C, S, m, xm, float(S['belt'](xm)) + .062, .96); C.parts[n0:] = [({'paint': 'capot', 'det': 'grain'}[q[0]], *q[1:]) for q in C.parts[n0:] if q[0] != 'bright']
    k = (m.R == 10) & (c[:, 0] > S['xw'] - .30) & (n[:, 1] > .2) & (c[:, 1] < S['cowl_y'] + .16) & (c[:, 1] > S['cowl_y'] - .10); f = simplify(P, N, m.F[k], 500, wn=.6); C.add('base', (P, N, f), None, mirror=True)

def tablette(C, S):
    """planche « établi » : poutre laquée pleine largeur, écran unique étiré, aérateurs ronds, étagère ouverte dessous"""
    xa = S['xw']; hw = S['hw']; Z = np.linspace(.15 - hw, hw - .15, 33); W = lambda z: -.030 * (np.abs(z) / .74) ** 3; b = float(S['belt'](.9)) - .06
    C.add('grain', profil(curve([(xa + .02, b + .012), (xa - .16, b + .014), (xa - .31, b + .006), (xa - .345, b - .010), (xa - .338, b - .026)], 16), Z, W), NOIR)
    C.add('lueur', profil([(xa - .3385, b - .026), (xa - .3410, b - .030)], Z, W), (.80, .88, .95))
    C.add('laque', profil(curve([(xa - .338, b - .030), (xa - .372, b - .036), (xa - .386, b - .056), (xa - .386, b - .112), (xa - .372, b - .134), (xa - .330, b - .140)], 18), Z, W), POUTRE)
    C.add('moquette', profil([(xa - .330, b - .140), (xa - .170, b - .146), (xa - .165, b - .225), (xa - .385, b - .235)], Z, W, crease=20), ANTH)      # étagère
    C.add('grain', profil(curve([(xa - .385, b - .235), (xa - .400, b - .245), (xa - .396, b - .275), (xa - .350, b - .360), (xa - .10, b - .43)], 14), Z, W), ANTH)
    C.add('alu', profil([(xa - .386, b - .233), (xa - .391, b - .238), (xa - .390, b - .246)], Z, W, crease=20), CLAIR)
    for z in (.02 - hw + .24, -.105, .285, hw - .26):                                                       # aérateurs ronds à molette
        x = xa - .387 + float(W(z)); y = b - .084
        C.add('grain', face_x(revolve([(.0385, 0), (.0385, .009), (.0350, .013), (.0315, .010), (.0305, -.004)], 28), (x, y, z)), NOIR, w=2.4); C.add('laque', debout_x(revolve([(.0312, .0015), (.0005, .0015)], 28), (x - .001, y, z)), (.006, .006, .007), w=2.4)
        for k in (-1, 0, 1): C.add('grain', bloc((x - .004, y + k * .013, z), (.006, .0035, .052 - .010 * abs(k)), .0015, 1), GRIS)
        C.add('alu', face_x(revolve([(.0005, .010), (.0070, .010), (.0085, .007), (.0085, 0)], 18), (x, y, z)), CLAIR, w=2.2)
    E = S['ecrans'] = dict(combine=[xa - .420, b + .020, -S['hab']['av'][1], .280, .105, 14.], central=[xa - .420, b + .020, -.025, .210, .105, 14., 0.])
    x, y, _, _, h, i = E['combine']; C.add('laque', bloc((x + .013, y, -.205), (.016, h + .018, .592), .007, 3, R=rot('z', -i)), (.008, .008, .009)); C.add('grain', bloc((x + .060, y - .040, -.205), (.10, .040, .30), .015, 2), NOIR)
    for k in range(5): C.add('laque', bloc((xa - .3885, b - .084, .035 + k * .034), (.010, .022, .026), .004, 2), ANTH)       # vraies touches
    C.add('cuir', bloc((xa - .392, b - .205, .44), (.012, .030, .15), .005, 2), CUIR)                     # sangle de l'étagère

def accoudoir(C, S, sol):
    """plancher plat : simple bac et accoudoir entre les sièges, passage libre à l'avant"""
    x = S['hab']['av'][0]; y = sol + .27
    C.add('grain', bloc((x + .02, y - .075, 0), (.52, .15, .170), .030, 4, (6, 1, 1)), ANTH); C.add('cuir', bloc((x - .12, y + .022, 0), (.24, .060, .165), .026, 5, (4, 1, 3)), CUIR)
    C.add('moquette', bloc((x + .215, y + .001, 0), (.10, .008, .130), .003, 1), NOIR)
    for z in (-.041, .041): C.add('alu', debout(face(revolve([(.0345, 0), (.0365, .004), (.0395, .004), (.0405, 0)], 26), 2), (x + .085, y - .001, z)), GRIS, w=2.7); C.add('laque', debout(face(revolve([(.0350, .003), (.0335, -.002), (.0005, -.0015)], 26), 2), (x + .085, y, z)), (.004, .004, .004), w=2)

def robuste(C, S):
    """planche haute de tout-terrain : bloc droit, poignées de maintien, molettes, écran encastré"""
    xa = S['xw']; hw = S['hw']; Z = np.linspace(.15 - hw, hw - .15, 33); W = lambda z: -.020 * (np.abs(z) / .8) ** 4; b = float(S['belt'](.9)) - .06; zc = S['hab']['av'][1]
    C.add('grain', profil(curve([(xa + .02, b + .022), (xa - .20, b + .026), (xa - .36, b + .020), (xa - .395, b + .004), (xa - .398, b - .020)], 16), Z, W), NOIR)
    C.add('cuir', profil(curve([(xa - .398, b - .020), (xa - .420, b - .030), (xa - .424, b - .060), (xa - .416, b - .084), (xa - .395, b - .092)], 14), Z, W), CUIR)
    C.add('alu', profil([(xa - .395, b - .092), (xa - .400, b - .096), (xa - .400, b - .104), (xa - .390, b - .107)], Z, W, crease=20), CLAIR)
    C.add('grain', profil([(xa - .390, b - .107), (xa - .384, b - .185)], Z, W, crease=20), ANTH)
    C.add('lueur', profil([(xa - .3845, b - .186), (xa - .3865, b - .190)], Z, W), (.95, .80, .58))
    C.add('grain', profil(curve([(xa - .386, b - .190), (xa - .402, b - .205), (xa - .404, b - .270), (xa - .360, b - .370), (xa - .10, b - .47)], 14), Z, W), NOIR)
    for z in (.02 - hw + .24, -.095, .165, hw - .26):                                                      # aérateurs hauts à trois volets
        x = xa - .390 + float(W(z)); C.add('laque', bloc((x + .004, b - .146, z), (.014, .070, .118), .006, 2), (.006, .006, .007)); C.add('grain', bloc((x - .002, b - .146, z), (.010, .078, .008), .002, 1), GRIS)
        for k in (-1, 0, 1): C.add('grain', bloc((x - .005, b - .146 + k * .021, z), (.008, .005, .108), .002, 1), ANTH)
    for z in (hw - .42,):                                                                                  # poignée de maintien passager
        C.add('cuir', tube([(xa - .398, b - .245, z - .13), (xa - .438, b - .245, z - .115), (xa - .446, b - .245, z - .05), (xa - .446, b - .245, z + .05), (xa - .438, b - .245, z + .115), (xa - .398, b - .245, z + .13)], .0125, 9), CUIR, w=2)
    E = S['ecrans'] = dict(combine=[xa - .442, b + .006, -zc, .270, .10125, 12.], central=[xa - .446, b + .042, .035, .330, .165, 10., 4.])
    x, y, z, l, h, i = E['combine']; C.add('laque', bloc((x + .013, y, z), (.018, h + .020, l + .022), .007, 3, R=rot('z', -i)), (.008, .008, .009)); C.add('grain', bloc((x + .045, y + h / 2 + .012, z), (.10, .016, l + .05), .007, 2), NOIR)
    x, y, z, l, h, i, v = E['central']; R = rot('y', v) @ rot('z', -i); C.add('laque', bloc((x + .012, y, z), (.018, h + .024, l + .028), .008, 3, R=R), (.008, .008, .009)); C.add('grain', bloc((x + .055, y - .03, z), (.09, .09, l * .7), .02, 2), NOIR)
    C.add('grain', bloc((xa - .406, b - .238, .035), (.030, .058, .300), .008, 2), ANTH)
    for z in (-.075, .035, .145): C.add('alu', face_x(revolve([(.0005, .022), (.0190, .022), (.0215, .018), (.0225, 0)], 26), (xa - .420, b - .238, z)), CLAIR, w=2.6); C.add('grain', face_x(revolve([(.0235, .012), (.0255, .011), (.0265, 0)], 26), (xa - .420, b - .238, z)), NOIR, w=2.6)
    for z in (-.034, -.006, .076, .104): C.add('grain', bloc((xa - .424, b - .238, z), (.008, .030, .022), .003, 1), GRIS)

def sport(C, S):
    """planche basse en aile, tournée vers le conducteur : visière au-dessus du combiné, écran vertical fondu dans la console"""
    xa = S['xw']; hw = S['hw']; Z = np.linspace(.15 - hw, hw - .15, 37); W = lambda z: -.075 * (np.abs(z) / .8) ** 2.4; b = float(S['belt'](.9)) - .06; zc = S['hab']['av'][1]
    dy = lambda z: -.022 * sm(-.05, .35, z)
    C.add('cuir', profil(curve([(xa + .02, b + .016), (xa - .22, b + .020), (xa - .37, b + .006), (xa - .418, b - .022), (xa - .412, b - .044), (xa - .385, b - .052)], 20), Z, W, dy), NOIR)
    C.add('alu', profil([(xa - .386, b - .052), (xa - .396, b - .055), (xa - .397, b - .060), (xa - .386, b - .063)], Z, W, dy, crease=20), CLAIR); C.add('lueur', profil([(xa - .3865, b - .0635), (xa - .3885, b - .0675)], Z, W, dy), (.90, .30, .22))
    C.add('laque', profil([(xa - .386, b - .064), (xa - .358, b - .066), (xa - .358, b - .088), (xa - .388, b - .090)], Z, W, dy, crease=15), (.008, .008, .009))
    C.add('tissu', profil(curve([(xa - .388, b - .090), (xa - .412, b - .104), (xa - .410, b - .140), (xa - .372, b - .170)], 12), Z, W, dy), CUIR)
    C.add('grain', profil(curve([(xa - .372, b - .170), (xa - .392, b - .184), (xa - .390, b - .220), (xa - .340, b - .300), (xa - .10, b - .39)], 14), Z, W, dy), ANTH)
    for z in (.02 - hw + .22, .44, hw - .24): C.add('laque', bloc((xa - .380 + float(W(z)), b - .077 + float(dy(z)), z), (.014, .022, .006), .002, 1), GRIS)
    E = S['ecrans'] = dict(combine=[xa - .440, b - .008, -zc, .300, .1125, 18.], central=[xa - .455, b - .020, .020, .280, .140, 20., 12.])
    x, y, z, l, h, i = E['combine']; C.add('laque', bloc((x + .013, y, z), (.018, h + .016, l + .018), .007, 3, R=rot('z', -i)), (.008, .008, .009))
    vis = lambda P: np.stack([P[:, 0], P[:, 1] - .040 * (np.abs(P[:, 2]) / .19) ** 3, P[:, 2]], 1); C.add('cuir', bloc((x + .062, y + h / 2 + .018, z), (.150, .020, .380), .009, 3, (1, 1, 10), None, vis), NOIR)
    x, y, z, l, h, i, v = E['central']; R = rot('y', v) @ rot('z', -i); C.add('laque', bloc((x + .012, y, z), (.016, h + .018, l + .020), .007, 3, R=R), (.008, .008, .009)); C.add('grain', bloc((x + .070, y - .045, z), (.10, .06, .20), .02, 2), NOIR)
    for k in range(4): C.add('alu', bloc((xa - .418, b - .150, -.055 + k * .050), (.012, .026, .012), .004, 2), CLAIR)      # basculeurs
    if S['hab'].get('levier'):
        sol = S['hab']['sol']; c0 = np.array([xa - .66, sol + .345, 0]); C.add('alu', tube([c0 - [0, .03, 0], c0 + [-.012, .050, 0]], .0070, 8), CLAIR, w=2.4); C.add('cuir', bloc(c0 + [-.016, .072, 0], (.040, .044, .042), .018, 5), NOIR, w=2.4); C.add('cuir', bloc(c0 - [.0, .012, 0], (.085, .035, .080), .016, 3, (1, 1, 1), None, lambda P: P * np.stack([1 - .4 * np.clip(P[:, 1] / .017, 0, 1), 1 + 0 * P[:, 1], 1 - .4 * np.clip(P[:, 1] / .017, 0, 1)], 1)), ANTH)

def ancienne(C, S):
    """planche des années 2000 : casquette ronde sur le combiné, bloc central à autoradio et molettes, grands aérateurs"""
    xa = S['xw']; hw = S['hw']; Z = np.linspace(.15 - hw, hw - .15, 33); W = lambda z: -.030 * (np.abs(z) / .8) ** 2; b = float(S['belt'](.9)) - .06; zc = S['hab']['av'][1]
    C.add('grain', profil(curve([(xa + .02, b + .012), (xa - .22, b + .016), (xa - .35, b - .002), (xa - .404, b - .050), (xa - .408, b - .110), (xa - .392, b - .150)], 24), Z, W), NOIR)
    C.add('grain', profil(curve([(xa - .392, b - .150), (xa - .398, b - .165), (xa - .400, b - .235), (xa - .350, b - .330), (xa - .10, b - .42)], 16), Z, W), ANTH)
    E = S['ecrans'] = dict(combine=[xa - .436, b - .012, -zc, .270, .10125, 16.], central=[xa - .428, b - .172, .0, .170, .085, 12., 0.])
    x, y, z, l, h, i = E['combine']; C.add('grain', bloc((x + .030, y - .004, z), (.050, h + .030, l + .044), .018, 4, R=rot('z', -i)), NOIR)
    vis = lambda P: np.stack([P[:, 0], P[:, 1] - .060 * (np.abs(P[:, 2]) / .18) ** 2.6, P[:, 2]], 1); C.add('grain', bloc((x + .040, y + h / 2 + .026, z), (.150, .022, .360), .010, 3, (1, 1, 10), None, vis), NOIR)
    x, y, z, l, h, i, v = E['central']; C.add('grain', bloc((x + .030, y - .030, 0), (.050, .270, .235), .020, 4, R=rot('z', -i)), ANTH); C.add('laque', bloc((x + .008, y, 0), (.012, h + .012, l + .014), .004, 3, R=rot('z', -i)), (.008, .008, .009))
    for q in (-.070, 0, .070): p = (x - .008 + .085 * .21, y - .085, q); C.add('grain', face_x(revolve([(.0005, .024), (.0170, .024), (.0200, .018), (.0215, 0)], 24), p), GRIS, w=2.4)
    for z in (.02 - hw + .21, -.062, .062, hw - .23):
        yy = b - .078 if abs(z) < .1 else b - .070; xx = xa - .404 + float(W(z)); C.add('laque', bloc((xx + .002, yy, z), (.014, .066, .104), .016, 3), (.006, .006, .007))
        for k in (-1, 0, 1): C.add('grain', bloc((xx - .006, yy + k * .017, z), (.008, .004, .092), .0015, 1), GRIS)
    C.add('grain', bloc((xa - .402, b - .235, hw - .42), (.014, .100, .380), .012, 3), ANTH)

def reperes(C, S, Sm, _=None):
    """réglages de la vue intérieure (CATALOG[id].hab), calculés : œil, volant, écrans, rétroviseurs, essuie-glaces"""
    import cars as c
    E = S['ecrans']; xw = S['xw']; zc = S['hab']['av'][1]; cb = E['combine']; b = float(S['belt'](.9)) - .06; ex, ey, ez = xw - 1.230, b + .222, -zc; xm = xw - .30; y = float(S['belt'](xm)) + .062; p, n = c.surf(Sm['rm'], xm, y - .07); zg = p[2] + .100; r3 = lambda L: [round(float(q), 4) for q in L]; xt = S['xt']; xg = xm - .112
    return dict(volant=r3([cb[0] - .226, b - .160, ez]), incl=.40, oeil=r3([ex, ey, ez]), combine=r3(cb + [0]), central=r3(E['central']), retro=dict(g=r3([-zg - ez, y + .012 - ey, -(xg - ex)]), d=r3([zg - ez, y + .012 - ey, -(xg - ex)]), c=r3([-ez - .09, min(ey + .235, float(S['roofy'](xt)) - .150) - ey, -.60])), essuie=r3([S['cowl_y'] - ey + .010, -(xw - ex) + .012]))

CUIR = ANTH; POUTRE = CLAIR; DEFAUT = dict(NOIR=NOIR, ANTH=ANTH, GRIS=GRIS, SABLE=SABLE, CLAIR=CLAIR, CUIR=ANTH, POUTRE=CLAIR)
def exporter(S, Sm, chemin, sol=.335):
    """S : volume du modèle ; Sm : résultat de moderne.make (maillage de caisse) ; S['hab'] : réglages propres au modèle"""
    H = dict(sol=sol, av=(.015, .37, .52), ar=(-.955, .40, .54), planche=planche, console=console, volant={}, couleurs={}); H.update(S.get('hab', {})); S['hab'] = H; sol = H['sol']; globals().update({**DEFAUT, 'CUIR': H['couleurs'].get('ANTH', ANTH), **H['couleurs']})
    for k in ('planche', 'console'): H[k] = globals()[H[k]] if isinstance(H[k], str) else H[k]
    if not H['av'][0]: H['av'] = (S['xw'] - 1.180, *H['av'][1:])                # siège avant : distance constante à la planche
    C = Car(); H['planche'](C, S); H['console'](C, S, sol); volant(C, **H['volant']); portes(C, S, sol); ciel(C, S, sol); plancher(C, S, sol)
    x, z0, w = H['av']; X, z1, W_ = H['ar']
    for z in (-z0, z0): siege(C, x, sol + .265, z, w, False, H.get('baquet'), S['roofy'])
    for z in (-z1, z1): hr = siege(C, X, sol + .265, z, W_, True, False, S['roofy']) or .56
    e = 2 * z1 - W_ + .01; C.add('tissu', bloc((X + .02, sol + .270, 0), (.46, .13, e), .045, 3, (1, 1, 1), rot('z', 6)), SABLE); C.add('tissu', bloc((X - .235 - hr * .17, sol + .350 + hr * .446, 0), (.12, hr * .893, e), .045, 3, (1, 1, 1), rot('z', 20)), SABLE); C.add('grain', bloc((X - .335 - hr * .20, sol + .300 + hr * .393, 0), (.04, hr * 1.107, 2 * z1 + W_ - .04), .02, 2, R=rot('z', 20)), NOIR)
    capot(C, S, Sm['rm']); C.parts = [q if q[5] != 0 else (*q[:5], 1., *q[6:]) for q in C.parts]
    n = C.export(chemin, 0, .36); import json; print('habitacle', n, 'triangles', __import__('os').path.getsize(chemin) // 1024, 'Ko', json.dumps(S['ecrans']), 'xw %.3f' % S['xw']); return reperes(C, S, Sm, os.path.basename(chemin).replace('_int.glb', '') if 0 else None)

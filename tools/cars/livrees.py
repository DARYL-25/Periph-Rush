# Marquages : bandes et damiers découpés dans la carrosserie, textes en décalcomanies (lisibles des deux côtés).
import numpy as np, os
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt, map_coordinates
from carkit import *
from body import *

DV = '/usr/share/fonts/truetype/dejavu/DejaVuSans'
POLICES = {'étroit': ('/tmp/cars/bc700.ttf', DV + 'Condensed-Bold.ttf'), 'large': (DV + '-Bold.ttf',), 'maigre': (DV + '.ttf',)}
def font(px, st='étroit'):
    for f in POLICES[st]:
        if os.path.exists(f): return ImageFont.truetype(f, px)

def champ(txt, st='étroit'):
    """texte → champ de distance signé (en hauteurs de capitale), largeur"""
    F = font(260, st); b = F.getbbox(txt); cap = F.getbbox('H'); H = cap[3] - cap[1]; w = b[2] - b[0]; pad = 40; I = Image.new('L', (w + 2 * pad, H + 2 * pad + 60)); ImageDraw.Draw(I).text((pad - b[0], pad - cap[1]), txt, 255, F); a = np.asarray(I) > 127
    d = (distance_transform_edt(a) - distance_transform_edt(~a)) / H; return d, w / H, H, pad

def patch(m, keep, fine):
    """copie des faces de carrosserie choisies, subdivisées"""
    F = m.F[keep]; u, inv = np.unique(F, return_inverse=True); q = Mesh(m.P[u], inv.reshape(-1, 3)); q.N = m.N[u].copy()
    for _ in range(fine):
        e = np.sort(np.concatenate([q.F[:, [0, 1]], q.F[:, [1, 2]], q.F[:, [2, 0]]]), 1); U, i = np.unique(e, axis=0, return_inverse=True); i = i.ravel() + len(q.P); k = len(q.F); a, b, c = i[:k], i[k:2 * k], i[2 * k:]; n = q.N[U[:, 0]] + q.N[U[:, 1]]
        q.P = np.vstack([q.P, (q.P[U[:, 0]] + q.P[U[:, 1]]) / 2]); q.N = np.vstack([q.N, n / np.linalg.norm(n, axis=1)[:, None]]); f = q.F; q.F = np.vstack([np.stack([f[:, 0], a, c], 1), np.stack([a, f[:, 1], b], 1), np.stack([c, b, f[:, 2]], 1), np.stack([a, b, c], 1)])
    q.R = np.zeros(len(q.F), int); return q

def decal(C, S, m, face, sdf, box, col, h, lod=2, zones=(0, 23), up=.003, cotes=(1, -1), cote1=False):
    """sdf(u, v) > 0 dans le motif ; box = demi-largeur, demi-hauteur autour du centre (cx, cy) ; face : cote / arriere / avant"""
    L = S['lod']
    if L > lod: return
    cx, cy, bw, bh = box; up = up * (1, 1, 2.5, 5)[L]; bud = int(np.clip(700 * bw * 2 / .9, 160, 900) * (1.2, 1, .35, .2)[L])
    c = m.P[m.F].mean(1); n = m.N[m.F].mean(1); okz = ~np.isin(m.R, (1, 2, 3, 4, 5, 6, 7, 13, 14, 15, 16, 11, 21, 22, 10)) if zones == (0, 23) else np.isin(m.R, zones); fine = 2 if h < .10 else 1
    if face == 'cote':
        k = okz & (np.abs(c[:, 0] - cx) < bw + .03) & (np.abs(c[:, 1] - cy) < bh + .03) & (n[:, 2] > .3)
        if not k.any(): return
        for s in cotes:
            q = patch(m, k, fine); q.split(sdf(s * (q.P[:, 0] - cx), q.P[:, 1] - cy), 1); f = q.F[q.R == 1]
            if len(f): f = simplify(q.P, q.N, f, bud, wn=.05); P = (q.P + q.N * up) * [1, 1, s]; C.add(col if isinstance(col, str) else 'det', (P, q.N * [1, 1, s], f if s > 0 else f[:, ::-1]), None if isinstance(col, str) else col, w=99., lod=lod)
    elif face == 'capot':                                                 # à plat sur le capot, lisible de face ; cx en travers, cy le long de la voiture
        k = okz & (np.abs(c[:, 0] - cy) < bh + .03) & (np.abs(c[:, 2]) < abs(cx) + bw + .03) & (n[:, 1] > .5) & (c[:, 1] > .7)
        if not k.any(): return
        for s in (1, -1):
            q = patch(m, k, fine); q.split(sdf(-q.P[:, 2] * s - cx, cy - q.P[:, 0]), 1); f = q.F[q.R == 1]
            if len(f): f = simplify(q.P, q.N, f, bud // 2, wn=.05); C.add('det', ((q.P + q.N * up) * [1, 1, s], q.N * [1, 1, s], f if s > 0 else f[:, ::-1]), col, w=99., lod=lod)
    else:
        sg = -1 if face == 'arriere' else 1; k = okz & (np.abs(c[:, 1] - cy) < bh + .03) & (c[:, 2] < abs(cx) + bw + .03) & (n[:, 0] * sg > .25)
        if not k.any(): return
        for s in (1, -1):                                                 # deux moitiés, u continu à travers l'axe
            q = patch(m, k, fine); u = q.P[:, 2] * s * (1 if face == 'arriere' else -1); q.split(sdf(u - cx, q.P[:, 1] - cy), 1); f = q.F[q.R == 1]
            if len(f): f = simplify(q.P, q.N, f, bud // 2, wn=.05); P = (q.P + q.N * up) * [1, 1, s]; C.add(col if isinstance(col, str) else 'det', (P, q.N * [1, 1, s], f if s > 0 else f[:, ::-1]), None if isinstance(col, str) else col, w=99., lod=lod)

def texte(C, S, m, face, txt, x, y, h, col, lod=2, st='étroit', gras=0., pente=0., **k):
    d, w, H, pad = champ(txt, st); d = d + gras
    def f(u, v): X = ((u - pente * v) / h + w / 2) * H + pad; Y = (.5 - v / h) * H + pad; return map_coordinates(d, [Y, X], order=1, cval=-1) * h
    decal(C, S, m, face, f, (x, y, w * h / 2 + gras * h + pente * h, h / 2 + gras * h), col, h, lod, **k)

def forme(C, S, m, face, poly, col, lod=2, r=0, **k):
    """polygone en mètres (x ou z, y) ; symétrique d'un flanc à l'autre"""
    p = np.asarray(poly, float); c = (p.min(0) + p.max(0)) / 2; b = (p.max(0) - p.min(0)) / 2; q = p - c
    if face == 'cote':
        f = lambda u, v: sd_poly(np.stack([u, v], 1), q, r)
        for s in (1,): decal_sym(C, S, m, lambda P: sd_poly(P[:, :2], p, r), c, b, col, lod, **k)
    else: decal(C, S, m, face, lambda u, v: sd_poly(np.stack([u, v], 1), q, r), (c[0], c[1], b[0], b[1]), col, .3, lod, **k)

def decal_sym(C, S, m, f, c, b, col, lod=2, zones=(0, 23), up=.0022):
    L = S['lod']
    if L > lod: return
    g = m.P[m.F].mean(1); n = m.N[m.F].mean(1); k = np.isin(m.R, zones) & (np.abs(g[:, 0] - c[0]) < b[0] + .03) & (np.abs(g[:, 1] - c[1]) < b[1] + .03) & (n[:, 2] > .2)
    if not k.any(): return
    q = patch(m, k, 0); q.split(f(q.P), 1); F = q.F[q.R == 1]
    if len(F): F = simplify(q.P, q.N, F, (400, 260, 90, 40)[L], wn=.05); C.add('det', (q.P + q.N * up * (1, 1, 2.5, 5)[L], q.N, F), col, w=99., lod=lod, mirror=True)

# ---------- motifs découpés dans la carrosserie (symétriques)
BL, RO, JA, VE, OR = (.012, .055, .42), (.52, .012, .018), (.85, .62, .02), (.02, .26, .07), (.90, .25, .01); BC = (.82, .83, .84); FO = (.012, .016, .035)
def bande(m, z, f, how='sideA', mask=lambda m: m.N[:, 2] - .12): zone(m, how, f, z, only=(0, 23, 24), mask=mask)
def damier(m, z, y0, n, c, x0, x1, how='sideA'):
    """cases alternées de côté c sur n rangées"""
    def f(Q):
        i, j = (Q[:, 0] - x0) / c, (Q[:, 1] - y0) / c; a, b = np.floor(i), np.floor(j); d = np.minimum(.5 - np.abs(i - a - .5), .5 - np.abs(j - b - .5)) * c; return np.where((a + b) % 2 == 0, d + 1e-6, -d - 1e-6)
    zone(m, how, lambda Q: np.minimum(f(Q), np.minimum(np.minimum(Q[:, 1] - y0, y0 + n * c - Q[:, 1]), np.minimum(Q[:, 0] - x0, x1 - Q[:, 0]))), z, only=(18,))
def chevrons(m, z0, z1, y0, y1, x1, p=.30):
    """panneau arrière à bandes obliques (z0 fond, z1 bandes)"""
    re = lambda m: -m.N[:, 0] - .45; w = lambda Q: np.minimum(np.minimum(Q[:, 1] - y0, y1 - Q[:, 1]), x1 - Q[:, 0]); zone(m, 'zy', w, z0, only=(0, 23, 24), mask=re)
    zone(m, 'zy', lambda Q: np.minimum(w(Q), (p / 4 - np.abs((Q[:, 1] + Q[:, 0]) % p - p / 2)) * .7), z1, only=(z0,), mask=re)

def rampe(C, S, x, w=1.10, col=(.02, .10, .75), cy=.0):
    """rampe lumineuse basse : semelle noire, blocs optiques, centre blanc"""
    y = float(S['roofy'](x)) + .012 + cy; tp = lambda P: np.stack([P[:, 0] - .10 * np.abs(P[:, 2]) ** 2, P[:, 1], P[:, 2]], 1); D = (.02, .02, .022)
    C.add('det', outw(rbox((x, y + .012, 0), (.27, .030, w), .012, 2, None, tp)), D)
    for s in (1, -1): C.add('det', outw(rbox((x, y + .058, 0), (.235, .066, w * .34), .022, 2, None, lambda P, s=s: tp(P + [0, 0, s * w * .315]))), col)
    C.add('det', outw(rbox((x, y + .052, 0), (.20, .052, w * .24), .015, 1)), (.55, .57, .6), lod=2)

def galerie(C, S, x0, x1, charge=None):
    """galerie de toit en tubes, échelle ; charge = 'cartons'"""
    z = S['hw'] - S['g'][3][2] - .06; al = 'bright'; y = lambda x: float(S['roofy'](x)) + .06
    for zz in (-z, z): C.add(al, tube([(x, y(x), zz) for x in np.linspace(x0, x1, 5)], .014, 6), lod=2)
    for x in np.linspace(x0, x1, 5):
        C.add(al, tube([(x, y(x) + .004, a) for a in np.linspace(-z, z, 3)], .014, 6), lod=2); C.add('det', outw(rbox((x, y(x) - .035, z), (.05, .07, .04), .01, 1)), DKK, mirror=True, lod=1)
    if charge == 'echelle':
        for zz in (.12, .48): C.add(al, tube([(x, y(x) + .04, zz) for x in np.linspace(x0 + .1, x1 - .1, 5)], .017, 5), lod=2)
        for x in np.arange(x0 + .25, x1 - .2, .28): C.add(al, tube([(x, y(x) + .04, a) for a in (.12, .30, .48)], .011, 5), lod=1)
    if charge == 'cartons':
        rg = np.random.default_rng(4)
        for i, (x, zz, a, b, c) in enumerate(((x0 + .45, -.25, .7, .45, .6), (x0 + 1.15, .22, .62, .38, .75), (x0 + 1.75, -.22, .55, .50, .70), (x0 + .55, .42, .6, .30, .45), (x0 + 1.2, -.48, .5, .28, .4))): C.add('det', outw(rbox((x, y(x) + .02 + b / 2, zz), (a, b, c), .012, 1, rot('y', rg.uniform(-8, 8)))), ((.33, .21, .11), (.28, .17, .09), (.36, .24, .13))[i % 3])
DKK = (.012, .012, .013)

# ---------- livrée « Police nationale » : mots, drapeau stylisé à trois pans, coins bleu et rouge cernés de blanc
GF = (.055, .057, .062); BC2 = (.80, .81, .82); BP = (.010, .035, .40); RP = (.56, .018, .020)
def mots(C, S, m, face, x, y, h, col=BC2, col2=GF, zones=(0, 23)):
    """POLICE sur NATIONALE, puis drapeau ; x = centre du bloc"""
    k = dict(zones=zones) if zones != (0, 23) else {}
    texte(C, S, m, face, 'POLICE', x, y, h, col, st='large', **k); texte(C, S, m, face, 'NATIONALE', x, y - h * 1.02, h * .60, col2, st='maigre', gras=.012, **k)
def drapeau(C, S, m, pts, h, sym=True, zones=(0, 23)):
    """trois pans inclinés, pointe vers le bas ; pts = (x gauche, y bas) ; vu de l'arrière si sym est faux"""
    x, y = pts
    for i, (q, a, b) in enumerate(((BP, 0, .34), (BC2, .30, .62), (RP, .60, 1.0))):
        w = h * .80; p = [(x + a * w + .10 * h, y + h), (x + b * w + .10 * h, y + h * (1 - .10 * i)), (x + b * w * .72, y + h * .12 * (2 - i) * .5), (x + a * w * .72, y + h * (.30 - .15 * i))]
        if sym: decal_sym(C, S, m, (lambda P, p=np.array(p): sd_poly(P[:, :2], p, .004)), np.mean(p, 0), (w * .4, h * .55), q, zones=zones, up=.0028 + i * .0006)
        else: forme(C, S, m, 'arriere', p, q, zones=zones, up=.0028 + i * .0006)
def coin(C, S, m, face, p, col, lis=.012, **k):
    """aplat coloré cerné d'un filet blanc"""
    p = np.asarray(p, float); f = lambda d: (lambda P: sd_poly(P[:, :2], p, .030) + d); c = (p.min(0) + p.max(0)) / 2; b = (p.max(0) - p.min(0)) / 2 + lis
    if face == 'cote': decal_sym(C, S, m, f(lis), c, b, BC2, **k); decal_sym(C, S, m, f(0), c, b, col, up=.0034, **k)
    else:
        for d, q, u in ((lis, BC2, .003), (0, col, .0042)): decal(C, S, m, face, lambda U, V: sd_poly(np.stack([U, V], 1), p - c, .010) + d, (c[0], c[1], b[0], b[1]), q, .3, up=u, **k)
def carres(C, S, m, y, z0, pas, c=.05, n=8, **k):
    for i in range(n): forme(C, S, m, 'arriere', [(z0 + i * pas - c / 2, y - c / 2), (z0 + i * pas + c / 2, y - c / 2), (z0 + i * pas + c / 2, y + c / 2), (z0 + i * pas - c / 2, y + c / 2)], BP if i < n - 2 else (BC2 if i == n - 2 else RP), lod=1, **k)
def dome(C, x, y, z, col=(.02, .10, .75), r=.055, h=.10, mir=True):
    p = revolve([(.0005, h), (r * .55, h * .97), (r * .9, h * .78), (r, h * .3), (r, 0)], 20, crease=50); P, N, F = p; R = rot('x', -90); q = (P @ R.T + [x, y, z], N @ R.T, F); C.add('det', outw(q), col, mirror=mir, lod=2)
    b = revolve([(r * 1.15, .012), (r * 1.15, -.03)], 16); C.add('det', outw((b[0] @ R.T + [x, y, z], b[1] @ R.T, b[2])), DKK, mirror=mir, lod=1)

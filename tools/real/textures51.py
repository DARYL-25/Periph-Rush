"""v51 — parements revus d'après docs/SURVEY-v51.md (dessins originaux ; aucun pixel de Street View). Reprend textures.py, remplace les couches citées, écrit dans assets/real51/.
Usage : EZPKG=… python3 tools/real/textures51.py [planche.jpg]"""
import os, sys, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import textures as X
from textures import *
from PIL import Image
L = X.L; PKG = os.environ.get('EZPKG', '/tmp/npm/ez/package/src'); PH = {}
def ph(n):
    """détail photographique (ez-tree, MIT) réduit à sa luminance, moyenne 1"""
    if n not in PH: im = cv2.cvtColor(cv2.imread(f'{PKG}/{n}'), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255; im = cv2.resize(im, (N, N), interpolation=cv2.INTER_AREA); PH[n] = im / (cv2.GaussianBlur(np.pad(im, 200, mode='wrap'), (0, 0), 60)[200:-200, 200:-200] + 1e-3)
    return PH[n]
ROC = 'app/public/dirt_color.jpg'
def lay(f): L[f.__name__[2:]] = f; return f
def coul(t, seed, k, col=0x2f2b25, fx=26):   # coulures verticales venues de la tête du mur
    m = np.clip(fbm(fx, seed, 4, fy=1) * 1.9 - .95, 0, 1) * np.clip(1.15 - np.linspace(0, 1, N)[:, None] * .95, 0, 1); t.tint(col, m * k); return t
def ashlar(col, rows, seed, wmin, wmax, var=.2, joint=0x9a907f, j=2.4, teinte=.5, relief=1., sale=.3):
    """moellons rectangulaires en assises régulières : hauteurs voisines, longueurs variables, joints pleins au mortier"""
    r = np.random.RandomState(seed); t = Tex(col, .95); rock = ph(ROC); hs = r.uniform(.86, 1.14, rows); hs *= N / hs.sum(); D = np.zeros((N, N), np.float32); H = np.zeros((N, N), np.float32); y = 0.
    base = hexc(col); T3 = [np.array(v, np.float32) for v in ((1.05, 1.0, .93), (.97, 1.0, 1.04), (1.06, .98, .92), (1.0, 1.0, 1.0))]
    for hh in hs:
        y0, y1 = int(round(y)), int(round(y + hh)); y += hh; ws = []
        while sum(ws) < N: ws.append(r.uniform(wmin, wmax))
        ws = np.array(ws) * N / sum(ws); off = r.randint(N); x = 0.
        for w in ws:
            x0, x1 = int(round(x)), int(round(x + w)); x += w; h, wd = y1 - y0, x1 - x0; yy, xx = np.mgrid[0:h, 0:wd].astype(np.float32); wob = r.uniform(-.8, .8, 4); d = np.minimum(np.minimum(xx + wob[0], wd - 1 - xx + wob[1]), np.minimum(yy + wob[2], h - 1 - yy + wob[3])) - j * .5; m = np.clip(d / 1.6, 0, 1); e = np.clip(d / 9, 0, 1) ** .55
            a, b = r.randint(N - h), r.randint(N - wd); tx = rock[a:a + h, b:b + wd]; tx = cv2.GaussianBlur(tx, (0, 0), 1.1); big = cv2.GaussianBlur(rock[a:a + h, b:b + wd], (0, 0), 7); k = 1 + r.uniform(-var, var) * (.6 if r.rand() < .8 else 1.4); c = T3[r.randint(4)] * teinte + 1 - teinte
            sh = 1 + .10 * np.clip(1 - yy / 6, 0, 1) - .20 * np.clip(1 - (h - 1 - yy - j) / 5, 0, 1); al = base * c * k * (.62 + .38 * tx[..., None] ** 1.3) * (.80 + .22 * e[..., None]) * sh[..., None]; al = al * m[..., None] + hexc(joint) * (.86 + .2 * tx[..., None]) * (1 - m[..., None])
            cols = (np.arange(x0, x1) + off) % N; t.a[y0:y1, cols] = al; H[y0:y1, cols] = e * (1.6 + r.uniform(0, .7)) + (big - 1) * 3.2 * m + (tx - 1) * .9 * m
    t.h = H * relief; t.ns = 1.0; t.mul(.86 + fbm(3, seed + 3, 4) * .28); t.tint(0x4a4338, np.clip(fbm(4, seed + 7, 5) * 2 - 1.05, 0, 1) * sale); coul(t, seed + 9, sale * .9); return t
@lay
def w_pierre(): return ashlar(0xbeb19c, 22, 5101, 54, 116, .12, 0xa3988a, teinte=.35)
@lay
def w_meuliere(): return ashlar(0x9c8f80, 23, 5111, 56, 104, .17, 0x7d7468, sale=.42)
@lay
def w_tague():
    t = ashlar(0xb6aea2, 20, 5121, 60, 120, .12, 0x958d82, sale=.3); return tag(t, 5, 9, 1.5)
def granit(col, seed, nx, ny, var, streak, jc, pits=.5, jw=2):
    t = Tex(col, .93); r = np.random.RandomState(seed); rock = ph(ROC); y, x = np.mgrid[0:N, 0:N]; ix, iy = np.minimum(x * nx // N, nx - 1), np.minimum(y * ny // N, ny - 1); v = r.rand(ny, nx)[iy, ix].astype(np.float32); w = r.rand(ny, nx)[iy, ix].astype(np.float32)[..., None]
    fx, fy = x % (N / nx), y % (N / ny); j = ((fx < jw) | (fy < jw)).astype(np.float32); t.a *= 1 + (w - .5) * np.array([.03, .0, -.04], np.float32); t.mul((1 - var / 2 + v * var) * (.86 + .14 * cv2.GaussianBlur(rock, (0, 0), 1.3)) * (.88 + fbm(4, seed + 1, 4) * .24) + grain(seed, .022))
    p = np.clip((fbm(180, seed + 5, 2) - .74) * 9, 0, 1); t.mul(1 - p * pits * .3); t.h = (1 - j) * 1.3 + v * .35 - p * 1.4 * pits + (rock - 1) * .5; t.tint(jc, j * .75); coul(t, seed + 6, streak, 0x2c2924, 30); coul(t, seed + 8, streak * .8, 0x6b6152, 14); return t
@lay
def w_dalles(): return granit(0xc2b19d, 5201, 6, 11, .12, .55, 0x5e564b)
@lay
def w_dallesGris():
    t = granit(0xb9b2a5, 5211, 10, 12, .12, .42, 0x777065, .3); r = np.random.RandomState(9)
    for k in range(7): x0, y0 = r.randint(10), r.randint(12); w, h = r.randint(1, 4), r.randint(1, 3); t.a[int(y0 * N / 12) + 2:int((y0 + h) * N / 12), int(x0 * N / 10) + 2:int((x0 + w) * N / 10)] *= r.uniform(1.03, 1.12)
    return t
@lay
def w_dallesTag(): return tag(granit(0xbcad9a, 5221, 6, 11, .12, .6, 0x5e564b), 470, 5, 1.8, (0x8fc0d6, 0xdad7d0, 0x26262a, 0x8fc0d6))
def cailloux(col, seed):   # gravillon lavé : graviers clairs et sombres serrés
    t = Tex(col, .97); r = np.random.RandomState(seed); t.a *= .72; n = 60000; xs, ys, s, g = r.randint(N, size=n), r.randint(N, size=n), r.uniform(1.2, 3.2, n), r.uniform(.68, 1.28, n)
    for x, y, q, k in zip(xs, ys, s, g): c = hexc(col) * k * np.array([1 + (k - 1) * .1, 1, 1 - (k - 1) * .12]); cv2.ellipse(t.a, (int(x), int(y)), (int(q) + 1, int(q * .75) + 1), int(x * 7 % 180), 0, 360, np.clip(c, 0, 1).tolist(), -1); cv2.circle(t.h, (int(x), int(y)), int(q), float(k), -1)
    t.a = cv2.GaussianBlur(t.a, (0, 0), .7); t.mul(.8 + fbm(4, seed + 2, 4) * .4); return t
@lay
def w_lave():           # Montrouge : grands panneaux de gravillon lavé brun, montants et bandeaux lisses, coulures blanches par endroits
    t = cailloux(0x8f8274, 5301)
    for x in (0, 512): t.rect(x, 0, x + 34, N, 0x8a8074, h=2.4); t.rect(x + 34, 0, x + 38, N, 0x2e2923, h=-3); t.rect(x + 14, 0, x + 18, N, 0x2e2923, h=-2)
    t.rect(0, 0, N, 26, 0x857b6f, h=2.6); t.shade(0, 26, N, 58, .55, 1); t.rect(0, 905, N, N, 0x8f867a, h=2.2); t.tint(0xb7b0a4, np.clip(fbm(5, 5304, 5) * 2.6 - 1.75, 0, 1) * .55); t.mul(1 + (fbm(9, 5305) - .5) * .3 + grain(8, .03)); return coul(t, 5306, .4)
@lay
def w_carrelage():      # Châtillon : carreaux vert d'eau, bandes noires, pans tombés laissant le mortier gris quadrillé
    t = Tex(0xa2b1a2, .3); r = np.random.RandomState(3); nx, ny = 34, 44; bw, bh = N / nx, N / ny; y, x = np.mgrid[0:N, 0:N]; c = np.minimum((x / bw).astype(int), nx - 1); w = np.minimum((y / bh).astype(int), ny - 1); v = r.rand(ny, nx)[w, c].astype(np.float32); blk = (w % 11) % 5 == 1; blk |= (w % 11) == 7
    t.tint(0x2b3032, blk * .95); t.mul(.90 + v * .16); q = np.zeros((ny, nx), np.float32); q[18:44, 2:15] = 1; q[30:44, 15:21] = 1; q[24:30, 15:18] = 1; q[36:44, 25:31] = 1; q[12:18, 5:10] = 1; m = q[w, c]
    g = Tex(0xa9a59c, .95); g.mul(.84 + .3 * fbm(30, 5312, 4) + grain(6, .05)); fx, fy = x % bw, y % bh; g.mul(1 - ((fy % 6) < 2) * .12); t.a = t.a * (1 - m[..., None]) + g.a * m[..., None]; t.r = np.where(m > .5, .95, t.r); jj = ((fx < 1.7) | (fy < 1.7)).astype(np.float32); t.tint(0x5f655c, jj * .75 * (1 - m)); t.h = (1 - jj) * .8 * (1 - m) + v * .3 - m * 2.5
    e = m - cv2.erode(m, np.ones((5, 5))); t.mul(1 - e * .45); return coul(t, 5313, .35)
@lay
def w_lisse():          # voiles de béton banchés par panneaux, gris beige sali, coulures sombres en tête
    t = Tex(0xaaa192, .93); rock = ph(ROC); t.mul(.82 + .1 * cv2.GaussianBlur(rock, (0, 0), 1.2) + fbm(5, 5321, 5) * .22 + grain(4, .02)); r = np.random.RandomState(5322); n = 5; W5 = N / n
    for i in range(n): a, b = int(i * W5), int((i + 1) * W5); t.a[:, a:b] *= r.uniform(.9, 1.08); t.rect(a, 0, a + 3, N, 0x5a5348, h=-2)
    t.rect(0, 610, N, 613, 0x6b6357, h=-1); p = np.clip((fbm(170, 5325, 2) - .76) * 9, 0, 1); t.mul(1 - p * .25); t.h += (rock - 1) * .5 - p; coul(t, 5326, .75, 0x35312a, 18); t.tint(0xc9c1b2, np.clip(fbm(14, 5327, 3, fy=2) * 2 - 1.35, 0, 1) * .5); return t
@lay
def w_dba():            # murets de rive et du terre-plein : béton ancien, granulat apparent, tête moussue et brune
    t = cailloux(0xa09482, 5331); b = Tex(0xa09480, .96); b.mul(.8 + .16 * ph(ROC) + fbm(6, 5332, 5) * .18 + grain(7, .03)); m = np.clip(fbm(5, 5333, 5) * 2.2 - .55, 0, 1)[..., None]; t.a = t.a * (1 - m) * 1.05 + b.a * m; t.h = t.h * (1 - m[..., 0]) * .6 + (ph(ROC) - 1) * m[..., 0]; g = np.linspace(0, 1, N)[:, None] * np.ones((N, N), np.float32)
    t.tint(0x4b4336, np.clip(1 - g * 5, 0, 1) * .5); t.tint(0x4a4236, g ** 3 * .45); t.tint(0x5d6142, np.clip(fbm(8, 5334, 5) * 2.2 - 1.25, 0, 1) * .4); coul(t, 5335, .5, 0x39332a, 34); t.rect(0, 0, 5, N, 0x3d362d, h=-3); t.ns = .8; return t
@lay
def w_crenel():         # Montrouge, rive extérieure : clôture à redans, haut clair voûté, bas en gravillon brun
    t = cailloux(0x8d7c69, 5341); u = Tex(0xcfc3ad, .9); u.mul(.86 + fbm(6, 5342, 5) * .24 + grain(3, .02)); y, x = np.mgrid[0:N, 0:N]
    for i in range(4):
        a = i * 256; cx = a + 146; arc = (x > a + 40) & (x < a + 252) & (y > 440 + ((x - cx) / 106.) ** 2 * 70); m = ((x >= a) & (x < a + 256) & ~arc).astype(np.float32)[..., None]; t.a = t.a * (1 - m) + u.a * m; t.h = t.h * (1 - m[..., 0]) + m[..., 0] * 3; t.rect(a, 0, a + 36, N, 0xc7baa3, h=6); t.shade(a + 36, 0, a + 56, N, .62, 1, False); t.shade(a + 40, 440, a + 252, 470, .7, 1)
    t.mul(1 + (fbm(5, 5343) - .5) * .3); return coul(t, 5344, .5, 0x4d463a, 22)
@lay
def w_acoustique():     # Saint-Ouen : panneaux absorbants rouille, gris et mousse, dans des cadres de béton beige
    t = Tex(0xb8aa8e, .92); t.mul(.84 + fbm(12, 5351, 5) * .28 + grain(2, .03)); y, x = np.mgrid[0:N, 0:N]; Y = np.linspace(0, 1, N)[:, None]
    for i in range(4):
        x0, x1 = i * C + 30, i * C + C - 26; t.rect(x0 - 5, 92, x1 + 5, N - 96, 0x5f5341, h=-1.5); t.rect(x0, 98, x1, N - 102, [0x97836a, 0x8b7f6b, 0xa08a70, 0x8c7560][i], h=-2.2, rough=.97); m = np.zeros((N, N), np.float32); m[98:N - 102, x0:x1] = 1; t.mul(1 - m * (.3 - .6 * (ph(ROC) - .8) * .5)); t.tint(0x5a3a24, np.clip(fbm(4, 5352 + i, 5) * 2.4 - 1.15, 0, 1) * m * .7); t.tint(0x5b5f3a, np.clip(fbm(5, 5362 + i, 5) * 2.4 - 1.2, 0, 1) * m * np.clip(Y * 1.6 - .3, 0, 1) * .8)
        t.rect(i * C, 0, i * C + 10, N, 0x4a463e, h=-3); t.rect(i * C + 10, 0, i * C + 15, N, 0xc9bda3, h=1)
    t.ns = 1.2; return coul(t, 5371, .45, 0x3b352a, 20)
@lay
def w_tole():           # Pantin : tôle ondulée gris bleu, tags au pied
    t = Tex(0x9babb2, .5); y, x = np.mgrid[0:N, 0:N]; u = np.sin(x / N * 2 * np.pi * 56) * .5 + .5; t.a *= (.62 + .5 * u[..., None]); t.h = u * 3; r = np.random.RandomState(5381)
    for i in range(7): t.a[:, i * N // 7:(i + 1) * N // 7] *= np.array([[1, 1, 1], [.97, 1.03, .97], [1.03, 1.02, .97], [.95, 1, 1.04]][r.randint(4)]) * r.uniform(.93, 1.06)
    b = t.a.copy(); etire(t, 5382, 7, 1.7, (0x23272b, 0xdcdcd6, 0x4f7f95, 0x23272b), 2.8); k = np.clip((np.linspace(0, 1, N) - .55) * 5, 0, 1)[:, None, None]; t.a = b * (1 - k * .75) + t.a * k * .75; t.mul(.88 + fbm(4, 5383) * .24); return coul(t, 5384, .25, 0x5b4636)
_rn = L['reliefNoir']
@lay
def w_reliefNoir():     # la Villette : volutes de béton clair sur fond noirci
    t = _rn(); h = cv2.GaussianBlur(t.h, (0, 0), 2.5); h = (h - np.percentile(h, 30)) / (np.percentile(h, 97) - np.percentile(h, 30) + 1e-3); t.tint(0xc4beb2, np.clip(h * 1.3, 0, 1) * .8 * (.7 + .4 * fbm(9, 5391))); return t
def f_bb():             # Auteuil : grandes lames de bois doré horizontales
    t = Tex(0xb08a5a, .8); y, x = np.mgrid[0:N, 0:N]; r = np.random.RandomState(5601); u = (y % 34) / 34.; k = r.uniform(.86, 1.12, 40)[y // 34 % 40].astype(np.float32); bk = np.rot90(ph('lib/assets/bark/willow_color_1k.jpg')); t.a *= (k * (.8 + .22 * bk) * np.where(u < .2, .32, 1.0))[..., None].astype(np.float32); t.h = np.where(u < .2, -3., 1.).astype(np.float32)
    for i in range(2): t.rect(i * 512, 0, i * 512 + 6, N, 0x4a3a28, h=-2)
    t.mul(.86 + fbm(4, 5602) * .28); return t
L['bardageBrun'] = f_bb
@lay
def w_mosaique():       # Clignancourt : colonnes de béton, panneaux de brique orange en alternance avec des panneaux jaune pâle encadrés de béton, tagués au pied
    t = concrete(0x9a9183, 5611, .2, .4); b1 = brick(0xa8582f, 5612, 28, 64, .34, 0x6e4a34, 0x8c4526); C = N // 4
    for i in range(4):
        x0, x1 = i * C + 34, i * C + C
        if i % 2 == 0: t.a[70:N, x0:x1] = b1.a[70:N, x0:x1]; t.h[70:N, x0:x1] = b1.h[70:N, x0:x1] - 1
        else: t.rect(x0 + 20, 120, x1 - 20, N - 330, [0, 0xb9b184, 0, 0xc2ba98][i], h=-1.2, rough=.6); t.rect(x0 + 20, 120, x1 - 20, 130, 0x5a5346, h=-1)
        X.panneauxTag(t, 5620 + i, x0 + 4, x1 - 4, 560, N - 110, 1); t.rect(x0, 52, x1, 74, 0x4a463f, h=1)
    for i in range(4):
        g = np.sin(np.linspace(.25, 2.9, 40, dtype=np.float32)); S = np.s_[:, i * C:i * C + 40]; t.a[S] = hexc(0x9d9486) * (.35 + .75 * g[None, :, None]) * (1 + (fbm(30, 926)[S][..., None] - .5) * .5); t.h[S] = 4 + g[None, :] * 4
    t.tint(0x2f2a24, np.clip(np.linspace(-1.1, .9, N)[:, None], 0, 1) * .35); t.ns = 1.2; return t
def litiere(t, seed, n, k=1.):
    r = np.random.RandomState(seed); CC = [0x9a7442, 0x7b5630, 0xb0905a, 0x8a6238, 0x6b5a34, 0xa98a4e]
    for i in range(n): x, y, a = r.randint(N), r.randint(N), r.uniform(0, 180); s = r.uniform(4, 9); cv2.ellipse(t.a, (int(x), int(y)), (int(s), int(s * .55)), a, 0, 360, (hexc(CC[r.randint(6)]) * r.uniform(.6, 1.05) * k).tolist(), -1, cv2.LINE_AA)
    return t
@lay
def w_herbe():          # talus : herbe sèche couchée, touffes vertes, feuilles mortes
    a = photo(EZ + '/grass.jpg', 0x8c7d50, 1.05, 1); g = photo(EZ + '/grass.jpg', 0x5f6b37, 1.1, 1); m = np.clip(fbm(6, 5401, 6) * 2.6 - 1.05, 0, 1)[..., None]; a.a = a.a * (1 - m) + g.a * m; a.tint(0x6d5a40, np.clip(fbm(10, 5402, 5) * 2.4 - 1.25, 0, 1) * .75); litiere(a, 5403, 700); a.mul(1 + grain(3, .07, .8)); return a
@lay
def w_terre():          # bande au pied des murs : terre, feuilles, herbes rases
    t = photo(EZ + '/dirt_color.jpg', 0x7d7060, .8, 2); g = photo(EZ + '/grass.jpg', 0x66703c, 1.1, 1); m = np.clip(fbm(9, 5411, 5) * 2.8 - 1.45, 0, 1)[..., None]; t.a = t.a * (1 - m) + g.a * m; return litiere(t, 5412, 1500)
@lay
def w_sousbois(): t = photo(EZ + '/dirt_color.jpg', 0x5c5038, .9, 3); g = photo(EZ + '/grass.jpg', 0x4e5a2c, 1.1, 1); m = np.clip(fbm(7, 5421, 6) * 2.6 - 1.2, 0, 1)[..., None]; t.a = t.a * (1 - m) + g.a * m; return litiere(t, 5422, 2600, .9)
@lay
def w_trottoir():       # pied de mur : enrobé et béton usés, terre et mousse dans les creux
    t = Tex(0x8f887c, .95); t.mul(.72 + .3 * ph(ROC) + fbm(8, 5431, 5) * .2 + grain(9, .04)); t.tint(0x6b5f48, np.clip(fbm(6, 5432, 5) * 2.4 - 1.1, 0, 1) * .7); t.tint(0x5c6636, np.clip(fbm(14, 5433, 5) * 2.8 - 1.75, 0, 1) * .8); t.h = (ph(ROC) - 1) * 2
    for i in range(3): t.rect(i * 341, 0, i * 341 + 3, N, 0x5d564a, h=-1)
    return litiere(t, 5434, 160)
@lay
def w_lierre():         # vigne vierge et lierre (rameaux photographiés, ez-tree, MIT)
    im = np.asarray(Image.open(f'{PKG}/lib/assets/leaves/oak_color.png').convert('RGBA')).astype(np.float32) / 255; S0 = 200; im[..., :3] *= im[..., 3:]; im = cv2.resize(im, (S0, S0), interpolation=cv2.INTER_AREA); r = np.random.RandomState(5441); a = np.ones((N, N, 3), np.float32) * hexc(0x131a0b); h = np.zeros((N, N), np.float32)
    for i in range(1500):
        f = i / 1500; M = cv2.getRotationMatrix2D((S0 / 2, S0 / 2), 180 + r.normal(0, 40), r.uniform(.62, 1.0)); w = cv2.warpAffine(im, M, (S0, S0)); k = (.3 + .75 * f) * r.uniform(.78, 1.2); rd = r.rand() < .012; c = np.array((k * 1.0, k * .55, k * .5) if rd else (k * .74, k * .80, k * .62), np.float32); ys = np.arange(r.randint(N), r.randint(N) + 9999)[:1]; y0, x0 = r.randint(N), r.randint(N); iy, ix = np.ix_((np.arange(S0) + y0) % N, (np.arange(S0) + x0) % N); A = w[..., 3:]; a[iy, ix] = a[iy, ix] * (1 - A) + w[..., :3] * c; h[iy, ix] = h[iy, ix] * (1 - A[..., 0]) + A[..., 0] * f * 5
    t = Tex(0, .75); t.a = a; t.h = h; t.mul(.82 + fbm(4, 6) * .4); t.ns = .7; return t

if __name__ == '__main__':
    src = open(os.path.join(ROOT, 'tools', 'real', 'textures.py')).read().split("if __name__ == '__main__':")[1].replace("'assets', 'real')", "'assets', 'real51')")
    keep = open(os.path.join(ROOT, 'js', 'real-layers.js')).read(); exec('if 1:' + src); assert keep == open(os.path.join(ROOT, 'js', 'real-layers.js')).read(), 'ordre des couches modifié'

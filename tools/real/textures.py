"""v30 — textures « réalistes » du tronçon Porte d'Orléans → Porte Dauphine.
Tout est synthétisé ici (aucune image Street View ni photo tierce) d'après les parements observés sur place :
albédo 512² par couche, masque de vitrage 512², normales + rugosité 256². Façades : TOUJOURS 4 travées × 4 niveaux.
Usage : python3 tools/real/textures.py [planche.jpg]   → assets/real/{a0..a5,g0,n0}.webp + js/real-layers.js
"""
import cv2, numpy as np, os, sys, json
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
N = 1024
rs = np.random.RandomState(30)

def noise(freq, seed, n=N, fy=None):
    """bruit de valeur cubique, répétable"""
    fy = fy or freq
    r = np.random.RandomState(seed)
    g = r.rand(fy, freq).astype(np.float32)
    g = np.pad(g, ((2, 2), (2, 2)), mode='wrap')
    ys = np.arange(n, dtype=np.float32) * fy / n + 2 - .5 + .5
    xs = np.arange(n, dtype=np.float32) * freq / n + 2
    mx, my = np.meshgrid(xs, ys)
    return cv2.remap(g, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_CUBIC)

def fbm(f, seed, o=5, fy=None, gain=.55):
    s = np.zeros((N, N), np.float32); a = 1; t = 0
    for i in range(o):
        k = f * 2 ** i
        if k > N // 2: break
        s += a * noise(k, seed + i * 17, fy=(fy * 2 ** i if fy else None)); t += a; a *= gain
    return s / t

def grain(seed, amp=1, blur=0):
    g = np.random.RandomState(seed).randn(N, N).astype(np.float32)
    if blur: g = cv2.GaussianBlur(np.pad(g, 16, mode='wrap'), (0, 0), blur)[16:-16, 16:-16]; g /= g.std()
    return g * amp

def hexc(h): return np.array([(h >> 16) & 255, (h >> 8) & 255, h & 255], np.float32) / 255

class Tex:
    def __init__(s, col=0x999999, rough=.9):
        s.a = np.ones((N, N, 3), np.float32) * hexc(col); s.h = np.zeros((N, N), np.float32)
        s.r = np.full((N, N), rough, np.float32); s.g = np.zeros((N, N), np.float32); s.ns = 1.0; s.size = 6.0; s.kind = 'wall'
    def mul(s, m): s.a *= m[..., None] if m.ndim == 2 else m; return s
    def tint(s, col, m): m = np.clip(m, 0, 1)[..., None]; s.a = s.a * (1 - m) + hexc(col) * m; return s
    def rect(s, x0, y0, x1, y1, col=None, h=None, rough=None, glass=None, k=1.0):
        x0, y0, x1, y1 = [int(round(v)) for v in (x0, y0, x1, y1)]
        x0, y0 = max(0, x0), max(0, y0)
        if x1 <= x0 or y1 <= y0: return
        S = np.s_[y0:y1, x0:x1]
        if col is not None: s.a[S] = (hexc(col) if isinstance(col, int) else col) * k
        if h is not None: s.h[S] = h
        if rough is not None: s.r[S] = rough
        if glass is not None: s.g[S] = glass
    def shade(s, x0, y0, x1, y1, k0, k1, vert=True):
        x0, y0, x1, y1 = [int(round(v)) for v in (x0, y0, x1, y1)]
        y0c, x0c = max(0, y0), max(0, x0)
        S = np.s_[y0c:y1, x0c:x1]
        if s.a[S].size == 0: return
        g = np.linspace(k0, k1, s.a[S].shape[0 if vert else 1], dtype=np.float32)
        s.a[S] *= g[:, None, None] if vert else g[None, :, None]

# ---------- matières ----------
def concrete(col, seed, stain=.25, streak=.25, pores=.05, rough=.92):
    t = Tex(col, rough); m = 1 + (fbm(3, seed) - .5) * .5 * stain * 2 + (fbm(24, seed + 5) - .5) * .25 + grain(seed + 9, .035) + grain(seed + 8, .03, 1.2)
    t.mul(m)
    st = np.clip(fbm(28, seed + 40, 4, fy=2) * 1.5 - .62, 0, 1) * np.clip(1.1 - np.linspace(0, 1, N)[:, None] * .7, 0, 1)
    t.tint(0x2c2822, st * streak * 1.6)
    t.h += fbm(40, seed + 3, 4) * .35 + grain(seed + 2, .05, 1)
    p = (np.random.RandomState(seed).rand(N, N) > 1 - pores * .02).astype(np.float32); p = cv2.GaussianBlur(p, (0, 0), 1.4); p /= max(p.max(), 1e-6)
    t.mul(1 - p * .5); t.h -= p * .5
    return t

def blocks(rows, seed, wmin, wmax, joint=5, jitter=.0, irregular=0):
    """assises : renvoie (id aléatoire par bloc, distance au joint 0..1, liste)"""
    r = np.random.RandomState(seed); idm = np.zeros((N, N), np.float32); id2 = np.zeros((N, N), np.float32); d = np.zeros((N, N), np.float32)
    if isinstance(rows, int): hs = np.full(rows, N / rows)
    else: hs = np.array(rows, float) * N / sum(rows)
    y = 0
    for ri, hh in enumerate(hs):
        y0, y1 = int(round(y)), int(round(y + hh)); y += hh
        ws = []; 
        while sum(ws) < N: ws.append(r.uniform(wmin, wmax))
        ws = np.array(ws) * N / sum(ws); off = r.randint(0, N); x = 0
        for w in ws:
            x0, x1 = int(round(x)), int(round(x + w)); x += w
            sub = [(x0, y0, x1, y1)]
            if irregular and r.rand() < irregular and (y1 - y0) > 40:
                ym = (y0 + y1) // 2; sub = [(x0, y0, x1, ym), (x0, ym, x1, y1)]
            for a0, b0, a1, b1 in sub:
                yy, xx = np.mgrid[b0:b1, a0:a1]
                dd = np.minimum(np.minimum(xx - a0, a1 - 1 - xx), np.minimum(yy - b0, b1 - 1 - yy)).astype(np.float32)
                cols = (np.arange(a0, a1) + off) % N
                idm[b0:b1, cols] = r.rand(); id2[b0:b1, cols] = r.rand(); d[b0:b1, cols] = np.clip(dd / joint, 0, 1)
    return idm, id2, d

def stonewall(col, rows, seed, wmin, wmax, joint=5, var=.35, boss=1.0, jcol=0x6b6355, col2=None, irregular=0, dirt=.3):
    t = Tex(col, .95); i1, i2, d = blocks(rows, seed, wmin, wmax, joint, irregular=irregular)
    if col2: t.tint(col2, i2 ** 2)
    rough = fbm(22, seed + 1, 5); fine = fbm(80, seed + 2, 4)
    t.mul((1 - var / 2 + i1 * var) * (.72 + rough * .38 + fine * .2) + grain(seed, .04))
    t.h = (d ** .6) * (1.2 + (rough - .5) * 5 * boss + (fine - .5) * 2.4 * boss) + i2 * .5 * d
    t.tint(jcol, (1 - d) * .85)
    dr = np.clip(fbm(3, seed + 7, 4) * 1.6 - .6, 0, 1); t.tint(0x39342c, dr * dirt)
    st = np.clip(fbm(22, seed + 33, 3, fy=2) * 1.6 - .78, 0, 1); t.tint(0x1f1c18, st * dirt * 1.5)
    # ombre propre des bossages (lumière du haut)
    gy = cv2.Sobel(cv2.GaussianBlur(t.h, (0, 0), 2), cv2.CV_32F, 0, 1, ksize=3); t.mul(np.clip(1 + gy * .22, .55, 1.3)); t.ns = 1.6
    return t

def brick(col, seed, nx=40, ny=112, var=.3, jcol=0xa39a8c, col2=None):
    t = Tex(col, .92); r = np.random.RandomState(seed)
    bw, bh = N / nx, N / ny
    y, x = np.mgrid[0:N, 0:N].astype(np.float32); row = np.floor(y / bh).astype(int); xx = (x + (row % 2) * bw / 2) % N
    c = np.floor(xx / bw).astype(int) % nx; idt = r.rand(ny + 1, nx); idv = idt[row % ny, c].astype(np.float32)
    fx = (xx % bw); fy = (y % bh); d = np.minimum(np.minimum(fx, bw - fx), np.minimum(fy, bh - fy)); j = np.clip(1.4 - d, 0, 1)
    if col2: t.tint(col2, (idv > .72).astype(np.float32) * .8)
    t.mul((1 - var / 2 + idv * var) * (1 + (fbm(5, seed) - .5) * .35) + grain(seed, .03)); t.tint(jcol, j * .7); t.h = (1 - j) * .8 + idv * .15
    return t

# ---------- façades : 4 × 4 ----------
C = N // 4
GL = [0x26303a, 0x1d262f, 0x303c46, 0x3a4650]
def glassfill(t, x0, y0, x1, y1, seed, base=None, curtain=.35, k=1.0):
    r = np.random.RandomState(seed); col = hexc(base if base is not None else GL[r.randint(4)]) * k
    t.rect(x0, y0, x1, y1, col, h=-2.2, rough=.08, glass=1.0)
    w, h = x1 - x0, y1 - y0
    if r.rand() < curtain:           # voilages / stores
        c = [0xb9b3a6, 0xcfcabd, 0x8d8a84, 0xa7a7a5][r.randint(4)]; m = r.rand()
        if m < .45: hh = h * r.uniform(.25, .9); t.rect(x0, y0, x1, y0 + hh, hexc(c) * .62, glass=.45)
        else: ww = w * r.uniform(.15, .32); t.rect(x0, y0, x0 + ww, y1, hexc(c) * .55, glass=.5); t.rect(x1 - ww, y0, x1, y1, hexc(c) * .55, glass=.5)
    t.shade(x0, y0, x1, y0 + max(4, h * .16), .45, 1.0)   # ombre du linteau

def window(t, x0, y0, x1, y1, seed, frame=0xe8e6e0, fw=6, panes=2, rows=1, base=None, curtain=.35, reveal=5, sill=None, revk=.55):
    t.rect(x0 - reveal, y0 - reveal, x1 + reveal, y1 + 1, (t.a[max(0, int(y0) - 12):max(1, int(y0) - 6), int(x0):int(x1)].mean((0, 1)) * revk) if reveal else None, h=-1.2)
    glassfill(t, x0, y0, x1, y1, seed, base, curtain)
    if fw:
        for (a, b, c, d) in [(x0, y0, x1, y0 + fw), (x0, y1 - fw, x1, y1), (x0, y0, x0 + fw, y1), (x1 - fw, y0, x1, y1)]: t.rect(a, b, c, d, frame, h=-1.4, rough=.5, glass=0)
        for p in range(1, panes): xm = x0 + (x1 - x0) * p / panes; t.rect(xm - fw * .6, y0, xm + fw * .6, y1, frame, h=-1.4, rough=.5, glass=0)
        for p in range(1, rows): ym = y0 + (y1 - y0) * p / rows; t.rect(x0, ym - fw * .4, x1, ym + fw * .4, frame, h=-1.4, rough=.5, glass=0)
    if sill: t.rect(x0 - 10, y1, x1 + 10, y1 + 9, sill, h=1.2, rough=.8, glass=0); t.shade(x0 - 10, y1 + 9, x1 + 10, y1 + 26, .62, 1.0)

def cells():
    for j in range(4):
        for i in range(4): yield i, j, i * C, j * C, j * 4 + i

def curtainwall(col, mull, seed, nx=2, spandrel=None, sph=.22, mw=6, trans=7, var=.25, fins=None, hrough=.3, mid=False):
    t = Tex(col, .1); r = np.random.RandomState(seed); w = C / nx
    for j in range(4):
        for i in range(4 * nx):
            k = 1 - var / 2 + r.rand() * var; x0, y0 = i * w, j * C
            t.rect(x0, y0, x0 + w, y0 + C, hexc(col) * k, h=0, rough=.06 + r.rand() * .03, glass=1)
            t.a[int(y0):int(y0 + C), int(x0):int(x0 + w)] *= np.linspace(.8, 1.12, C, dtype=np.float32)[:, None, None]
            if r.rand() < .22: hh = C * (1 - sph) * r.uniform(.2, .8); t.rect(x0, y0 + C * sph, x0 + w, y0 + C * sph + hh, hexc(0xaab0b0) * .5, glass=.6)
        if spandrel is not None: t.rect(0, j * C, N, j * C + C * sph, spandrel, h=.4, rough=.35, glass=.25); t.shade(0, j * C + C * sph, N, j * C + C * sph + 12, .6, 1)
        t.rect(0, j * C - trans / 2, N, j * C + trans / 2, mull, h=1, rough=hrough, glass=0)
        if mid: t.rect(0, j * C + C * .62, N, j * C + C * .62 + 4, mull, h=1, rough=hrough, glass=0)
    for i in range(4 * nx): t.rect(i * w - mw / 2, 0, i * w + mw / 2, N, mull, h=1.2, rough=hrough, glass=0)
    t.rect(N - mw / 2, 0, N, N, mull, h=1.2, glass=0); t.rect(0, N - trans / 2, N, N, mull, h=1, glass=0)
    if fins: 
        for i in range(4 * nx): t.rect(i * w - fins[1], 0, i * w + fins[1], N, fins[0], h=3, rough=.5, glass=0)
    t.kind = 'facade'; t.ns = .8
    return t

def wear(t, seed, k=.22):
    st = np.clip(fbm(30, seed, 4, fy=3) * 1.5 - .7, 0, 1) * (1 - t.g); t.tint(0x3a352d, st * k); t.mul(1 + (fbm(2, seed + 4, 4) - .5) * .14); t.kind = 'facade'; return t

L = {}
def layer(f): L[f.__name__[2:]] = f; return f

@layer
def f_travertin():      # immeubles en pierre de la Porte de Gentilly : placage beige à plaques roses, fenêtres carrées
    t = stonewall(0xc9b79d, 16, 11, 90, 150, 2, .16, .12, 0xa08d76, 0xbc9c86, dirt=.1); i1, i2, _ = blocks(8, 77, 120, 220, 2); t.tint(0xa98672, (i2 > .82) * .5); t.ns = .7
    for i, j, x, y, s in cells(): window(t, x + 74, y + 66, x + 182, y + 186, s + 100, 0xe9e7e2, 6, 2, sill=0xcfc0a8)
    return wear(t, 12)
@layer
def f_hachure():        # verre + bandes de panneaux blancs striés
    t = curtainwall(0x6f8690, 0xdfe3e4, 21, 3, None, mw=4, trans=5, var=.3)
    y, x = np.mgrid[0:N, 0:N]; r = np.random.RandomState(4); idt = r.rand(4, 12)
    band = ((y % C) > C * .30); ly = ((x // 5) % 3 == 0); on = idt[(y // C), np.minimum(x // (N // 12), 11)] > .18
    m = (band & on).astype(np.float32); t.tint(0xdde2e3, m * np.where(ly, .95, .62)); t.g = np.clip(t.g - m * .72, 0, 1); t.r = np.where(m > 0, .3, t.r)
    return t
@layer
def f_resille():        # résille blanche en zigzag sur verre bleu nuit
    t = curtainwall(0x1f2b3d, 0x141b26, 31, 2, None, mw=5, trans=6, var=.5); r = np.random.RandomState(8); m = np.zeros((N, N), np.uint8); sh = np.zeros((N, N), np.uint8)
    for gy in range(16):
        for gx in range(12):
            cx, cy = (gx + .5 + (gy % 2) * .5) * N / 12, (gy + .5) * N / 16; a = r.choice([-.62, .62, -.35, .35, -.9, .9]) ; l = 46; 
            P = [(-l, -16), (l * .15, 16), (l * .1, -10), (l, 14)]; ca, sa = np.cos(a), np.sin(a)
            Q = np.array([(cx + px * ca - py * sa, cy + px * sa + py * ca) for px, py in P])
            for ox in (-N, 0, N):
                for oy in (-N, 0, N):
                    q = (Q + [ox, oy]).astype(np.int32); cv2.polylines(sh, [q + [5, 9]], False, 255, 17, cv2.LINE_AA); cv2.polylines(m, [q], False, 255, 16, cv2.LINE_AA)
    t.mul(1 - sh.astype(np.float32) / 255 * .6); mf = m.astype(np.float32) / 255; t.tint(0xd3d6d6, mf); t.mul(1 + (fbm(12, 5) - .5) * .25 * mf); t.g *= 1 - mf; t.h += mf * 5; t.r = t.r * (1 - mf) + .55 * mf; return t
@layer
def f_briqueGrise():    # résidence en brique gris-brun, grandes baies décalées, bandeaux béton blanc
    t = brick(0x7f756b, 41, 48, 128, .4, 0x8c857b, 0x5f5750); r = np.random.RandomState(5)
    for i, j, x, y, s in cells():
        w = r.choice([96, 120, 150]); o = r.randint(24, C - w - 20); glassfill(t, x + o, y + 26, x + o + w, y + C - 24, s + 7, r.choice([0x2b4152, 0x33495a, 0x25333f]), .3); t.rect(x + o, y + 26, x + o + 5, y + C - 24, 0x3c3f42, glass=0); t.rect(x + o + w * .66, y + 26, x + o + w * .66 + 5, y + C - 24, 0x3c3f42, glass=0)
    for j in range(4): t.rect(0, j * C, N, j * C + 24, 0xcfcac0, h=2.5, rough=.8, glass=0); t.shade(0, j * C + 24, N, j * C + 44, .5, 1)
    return wear(t, 42, .15)
@layer
def f_barreRose():      # barre rose à loggias
    t = concrete(0xc6a698, 51, .1, .15)
    for i, j, x, y, s in cells():
        if i % 2 == 0:
            t.rect(x + 18, y + 22, x + C - 4, y + C - 14, 0x6b5a52, h=-4); window(t, x + 70, y + 50, x + 200, y + C - 60, s, 0xeceae4, 6, 3, reveal=0); t.shade(x + 18, y + 22, x + C - 4, y + 80, .4, 1); t.rect(x + 18, y + C - 84, x + C - 4, y + C - 14, 0xd8b7a5, h=1); 
        else: window(t, x + 60, y + 70, x + 196, y + 186, s, 0xeceae4, 6, 2, sill=0xd9cfc6)
    for j in range(4): t.rect(0, j * C, N, j * C + 12, 0xddcabf, h=1)
    return wear(t, 52)
@layer
def f_vitreBrise():     # bureaux vitrés bleu-gris, bandeaux de brise-soleil horizontaux
    t = curtainwall(0x455c6c, 0xb9c2c8, 61, 2, 0x9fb0ba, .2, 5, 5, .25)
    for j in range(4):
        for k in range(5): t.rect(0, j * C + 8 + k * 9, N, j * C + 12 + k * 9, 0xd7dde0, h=2, rough=.4, glass=0)
    return t
@layer
def f_vitreBleue(): return curtainwall(0x3a5262, 0x232e37, 71, 2, 0x33475a, .16, 6, 8, .35, mid=True)
@layer
def f_vitreClaire(): return curtainwall(0x7f9dac, 0xe6eaec, 81, 1, 0xdfe5e8, .3, 9, 10, .2, hrough=.4)
@layer
def f_blancPanneau():   # panneaux blancs, bandes de fenêtres sombres
    t = concrete(0xe2e3e0, 91, .06, .12, .0, .55)
    for i, j, x, y, s in cells(): window(t, x + 26, y + 84, x + C - 26, y + 190, s, 0x4a5055, 5, 2, base=0x2c3c48, reveal=3)
    for i in range(4): t.rect(i * C - 1, 0, i * C + 2, N, 0x9a9c9a, h=-1)
    for j in range(4): t.rect(0, j * C, N, j * C + 3, 0x9a9c9a, h=-1)
    return wear(t, 92, .12)
@layer
def f_hotelJaune():     # hôtel blanc cassé à panneaux jaune-vert
    t = concrete(0xe9e2c8, 101, .06, .1)
    for i, j, x, y, s in cells():
        if (i * 7 + j * 3) % 5 < 2: t.rect(x + 40, y + 20, x + 216, y + C - 12, 0xc9b24a, h=.6)
        window(t, x + 84, y + 62, x + 172, y + 196, s, 0x50555a, 5, 2, sill=0xd8d2ba)
    return wear(t, 102, .1)
@layer
def f_rose():           # immeuble rose et blanc années 80
    t = concrete(0xd3afa7, 111, .08, .1)
    for j in range(4): t.rect(0, j * C, N, j * C + 34, 0xefe9e2, h=1)
    for i, j, x, y, s in cells(): window(t, x + 60, y + 76, x + 196, y + 200, s, 0xf0eee9, 7, 2, sill=0xe9e2da)
    return wear(t, 112, .15)
@layer
def f_haussmann():      # pierre de taille, persiennes, garde-corps fonte, bandeaux moulurés
    t = stonewall(0xd3c5a8, 16, 121, 120, 170, 2, .08, .06, 0xb7a88b, dirt=.12); t.ns = .8
    for i, j, x, y, s in cells():
        t.rect(x + 70, y + 34, x + 186, y + C - 14, 0xded2b8, h=1); window(t, x + 84, y + 48, x + 172, y + C - 14, s, 0xeeebe2, 6, 2, 3, reveal=3, curtain=.6)
        t.rect(x + 66, y + 22, x + 190, y + 36, 0xe2d7bf, h=2); t.shade(x + 70, y + 36, x + 186, y + 46, .6, 1)
        for k in range(12): t.rect(x + 80 + k * 8.4, y + C - 78, x + 83 + k * 8.4, y + C - 16, 0x1b1c1d, glass=0, h=0)
        t.rect(x + 76, y + C - 82, x + 180, y + C - 76, 0x1b1c1d, glass=0); t.rect(x + 76, y + C - 22, x + 180, y + C - 14, 0x1b1c1d, glass=0)
    for j in range(4): t.rect(0, j * C - 1, N, j * C + 10, 0xdfd4bb, h=2.5); t.shade(0, j * C + 10, N, j * C + 22, .68, 1)
    return wear(t, 122, .18)
def hbm(col, col2, seed, band, jc=0xa39a8c):
    t = brick(col, seed, 48, 136, .28, jc, col2)
    for i, j, x, y, s in cells():
        t.rect(x + 66, y + 52, x + 190, y + 66, band, h=1.2); window(t, x + 78, y + 66, x + 178, y + 206, s + seed, 0xe9e6de, 7, 2, 1, sill=band, curtain=.5)
    for j in range(4): t.rect(0, j * C, N, j * C + 14, band, h=1.6); t.shade(0, j * C + 14, N, j * C + 24, .7, 1)
    return wear(t, seed + 2, .22)
@layer
def f_hbmJaune(): return hbm(0xc4ad85, 0xb59a70, 131, 0xd9cbb0)
@layer
def f_hbmBrique(): return hbm(0x9d5a43, 0x84452f, 141, 0xd6c8ae)
@layer
def f_briqueOrange(): return hbm(0xa8674a, 0x955438, 151, 0xc9b79a)
@layer
def f_pavMeuliere():       # pavillon / immeuble en meulière, encadrements brique
    t = stonewall(0xb58f60, 26, 161, 34, 74, 5, .5, .8, 0xc9b896, 0x8f6b45, .35)
    for i, j, x, y, s in cells(): t.rect(x + 66, y + 52, x + 190, y + 212, 0xa85c43, h=1); window(t, x + 82, y + 70, x + 174, y + 204, s, 0xf0ede4, 7, 2, 1, sill=0xd8ccb4, curtain=.5)
    return wear(t, 162)
@layer
def f_enduit():
    t = concrete(0xd9cfbd, 171, .1, .22)
    for i, j, x, y, s in cells():
        window(t, x + 80, y + 62, x + 176, y + 202, s + 3, 0xefece5, 7, 2, sill=0xc9bfae, curtain=.5)
        if (i + j * 3) % 3: t.rect(x + 46, y + 60, x + 76, y + 204, 0xb9b5a6, h=.8); t.rect(x + 180, y + 60, x + 210, y + 204, 0xb9b5a6, h=.8)
    return wear(t, 172, .3)
@layer
def f_barreBeige():     # barres HLM de Montrouge/Malakoff : béton beige rosé, bandeaux de fenêtres et loggias sombres
    t = concrete(0xc9b39b, 181, .1, .2)
    for i, j, x, y, s in cells():
        window(t, x + 14, y + 78, x + C - 14, y + 186, s, 0xe4e1da, 6, 3 if i % 2 else 2, curtain=.55, sill=0xbfae9a)
        if i % 4 == 2: t.rect(x + 8, y + 24, x + C - 8, y + C - 70, 0x4b443e, h=-4); window(t, x + 36, y + 56, x + C - 30, y + C - 74, s + 50, 0xe4e1da, 6, 3, reveal=0); t.shade(x + 8, y + 24, x + C - 8, y + 90, .35, 1); t.rect(x + 4, y + C - 78, x + C - 4, y + C - 14, 0xd3bfa9, h=2)
    for j in range(4): t.rect(0, j * C, N, j * C + 14, 0xb79f88, h=1); 
    return wear(t, 182, .3)
@layer
def f_barreBlanche():   # logements blancs à balcons filants
    t = concrete(0xe4e1da, 191, .06, .16)
    for i, j, x, y, s in cells(): window(t, x + 24, y + 44, x + C - 24, y + C - 40, s, 0x6b6f72, 5, 3, curtain=.5, reveal=0); 
    for j in range(4):
        y = j * C; t.shade(0, y + 20, N, y + 110, .42, 1); t.rect(0, y + C - 92, N, y + C - 18, 0xeceae5, h=5, rough=.8, glass=0); t.shade(0, y + C - 18, N, y + C, .6, .45); t.rect(0, y, N, y + 18, 0xf0eee9, h=5, glass=0)
        for i in range(4): t.rect(i * C, y + C - 92, i * C + 3, y + C - 18, 0xa9a7a1, glass=0)
    return wear(t, 192, .22)
@layer
def f_tourBrune():
    t = concrete(0x6a5549, 201, .1, .15)
    for i, j, x, y, s in cells():
        t.rect(x + 20, y, x + 30, y + C, 0x84705f, h=2); window(t, x + 56, y + 58, x + 226, y + 178, s, 0x3a322d, 6, 3, curtain=.5, reveal=4)
    for j in range(4): t.rect(0, j * C, N, j * C + 20, 0x7c6757, h=1)
    return wear(t, 202, .15)
@layer
def f_tourBeige():      # tour beige à trumeaux verticaux
    t = concrete(0xcdbfa6, 211, .08, .15)
    for i, j, x, y, s in cells():
        for k in (0, 1): x0 = x + k * 128; t.rect(x0 + 4, y, x0 + 26, y + C, 0xddd2bd, h=4); t.shade(x0 + 26, y, x0 + 40, y + C, .55, 1, False); window(t, x0 + 42, y + 62, x0 + 114, y + 186, s * 2 + k, 0x5b5750, 5, 1, curtain=.5, reveal=3)
    return wear(t, 212, .18)
@layer
def f_brunPanneaux():   # bureaux gris-brun à petites fenêtres régulières
    t = concrete(0x6f665d, 221, .08, .12, rough=.6)
    for i, j, x, y, s in cells():
        for k in (0, 1): window(t, x + 26 + k * 122, y + 74, x + 102 + k * 122, y + 178, s * 2 + k, 0x2c2a28, 5, 1, base=0x3b4a55, reveal=3, curtain=.2)
    for j in range(4): t.rect(0, j * C, N, j * C + 4, 0x4a433c, h=-1)
    return wear(t, 222, .1)
@layer
def f_nervures():       # Institut du judo : bardage sombre nervuré
    t = Tex(0x4b4039, .5); y, x = np.mgrid[0:N, 0:N]; p = (y % 32) / 32.; t.h = np.sin(p * np.pi) * 3; t.mul((.62 + .55 * np.sin(p * np.pi)).astype(np.float32)); t.mul(1 + (fbm(4, 7) - .5) * .3); 
    for i in range(4): t.rect(i * C, 0, i * C + 3, N, 0x231e1b, h=-1)
    return wear(t, 232, .12)
@layer
def f_bandes():         # bureaux à bandeaux blancs filants
    t = curtainwall(0x46606f, 0x59656c, 241, 2, 0xe3e4e0, .36, 5, 4, .3); t.g[:, :] = t.g
    for j in range(4): t.rect(0, j * C, N, j * C + C * .36, 0xe3e2dc, h=2, rough=.7, glass=0); t.shade(0, j * C + C * .36, N, j * C + C * .36 + 16, .5, 1)
    return wear(t, 242, .14)
@layer
def f_vitreSombre():    # bureaux sombres à montants verticaux serrés
    return curtainwall(0x2b3a45, 0x6d7579, 251, 3, 0x39444b, .2, 7, 6, .3, hrough=.45)
@layer
def f_vitreVert(): return curtainwall(0x4a605a, 0xa3aeaa, 261, 2, 0x5f7873, .2, 6, 7, .3, mid=True)
def cladding(col, seed, p=26, rib=.35, rough=.45):
    t = Tex(col, rough); y, x = np.mgrid[0:N, 0:N]; u = (x % p) / p; pr = np.clip(np.minimum(u, 1 - u) * 6 - .6, 0, 1).astype(np.float32)
    t.h = pr * 2.2; e = np.gradient(pr, axis=1); t.mul(1 - rib * .5 + pr * rib * .5 + e * 1.1 * rib); t.mul(1 + (fbm(3, seed) - .5) * .18); t.tint(0x554c40, np.clip(fbm(34, seed + 3, 3, fy=2) * 1.6 - .85, 0, 1) * .5)
    for j in range(2): t.rect(0, j * 512, N, j * 512 + 4, 0x55585a, h=-1)
    return t
@layer
def f_bardageBlanc(): t = cladding(0xd9dbd9, 271); t.kind = 'facade'; return t
@layer
def f_bardageBrun():
    t = Tex(0x5d4a35, .42); r = np.random.RandomState(6)
    for i in range(8): t.rect(i * 128, 0, i * 128 + 128, N, 0x5d4a35, k=.88 + r.rand() * .24); t.rect(i * 128, 0, i * 128 + 5, N, 0x2c2219, h=-2)
    for j in range(2): t.rect(0, j * 512, N, j * 512 + 5, 0x2c2219, h=-2)
    t.kind = 'facade'; return t
@layer
def f_parking():        # parc de stationnement à niveaux ouverts
    t = concrete(0xb3a78f, 291, .12, .3)
    for j in range(4):
        y = j * C; t.rect(0, y + 118, N, y + C, 0x1c1a18, h=-6, rough=1); t.shade(0, y + 118, N, y + C, .6, 1.6)
        for i in range(4): t.rect(i * C - 10, y, i * C + 14, y + C, 0xa89c85, h=1)
        t.rect(0, y + 8, N, y + 118, 0xbcb09a, h=2); 
    t.mul(1 + (fbm(8, 3) - .5) * .25); return wear(t, 292, .35)
@layer
def f_beigeBrut():      # pignon aveugle béton beige à trame de banches
    t = concrete(0xb9a98c, 301, .16, .4)
    for i in range(8): t.rect(i * 128, 0, i * 128 + 3, N, 0x8d7f67, h=-1)
    for j in range(8): t.rect(0, j * 128, N, j * 128 + 3, 0x8d7f67, h=-1)
    t.kind = 'facade'; return t
@layer
def f_trameOcre():      # trame de béton ocre, baies en retrait
    t = concrete(0xbda677, 311, .1, .15)
    for i, j, x, y, s in cells():
        for k in (0, 1): x0 = x + k * 128; t.rect(x0 + 18, y + 26, x0 + 118, y + C - 16, 0x574829, h=-5); glassfill(t, x0 + 26, y + 40, x0 + 118, y + C - 16, s * 2 + k, 0x3b4a50, .2); t.shade(x0 + 18, y + 26, x0 + 118, y + 90, .4, 1); t.shade(x0 + 18, y + 26, x0 + 44, y + C - 16, .5, 1, False)
    return wear(t, 312, .12)
@layer
def f_dauphine():       # université : trame béton clair, fenêtres étroites
    t = concrete(0xd0cbbd, 321, .08, .22)
    for i, j, x, y, s in cells():
        for k in (0, 1): x0 = x + k * 128; t.rect(x0, y, x0 + 14, y + C, 0xe0dccf, h=4); t.shade(x0 + 14, y, x0 + 26, y + C, .6, 1, False); window(t, x0 + 34, y + 60, x0 + 110, y + 190, s * 2 + k, 0xb9bcbc, 5, 1, 2, base=0x38474f)
    for j in range(4): t.rect(0, j * C, N, j * C + 16, 0xc3bdae, h=2)
    return wear(t, 322, .2)
@layer
def f_rdc():            # rez-de-chaussée : vitrines, stores, portes
    t = concrete(0x9b9184, 331, .1, .2); r = np.random.RandomState(9); S = [0x7a2c24, 0x2c4a3a, 0x38424c, 0x8a6a2c, 0x3b3b3b, 0x59626a]
    for i, j, x, y, s in cells():
        c = S[(i * 5 + j * 3) % 6]; t.rect(x + 8, y + 18, x + C - 8, y + 62, c, h=1.5, rough=.6); glassfill(t, x + 16, y + 66, x + C - 16, y + C - 26, s, 0x2f3437, .2)
        t.rect(x + 124, y + 66, x + 131, y + C - 26, 0x444444, glass=0); t.rect(x + 16, y + C - 48, x + C - 16, y + C - 24, c, k=.8, h=.4, glass=0)
    return wear(t, 332, .2)
@layer
def f_pignon(): t = concrete(0xcdc4b4, 341, .18, .5); t.kind = 'facade'; return t
@layer
def f_grisLong():       # long bâtiment gris de l'avenue du Parc des Princes : allèges béton, baies noires
    t = concrete(0xa9a7a1, 351, .08, .2)
    for i, j, x, y, s in cells(): glassfill(t, x, y + 96, x + C, y + 204, s, 0x23292e, .15); t.rect(x, y + 96, x + 6, y + 204, 0x3a3d40, glass=0); t.rect(x + 126, y + 96, x + 131, y + 204, 0x3a3d40, glass=0)
    for j in range(4): t.rect(0, j * C + 204, N, j * C + 212, 0xc3c1bb, h=2); t.rect(0, j * C, N, j * C + 6, 0x7f7d78, h=-1)
    return wear(t, 352, .25)

# ---------- parements et sols ----------
def tag(t, seed, n=6, big=1.0, cols=(0xe8e6e2, 0x1b1b1d, 0x2b4fa0, 0xb8352c, 0x2f7d4a, 0x9a3f9a)):
    """graffitis abstraits : lettrages illisibles au trait"""
    r = np.random.RandomState(seed)
    for k in range(n):
        ov = np.zeros((N, N), np.uint8); x, y = r.randint(0, N), r.randint(int(N * .35), int(N * .9)); s = r.uniform(26, 70) * big; pts = []
        nl = r.randint(3, 7)
        for l in range(nl):
            for q in range(5): pts.append((x + l * s * .8 + r.uniform(-.1, .75) * s, y + r.uniform(-.9, .9) * s))
        pts = np.array(pts); sm = []
        for q in range(len(pts) - 3):
            for u in np.linspace(0, 1, 6, endpoint=False): p0, p1, p2, p3 = pts[q:q + 4]; sm.append(.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3))
        sm = np.array(sm).astype(np.int32)
        for ox in (0, -N): cv2.polylines(ov, [sm + [ox, 0]], False, 255, int(max(3, s * r.uniform(.07, .2))), cv2.LINE_AA)
        t.tint(int(cols[r.randint(len(cols))]), ov.astype(np.float32) / 255 * r.uniform(.6, .92))
    return t
@layer
def f_tribunal():       # tour de verre très claire, nez de dalle blancs, lames verticales fines (Porte de Clichy)
    t = curtainwall(0xa9c0cc, 0xf1f4f5, 801, 3, 0xe3eaee, .2, 3, 9, .16, mid=False, hrough=.35)
    for j in range(4):
        for k in range(3): t.rect(0, j * C + 4 + k * 15, N, j * C + 9 + k * 15, 0xf4f6f7, h=2, rough=.4, glass=0)
    return t
@layer
def f_alterne():        # panneaux blancs verticaux décalés d'un étage à l'autre sur verre
    t = curtainwall(0x4b6573, 0xcfd6d9, 811, 2, None, mw=4, trans=8, var=.35); r = np.random.RandomState(812)
    for j in range(4):
        t.rect(0, j * C, N, j * C + 20, 0xe4e7e8, h=1.5, rough=.5, glass=0)
        for i in range(12):
            if r.rand() < .52: x = i * N / 12 + r.randint(0, 24); t.rect(x, j * C + 20, x + r.choice([26, 38, 50]), j * C + C, 0xe9ebea, h=1.6, rough=.5, glass=0, k=r.uniform(.9, 1.04))
    return wear(t, 813, .08)
@layer
def f_vitreMiroir():    # façade miroir bleu vif (Porte de Champerret)
    t = curtainwall(0x3f78b4, 0x1c3350, 821, 3, None, mw=5, trans=6, var=.55, mid=True); return t
@layer
def f_tourRouge():      # tours de la rue de Courcelles : panneaux de gravillon brun, pignons blancs, balcons rouges
    t = concrete(0x8c7365, 831, .1, .15)
    for i, j, x, y, s in cells():
        if i == 0:
            t.rect(x, y, x + C, y + C, 0xd9d2c6, h=.4)
            t.rect(x + 14, y + 26, x + C - 14, y + C, 0x4a3a36, h=-4); window(t, x + 48, y + 46, x + 208, y + 190, s, 0xe6e2da, 6, 3, reveal=0); t.shade(x + 14, y + 26, x + C - 14, y + 84, .45, 1); t.rect(x + 6, y + C - 92, x + C - 6, y + C - 6, 0xb8392b, h=2.4, rough=.6)
        else: window(t, x + 58, y + 64, x + 198, y + 190, s, 0xeae6dd, 7, 2, sill=0xc9beb0)
    for j in range(4): t.rect(0, j * C, N, j * C + 9, 0xcabfb2, h=1, glass=0)
    return wear(t, 832, .18)
@layer
def f_fentesBlanches(): # béton blanc, fentes verticales étroites et profondes sur toute la hauteur d'étage
    t = concrete(0xe9e8e4, 841, .05, .14, .0, .7); r = np.random.RandomState(842)
    for i, j, x, y, s in cells():
        for k, o in enumerate((26, 150)):
            w = r.choice([44, 58, 72]); t.rect(x + o - 6, y + 30, x + o + w + 6, y + C - 22, 0xa9a7a1, h=-2); glassfill(t, x + o, y + 34, x + o + w, y + C - 24, s + k * 40, 0x27323b, .25); t.shade(x + o - 6, y + 30, x + o + w + 6, y + 62, .55, 1)
    for j in range(4): t.rect(0, j * C, N, j * C + 5, 0xb5b3ad, h=-1, glass=0)
    return wear(t, 843, .14)
@layer
def f_cadresBlancs():   # grands cadres blancs saillants, vitrages sombres légèrement inclinés
    t = Tex(0xe6e8e8, .5)
    for i, j, x, y, s in cells():
        for o in (0, C // 2):
            x0 = x + o; glassfill(t, x0 + 20, y + 28, x0 + C // 2 - 8, y + C - 16, s + o, 0x344653, .3); t.shade(x0 + 20, y + 28, x0 + C // 2 - 8, y + C - 16, .8, 1.15); t.rect(x0 + 20, y + 168, x0 + C // 2 - 8, y + 173, 0x8f979b, h=-1, glass=0); t.rect(x0 + 9, y + 20, x0 + 20, y + C - 8, 0x9ea4a6, h=-.6, glass=0)
    return wear(t, 852, .08)
@layer
def f_briqueBureau():   # bureaux en brique brun-rouge, petites fenêtres carrées régulières
    t = brick(0x8f5746, 861, 48, 128, .28, 0x9a7d70, 0x7d4a3c)
    for i, j, x, y, s in cells(): window(t, x + 70, y + 72, x + 186, y + 182, s, 0xd9dbda, 7, 2, base=0x2d3f4c, sill=0xa77666)
    for j in range(4): t.rect(0, j * C + 6, N, j * C + 12, 0x6d3f33, h=.6, glass=0)
    return wear(t, 862, .1)
@layer
def f_barreTerracotta():# barre de logements gris clair, trumeaux terre cuite, loggias
    t = concrete(0xc7c4bc, 871, .1, .2)
    for i, j, x, y, s in cells():
        if i % 2 == 0: t.rect(x, y, x + 96, y + C, 0xb4583c, h=1.5, rough=.8); t.rect(x + 104, y + 24, x + C, y + C - 6, 0x514b46, h=-4); window(t, x + 118, y + 44, x + C - 12, y + 186, s, 0xe4e1da, 6, 2, reveal=0); t.shade(x + 104, y + 24, x + C, y + 80, .45, 1); t.rect(x + 100, y + C - 78, x + C, y + C - 6, 0xd4d1c9, h=1.5)
        else: window(t, x + 40, y + 66, x + 216, y + 178, s, 0xe4e1da, 6, 3, sill=0xb9b5ad)
    for j in range(4): t.rect(0, j * C, N, j * C + 8, 0xa9a59c, h=1, glass=0)
    return wear(t, 872, .22)
@layer
def f_hotelOrange():    # hôtel de la Porte de la Chapelle : façade orange, baies décalées à cadre gris clair
    t = concrete(0xd2603a, 901, .1, .1, .0, .6); r = np.random.RandomState(902)
    for i, j, x, y, s in cells():
        o = r.choice([20, 52, 84]); w = r.choice([104, 132]); window(t, x + o, y + 56, x + o + w, y + 204, s, 0xcfd3d4, 9, 2, base=0x3b5564, reveal=4)
        if (i + j) % 3 == 0: t.rect(x + o + w + 8, y + 56, min(x + C - 4, x + o + w + 44), y + 204, 0x9c4527, h=.5, glass=0)
    for j in range(4): t.rect(0, j * C, N, j * C + 5, 0x9c4527, h=-1, glass=0)
    return wear(t, 903, .1)
@layer
def f_lamesNoires():    # grandes lames horizontales noires devant un vitrage (faculté de la Porte de Clignancourt)
    t = curtainwall(0x26303a, 0x15181b, 911, 2, None, mw=4, trans=6, var=.4)
    for k in range(32): t.rect(0, k * 32, N, k * 32 + 17, 0x2a2d30, h=3, rough=.55, glass=0); t.shade(0, k * 32 + 17, N, k * 32 + 27, .4, 1)
    return wear(t, 912, .1)
@layer
def f_multicolore():    # bureaux du canal Saint-Denis (Porte de la Villette) : bandes vitrées et panneaux prune, rose, ocre, bleu gris
    t = Tex(0x8a3350, .55); r = np.random.RandomState(1001); P = [0x9c2f52, 0x7c2740, 0xb5476a, 0xd8a9ae, 0x8fb0bd, 0xc9a648, 0xc4c7c6, 0xa83a44, 0x6f8f9c]
    for j in range(4):
        x = 0
        while x < N: w = [64, 128, 96, 160][r.randint(4)]; t.rect(x, j * C, min(N, x + w), j * C + C, P[r.randint(len(P))], h=.6, rough=.5); t.rect(x, j * C, x + 3, j * C + C, 0x4b2632, h=-.6); x += w
    for i, j, x, y, s in cells():
        o = [6, 14][(i + j) % 2]; window(t, x + o, y + 62, x + 256 - o - 14, y + 186, s, 0xd9dcdc, 6, 3, base=0x465a68, reveal=3)
        if r.rand() < .45: t.rect(x + 96, y + 62, x + 118, y + 186, P[r.randint(len(P))], h=.5, glass=0)
    for j in range(4): t.rect(0, j * C, N, j * C + 5, 0x55303c, h=-1, glass=0)
    return wear(t, 1002, .06)
@layer
def f_finsTerracotta(): # bureaux du Millénaire : vitrage toute hauteur, lames verticales terre cuite et blanches, nez de dalle clair
    t = curtainwall(0x54636c, 0x8b8f90, 1011, 2, None, mw=4, trans=6, var=.45); r = np.random.RandomState(1012)
    for j in range(4):
        t.rect(0, j * C, N, j * C + 26, 0xc9bdb0, h=2, rough=.7, glass=0); t.shade(0, j * C + 26, N, j * C + 60, .5, 1)
        for k in range(16):
            x = k * 64 + [0, 10, 4, 14][(k + j) % 4]; c = 0xa8482f if (k + j) % 2 == 0 else [0xd9cfc4, 0x9b4029][r.randint(2)]
            t.rect(x, j * C + 26, x + 17, j * C + C, c, h=5, rough=.7, glass=0); t.shade(x + 17, j * C + 26, x + 27, j * C + C, .45, 1, False)
    return wear(t, 1013, .06)
@layer
def f_tourVillette():   # tour de la Porte de la Villette : trame carrée de béton brun rosé, une baie par alvéole
    t = concrete(0xa08a7c, 1021, .1, .15)
    for i, j, x, y, s in cells():
        t.rect(x + 26, y + 34, x + 230, y + 222, 0x7b685c, h=-1.5); t.shade(x + 26, y + 34, x + 230, y + 80, .55, 1); window(t, x + 46, y + 54, x + 210, y + 206, s, 0x5b5149, 7, 2, base=0x3e4d57, reveal=0)
        t.rect(x, y + 236, x + C, y + 242, 0x6d5c51, h=-1)
        t.rect(x, y, x + 5, y + C, 0x7d6b5f, h=-1)
    return wear(t, 1022, .15)
@layer
def f_rayuresBV():      # immeuble du boulevard d'Algérie (Pré-Saint-Gervais) : bandes horizontales bleues, vertes et blanches, petites baies éparses
    t = Tex(0x6fa67e, .4); r = np.random.RandomState(1101); G = [0x2f8f4e, 0x57ad4a, 0x8cc152, 0x3c7f63, 0xa9d08e]; Bc = [0x4d7fae, 0x6f9fc4, 0x3b6690, 0x93b9d2]; W = [0xdfe6e4, 0xc9d6d8]
    y = 0; k = 0
    while y < N:
        h = [18, 24, 30, 20, 36][r.randint(5)]; x = -r.randint(0, 200)
        while x < N:
            w = r.randint(180, 620); P = [G, Bc, W, G, Bc][(k + r.randint(2)) % 5]; t.rect(x, y, min(N, x + w), y + h, hexc(P[r.randint(len(P))]) * r.uniform(.88, 1.08), h=r.uniform(0, .8)); x += w
        t.rect(0, y + h - 2, N, y + h, 0x3f5e58, h=-1); y += h; k += 1
    for i, j, x, y, s in cells():
        if (i * 3 + j * 5) % 4 == 3: continue
        o = [18, 70, 40, 96][(i + 2 * j) % 4]; window(t, x + o, y + 84, x + o + [132, 108][j % 2], y + 184, s, 0x59686c, 5, 2, base=0x33434e, reveal=5)
    return wear(t, 1102, .05)
@layer
def f_bureauBeige():    # bureaux de la rue Sigmund-Freud : grands cadres de bardage beige, bandeaux vitrés de deux travées
    t = Tex(0xb7a792, .55); r = np.random.RandomState(1111)
    for i, j, x, y, s in cells():
        t.rect(x, y, x + 3, y + C, 0x9a8b78, h=-.8)
        if i == 3 and j % 2 == 0: t.rect(x + 40, y + 60, x + 216, y + 200, 0xa8987f, h=-.6); continue
        glassfill(t, x + (18 if i == 0 else 0), y + 40, x + C, y + 214, s, 0x4b6170, .3); t.shade(x, y + 40, x + C, y + 74, .55, 1)
        for q in range(3): t.rect(x + q * 85, y + 40, x + q * 85 + 6, y + 214, 0xd9d8d2, h=1.4, glass=0)
        t.rect(x, y + 160, x + C, y + 165, 0xd9d8d2, h=1, glass=0)
    for j in range(4): t.rect(0, j * C, N, j * C + 4, 0x93846f, h=-1, glass=0); t.rect(0, j * C + 214, N, j * C + 222, 0xcabca8, h=1.5, glass=0)
    return wear(t, 1112, .1)
@layer
def f_hotelFentes():    # hôtel de la Porte des Lilas : panneaux blancs lisses, baies hautes, étroites et noires, décalées d'un étage à l'autre
    t = Tex(0xe3e6e6, .45); r = np.random.RandomState(1121)
    for i, j, x, y, s in cells():
        o = [44, 118][j % 2]
        for q in (o, o + 62 if i % 2 else o): glassfill(t, x + q, y + 34, x + q + 40, y + C - 10, s + q, 0x222c33, .2); t.shade(x + q, y + 34, x + q + 40, y + 70, .5, 1); t.rect(x + q - 4, y + 34, x + q, y + C - 10, 0x9aa1a3, h=1, glass=0)
        t.rect(x, y, x + 3, y + C, 0xbfc5c6, h=-.7, glass=0)
    for j in range(4): t.rect(0, j * C, N, j * C + 4, 0xb4babb, h=-1, glass=0)
    return wear(t, 1122, .07)
@layer
def f_vague():          # bureaux ondulants de la Porte des Lilas : verre bleuté, lames verticales blanches inégales, nez de dalle blancs
    t = curtainwall(0x5c7482, 0xdfe3e4, 1131, 2, None, mw=4, trans=8, var=.4); r = np.random.RandomState(1132)
    for j in range(4):
        t.rect(0, j * C, N, j * C + 20, 0xe9ecec, h=3, rough=.4, glass=0); t.shade(0, j * C + 20, N, j * C + 50, .55, 1)
        for k in range(24):
            x = int(k * N / 24) + [0, 8, 3, 12][(k + 2 * j) % 4]; w = [9, 14, 22][r.randint(3)]; t.rect(x, j * C + 20, x + w, j * C + C, [0xeef0f0, 0xcfd6d8, 0xb7c6ce][r.randint(3)], h=5, rough=.4, glass=0); t.shade(x + w, j * C + 20, x + w + 9, j * C + C, .5, 1, False)
    return wear(t, 1133, .04)
@layer
def f_lamellesClaires():# immeubles de la Porte des Lilas : bardage gris très clair à joints debout, baies carrées décalées
    t = Tex(0xd5dbde, .4); r = np.random.RandomState(1141); x = 0
    while x < N: w = r.randint(22, 58); t.rect(x, 0, min(N, x + w), N, hexc([0xe2e6e8, 0xc6ced3, 0xd8dee1, 0xb9c4cb][r.randint(4)]) * r.uniform(.96, 1.03), h=r.uniform(0, 1.2)); t.rect(x, 0, x + 3, N, 0x98a3a9, h=2.4); x += w
    for i, j, x, y, s in cells():
        o = [30, 92, 58, 112][(i * 2 + j * 3) % 4]; window(t, x + o, y + 58, x + o + 104, y + 196, s, 0x5d666b, 6, 1, base=0x3b4a55, reveal=6)
    for j in range(4): t.rect(0, j * C, N, j * C + 4, 0xa3adb2, h=-1, glass=0)
    return wear(t, 1142, .05)
@layer
def f_hopital():        # hôpital Robert-Debré : carrelage blanc à joints horizontaux, rares baies sombres en bande
    t = Tex(0xe6e7e4, .35)
    for k in range(64): t.rect(0, k * 16, N, k * 16 + 2, 0xbcbfbd, h=-.9)
    for k in range(32): t.rect(k * 32, 0, k * 32 + 1, N, 0xcdd0ce, h=-.4)
    for i, j, x, y, s in cells():
        if j % 2 == 0 and i in (1, 2): window(t, x + (24 if i == 1 else 0), y + 84, x + (C if i == 1 else 200), y + 172, s, 0x5b6468, 6, 3, base=0x2c3840, reveal=6)
        elif j % 2 == 1 and i == 3: window(t, x + 70, y + 70, x + 186, y + 186, s, 0x5b6468, 6, 2, base=0x2c3840, reveal=6)
    return wear(t, 1143, .16)
@layer
def f_losanges():       # parc de stationnement voisin des Mercuriales (Bagnolet) : panneaux triangulaires blancs, triangles de verre bleu groupés en losanges
    t = Tex(0xe4e2e0, .4); r = np.random.RandomState(1301); rh, tw = 128, 128
    on = set()
    for _ in range(9):
        a, b = r.randint(8), r.randint(8); on.add((a, b, 0)); on.add((a, b, 1))
        if r.random_sample() < .35: on.add(((a + 1) % 8, b, 0)); on.add(((a + 1) % 8, b, 1))
    for j in range(8):
        for i in range(-1, 9):
            o = (j % 2) * tw // 2; x0 = i * tw + o; y0, y1 = j * rh, (j + 1) * rh; k = (i % 8, j)
            for u, P in ((0, [[x0, y1], [x0 + tw, y1], [x0 + tw // 2, y0]]), (1, [[x0 + tw // 2, y0], [x0 + tw * 3 // 2, y0], [x0 + tw, y1]])):
                g = (k[0], j, u) in on; c = hexc([0x4a6f9c, 0x3a5c86, 0x5f86b4][r.randint(3)]) if g else hexc([0xe9e6e4, 0xdcd8d8, 0xe2dfe2][r.randint(3)]) * r.uniform(.97, 1.03)
                Q = np.array(P, np.int32); cv2.fillPoly(t.a, [Q], tuple(float(v) for v in c), cv2.LINE_AA); m = np.zeros((N, N), np.uint8); cv2.fillPoly(m, [Q], 1)
                if g: t.h[m > 0] = -2
                cv2.polylines(t.a, [Q], True, (.42, .42, .45), 5, cv2.LINE_AA)
    return wear(t, 1302, .07)
@layer
def f_rubansObliques(): # immeuble blanc de la Porte de Bagnolet : bandeaux vitrés que de larges rubans blancs traversent en oblique
    t = Tex(0xf0f1f0, .35)
    for j in range(4):
        glassfill(t, 0, j * C + 62, N, j * C + C, 1311 + j, 0x7fa39f, .22); t.shade(0, j * C + 62, N, j * C + 96, .6, 1)
        for x in range(0, N, 43): t.rect(x, j * C + 62, x + 5, j * C + C, 0xdfe6e4, h=2, rough=.4, glass=0)
    for j, x0, x1 in ((0, 90, 330), (1, 560, 800), (2, 200, 440), (3, 700, 940)):
        for dy in (0, -N):
            Q = np.array([[x0, j * C + 0 + dy], [x0 + 74, j * C + 0 + dy], [x1 + 74, j * C + C + 62 + dy], [x1, j * C + C + 62 + dy]], np.int32); cv2.fillPoly(t.a, [Q], (.94, .945, .94), cv2.LINE_AA); m = np.zeros((N, N), np.uint8); cv2.fillPoly(m, [Q], 1); t.h[m > 0] = 4; t.r[m > 0] = .4
    return wear(t, 1312, .04)
@layer
def f_bandeauxBeiges(): # centre commercial de Bagnolet : bardage beige rosé, longues lames horizontales blanches, travées de béton
    t = Tex(0xc9b9a8, .6); r = np.random.RandomState(1321)
    for k in range(16):
        y = k * 64; t.rect(0, y, N, y + 64, hexc([0xcdbdac, 0xc4b3a2, 0xd1c3b3][r.randint(3)]) * r.uniform(.97, 1.03), h=0)
        if k % 4 in (1, 2): t.rect(0, y + 14, N, y + 40, 0xe9e5de, h=4, rough=.45); t.shade(0, y + 40, N, y + 58, .62, 1)
        else: t.rect(0, y + 60, N, y + 64, 0x9b8c7c, h=-1.5)
    for i in range(4): t.rect(i * C, 0, i * C + 5, N, 0xa39482, h=-1.5)
    t.mul(1 + (fbm(5, 1322) - .5) * .16); t.tint(0x6d5f50, np.clip(fbm(36, 1323, 3, fy=2) * 1.6 - .95, 0, 1) * .4); return t
@layer
def w_pierre():         # murs de pierre à bossage (Versailles, Plaine) : assises irrégulières gris-beige
    return stonewall(0xc6b89c, [3, 2, 3, 2.4, 3, 2, 3.2, 2.4, 3, 2], 401, 110, 260, 4, .26, .8, 0x7d7362, 0xd4c7aa, .25, .2)
@layer
def w_meuliere():       # murs sombres (Orléans, Montrouge) : petits moellons gris-brun noircis
    return stonewall(0x8f8778, 18, 411, 60, 120, 5, .34, .8, 0x55503f, 0xa3977f, .0, .32)
@layer
def w_lave():           # panneaux de béton lavé à joints verticaux (Montrouge)
    t = concrete(0xa3937f, 421, .2, .4); g = grain(5, 1, 1.6); t.mul(1 + g * .16); t.h += g * .55
    for x in (0, 512): t.rect(x, 0, x + 26, N, 0x6d6259, h=2.5); t.rect(x + 26, 0, x + 32, N, 0x2b2622, h=-3); t.rect(x - 6 if x else N - 6, 0, x if x else N, N, 0x2b2622, h=-3)
    t.rect(0, 0, N, 20, 0x978b7f, h=2); t.shade(0, 20, N, 60, .6, 1); return t
@layer
def w_perfore():        # écrans absorbants perforés dans cadres béton (Vanves)
    t = concrete(0x9b9181, 431, .15, .35); y, x = np.mgrid[0:N, 0:N]
    for i in range(2):
        for (a, b) in ((60, 560), (600, 984)):
            x0, x1 = i * 512 + 40, i * 512 + 484; m = np.zeros((N, N), np.float32); m[a:b, x0:x1] = 1; d = ((((x - x0) % 17) - 8) ** 2 + (((y - a) % 17) - 8) ** 2 < 17).astype(np.float32) * m
            t.rect(x0 - 6, a - 6, x1 + 6, b + 6, 0x5a5146, h=-1); t.tint(0xb0a48f, m); t.tint(0x2f2a24, d); t.h += m * 2.2 - d * 2
    t.mul(1 + (fbm(5, 77) - .5) * .4); return t
@layer
def w_carrelage():      # murs carrelés vert d'eau à bandes noires (Châtillon)
    t = Tex(0xc0cbb6, .3); r = np.random.RandomState(3); nx, ny = 36, 48; bw, bh = N / nx, N / ny; idt = r.rand(ny, nx)
    y, x = np.mgrid[0:N, 0:N]; c = np.minimum((x / bw).astype(int), nx - 1); w = np.minimum((y / bh).astype(int), ny - 1); v = idt[w, c].astype(np.float32); blk = ((w % 8) < 3) & ((w % 8) > 0)
    t.tint(0x3a4245, blk * .92); t.tint(0xcfd5c8, ((v > .985) & ~blk) * .8); t.mul(.86 + v * .24); fx, fy = x % bw, y % bh; j = ((fx < 1.8) | (fy < 1.8)).astype(np.float32); t.tint(0x6f7568, j * .8); t.h = (1 - j) * .8 + v * .5
    t.tint(0x3c3a33, np.clip(fbm(26, 8, 4, fy=2) * 1.7 - .85, 0, 1) * .6); return t
def slabs(col, seed, nx, ny, var=.14, streak=.3, jc=0x5d564c, tagn=0):
    t = concrete(col, seed, .16, streak, .1); i1, i2, d = blocks(ny, seed + 1, N / nx - 1, N / nx + 1, 3); idm = np.random.RandomState(seed).rand(ny, nx)
    y, x = np.mgrid[0:N, 0:N]; v = idm[np.minimum(y * ny // N, ny - 1), np.minimum(x * nx // N, nx - 1)].astype(np.float32); fx, fy = x % (N / nx), y % (N / ny); j = ((fx < 3) | (fy < 3)).astype(np.float32)
    t.mul(1 - var / 2 + v * var); t.tint(jc, j * .8); t.h += (1 - j) * 1.2 + v * .4
    if tagn: tag(t, seed + 9, tagn)
    return t
@layer
def w_dalles(): return slabs(0xd6c1a2, 441, 6, 6, .12, .2)
@layer
def w_dallesGris(): return slabs(0xa99a86, 451, 7, 7, .2, .55, 0x5a5144)
@layer
def w_dallesTag(): return slabs(0xcbbba2, 461, 6, 6, .14, .3, tagn=4)
@layer
def w_lisse():          # voiles béton clair à pilastres (Passy, La Muette)
    t = concrete(0xc6baa6, 471, .14, .25)
    for x in (0,): t.rect(x, 0, x + 80, N, 0xbdb4a6, h=4); t.shade(80, 0, 110, N, .65, 1, False)
    for y in (330, 670): t.rect(0, y, N, y + 5, 0x80786c, h=-2)
    t.rect(620, 0, 624, N, 0x80786c, h=-1); return t
@layer
def w_coffre():         # béton nervuré / coffré vertical sombre (Parc des Princes, Auteuil)
    t = concrete(0x6f6558, 481, .2, .5); y, x = np.mgrid[0:N, 0:N]; u = (x % 21) / 21; pr = np.clip(np.minimum(u, 1 - u) * 5 - .4, 0, 1).astype(np.float32); t.h += pr * 2.4; t.mul(.7 + pr * .42); 
    for i in range(2): t.rect(i * 512, 0, i * 512 + 6, N, 0x37312a, h=-2)
    return t
@layer
def w_lichen():         # vieux béton moussu
    t = concrete(0x9a9184, 491, .35, .5, .2); t.tint(0x5c5f45, np.clip(fbm(5, 44, 6) * 2 - 1.05, 0, 1) * .5); t.tint(0x3c3832, np.clip(fbm(4, 55, 6) * 2.2 - 1.25, 0, 1) * .55); t.rect(0, 500, N, 504, 0x6b6459, h=-1); return t
@layer
def w_crenel():         # clôture béton à poteaux et panneaux (Montrouge, rive extérieure)
    t = concrete(0x968d7e, 501, .2, .45)
    for i in range(4): x = i * 256; t.rect(x + 34, 40, x + 256, N, 0x6e6a5c, h=0); t.rect(x + 50, 90, x + 240, N - 60, 0x5f6152, h=-1.5); t.rect(x, 0, x + 34, N, 0x948b7e, h=5); t.shade(x + 34, 0, x + 60, N, .55, 1, False)
    t.mul(1 + (fbm(6, 13) - .5) * .5 + grain(4, .05, 1)); t.tint(0x3b3a30, np.clip(fbm(24, 9, 3, fy=2) * 1.6 - .8, 0, 1) * .6); return t
@layer
def w_carres():         # parapet à petites ouvertures carrées
    t = concrete(0xa99c8b, 511, .2, .5)
    for i in range(4): x = i * 256; t.rect(x + 84, 420, x + 178, 720, 0x211d19, h=-6); t.rect(x + 84, 420, x + 178, 450, 0x100e0c); t.rect(x + 70, 726, x + 190, 744, 0xa0958a, h=2)
    t.rect(0, 0, N, 110, 0xa1968a, h=3); t.shade(0, 110, N, 170, .55, 1); t.rect(0, 900, N, N, 0x9a8f83, h=2.5); t.mul(1 + (fbm(9, 3) - .5) * .4); return t
@layer
def w_tague():          # mur blanchi couvert de tags (Vanves)
    return tag(stonewall(0xbdb6a8, 14, 521, 70, 150, 4, .22, .7, 0x7a7265, dirt=.25), 5, 9, 1.5)
@layer
def w_acoustique():     # écrans antibruit de Saint-Ouen : panneaux absorbants ocre dans des cadres béton beige, poteaux métalliques (4 panneaux)
    t = concrete(0xcdb992, 881, .12, .2); y, x = np.mgrid[0:N, 0:N]; r = np.random.RandomState(882)
    for i in range(4):
        x0, x1 = i * C + 26, i * C + C - 26; c = [0x97795a, 0x8f7152, 0xa2835f, 0x876a4e][i]
        t.rect(x0 - 5, 78, x1 + 5, N - 66, 0x9d8a66, h=-1.4); t.rect(x0, 84, x1, N - 72, c, h=-2.2, rough=.97)
        m = np.zeros((N, N), np.float32); m[84:N - 72, x0:x1] = 1; t.mul(1 - m * (((x % 9 < 4) & (y % 9 < 4)).astype(np.float32) * .3))
        d = np.clip(fbm(5, 884 + i, 5) * 2.2 - 1.0, 0, 1) * m * np.clip(np.linspace(.1, 1.5, N)[:, None], 0, 1); t.tint(0x3f3226, d * .75)
        if i == 2: rr = np.hypot((x - (x0 + x1) / 2) * 5.0, y - N * .48); t.tint(0x4d8c86, ((rr < 330) * m) * .34)
        t.rect(i * C, 0, i * C + 9, N, 0x6f7d86, h=3, rough=.5); t.rect(i * C + 13, 0, i * C + 18, N, 0x55616a, h=2, rough=.5)
    t.rect(0, 0, N, 26, 0xd9c8a4, h=2); t.ns = 1.2; return t
def panneauxTag(t, seed, x0, x1, y0, y1, n=2):
    q = Tex(0x808080); q.a = t.a.copy(); tag(q, seed, n * 5, 2.4, (0xd8dadb, 0x17181a, 0x2f8fb8, 0xb23a8c, 0x3e8f4a, 0xd98a2b)); t.a[y0:y1, x0:x1] = q.a[y0:y1, x0:x1]
@layer
def w_mosaique():       # mur de la Porte de Clignancourt : pilastres ronds en béton, panneaux de brique, de mosaïque dorée et de carreaux bleus, tagués
    t = concrete(0xa79b86, 921, .2, .35); b1 = brick(0x8a4a33, 922, 20, 56, .35, 0x7b6250, 0x74382a); y, x = np.mgrid[0:N, 0:N]
    for i in range(4):
        x0, x1 = i * C + 34, i * C + C
        if i in (0, 2): t.a[70:N, x0:x1] = b1.a[70:N, x0:x1]; t.h[70:N, x0:x1] = b1.h[70:N, x0:x1] - 1
        elif i == 1:
            t.rect(x0 + 22, 130, x1 - 22, N - 260, 0x8f8a5e, h=-1.2, rough=.5); m = np.zeros((N, N), np.float32); m[130:N - 260, x0 + 22:x1 - 22] = 1; t.mul(1 - m * (((x % 12 < 2) | (y % 12 < 2)) * .25))
        else:
            t.rect(x0, 60, x1, N, 0x2a3560, h=-1, rough=.35); m = np.zeros((N, N), np.float32); m[60:N, x0:x1] = 1; t.mul(1 - m * (((x % 74 < 4) | (y % 40 < 4)) * .45))
        if i != 1: panneauxTag(t, 930 + i, x0 + 4, x1 - 4, 300, N - 120)
        t.rect(x0, 52, x1, 74, 0x4a463f, h=1)
    for i in range(4): # pilastres cylindriques : dégradé latéral
        g = np.sin(np.linspace(.25, 2.9, 40, dtype=np.float32)); S = np.s_[:, i * C:i * C + 40]; t.a[S] = hexc(0xa89c88) * (.35 + .75 * g[None, :, None]) * (1 + (fbm(30, 926)[S][..., None] - .5) * .4); t.h[S] = 4 + g[None, :] * 4
    t.tint(0x2f2a24, np.clip(np.linspace(-1.1, .9, N)[:, None], 0, 1) * .35); t.ns = 1.2; return t
@layer
def w_cadres():         # écrans béton à panneaux absorbants gris encastrés, largement tagués (Poissonniers)
    t = concrete(0xb3a58a, 941, .15, .25); r = np.random.RandomState(942)
    for i in range(4):
        x0, x1 = i * C + 30, i * C + C - 30; t.rect(x0 - 5, 205, x1 + 5, N - 215, 0x8d8068, h=-1.4); t.rect(x0, 212, x1, N - 222, [0x5d564b, 0x6a6255, 0x544e45, 0x625a4f][i], h=-2.4, rough=.97)
        m = np.zeros((N, N), np.float32); m[212:N - 222, x0:x1] = 1; t.mul(1 + m * grain(943 + i, .16, 1.2))
        if i != 1: panneauxTag(t, 950 + i, i * C + 14, i * C + C - 14, 240, N - 160, 2)
        t.rect(i * C - 3, 0, i * C + 4, N, 0x5a5346, h=-2.5); t.rect(i * C + 5, 0, i * C + 9, N, 0xcbbd9f, h=.5)
    t.rect(0, 0, N, 22, 0xc6b798, h=1.5); return t
@layer
def w_betonPeint():     # murs de tranchée noircis, coulures de peinture (Porte d'Aubervilliers)
    t = concrete(0x6d6558, 961, .35, .8); y, x = np.mgrid[0:N, 0:N]; r = np.random.RandomState(962)
    for k in range(16):
        c = [0x8f2f55, 0x2f7f88, 0x9a5a2a, 0xa9a59c, 0x5a2a55, 0x1d1c1b][r.randint(6)]; cx, w, y0 = r.randint(N), r.randint(40, 170), r.randint(260, 560); dx = np.minimum(abs(x - cx), N - abs(x - cx))
        m = np.clip(1 - dx / w, 0, 1) * (y > y0) * np.clip(1.3 - (y - y0) / 640, 0, 1) * np.clip(fbm(34, 963 + k, 4, fy=3) * 2.6 - .95, 0, 1); t.tint(c, m * .75)
    for i in range(3): t.rect(i * N // 3, 0, i * N // 3 + 5, N, 0x3a352d, h=-2)
    return t
def etire(t, seed, n, big, cols, ay):
    """graffitis dessinés sans déformation pour un panneau ay fois plus large que haut (la texture y est étirée)"""
    A, B2 = Tex(0x000000), Tex(0xffffff); H2 = int(N / ay)
    for q in (A, B2): tag(q, seed, n, big, cols)
    al = np.clip(1 - (B2.a - A.a).mean(2), 0, 1); y0 = int(N * .62 - H2 / 2); al = cv2.resize(al[y0:y0 + H2], (N, N), interpolation=cv2.INTER_CUBIC)[..., None]; c = cv2.resize(A.a[y0:y0 + H2], (N, N), interpolation=cv2.INTER_CUBIC)
    al = np.clip(al, 0, 1); t.a = t.a * (1 - al) + np.clip(c, 0, 1); return t
def spirale(im, cx, cy, R, turns, a0, sg, w, c, ay=1.0):
    q = []; n = int(turns * 40)
    for k in range(n + 1): f = k / n; a = a0 + sg * f * turns * 6.283; rr = R * (1 - f) ** .8; q.append((cx + np.cos(a) * rr, (cy + np.sin(a) * rr * ay)))
    for p0, p1 in zip(q[:-1], q[1:]): cv2.line(im, (int(p0[0]), int(p0[1])), (int(p1[0]), int(p1[1])), c, 1)
    if ay > 1: K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (max(3, int(w)), max(3, int(w * ay)))); im[:] = cv2.dilate(im, K)
    else: im[:] = cv2.dilate(im, np.ones((w, w)))
@layer
def w_reliefNoir():     # écran de la Porte de la Villette : grands panneaux de béton noirci à volutes en relief (4 panneaux), graffitis argentés
    t = concrete(0x4a4744, 1031, .25, .4); r = np.random.RandomState(1032); H = np.zeros((N, N), np.float32)
    for i in range(4):
        x0 = i * C
        for k in range(11):
            cx, cy, R = x0 + r.randint(20, 236), r.randint(140, 940), r.randint(34, 82); L0 = np.zeros((N, N), np.float32); spirale(L0, cx, cy, R, r.uniform(1.2, 2.2), r.uniform(0, 6.28), [-1, 1][k % 2], int(r.randint(8, 13)), 1.0, 5.6)
            L0[:, :x0 + 8] = 0; L0[:, x0 + C - 8:] = 0; L0[:70] = 0; H = np.maximum(H * (1 - .55 * (cv2.dilate(L0, np.ones((31, 7))) > .1)), L0)
    H = cv2.GaussianBlur(H, (0, 0), 1.6, sigmaY=8); t.h += H * 7; g = np.gradient(H); t.mul(np.clip(1 + (g[0] * 16 - g[1] * 2.6), .35, 1.9)); t.mul(.78 + H * .42)
    big = np.clip(fbm(3, 1040, 3) * 3 - 1.45, 0, 1) * np.clip(np.linspace(0, 1, N)[:, None] * 3 - .7, 0, 1); t.tint(0xc3c6c8, big * (.25 + H * .5))
    b0 = t.a.copy(); etire(t, 1034, 16, 1.0, (0xc9ccce, 0xb9bcc0, 0x17181a, 0x7a4a2a, 0x3f5d9c), 5.6); t.a = b0 * .25 + t.a * .75
    for i in range(4): t.rect(i * C - 4, 0, i * C + 5, N, 0x151413, h=-4)
    t.rect(0, 0, N, 60, 0x4d4a46, h=3); t.shade(0, 60, N, 96, .5, 1); t.rect(0, N - 46, N, N, 0x9a9285, h=2); t.ns = 1.4; t.r[:] = .8; return t
@layer
def w_lamesAcier():     # écran métallique de l'avenue de la Porte d'Aubervilliers : lames horizontales gris vert, bandeau translucide sombre
    t = Tex(0x7d8984, .55); t.mul(1 + (fbm(4, 1041) - .5) * .25)
    for k in range(9): y = 200 + k * 91; t.rect(0, y, N, y + 60, 0x87938d, h=3, k=1); t.shade(0, y, N, y + 60, 1.12, .92); t.rect(0, y + 60, N, y + 91, 0x5d6965, h=-2); t.shade(0, y + 60, N, y + 80, .5, 1)
    t.mul(1 + (fbm(5, 1043) - .5) * .3); st = np.clip(fbm(26, 1044, 4, fy=2) * 1.6 - .75, 0, 1); t.tint(0x38372f, st * .5)
    b0 = t.a.copy(); etire(t, 1045, 10, 1.7, (0xdfe1e2, 0x1d1e20, 0x9fb0bb, 0xa0423a, 0xe4e4e0), 3.0); m = np.clip(np.linspace(-1.2, 1.6, N)[:, None], 0, 1); t.a = b0 * (1 - m[..., None] * .85) + t.a * m[..., None] * .85
    t.rect(0, 0, N, 172, 0x3f4649, h=1, rough=.25); t.shade(0, 0, N, 172, 1.25, .8); t.rect(0, 168, N, 200, 0x6e7874, h=4)
    for i in range(4): t.rect(i * C, 0, i * C + 9, N, 0x5b6562, h=5)
    return t
@layer
def w_fresque():        # muret-écran blanc de la Villette, côté banlieue : panneaux blancs, courbes noires peintes et oculi
    t = concrete(0xd8d6cd, 1051, .12, .3); r = np.random.RandomState(1052)
    for i in range(4):
        x0 = i * C
        if i % 2 == 0:
            for k in range(7): im = np.zeros((N, N), np.float32); spirale(im, x0 + r.randint(30, 226), r.randint(250, 900), r.randint(26, 70), r.uniform(.35, .9), r.uniform(0, 6.28), [-1, 1][k % 2], int(r.randint(5, 12)), 1.0, 6.5); im[:, :x0 + 8] = 0; im[:, x0 + C - 8:] = 0; t.tint([0x1d1e1f, 0x1d1e1f, 0x5f9d9a][k % 3], im * .92)
        else:
            for e in (64, 192): cv2.ellipse(t.a, (x0 + e, 430), (17, 125), 0, 0, 360, (.16, .19, .2), -1, cv2.LINE_AA); cv2.ellipse(t.a, (x0 + e, 430), (20, 146), 0, 0, 360, (.62, .61, .57), 5, cv2.LINE_AA)
            if i == 3: panneauxTag(t, 1056, x0 + 14, x0 + C - 14, 560, 980, 2)
        t.rect(x0 - 4, 0, x0 + 6, N, 0x8d8b84, h=-3)
    t.rect(0, 0, N, 60, 0xe4e2da, h=3); t.shade(0, 60, N, 100, .7, 1); return t
@layer
def w_tole():           # écrans de tôle nervurée de la Porte de Pantin : pans gris, gris vert et vert pâle, bas tagué (panneau 14 × 5 m)
    t = Tex(0xa9afae, .5); r = np.random.RandomState(1201); x = 0
    while x < N: w = [90, 150, 210, 60][r.randint(4)]; t.rect(x, 0, min(N, x + w), N, hexc([0xacb2b2, 0x9ca6a5, 0xa8b0a9, 0xb9bdb9, 0xa3b09c, 0xb1aea6][r.randint(6)])); x += w
    b0 = t.a.copy(); etire(t, 1202, 9, 2.0, (0xe6e6e4, 0x1b1c1e, 0x26272b, 0xb8bfc4, 0x8f3a36, 0x4d7fa0), 2.8); m = np.clip(np.linspace(-1.5, 2.2, N)[:, None], 0, 1)[..., None]; t.a = b0 * (1 - m * .8) + t.a * m * .8
    y, x = np.mgrid[0:N, 0:N]; u = (x % 20.48) / 20.48; pr = np.clip(np.minimum(u, 1 - u) * 6 - .8, 0, 1).astype(np.float32); t.h += pr * 3.2; e = np.gradient(pr, axis=1); t.mul(.74 + pr * .34 + e * .5)
    t.mul(1 + (fbm(4, 1203) - .5) * .28); t.tint(0x5b4a38, np.clip(fbm(40, 1204, 3, fy=2) * 1.7 - .9, 0, 1) * .55); t.tint(0x4a4236, np.clip(np.linspace(-6, 1, N)[:, None], 0, 1) * np.ones((1, N)) * .6)
    t.rect(0, 0, N, 16, 0x7d8180, h=4); return t
@layer
def w_ecranVerre():     # écrans du viaduc de Pantin : allège béton taguée, vitrage translucide crème dans des cadres d'acier rouillé (4 panneaux, 12 m)
    t = concrete(0xb4a78e, 1211, .16, .3); b0 = t.a.copy(); etire(t, 1212, 11, 1.9, (0xe9e8e4, 0x1c1c1e, 0x3f6f8a, 0xd7d9da, 0x2a2b2e), 3.6); t.a = b0 * .25 + t.a * .75
    g = np.linspace(1.08, .92, 520, dtype=np.float32)[:, None, None]; t.rect(0, 0, N, 520, 0xe0d6ad, h=1, rough=.3); t.a[:520] *= g; t.a[:520] *= (1 + (fbm(3, 1213)[:520] - .5) * .2)[..., None]
    r = np.random.RandomState(1214)
    for i in range(4):
        x0 = i * C
        if i != 2:
            for k in range(5):
                q = [(x0 + r.randint(30, 220), 505)]
                for _ in range(6): q.append((int(np.clip(q[-1][0] + r.randint(-26, 27), x0 + 16, x0 + 240)), q[-1][1] - r.randint(22, 46)))
                cv2.polylines(t.a, [np.array(q, np.int32)], False, (.2, .2, .18), 3, cv2.LINE_AA)
                for a in q[2:]: cv2.ellipse(t.a, a, (5, 17), int(r.randint(-40, 40)), 0, 360, (.2, .2, .18), -1, cv2.LINE_AA)
        t.rect(x0, 0, x0 + 12, 540, 0x574334, h=5, rough=.7); t.rect(x0 + 124, 0, x0 + 129, 520, 0x6b5744, h=3, rough=.7)
    t.rect(0, 0, N, 22, 0x5d4838, h=5, rough=.7); t.rect(0, 508, N, 540, 0x5d4838, h=5, rough=.7); t.shade(0, 540, N, 600, .55, 1); return t
@layer
def w_pannTag():        # écrans blancs bas, entièrement tagués, tenus par des potences d'acier rouillé tous les 3 m (4 panneaux, 12 m)
    t = concrete(0xd9d7cc, 1221, .12, .25); r = np.random.RandomState(1222); b0 = t.a.copy(); etire(t, 1223, 15, 1.7, (0x1c1d1f, 0x6f8fa3, 0xe9e9e6, 0x8f3f58, 0x2f3033, 0x7c8a5a, 0xb9c2c6), 4.1); t.a = b0 * .22 + t.a * .78
    t.tint(0x6b6250, np.clip(np.linspace(-4, 1, N)[:, None], 0, 1) * np.ones((1, N)) * .5)
    for i in range(4):
        x0 = i * C; t.rect(x0 - 2, 0, x0 + 3, N, 0x8b877c, h=-2)
        cv2.fillPoly(t.a, [np.array([[x0 + 16, 0], [x0 + 24, 0], [x0 + 58, N], [x0 + 48, N]], np.int32)], (.23, .17, .12)); t.rect(x0 + 6, 0, x0 + 20, N, 0x5f4a39, h=5, rough=.7); t.shade(x0 + 20, 0, x0 + 30, N, .6, 1, False)
    t.rect(0, 0, N, 26, 0xc8c6bb, h=3); t.shade(0, 26, N, 70, .7, 1); return t
@layer
def w_biais():          # tranchées des Lilas : béton brun-noir à cannelures obliques, bandeau lisse en tête, plinthe claire
    t = concrete(0x5d5349, 1231, .2, .3); y, x = np.mgrid[0:N, 0:N]; u = ((x + y * 1.0) % 42.6667) / 42.6667; pr = np.clip(np.minimum(u, 1 - u) * 7 - 1.1, 0, 1).astype(np.float32)
    m = np.zeros((N, N), np.float32); m[330:900] = 1; t.h += pr * 4 * m; e = np.gradient(pr, axis=1) * 9; t.mul(1 - m * (.62 - pr * .62) + e * .35 * m)
    t.rect(0, 0, N, 318, 0x6e6458, h=1, k=.75); t.mul(1 + (fbm(5, 1232) - .5) * .35); t.shade(0, 318, N, 345, .4, 1); t.rect(0, 900, N, N, 0x9a8f80, h=2, k=.75); t.shade(0, 885, N, 900, 1, .5)
    for i in range(2): t.rect(i * 512, 0, i * 512 + 5, N, 0x2f2a24, h=-2)
    t.tint(0x2b2620, np.clip(fbm(30, 1233, 3, fy=2) * 1.6 - .8, 0, 1) * .45); return t
@layer
def w_lamesBrunes():    # soutènement du boulevard d'Algérie côté banlieue : béton beige-brun, panneaux à lames horizontales rouille, tags blancs
    t = concrete(0x9a8469, 1241, .2, .35)
    for i in range(2):
        x0, x1 = i * 512 + 26, i * 512 + 486; t.rect(x0, 250, x1, 900, 0x4a352a, h=-2)
        for k in range(18): yy = 256 + k * 36; t.rect(x0, yy, x1, yy + 22, 0x7a5443, h=2, rough=.75); t.shade(x0, yy, x1, yy + 22, 1.15, .85)
        t.rect(i * 512, 0, i * 512 + 6, N, 0x5a4a3a, h=-2)
    t.mul(1 + (fbm(5, 1242) - .5) * .3); b0 = t.a.copy(); etire(t, 1243, 5, 1.8, (0xe2e1dc, 0xe2e1dc, 0x1d1d1f), 2.4); t.a = b0 * .35 + t.a * .65; t.rect(0, 0, N, 30, 0xb7a386, h=3); return t
@layer
def w_dba():            # séparateurs et murets : béton brun-gris rugueux, tête claire, pied noirci
    t = concrete(0xb3a996, 531, .1, .34, .2); t.ns = .7; t.h += fbm(70, 3, 3) * .9; t.tint(0x4d463c, np.linspace(0, 1, N)[:, None] ** 3 * .45 * np.ones((N, N))); t.tint(0x6e6c4e, np.clip(fbm(9, 66, 5) * 2 - 1.15, 0, 1) * .22)
    for x in (0,): t.rect(x, 0, x + 6, N, 0x39332b, h=-3)
    return t
@layer
def w_lierre():
    t = Tex(0x1d2a14, .7); r = np.random.RandomState(12); sh = np.zeros((N, N), np.float32)
    for k in range(5200):
        x, y, a, s = r.randint(N), r.randint(N), r.uniform(0, 6.28), r.uniform(9, 19); g = r.uniform(.45, 1.25) * (.5 + .5 * k / 5200); base = np.array([.34, .47, .19]) * g * r.uniform(.85, 1.15, 3)
        P = np.array([(0, -1.1), (.45, -.45), (1.05, -.5), (.7, .2), (.55, .85), (0, .6), (-.55, .85), (-.7, .2), (-1.05, -.5), (-.45, -.45)]) * s; ca, sa = np.cos(a), np.sin(a); Q = np.stack([P[:, 0] * ca - P[:, 1] * sa + x, P[:, 0] * sa + P[:, 1] * ca + y], 1)
        for ox in ((0, -N) if x > N - 24 else (0, N) if x < 24 else (0,)):
            for oy in ((0, -N) if y > N - 24 else (0, N) if y < 24 else (0,)):
                q = (Q + [ox, oy]).astype(np.int32); cv2.fillPoly(t.a, [q], base.tolist(), cv2.LINE_AA); cv2.fillPoly(t.h, [q], float(k / 5200 * 5), cv2.LINE_AA)
    t.mul(.8 + fbm(4, 6) * .45); t.ns = .8; return t
def photo(path, col, k, seed):
    im = cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB).astype(np.float32) / 255; im = cv2.resize(im, (N, N), interpolation=cv2.INTER_AREA); t = Tex(col, .97); lum = im.mean(2); lum /= cv2.GaussianBlur(np.pad(lum, 200, mode='wrap'), (0, 0), 90)[200:-200, 200:-200] + 1e-3; t.mul(np.clip(lum, .3, 1.8) ** k); t.h = lum * 1.2; return t
EZ = os.environ.get('EZTREE', '/tmp/npm/ez/package/src/app/public')
@layer
def w_herbe():          # herbe de talus en fin d'été : verte et paille (relief : ez-tree, MIT)
    t = photo(EZ + '/grass.jpg', 0x6f7440, 1.0, 1); t.tint(0xb09a5e, np.clip(fbm(5, 21, 6) * 2.4 - .85, 0, 1) * .85); t.tint(0x5b4a34, np.clip(fbm(9, 25, 5) * 2.4 - 1.5, 0, 1) * .6); s = grain(3, 1, .8); t.mul(1 + s * .1); return t
@layer
def w_terre():          # bande plantée : terre, feuilles mortes, paillis
    t = photo(EZ + '/dirt_color.jpg', 0x8a7a62, .7, 2); r = np.random.RandomState(5)
    for k in range(900): x, y, a = r.randint(N), r.randint(N), r.uniform(0, 180); c = [0x9b7a45, 0x7d5a30, 0xb79a5a, 0x5d6b34][r.randint(4)]; cv2.ellipse(t.a, (int(x), int(y)), (int(r.randint(4, 9)), int(r.randint(2, 4))), a, 0, 360, (hexc(c) * r.uniform(.7, 1.1)).tolist(), -1, cv2.LINE_AA)
    return t
@layer
def w_sousbois():
    t = photo(EZ + '/dirt_color.jpg', 0x5f5a3a, .8, 3); t.tint(0x4f5e2c, np.clip(fbm(6, 31, 6) * 2.4 - .85, 0, 1) * .85); t.tint(0x8a6a38, np.clip(fbm(30, 32, 4) * 2.4 - 1.35, 0, 1) * .7); return t
@layer
def w_rue():            # enrobé des rues riveraines (même granulat que la chaussée)
    im = cv2.cvtColor(cv2.imread(os.path.join(ROOT, 'assets', 'real', 'road.webp')), cv2.COLOR_BGR2RGB).astype(np.float32) / 255; t = Tex(0x808080, .94); t.a = im * .86; t.h = im.mean(2) * 6; return t
@layer
def w_trottoir():
    t = Tex(0x9d978c, .9); t.mul(1 + grain(11, .06) + (fbm(5, 15) - .5) * .3); 
    for i in range(4): t.rect(i * 256, 0, i * 256 + 4, N, 0x6f6a61, h=-1); t.rect(0, i * 256, N, i * 256 + 4, 0x6f6a61, h=-1)
    return t
@layer
def w_gravier(): t = Tex(0x8d8a83, .97); t.mul(1 + grain(41, .1, 1.5) + grain(42, .07) + (fbm(3, 45) - .5) * .4); t.h = grain(41, 1, 1.5); return t
@layer
def w_zinc():
    t = Tex(0x7b838a, .42); 
    for i in range(8): t.rect(i * 128, 0, i * 128 + 8, N, 0x98a0a6, h=4); t.shade(i * 128 + 8, 0, i * 128 + 20, N, .7, 1, False)
    t.mul(1 + (fbm(5, 51) - .5) * .3); return t
@layer
def w_tuile():
    t = Tex(0x8f5f49, .9); r = np.random.RandomState(8)
    for j in range(24):
        for i in range(20): o = (j % 2) * 26; x = i * 51.2 + o; t.rect(x, j * 42.67, x + 50, j * 42.67 + 42, 0x8f5f49, k=r.uniform(.7, 1.2), h=1); t.shade(x, j * 42.67, x + 50, j * 42.67 + 14, .5, 1)
    t.mul(1 + (fbm(4, 61) - .5) * .4); return t
@layer
def w_plafond():        # sous-face de couverture : dalle béton suitée, poutrelles
    t = concrete(0x6d675e, 611, .3, 0); t.tint(0x25221e, np.clip(fbm(3, 71, 5) * 1.8 - .7, 0, 1) * .6)
    for i in range(4): t.rect(0, i * 256, N, i * 256 + 8, 0x3b3732, h=-2)
    return t
@layer
def w_metal(): t = Tex(0xa6b096, .5); t.mul(1 + (fbm(6, 81) - .5) * .2); return t   # peinture vert d'eau des candélabres et garde-corps
@layer
def w_blanc(): t = Tex(0xffffff, .85); t.mul(.96 + fbm(10, 91) * .08); return t      # neutre : teinté par sommet

def normal(t):
    h = cv2.GaussianBlur(np.pad(t.h, 8, mode='wrap'), (0, 0), .9)[8:-8, 8:-8]; h = cv2.resize(h, (256, 256), interpolation=cv2.INTER_AREA)
    p = np.pad(h, 2, mode='wrap'); gx = (p[2:-2, 3:-1] - p[2:-2, 1:-3]) * .5 * t.ns; gy = (p[3:-1, 2:-2] - p[1:-3, 2:-2]) * .5 * t.ns
    n = np.stack([-gx, gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); return n

if __name__ == '__main__':
    out = os.path.join(ROOT, 'assets', 'real'); os.makedirs(out, exist_ok=True); names = list(L); assert len(names) <= 96, len(names)
    A = [np.zeros((2048, 2048, 3), np.uint8) for _ in range(6)]; NL = (len(names) + 7) // 8; G = np.zeros((NL * 512, 4096), np.uint8); NR = np.zeros((NL * 256, 2048, 3), np.uint8); avg = {}
    for i, n in enumerate(names):
        t = L[n](); a = np.clip(cv2.resize(np.clip(t.a, 0, 1), (512, 512), interpolation=cv2.INTER_AREA), 0, 1); g = cv2.resize(t.g, (512, 512), interpolation=cv2.INTER_AREA); r = cv2.resize(t.r, (256, 256), interpolation=cv2.INTER_AREA)
        nn = normal(t); s, k = divmod(i, 16); y, x = divmod(k, 4); A[s][y * 512:y * 512 + 512, x * 512:x * 512 + 512] = (a * 255 + .5).astype(np.uint8)
        y, x = divmod(i, 8); G[y * 512:y * 512 + 512, x * 512:x * 512 + 512] = (np.clip(g, 0, 1) * 255).astype(np.uint8); NR[y * 256:y * 256 + 256, x * 256:x * 256 + 256] = np.dstack([(nn[..., 0] * .5 + .5) * 255, (nn[..., 1] * .5 + .5) * 255, np.clip(r, 0, 1) * 255]).astype(np.uint8)
        avg[n] = [round(float(v), 3) for v in a.mean((0, 1))]
    used = (len(names) + 15) // 16
    for s in range(used): cv2.imwrite(f'{out}/a{s}.webp', cv2.cvtColor(A[s][:((min(16, len(names) - s * 16) + 3) // 4) * 512], cv2.COLOR_RGB2BGR), [cv2.IMWRITE_WEBP_QUALITY, 84])
    # masque de vitrage : seules les façades en ont — moitié de résolution suffisante
    cv2.imwrite(f'{out}/g0.webp', cv2.resize(G, (2048, NL * 256), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 80]); cv2.imwrite(f'{out}/n0.webp', cv2.cvtColor(NR, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_WEBP_QUALITY, 88])
    open(os.path.join(ROOT, 'js', 'real-layers.js'), 'w').write('// généré par tools/real/textures.py\nexport const LAYERS = ' + json.dumps(names) + ';\nexport const LID = Object.fromEntries(LAYERS.map((n, i) => [n, i]));\n')
    print(len(names), 'couches'); [print(f, os.path.getsize(f'{out}/{f}') // 1024, 'Ko') for f in sorted(os.listdir(out))]
    if len(sys.argv) > 1:
        W = np.zeros((((len(names) + 9) // 10) * 200, 2000, 3), np.uint8)
        for i, n in enumerate(names):
            s, k = divmod(i, 16); y, x = divmod(k, 4); im = cv2.resize(A[s][y * 512:y * 512 + 512, x * 512:x * 512 + 512], (198, 198), interpolation=cv2.INTER_AREA); yy, xx = divmod(i, 10); W[yy * 200:yy * 200 + 198, xx * 200:xx * 200 + 198] = im; cv2.putText(W, n, (xx * 200 + 4, yy * 200 + 14), 0, .42, (255, 0, 0), 1, cv2.LINE_AA)
        cv2.imwrite(sys.argv[1], cv2.cvtColor(W, cv2.COLOR_RGB2BGR))

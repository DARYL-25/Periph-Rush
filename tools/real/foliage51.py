"""v51 — planche de feuillage 2048 × 1024 (8 cases de 512²) : branches entières composées à partir des rameaux photographiés d'ez-tree (licence MIT).
0 platane / érable · 1 robinier / ailante · 2 pin / cèdre · 3 arbuste dense · 4 tilleul / peuplier · 5 vigne vierge / lierre · 6 hautes herbes · 7 écorces (platane | brune | pin | grise)
Chaque branche part du bas de la case (milieu) et monte ; le ciel reste visible entre les feuilles."""
import numpy as np, cv2, os
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); E = os.environ.get('EZPKG', '/tmp/npm/ez/package/src/lib/assets'); S = 1024
rs = np.random.RandomState(51)
def sprite(n, hue=None):
    a = np.asarray(Image.open(f'{E}/leaves/{n}_color.png').convert('RGBA')).copy()
    if hue is not None:
        h = cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2HSV); h[..., 0] = hue + (h[..., 0].astype(int) - 18) // 2; h[..., 1] = (h[..., 1] * .72).astype(np.uint8); h[..., 2] = (h[..., 2] * .68).astype(np.uint8); a[..., :3] = cv2.cvtColor(h, cv2.COLOR_HSV2RGB)
    a = a.astype(np.float32) / 255; a[..., :3] *= a[..., 3:]; return [cv2.resize(a, (1024 >> k, 1024 >> k), interpolation=cv2.INTER_AREA) for k in range(4)]
def put(rgb, al, spr, x, y, ang, size, tone):
    """rameau : pied en (x, y), direction ang (0 = vers le haut), longueur size px"""
    k = 0
    while k < 3 and spr[k + 1].shape[0] > size * 1.1: k += 1
    sp = spr[k]; n = sp.shape[0]; sc = size / n; M = cv2.getRotationMatrix2D((n / 2, n * .97), -np.degrees(ang), sc); M[0, 2] += x - n / 2; M[1, 2] += y - n * .97
    w = cv2.warpAffine(sp, M, (S, S), flags=cv2.INTER_LINEAR); A = w[..., 3:]; rgb *= 1 - A; rgb += w[..., :3] * np.array(tone, np.float32); al *= 1 - A[..., 0]; al += A[..., 0]
def spray(sprs, n1, size, spread, L, col, dens=1., sat=.8, twig=(.20, .16, .12), up=.25):
    """branche ramifiée : axe + rameaux secondaires alternes, feuilles du fond plus sombres"""
    rgb = np.zeros((S, S, 3), np.float32); al = np.zeros((S, S), np.float32); ax = []; x, y, a = S / 2, S * .985, rs.uniform(-.08, .08)
    for i in range(14): ax.append((x, y, a)); x += np.sin(a) * L * S / 14; y -= np.cos(a) * L * S / 14; a += rs.uniform(-.16, .16) - a * .15
    T = []
    for i in range(n1):
        f = .16 + .84 * i / (n1 - 1); j = min(13, int(f * 13)); px, py, pa = ax[j]; sd = 1 if i % 2 else -1; an = pa + sd * (spread * (1.05 - .55 * f)) + rs.uniform(-.18, .18); ln = (.44 - .26 * abs(f - .42)) * rs.uniform(.68, .98) * S; q = [(px, py)]
        for t in np.linspace(.12, 1, 7): an -= sd * up * .12; px += np.sin(an) * ln / 7; py -= np.cos(an) * ln / 7; q.append((px, py)); T += [(px, py, an + rs.uniform(-.9, .9), t)] * int(np.ceil(dens))
        cv2.polylines(rgb, [np.array(q, np.int32)], False, twig, 5, cv2.LINE_AA); cv2.polylines(al, [np.array(q, np.int32)], False, 1., 5, cv2.LINE_AA)
    for (px, py, pa) in ax[3:]: T += [(px, py, pa + rs.uniform(-1.2, 1.2), .5)] * int(np.ceil(dens))
    q = np.array([(p[0], p[1]) for p in ax], np.int32); cv2.polylines(rgb, [q], False, twig, 9, cv2.LINE_AA); cv2.polylines(al, [q], False, 1., 9, cv2.LINE_AA)
    rs.shuffle(T); n = len(T)
    for i, (px, py, an, t) in enumerate(T):
        d = i / n; k = (.42 + .62 * d ** .8) * rs.uniform(.86, 1.14); w = rs.uniform(.94, 1.1); put(rgb, al, sprs[rs.randint(len(sprs))], px + rs.uniform(-14, 14), py + rs.uniform(-14, 14), an, size * S * rs.uniform(.75, 1.2), (col[0] * k * w, col[1] * k, col[2] * k / w))
    g = rgb.mean(2, keepdims=True); return finish(g + (rgb - g) * sat, al)
def finish(rgb, al, res=512):
    al = np.clip(al, 0, 1); c = rgb / np.maximum(al, .05)[..., None]; m = (al > .4).astype(np.float32); avg = (c * m[..., None]).sum((0, 1)) / m.sum(); out = c * m[..., None]; w = m.copy()
    for s in (3, 9, 28): b = cv2.GaussianBlur(c * m[..., None], (0, 0), s); q = cv2.GaussianBlur(m, (0, 0), s); f = (w < .5) & (q > .02); out[f] = (b / np.maximum(q, 1e-4)[..., None])[f]; w[f] = 1
    out[w < .5] = avg; return cv2.resize(np.dstack([np.clip(out, 0, 1), al]), (res, res), interpolation=cv2.INTER_AREA)
oak, ash, pine, asp = sprite('oak'), sprite('ash'), sprite('pine'), sprite('aspen', 40)
def herbes():
    rgb = np.zeros((S, S, 3), np.float32); al = np.zeros((S, S), np.float32); g = np.linspace(0, 1, 12)
    for i in range(330):
        f = i / 330; x0 = S / 2 + rs.normal(0, .15) * S; h = S * rs.uniform(.3, .95) * (1 - .45 * abs(x0 / S - .5) * 2); b = rs.normal(0, .28) + (x0 / S - .5) * .8; dry = rs.rand() < .42; c = np.array((.52, .46, .27) if dry else (.25, .33, .11), np.float32) * (.5 + .7 * f) * rs.uniform(.8, 1.2); xs = x0 + b * h * g ** 1.9; ys = S * 1.0 - h * g; wd = rs.uniform(3, 8)
        L = np.stack([xs - wd * (1 - g ** 1.5), ys], 1); Q = np.stack([xs + wd * (1 - g ** 1.5), ys], 1)[::-1]; P = np.vstack([L, Q]).astype(np.int32); cv2.fillPoly(rgb, [P], c.tolist(), cv2.LINE_AA); cv2.fillPoly(al, [P], 1., cv2.LINE_AA)
        if dry and rs.rand() < .5:
            for e in np.linspace(-.5, .5, 7): put(rgb, al, asp, xs[-1] + e * 6, ys[-1] + (e + .5) * 40, rs.uniform(-.5, .5), 26, (1.1, .72, .5))
    for i in range(26): put(rgb, al, ash if i % 3 else oak, S / 2 + rs.normal(0, .17) * S, S * rs.uniform(.8, 1.0), rs.uniform(-1.1, 1.1), S * rs.uniform(.16, .3), (.62, .66, .5))
    return finish(rgb, al)
def vigne():   # nappe pleine de feuilles retombantes
    rgb = np.zeros((S, S, 3), np.float32); al = np.zeros((S, S), np.float32)
    H = .30 + .55 * np.interp(np.linspace(0, 1, 101), np.linspace(0, 1, 9), rs.rand(9))
    for i in range(420):
        f = i / 420; X = rs.uniform(.08, .92); k = (.35 + .7 * f) * rs.uniform(.8, 1.2); r = rs.rand() < .025; put(rgb, al, oak, X * S, rs.uniform(.02, H[int(X * 100)]) * S, np.pi + rs.normal(0, .6), S * rs.uniform(.16, .28), (k * (1.0 if r else .72), k * (.5 if r else .78), k * .6))
    return finish(rgb, al)
def ecorces():
    o = np.zeros((512, 512, 4), np.float32); o[..., 3] = 1
    def bk(n, col, sat, con): a = cv2.cvtColor(cv2.imread(f'{E}/bark/{n}_color_1k.jpg'), cv2.COLOR_BGR2RGB).astype(np.float32) / 255; a = cv2.resize(a, (128, 512), interpolation=cv2.INTER_AREA); g = a.mean(2, keepdims=True); a = g + (a - g) * sat; a = a.mean() + (a - a.mean()) * con; return a * np.array(col, np.float32)
    p = bk('willow', (1.0, .98, .88), .5, .8); n = cv2.resize(rs.rand(40, 11).astype(np.float32), (128, 512), interpolation=cv2.INTER_CUBIC); m = np.clip((n - .5) * 5, 0, 1)[..., None]; p = p * (1 - m) * .82 + m * np.array((.60, .58, .46), np.float32)   # platane : plaques claires
    o[:, :128, :3] = p; o[:, 128:256, :3] = bk('oak', (.76, .74, .70), .3, .9); o[:, 256:384, :3] = bk('pine', (.74, .74, .73), .4, .9); o[:, 384:, :3] = bk('willow', (.72, .68, .62), .5, 1.); return np.clip(o, 0, 1)
C = [spray([oak], 16, .16, 1.05, .70, (.90, .86, .66), 1.05, .66), spray([ash], 14, .20, 1.15, .70, (.96, .94, .70), 1., .74), spray([pine], 14, .20, 1.2, .74, (.62, .74, .66), 1., .55, up=-.1), spray([oak, ash, asp], 19, .15, 1.3, .62, (1.0, .98, .74), 1.3, .64), spray([asp], 16, .19, .95, .70, (.70, .74, .50), 1.1, .7), vigne(), herbes(), ecorces()]
im = np.vstack([np.hstack(C[:4]), np.hstack(C[4:])]); im = (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8); f = f'{R}/assets/real51/leaves.webp'
Image.fromarray(im, 'RGBA').save(f, quality=84, exact=True, alpha_quality=85, method=6); bg = Image.new('RGB', (2048, 1024), (150, 180, 210)); i2 = Image.fromarray(im, 'RGBA'); bg.paste(i2, (0, 0), i2); bg.save('/tmp/s51/leaves.jpg', quality=88)
print(os.path.getsize(f) // 1024, 'Ko', [round(float(c[..., 3].mean()), 2) for c in C], [np.round(c[..., :3][c[..., 3] > .5].mean(0), 2).tolist() for c in C])

"""v30 — cartes de feuillage (4 × 512²) composées à partir des rameaux photographiés d'ez-tree (licence MIT, D. Greenheck).
0 platane/chêne · 1 robinier/ailante/frêne · 2 cèdre/pin · 3 arbuste. → assets/real/leaves.webp + bark.webp"""
import numpy as np, cv2, os
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); E = os.environ.get('EZPKG', '/tmp/npm/ez/package/src/lib/assets')
rs = np.random.RandomState(4)
def sprite(n): return np.asarray(Image.open(f'{E}/leaves/{n}_color.png').convert('RGBA')).astype(np.float32) / 255
def comp(sprs, n, smin, smax, rad, col, sat, S=1024, flat=1.0):
    rgb = np.zeros((S, S, 3), np.float32); al = np.zeros((S, S), np.float32)
    for k in range(n):
        sp = sprs[rs.randint(len(sprs))]; f = k / n; a = rs.uniform(0, 2 * np.pi); d = rad * S * np.sqrt(rs.rand()) * (1.02 - .42 * f); cx, cy = S / 2 + np.cos(a) * d, S / 2 + np.sin(a) * d * flat
        sc = rs.uniform(smin, smax) * S / sp.shape[0]; ang = np.degrees(-a) - 90 + rs.uniform(-55, 55); M = cv2.getRotationMatrix2D((sp.shape[1] / 2, sp.shape[0] * .6), ang, sc); M[0, 2] += cx - sp.shape[1] / 2; M[1, 2] += cy - sp.shape[0] * .6
        pm = sp.copy(); pm[..., :3] *= pm[..., 3:]; w = cv2.warpAffine(pm, M, (S, S), flags=cv2.INTER_AREA)
        A = w[..., 3]; c = w[..., :3] / np.maximum(A, 1e-4)[..., None]; g = c.mean(2, keepdims=True); c = g + (c - g) * sat; c = c * np.array(col, np.float32) * (.38 + .75 * f) * rs.uniform(.85, 1.15)
        rgb = rgb * (1 - A[..., None]) + c * A[..., None]; al = al * (1 - A) + A
    al = np.clip((al - .3) * 2.2, 0, 1); rgb = rgb / np.maximum(al, .02)[..., None] if False else rgb
    # diffusion de la couleur sous les zones transparentes (pas de liseré sombre aux mip-maps)
    m = (al > .5).astype(np.float32); b = cv2.GaussianBlur(rgb * m[..., None], (0, 0), 24) / (cv2.GaussianBlur(m, (0, 0), 24)[..., None] + 1e-4); avg = (rgb * m[..., None]).sum((0, 1)) / m.sum(); b = np.where((cv2.GaussianBlur(m, (0, 0), 24) > .02)[..., None], b, avg); rgb = rgb * m[..., None] + b * (1 - m[..., None])
    return cv2.resize(np.dstack([rgb, al]), (512, 512), interpolation=cv2.INTER_AREA)
oak, ash, pine, asp = [sprite(n) for n in ('oak', 'ash', 'pine', 'aspen')]
T = [comp([oak], 74, .20, .34, .34, (.92, .86, .70), .72), comp([ash], 88, .24, .40, .35, (1.05, 1.02, .78), .74), comp([pine], 60, .24, .40, .36, (.72, .86, .80), .6, flat=.62), comp([oak, ash], 96, .16, .28, .37, (.96, .92, .74), .7)]
im = np.vstack([np.hstack(T[:2]), np.hstack(T[2:])]); im = (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)
Image.fromarray(im, 'RGBA').save(f'{R}/assets/real/leaves.webp', quality=86, exact=True, alpha_quality=90)
b = cv2.imread(f'{E}/bark/willow_color_1k.jpg'); cv2.imwrite(f'{R}/assets/real/bark.webp', cv2.resize(b, (256, 512), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 82])
bg = Image.new('RGB', (1024, 1024), (150, 175, 205)); i2 = Image.fromarray(im, 'RGBA'); bg.paste(i2, (0, 0), i2); bg.save('/tmp/snap/leaves.jpg'); print(os.path.getsize(f'{R}/assets/real/leaves.webp') // 1024, 'Ko')

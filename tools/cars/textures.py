# Matières partagées (base commune v64) : relief (normales) + variation (teinte et rugosité), carreaux raccordables, calculés, aucune photo.
# python3 textures.py ../../assets/matieres
import numpy as np, sys, os
from PIL import Image
from scipy.ndimage import gaussian_filter as G
from scipy.spatial import cKDTree
n = 256; rng = np.random.default_rng(7); o = sys.argv[1]; os.makedirs(o, exist_ok=True); yy, xx = np.mgrid[0:n, 0:n] / n
b = lambda a, s: G(a, s, mode='wrap'); nrm = lambda a: (a - a.min()) / (a.max() - a.min())
def bruit(s): return nrm(b(rng.random((n, n)), s))
def cellules(k, jit=.8):
    g = np.stack(np.meshgrid(np.arange(k), np.arange(k), indexing='ij'), -1).reshape(-1, 2) / k + rng.random((k * k, 2)) * jit / k; T = np.vstack([g + [i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)])
    w = np.stack([yy + (bruit(6) - .5) * .02, xx + (bruit(6) - .5) * .02], -1).reshape(-1, 2); d, _ = cKDTree(T).query(w, k=2); return (d[:, 1] - d[:, 0]).reshape(n, n) * k
def sortir(nom, h, force, teinte, q=88):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * force; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * force; N = np.stack([-dx, dy, np.ones_like(h)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
    Image.fromarray(((N * .5 + .5) * 255).round().astype(np.uint8)).save(f'{o}/{nom}_n.webp', quality=q, method=6); Image.fromarray((np.clip(teinte, 0, 1) * 255).astype(np.uint8)).convert('RGB').save(f'{o}/{nom}_v.webp', quality=82, method=6)
c = np.clip(cellules(22) * 2.4, 0, 1) ** .6; h = b(c, .8) + .10 * bruit(1); sortir('cuir', h, 3.2, .80 + .20 * b(c, 1) - .08 * bruit(20))
f = 32; u, v = xx * f, yy * f; dessus = ((np.floor(u) + np.floor(v)) % 2) < 1; pr = lambda t: np.sqrt(np.clip(1 - (2 * (t % 1) - 1) ** 2, 0, 1)); h = np.where(dessus, pr(u) * (.6 + .4 * pr(v)), pr(v) * (.6 + .4 * pr(u))); h = b(h, .6) + .25 * bruit(.8); ch = b(rng.random((n, n)) * dessus, .7); sortir('tissu', h, 2.6, .66 + .20 * nrm(h) + .22 * nrm(ch) + .06 * (bruit(3) - .5))
h = b(np.clip(cellules(44, 1.) * 1.6, 0, 1), .7) + .35 * bruit(1.2); sortir('grain', h, 1.9, .84 + .16 * nrm(h))
h = .6 * bruit(.7) + .4 * bruit(2.2); sortir('moquette', h, 5.0, .60 + .40 * nrm(h))
# pneu : u le long de la roue (une texture = 1/12 de tour), v 0 → .5 flanc (jante → épaule), .5 → 1 bande de roulement
h = np.zeros((n, n)); t = yy * 2
fl = t < 1; nerv = (np.abs(((xx * 48) % 1) - .5) < .27) * ((t > .70) & (t < .86)); h += fl * (.55 * nerv + .5 * (np.abs(t - .90) < .012) + .5 * (np.abs(t - .66) < .010) + .4 * (np.abs(t - .16) < .012) + .3 * ((t > .24) & (t < .27)))
bloc_ = fl & (t > .36) & (t < .56) & (((xx * 6) % 1) > .18) & (((xx * 6) % 1) < .74) & (xx > .12) & (xx < .80); h += .45 * bloc_        # marquage neutre en relief
s = (t - 1); tr = t >= 1; ch = np.zeros((n, n), bool)
for z0 in (.24, .42, .58, .76): ch |= np.abs(s - z0) < .022
la = (np.abs((((xx * 9 + np.abs(s - .5) * 2.2) % 1) - .5)) < .055) & ((s < .20) | (s > .80)); lb = (np.abs((((xx * 18 + s * 3) % 1) - .5)) < .06) & (s > .46) & (s < .54) | (np.abs((((xx * 14 - s * 3) % 1) - .5)) < .05) & ((np.abs(s - .33) < .055) | (np.abs(s - .67) < .055)); h += tr * (1.4 - 1.4 * (ch | la) - .9 * lb)
h = b(h, .7); sortir('pneu', h, 2.4, .74 + .10 * bruit(2) + .22 * np.where(tr, h / 1.4, h), 90)
print({q: os.path.getsize(f'{o}/{q}') // 1024 for q in sorted(os.listdir(o))}, 'Ko')

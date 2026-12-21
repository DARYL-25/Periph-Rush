"""v30 — enrobé (1024², tuile de 5 m), normales et bruit de variation → assets/real/{road,roadn,noise}.webp"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import textures as X, numpy as np, cv2
N = 1024; o = os.path.join(X.ROOT, 'assets', 'real') + '/'
t = X.Tex(0x7d7972, .95)
def stones(n, seed, smin, smax, cols):
    r = np.random.RandomState(seed)
    for k in range(n):
        x, y = r.randint(0, N), r.randint(0, N); s = r.uniform(smin, smax); c = X.hexc(cols[r.randint(len(cols))]) * r.uniform(.9, 1.08); a = r.uniform(0, 180)
        for ox in ((0, -N) if x > N - 6 else (0, N) if x < 6 else (0,)):
            for oy in ((0, -N) if y > N - 6 else (0, N) if y < 6 else (0,)):
                p = (int((x + ox) * 8), int((y + oy) * 8)); ax = (int(s * 8), int(s * 8 * r.uniform(.6, 1))); cv2.ellipse(t.a, p, ax, a, 0, 360, c.tolist(), -1, cv2.LINE_AA, 3); cv2.ellipse(t.h, p, ax, a, 0, 360, float(r.uniform(.5, 1.3)), -1, cv2.LINE_AA, 3)
stones(60000, 1, .7, 1.6, [0x85817a, 0x716d66, 0x8f8b83, 0x68645e, 0x98938a, 0x7a766e]); stones(5000, 2, 1.0, 1.9, [0xa29d93, 0x5f5b55, 0x968f84])
t.mul(1 + (X.fbm(3, 5) - .5) * .12 + (X.fbm(14, 6) - .5) * .10 + X.grain(3, .035))
cv2.imwrite(o + 'road.webp', cv2.cvtColor((np.clip(t.a, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_WEBP_QUALITY, 78])
h = cv2.GaussianBlur(np.pad(t.h, 4, mode='wrap'), (0, 0), .8)[4:-4, 4:-4]; h = cv2.resize(h, (512, 512), interpolation=cv2.INTER_AREA); p = np.pad(h, 1, mode='wrap'); gx = p[1:-1, 2:] - p[1:-1, :-2]; gy = p[2:, 1:-1] - p[:-2, 1:-1]; n = np.stack([-gx * 1.1, gy * 1.1, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
cv2.imwrite(o + 'roadn.webp', cv2.cvtColor(((n * .5 + .5) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_WEBP_QUALITY, 84])
a, b, c = X.fbm(5, 71, 7), X.fbm(18, 72, 6), X.fbm(9, 73, 7, gain=.62); f = lambda z: (np.clip((z - z.min()) / (z.max() - z.min()), 0, 1) * 255).astype(np.uint8)
cv2.imwrite(o + 'noise.webp', cv2.resize(np.dstack([f(c), f(b), f(a)]), (512, 512), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 92])

"""Contrôle de la signalisation sur tout le tour : panneaux qui se chevauchent, qui entrent dans un mur ou une barrière, ou masqués (arbre, pont).
Usage : python3 tools/signcheck.py [s0 s1]   (serveur de test sur 8814)"""
import sys, json
from playwright.sync_api import sync_playwright
a = float(sys.argv[1]) if len(sys.argv) > 1 else 0; b = float(sys.argv[2]) if len(sys.argv) > 2 else 34951
JS = r"""([s0, s1]) => {
  const P = window.__periph, W = P.world, T = W.T, t = P.track, L = t.length, CL = 34951.45 / W.chunkCount(), out = [];
  for (const [k, c] of W.chunks) P.scene.remove(c.group); W.chunks.clear(); W.signLog = []; W.prebuild((s0 + s1) / 2);
  const signM = new Set(W.mats.signCache.values()), names = new Map(), seen = new Set();
  const walk = (o, n, d) => { if (!o || typeof o !== 'object' || d > 3 || seen.has(o)) return; seen.add(o); for (const k in o) { const v = o[k]; if (v && v.isMaterial) { if (!names.has(v)) names.set(v, n + '.' + k); } else if (v && typeof v === 'object' && !v.isObject3D && !v.isTexture && !Array.isArray(v) && !(v instanceof Map)) walk(v, k, d + 1); } };
  walk(W.mats, '', 0); for (const k of ['real', 'V', 'realMats', 'veg']) walk(W[k], k, 0);
  const M = []; for (const [k, c] of W.chunks) { c.group.updateMatrixWorld(true); c.group.traverse((o) => { if (o.isMesh && !signM.has(o.material)) M.push(o); }); }
  const ray = new T.Raycaster(), V = (x, y, z) => new T.Vector3(x, y, z);
  const hit = (A, B2) => { const d = B2.clone().sub(A), l = d.length(); ray.set(A, d.normalize()); ray.far = l; const r = ray.intersectObjects(M, false).filter((h) => { const n = names.get(h.object.material) || ''; return !/\.(metal|sign)/.test(n); })[0]; return r && [names.get(r.object.material) || r.object.name || r.object.material.type, +r.distance.toFixed(2), +(l).toFixed(1)]; };
  const S = W.signLog.filter((q) => q.s >= s0 && q.s < s1); W.signLog = null;
  for (const q of S) {
    const C = (u, v, f = 0.03) => V(q.c[0] + q.ax[0] * q.w / 2 * u + q.n[0] * f, q.y + q.h / 2 * v, q.c[1] + q.ax[1] * q.w / 2 * u + q.n[1] * f);
    for (const [A, B2] of [[C(-1, -.95), C(1, -.95)], [C(1, .95), C(-1, .95)], [C(1, 0), C(-1, 0)], [C(-1, 0), C(1, 0)]]) { const h = hit(A, B2); if (h) { out.push(['MUR', +q.s.toFixed(1), +q.lat.toFixed(2), +q.w.toFixed(2), +q.h.toFixed(2), +(q.y).toFixed(2), ...h]); break; } }
    if (q.rev || q.h < .5) continue;
    const e = {}; let n = 0, w = null; for (const back of [30, 60]) { t.pointAt(q.s - back, e); const l = q.lat < 4 ? 4 : 7; const eye = V(e.x + e.rx * l, e.y + 1.4, e.z + e.rz * l); for (const u of [-.6, .6]) { const h = hit(eye, C(u, 0, .2)); if (h) { n++; w = h; } } }
    if (n > 1) out.push(['MASQUE', +q.s.toFixed(1), +q.lat.toFixed(2), +q.w.toFixed(2), n, ...w]);
  }
  for (let i = 0; i < S.length; i++) for (let j = i + 1; j < S.length; j++) { const p = S[i], q = S[j]; if (p.rev !== q.rev || Math.abs(p.s - q.s) > 3 || p.uuid === q.uuid) continue; const ox = Math.min(p.lat + p.w / 2, q.lat + q.w / 2) - Math.max(p.lat - p.w / 2, q.lat - q.w / 2), oy = Math.min(p.y + p.h / 2, q.y + q.h / 2) - Math.max(p.y - p.h / 2, q.y - q.h / 2); if (ox > .02 && oy > .02) out.push(['CHEVAUCHE', +p.s.toFixed(1), +p.lat.toFixed(2), +p.w.toFixed(2), +q.s.toFixed(1), +q.lat.toFixed(2), +q.w.toFixed(2)]); }
  return [S.length, out];
}"""
with sync_playwright() as pw:
    br = pw.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
    pg = br.new_page(viewport={"width": 320, "height": 180}); pg.set_default_timeout(0)
    pg.on("pageerror", lambda e: print("ERR", e))
    pg.goto("http://127.0.0.1:8814/?test", wait_until="load")
    for _ in range(600):
        pg.wait_for_timeout(500)
        if pg.evaluate("!!(window.__periph && window.__periph.step)"): break
    pg.evaluate("document.getElementById('m-play').click()"); pg.evaluate("window.__periph.step(1)")
    n = 0; s = a
    while s < b:
        k, o = pg.evaluate(JS, [s, min(s + 200, b)]); n += k
        for r in o: print(*r, flush=True)
        s += 200
    print("panneaux contrôlés :", n); br.close()

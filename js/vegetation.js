// ============================================================
// Périph' Rush — v51 : arbres à vraie charpente (tronc, charpentières, rameaux) portant des branches photographiées.
// Un arbre = UNE géométrie (bois + feuillage, même planche leaves.webp 4 × 2 cases), hauteur 1, instanciée ; 3 silhouettes par essence, 3 niveaux de détail.
// Essences : 0 platane / érable · 1 robinier / ailante · 2 pin / cèdre · 3 arbuste · 4 peuplier · 5 cépée (tilleul, charme)
// ============================================================
import { rng } from './utils.js';
const CELL = (c) => [(c % 4) * .25, c < 4 ? .5 : 0];                    // coin bas-gauche de la case (v vers le haut)
const norm = (a) => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }, cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k];
class Geo {
  constructor() { this.p = []; this.n = []; this.u = []; this.c = []; this.i = []; }
  v(p, n, u, w, c) { this.p.push(p[0], p[1], p[2]); this.n.push(n[0], n[1], n[2]); this.u.push(u, w); this.c.push(c[0], c[1], c[2]); return this.p.length / 3 - 1; }
  // tronçon de bois : points, rayons, colonne d'écorce (0..3), nombre de côtés
  wood(P, R, bark, sides, k = 1) {
    const [cu, cv] = CELL(7), u0 = cu + bark * .0625 + .008, du = .0465; let prev = null, len = 0;
    for (let j = 0; j < P.length; j++) {
      const d = norm(add(P[Math.min(j + 1, P.length - 1)], P[Math.max(j - 1, 0)], -1)), a = norm(cross(d, Math.abs(d[1]) > .9 ? [1, 0, 0] : [0, 1, 0])), b = cross(d, a), ring = []; if (j) len += Math.hypot(...add(P[j], P[j - 1], -1));
      const w = .01 + .48 * (.5 - .5 * Math.cos(Math.min(1, len * 1.1) * Math.PI)), sh = .58 + .26 * Math.min(1, P[j][1] * 2.2);
      for (let s = 0; s <= sides; s++) { const t = s / sides * 6.2832, n = add([a[0] * Math.cos(t), a[1] * Math.cos(t), a[2] * Math.cos(t)], b, Math.sin(t)); ring.push(this.v(add(P[j], n, R[j]), n, u0 + du * Math.abs(1 - 2 * s / sides), cv + w, [sh * k, sh * k, sh * k])); }
      if (prev) for (let s = 0; s < sides; s++) this.i.push(prev[s], prev[s + 1], ring[s + 1], prev[s], ring[s + 1], ring[s]);
      prev = ring;
    }
  }
  // branche feuillue : pied en p, direction d, longueur s ; `N` normale d'éclairage au bout, `ao` assombrissement
  card(p, d, s, cell, roll, N, ao, wide = 1) {
    d = norm(d); let a = cross(d, [0, 1, 0]); if (Math.hypot(...a) < .15) a = [1, 0, 0]; a = norm(a); const b = cross(d, a), x = add([a[0] * Math.cos(roll), a[1] * Math.cos(roll), a[2] * Math.cos(roll)], b, Math.sin(roll)), [cu, cv] = CELL(cell), h = s * .5 * wide, q = [];
    for (const [e, g] of [[-1, 0], [1, 0], [1, 1], [-1, 1]]) { const w = add(add(p, x, e * h), d, g * s), n = norm(add(add(N, x, e * .3), d, g * .25)), k = ao * (.74 + .3 * g); q.push(this.v(w, n, cu + .125 + e * .121, cv + .006 + g * .488, [k, k, k])); }
    this.i.push(q[0], q[1], q[2], q[0], q[2], q[3]);
  }
  build(T) { const g = new T.BufferGeometry(), f = (a, n) => new T.Float32BufferAttribute(a, n); g.setAttribute('position', f(this.p, 3)); g.setAttribute('normal', f(this.n, 3)); g.setAttribute('uv', f(this.u, 2)); g.setAttribute('color', f(this.c, 3)); g.setIndex(this.i); g.computeBoundingSphere(); return g; }
}
//        fourche, sommet, rayon, charpentières, rameaux, taille branche, case, écorce, rayon du tronc, montée, dépouillement
const E = [[.24, .99, .36, 8, 5, .215, 0, 0, .019, .72, .10], [.26, .99, .31, 8, 4, .215, 1, 3, .015, .85, .2], [.10, .98, .30, 0, 0, .22, 2, 2, .020, 0, 0], [0, .92, .56, 9, 2, .52, 3, 1, .012, .9, 0], [.10, .99, .12, 13, 1, .20, 4, 3, .017, 2.2, 0], [.16, .98, .40, 9, 4, .235, 4, 1, .017, .9, .06]];
export function treeGeo51(T, kind, lod, variant = 0) {
  const [y0, y1, W, n1, n2, sz, cell, bark, tr, rise, bare] = E[kind], rd = rng(9100 + kind * 31 + variant * 7), G = new Geo(), near = lod === 0, mid = lod === 1, cy = (y0 + y1) * .53, ry = (y1 - y0) * .52, jit = (k) => (rd() - .5) * k;
  const lean = [jit(.10), jit(.10)], ax = (t) => [lean[0] * t * t + Math.sin(t * 5 + variant) * .008, t, lean[1] * t * t + Math.cos(t * 4 + variant * 2) * .008];
  const light = (p) => norm([p[0] / W, (p[1] - cy) / ry * .8 + .42, p[2] / W]), ao = (p) => { const r = Math.min(1, Math.hypot(p[0] / W, (p[1] - cy) / ry, p[2] / W)); return (.60 + .44 * r) * (.82 + .22 * Math.min(1, Math.max(0, (p[1] - y0) / (y1 - y0)))); };
  const sides = near ? 7 : mid ? 4 : 3, C = [];                          // C : ancrages de branches feuillues [pied, direction, échelle]
  if (kind === 2) { // conifère : verticilles étagés
    const ts = near ? [-.03, .1, .35, .7, .96] : [-.03, .5, .92]; G.wood(ts.map(ax), ts.map((t) => tr * (1.05 - t)), bark, sides); const lv = near ? 13 : mid ? 9 : 5, ced = variant === 1;
    for (let l = 0; l < lv; l++) { const f = l / (lv - 1), y = y0 + (y1 - y0 - .1) * f, R = W * (ced ? (1 - .45 * f) * (.7 + .5 * rd()) : (1.02 - f) + .06), m = (near ? 7 : mid ? 5 : 4) - (f > .7 ? 1 : 0); for (let k = 0; k < m; k++) { const a = l * 2.1 + k / m * 6.2832 + jit(.5), d = [Math.cos(a), ced ? .06 + jit(.12) : .1 - .28 * (1 - f) + jit(.1), Math.sin(a)], p = ax(y); G.card(p, d, R * (1.05 + jit(.25)), cell, 1.571 + jit(.5), norm([d[0], .9, d[2]]), .62 + .4 * f, 1.0); if (near || (mid && k % 2)) G.card(add(p, d, R * .2), add(d, [0, .22, 0]), R * .85, cell, jit(.6), norm([d[0], .7, d[2]]), .7 + .35 * f, .8); } }
    for (let k = 0; k < 2; k++) G.card(ax(y1 - .17), [0, 1, 0], .19, cell, k * 1.571, [0, 1, 0], 1, .7); return G.build(T);
  }
  if (kind === 3) { // arbuste : tiges depuis le sol
    const m = near ? 26 : mid ? 12 : 6, big = near ? 1 : mid ? 1.25 : 1.6; for (let k = 0; k < m; k++) { const a = k * 2.4 + jit(.6), f = (k + .5) / m, r = W * .55 * Math.sqrt(f), p = [Math.cos(a) * r * .75, Math.max(0, .24 * (1 - f) + jit(.16)), Math.sin(a) * r * .75], d = [Math.cos(a) * (.25 + f), .95 - f * .35, Math.sin(a) * (.25 + f)]; G.card(p, d, sz * big * (.85 + jit(.5)), cell, jit(2.6), norm([d[0], .65, d[2]]), .66 + .34 * rd(), 1.05); } return G.build(T);
  }
  const top = kind === 4 ? .95 : .62 + .1 * rd(), ts = near ? [-.03, .03, y0 * .6, y0, (y0 + top) / 2, top] : mid ? [-.03, y0, top] : [-.03, y0 * 1.6]; G.wood(ts.map(ax), ts.map((t, i) => tr * (i === 0 ? 1.5 : Math.max(.22, 1.08 - t * 1.25))), bark, sides);
  for (let i = 0; i < n1; i++) {
    const f = (i + .5) / n1, t = y0 + (top - y0) * f, a = i * 2.39996 + variant + jit(.6), el = rise * (.55 + f * 1.1) + jit(.25), p = ax(t), env = W * (kind === 4 ? 1 : (.78 + .34 * rd()) * Math.sqrt(Math.max(.12, 1 - ((t + .12 - cy) / (ry * 1.25)) ** 2))), d = norm([Math.cos(a), el, Math.sin(a)]);
    const L = Math.min(env / Math.max(.25, Math.hypot(d[0], d[2])), (y1 - sz * .55 - t) / Math.max(.2, d[1])), q1 = add(add(p, d, L * .45), [0, .02, 0]), q2 = add(add(p, d, L * .86), [jit(.05), .045, jit(.05)]), r0 = tr * (.55 - .25 * f);
    if (!(lod === 2)) G.wood([p, q1, q2], [r0, r0 * .62, r0 * .25], bark, near ? 5 : 3, .92);
    const skip = rd() < bare;                                            // quelques branches presque nues
    C.push([q2, add(d, [jit(.4), .35, jit(.4)]), 1]); if (!skip) C.push([q1, add(d, [jit(1.3), .5 + jit(.5), jit(1.3)]), .85]);
    for (let j = 0; j < n2; j++) { if (skip && j % 2) continue; const u = .3 + .6 * (j + .5) / n2, sg = j % 2 ? 1 : -1, b = add(p, d, L * u), an = a + sg * (.75 + rd() * .6), e = norm([Math.cos(an), el * .55 + .25 + jit(.7), Math.sin(an)]), l = env * (.30 + .24 * rd()), c = add(b, e, l); if (near) G.wood([b, c], [r0 * .42, r0 * .14], bark, 3, .85); C.push([add(b, e, l * .7), add(e, [0, .2, 0]), .82 + rd() * .3]); }
  }
  C.push([ax(top), [jit(.3), 1, jit(.3)], 1.1], [ax(top * .92), [jit(1), 1, jit(1)], 1]);
  const keep = near ? 1 : mid ? .6 : .3, big = near ? 1 : mid ? 1.25 : 1.7; let acc = 0;
  C.forEach(([p, d, s], k) => { acc += keep; if (acc < 1) return; acc -= 1; const tip = add(p, norm(d), sz * .6), N = light(tip), o = ao(tip); G.card(p, d, sz * s * big * (.82 + rd() * .3), cell, jit(3), N, o, 1.0); if (near && k % 5 < 3) { const d2 = norm(add(norm(d), [jit(1.5), jit(1.1), jit(1.5)])); G.card(add(p, d2, -.02), d2, sz * s * (.72 + rd() * .3), cell, jit(3), N, o * .93, 1.05); } });
  return G.build(T);
}
// touffe d'herbes hautes (cartes croisées) et nappe de vigne vierge
export function tuftGeo(T, cell = 6, n = 3) { const G = new Geo(); for (let k = 0; k < n; k++) { const a = k / n * 3.1416, x = [Math.cos(a), 0, Math.sin(a)], [cu, cv] = CELL(cell), q = []; for (const [e, g] of [[-1, 0], [1, 0], [1, 1], [-1, 1]]) { const s = .55 + .5 * g; q.push(G.v([x[0] * e * .5, g, x[2] * e * .5], [x[0] * e * .2, 1, x[2] * e * .2], cu + .125 + e * .121, cv + .012 + g * .48, [s, s, s])); } G.i.push(q[0], q[1], q[2], q[0], q[2], q[3]); } return G.build(T); }
// nappe de vigne vierge suspendue : 1 × 1, accrochée en haut, face à la route, légèrement bombée
export function vineGeo(T) { const G = new Geo(), [cu, cv] = CELL(5), id = []; for (let j = 0; j < 3; j++) for (let i = 0; i < 3; i++) { const u = i / 2, w = j / 2; id.push(G.v([u - .5, w - 1, .16 * Math.sin(u * 3.1416) * Math.sin(w * 2.6 + .3)], norm([(u - .5) * 1.2, .5, 1]), cu + .004 + u * .242, cv + .008 + w * .484, [.62 + .4 * w, .62 + .4 * w, .62 + .4 * w])); } for (let j = 0; j < 2; j++) for (let i = 0; i < 2; i++) { const a = j * 3 + i; G.i.push(id[a], id[a + 1], id[a + 4], id[a], id[a + 4], id[a + 3]); } return G.build(T); }

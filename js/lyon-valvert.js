// ============================================================
// Périph' Rush — Lyon : sortie du tunnel de la Duchère → porte du Valvert (échangeur, boucle) → M6 (viaducs, tranchée à poutres) → tunnel de Fourvière
//  s 31000 → 34600. D'après photos de rue (Panoramax, Licence Ouverte), LiDAR et orthophoto 5 cm de la Métropole de Lyon, tracé BD TOPO (IGN).
// ============================================================
import { rgb, shade, P, band, boxAt } from './geo.js';
import { lyTab, LY_FIN } from './lyon-track.js';
import { LV_PONTS, LV_PILES } from './lyon-valvert-data.js';
import { disque, plaque71 as pl, carre, chevronBleu, mention } from './lyon-panneaux.js';
import { musoir } from './lyon-est.js';
import { voyant } from './lyon-nord.js';
import { tube, glis } from './lyon-caluire.js';
import { clamp, lerp } from './utils.js';

export const VAL0 = 31000, FOUR0 = 33238;
const PI = Math.PI, BET = rgb(0xb3ada1), GRIS = rgb(0xa9adad), TURQ = rgb(0x3f9f95), RO = rgb(0x6b4a3a), GALV = rgb(0xb4b9ba), PIEUX = [.36, .30, .235], PIERRE = rgb(0x8d8677);
const BR = (s) => lyTab('BR', s), BL = (s) => lyTab('BL', s), NO = (s) => lyTab('NO', s), NI = (s) => lyTab('NI', s), HS = (s) => lyTab('hS', s), HN = (s) => lyTab('hN', s);
const sur = (a, b) => (s) => s >= a && s <= b, ss = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const itp = (L, s) => { if (s < L[0][0] || s > L[L.length - 1][0]) return null; let i = 0; while (i < L.length - 2 && L[i + 1][0] < s) i++; const a = L[i], b = L[i + 1]; return lerp(a[1], b[1], (s - a[0]) / (b[0] - a[0] || 1)); };
const rg = (w, ctx, a, b, p = 2.5) => { const A = Math.max(a, ctx.s0), Z = Math.min(b, ctx.s1), o = []; if (Z - A < .2) return o; const n = Math.max(1, Math.ceil((Z - A) / p)); for (let i = 0; i <= n; i++) o.push(w.rangee(lerp(A, Z, i / n))); return o; };
const pas = (ctx, a, b, p, f) => { for (let s = Math.ceil((Math.max(a, ctx.s0) - a) / p) * p + a; s < Math.min(b, ctx.s1); s += p) f(s); };

// ---------- éléments relevés sur place ----------
// tube turquoise sur poteaux courbes, posé sur un muret de béton
function lisseT(w, ctx, a, b, x, y, { sg = 1, hm = .5, c = TURQ, ep = .38 } = {}) {
  const C = ctx.B.muret, M = ctx.B.metal, L = rg(w, ctx, a, b), bt = [.86, .83, .77]; if (L.length < 2) return;
  band(C, L, (r) => [x(r), y(r) - .1], (r) => [x(r) + sg * .06, y(r) + hm], shade(bt, .8), 5, 1.7); band(C, L, (r) => [x(r) + sg * .06, y(r) + hm], (r) => [x(r) + sg * ep, y(r) + hm], bt, 5, 1.7); band(C, L, (r) => [x(r) + sg * ep, y(r) + hm], (r) => [x(r) + sg * ep, y(r) - .5], shade(bt, .7), 5, 1.7);
  for (let i = 0; i + 1 < L.length; i++) { const p = L[i], q = L[i + 1]; w.barre(M, P(p, x(p) + sg * .13, y(p) + hm + .47), P(q, x(q) + sg * .13, y(q) + hm + .47), .19, c); boxAt(M, p, x(p) + sg * .24, y(p) + hm, .16, .3, .12, shade(c, .85)); w.barre(M, P(p, x(p) + sg * .25, y(p) + hm + .24), P(p, x(p) + sg * .13, y(p) + hm + .44), .1, shade(c, .9)); }
}
// barrière de pont grise à trois lisses
function lisseG(w, ctx, a, b, x, y, sg = 1, c = GRIS) {
  const M = ctx.B.metal, L = rg(w, ctx, a, b); if (L.length < 2) return; band(ctx.B.muret, L, (r) => [x(r), y(r)], (r) => [x(r), y(r) + .22], [.8, .77, .7], 5, 1.7); band(ctx.B.muret, L, (r) => [x(r), y(r) + .22], (r) => [x(r) + sg * .62, y(r) + .22], [.86, .83, .76], 5, 1.7); band(ctx.B.muret, L, (r) => [x(r) + sg * .62, y(r) + .22], (r) => [x(r) + sg * .62, y(r) - .85], [.74, .71, .65], 5, 1.7);
  for (let i = 0; i + 1 < L.length; i++) { const p = L[i], q = L[i + 1]; for (const h of [.52, .8, 1.1]) w.barre(M, P(p, x(p) + sg * .25, y(p) + h), P(q, x(q) + sg * .25, y(q) + h), .11, c); boxAt(M, p, x(p) + sg * .38, y(p) + .2, .12, .95, .1, shade(c, .8)); }
}
// balustrade rouillée des viaducs de la M6
function balustre(w, ctx, a, b, x, y, sg = 1) {
  const M = ctx.B.metal, L = rg(w, ctx, a, b); if (L.length < 2) return; band(ctx.B.concrete, L, (r) => [x(r) - sg * .55, y(r) + .16], (r) => [x(r) + sg * .3, y(r) + .16], shade(BET, .82), 3, 1); band(ctx.B.concrete, L, (r) => [x(r) - sg * .55, y(r) - .05], (r) => [x(r) - sg * .55, y(r) + .16], shade(BET, .7), 3, 1);
  for (let i = 0; i + 1 < L.length; i++) { const p = L[i], q = L[i + 1]; w.barre(M, P(p, x(p), y(p) + 1.06), P(q, x(q), y(q) + 1.06), .2, RO, .09); w.barre(M, P(p, x(p), y(p) + .24), P(q, x(q), y(q) + .24), .1, shade(RO, .85)); }
  pas(ctx, a, b, ctx.loin ? .7 : .35, (s) => { const r = w.rangee(s); boxAt(M, r, x(r), y(r) + .24, .05, .8, .16, RO); });
}
const tablier = (w, ctx, a, b, ep = 1.7) => {   // rives et sous-face d'un viaduc de la M6 (les deux chaussées)
  const C = ctx.B.concrete, L = rg(w, ctx, a, b, 5), g = (r) => NO(r.s) - 2.3, d = (r) => BR(r.s) + 1.25; if (L.length < 2) return; const c = shade(BET, .82);
  band(C, L, (r) => [d(r), r.h + .16], (r) => [d(r), r.h - .5], c, 3, 1); band(C, L, (r) => [d(r), r.h - .5], (r) => [d(r) - 1.1, r.h - .62], shade(c, .5), 3, 1); band(C, L, (r) => [d(r) - 1.1, r.h - .62], (r) => [d(r) - 1.1, r.h - ep], shade(c, .8), 3, 1); band(C, L, (r) => [d(r) - 1.1, r.h - ep], (r) => [g(r) + 1.1, r.hN - ep], shade(c, .9), 3, 1);
  band(C, L, (r) => [g(r), r.hN + .16], (r) => [g(r), r.hN - .5], c, 3, 1); band(C, L, (r) => [g(r), r.hN - .5], (r) => [g(r) + 1.1, r.hN - .62], shade(c, .5), 3, 1); band(C, L, (r) => [g(r) + 1.1, r.hN - .62], (r) => [g(r) + 1.1, r.hN - ep], shade(c, .8), 3, 1);
};
// ponts courbes de l'échangeur : points tous les 2 m, l'abscisse 0 à la culée
function pontCourbe(w, ctx, n, S, { g, d, ep, trot, rail, fil }) {
  if (!(S >= ctx.s0 && S < ctx.s1)) return; const o = LV_PONTS[n], N = o.P.length / 3, C = ctx.B.concrete, M = ctx.B.metal, p = (i, k) => o.P[3 * clamp(i, 0, N - 1) + k], i0 = Math.max(0, Math.floor((-2 - o.t0) / 2)), i1 = Math.min(N - 1, Math.ceil((o.L + 2 - o.t0) / 2));
  const R = []; for (let i = 0; i < N; i++) { const x = p(i + 1, 0) - p(i - 1, 0), z = p(i + 1, 2) - p(i - 1, 2), l = Math.hypot(x, z) || 1; R.push([-z / l, x / l]); } const pt = (i, l, y) => [p(i, 0) + R[i][0] * l, p(i, 1) + y, p(i, 2) + R[i][1] * l];
  const ru = (a, ya, b, yb, c, j0 = i0, j1 = i1) => { let q = null; for (let i = j0; i <= j1; i++) { const A = C.v(...pt(i, a, ya), 0, 0, c), B = C.v(...pt(i, b, yb), 0, 0, c); if (q) C.quad(q[0], q[1], B, A); q = [A, B]; } };
  const b0 = shade(BET, .86); ru(g + trot, 0, d - trot, 0, [.105, .104, .102]); for (const [e, s] of [[g, -1], [d, 1]]) { ru(e - s * trot, 0, e - s * trot, .16, shade(b0, .8)); ru(e - s * trot, .16, e, .16, b0); ru(e, .16, e, -.45, shade(b0, 1.05)); }
  if (n === 'B') { ru(d, -.45, 2.6, -ep, shade(b0, .95)); ru(g, -.45, -2.6, -ep, shade(b0, .95)); ru(-2.6, -ep, 2.6, -ep, shade(b0, .85)); } else { for (const [e, s] of [[g, -1], [d, 1]]) for (let k = 0; k < 6; k++) { ru(e - s * .02 * (k % 2), -.45 - k * .24, e - s * .02 * (k % 2), -.45 - (k + 1) * .24 + .05, shade([.36, .30, .245], k % 2 ? .9 : 1.05)); ru(e - s * .08, -.45 - (k + 1) * .24 + .05, e - s * .08, -.45 - (k + 1) * .24, [.09, .075, .06]); } ru(g, -ep, d, -ep, shade(b0, .95)); }
  for (const l of fil) { const ax = l === 0 || Math.abs(l) < 1; for (let i = i0; i < i1; i++) if (!ax || i % 4 < 2) ru(l - .07, .014, l + .07, .014, [.6, .59, .56], i, i + 1); }
  for (const e of [g + .35, d - .35]) for (let i = i0; i < i1; i++) { const A = pt(i, e, .16), B = pt(i + 1, e, .16), up = (q, h) => [q[0], q[1] + h, q[2]]; if (rail === 'T') { w.barre(M, up(A, .82), up(B, .82), .19, TURQ); w.barre(M, A, up(A, .8), .11, shade(TURQ, .88)); } else { for (const h of [.35, .64, .95]) w.barre(M, up(A, h), up(B, h), .11, GRIS); w.barre(M, A, up(A, 1), .13, shade(GRIS, .8)); } }
  if (n === 'B') for (const t of Object.keys(PIB).map(Number)) { const i = Math.round((t - o.t0) / 2); const y0 = PIB[t], top = p(i, 1) - ep, V = (l, y, dl) => { const q = pt(i, l, 0), T = [R[i][1], -R[i][0]]; return [q[0] + T[0] * dl, y, q[2] + T[1] * dl]; };   // pile évasée en V
    const pr = [[y0 - .5, .95], [y0 + (top - y0) * .55, 1.0], [top, 2.3]]; for (let k = 0; k < 2; k++) for (const dl of [-.55, .55]) { const a = pr[k], b = pr[k + 1]; C.quad(C.v(...V(-a[1], a[0], dl), 0, 0, b0), C.v(...V(a[1], a[0], dl), 0, 0, b0), C.v(...V(b[1], b[0], dl), 0, 0, b0), C.v(...V(-b[1], b[0], dl), 0, 0, b0)); } for (let k = 0; k < 2; k++) for (const s of [-1, 1]) { const a = pr[k], b = pr[k + 1], c = shade(b0, .8); C.quad(C.v(...V(s * a[1], a[0], -.55), 0, 0, c), C.v(...V(s * a[1], a[0], .55), 0, 0, c), C.v(...V(s * b[1], b[0], .55), 0, 0, c), C.v(...V(s * b[1], b[0], -.55), 0, 0, c)); } }
}
const PIB = LV_PILES.B;

// mur droit : face, couronnement ; h : cote du sommet
const murDroit = (w, ctx, a, b, x, h, { sg = 1, c = PIERRE, B = 'mur', su = 5, sv = 3, p = 2.5, bas = -.3 } = {}) => { const L = rg(w, ctx, a, b, p); if (L.length < 2) return; band(ctx.B[B], L, (r) => [x(r), r.h + bas], (r) => [x(r) + sg * .12, h(r)], c, su, sv); band(ctx.B.concrete, L, (r) => [x(r) - sg * .06, h(r)], (r) => [x(r) + sg * .5, h(r)], shade(BET, 1.0), 3, 1); band(ctx.B.concrete, L, (r) => [x(r) - sg * .06, h(r) - .22], (r) => [x(r) - sg * .06, h(r)], shade(BET, .85), 3, 1); };

const MURD = [[31122, 11.35], [31138, 11.2], [31148, 10.7], [31160, 10.15], [31172, 10.05], [31184, 9.75], [31226, 9.65]], MURDH = [[31122, 28.0], [31148, 27.7], [31160, 27.45], [31172, 27.3], [31196, 27.0], [31208, 26.75], [31220, 26.4], [31226, 26.2]];
const MURG = [[31529, -5.6], [31540, -4.3], [31560, -2.3], [31580, -1.55], [31600, -1.35], [31613, -1.25]], MURGH = [[31529, 2.0], [31540, 2.9], [31560, 3.5], [31580, 2.5], [31600, 1.7], [31613, 1.0]];

export function bordsVal(w, ctx) {
  const { B, s0, s1, rows } = ctx, C = B.concrete, M = B.metal, hh = (r) => r.h, hN = (r) => r.hN, inn = (s) => s >= s0 && s < s1, bl = (r) => BL(r.s), br = (r) => BR(r.s);
  // ---------- fin du tunnel de la Duchère ----------
  if (s0 < 31121) { tube(w, ctx, 31000, 31121, 0); tube(w, ctx, 31040, 31121, 1); if (inn(31041)) boxAt(B.lumi, w.rangee(31041), -4.2, w.rangee(31041).hN, 9, 8, .1, [.012, .008, .004]); }
  if (inn(31120.6)) { const r = w.rangee(31120.6), y = Math.min(r.h, r.hN) - .6, c = [.34, .29, .235], top = r.h + 7.2, mur = (a, b, y0, y1) => { for (let v = y0, k = 0; v < y1; v += .3, k++) boxAt(C, r, (a + b) / 2, v, b - a, Math.min(.27, y1 - v), .8, shade(c, k % 2 ? .93 : 1.05)); boxAt(C, r, (a + b) / 2, y0, b - a, y1 - y0, .74, [.10, .085, .07]); };
    mur(-14, -7.4, y, top); mur(-1.0, .28, y, top); mur(11.38, 14, y, top); mur(-7.4, -1.0, r.hN + 5.7, top); mur(.28, 11.38, r.h + 5.7, top); boxAt(C, r, 0, top, 28.4, .35, 1.2, shade(BET, 1.0)); for (let l = -14; l <= 14; l += 2) boxAt(M, r, l, top + .35, .12, .7, .12, shade(TURQ, .88)); boxAt(M, r, 0, top + 1.0, 28.4, .19, .19, TURQ); }
  // ---------- tranchée de sortie, porte du Valvert ----------
  { const x = (r) => itp(MURD, r.s) ?? 9.65, h = (r) => itp(MURDH, r.s) ?? 26.2; murDroit(w, ctx, 31121, 31226, x, h, { c: [1.5, 1.4, 1.22], sv: 2.4 }); const L = rg(w, ctx, 31121, 31226); for (let i = 0; i + 1 < L.length; i++) { const p = L[i], q = L[i + 1]; for (const e of [.55, 1.0]) w.barre(M, P(p, x(p) + .25, h(p) + e), P(q, x(q) + .25, h(q) + e), e > .9 ? .12 : .07, [.62, .63, .58]); boxAt(M, p, x(p) + .25, h(p), .1, 1, .1, [.55, .56, .52]); }
    band(C, L, (r) => [br(r) - .1, r.h - .02], (r) => [br(r) - .06, r.h + .24], shade(BET, .8), 3, 1); band(C, L, (r) => [br(r) - .06, r.h + .24], (r) => [x(r) + .1, r.h + .3], shade(BET, .72), 3, 1); }
  w.dba(ctx, rows, (r) => (r.s >= 31120 && r.s <= 31205 ? BL(r.s) + .07 : null), hh, -1, .8);
  if (inn(31207)) musoir(w, B, 31207, -.35); w.dba(ctx, rows, (r) => (r.s >= 31210 && r.s <= 31250 ? .6 : null), hh, -1, .8);
  lisseT(w, ctx, 31250, 31337, (r) => BL(r.s) - .02, hh, { sg: -1 });
  { const L = rg(w, ctx, 31252, 31372); band(B.mur, L, (r) => [BL(r.s) - .42, r.h - .1], (r) => [BL(r.s) - .5, Math.min(r.h - .3, lerp(20.4, 21, 0))], [.85, .80, .71], 5, 3); }   // soutènement au-dessus de la branche de Tassin
  lisseG(w, ctx, 31337, 31372, (r) => BL(r.s) - .02, hh, -1);
  glis(w, ctx, sur(31228, 31318), (r) => lerp(br(r) + .55, br(r) + 1.0, ss(31300, 31318, r.s)), hh, -1, RO);
  if (inn(31334)) musoir(w, B, 31334, 7.3); glis(w, ctx, sur(31337, 31368), (r) => br(r) + .1, hh, -1, GALV);
  w.dba(ctx, rows, (r) => (r.s >= 31372 && r.s <= 31440 ? BL(r.s) + .02 : null), hh, -1, .62);
  lisseT(w, ctx, 31384, 31504, (r) => br(r) + .02, hh, {}); lisseT(w, ctx, 31526, 31536, (r) => br(r) + .02, hh, {}); lisseT(w, ctx, 31440, 31500, (r) => bl(r) - .02, hh, { sg: -1, hm: .3 });
  // rampe : grand mur de béton à gauche, talus arboré à droite
  { const x = (r) => itp(MURG, r.s) ?? -1.25, h = (r) => r.h + (itp(MURGH, r.s) ?? 1); murDroit(w, ctx, 31529, 31613, x, h, { sg: -1, c: [1.45, 1.4, 1.3], su: 5, sv: 3.4 }); const L = rg(w, ctx, 31529, 31613); for (let i = 0; i + 1 < L.length; i++) { const p = L[i], q = L[i + 1]; w.barre(M, P(p, x(p) - .2, h(p) + .62), P(q, x(q) - .2, h(q) + .62), .19, TURQ); boxAt(M, p, x(p) - .26, h(p), .13, .6, .12, shade(TURQ, .86)); } }
  w.dba(ctx, rows, (r) => (r.s >= 31505 && r.s <= 31702 ? BL(r.s) + .02 : null), hh, -1, .46);
  glis(w, ctx, sur(31538, 31765), (r) => br(r) + .05, hh, -1, RO);
  // la M6 arrive à gauche : glissière de son terre-plein
  glis(w, ctx, sur(31712, 31758), (r) => bl(r) - .1, hh, 1, RO); glis(w, ctx, sur(31736, 31757), (r) => r.NI + .5, hN, -1, RO);
  pontCourbe(w, ctx, 'A', 31139, { g: -5.8, d: 6.2, ep: 1.9, trot: 1.3, rail: 'T', fil: [0] }); pontCourbe(w, ctx, 'B', 31352, { g: -6.2, d: 6.2, ep: 1.35, trot: 1.1, rail: 'G', fil: [-3.3, 0, 3.8] });
  // les deux ponts de l'anneau au-dessus de la trémie
  if (inn(31365)) for (const [l0, l1, y, sa, sb] of [[-.6, -28.6, 26.72, (l) => 31362 + Math.max(0, l + 14) * .25, (l) => 31373.6 - Math.max(0, -20 - l) * .4], [-42, -53.6, 26.9, () => 31363.6, () => 31371.8]]) {
    const n = Math.round((l0 - l1) / 2.8), q = (s, l, h) => P(w.rangee(s), l, y + h), F = (a, b, c, d, k) => C.quad(C.v(...a, 0, 0, k), C.v(...b, 0, 0, k), C.v(...c, 0, 0, k), C.v(...d, 0, 0, k)), b0 = shade(BET, .86);
    for (let i = 0; i < n; i++) { const a = lerp(l0, l1, i / n), b = lerp(l0, l1, (i + 1) / n); F(q(sa(a), a, 0), q(sb(a), a, 0), q(sb(b), b, 0), q(sa(b), b, 0), [.105, .104, .102]); F(q(sa(a), a, -.95), q(sb(a), a, -.95), q(sb(b), b, -.95), q(sa(b), b, -.95), shade(b0, .85));
      for (const [f, e] of [[sa, -1], [sb, 1]]) { const o = (l, d, h) => q(f(l) + e * d, l, h); F(o(a, .5, .2), o(b, .5, .2), o(b, .5, -.95), o(a, .5, -.95), b0); F(o(a, .5, .2), o(b, .5, .2), o(b, -.7, .2), o(a, -.7, .2), shade(b0, 1.05)); F(o(a, -.7, .2), o(b, -.7, .2), o(b, -.7, 0), o(a, -.7, 0), shade(b0, .8)); for (const h of [.55, .84, 1.14]) w.barre(M, o(a, .2, h), o(b, .2, h), .11, GRIS); w.barre(M, o(a, .2, .2), o(a, .2, 1.18), .12, shade(GRIS, .8)); } }
  }
  // ---------- M6 ----------
  const med = (s) => s >= 31757 && s <= 33206 && !(s > 32190 && s < 32866);
  glis(w, ctx, med, () => .42, hh, 1, RO); glis(w, ctx, med, (r) => r.NI + .5, hN, -1, RO);
  { const g = sur(32192, 32864), f = (r) => (g(r.s) ? .62 : null); w.dba(ctx, rows, f, hh, -1, .84); w.dba(ctx, rows, (r) => (g(r.s) ? Math.min(-.36, r.NI + .3) : null), hN, 1, .84); band(B.muret, rows, (r) => (g(r.s) ? [-.05, r.hN + .82] : null), (r) => (g(r.s) ? [.2, r.h + .82] : null), [.8, .77, .7], 5, 1.7); }
  band(C, rows, (r) => (med(r.s) && r.NI > -1.7 ? [r.NI + .45, r.hN + .02] : null), (r) => (med(r.s) && r.NI > -1.7 ? [.45, r.h + .02] : null), shade(BET, .5), 3, 1);
  glis(w, ctx, sur(31766, 33208), (r) => br(r) - .02, hh, -1, sur(31766, 31925)(s0 + 50) || sur(32190, 32780)(s0 + 50) ? GALV : RO); glis(w, ctx, sur(31766, 33208), (r) => r.NO - 1.25, hN, 1, RO);
  tablier(w, ctx, 31752, 31916); tablier(w, ctx, 32193, 32775, 2.2);
  for (const [a, b] of [[31752, 31916], [32193, 32775]]) { balustre(w, ctx, a, b, (r) => br(r) + .95, hh, 1); balustre({ __proto__: w }, { ...ctx, loin: true }, a, b, (r) => r.NO - 2.0, hN, -1); }
  for (const [s, ls] of Object.entries(LV_PILES.V)) if (inn(+s)) { const r = w.rangee(+s); for (const [l, y0] of ls) { const top = r.h - 2.1; boxAt(C, r, l, y0 - .5, 3.6, top - y0 + .5, 1.2, shade(BET, .8)); } boxAt(C, r, (NO(+s) + BR(+s)) / 2 - .4, r.h - 2.35, BR(+s) - NO(+s) + .6, .7, 1.5, shade(BET, .72)); }
  const GR = [];
  // grillage de 4 m au-dessus de la voie ferrée et du vallon
  for (const [x, y, sg] of [[(r) => br(r) + 1.12, hh, 1], [(r) => r.NO - 2.15, hN, -1]]) { const L = rg(w, ctx, 32215, 32760, 5), c = [.40, .42, .42]; void sg; for (let i = 0; i + 1 < L.length; i++) { const p = L[i], q = L[i + 1]; boxAt(M, p, x(p), y(p) + .1, .09, 4.3, .09, c); for (const h of [1.2, 4.35]) w.barre(M, P(p, x(p), y(p) + h), P(q, x(q), y(q) + h), .05, c); GR.push([P(p, x(p), y(p) + 1.15), P(q, x(q), y(q) + 1.15)]); } }
  if (GR.length) grillage(w, ctx, GR, 3.2);
  // ---------- passage sous la rue de Montribloud et tranchée à poutres ----------
  const HT = (s) => HS(s) + 7.0, xd = (s) => (s < 31990 ? lerp(9.75, 9.15, ss(31958, 31990, s)) : 9.15), xg = (s) => (s < 31990 ? lerp(NO(s) - 1.8, -8.75, ss(31960, 31990, s)) : -8.75);
  murDroit(w, ctx, 31950, 31976, (r) => xd(r.s), (r) => Math.min(HT(r.s) + 1, Math.max(r.h + .6, lerp(r.h + .6, r.h + 7.8, ss(31950, 31973, r.s)))), { c: [1.4, 1.35, 1.25], sv: 4 }); murDroit(w, ctx, 31958, 31976, (r) => xg(r.s), (r) => lerp(r.h + .8, r.h + 7.6, ss(31958, 31974, r.s)), { sg: -1, c: [1.4, 1.35, 1.25], sv: 4 });
  murDroit(w, ctx, 32112, 32154, (r) => xd(r.s) + .15, (r) => r.h + lerp(7.6, .9, ss(32114, 32154, r.s)), { c: [1.3, 1.22, 1.08], sv: 3 }); murDroit(w, ctx, 32112, 32131, (r) => xg(r.s) - .15, (r) => r.h + lerp(7.2, .9, ss(32113, 32131, r.s)), { sg: -1, c: [1.3, 1.22, 1.08], sv: 3 });
  if (s1 > 31975 && s0 < 32113) {
    const L = rg(w, ctx, 31975, 32112.5); for (const [x, sg] of [[xd, 1], [xg, -1]]) { band(B.mur, L, (r) => [x(r.s) + sg * .3, r.h - .3], (r) => [x(r.s) + sg * .3, r.h + 6.3], [.42, .37, .31], 5, 3); band(C, L, (r) => [x(r.s) - sg * .18, r.h + 5.55], (r) => [x(r.s) - sg * .18, r.h + 6.45], shade(BET, .55), 3, 1); band(C, L, (r) => [x(r.s) - sg * .18, r.h + 5.55], (r) => [x(r.s) + sg * .5, r.h + 5.55], shade(BET, .3), 3, 1); band(C, L, (r) => [x(r.s) - sg * .18, r.h + 6.45], (r) => [x(r.s) + sg * .9, r.h + 6.45], shade(BET, .7), 3, 1); band(B.mur, L, (r) => [x(r.s) + sg * .9, r.h + 6.45], (r) => [x(r.s) + sg * 1.0, r.h + 8.1], [.9, .86, .78], 5, 3); }
    pas(ctx, 31975.4, 32112.4, .95, (s) => { const r = w.rangee(s), e = Math.sin(s * 12.99) * .5 + .5; for (const [x, sg] of [[xd, 1], [xg, -1]]) boxAt(C, r, x(s) + sg * .16, r.h - .2, .42, 5.8, .5, shade(PIEUX, .72 + e * .36)); });
    pas(ctx, 31995, 32113, 4.55, (s) => { const r = w.rangee(s), a = xg(s) - .5, b = xd(s) + .5; boxAt(C, r, (a + b) / 2, r.h + 5.95, b - a, .95, .5, shade(BET, .66)); for (const [l, e] of [[a + .35, 1], [b - .35, 1]]) boxAt(C, r, l, r.h + 5.8, .9 * e, 1.25, .9, shade(BET, .72)); });
    // pont de la rue
    const Q = rg(w, ctx, 31975, 31992.4); if (Q.length > 1) { const yb = (r) => r.h + 5.6; band(C, Q, (r) => [xg(r.s) - 1, yb(r)], (r) => [xd(r.s) + 1, yb(r)], shade(BET, .33), 3, 1); band(C, Q, (r) => [-13, yb(r) + 1.5], (r) => [15, yb(r) + 1.5], [.12, .12, .12], 3, 1); }
    for (const s of [31975, 31992.3]) if (inn(s)) { const r = w.rangee(s); boxAt(C, r, .3, r.h + 5.5, 21, 1.35, .7, shade(BET, .62)); boxAt(C, r, .6, r.h + 6.85, 27, .4, .8, shade(BET, .8)); for (let l = -12.5; l <= 13.6; l += .16) boxAt(M, r, l, r.h + 7.3, .03, .9, .03, shade(TURQ, .7)); for (const h of [7.3, 8.2]) boxAt(M, r, .6, r.h + h, 26.4, .07, .07, shade(TURQ, .75)); }
  }
  if (s1 > 33040) fourviere(w, ctx);
}

// mailles losange : une seule texture transparente, qui s'efface dans le lointain
function grillage(w, ctx, L, h) {
  const T = w.T; if (!w.mats.grille) { const n = 128, cv = document.createElement('canvas'); cv.width = cv.height = n; const g = cv.getContext('2d'); g.clearRect(0, 0, n, n); g.strokeStyle = 'rgba(150,154,152,1)'; g.lineWidth = 3.2; for (let i = -4; i <= 8; i++) for (const d of [-1, 1]) { g.beginPath(); g.moveTo(i * 32, 0); g.lineTo(i * 32 + d * n, n); g.stroke(); } const t = new T.CanvasTexture(cv); t.wrapS = t.wrapT = T.RepeatWrapping; t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; w.mats.grille = new T.MeshLambertMaterial({ map: t, transparent: true, depthWrite: false, side: T.DoubleSide, opacity: .85 }); }
  const p = [], u = [], n = [], ix = []; for (const [a, b] of L) { const k = p.length / 3, d = Math.hypot(b[0] - a[0], b[2] - a[2]) / .3; p.push(...a, ...b, b[0], b[1] + h, b[2], a[0], a[1] + h, a[2]); u.push(0, 0, d, 0, d, h / .3, 0, h / .3); for (let i = 0; i < 4; i++) n.push(0, 1, 0); ix.push(k, k + 1, k + 2, k, k + 2, k + 3); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(u, 2)); g.setAttribute('normal', new T.Float32BufferAttribute(n, 3)); g.setIndex(ix); ctx.c.geoms.push(g); const m = new T.Mesh(g, w.mats.grille); m.matrixAutoUpdate = false; ctx.g.add(m);
}

// ---------- tunnel de Fourvière ----------
const dec = (r, d) => ({ ...r, x: r.x + r.tx * d, z: r.z + r.tz * d });
function fourviere(w, ctx) {
  const { B, s0, s1 } = ctx, C = B.concrete, M = B.metal, inn = (s) => s >= s0 && s < s1, bt = shade(BET, 1.35);
  if (inn(33238)) {
    const r = w.rangee(33236), y = r.h, F = y + 7.7, noir = [.016, .014, .012], tole = [.84, .82, .78], bx = (l0, l1, y0, y1, d, ep, c, V = C) => boxAt(V, dec(r, d), (l0 + l1) / 2, y0, l1 - l0, y1 - y0, ep, c);
    // galerie à ciel ouvert : mur de droite, massif central entre les deux tubes, poutres
    bx(16.4, 17.2, y - .4, y + 10.4, -14, 32, shade(bt, .92)); for (let d = -29; d < 2; d += 4) bx(16.36, 16.42, y, y + 10.4, d, .05, shade(bt, .55)); bx(16.2, 17.4, y + 10.4, y + 10.7, -14, 32, shade(bt, 1.1));
    bx(9.3, 16.4, y - .3, y + .22, -14, 32, shade(bt, .78)); bx(-7.9, -.35, y - .4, y + .85, -10, 24, shade(bt, .82)); bx(-6.4, -5.9, y + .8, y + 3.5, -10, 23, [.06, .055, .05]);
    bx(-7.7, -.55, y + 3.3, y + 7.4, -9.5, 22, shade(bt, 1.0)); for (let h = 3.85; h < 7.2; h += .56) bx(-7.75, -.5, y + h, y + h + .04, -9.5, 22.05, shade(bt, .5)); for (const d of [-20.6, -13, -5.5]) bx(-7.76, -.49, y + 3.3, y + 7.4, d, .06, shade(bt, .45)); for (const d of [-19.8, -11.5, -3]) bx(-1.5, -.7, y + .8, y + 3.4, d, .7, shade(bt, .8));
    for (const d of [-19.5, -12.8, -7.2]) bx(-.6, 16.4, y + 8.6, y + 9.5, d, .65, shade(bt, .98));
    // têtes des deux tubes
    bx(-.9, .26, y - .4, y + 11.5, 1, 2, bt); bx(9.75, 16.4, y - .2, y + 11.5, 1, 2, bt); bx(.2, 9.8, y + 5.55, y + 11.5, 1, 2, bt); for (const h of [6.4, 7.9, 9.4, 10.9]) bx(-.9, 16.4, y + h, y + h + .05, .98, 2, shade(bt, .55));
    { const o = r.hN, a = -8.6, b = -18.2; bx(b - 8, b, o - .4, y + 8, 1, 2, bt); bx(a, -.9, o - .4, y + 8, 1, 2, bt); bx(b, a, o + 5.6, y + 8, 1, 2, bt); bx(b, a, o - .2, o + 5.6, 40, .3, noir); }
    bx(12, 12.9, y + .2, y + 2.4, -.05, .1, [.10, .16, .17]); bx(-.8, -.1, y + 1, y + 3, -.05, .1, [.10, .16, .17]);
    // tours de ventilation jumelles : bardage nervuré gris clair, pied évasé, ouïes
    const tour = (l0, l1, d0, d1, top) => {
      const n = Math.round((l1 - l0) / .62), y0 = y + 14.6, ribs = (a, b, f, c) => { for (let i = 0; i < n; i++) f(lerp(a, b, (i + .5) / n), (b - a) / n, i % 2 ? c : shade(c, .84), i % 2 ? .14 : 0); };
      ribs(l0, l1, (l, e, c, k) => bx(l - e / 2, l + e / 2, y0, top, d0 + .15 - k, .3, c, M), tole); ribs(l0, l1, (l, e, c, k) => bx(l - e / 2, l + e / 2, y0, top, d1 - .15 + k, .3, c, M), tole); bx(l0, l1, y + 12, top - .05, (d0 + d1) / 2, d1 - d0 - .5, shade(tole, .8), M);
      const m = Math.round((d1 - d0) / .62); for (const [l, s] of [[l0, -1], [l1, 1]]) for (let i = 0; i < m; i++) { const d = lerp(d0, d1, (i + .5) / m), k = i % 2 ? .12 : 0; boxAt(M, dec(r, d), l + s * k, y0, .3, top - y0, (d1 - d0) / m, i % 2 ? tole : shade(tole, .84)); }
      const pr = [[top, 0], [y + 14.6, 0], [y + 13.5, .25], [y + 12.4, .9], [y + 11.2, 2.1], [y + 10, 3.7], [F, 7.2]];   // évasement du pied vers la route
      for (let k = 1; k < pr.length - 1; k++) for (let i = 0; i < n; i++) { const [ya, da] = pr[k], [yb, db] = pr[k + 1], ex = [0, 0, .05, .15, .35, .55, .8], q = (u, kk) => lerp(l0 - ex[kk], l1 + ex[kk], u), c = shade(tole, i % 2 ? .98 : .84), z = i % 2 ? .05 : 0, V = (u, kk, yy, dd) => M.v(...P(dec(r, d0 - dd - z), q(u, kk), yy), 0, 0, c); M.quad(V(i / n, k, ya, da), V((i + 1) / n, k, ya, da), V((i + 1) / n, k + 1, yb, db), V(i / n, k + 1, yb, db)); }
      for (let i = 0; i < 12; i++) { const l = lerp(l0 + .5, l1 - .5, (i + .5) / 12); bx(l - .38, l + .38, y + 12.75, y + 13.45, d0 - .72, .5, noir); }
      for (const [l, s] of [[l0, -1], [l1, 1]]) for (let k = 1; k < pr.length - 1; k++) { const [ya, da] = pr[k], [yb, db] = pr[k + 1], ex = [0, 0, .05, .15, .35, .55, .8], c = shade(tole, .66), V = (kk, yy, dd) => M.v(...P(dec(r, d0 - dd), l + s * ex[kk], yy), 0, 0, c), W = (kk, yy) => M.v(...P(dec(r, d0 + 1), l + s * ex[kk], yy), 0, 0, c); M.quad(V(k, ya, da), V(k + 1, yb, db), W(k + 1, yb), W(k, ya)); }
      bx(l0 - .8, l1 + .8, F - .9, F, d0 - 7, .5, shade(bt, 1.08)); bx(l0 - .1, l1 + .1, top, top + .25, (d0 + d1) / 2, d1 - d0 + .3, shade(tole, .9), M);
    };
    tour(4.3, 16.9, .6, 12.6, 94.6); tour(-18.6, -5.6, 3.4, 14.6, 94.6);
    // noyau vitré en retrait entre les deux tours
    { const l0 = -5.4, l1 = 4.2, n = 13, ve = [.62, .74, .75]; bx(l0, l1, y + 9, 83, 26, 34, shade(ve, .8), M); for (let i = 0; i < n; i++) { const l = lerp(l0, l1, (i + .5) / n); bx(l - .09, l + .09, y + 9, 83.2, 8.85, .4, [.95, .97, .95], M); for (let k = 0; k < 12; k++) { const h = Math.abs(Math.sin(i * 91.7 + k * 37.3)); bx(l + .1, l + .62, y + 10 + k * 2.2, y + 10 + k * 2.2 + .8 + h * 1.2, 8.98, .1, h > .62 ? [.50, .34, .24] : shade(ve, .75 + h * .8), M); } } }
  }
  w.dba(ctx, ctx.rows, (r) => (r.s >= 33205 && r.s <= 33240 ? BR(r.s) + .02 : null), (r) => r.h, 1, .84); w.dba(ctx, ctx.rows, (r) => (r.s >= 33205 && r.s <= 33240 ? .42 : null), (r) => r.h, -1, .84); w.dba(ctx, ctx.rows, (r) => (r.s >= 33205 && r.s <= 33240 ? r.NI + .45 : null), (r) => r.hN, 1, .84);
  if (s1 > FOUR0) { tubeF(w, ctx, FOUR0, LY_FIN - 1); tube(w, ctx, 33236, 33300, 1); if (inn(33299)) boxAt(B.lumi, w.rangee(33299), -6, w.rangee(33299).hN, 14, 8, .1, [.012, .009, .005]); }
  if (s1 >= LY_FIN) { const r = w.rangee(LY_FIN - 1.2); boxAt(B.lumi, r, 5, r.h, 16, 8, .1, [.02, .016, .01]); }
}
// deux files, piédroits cintrés carrelés crème, voûte sombre, rampe de tubes à gauche et lampes à la clé
const lumF = (s) => { const d = Math.abs(((s % 14) + 14) % 14 - 7) / 7; return .74 + .26 * (1 - d) ** 1.3; };
function tubeF(w, ctx, A, Z) {
  const V = ctx.B.lumi, s0 = Math.max(ctx.s0, A), s1 = Math.min(ctx.s1, Z); if (s1 - s0 < .5) return; const n = Math.ceil((s1 - s0) / 2.5), CR = [.74, .66, .46], a = .3, nuit = (s) => lerp(1.25, 1, ss(A, A + 60, s));
  const G = [[0, .02, 0], [0, .4, 0], [-.3, .42, 1], [-.36, 1.2, 1], [-.34, 2.1, 1], [-.12, 3.0, 1], [.32, 3.8, 1], [.62, 4.2, 1], [.66, 4.22, 2], [1.35, 4.8, 2], [2.5, 5.3, 2]], pr = (s) => { const b = BR(s) + .02, m = (a + b) / 2; return [...G.map(([l, h, k]) => [a + l, h, k]), [m, 5.62, 2], ...G.slice().reverse().map(([l, h, k]) => [b - l + (h > .41 && h < 4.21 ? .32 : h > 4.21 && h < 5 ? .25 : 0), h, k])]; };
  const KO = (k, h, e) => (k === 1 ? CR.map((c) => c * e * (h < .5 ? .5 : h < 1.3 ? .82 : h < 3.5 ? 1 : .86)) : k === 2 ? [.05 * e, .044 * e, .034 * e] : [.17 * e, .15 * e, .11 * e]);
  let av = null; for (let i = 0; i <= n; i++) { const s = Math.min(s1, s0 + i * 2.5), r = w.rangee(s), e = lumF(s) * nuit(s) * .8, row = pr(s).map(([l, h, k]) => V.v(...P(r, l, r.h + h), 0, 0, KO(k, h, e))); if (av) for (let j = 0; j < row.length - 1; j++) V.quad(av[j], row[j], row[j + 1], av[j + 1]); av = row; }
  // joints du carrelage : panneaux d'environ 1,2 × 0,85 m
  const jo = [.30, .26, .17], q4 = (p, q, u, v, c) => V.quad(V.v(...p, 0, 0, c), V.v(...q, 0, 0, c), V.v(...u, 0, 0, c), V.v(...v, 0, 0, c)), nb = G.length * 2 + 1, prof = (s, d) => { const L = pr(s), K = d ? L.slice(nb - 8, nb - 2).reverse() : L.slice(2, 8); return K.map(([l, h]) => [l + (d ? -.012 : .012), h]); };
  for (let s = Math.ceil(s0 / 1.25) * 1.25; s < s1 - .05; s += 1.25) for (const d of [0, 1]) { const L = prof(s, d), r = w.rangee(s), t = w.rangee(s + .035); for (let k = 0; k < L.length - 1; k++) q4(P(r, L[k][0], r.h + L[k][1]), P(t, L[k][0], t.h + L[k][1]), P(t, L[k + 1][0], t.h + L[k + 1][1]), P(r, L[k + 1][0], r.h + L[k + 1][1]), jo); }
  for (let i = 0; i < n; i++) { const p = s0 + i * 2.5, q = Math.min(s1, p + 2.5), r = w.rangee(p), t = w.rangee(q); for (const d of [0, 1]) { const L = prof(p, d), K = prof(q, d); for (let k = 1; k < 5; k++) q4(P(r, L[k][0], r.h + L[k][1]), P(t, K[k][0], t.h + K[k][1]), P(t, K[k][0], t.h + K[k][1] + .035), P(r, L[k][0], r.h + L[k][1] + .035), jo); } }
  // éclairage
  for (let s = Math.ceil(s0 / 3) * 3; s < s1; s += 3) { const r = w.rangee(s); boxAt(V, r, a + .74, r.h + 4.22, .14, .1, 2.5, [2.3, 2.2, 1.85]); boxAt(V, r, a + .8, r.h + 4.32, .24, .05, 2.7, [.06, .055, .045]); }
  for (let s = Math.ceil((s0 - 7) / 14) * 14 + 7; s < s1; s += 14) { const r = w.rangee(s), m = (a + BR(s)) / 2; boxAt(V, r, m, r.h + 5.38, .55, .14, .55, [2.6, 2.25, 1.5]); boxAt(V, r, m, r.h + 5.5, .7, .1, .7, [.06, .055, .045]); }
  for (let i = 0; i < n; i++) { const p = s0 + i * 2.5, q = Math.min(s1, p + 2.5), r = w.rangee(p), t = w.rangee(q); w.barre(V, P(r, BR(p) - 2.1, r.h + 5.26), P(t, BR(q) - 2.1, t.h + 5.26), .05, [.14, .12, .09]); }
  // jalonnement de secours, niches
  for (let s = Math.ceil(s0 / 25) * 25 + 8; s < s1; s += 25) for (const d of [0, 1]) { const r = w.rangee(s), l = d ? BR(s) + .02 + .64 : a - .32; boxAt(V, r, l, r.h + 1.45, .03, .2, .75, [.10, .55, .16]); boxAt(V, r, l + (d ? -.02 : .02), r.h + 1.5, .02, .1, .3, [.75, .72, .45]); boxAt(V, r, l + (d ? -.3 : .3), r.h + .42, .06, .1, .16, [2.0, .8, .08]); }
  for (let s = Math.ceil(s0 / 150) * 150 + 60; s < s1; s += 150) if (s > A + 40) { const r = w.rangee(s), l = BR(s) + .62; boxAt(V, r, l, r.h + .45, .12, 2.05, 1.0, [.52, .10, .05]); boxAt(V, r, l - .03, r.h + .6, .1, 1.6, .75, [.24, .22, .17]); boxAt(V, r, l - .1, r.h + 2.6, .1, .5, .9, [.08, .85, .3]); }
}

// ---------- éclairage ----------
export function lampesVal(w, ctx, pts) {
  const { B } = ctx, M = B.metal, inn = (s) => s >= ctx.s0 && s < ctx.s1, c = rgb(0x9da4a5), mat = (s, l, y, h, d, a = 1.7) => { const r = w.rangee(s); for (let k = 0; k < 3; k++) boxAt(M, r, l, y + h * k / 3, .22 - k * .04, h / 3 + .02, .22 - k * .04, c); if (!d) return; w.barre(M, P(r, l, y + h - .1), P(r, l + d * a, y + h + .2), .08, c); boxAt(M, r, l + d * (a + .4), y + h + .14, .8, .13, .3, rgb(0x6d7274)); pts.push(...P(r, l + d * (a + .4), y + h + .06)); };
  for (let s = 31770; s < 33200; s += 40) if (inn(s) && !(s > 31950 && s < 32150) && !(s > 32860 && s < 33040)) { const v = s < 31916 || s > 32193 && s < 32775; mat(s, BR(s) + (v ? 1.3 : 1.0), HS(s) - .2, 11, -1); }
  for (let s = 31790; s < 33040; s += 40) if (inn(s) && !(s > 31950 && s < 32150)) { const v = s < 31916 || s > 32193 && s < 32775; mat(s, NO(s) - (v ? 2.35 : 2.2), HN(s) - .2, 11, 1); }
  for (const [s, l, h] of [[31243, -1.2, 11], [31281, -1.0, 11]]) void s, l, h;
  for (const [s, l, h, d] of [[31588, 9.9, 9, -1], [31628, 9.8, 9, -1], [31668, 9.8, 9, -1], [31474, 10.2, 9, -1], [31440, -6.5, 12, 1], [31404, -7, 12, 1], [31372, 13, 10, -1]]) if (inn(s)) mat(s, l, Math.min(HS(s), HS(s)) - 1.2, h + 1, d);
  // grands mâts à couronne de projecteurs
  for (const [s, l, h] of [[31322, -14.2, 24], [31318, 15.2, 24], [33064, -9.6, 22]]) if (inn(s)) { const r = w.rangee(s), y = (l < 0 && s < 32000 ? 20.5 : HS(s)) - .5; for (let k = 0; k < 4; k++) boxAt(M, r, l, y + h * k / 4, .5 - k * .08, h / 4 + .02, .5 - k * .08, c); boxAt(M, r, l, y + h, 2.6, .25, 2.6, rgb(0x858b8d)); for (let k = 0; k < 8; k++) { const a = k * PI / 4, q = dec(r, Math.sin(a) * 1.4); boxAt(M, q, l + Math.cos(a) * 1.4, y + h - .22, .5, .22, .5, rgb(0x6d7274)); if (k % 2) pts.push(...P(q, l + Math.cos(a) * 1.4, y + h - .3)); } }
}

// ---------- panneaux ----------
export function portiquesVal(w, ctx) {
  const { B } = ctx, T = w.T, M = B.metal, on = (s) => s >= ctx.s0 && s < ctx.s1, bas = PI, obl = PI * .75;
  const pose = (q, x, y, L) => { for (const t of L) { w.plaque(ctx, w.rangee(q), x, y + t.h / 2, t.tex, t.w, t.h, false, .05); y += t.h + .06; } return y; };
  const D = (v, k = 1.15) => ({ ...disque(T, v), k }), pot = (s, l, L, h = 2.1, y0) => { if (!on(s)) return; const r = w.rangee(s), y1 = y0 ?? r.h; let y = y1 + h; for (const t of L) { const k = t.k || 1; w.plaque(ctx, w.rangee(s - .1), l, y + t.h * k / 2, t.tex, t.w * k, t.h * k, false, 0); y += t.h * k + .08; } boxAt(M, r, l, y1 - .4, .09, y - y1 + .4, .09, rgb(0x8f9598)); };
  // Tassin à gauche, porte du Valvert au milieu, Paris et Saint-Étienne à droite
  if (on(31211)) { w.portique(ctx, 31211, -9.3, 9.35, { h: 5.9, c: rgb(0x7d8285) }); const q = 31210.3, y = HS(31211) + 5.7;
    pose(q, -4.3, y, [pl(T, { w: 4.7, h: 1.75, t: [['TASSIN-LA-', 2.35, .36, .25, 'c'], ['DEMI-LUNE', 2.35, .8, .25, 'c']], fl: [[.9, 1.3, .6, bas], [3.8, 1.3, .6, bas]] })]);
    pose(q, 2.75, y, [pl(T, { w: 3.7, h: 1.95, t: [['LYON-CENTRE', 1.85, .36, .24, 'c'], ['porte du Valvert', 1.85, .78, .23, 'c', 1]], num: ['1', .45, 1.42, .46], fl: [[2.35, 1.42, .66, bas]] })]);
    pose(q, 6.65, y, [pl(T, { w: 3.5, h: 1.95, fond: 'vert', t: [['PARIS', 1.15, .36, .26, 'g'], ['ST-ÉTIENNE', 1.15, .78, .24, 'g'], ['ROANNE', 1.15, 1.18, .24, 'g']], pic: [['aut', .58, .62, .76]], fl: [[2.0, 1.6, .5, bas]] })]); }
  if (on(31290)) { const r = w.rangee(31290); boxAt(M, r, 10.9, r.h - .5, .8, 7.8, .8, rgb(0xa3a7a4)); boxAt(M, r, 5.9, r.h + 6.0, 10.4, .75, .75, rgb(0xa3a7a4)); const q = 31289.4, y = r.h + 5.4; pose(q, 2.7, y, [pl(T, { w: 3.9, h: 1.5, t: [['porte du Valvert', 1.95, .4, .26, 'c', 1]], num: ['1', .5, 1.0, .48], fl: [[2.45, 1.0, .66, bas]] })]); pose(q, 6.95, y, [pl(T, { w: 3.7, h: 1.9, fond: 'vert', t: [['PARIS', 1.2, .36, .27, 'g'], ['ST-ÉTIENNE', 1.2, .8, .25, 'g'], ['ROANNE', 1.2, 1.22, .25, 'g']], pic: [['aut', .6, .62, .78]], fl: [[2.9, 1.5, .58, obl]] })]); }
  pot(31286, 9.9, [D('50', 1.2)], 1.9); pot(31345, -.5, [D('50')], 1.6); pot(31362, 7.9, [{ ...disque(T, 'cedez'), k: 1.1 }], 1.9);
  pot(31380, 9.2, [pl(T, { w: 2.5, h: .6, t: [['LYON-CENTRE', 1.25, .3, .22, 'c']] }), pl(T, { w: 2.5, h: .8, fond: 'bleu', t: [['MARSEILLE', 1.25, .4, .28, 'c']] })], 2.0);
  pot(31447, 9.0, [D('pl', 1.05), carre(T, 'voie')], 1.7);
  for (const s of [31448, 31458, 31468, 31606, 31618, 31630, 31642, 31654]) if (on(s)) { const r = w.rangee(s), t = chevronBleu(T), l = s < 31500 ? -.9 : -.7; w.plaque(ctx, w.rangee(s - .1), l, r.h + 1.35, t.tex, t.w, t.h, false, .04); boxAt(M, r, l, r.h, .07, 1.7, .07, GALV); }
  // écrans de la M6 vus depuis la boucle, à deux étages
  if (on(31668)) { const r = w.rangee(31668), y = r.h + .4; for (const [a, b] of [[-24, -9.5]]) { for (const l of [a, b]) boxAt(M, r, l, y - 1, .5, 10.6, .5, rgb(0xb9bcb8)); for (const h of [5.6, 6.7, 8.2, 9.3]) boxAt(M, r, (a + b) / 2, y + h, b - a, .16, .9, rgb(0xc3c6c2)); for (let l = a; l < b; l += 1.45) for (const h of [5.7, 8.3]) boxAt(M, r, l, y + h, .07, 1.05, .07, rgb(0xb0b4b0)); boxAt(M, dec(r, .5), -13.6, y + 5.3, 4.4, 2.3, .3, rgb(0x9a9d9b)); boxAt(M, dec(r, .5), -13.6, y + 8.0, 4.4, 2.3, .3, rgb(0x9a9d9b)); } }
  pot(31748, 12.4, [{ ...disque(T, 'cedez'), k: 1.1 }], 2.0); pot(31790, BR(31790) + .55, [D('70')], 2);
  // M6
  if (on(31974.5)) { const r = w.rangee(31974.5), t = pl(T, { w: 1.75, h: 2.3, t: [['contrôles', .87, 1.72, .19, 'c', 1], ['automatiques', .87, 2.02, .19, 'c', 1]], pic: [['voie', .87, .82, 1.1]] }); w.plaque(ctx, r, 5.2, r.h + 6.5, t.tex, t.w, t.h, false, .06); }
  if (on(32166)) { w.portique(ctx, 32166, .0, 10.3, { h: 6.0, c: rgb(0xaeb2ae) }); const y = HS(32166) + 5.7; pose(32165.3, 4.9, y, [pl(T, { w: 5.4, h: 1.15, t: [['LYON-CENTRE', 2.7, .36, .27, 'c']], fl: [[1.0, .78, .5, bas], [4.4, .78, .5, bas]] }), pl(T, { w: 5.4, h: 1.25, fond: 'bleu', t: [['MARSEILLE', 3.0, .38, .29, 'c'], ['GRENOBLE', 3.0, .86, .29, 'c']], pic: [['aut', .85, .62, .84]] })]); }
  pot(32190, BR(32190) + 1.0, [D('70')], 2); pot(32868, .0, [D('70', 1.1)], 1.4); pot(33040, BR(33040) + .5, [D('70')], 2); pot(33085, -2.6, [D('dep')], 1.7);
  if (on(33120)) { const r = w.rangee(33120); for (const l of [12.2, 14.4]) boxAt(M, r, l, r.h - 1.2, .1, 5.2, .1, GALV); const t = pl(T, { w: 3.0, h: 2.5, t: [['TUNNEL DE', 1.5, .42, .27, 'c'], ['FOURVIÈRE', 1.5, .88, .27, 'c'], ['1 835 m', 1.5, 1.5, .25, 'c', 1], ['allumez vos feux', 1.5, 2.05, .2, 'c', 1]] }); w.plaque(ctx, r, 13.3, r.h + 2.6, t.tex, t.w, t.h, false, .06); }
  if (on(33205)) { const r = w.rangee(33205); boxAt(M, r, 11.3, r.h - .2, .14, 5.6, .14, GALV); boxAt(M, r, 13.7, r.h - .2, .14, 5.6, .14, GALV); const t = pl(T, { w: 2.9, h: 2.7, t: [['tunnel de Fourvière', 1.45, .34, .165, 'c', 1], ['LYON-CENTRE', 1.45, .85, .23, 'c'], ['PERRACHE', 1.45, 1.35, .23, 'c'], ['MARSEILLE', 1.45, 1.85, .23, 'c'], ['PART-DIEU', 1.45, 2.35, .23, 'c']] }); w.plaque(ctx, r, 12.5, r.h + 2.8, t.tex, t.w, t.h, false, .06); }
  if (on(33230)) { const r = w.rangee(33230), t = voyant(T, '70'); for (const l of [3.0, 6.7]) w.plaque(ctx, w.rangee(33235.6), l, r.h + 6.35, t.tex, 1.7, .76, false, .14); boxAt(M, w.rangee(33229.2), 10.4, r.h + 7.7, 4.0, 1.7, .4, [.03, .03, .033]); }
  for (let s = 33450; s < LY_FIN; s += 300) if (on(s)) { const r = w.rangee(s), t = voyant(T, '70'); for (const l of [3.1, 6.6]) w.plaque(ctx, r, l, r.h + 4.72, t.tex, 1.5, .67, false, .12); }
}

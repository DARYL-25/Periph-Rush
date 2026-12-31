// ============================================================
// Périph' Rush — Lyon : tunnel de Caluire → tranchée de Rochecardon (bord de Saône) → tunnel de Rochecardon → porte de Vaise → tunnel de la Duchère
//  s 24900 → 31100. D'après photos de rue (Panoramax, Licence Ouverte), LiDAR et orthophoto 5 cm de la Métropole de Lyon, tracé BD TOPO (IGN).
// ============================================================
import { rgb, shade, P, band, boxAt } from './geo.js';
import { lyTab, LY_FIN } from './lyon-track.js';
import { LK_CRETE } from './lyon-caluire-data.js';
import { disque, mention, plaque71 as pl } from './lyon-panneaux.js';
import { musoir } from './lyon-est.js';
import { voyant } from './lyon-nord.js';
import { LY_SORTIES } from './lyon-quai-data.js';
import { clamp, lerp } from './utils.js';

export const CAL0 = 24900;
const TUBES = [[24515, 28221], [28421, 29567], [30000, 31121], [33238, 35062], [35540, 35784]], BET = rgb(0xb7b2a8), GALV = rgb(0xc3c8ca), PI = Math.PI;
const ss = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }, BR = (s) => lyTab('BR', s), NO = (s) => lyTab('NO', s), NI = (s) => lyTab('NI', s);
const crete = (k, s) => { const f = clamp((s - 28200) / 5, 0, LK_CRETE[k].length - 1.01), i = Math.floor(f); return lerp(LK_CRETE[k][i], LK_CRETE[k][i + 1], f - i); };
// part d'éclairage artificiel sur la chaussée : 0 à l'air libre, 1 dans un tunnel ; teinte orangée, plus blanche à la Duchère
export function eclairage(s) { let e = 0; for (const [a, b] of TUBES) e = Math.max(e, s <= a || s >= b ? 0 : Math.min(ss(a, a + 14, s), 1 - ss(b - 10, b, s))); if (s > 33000) { const k = lerp(1, .8, e); return [k, k * lerp(1, .93, e), k * lerp(1, .74, e)]; } const d = s > 30000, k = lerp(1, d ? .86 : .8, e); return [k, k * lerp(1, d ? .82 : .60, e), k * lerp(1, d ? .56 : .24, e)]; }

// ---------- tunnels ----------
// gabarit : rectangulaire près des têtes, foré (voûte ronde) dans la partie profonde
const rond = (s) => (s < 28221 ? ss(25040, 25080, s) * (1 - ss(28140, 28172, s)) : s < 29567 ? ss(28450, 28480, s) * (1 - ss(29450, 29474, s)) : 0);
const lum = (s) => { const d = Math.abs(((s % 10) + 10) % 10 - 5) / 5; return .62 + .38 * (1 - d) ** 1.4; };
const H = 5.7;
export const SODIUM = [1.0, .66, .19];   // lampes au sodium : jaune orangé soutenu
function gabarit(s, it) {   // bords des piédroits, et latéral de la paroi à la hauteur h
  const a = it ? Math.min(-.12, NI(s) + .28) : .28, b = it ? NO(s) - .95 : s > 29999 && s < 30075 ? lerp(15, BR(30075), ss(30000, 30075, s)) : BR(s) - .02, m = (a + b) / 2, W = Math.abs(b - a), k = rond(s), R = W / 2 * 1.045, c = 1.4, sg = Math.sign(b - a);
  const off = (h) => k * Math.max(-.12, W / 2 - Math.sqrt(Math.max(.01, R * R - (h - c) ** 2)));
  return { a, b, m, W, k, R, c, sg, g: (h) => a + sg * off(h), d: (h) => b - sg * off(h), top: lerp(H + .12, c + R, k), ep: (f) => [m + (f < 0 ? -sg : sg) * lerp(W / 2 - .5, R * .5, k), lerp(H, c + R * .866, k)] };
}
export function tube(w, ctx, A, B0, it) {
  const V = ctx.B.lumi, s0 = Math.max(ctx.s0, A), s1 = Math.min(ctx.s1, B0); if (s1 - s0 < .5) return; const duch = A >= 30000, OR = duch ? [1.0, .86, .60] : SODIUM, n = Math.ceil((s1 - s0) / 2.5), y0 = (r) => (it ? r.hN : r.h);
  const cb = duch ? [.36, .44, .40, .17, .13] : [.32, .46, .44, .15, .055];   // plinthe, bas, haut du piédroit, retombée, voûte
  let av = null;
  for (let i = 0; i <= n; i++) {
    const s = Math.min(s1, s0 + i * 2.5), r = w.rangee(s), G = gabarit(s, it), y = y0(r), e = lum(s) * (it ? .8 : 1) * (duch ? .8 * lerp(.35, 1, ss(30000, 30040, s)) : .95), t = [G.a + G.sg * .24, G.b - G.sg * .6];
    const pr = [[t[0], .02, .05], [t[0], .2, .30], [G.g(.22), .22, .16], [G.g(.9), .9, .2], [G.g(1), 1, cb[0]], [G.g(2.1), 2.1, cb[1]], [G.g(3.3), 3.3, cb[2]], [G.g(3.42), 3.42, cb[3] * 1.3], [G.g(4.7), 4.7, cb[3]], [...G.ep(-1), cb[4]], [G.m, G.top, cb[4]], [...G.ep(1), cb[4]], [G.d(4.7), 4.7, cb[3]], [G.d(3.42), 3.42, cb[3] * 1.3], [G.d(3.3), 3.3, cb[2]], [G.d(2.1), 2.1, cb[1]], [G.d(1), 1, cb[0]], [G.d(.9), .9, .2], [G.d(.22), .22, .16], [t[1], .2, .30], [t[1], .02, .05]];
    const row = pr.map(([l, h, c]) => V.v(...P(r, l, y + h), 0, 0, OR.map((o) => o * c * e))); if (av) for (let j = 0; j < row.length - 1; j++) V.quad(av[j], row[j], row[j + 1], av[j + 1]); av = row;
  }
  // luminaires : deux rangées, chemins de câbles
  for (let s = Math.ceil((s0 - 5) / 10) * 10 + 5; s < s1; s += 10) { const r = w.rangee(s), G = gabarit(s, it), hl = lerp(H, G.c + G.R * .84, G.k); for (const f of [-1, 1]) { const l = G.m + f * lerp(G.W * .23, G.R * .44, G.k); boxAt(V, r, l, y0(r) + hl - .16, .34, .12, 1.5, duch ? [2.1, 1.85, 1.35] : [2.4, 1.7, .7]); boxAt(V, r, l, y0(r) + hl - .05, .5, .14, 1.7, [.05, .04, .03]); } }
  for (let s = s0; s < s1 - 1; s += 5) for (const f of [-1, 1]) { const q = Math.min(s1, s + 5), G = gabarit(s, it), K = gabarit(q, it), l = (g) => g.m + f * lerp(g.W * .38, g.R * .68, g.k), h = (g) => lerp(H - .34, g.c + g.R * .62, g.k), a = w.rangee(s), b = w.rangee(q); w.barre(V, P(a, l(G), y0(a) + h(G)), P(b, l(K), y0(b) + h(K)), .4, duch ? [.05, .046, .038] : [.075, .05, .028], .07); }
  // joints des voussoirs, coulures
  for (let s = Math.ceil(s0 / 5) * 5; s < s1; s += 5) { const r = w.rangee(s), G = gabarit(s, it), jo = OR.map((o) => o * .12); for (const f of [G.g, G.d]) { const e = f === G.g ? G.sg : -G.sg; for (const [ha, hb] of [[.95, 2.1], [2.1, 3.36]]) w.barre(V, P(r, f(ha) + e * .012, y0(r) + ha), P(r, f(hb) + e * .012, y0(r) + hb), .05, jo, .012); } }
  // accélérateurs
  for (let s = Math.ceil(s0 / 150) * 150 + 40; s < s1; s += 150) if (s > A + 60 && s < B0 - 60) { const r = w.rangee(s), G = gabarit(s, it), y = y0(r) + lerp(H - 1.05, G.c + G.R - 1.25, G.k); for (const f of [-.75, .75]) { boxAt(V, r, G.m + f, y, .95, .95, 3.6, [.16, .11, .06]); boxAt(V, r, G.m + f, y + .07, .8, .8, 3.7, [.02, .015, .01]); } }
  if (it) return;
  // issues de secours dans la paroi qui sépare les deux tubes : triangle vert peint, porte, chevrons ; plaques de distance, niches
  const mur = (s, h, d = .03) => { const r = w.rangee(s), G = gabarit(s, 0); return P(r, G.g(h) + d, r.h + h); }, plq = (s, ha, hb, L, c, d) => { const q = [mur(s - L / 2, ha, d), mur(s + L / 2, ha, d), mur(s + L / 2, hb, d), mur(s - L / 2, hb, d)].map((p) => V.v(...p, 0, 0, c)); V.quad(...q); };
  const VE = [.015, .26, .10], BLC = [.55, .52, .42];
  for (let s = Math.ceil((s0 - 60) / 200) * 200 + 60; s < s1; s += 200) if (s > A + 40 && s < B0 - 40 && s >= s0) {
    let q0 = null; if (!duch) for (let i = 0; i <= 8; i++) { const x = -9.5 + i * 1.32, h = .3 + 3.25 * (i / 8) ** 1.55, a = V.v(...mur(s + x, .26, .025), 0, 0, VE), b = V.v(...mur(s + x, h, .025), 0, 0, VE); if (q0) V.quad(q0[0], a, b, q0[1]); q0 = [a, b]; }
    plq(s, .24, 2.35, 1.8, [.62, .56, .42], .05); plq(s, .3, 2.2, 1.15, [.26, .25, .21], .07); plq(s, 2.45, 2.95, 1.0, [.08, 1.2, .45], .09); plq(s - 1.35, 1.2, 2.1, .5, [.75, .72, .6], .05);
    if (!duch) for (const e of [-15.5, -13.6, -11.7]) for (const [h0, h1, x0, x1] of [[1.0, 1.42, 0, .5], [1.42, 1.84, .5, 0]]) { const q = [[x0, h0], [x0 + .4, h0], [x1 + .4, h1], [x1, h1]].map(([x, h]) => V.v(...mur(s + e + x, h, .03), 0, 0, [.03, .035, .02])); V.quad(...q); }
  }
  for (let s = Math.ceil(s0 / 25) * 25; s < s1; s += 25) { if (s % 200 === 50 || s % 200 === 75) continue; plq(s, 1.75, 1.95, .8, [.03, .032, .025], .03); plq(s - .2, 1.81, 1.89, .3, BLC, .036); plq(s + 9, .78, .92, .16, [2.2, .75, .06], .05); }
  for (let s = s0; s < s1 - 1; s += 5) { const q = Math.min(s1, s + 5), a = mur(s, .98, .05), b = mur(q, .98, .05); w.barre(V, a, b, .035, [.10, .08, .035]); }
  for (let s = Math.ceil(s0 / 100) * 100 + 20; s < s1; s += 100) if (s > A + 20 && s < B0 - 10) { const r = w.rangee(s), G = gabarit(s, 0), l = G.d(1.2) - .04; boxAt(V, r, l, r.h + .5, .1, 1.5, .9, [.75, .10, .05]); boxAt(V, r, l - .05, r.h + .62, .04, 1.2, .62, [.30, .27, .2]); boxAt(V, r, l - .12, r.h + 2.2, .28, .5, .5, [.1, .32, 1.1]); }
}
// tête de tunnel : paroi percée de deux ouvertures, bandes de brique, couronnement
function tete(w, ctx, s, { l0, l1, top, bandes, c = [.36, .325, .275], rail = 1 }) {
  if (s < ctx.s0 || s >= ctx.s1) return; const r = w.rangee(s), B = ctx.B.concrete, brq = [.20, .10, .075], G = gabarit(s + .5, 0), K = gabarit(s + .5, 1), xs = [l0, K.b, K.a, G.a, G.b, l1], bas = Math.min(r.h, r.hN) - .6;
  const mur = (a, b, y0, y1) => { if (b - a < .05) return; for (let y = y0; y < y1; y += 1.35) { const y2 = Math.min(y1, y + 1.35), z = bandes && y2 - y > .5 ? y2 - .32 : y2; boxAt(B, r, (a + b) / 2, y, b - a, z - y, .7, c); if (z < y2) boxAt(B, r, (a + b) / 2, z, b - a, y2 - z, .72, brq); } };
  mur(xs[0], xs[1], bas, top); mur(xs[2], xs[3], bas, top); mur(xs[4], xs[5], bas, top); mur(xs[1], xs[2], r.hN + H, top); mur(xs[3], xs[4], r.h + H, top);
  boxAt(B, r, (l0 + l1) / 2, top, l1 - l0, .28, 1.0, shade(c, 1.15)); if (!rail) return;
  { const n = Math.round((l1 - l0) / 2); for (let i = 0; i <= n; i++) boxAt(ctx.B.metal, r, lerp(l0, l1, i / n), top + .28, .06, 1.05, .06, GALV); for (const y of [.55, 1.0]) boxAt(ctx.B.metal, r, (l0 + l1) / 2, top + .28 + y, l1 - l0, .06, .06, GALV); }
}
export const glis = (w, ctx, on, x, y, sg, c = GALV) => {   // glissière métallique, profil en W, poteaux tous les 2 m
  const M = ctx.B.metal, { rows } = ctx, z = [[0, .44], [.05, .52], [0, .60], [.05, .68], [0, .76]];
  for (let i = 0; i < 4; i++) band(M, rows, (r) => (on(r.s) ? [x(r) - sg * z[i][0], y(r) + z[i][1]] : null), (r) => (on(r.s) ? [x(r) - sg * z[i + 1][0], y(r) + z[i + 1][1]] : null), shade(c, i % 2 ? .8 : 1.05), 4, 1);
  for (let s = ctx.s0; s < ctx.s1; s += 2) if (on(s)) { const r = w.rangee(s); boxAt(M, r, x(r) + sg * .1, y(r) - .1, .1, .84, .06, shade(c, .7)); }
};

export function bordsCal(w, ctx) {
  const { rows, B, s0, s1 } = ctx, hh = (r) => r.h, hN = (r) => r.hN, sur = (a, b) => (s) => s >= a && s <= b, M = B.metal, C = B.concrete;
  for (const [a, b] of TUBES) if (s1 > a && s0 < b) { const A = Math.max(a, CAL0); tube(w, ctx, A, Math.min(b, LY_FIN - 1), 0); for (const [x0, x1] of [[a, a + 70], [b - 71, b]]) if (x0 > 28000 && x1 < 30200 && s1 > x0 && s0 < x1) { tube(w, ctx, x0, x1, 1); const f = x0 === a ? x1 - .2 : x0 + .2; if (f >= s0 && f < s1) { const r = w.rangee(f), G = gabarit(f, 1); boxAt(B.lumi, r, G.m, r.hN, G.W, 8, .1, [.012, .008, .004]); } } }
  if (s1 <= 28200 || s0 >= 30000) { if (s0 === 30000) { tete(w, ctx, 30000.3, { l0: -11, l1: 17.5, top: w.rangee(30000).h + H + 1.75, c: [.27, .235, .19] });
    // la bretelle d'entrée descend à droite, séparée par un voile jusqu'à 30 015 puis des balises
    for (let s = 30000.5; s < 30015; s += .5) { const r = w.rangee(s); const d = lerp(1.14, .03, clamp((s - 30000) / 13, 0, 1)); boxAt(B.lumi, r, 9.25, r.h, .3, d + .95, 0.52, [.075, .065, .045]); boxAt(B.lumi, r, 9.25, r.h + d + 1.15, .12, .12, .52, [.32, .31, .27]); if (s % 2 === 0) boxAt(B.lumi, r, 9.25, r.h + d + .9, .1, .3, .1, [.2, .19, .16]); boxAt(B.lumi, r, 12.1, r.h - .2, 5.6, d + .2, .52, [.035, .032, .026]); }
    for (let s = 30004; s < 30030; s += 5) { const r = w.rangee(s); boxAt(B.lumi, r, .3, r.h, .22, H, .9, [.17, .15, .105]); } for (let s = 30016; s < 30040; s += 4) { const r = w.rangee(s); boxAt(B.lumi, r, 8.7, r.h, .12, .8, .12, [.75, .30, .05]); boxAt(B.lumi, r, 8.7, r.h + .5, .13, .16, .13, [.8, .75, .6]); } } return; }

  // ---------- tranchée de Rochecardon ----------
  const A = sur(28221.5, 28420.5);
  glis(w, ctx, sur(28221.5, 28420.5), (r) => .42, hh, -1, [.40, .36, .31]); glis(w, ctx, A, (r) => r.NI + .5, hN, 1, [.40, .36, .31]);
  band(C, rows, (r) => (A(r.s) ? [r.NI + .5, r.hN + .02] : null), (r) => (A(r.s) ? [.45, r.h + .02] : null), [.22, .185, .14], 3, 1);
  for (let s = Math.ceil(Math.max(s0, 28316) / .95) * .95; s < Math.min(s1, 28381); s += .95) { const r = w.rangee(s); boxAt(M, r, .12, r.h + .72, .24, .85, .05, [.012, .12, .065]); }
  // mur en aile entre les deux tubes, béton à bandes de brique
  for (let s = Math.max(s0, 28378); s < Math.min(s1, 28421); s += .5) { const r = w.rangee(s + .25), ht = Math.min(8.2, (s - 28377.4) * 1.25), y0 = Math.min(r.h, r.hN) - .3; for (let y = 0; y < ht; y += 1.35) { const y2 = Math.min(ht, y + 1.35), z = y2 - y > .5 ? y2 - .32 : y2; boxAt(C, r, -.12, y0 + y, .55, z - y, .51, [.36, .325, .275]); if (z < y2) boxAt(C, r, -.12, y0 + z, .57, y2 - z, .51, [.20, .10, .075]); } }
  { const d = sur(28313, 28420), SR = (s) => lyTab('SR', s); band(C, rows, (r) => (d(r.s) ? [SR(r.s) + .42, r.h + .03] : null), (r) => (d(r.s) ? [SR(r.s) + .45, r.h + .2] : null), [.40, .36, .31], 3, 1); band(C, rows, (r) => (d(r.s) ? [SR(r.s) + .45, r.h + .2] : null), (r) => (d(r.s) ? [BR(r.s) + .5, r.h + .24] : null), [.30, .245, .19], 3, 1);
    // muret de la bretelle, qui monte au-dessus
    const Q = LY_SORTIES[20].P, at = (s, k) => { let i = 0; while (i < Q.length - 2 && Q[i + 1][0] < s) i++; const a = Q[i], b = Q[i + 1], f = clamp((s - a[0]) / (b[0] - a[0]), 0, 1); return a[k] === null || b[k] === null ? null : lerp(a[k], b[k], f); }, on = sur(28318, 28415); w.dba(ctx, rows, (r) => (on(r.s) ? at(r.s, 1) - .1 : null), (r) => at(r.s, 3) ?? r.h, -1, .86);
    if (28347 >= s0 && 28347 < s1) { const r = w.rangee(28347); boxAt(M, r, 11.6, r.h, .2, 2.6, .2, GALV); boxAt(M, r, 11.6, r.h + 2.5, 2.5, 1.9, .3, [.02, .02, .022]); boxAt(M, w.rangee(28346.82), 11.6, r.h + 2.62, 2.26, 1.66, .02, [.006, .006, .007]); }
    const t = sur(28222, 28311); band(C, rows, (r) => (t(r.s) ? [BR(r.s) - 1.25, r.h + .02] : null), (r) => (t(r.s) ? [BR(r.s) - 1.22, r.h + .2] : null), [.55, .53, .49], 3, 1); band(C, rows, (r) => (t(r.s) ? [BR(r.s) - 1.22, r.h + .2] : null), (r) => (t(r.s) ? [BR(r.s) + .5, r.h + .2] : null), [.33, .32, .30], 3, 1); }
  { const g = sur(28222, 28420); w.dba(ctx, rows, (r) => (g(r.s) ? r.NO - 1.25 : null), hN, -1, .84); }
  if (28311 >= s0 && 28311 < s1) musoir(w, B, 28312.6, 10.55);
  tete(w, ctx, 28421.2, { l0: -15.4, l1: 11.6, top: w.rangee(28421).h + H + 2.5, bandes: 1, rail: 0 });
  tete(w, ctx, 28220.4, { l0: -13.5, l1: 14, top: w.rangee(28221).h + H + 2 });

  // ---------- porte de Vaise ----------
  const V = sur(29567.5, 29999.5), g = (r) => (V(r.s) ? .62 : null); w.dba(ctx, rows, g, hh, -1, .84); w.ouies(ctx, g, hh, -1); w.dba(ctx, rows, (r) => (V(r.s) ? r.NI + .62 : null), hN, 1, .84);
  band(B.muret, rows, (r) => (V(r.s) ? [r.NI + 1.0, r.hN + .82] : null), (r) => (V(r.s) ? [.2, r.h + .82] : null), [.60, .54, .44], 3, 1.2);
  { const d = sur(29568, 29634), e = sur(29640, 29999); w.dba(ctx, rows, (r) => (d(r.s) || e(r.s) ? BR(r.s) - .1 : null), hh, 1, .84); w.dba(ctx, rows, (r) => (V(r.s) && !(r.s > 29605 && r.s < 29646) ? r.NO - 1.2 : null), hN, -1, .84); }
  if (29637 >= s0 && 29637 < s1) musoir(w, B, 29638, 10.1);
  // encorbellement de la chaussée haute, au-dessus de l'accotement, et ses garde-corps
  for (const [a, b] of [[29655, 29752], [29824, 29922]]) if (s1 > a && s0 < b) {
    const on = sur(a, b), yt = (r) => Math.max(crete('R', r.s), r.h + 1.2), li = (r) => lerp(9.95, 8.75, ss(3.4, 4.6, yt(r) - r.h)), c = [.20, .18, .155], rr = [a, ...rows.map((r) => r.s).filter((s) => s > a && s < b), b].filter((s) => s >= s0 && s <= s1).map((s) => w.rangee(s));
    band(C, rr, (r) => [li(r), yt(r) - .75], (r) => [li(r), yt(r) + .12], c, 3, 1); band(C, rr, (r) => [li(r), yt(r) + .12], (r) => [BR(r.s) + .9, yt(r) + .12], shade(c, 1.05), 3, 1); band(C, rr, (r) => [li(r), yt(r) - .75], (r) => [BR(r.s) + .6, yt(r) - 1.05], shade(c, .42), 3, 1);
    for (let i = 0; i + 1 < rr.length; i++) { const p = rr[i], q = rr[i + 1]; if (yt(p) - p.h < 1.6) continue; for (const [h, t] of [[.5, .06], [.95, .1]]) w.barre(M, P(p, li(p) + .3, yt(p) + h), P(q, li(q) + .3, yt(q) + h), t, [.62, .60, .54]); boxAt(M, p, li(p) + .3, yt(p) + .1, .1, .86, .1, [.5, .48, .43]); }
    for (let s = Math.ceil(a / 10) * 10; s < b; s += 10) if (s >= s0 && s < s1) { const r = w.rangee(s); boxAt(C, r, li(r) - .01, yt(r) - .75, .02, .87, .04, shade(c, .4)); }
  }
  { const e = sur(29645, 29996), x = (r) => r.NO - 1.85, y = (r) => Math.max(crete('L', r.s), r.hN + 1); for (let i = 0; i < rows.length - 1; i++) { const a = rows[i], b = rows[i + 1]; if (!e(a.s) || !e(b.s) || a.s > 29748 && a.s < 29828) continue; for (const [h, t] of [[.45, .06], [.95, .13]]) w.barre(M, P(a, x(a), y(a) + h), P(b, x(b), y(b) + h), t, [.62, .60, .54]); boxAt(M, a, x(a), y(a), .1, .95, .1, [.5, .48, .43]); } }
  if (inn(ctx, 29787)) giratoire(w, ctx); if (inn(ctx, 29925)) peageVaise(w, ctx);
  tete(w, ctx, 29566.5, { l0: -13, l1: 15, top: w.rangee(29567).h + H + 1.4 });
}
const inn = (ctx, s) => s >= ctx.s0 && s < ctx.s1;
// anneau de la porte de Vaise : deux ponts courbes au-dessus du périphérique
function giratoire(w, ctx) {
  const C = ctx.B.concrete, M = ctx.B.metal, S0 = 29787, L0 = 2, yy = (l) => lerp(12.25, 13.3, clamp((l + 9) / 20, 0, 1)), pt = (rr, a, y) => { const s = S0 + rr * Math.cos(a), l = L0 + rr * Math.sin(a); return P(w.rangee(s), l, yy(l) + y); };
  const bt = [.36, .315, .26];
  for (const sg of [-1, 1]) {
    const n = 14, d0 = Math.asin(12.4 / 30), d1 = Math.asin(8.6 / 30), ang = (i) => (sg < 0 ? PI - lerp(-d0, d1, i / n) : lerp(-d0, d1, i / n)), ru = (r0, y0, r1, y1, c) => { let q = null; for (let i = 0; i <= n; i++) { const a = ang(i), A = C.v(...pt(r0, a, y0), 0, 0, c), B = C.v(...pt(r1, a, y1), 0, 0, c); if (q) C.quad(q[0], q[1], B, A); q = [A, B]; } };
    ru(24.2, 0, 35.2, 0, [.10, .10, .10]); ru(24.2, -.95, 35.2, -.95, shade(bt, .42)); for (const [r0, e] of [[24.2, -1], [35.2, 1]]) { ru(r0, -.95, r0, .28, bt); ru(r0, .28, r0 - e * .5, .28, shade(bt, 1.15)); ru(r0 - e * .5, .28, r0 - e * .5, 0, bt); }
    for (const r0 of [24.4, 35.0]) { let av = null; for (let i = 0; i <= n * 2; i++) { const a = ang(i / 2), b = pt(r0, a, .28), t = [b[0], b[1] + 1.0, b[2]]; w.barre(M, b, t, .07, rgb(0x8d9699)); if (av) { for (const h of [.08, 1.0]) w.barre(M, [av[0], av[1] + h, av[2]], [b[0], b[1] + h, b[2]], h === 1 ? .1 : .05, rgb(0xb9bdb8)); for (let k = 1; k < 6; k++) { const m = [0, 1, 2].map((q) => lerp(av[q], b[q], k / 6)); w.barre(M, m, [m[0], m[1] + 1, m[2]], .045, rgb(0xb9bdb8)); } } av = b; } }
    // appuis : culées de part et d'autre, voile sur le terre-plein
    for (const [l, e] of [[-.1, .5], [BR(S0 + sg * 29) + .5, .5], [NO(S0 + sg * 29) - 1.9, .5]]) { const s = S0 + sg * 29.6, r = w.rangee(s), y0 = Math.min(r.h, r.hN) - .3; for (let y = y0; y < yy(l) - .9; y += 1.35) { const y2 = Math.min(yy(l) - .9, y + 1.35), z = Math.max(y, y2 - .3); boxAt(C, r, l, y, e, z - y, 9.6, shade(bt, .9)); boxAt(C, r, l, z, e + .02, y2 - z, 9.62, [.20, .10, .075]); } }
  }
}
// gare de péage haute de Vaise : deux auvents blancs, passerelle vitrée bleue au-dessus de la tranchée
function peageVaise(w, ctx) {
  const { concrete: C, metal: M } = ctx.B, r = w.rangee(29925.8), BLA = rgb(0xe9e9e4), BLE = [.16, .27, .34], VI = [.13, .21, .25];
  for (const [a, b, y, q] of [[-27.5, -9.7, 19.5, 'L'], [10.7, 28, 21.4, 'R']]) {
    const ys = q === 'R' ? 11.7 : 11.2, m = (a + b) / 2; boxAt(M, r, m, y + .3, b - a, .6, 16.5, BLA); boxAt(M, r, m, y + .24, b - a - .6, .05, 16, [.5, .5, .48]); boxAt(M, r, m, y + .42, b - a + .04, .16, 16.54, BLE);
    for (const l of q === 'R' ? [27, 21.5] : [-26.5, -20.5]) for (const s of [29920, 29931.5]) { const g = w.rangee(s); for (let k = 0, h = ys - .3; h < y; h += .9, k++) boxAt(C, g, l, h, .85, Math.min(.9, y - h), .85, k % 2 ? [.55, .53, .49] : [.30, .13, .09]); }
    for (const l of q === 'R' ? [18.6, 24.4] : [-17.6, -23.4]) { boxAt(M, r, l, ys, 1.5, .25, 9, [.5, .49, .46]); boxAt(M, r, l, ys + .25, 1.35, 1.0, 3.2, BLA); boxAt(M, r, l, ys + 1.25, 1.35, 1.2, 3.2, VI); boxAt(M, r, l, ys + 2.45, 1.6, .3, 3.5, BLE); }
  }
  // passerelle
  const y = 13.0, a = -10, b = 10.8, m = (a + b) / 2; boxAt(M, r, m, y, b - a, .5, 5.4, [.42, .44, .43]); boxAt(M, r, m, y + .5, b - a, 2.25, 5.1, VI); boxAt(M, r, m, y + 2.75, b - a, .45, 5.6, BLE);
  for (let l = a; l <= b + .01; l += 1.3) for (const s of [-2.62, 2.62]) boxAt(M, w.rangee(29925.8 + s), l, y + .4, .12, 2.45, .1, shade(BLE, 1.8)); for (const s of [-2.6, 2.6]) boxAt(M, w.rangee(29925.8 + s), m, y + 1.45, b - a, .08, .08, shade(BLE, 1.8));
}

// ---------- éclairage ----------
const LA = [28246, 28293, 28339, 28385], LB = [29576, 29600, 29624, 29648, 29671, 29694, 29717, 29741, 29776, 29801, 29844, 29867, 29890, 29914, 29937, 29959, 29982];
export function lampesCal(w, ctx, pts) {
  const { B } = ctx, c = rgb(0xaab1b3);
  for (const s of [...LA, ...LB]) if (inn(ctx, s)) { const r = w.rangee(s), l = s < 29000 ? (r.NI + .3) / 2 : (r.NI + .3) / 2 + .05, y = (r.h + r.hN) / 2 + (s < 29000 ? 0 : .75), Ht = s < 29000 ? 11 : 9.6; for (let k = 0; k < 3; k++) boxAt(B.metal, r, l, y + Ht * k / 3, .2 - k * .035, Ht / 3 + .02, .2 - k * .035, c);
    for (const e of [-1, 1]) { w.barre(B.metal, P(r, l, y + Ht - .1), P(r, l + e * 1.3, y + Ht + .22), .08, c); boxAt(B.metal, r, l + e * 1.65, y + Ht + .16, .85, .13, .34, rgb(0x6f7476)); pts.push(...P(r, l + e * 1.65, y + Ht + .08)); } }
}

// ---------- panneaux ----------
export function portiquesCal(w, ctx) {
  const { B } = ctx, T = w.T, M = B.metal, on = (s) => inn(ctx, s), bas = PI, obl = PI * .75;
  const pose = (q, x, y, L) => { for (const t of L) { w.plaque(ctx, w.rangee(q), x, y + t.h / 2, t.tex, t.w, t.h, false, .05); y += t.h + .06; } return y; };
  const lig = (W, t, o = {}) => pl(T, { w: W, h: o.h || .62, t: Array.isArray(t) ? t : [[t, W / 2, .32, o.c || .23, 'c', o.it ? 1 : 0]], pic: o.pic || [], num: o.num, fl: o.fl || [], fond: o.fond });
  const peri = (W = 2.9) => pl(T, { w: W, h: .56, t: [['Périphérique', .62, .3, .21, 'g', 1]], pic: [['anneau', .33, .28, .34]] }), paris = (W) => pl(T, { w: W, h: .8, fond: 'vert', t: [['PARIS', W / 2 + .35, .4, .3, 'c']], pic: [['aut', .62, .4, .6]] });
  const potence = (s, l, x, h = 6.2) => { const r = w.rangee(s), y = r.h; boxAt(M, r, l, y - .2, .38, h + 1.9, .38, GALV); for (const e of [.35, 1.5]) boxAt(M, r, (l + x) / 2, y + h + e, Math.abs(l - x), .2, .2, GALV); return y + h - .15; };
  // sortie 3, porte de Rochecardon
  if (on(28276)) { const y = potence(28276, 15.1, 8.4); pose(28275.7, 10.6, y, [pl(T, { w: 4.3, h: 1.75, t: [['porte de Rochecardon', 2.15, .36, .25, 'c', 1]], num: ['3', 1.55, 1.1, .5], fl: [[2.85, 1.12, .66, obl]] })]); }
  if (on(28370)) { const r = w.rangee(28370), y = r.h, l = -1.3; for (const e of [-.9, .9]) boxAt(M, r, l + e, y - .3, .14, 6.6, .14, GALV); pose(28369.8, l, y + 3.7, [pl(T, { w: 3.0, h: 1.1, t: [['porte de Vaise', 1.5, .34, .22, 'c', 1], ['1 200 m', 1.5, .78, .18, 'c', 1]] }), paris(3.0), peri(3.0)]); }
  // sortie 2, porte de Vaise ; suite vers Valvert et Paris
  if (on(29582)) { const y = potence(29582, 14.9, 9); pose(29581.7, 10.9, y, [pl(T, { w: 3.9, h: 1.6, t: [['porte de Vaise', 1.95, .36, .26, 'c', 1]], num: ['2', 1.4, 1.02, .48], fl: [[2.6, 1.02, .62, obl]] })]); }
  if (on(29689)) { const y = potence(29689, 0, 6.6, 6.0); pose(29688.7, 4.2, y, [pl(T, { w: 4.6, h: 1.3, t: [['porte du Valvert', 2.3, .33, .25, 'c', 1]], fl: [[.9, .86, .56, bas], [3.7, .86, .56, bas]] }), paris(4.6), peri()]); }
  if (on(29948)) { const y = potence(29948, 0, 6.8, 5.7); pose(29947.7, 4.3, y, [pl(T, { w: 4.8, h: 1.0, t: [['porte du Valvert', 2.4, .34, .25, 'c', 1], ['1 000 m', 2.4, .74, .19, 'c', 1]] }), paris(4.8)]); }
  // entrées des tunnels : signaux d'affectation, nom, gabarit
  for (const [s, nom, L] of [[28420.8, 'TUNNEL DE ROCHECARDON', [3.1, 7]], [29999.9, 'TUNNEL DE LA DUCHÈRE', [3, 6.4]]]) if (on(s)) { const r = w.rangee(s - .4), t = voyant(T, '70'); for (const l of L) w.plaque(ctx, r, l, r.h + 5.05, t.tex, 1.7, .76, false, .14); const n = pl(T, { w: 5.4, h: .72, t: [[nom, 2.7, .38, .27, 'c']] }); w.plaque(ctx, r, 5, r.h + H + .68, n.tex, n.w, n.h, false, .06); }
  for (let s = 25200; s < 31000; s += 400) if (on(s) && !(s > 28150 && s < 28500) && !(s > 29450 && s < 30050)) { const r = w.rangee(s), t = voyant(T, '70'), G = gabarit(s, 0), h = lerp(5.1, G.c + G.R - .95, G.k); for (const l of s > 30095 ? [3, 6.3, 9.7] : [3, 6.4]) { w.plaque(ctx, r, l, r.h + h, t.tex, 1.7, .76, false, .14); } }
  // annonces dans les tubes
  const D = (v, k = 1.15) => ({ ...disque(T, v), k }), men = (t, x = 1.1) => mention(T, t, x, .3);
  const an = (s, L) => { if (!on(s)) return; const r = w.rangee(s), G = gabarit(s, 0), y = r.h + lerp(4.85, 4.95, G.k); pose(s, G.m, y - .05, L); };
  an(27930, [pl(T, { w: 4.0, h: .95, t: [['porte de Rochecardon', 2.35, .32, .23, 'c', 1], ['300 m', 2.35, .7, .19, 'c', 1]], num: ['3', .42, .47, .46] })]); an(29260, [pl(T, { w: 3.6, h: .95, t: [['porte de Vaise', 2.15, .32, .24, 'c', 1], ['300 m', 2.15, .7, .19, 'c', 1]], num: ['2', .42, .47, .46] })]);
  const pot = (s, l, L, h = 2.1) => { if (!on(s)) return; const r = w.rangee(s), y1 = r.h; let y = y1 + h; for (const t of L) { const k = t.k || 1; w.plaque(ctx, w.rangee(s - .1), l, y + t.h * k / 2, t.tex, t.w * k, t.h * k, false, 0); y += t.h * k + .08; } boxAt(M, r, l, y1 - .3, .09, y - y1 + .3, .09, rgb(0x8f9598)); };
  pot(28236, -.4, [D('70', 1.3)], 1.6); pot(28330, 11, [D('70')], 1.9); pot(28322, 17, [D('50', 1.2)], 2.4); pot(28408, 9.9, [D('70', 1.1)], 2.6); pot(29577, -.2, [D('70', 1.3)], 1.7); pot(29655, 14.9, [D('50')], 3.6); pot(29975, 8.5, [D('70', 1.3)], 1.9); void men;
}

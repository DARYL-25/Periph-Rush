// ============================================================
// Périph' Rush — Lyon : décor de la M7 puis de l'A7, La Mulatière → Oullins → Pierre-Bénite (s 3300 → 6700)
//  murets, glissières, murs peints, ponts, portiques et panneaux d'après photos (Panoramax, Licence Ouverte) et orthophoto 5 cm
// ============================================================
import { rgb, shade, P, band, boxAt } from './geo.js';
import { clamp, lerp } from './utils.js';
import { lyTab, lyEp } from './lyon-track.js';
import { LS_MURS } from './lyon-sud-data.js';
import { disque, ligneLyon, ecranEteint, ecranLosange, mention, cartouche } from './lyon-panneaux.js';

const BET = [.92, .86, .78], BET2 = [1.12, 1.07, 1.0], ACIER = rgb(0x9aa0a1), GAL = rgb(0xb4b9b9), VERT = rgb(0x2f6f63), W1 = [1, 1, 1];
const dans = (s, ...L) => L.some(([a, b]) => s >= a && s <= b);
export const SUD0 = 3300;
// terre-plein : glissières au lieu des murets
export const tpGli = (s) => dans(s, [5140, 5722], [5938, 6700]);

export function bordsSud(w, ctx) {
  const { rows, B, s0, s1 } = ctx, hh = (r) => r.h, hN = (r) => r.hN, X = (r) => r.SR + .98 + lyEp(r.s);
  // rive droite de la chaussée
  const mur = (r) => (dans(r.s, [3300, 4050], [4212, 4311], [4345, 5000]) ? X(r) : null); w.dba(ctx, rows, mur, hh, 1); w.ouies(ctx, mur, hh, 1);
  const gl = (r) => (dans(r.s, [5284, 5508], [6350, 6700]) ? X(r) + .1 : null); glissiere(w, ctx, gl, hh, -1);
  // terre-plein en glissières
  glissiere(w, ctx, (r) => (tpGli(r.s) ? -.35 : null), hh, 1); glissiere(w, ctx, (r) => (tpGli(r.s) ? r.NI + .6 : null), hN, -1);
  // rive gauche après le Rhône
  glissiere(w, ctx, (r) => (dans(r.s, [4950, 5128], [5150, 5372], [5470, 5895], [5912, 6362], [6440, 6700]) ? r.NO - 1.4 : null), hN, 1);
  // le Rhône : talus de pierres au pied du mur du quai
  band(B.mur, rows, (r) => (r.s < 4965 ? [r.NO - 1.7, -1.3] : null), (r) => (r.s < 4965 ? [r.NO - 5.5, -3.2] : null), [.5, .48, .43], 5, 3);
  // tracés libres : murs peints, gabions, murets et glissières de bretelle, clôtures
  segments(w, ctx, LS_MURS);
  // musoirs verts des sorties
  for (const [s, l] of [[4211, 13.1], [5281, 15.9], [6343, 15.7]]) if (s >= s0 && s < s1) { const r = w.rangee(s), v = rgb(0x0f7a4c), b = rgb(0xf2f3ee), y = r.h - .1; for (let k = 0; k < 12; k++) { const a = k / 12 * 6.283; boxAt(B.metal, w.rangee(s + Math.sin(a) * .55), l + Math.cos(a) * .55, y, .32, 1.3, .32, v); } boxAt(B.metal, w.rangee(s - .74), l - .24, y + .5, .26, .4, .06, b); boxAt(B.metal, w.rangee(s - .74), l + .24, y + .5, .26, .4, .06, b); }
}
export function segments(w, ctx, M) {
  const { B, s0, s1 } = ctx;
  const seg = (L, f) => { for (let i = 0; i < L.length - 1; i++) { const a = L[i], b = L[i + 1], m = (a[0] + b[0]) / 2; if (m < s0 || m >= s1) continue; f(pt(w, a), pt(w, b), a, b); } };
  for (const [h, L] of M.tag) seg(L, (a, b, q) => { pan(B.tag, a, b, -.6, h, 13, 5.2, W1); chapeau(B.muret, a, b, h, .16, .13, shade(BET2, .55)); if (q[0] > 4600 && h > 2.3 && h < 3) poteaux(w, B.metal, a, b, h, 2.6, 1); });
  for (const [h, L] of M.gab) seg(L, (a, b) => { pan(B.mur, a, b, -.5, h, 2.4, 2.4, [.62, .62, .60]); chapeau(B.mur, a, b, h, .5, .03, [.66, .66, .63]); for (const y of [.02, h / 2, h - .02]) w.barre(B.metal, up(a, y), up(b, y), .03, [.2, .2, .2]); });
  for (const [h, L] of M.dba) seg(L, (a, b) => muretLibre(B.muret, a, b, h));
  for (const [h, L] of M.gli) seg(L, (a, b) => railLibre(w, B.metal, a, b, h));
  for (const [h, L] of M.clo) seg(L, (a, b) => { const c = [.05, .085, .06]; for (const y of [h, h * .52, .1]) w.barre(B.metal, up(a, y), up(b, y), .025, c); poteaux(w, B.metal, a, b, h, 2.5, 0, c); const n = Math.max(1, Math.round(dist(a, b) / (ctx.k % 2 ? .35 : .35))); for (let i = 0; i < n; i++) { const p = mix(a, b, i / n); w.barre(B.metal, up(p, .1), up(p, h), .012, c); } });
}
const pt = (w, q) => { const r = w.rangee(q[0]); return P(r, q[1], q[2]); }, up = (p, y) => [p[0], p[1] + y, p[2]], dist = (a, b) => Math.hypot(a[0] - b[0], a[2] - b[2]), mix = (a, b, f) => [lerp(a[0], b[0], f), lerp(a[1], b[1], f), lerp(a[2], b[2], f)];
const quad = (V, p, e, f, u0, c) => V.quad(V.v(...p[0], u0, 0, c), V.v(...p[1], u0 + e, 0, c), V.v(...p[2], u0 + e, f, c), V.v(...p[3], u0, f, c));
const abs = (a) => (a[0] * .7 + a[2] * .7);
function pan(V, a, b, y0, y1, su, sv, c) { const u = abs(a) / su; quad(V, [up(a, y0), up(b, y0), up(b, y1), up(a, y1)], dist(a, b) / su * Math.sign(abs(b) - abs(a) || 1), (y1 - Math.max(0, y0)) / sv, u, c); }
const nor = (a, b, d) => { const l = dist(a, b) || 1; return [(b[2] - a[2]) / l * d, 0, -(b[0] - a[0]) / l * d]; }, dec = (p, n, y = 0) => [p[0] + n[0], p[1] + y, p[2] + n[2]];
function chapeau(V, a, b, y, e, h, c) { const n = nor(a, b, e / 2), m = nor(a, b, -e / 2); quad(V, [dec(a, n, y), dec(b, n, y), dec(b, n, y + h), dec(a, n, y + h)], dist(a, b) / 5, .1, 0, c); quad(V, [dec(a, m, y), dec(b, m, y), dec(b, m, y + h), dec(a, m, y + h)], dist(a, b) / 5, .1, 0, c); quad(V, [dec(a, n, y + h), dec(b, n, y + h), dec(b, m, y + h), dec(a, m, y + h)], dist(a, b) / 5, .1, 0, c); }
function muretLibre(V, a, b, h) { const pr = [[-.27, 0], [-.25, .09], [-.1, .30], [-.06, h], [.06, h], [.1, .30], [.25, .09], [.27, 0]]; for (let i = 0; i < pr.length - 1; i++) { const p = pr[i], q = pr[i + 1], c = i === 3 ? BET2 : i === 0 || i === 6 ? shade(BET, .66) : BET, n = nor(a, b, p[0]), m = nor(a, b, q[0]); quad(V, [dec(a, n, p[1]), dec(b, n, p[1]), dec(b, m, q[1]), dec(a, m, q[1])], dist(a, b) / 5, .3, 0, c); } }
function railLibre(w, M, a, b, h) { for (const [y, c] of [[h - .28, .8], [h - .02, 1.05]]) w.barre(M, up(a, y), up(b, y), .06, shade(GAL, c), .13); w.barre(M, up(a, h - .15), up(b, h - .15), .03, shade(GAL, .7), .16); poteaux(w, M, a, b, h, 2.5, 0, shade(GAL, .75)); }
function poteaux(w, M, a, b, h, pas, incl, c = [.42, .41, .38]) { const n = Math.max(1, Math.round(dist(a, b) / pas)); for (let i = 0; i < n; i++) { const p = mix(a, b, i / n); w.barre(M, up(p, -.2), up(p, h + (incl ? .1 : 0)), incl ? .14 : .07, c); if (incl) w.barre(M, up(p, h + .05), dec(p, nor(a, b, -.42), h + .55), .1, c); } }
// glissière métallique double onde, suivant l'axe
export function glissiere(w, ctx, x, y, sg) {
  const V = ctx.B.metal, pr = [[.0, .44], [.055, .50], [.0, .565], [.0, .60], [.055, .665], [.0, .73]];
  for (let i = 0; i < 5; i++) { const a = pr[i], b = pr[i + 1], c = shade(GAL, [.72, 1.06, .5, .8, 1.12][i]); band(V, ctx.rows, (r) => (x(r) === null ? null : [x(r) + sg * a[0], y(r) + a[1]]), (r) => (x(r) === null ? null : [x(r) + sg * b[0], y(r) + b[1]]), c, 4, 1); }
  for (let s = ctx.s0; s < ctx.s1; s += 4) { const r = w.rangee(s); if (x(r) === null) continue; boxAt(V, r, x(r) - sg * .1, y(r) - .15, .1, .85, .08, shade(GAL, .7)); }
}

// ---------- ponts ----------
export function pontsSud(w, ctx) {
  const { B } = ctx, inn = (s) => s >= ctx.s0 && s < ctx.s1;
  if (inn(5461)) { // avenue au-dessus de la M7 : dalle de béton, deux files de poteaux
    const a = w.rangee(5452), b = w.rangee(5470), y1 = 5.85, y0 = 4.75, c = [.62, .60, .56]; w.dalle(B.mur, a, b, -58, 41, y0, y1, c, [.17, .165, .155]);
    for (const [r, e] of [[a, -.12], [b, .12]]) { const q = w.rangee(r.s + e); boxAt(B.muret, q, -8.5, y1 - .1, 99, .42, .3, BET2, 5); for (const y of [.55, .8, 1.05]) boxAt(B.metal, q, -8.5, y1 + y, 99, .05, .05, ACIER); for (let l = -58; l < 41; l += 1.6) boxAt(B.metal, q, l, y1 + .3, .06, .78, .06, ACIER); }
    for (const l of [-24.5, -2.1, 16.4]) for (const s of [5455, 5461, 5467]) { const r = w.rangee(s); boxAt(B.mur, r, l, r.h - .6, .8, y0 - r.h + .6, .9, [.66, .64, .60], 6); }
    for (const l of [-30, 25]) { const y = w.rangee(5461).h; boxAt(B.mur, w.rangee(5461), l, y - 1, 1.2, y0 - y + 1.4, 18, [.58, .56, .52], 6); }
    const r = w.rangee(5475), c2 = rgb(0x9a9890); boxAt(B.metal, r, 20.5, y1 - 6.4, .16, 14.6, .16, c2); w.barre(B.metal, P(r, 20.5, y1 + 8.1), P(r, 18.8, y1 + 8.4), .08, c2);
  }
  if (inn(6505)) { // pont biais de l'A450 : poutres d'acier vert-bleu, corniche de béton à redans, piles rondes
    const y1 = 7.25, y0 = 5.55, V = B.metal, tl = [.10, .20, .205], D = (l) => l * .21, bo = (l, s) => P(w.rangee(s + D(l)), l, 0), T0 = 6492.5, T1 = 6517.5, A = -44, Z = 40;
    const pn = (l, s, y) => { const q = bo(l, s); return [q[0], y, q[2]]; }, F = (BB, p, c, u, v) => BB.quad(BB.v(...p[0], 0, 0, c), BB.v(...p[1], u, 0, c), BB.v(...p[2], u, v, c), BB.v(...p[3], 0, v, c));
    for (const s of [T0 + .5, T0 + 9.5, T1 - 9.5, T1 - .5]) F(V, [pn(A, s, y0), pn(Z, s, y0), pn(Z, s, y1 - .25), pn(A, s, y1 - .25)], tl, 1, 1);
    F(B.concrete, [pn(A, T0, y0 + .35), pn(Z, T0, y0 + .35), pn(Z, T1, y0 + .35), pn(A, T1, y0 + .35)], [.075, .08, .08], 1, 1); F(B.mur, [pn(A, T0, y1), pn(Z, T0, y1), pn(Z, T1, y1), pn(A, T1, y1)], [.5, .5, .48], 8, 4);
    for (const [s, e] of [[T0, -1], [T1, 1]]) { F(B.muret, [pn(A, s + e * .25, y1 - .75), pn(Z, s + e * .25, y1 - .75), pn(Z, s + e * .25, y1 + .15), pn(A, s + e * .25, y1 + .15)], BET, 16, .5); for (let l = A; l < Z; l += .62) { const q = w.rangee(s + e * .33 + D(l)); boxAt(B.concrete, q, l, y1 - .75, .16, .9, .12, [.34, .33, .30]); } for (const y of [.45, .75, 1.05]) w.barre(V, pn(A, s, y1 + y), pn(Z, s, y1 + y), .07, VERT); for (let l = A; l < Z; l += 2.5) boxAt(V, w.rangee(s + D(l)), l, y1, .1, 1.08, .1, VERT); }
    for (const l of [-21.5, -1.4, 17.5]) for (const s of [6496, 6501.5, 6508.5, 6514]) { const r = w.rangee(s + D(l)); boxAt(B.concrete, r, l, r.h - .8, 1.0, y0 - r.h + .8, 1.0, [.40, .39, .37], 1, .4); }
  }
}

// ---------- portiques et panneaux ----------
export function portiquesSud(w, ctx) {
  const { B } = ctx, T = w.T, inn = (s) => s >= ctx.s0 && s < ctx.s1, SR = (s) => lyTab('SR', s) + 1.98, gr = rgb(0xb4b9bb), cl = rgb(0xc9c7bf);
  const pile = (q, x, y, L, larg) => { for (const o of L) { const t = ligneLyon(T, { w: larg, ...o }); w.plaque(ctx, w.rangee(q), x, y + t.h / 2, t.tex, t.w, t.h, false, .05); y += t.h + .05; } return y; };
  const mat = (s, l, h, bras, c = cl) => { const r = w.rangee(s), y = r.h; boxAt(B.metal, r, l, y - .3, .46, h + .3, .46, c); boxAt(B.metal, r, l + bras / 2, y + h - .5, Math.abs(bras), .5, .5, c); return r; };
  if (inn(4087)) { const l = 16.0, r = mat(4087, l, 6.9, -4.6, gr); pile(4086.6, l - 4.0, r.h + 5.9, [{ t: ['OULLINS', '-LA SAULAIE'], g: 1, h: 1.05 }, { num: '3', fl: 1, h: .9 }], 3.0); }
  if (inn(4268)) { const e = ecranEteint(T, 6.2, 2.3, 1); w.portique(ctx, 4268, -.05, 14.2, { tube: true, h: 5.9, c: gr }); const r = w.rangee(4268); boxAt(B.metal, w.rangee(4267.8), 4.9, r.h + 5.6, 6.3, 2.4, .7, rgb(0x10151d)); w.plaque(ctx, w.rangee(4267.35), 4.9, r.h + 6.8, e.tex, e.w, e.h); pile(4267.6, 10.2, r.h + 5.6, [{ t: ['PIERRE-BÉNITE', 'LES LÔNES'], g: 1, h: 1.05 }, { num: '4', dist: '750 m', h: .8 }], 3.3); }
  const los = (s, barre) => { if (!inn(s)) return; const r = mat(s, -.62, 7.0, 3.4), e = ecranLosange(T); w.plaque(ctx, w.rangee(s - .4), 2.7, r.h + 7.2, e.tex, e.w, e.h, false, .3); if (barre) { boxAt(B.metal, w.rangee(s), 1.0, r.h + 6.2, 3.2, 1.1, .5, shade(cl, .8)); } };
  los(4679); los(5770, 1);
  // vus de dos (sens Marseille → Lyon)
  if (inn(4790)) { const r = w.rangee(4790); boxAt(B.metal, r, -.7, r.h - .2, .5, 7.4, .5, cl); boxAt(B.metal, r, -3.6, r.h + 6.4, 6, .5, .5, cl); w.portique(ctx, 4790, -6.6, -.7, { tube: true, h: 5.4, c: cl, dos: [[-4.4, 4.6, 1.5, 6.1]] }); }
  if (inn(4903)) w.portique(ctx, 4903, -6.4, -.7, { tube: true, h: 5.6, c: cl, dos: [[-4.6, 3.2, 2.0, 5.6]] });
  if (inn(5533)) w.portique(ctx, 5533, lyTab('NO', 5533) - 1.8, -2.3, { tube: true, h: 6.0, c: gr, dos: [[-13.8, 3.2, 2.9, 5.8], [-9.2, 4.4, 2.3, 5.8], [-5.0, 3.4, 2.3, 5.8]] });
  if (inn(5634)) w.portique(ctx, 5634, -7.2, -2.2, { tube: true, h: 5.8, c: cl, dos: [[-5.4, 1.7, 2.0, 5.5]] });
  if (inn(6647)) w.portique(ctx, 6647, lyTab('NO', 6647) - 1.8, -1.6, { tube: true, h: 6.0, c: gr, dos: [[-11.6, 5.2, 2.7, 5.6], [-6, 4.2, 2.3, 5.6]] });
  // portique de séparation A7 / A450
  if (inn(5903)) { const q = 5902.6; w.portique(ctx, 5903, -.75, SR(5903) + 1.5, { tube: true, h: 6.3, c: rgb(0xd2d5d6) }); const r = w.rangee(5903), y = r.h + 5.5; let z = pile(q, 3.5, y, [{ fond: 'bleu', t: ['↓        1300 m        ↓'.replace(/↓/g, ' '), ], h: .62, droit: 0 }, { fond: 'bleu', t: ['MARSEILLE', 'ST ÉTIENNE'], h: 1.25 }], 4.5); { const t = cartouche(T, 'A7', 'rouge'); w.plaque(ctx, w.rangee(q), 3.5, z + .28, t.tex, t.w, t.h); } fleches(w, ctx, q, [2.1, 4.9], y + .34);
    pile(q, 7.95, y, [{ t: ['ST FONS  1300 m'], h: .62 }, { num: '5', h: .62 }, { t: ['Périphérique'], h: .72 }], 4.2); pile(q, 12.3, y, [{ fond: 'bleu', t: ['HÔPITAUX SUD'], h: .62 }, { fond: 'bleu', t: ['PIERRE-BÉNITE', '-CENTRE', 'BRIGNAIS'], g: 1, h: 1.55 }, { fond: 'bleu', num: 'A450', fl: 1, h: .95 }], 4.2); }
  // panneaux au sol
  const sol = (s, l, L, larg, h0 = 2.6, un) => { if (!inn(s)) return; const r = w.rangee(s), y = Math.min(r.h, r.gR) - .2; const e = pile(s - .12, l, y + h0, L, larg); for (const x of un ? [0] : [-larg * .33, larg * .33]) boxAt(B.metal, r, l + x, y - .3, un ? .34 : .12, e - y, un ? .34 : .12, rgb(un ? 0xd6d9da : 0x8f9598)); };
  sol(5334.5, 17.3, [{ fond: 'bleu', t: ['HÔPITAUX SUD'], h: .72 }, { t: ['ST GENIS LAVAL', 'IRIGNY', 'LA MOUCHE', 'YVOURS'], g: 1, h: 2.1 }], 4.2, 4.6, 1);
  sol(5443, 16.9, [{ fond: 'bleu', t: ['BRIGNAIS', 'HÔPITAUX SUD', 'PIERRE BÉNITE'], g: 1, h: 1.9 }, { fond: 'bleu', num: 'A450', dist: '500 m', h: .85 }], 4.0, 2.0);
  sol(6469, 17.1, [{ fond: 'bleu', t: ['MARSEILLE', 'Périphérique', 'ST FONS   800 m'], g: 1, h: 2.6 }], 4.2, 4.4, 1);
  // disques
  const pot = (s, lat, l) => { if (!inn(s)) return; const r = w.rangee(s), y0 = r.h; let y = y0 + 2.1; for (const t of l) { const k = t.k || 1; w.plaque(ctx, w.rangee(s - .1), lat, y + t.h * k / 2, t.tex, t.w * k, t.h * k, false, .04); y += t.h * k + .08; } boxAt(B.metal, r, lat, y0 - .3, .09, y - y0 + .3, .09, rgb(0x8f9598)); };
  const d70 = { ...disque(T, '70'), k: 1.2 }, dep = { ...disque(T, 'dep'), k: 1.1 }, d50 = { ...disque(T, '50'), k: 1.15 }, m35 = mention(T, '3,5 t');
  pot(3480, 0, [d70]); pot(3950, 0, [d70, m35, dep]); if (inn(4100)) pot(4100, 17.3, [d50]); if (inn(4172)) pot(4172, 20.4, [d50]); pot(4696, 0, [d70, dep]); pot(4700, SR(4700) + .3, [d70, dep]); pot(5180, -1.0, [d70]); pot(5700, SR(5700) + .4, [d70]); pot(6318, 22.6, [d70]); pot(6290, -1.2, [d70, dep]);
  // chevrons bleus de la courbe de sortie d'Oullins
  if (inn(4226)) { const r = w.rangee(4226), y = r.h; for (const e of [0]) { boxAt(B.metal, r, 20.6, y + .8, 4.2, .95, .06, rgb(0x1a55a8)); for (let i = 0; i < 4; i++) for (const s of [-1, 1]) for (let k = 0; k < 4; k++) boxAt(B.metal, w.rangee(4225.94), 19.1 + i * 1.02 + k * .1, y + 1.27 + s * (.36 - k * .1) - .05, .2, .11, .03, rgb(0xf2f3f0)); for (const x of [-1.7, 1.7]) boxAt(B.metal, r, 20.6 + x, y - .4, .09, 1.5, .09, rgb(0x8f9598)); void e; } }
}
function fleches(w, ctx, q, X, y) { const c = rgb(0xf4f5f2), r = w.rangee(q - .09); for (const x of X) { boxAt(ctx.B.metal, r, x, y - .02, .12, .24, .015, c); for (let k = 0; k < 5; k++) boxAt(ctx.B.metal, r, x, y - .24 + k * .045, .06 + k * .085, .05, .015, c); } }

// mâts du terre-plein (positions relevées) : [abscisse, latéral, hauteur, crosses]
export const LAMPES_SUD = [3334, 3419, 3504, 3589, 3674, 3724, 3809, 3894, 3979, 4064, 4149, 4217, 4285, 4353, 4421, 4489, 4557, 4604, 4738, 4806, 4874, 4942, 5010].map((s) => [s, 0, 13.4, 2]).concat([[4094, 3], [4122, 3], [4151, 3], [4180, 3], [4364, 3], [4416, 3], [4468, 3], [4580, 3], [5628, 3], [5700, 3], [5800, 3], [6452, 3]].map(([s]) => [s, 1, 10, 1]));

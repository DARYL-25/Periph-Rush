// ============================================================
// Périph' Rush — Lyon : tranchée couverte → porte de la Soie → Cusset → Croix-Luizet (s 17900 → 21000)
//  boulevard Laurent-Bonnevay (D383) d'après photos de rue (Panoramax / IGN, Licence Ouverte, août 2026) et orthophoto 5 cm
// ============================================================
import { rgb, shade, P, band, boxAt } from './geo.js';
import { lyTab, faceA } from './lyon-track.js';
import { LC_MURS } from './lyon-soie-data.js';
import { disque, cartouche, plaque71 as pl } from './lyon-panneaux.js';
import { segments } from './lyon-sud.js';
import { musoir } from './lyon-est.js';

const BET = [.86, .78, .68], CL = rgb(0xc9c7bf), GR = rgb(0xb4b9bb), GALV = rgb(0xd2d5d6), PI = Math.PI;
const dans = (s, ...L) => L.some(([a, b]) => s >= a && s <= b);
export const SOIE0 = 17900;
const BL = (s) => lyTab('BL', s), BR = (s) => lyTab('BR', s);

export function bordsSoie(w, ctx) {
  const { rows, B, s0, s1 } = ctx, hh = (r) => r.h, hN = (r) => r.hN, no = (r) => r.NO - 1.75;
  const g = (r) => BL(r.s); w.dba(ctx, rows, g, hh, -1, .84); w.ouies(ctx, g, hh, -1);
  w.dba(ctx, rows, (r) => (faceA(r.s) ? r.NI + .62 : null), hN, 1, .84);
  // terre-plein en terre sèche entre les deux murets
  band(B.muret, rows, (r) => (r.NI > -3.4 ? [Math.min(-.1, r.NI + 1.0), r.hN + .8] : null), (r) => (r.NI > -3.4 ? [.2, r.h + .8] : null), [.60, .52, .40], 3, 1.2);
  w.dba(ctx, rows, (r) => (dans(r.s, [18600, 18760], [19565, 20075], [20095, 20435]) ? no(r) : null), hN, -1, .86);
  // rive droite
  const d = (r) => (dans(r.s, [18770, 19110], [19184, 19360], [19445, 20762], [20770, 21000]) ? BR(r.s) : null); w.dba(ctx, rows, d, hh, 1); w.ouies(ctx, d, hh, 1);
  segments(w, ctx, LC_MURS);
  for (const [s, l] of [[18206, 14.6], [18767, 13.6], [19440, 14.6], [20767, 12.7]]) if (s >= s0 && s < s1) musoir(w, B, s, l);
}

// ---------- éclairage : grands mâts à couronne, puis candélabres du terre-plein ----------
const COUR = [18227, 18365, 18504, 18630, 18759, 18881, 19013, 19147, 19273], MATS = [19422, 19498, 19574, 19660, 19752, 19846, 19932, 20022, 20112, 20202, 20290, 20380, 20472, 20562, 20651, 20741, 20828, 20918, 20990];
export function lampesSoie(w, ctx, pts) {
  const { B } = ctx, c = rgb(0xa9b0b2), inn = (s) => s >= ctx.s0 && s < ctx.s1;
  for (const s of COUR) if (inn(s)) { const r = w.rangee(s), l = -.9, H = 26; boxAt(B.concrete, r, l, r.h - .2, 1.5, 1.0, 1.5, [.6, .56, .5]);
    for (let k = 0; k < 5; k++) boxAt(B.metal, r, l, r.h + H * k / 5, .46 - k * .065, H / 5 + .02, .46 - k * .065, c);
    for (let k = 0; k < 8; k++) { const a = k * PI / 4, x = Math.cos(a), z = Math.sin(a), b = (a + PI / 4), q = w.rangee(s + z * 1.5), q2 = w.rangee(s + Math.sin(b) * 1.5); w.barre(B.metal, P(q, l + x * 1.5, r.h + H), P(q2, l + Math.cos(b) * 1.5, r.h + H), .05, c); if (k % 2) w.barre(B.metal, P(r, l, r.h + H), P(q, l + x * 1.5, r.h + H), .05, c); boxAt(B.metal, w.rangee(s + z * 1.75), l + x * 1.75, r.h + H - .32, .5, .34, .5, rgb(0x6f7476)); }
    for (const e of [-3, 3]) pts.push(...P(r, l + e, r.h + H - .4)); }
  for (const s of MATS) if (inn(s)) { const r = w.rangee(s), l = -.75, H = 12.5; for (let k = 0; k < 3; k++) boxAt(B.metal, r, l, r.h + H * k / 3, .24 - k * .045, H / 3 + .02, .24 - k * .045, c); for (const e of [-1, 1]) { w.barre(B.metal, P(r, l, r.h + H - .1), P(r, l + e * 1.7, r.h + H + .25), .08, c); boxAt(B.metal, r, l + e * 2.0, r.h + H + .18, .8, .12, .32, rgb(0x777a7a)); pts.push(...P(r, l + e * 2, r.h + H + .1)); } }
}

// ---------- portiques et panneaux ----------
export function portiquesSoie(w, ctx) {
  const { B } = ctx, T = w.T, inn = (s) => s >= ctx.s0 && s < ctx.s1, bas = PI, obl = PI * .75;
  const pose = (q, x, y, L) => { for (const t of L) { w.plaque(ctx, w.rangee(q), x, y + t.h / 2, t.tex, t.w, t.h, false, .05); y += t.h + .06; } return y; };
  const potence = (s, l, h, bras, c = GALV) => { const r = w.rangee(s); boxAt(B.metal, r, l, r.h - .5, .46, h + .5, .46, c); boxAt(B.metal, r, l + bras / 2, r.h + h - .5, Math.abs(bras), .46, .46, c); return r; };
  const bonn = () => pl(T, { w: 3.1, h: .58, t: [['Bd L. Bonnevay', .62, .3, .2, 'g', 1]], pic: [['anneau', .33, .29, .34]] });
  const vert = (W) => pl(T, { w: W, h: 1.2, fond: 'vert', t: [['PARIS', W / 2 - .3, .37, .3, 'g'], ['GENÈVE', W / 2 - .3, .84, .3, 'g']], pic: [['aut', W / 2 - .9, .6, .84]] });
  const lig = (W, t, o = {}) => pl(T, { w: W, h: o.h || .62, t: Array.isArray(t) ? t : [[t, o.g ? .22 : W / 2, .32, o.c || .22, o.g ? 'g' : 'c', o.it ? 1 : 0]], pic: o.pic || [], num: o.num, fl: o.fl || [], fond: o.fond });
  // Cusset
  if (inn(18445)) { w.portique(ctx, 18445, -.8, 20.4, { tube: true, h: 6.6, c: CL }); const r = w.rangee(18445), q = 18444.6, y = r.h + 5.5;
    pose(q, 5.9, y, [pl(T, { w: 8, h: 1.5, t: [['porte de Croix-Luizet', 4, .33, .25, 'c', 1]], fl: [[1.1, 1.0, .58, bas], [4, 1.06, .54, bas], [6.9, 1.0, .58, bas]] }), lig(8, 'LYON-CENTRE'), vert(8), bonn()]);
    pose(q, 13.3, y, [pl(T, { w: 4.2, h: 1.5, t: [['porte de Cusset', 2.1, .33, .23, 'c', 1], ['250 m', 3.95, 1.08, .18, 'd', 1]], num: ['8', .15, 1.02, .44], fl: [[2.1, 1.0, .58, bas]] }), lig(4.2, [['VILLEURBANNE', .2, .34, .24, 'g'], ['-CUSSET', .2, .78, .2, 'g']], { h: 1.06 }), lig(4.2, 'VAULX-EN-VELIN', { c: .25, g: 1 })]); }
  if (inn(18680)) { const r = potence(18680, 18.2, 7.0, -7.6, CL); pose(18679.6, 13.2, r.h + 5.3, [pl(T, { w: 4.4, h: 1.15, t: [['porte de Cusset', .2, .84, .23, 'g', 1]], num: ['8', .15, .36, .44], fl: [[3.7, .5, .66, obl]] }), lig(4.4, [['VILLEURBANNE', .2, .34, .24, 'g'], ['-CUSSET', .2, .78, .2, 'g']], { h: 1.06 }), lig(4.4, 'VAULX-EN-VELIN', { c: .26, g: 1 })]); }
  if (inn(18904)) { const r = potence(18904, 14.55, 6.5, 9.4, CL), y = r.h + 5.1; pose(18903.6, 18.4, y, [pl(T, { w: 3.5, h: .95, t: [['300 m', 3.3, .72, .16, 'd', 1]], fl: [[1.75, .48, .62, bas]] }), lig(3.5, [['VILLEURBANNE', .2, .34, .25, 'g'], ['-CUSSET', .2, .78, .19, 'g'], ['-GRATTE-CIEL', .2, 1.16, .19, 'g']], { h: 1.42 })]);
    pose(18903.6, 22.1, y, [pl(T, { w: 3.6, h: .95, t: [['300 m', 3.4, .72, .16, 'd', 1]], fl: [[1.8, .48, .66, obl]] }), lig(3.6, [['VAULX-EN-VELIN', .2, .34, .23, 'g'], ['VILLEURBANNE', .2, .78, .23, 'g'], ['-ST-JEAN', .2, 1.18, .19, 'g']], { h: 1.42 })]); }
  // panneaux jaunes posés sur la passerelle
  if (inn(19198)) { const r = w.rangee(19198), y = r.h + 11.1; for (const [l, W, t] of [[17.6, 3.6, [['VILLEURBANNE', .2, .32, .24, 'g'], ['-CUSSET', .2, .72, .18, 'g'], ['-GRATTE-CIEL', .2, 1.06, .18, 'g']]], [25.0, 3.6, [['VAULX-EN-VELIN', .2, .32, .23, 'g'], ['VILLEURBANNE', .2, .72, .22, 'g'], ['-ST-JEAN', .2, 1.08, .18, 'g']]]]) { const t2 = pl(T, { w: W, h: 1.75, fond: 'jaune', t, fl: [[W - .5, 1.34, .46, bas]] }); w.plaque(ctx, w.rangee(19197.4 - (l - 17.6) * .3), l, y - (l > 20 ? -.35 : 0), t2.tex, t2.w, t2.h, false, .05); } }
  if (inn(19192)) { const r = w.rangee(19192); boxAt(B.metal, r, 15.9, r.h + 2.4, .22, 3.4, .22, GR); const D0 = disque(T, 'pl') || disque(T, '70'), t = pl(T, { w: 1.8, h: 1.1, t: [['SAUF', .9, .24, .16, 'c'], ['DESSERTE LOCALE', .9, .5, .15, 'c'], ['DE 9 h À 16 h', .9, .74, .14, 'c'], ['ET DE 20 h À 7 h', .9, .96, .14, 'c']] }); w.plaque(ctx, w.rangee(19191.8), 15.9, r.h + 5.3, t.tex, t.w, t.h, false, 0); w.plaque(ctx, w.rangee(19191.8), 15.9, r.h + 6.8, D0.tex, D0.w * 1.7, D0.h * 1.7, false, 0); }
  // Croix-Luizet, A42
  if (inn(19968)) { w.portique(ctx, 19968, -.8, 16.6, { tube: true, h: 6.4, c: CL }); const r = w.rangee(19968); boxAt(B.metal, r, 5.2, r.h + 5.3, 6.6, 2.3, .5, rgb(0x1b1d1f)); }
  if (inn(19950)) { const r = w.rangee(19950), l = 18.6; for (const e of [-1.2, 1.2]) boxAt(B.metal, r, l + e, r.h - .6, .14, 3.4, .14, GALV); const t = pl(T, { w: 3.9, h: 4.8, t: [['porte de', 1.7, 2.95, .2, 'g', 1], ['Croix-Luizet', 1.7, 3.27, .2, 'g', 1], ['1 000 m', 1.95, 4.5, .22, 'c', 1]], num: ['6', 1.15, 2.9, .4], fl: [[.75, 2.1, 1.7, 0]] }), b = pl(T, { w: 2.3, h: 1.25, fond: 'bleu', t: [['GENÈVE', .2, .4, .28, 'g'], ['Rocade Est', .2, .86, .25, 'g', 1]] }), a = cartouche(T, 'A42', 'rouge'); w.plaque(ctx, r, l, r.h + 5.1, t.tex, t.w, t.h, false, .05); w.plaque(ctx, w.rangee(19949.9), l + .5, r.h + 6.1, b.tex, b.w, b.h, false, .07); w.plaque(ctx, w.rangee(19949.9), l + .2, r.h + 7.05, a.tex, a.w * .8, a.h * .8, false, .07); }
  if (inn(20385)) { const r = w.rangee(20385), l = 17.8; for (const e of [-1.2, 1.2]) boxAt(B.metal, r, l + e, r.h - .6, .12, 2.6, .12, GALV); pose(20384.8, l, r.h + 1.9, [pl(T, { w: 3.7, h: 1.2, fond: 'bleu', t: [['suivre :', .25, .4, .25, 'g', 1], ['GENÈVE', .25, .86, .28, 'g']] }), pl(T, { w: 3.7, h: 1.6, fond: 'bleu', t: [['VAULX-EN-VELIN', .25, .4, .28, 'g'], ['Parc de', .25, .84, .25, 'g', 1], ['Miribel-Jonage', .25, 1.25, .25, 'g', 1]] })]); }
  const paris = (W, m) => [pl(T, { w: W, h: 1.35, t: [['porte de La Doua', W / 2, .33, .23, 'c', 1], [m, W - .25, 1.0, .18, 'd', 1]], fl: [[W * .3, .92, .56, bas], [W * .62, .92, .56, bas]] }), lig(W, 'LYON-CENTRE', { fond: 'vert', c: .25 }), lig(W, 'ROANNE', { fond: 'vert', c: .27, h: .7 }), pl(T, { w: W, h: 1.15, fond: 'vert', t: [['PARIS', W / 2 - .2, .38, .3, 'g'], ['(péage)', W / 2 - .2, .84, .22, 'g', 1]], pic: [['aut', W / 2 - .85, .57, .8]] }), pl(T, { w: 2.9, h: .56, t: [['Périphérique', .62, .3, .21, 'g', 1]], pic: [['anneau', .33, .28, .34]] })];
  const gen = (W, m, a) => [pl(T, { w: W, h: 1.5, fond: 'bleu', t: [['Rocade Est', W / 2, .34, .26, 'c', 1], ...(m ? [[m, W - .2, 1.16, .2, 'd', 1]] : [])], fl: a === 2 ? [[W * .2, 1.0, .58, obl], [W * .8, 1.0, .58, obl]] : [[W * .5, 1.0, .6, a ? obl : bas]] }), lig(W, 'GENÈVE', { fond: 'bleu', c: .28, h: .72 }), pl(T, { w: W, h: 1.1, fond: 'bleu', t: [['VILLEFRANCHE', W / 2, .36, .27, 'c'], ['par R.N.', W / 2, .8, .22, 'c', 1]] }), cartouche(T, 'A42', 'rouge')];
  if (inn(20640)) { w.portique(ctx, 20640, -.7, 17.2, { tube: true, h: 6.6, c: GALV }); const r = w.rangee(20640), y = r.h + 5.5, q = 20639.6; pose(q, 3.9, y, paris(4.6, '650 m')); pose(q, 9.0, y, gen(4.2, '650 m', 0)); pose(q, 13.6, y, [lig(3.9, 'porte de Croix-Luizet', { it: 1, c: .22, h: .56 }), pl(T, { w: 3.9, h: 1.0, num: ['6', .2, .5, .5], fl: [[3.1, .5, .7, obl]] })]); }
  if (inn(20841)) { w.portique(ctx, 20841, -.7, 22.4, { tube: true, h: 6.6, c: GALV }); const r = w.rangee(20841), y = r.h + 5.5, q = 20840.6; boxAt(B.metal, r, 13.0, r.h - .3, .4, 6.8, .4, GALV); pose(q, 4.0, y, paris(4.8, '200 m')); pose(q, 9.4, y, gen(4.4, '200 m', 1)); }
  // sens opposé, vus de dos
  const bras = (s, a, c, W, H) => { if (!inn(s)) return; const r = w.rangee(s), b = c + W / 2, y = r.hN; boxAt(B.metal, r, a, y - .5, .4, 7.4, .4, GR); boxAt(B.metal, r, (a + b) / 2, y + 6.5, b - a, .34, .34, GR); boxAt(B.metal, r, c, y + 5.7, W, H, .1, rgb(0x9aa0a3)); };
  const dos = (s, a, b, L) => { if (inn(s)) w.portique(ctx, s, a, b, { tube: true, h: 6.3, c: GR, dos: L }); };
  bras(18842, -30, -27, 4.2, 2.6); dos(18945, -21.4, -.9, [[-16.4, 4.4, 2.6, 5.8], [-7, 7.8, 3.4, 5.8]]); bras(19175, -20.6, -15.4, 4.4, 2.6); bras(19558, -18.4, -14, 4, 2.4); bras(19833, -18.6, -16, 3.4, 2.2);
  const pot = (s, l, L, h = 2.1) => { if (!inn(s)) return; const r = w.rangee(s), y1 = r.h; let y = y1 + h; for (const t of L) { const k = t.k || 1; w.plaque(ctx, w.rangee(s - .1), l, y + t.h * k / 2, t.tex, t.w * k, t.h * k, false, 0); y += t.h * k + .08; } boxAt(B.metal, r, l, y1 - .3, .09, y - y1 + .3, .09, rgb(0x8f9598)); };
  const D = (v) => ({ ...disque(T, v), k: 1.15 }), d50 = D('50'), d70 = D('70'), dep = D('dep'), ced = { ...disque(T, 'cedez'), k: 1.1 };
  pot(18300, 23.6, [dep], 2); pot(18278, 25.8, [ced], 2); pot(18785, 25.2, [d50], 2); pot(19500, 28.2, [ced], 2); pot(19452, 28.6, [ced], 2); pot(19935, 17.2, [d70], 2.2); pot(20618, 16.9, [d70], 2.2); pot(20800, 22.4, [d50], 2);
}

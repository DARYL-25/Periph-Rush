// ============================================================
// Périph' Rush — Lyon : pont autoroutier du Rhône → échangeur → Saint-Fons → D383 → Gerland (s 6700 → 10800)
//  murets, garde-corps, ponts, portiques et panneaux d'après photos (Panoramax, Licence Ouverte) et orthophoto 5 cm
// ============================================================
import { rgb, shade, P, band, boxAt } from './geo.js';
import { clamp, lerp } from './utils.js';
import { lyTab, faceA } from './lyon-track.js';
import { LE_MURS } from './lyon-est-data.js';
import { disque, cartouche, plaque71 as pl, carre, losange, interdit, chevronBleu, triangleVirage } from './lyon-panneaux.js';
import { glissiere, segments } from './lyon-sud.js';

const BET = [.92, .86, .78], BET2 = [1.12, 1.07, 1.0], ACIER = rgb(0x9aa0a1), BLEU = rgb(0x6fa3bb), W1 = [1, 1, 1], MAT = rgb(0x9a9084), CL = rgb(0xc9c7bf), GR = rgb(0xb4b9bb), PI = Math.PI;
const dans = (s, ...L) => L.some(([a, b]) => s >= a && s <= b);
export const EST0 = 6700;
const BL = (s) => lyTab('BL', s), BR = (s) => lyTab('BR', s);
const interp = (L, s) => { if (s < L[0][0] || s > L[L.length - 1][0]) return null; let i = 0; while (i < L.length - 2 && L[i + 1][0] < s) i++; const a = L[i], b = L[i + 1]; return lerp(a[1], b[1], (s - a[0]) / (b[0] - a[0])); };
// rive extérieure de la chaussée d'en face
const LN = [[[7955, -13.9], [8000, -14.3], [8270, -14.4], [8330, -17], [8400, -17.4]], [[8520, -15.4], [8560, -17.6], [8605, -17.6], [8640, -15], [8790, -15.3]], [[8850, -17.4], [8900, -16.4], [8940, -14.6], [9112, -14.3]], [[9185, -16.8], [9440, -16.8]], [[9505, -15.2], [9650, -15.6], [9810, -17.4]], [[10170, -20.2], [10245, -19.6], [10480, -18.6], [10800, -18.4]]];
const ln = (s) => { for (const L of LN) { const v = interp(L, s); if (v !== null) return v; } return null; };
const pont = (s) => dans(s, [6716, 7246]);

export function bordsEst(w, ctx) {
  const { rows, B, s0, s1 } = ctx, hh = (r) => r.h, hN = (r) => r.hN;
  // rive gauche de notre chaussée : muret, ouvert là où une bretelle se détache ou arrive
  const g = (r) => (dans(r.s, [6700, 7330], [7375, 7560], [7645, 7666], [7726, 7880], [7889, 9980], [9995, 10800]) ? Math.max(-24, BL(r.s)) : null);
  w.dba(ctx, rows, g, hh, -1, .84); w.ouies(ctx, g, hh, -1);
  glissiere(w, ctx, (r) => (dans(r.s, [7560, 7635]) ? .5 : null), hh, 1);
  // chaussée d'en face : muret du terre-plein et rive extérieure
  const n = (r) => (faceA(r.s) ? r.NI + .62 : null); w.dba(ctx, rows, n, hN, 1, .84);
  const no = (r) => (pont(r.s) || r.s < 7250 ? r.NO - 1.9 : dans(r.s, [7405, 7555]) ? r.NO - 1.9 : dans(r.s, [10100, 10160]) ? r.NO - 1.6 : null); w.dba(ctx, rows, no, hN, -1, .86);
  w.dba(ctx, rows, (r) => (dans(r.s, [7955, 8290], [8850, 9112], [9185, 9440], [10170, 10800]) ? ln(r.s) : null), hN, -1, .86); glissiere(w, ctx, (r) => (dans(r.s, [8295, 8400], [8520, 8790], [9505, 9810]) ? ln(r.s) : null), hN, 1);
  // dalle de terre-plein entre les deux murets rapprochés
  band(B.muret, rows, (r) => (faceA(r.s) && r.NI > -2.9 && r.s > 7955 ? [Math.min(-.1, r.NI + 1.0), r.hN + .8] : null), (r) => (faceA(r.s) && r.NI > -2.9 && r.s > 7955 ? [.2, r.h + .8] : null), shade(BET, .8), 5, 1.7);
  if (s0 <= 10104 && s1 > 10104) { const r = w.rangee(10104); boxAt(B.muret, r, -.75, r.h - .3, 2.9, r.hN + 1.1 - r.h, .3, BET, 5); }
  // rive droite
  const d = (r) => (dans(r.s, [6700, 7388], [7645, 7718], [7726, 7754], [7768, 8344], [8600, 8806], [8905, 9320], [9545, 9660], [10243, 10765], [10790, 10800]) ? BR(r.s) : null); w.dba(ctx, rows, d, hh, 1); w.ouies(ctx, d, hh, 1);
  glissiere(w, ctx, (r) => (dans(r.s, [7385, 7494], [7553, 7560], [8486, 8602], [8836, 8908], [9470, 9548], [9683, 10212]) ? BR(r.s) + .12 : null), hh, -1); w.dba(ctx, rows, (r) => (dans(r.s, [7494, 7556]) ? BR(r.s) + .1 : null), hh, 1, .8);
  // passages de rue fermés à la circulation dans le jeu : séparateurs rouges et blancs
  for (const [a, b, l] of [[7634, 7645, .3], [7668, 7690, .3], [7718, 7726, .3], [7636, 7645, 9.6], [7718, 7726, 9.7]]) for (let s = a + .5, k = 0; s < b; s += 1.05, k++) if (s >= s0 && s < s1) { const r = w.rangee(s), c = k % 2 ? rgb(0xe9e8e3) : rgb(0xc23a2e); boxAt(B.metal, r, l, r.h - .02, .42, .62, 1.0, c); boxAt(B.metal, r, l, r.h + .6, .24, .22, 1.0, shade(c, 1.05)); }
  // pont : garde-corps bleu pâle sur les quatre rives
  w.garde(ctx, (r) => dans(r.s, [6720, 7262]), (r) => BR(r.s) + .74, (r) => r.h + .28, BLEU, .98, .16, .055); w.garde(ctx, (r) => pont(r.s) && !dans(r.s, [6990, 7016]), (r) => BL(r.s) - .72, (r) => r.h + .1, BLEU, .92, .3, .05);
  w.garde(ctx, (r) => pont(r.s) && !dans(r.s, [6990, 7016]), (r) => r.NI + 1.32, (r) => r.hN + .28, BLEU, .98, .3, .05); w.garde(ctx, (r) => pont(r.s), (r) => r.NO - 2.6, (r) => r.hN + .28, BLEU, .98, .3, .05);
  // pont sur les voies ferrées : lisse d'acier au-dessus du muret
  for (const y of [1.05, 1.3]) for (let i = 0; i < rows.length - 1; i++) if (dans(rows[i].s, [10475, 10545], [10640, 10755])) w.barre(B.metal, P(rows[i], BR(rows[i].s) + .3, rows[i].h + y), P(rows[i + 1], BR(rows[i + 1].s) + .3, rows[i + 1].h + y), .06, ACIER);
  // murs, clôtures et murets des bretelles
  segments(w, ctx, LE_MURS);
  // musoirs verts
  for (const [s, l] of [[7329, -1.2], [7619, 9.4], [8483.5, 14.2], [9464, 15.6], [9983, -2.6]]) if (s >= s0 && s < s1) musoir(w, B, s, l);
  // balises de la boucle et chevrons
  const T = w.T; for (const [s, l] of [[7352, -.5], [7362, -.6], [7372, -.4], [7384, .1], [7396, 0], [7408, 0], [7420, 0], [9992, 0], [10004, 0], [10018, 0], [10032, 0], [10046, 0]]) if (s >= s0 && s < s1) { const r = w.rangee(s), t = chevronBleu(T); w.plaque(ctx, w.rangee(s - .1), l, r.h + (s < 7380 ? .75 : 1.45), t.tex, t.w, t.h, false, .04); boxAt(B.metal, r, l, r.h, .07, 1.7, .07, ACIER); }
}
export function musoir(w, B, s, l) { const r = w.rangee(s), v = rgb(0x0f7a4c), b = rgb(0xf2f3ee), y = r.h - .1; for (let k = 0; k < 12; k++) { const a = k / 12 * 6.283; boxAt(B.metal, w.rangee(s + Math.sin(a) * .55), l + Math.cos(a) * .55, y, .32, 1.3, .32, v); } boxAt(B.metal, w.rangee(s - .74), l - .24, y + .5, .26, .4, .06, b); boxAt(B.metal, w.rangee(s - .74), l + .24, y + .5, .26, .4, .06, b); }

// ---------- éclairage : mâts de béton du terre-plein reliés par un câble porteur de lanternes, mâts simples ----------
const CAT = [7924, 8008, 8089, 8157, 8223, 8290, 8360, 8431, 8498, 8583, 8668, 8753, 8838, 8923, 9001, 9086, 9155, 9222, 9306, 9391, 9476, 9560, 9629, 9714, 9799, 9862], CAT2 = [10300, 10370, 10455, 10553, 10637, 10738, 10790];
const MATS = [[7350, 13.2, 13, 1], [7392, 14.6, 13, 1], [7452, -9.8, 13, 0], [7588, -5.6, 14, 2], [7633, -9, 14, 2], [7738, -5.6, 14, 2], [7783, -2.6, 13, 2], [7818, -1.7, 13, 2], [8478, 24.5, 10, 0], [8462, 32, 10, 0], [8790, 24, 10, 0], [9530, 17.4, 12, 1], [9907, 12.4, 12, 1], [9950, -8.4, 13, 2], [10090, -1.4, 13, 2], [10125, -.7, 13, 2], [10160, -.7, 13, 2], [10210, -.7, 13, 2], [10250, -.7, 13, 2], [8963, 17.2, 9, 3], [9006, 17.4, 9, 3], [9045, 17, 9, 3], [9092, 17.4, 9, 3], [9140, 17.2, 9, 3], [9180, 17, 9, 3], [9290, 17.6, 9, 3]];
// mâts de béton d'une file L reliés par le câble porteur de lanternes ; lat(s) : position du terre-plein
export function catenaires(w, ctx, pts, L, lat) {
  const { B } = ctx, H = 15.4, inn = (s) => s >= ctx.s0 && s < ctx.s1, top = (s) => { const r = w.rangee(s); return P(r, lat(s), r.h + H - .5); };
  for (let i = 0; i < L.length; i++) {
    const s = L[i]; if (!inn(s)) continue; const r = w.rangee(s), l = lat(s); boxAt(B.concrete, r, l, r.h, .62, 5, .5, [.62, .565, .49]); boxAt(B.concrete, r, l, r.h + 5, .5, 5.2, .42, [.64, .585, .505]); boxAt(B.concrete, r, l, r.h + 10.2, .38, H - 10.2, .34, [.66, .60, .52]);
    if (i === L.length - 1) continue; const a = top(s), b = top(L[i + 1]), n = 14, at = (f) => [lerp(a[0], b[0], f), lerp(a[1], b[1], f) - 4 * 3.1 * f * (1 - f), lerp(a[2], b[2], f)], k = [.05, .05, .05];
    for (let j = 0; j < n; j++) w.barre(B.metal, at(j / n), at((j + 1) / n), .05, k);
    for (let j = 1; j < 6; j++) { const q = at(j / 6), rr = w.rangee(lerp(s, L[i + 1], j / 6)); boxAt(B.metal, rr, lat(rr.s), q[1] - .42, .34, .3, .95, [.12, .12, .125]); boxAt(B.metal, rr, lat(rr.s), q[1] - .46, .28, .05, .8, [.5, .5, .48]); pts.push(q[0], q[1] - .55, q[2]); }
  }
}
export function lampesEst(w, ctx, pts) {
  const { B } = ctx, inn = (s) => s >= ctx.s0 && s < ctx.s1, lat = (s) => (s < 9830 || s > 9900 ? -.55 : -6.3);
  catenaires(w, ctx, pts, CAT, lat); catenaires(w, ctx, pts, CAT2, lat);
  for (const [s, l, h, n] of MATS) { if (!inn(s)) continue; const r = w.rangee(s), y = (l < -5 ? r.gL : l > r.SR + 2 ? r.gR : r.h) - .3, c = n === 3 ? [.60, .53, .45] : rgb(0x9aa3a6); for (let k = 0; k < 3; k++) boxAt(n === 3 ? B.concrete : B.metal, r, l, y + h * k / 3, .2 - k * .035, h / 3 + .02, .2 - k * .035, c); for (const d of n === 2 ? [-1, 1] : [l > 4 ? -1 : 1]) { w.barre(B.metal, P(r, l, y + h - .1), P(r, l + d * 1.4, y + h + .25), .08, c); boxAt(B.metal, r, l + d * 1.7, y + h + .18, .75, .12, .3, rgb(0x777a7a)); pts.push(...P(r, l + d * 1.7, y + h + .1)); } }
}

// ---------- portiques et panneaux ----------
const D383 = (T) => { const k = cartouche(T, 'D383', 'jaune'); return k; };
export function portiquesEst(w, ctx) {
  const { B } = ctx, T = w.T, inn = (s) => s >= ctx.s0 && s < ctx.s1;
  const pose = (q, x, y, L) => { for (const t of L) { w.plaque(ctx, w.rangee(q), x, y + t.h / 2, t.tex, t.w, t.h, false, .05); y += t.h + .06; } return y; };
  const bas = PI, obl = PI * .75;
  // annonce de la bifurcation : A7 à gauche, périphérique à droite
  if (inn(7019)) { w.portique(ctx, 7019, -.75, 16.9, { tube: true, h: 6.3, c: rgb(0xd2d5d6) }); const r = w.rangee(7019), q = 7018.6, y = r.h + 5.75;
    pose(q, 4.7, y, [pl(T, { w: 4.6, h: 2.3, fond: 'bleu', t: [['MARSEILLE', 2.3, .46, .29], ['ST ÉTIENNE', 2.3, .96, .29]], fl: [[.85, 1.72, .74, bas], [3.75, 1.72, .74, bas]] }), cartouche(T, 'A7', 'rouge')]);
    pose(q, 11.2, y, [pl(T, { w: 4.3, h: 1.55, t: [['Bd Périphérique', 2.15, .38, .26, 'c', 1], ['250 m', 2.15, 1.14, .19, 'c', 1]], fl: [[.6, 1.06, .6, bas], [3.7, 1.06, .6, bas]] }), pl(T, { w: 4.3, h: .68, t: [['ST FONS', 2.15, .34, .28]] }), D383(T)]); }
  const potence = (s, l, h, bras, c = rgb(0xd2d5d6)) => { const r = w.rangee(s); boxAt(B.metal, r, l, r.h - .5, .46, h + .5, .46, c); boxAt(B.metal, r, l + bras / 2, r.h + h - .5, Math.abs(bras), .46, .46, c); return r; };
  if (inn(7273)) { const r = potence(7273, 10.6, 7.0, -4.6); pose(7272.6, 4.0, r.h + 5.7, [pl(T, { w: 4.4, h: 1.5, t: [['Bd Périphérique', 2.2, .36, .27, 'c', 1]], fl: [[.65, 1.0, .58, obl], [3.75, 1.0, .58, obl]] }), pl(T, { w: 4.4, h: .66, t: [['ST FONS', 2.2, .33, .27]] }), D383(T)]); }
  if (inn(8336)) { const r = potence(8336, 17.6, 7.0, -4.8); pose(8335.6, 11.0, r.h + 5.8, [pl(T, { w: 3.6, h: 1.15, t: [['SAINT FONS', .22, .38, .28, 'g'], ['-AULAGNE', .22, .8, .21, 'g', 1]] }), pl(T, { w: 3.6, h: 1.05, fl: [[2.95, .52, .72, obl]] })]); }
  if (inn(9338)) { const r = potence(9338, 16.3, 7.0, -4.4, rgb(0xb9bdb8)); pose(9337.6, 10.4, r.h + 5.8, [pl(T, { w: 3.6, h: 1.1, t: [['SAINT FONS-CENTRE', .2, .36, .22, 'g', 1], ['PORT E. HERRIOT', .2, .76, .22, 'g', 1]] }), pl(T, { w: 3.6, h: 1.0, fl: [[3.0, .5, .7, obl]] })]); }
  // grand panneau du terre-plein
  if (inn(8965)) { const r = w.rangee(8965), q = 8964.6; boxAt(B.metal, r, -.35, r.h - .3, .5, 5.0, .5, CL); pose(q, -.35, r.h + 4.3, [pl(T, { w: 3.7, h: 1.05, t: [['LYON-GERLAND', .2, .34, .21, 'g', 1], ['SAINT FONS-CENTRE', .2, .73, .21, 'g', 1]] }), pl(T, { w: 3.7, h: 1.0, t: [['Périphérique', 1.15, .5, .26, 'g', 1]], pic: [['anneau', .55, .5, .58]] }), pl(T, { w: 3.7, h: 1.15, fond: 'vert', t: [['GRENOBLE', 1.15, .36, .27, 'g'], ['CHAMBÉRY', 1.15, .8, .27, 'g']], pic: [['aut', .58, .58, .74]] }), pl(T, { w: 3.7, h: 1.15, fond: 'vert', t: [['PARIS', 1.15, .36, .27, 'g'], ['GENÈVE', 1.15, .8, .27, 'g']], pic: [['aut', .58, .58, .74]] }), D383(T)]); boxAt(B.metal, r, -.35, r.h + 4.2, .3, 4.6, .16, CL); }
  // séparation Lyon-Centre / périphérique
  if (inn(9817)) { w.portique(ctx, 9817, -.7, 19.6, { tube: true, h: 6.2, c: rgb(0xd2d5d6) }); const r = w.rangee(9817), q = 9816.6, y = r.h + 5.4; pose(q, 4.2, y, [pl(T, { w: 5.0, h: 1.95, t: [['LYON-CENTRE', 2.5, .4, .25, 'c'], ['-GERLAND', 2.85, .8, .22, 'c', 1]], fl: [[.75, 1.42, .66, bas], [4.25, 1.42, .66, bas]] })]);
    pose(q, 11.3, y, [pl(T, { w: 4.7, h: 1.9, t: [['Périphérique', 1.05, .36, .25, 'g', 1], ['Porte du Moulin à Vent', 1.05, .74, .18, 'g', 1]], pic: [['anneau', .5, .5, .6]], fl: [[.85, 1.42, .64, obl], [3.9, 1.42, .64, obl]] }), pl(T, { w: 4.5, h: 1.15, fond: 'vert', t: [['GRENOBLE', 1.65, .35, .28, 'g'], ['CHAMBÉRY', 1.65, .8, .28, 'g']], pic: [['aut', .95, .58, .78]] }), pl(T, { w: 4.5, h: 1.15, fond: 'vert', t: [['PARIS', 1.95, .35, .28, 'g'], ['GENÈVE', 1.95, .8, .28, 'g']], pic: [['aut', 1.2, .58, .78]] }), D383(T)]); }
  // boulevard Laurent-Bonnevay
  for (const [s, m] of [[10352.5, '350 m'], [10647.5, '70 m']]) if (inn(s)) { w.portique(ctx, s, -.75, 18.3, { tube: true, h: 6.4, c: rgb(0xd2d5d6) }); const r = w.rangee(s), q = s - .4, y = r.h + 5.6;
    pose(q, 6.3, y, [pl(T, { w: 8.3, h: 1.65, t: [['porte de Parilly', 4.15, .34, .24, 'c', 1], ['porte des États-Unis', 4.15, .74, .24, 'c', 1], [m, 2.6, 1.28, .19, 'c', 1], [m, 5.7, 1.28, .19, 'c', 1]], fl: [[1.0, 1.12, .64, bas], [4.15, 1.24, .6, bas], [7.3, 1.12, .64, bas]] }), pl(T, { w: 8.2, h: 1.2, fond: 'vert', t: [['GRENOBLE', 3.4, .37, .3, 'g'], ['CHAMBÉRY', 3.4, .84, .3, 'g']], pic: [['aut', 2.8, .6, .84]] }), pl(T, { w: 8.2, h: 1.2, fond: 'vert', t: [['PARIS', 3.7, .37, .3, 'g'], ['GENÈVE', 3.7, .84, .3, 'g']], pic: [['aut', 3.1, .6, .84]] }), pl(T, { w: 2.9, h: .58, t: [['Bd L. Bonnevay', .62, .3, .2, 'g', 1]], pic: [['anneau', .33, .29, .34]] })]);
    pose(q, 13.2, y, [pl(T, { w: 3.9, h: 1.3, t: [['porte du Moulin à Vent', 1.95, .32, .2, 'c', 1], [m, 3.75, .98, .16, 'd', 1]], num: ['15', .15, .92, .44], fl: [[2.05, .9, .54, bas]] }), pl(T, { w: 3.9, h: .62, t: [["ST FONS-L'ARSENAL", 1.95, .31, .21, 'c', 1]] })]); }
  // sens opposé, vus de dos
  const dos = (s, a, b, L) => { if (inn(s)) w.portique(ctx, s, a, b, { tube: true, h: 6.1, c: GR, dos: L }); };
  dos(7003, -17.6, -10.8, [[-12.6, 4.6, 2.2, 5.7]]); dos(8106, -10.8, -.75, [[-8, 4.2, 2.1, 5.7]]); dos(8267, -16.6, -.75, [[-12.6, 4.4, 2.9, 5.7], [-5.6, 4.6, 2.4, 5.7]]); dos(9166, -19.4, -9.2, [[-11.6, 3.6, 2.2, 5.7]]); dos(9366, -19, -8.4, [[-11, 3.8, 2.2, 5.7]]); dos(9698, -16.4, -.75, [[-12, 4.4, 2.6, 5.7], [-5.2, 4.8, 3.6, 5.7]]); dos(10229, -20.4, -.75, [[-15, 5, 2.4, 5.7], [-6.5, 6, 3.4, 5.7]]); dos(10622, -19, -.75, [[-14, 4.6, 2.4, 5.7], [-6.4, 6.4, 3.4, 5.7]]);
  if (inn(8911)) { const r = w.rangee(8911); boxAt(B.metal, r, -16.8, r.hN - .3, .46, 7.2, .46, CL); boxAt(B.metal, r, -14.2, r.hN + 6.3, 5.4, .46, .46, CL); boxAt(B.metal, r, -11.4, r.hN + 5.8, 3.4, 2.1, .08, rgb(0x9ba1a4)); }
  // disques, carrés et signaux au sol
  const pot = (s, l, L, h = 2.1, y0) => { if (!inn(s)) return; const r = w.rangee(s), y1 = y0 ?? (l > BR(s) + .5 ? Math.min(r.h, r.gR) : r.h); let y = y1 + h; for (const t of L) { const k = t.k || 1; w.plaque(ctx, w.rangee(s - .1), l, y + t.h * k / 2, t.tex, t.w * k, t.h * k, false, 0); y += t.h * k + .08; } boxAt(B.metal, r, l, y1 - .3, .09, y - y1 + .3, .09, rgb(0x8f9598)); };
  const D = (v) => ({ ...disque(T, v), k: 1.15 }), dep = D('dep'), d50 = D('50'), d70 = D('70'), fin = [carre(T, 'voie'), carre(T, 'afin')], ced = { ...disque(T, 'cedez'), k: 1.1 };
  pot(7128, 17.3, [d70, { ...triangleVirage(T), k: .8 }], 1.6); pot(7296, 11.4, [d50, dep], 1.9); pot(7384, 14.7, [d50, dep], 1.9); pot(7453, 13.6, fin, 1.7); pot(7570, 11.6, [losange(T)], 1.6); pot(7612, -.6, [interdit(T, 'g')], 2.2); pot(7712, 11.4, [interdit(T, 'd')], 1.7); pot(7788, 14.2, [ced], 2); pot(7826, -.4, fin, 1.4); pot(7848, 14.9, [d70], 1.9); pot(7858, .2, [interdit(T, 'g'), interdit(T, 'd')], 1.6); pot(8337.5, 17.2, [d70], 2.2); pot(8452, 19.8, [d50], 1.9); pot(8478, 27.6, [d50], 1.6); pot(8772, 16.2, [interdit(T, 'd')], 1.8); pot(8856, 18.6, [ced], 1.8); pot(9434, 20.2, [d50], 1.9); pot(9722, 18.4, [ced], 2); pot(9864, 14.8, [d50, { ...triangleVirage(T), k: .8 }], 1.8); pot(10292, 18.3, [ced], 1.8); pot(10334, -.4, [d70], 2.0); pot(10334, 18.3, [d70], 2.0);
}

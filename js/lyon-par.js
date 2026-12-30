// ============================================================
// Périph' Rush — Lyon : Gerland → Moulin à Vent → États-Unis → Grand Parilly → Parilly (s 10800 → 14100)
//  boulevard Laurent-Bonnevay (D383), sa rue parallèle et sa contre-allée, d'après photos (Panoramax, Licence Ouverte) et orthophoto 5 cm
// ============================================================
import { rgb, shade, P, band, boxAt } from './geo.js';
import { lerp } from './utils.js';
import { lyTab, faceA } from './lyon-track.js';
import { LP_MURS } from './lyon-par-data.js';
import { disque, cartouche, plaque71 as pl, losange, interdit, ecranEteint } from './lyon-panneaux.js';
import { glissiere, segments } from './lyon-sud.js';
import { musoir, catenaires } from './lyon-est.js';

const BET = [.92, .86, .78], CL = rgb(0xc9c7bf), GR = rgb(0xb4b9bb), GALV = rgb(0xd2d5d6), DOS = rgb(0x9ba1a4), PI = Math.PI;
const dans = (s, ...L) => L.some(([a, b]) => s >= a && s <= b);
export const PAR0 = 10800;
const BL = (s) => lyTab('BL', s), BR = (s) => lyTab('BR', s);

export function bordsPar(w, ctx) {
  const { rows, B, s0, s1 } = ctx, hh = (r) => r.h, hN = (r) => r.hN;
  const g = (r) => (r.s <= 14100 ? BL(r.s) : null); w.dba(ctx, rows, g, hh, -1, .84); w.ouies(ctx, g, hh, -1);
  w.dba(ctx, rows, (r) => (faceA(r.s) ? r.NI + .62 : null), hN, 1, .84);
  // chaussée d'en face : muret de rive, puis glissière le long du parc
  const no = (r) => r.NO - 1.75; w.dba(ctx, rows, (r) => (dans(r.s, [10800, 11380], [11830, 13440]) ? no(r) : null), hN, -1, .86); glissiere(w, ctx, (r) => (dans(r.s, [11385, 11825], [13470, 13880]) ? no(r) : null), hN, 1);
  // dalle de terre-plein entre les deux murets
  band(B.muret, rows, (r) => (faceA(r.s) && r.NI > -3.1 ? [Math.min(-.1, r.NI + 1.0), r.hN + .8] : null), (r) => (faceA(r.s) && r.NI > -3.1 ? [.2, r.h + .8] : null), shade(BET, .8), 5, 1.7);
  // rive droite : séparateur de la rue parallèle, puis de la contre-allée
  const d = (r) => (dans(r.s, [10810, 11405], [12175, 13190], [13325, 13390], [13510, 13670]) ? BR(r.s) : null); w.dba(ctx, rows, d, hh, 1); w.ouies(ctx, d, hh, 1);
  w.dba(ctx, rows, (r) => (dans(r.s, [12175, 13190], [10985, 11405]) ? BR(r.s) + 1.02 : null), hh, -1);
  glissiere(w, ctx, (r) => (dans(r.s, [13250, 13285], [13765, 14100]) ? BR(r.s) + .1 : null), hh, -1);
  segments(w, ctx, LP_MURS);
  for (const [s, l] of [[10790, 14.5], [12171, 12.9], [12398, 26.4], [12658, 27], [13137, 23.4]]) if (s >= s0 && s < s1) musoir(w, B, s, l);
}

// ---------- éclairage : mâts de béton et câble porteur du terre-plein, mâts d'acier de la contre-allée ----------
const CAT = [10790, 10836, 10911, 10997, 11089, 11178, 11270, 11360, 11450, 11540, 11629, 11720, 11810, 11900, 11990, 12080, 12155, 12247, 12336, 12427, 12517, 12607, 12697, 12787, 12880, 12981, 13070, 13160, 13265, 13355, 13438, 13527, 13610, 13700, 13790];
const MATS = []; for (let s = 11012; s < 11400; s += 32) MATS.push([s, 23.0]); for (let s = 12198; s < 13180; s += 34) if (!dans(s, [12250, 12300], [12395, 12450], [12490, 12690], [12725, 12800], [13035, 13090])) MATS.push([s, 30.2]);
export function lampesPar(w, ctx, pts) {
  catenaires(w, ctx, pts, CAT, () => -.55); const { B } = ctx, c = rgb(0x9aa3a6);
  for (const [s, l] of MATS) { if (s < ctx.s0 || s >= ctx.s1) continue; const r = w.rangee(s), y = r.gR - .3, h = 9.5; for (let k = 0; k < 3; k++) boxAt(B.metal, r, l, y + h * k / 3, .19 - k * .035, h / 3 + .02, .19 - k * .035, c); w.barre(B.metal, P(r, l, y + h - .1), P(r, l - 1.6, y + h + .25), .08, c); boxAt(B.metal, r, l - 1.9, y + h + .18, .75, .12, .3, rgb(0x777a7a)); pts.push(...P(r, l - 1.9, y + h + .1)); }
}

// ---------- portiques et panneaux ----------
export function portiquesPar(w, ctx) {
  const { B } = ctx, T = w.T, inn = (s) => s >= ctx.s0 && s < ctx.s1, bas = PI, obl = PI * .75;
  const pose = (q, x, y, L) => { for (const t of L) { w.plaque(ctx, w.rangee(q), x, y + t.h / 2, t.tex, t.w, t.h, false, .05); y += t.h + .06; } return y; };
  const potence = (s, l, h, bras, c = GALV) => { const r = w.rangee(s), y = l > BR(s) + 2 ? Math.min(r.h, r.gR) : r.h; boxAt(B.metal, r, l, y - .5, .46, r.h + h + .5 - y, .46, c); boxAt(B.metal, r, l + bras / 2, r.h + h - .5, Math.abs(bras), .46, .46, c); return r; };
  // plaques communes
  const bonn = (w_ = 3.1) => pl(T, { w: w_, h: .58, t: [['Bd L. Bonnevay', .62, .3, .2, 'g', 1]], pic: [['anneau', .33, .29, .34]] });
  const vert = (W, a, b) => pl(T, { w: W, h: b ? 1.2 : .72, fond: 'vert', t: b ? [[a, W / 2 - .55, .37, .28, 'g'], [b, W / 2 - .55, .84, .28, 'g']] : [[a, W / 2 - .6, .37, .28, 'g']], pic: b ? [['aut', W / 2 - 1.12, .6, .82]] : [['aut', W / 2 - 1.05, .36, .5]] });
  const toutes = (W) => pl(T, { w: W, h: .72, fond: 'vert', t: [['TOUTES DIRECTIONS', W / 2, .37, .26]] });
  const pr = (W, est) => pl(T, { w: W, h: est ? 1.05 : .62, t: est ? [['P+R Parilly', .25, .32, .23, 'g', 1], ['GRAND PARILLY-EST', .25, .75, .21, 'g']] : [['P+R Parilly', .25, .32, .24, 'g', 1]] });
  const p13 = (W, dist) => pl(T, { w: W, h: dist ? 1.55 : .66, t: dist ? [['porte de Parilly', .95, .33, .23, 'g', 1], [dist, W / 2, 1.12, .18, 'c', 1]] : [['porte de Parilly', .95, .34, .23, 'g', 1]], num: ['13', .12, dist ? .3 : .33, .4], fl: dist ? [[.62, 1.02, .6, bas], [W - .62, 1.02, .6, bas]] : [] });
  const p14 = (W, dist, n = 1, num = '14') => pl(T, { w: W, h: 1.55, t: [[num === '14' ? 'porte des États-Unis' : 'LYON ÉTATS-UNIS', .98, .34, num === '14' ? .22 : .21, 'g', num === '14' ? 1 : 0], ...(dist ? [[dist, n > 1 ? W / 2 : W - .3, 1.12, .18, n > 1 ? 'c' : 'd', 1]] : [])], num: [num, .12, .32, .4], fl: n > 1 ? [[.62, 1.02, .6, bas], [W - .62, 1.02, .6, bas]] : [[W / 2 - .3, 1.04, .62, dist ? bas : obl]] });
  const ven = (W) => pl(T, { w: W, h: .64, t: [['VÉNISSIEUX-CENTRE', .25, .33, .23, 'g']] });
  if (inn(11621)) { const r = potence(11621, 18.6, 7.4, -7.0); pose(11620.6, 13.4, r.h + 5.8, [p14(4.6, '250 m'), ven(4.6), p13(4.6), pr(4.6)]); }
  if (inn(11885)) { w.portique(ctx, 11885, -.75, 18.7, { tube: true, h: 6.5, c: GALV }); const r = w.rangee(11885), q = 11884.6, y = r.h + 5.7;
    pose(q, 5.6, y, [pl(T, { w: 8.0, h: 1.35, t: [['porte des Essarts', 4, .34, .24, 'c', 1]], fl: [[1.0, .9, .6, bas], [4, .98, .54, bas], [7, .9, .6, bas]] }), vert(8, 'GRENOBLE', 'CHAMBÉRY'), vert(8, 'PARIS', 'GENÈVE'), bonn()]);
    pose(q, 13.9, y, [p14(4.4, '', 1), ven(4.4), p13(4.4), pr(4.4)]); }
  if (inn(12215)) { const r = potence(12215, 25.4, 7.2, -8.6); pose(12214.6, 20.0, r.h + 5.7, [p14(5.2, '400 m', 2, '14a'), p13(5.2), pr(5.2, 1)]); }
  if (inn(12332)) { const r = potence(12332, 29.2, 7.2, -13); pose(12331.6, 18.4, r.h + 5.7, [p13(4.6, '700 m'), pr(4.6, 1), toutes(4.6), bonn(2.9)]); pose(12331.6, 25.2, r.h + 5.7, [p14(4.0, '', 1, '14a')]); }
  if (inn(12622)) { const r = potence(12622, 29.0, 7.2, -13); pose(12621.6, 18.4, r.h + 5.7, [p13(4.6, '400 m'), pr(4.6, 1), toutes(4.6), bonn(2.9)]); pose(12621.6, 25.4, r.h + 5.7, [pl(T, { w: 3.2, h: 1.3, t: [['LES MARRONNIERS', 1.6, .32, .17]], fl: [[1.6, .86, .56, obl]] })]); }
  if (inn(12908)) { const r = potence(12908, 30.0, 7.0, -7.6); pose(12907.6, 24.6, r.h + 5.6, [p13(4.6, '100 m'), pr(4.6, 1)]); }
  if (inn(12994)) { w.portique(ctx, 12994, -.75, 31.0, { h: 6.4, c: CL }); const r = w.rangee(12994), q = 12993.3, y = r.h + 5.8, e = ecranEteint(T, 5.2, 2.1); boxAt(B.metal, w.rangee(12993.7), 4.2, y + .1, 5.4, 2.3, .6, rgb(0x14181d)); w.plaque(ctx, w.rangee(12993.3), 4.2, y + 1.25, e.tex, e.w, e.h);
    pose(q, 17.6, y, [toutes(4.6), vert(4.6, 'GRENOBLE', 'CHAMBÉRY'), vert(4.6, 'PARIS', 'GENÈVE')]); pose(q, 24.8, y, [pl(T, { w: 5.2, h: 1.3, t: [['porte de Parilly', .95, .33, .23, 'g', 1]], num: ['13', .12, .3, .4], fl: [[1.2, .9, .56, obl], [4.0, .9, .56, obl]] }), pr(5.2, 1)]); }
  // vers l'échangeur de Parilly : A43 à droite, porte du Vinatier tout droit
  for (const [s, m] of [[13582, '500 m'], [13854, '250 m'], [14130, '']]) if (inn(s)) { w.portique(ctx, s, -.75, BR(s) + 1.2, { tube: true, h: 6.6, c: GALV }); const r = w.rangee(s), q = s - .4, y = r.h + 5.6;
    pose(q, 4.4, y, [pl(T, { w: 6.6, h: 1.6, t: [['porte du Vinatier', 3.3, .34, .25, 'c', 1], [m, 2.1, 1.2, .18, 'c', 1], [m, 4.5, 1.2, .18, 'c', 1]], fl: [[.8, 1.08, .6, bas], [3.3, 1.16, .54, bas], [5.8, 1.08, .6, bas]] }), vert(6.6, 'PARIS', 'GENÈVE'), bonn()]);
    pose(q, 12.0, y, [pl(T, { w: 6.4, h: 1.5, t: [['porte des Essarts', 1.0, .33, .23, 'g', 1], [m, 3.2, 1.1, .18, 'c', 1]], num: ['12', .15, .3, .4], fl: [[.9, 1.02, .56, bas], [5.5, 1.02, .56, bas]] }), pl(T, { w: 6.4, h: .6, t: [['HIPPODROME DE PARILLY', 3.2, .31, .21]] }), pl(T, { w: 6.4, h: 1.55, fond: 'bleu', t: [['GRENOBLE', .3, .33, .25, 'g'], ['CHAMBÉRY', .3, .77, .25, 'g'], ['ST-EXUPÉRY', .3, 1.2, .24, 'g']] })]); w.plaque(ctx, w.rangee(q - .06), 14.1, y + 1.62 + .66 + .95, cartouche(T, 'A43', 'rouge').tex, 1.05, .5, false, .02); }
  // sens opposé, vus de dos
  const dos = (s, a, b, L) => { if (inn(s)) w.portique(ctx, s, a, b, { tube: true, h: 6.1, c: GR, dos: L }); };
  dos(11409, -18.6, -.75, [[-14.6, 4.4, 2.6, 5.7], [-6.4, 7.6, 3.4, 5.7]]); dos(11713, -18.6, -.75, [[-14.8, 4.4, 2.4, 5.7], [-6.6, 7.8, 3.2, 5.7]]); dos(13281, -15.4, -.75, [[-7, 8.4, 2.6, 5.7]]); dos(13533, -18.4, -.75, [[-14, 4.6, 2.6, 5.7], [-6, 7.4, 3.2, 5.7]]); dos(13617, -18.8, -.75, [[-9, 5.4, 2.2, 5.7]]); dos(13826, -19.4, -.95, [[-14.4, 4.8, 2.6, 5.7], [-6.4, 7.4, 3.0, 5.7]]);
  // disques et signaux au sol
  const pot = (s, l, L, h = 2.1) => { if (!inn(s)) return; const r = w.rangee(s), y1 = l > BR(s) + .5 ? Math.min(r.h, r.gR) : r.h; let y = y1 + h; for (const t of L) { const k = t.k || 1; w.plaque(ctx, w.rangee(s - .1), l, y + t.h * k / 2, t.tex, t.w * k, t.h * k, false, 0); y += t.h * k + .08; } boxAt(B.metal, r, l, y1 - .3, .09, y - y1 + .3, .09, rgb(0x8f9598)); };
  const D = (v) => ({ ...disque(T, v), k: 1.15 }), dep = D('dep'), d50 = D('50'), d70 = D('70'), ced = { ...disque(T, 'cedez'), k: 1.1 };
  pot(10872, 12.0, [d70, dep]); pot(10872, -.55, [d70], 1.9); pot(11060, 22.6, [d50], 2); pot(11396, 13.1, [ced], 1.9); pot(11560, 18.0, [d70], 1.9); pot(11960, 19.6, [d70], 2); pot(12188, 26.2, [d50], 2); pot(12470, 26.6, [d50], 2); pot(12860, 29.6, [d50], 2); pot(13244, 20.6, [ced], 1.8); pot(13320, 26.4, [d70], 2); pot(13420, 20.8, [d70, dep], 1.9); pot(13560, 18.0, [d70], 2); pot(13740, 22.0, [d70], 2);
  // radar fixe annoncé puis cabine
  if (inn(13508)) { const r = w.rangee(13508); boxAt(B.metal, r, 18.4, Math.min(r.h, r.gR) - .1, .75, 1.5, .75, rgb(0xa9adae)); boxAt(B.metal, w.rangee(13507.6), 18.4, Math.min(r.h, r.gR) + .75, .5, .32, .04, rgb(0x16181a)); }
}

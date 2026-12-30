// ============================================================
// Périph' Rush — Lyon : parc de Parilly → échangeur A43 → Bron → Vinatier → Montchat → tranchée couverte (s 14100 → 17900)
//  boulevard Laurent-Bonnevay (D383) d'après photos de rue (Panoramax, Licence Ouverte) et orthophoto 5 cm
// ============================================================
import { rgb, shade, P, band, boxAt } from './geo.js';
import { lerp } from './utils.js';
import { lyTab, faceA } from './lyon-track.js';
import { LB_MURS, LB_MILIEU } from './lyon-bron-data.js';
import { disque, cartouche, plaque71 as pl, chevronBleu, triangleVirage } from './lyon-panneaux.js';
import { glissiere, segments } from './lyon-sud.js';
import { musoir, catenaires } from './lyon-est.js';

const BET = [.92, .86, .78], CL = rgb(0xc9c7bf), GR = rgb(0xb4b9bb), GALV = rgb(0xd2d5d6), PI = Math.PI;
const dans = (s, ...L) => L.some(([a, b]) => s >= a && s <= b);
export const BRON0 = 14100;
const BL = (s) => lyTab('BL', s), BR = (s) => lyTab('BR', s);
const inter = (L, s, k = 1) => { let i = 0; while (i < L.length - 2 && L[i + 1][0] < s) i++; const a = L[i], b = L[i + 1]; return lerp(a[k], b[k], Math.min(1, Math.max(0, (s - a[0]) / (b[0] - a[0])))); };
// chaussée du milieu (même sens, venue de l'A43) : rives et cote, ou null
export const milieu = (s) => (s < 14856 || s > 15680 ? null : { l0: inter(LB_MILIEU, s, 1), l1: inter(LB_MILIEU, s, 2), y: inter(LB_MILIEU, s, 3) });

export function bordsBron(w, ctx) {
  const { rows, B, s0, s1 } = ctx, hh = (r) => r.h, hN = (r) => r.hN;
  // muret de gauche ; ouvert là où la chaussée venue de l'A43 rejoint (il passe alors à sa gauche)
  const g = (r) => Math.max(-24, BL(r.s)); w.dba(ctx, rows, (r) => (dans(r.s, [15673, 15683]) ? null : g(r)), hh, -1, .84); w.ouies(ctx, (r) => (dans(r.s, [15673, 15683]) ? null : g(r)), hh, -1);
  // chaussée du milieu : murets des deux rives
  const m = (r) => milieu(r.s), hm = (r) => (milieu(r.s) || r).y ?? r.h;
  w.dba(ctx, rows, (r) => (m(r) && r.s > 15010 ? m(r).l1 - .1 : null), hm, 1, .84); w.dba(ctx, rows, (r) => (m(r) && r.s > 15010 ? m(r).l0 + .1 : null), hm, -1, .84);
  // en face
  w.dba(ctx, rows, (r) => (faceA(r.s) && r.s > 14600 ? r.NI + .62 : null), hN, 1, .84); const no = (r) => r.NO - 1.75;
  w.dba(ctx, rows, (r) => (dans(r.s, [14600, 14700], [17300, 17640], [17760, 17900]) ? no(r) : null), hN, -1, .86); glissiere(w, ctx, (r) => (dans(r.s, [15930, 16500], [16800, 17300]) ? no(r) - (r.s < 16000 ? 1.6 : 0) : null), hN, 1);
  band(B.muret, rows, (r) => (r.s > 15940 && r.NI > -3.1 ? [Math.min(-.1, r.NI + 1.0), r.hN + .8] : null), (r) => (r.s > 15940 && r.NI > -3.1 ? [.2, r.h + .8] : null), shade(BET, .8), 5, 1.7);
  glissiere(w, ctx, (r) => (dans(r.s, [17755, 17900]) ? .5 : null), (r) => r.h + .72, 1);
  // rive droite
  const d = (r) => (dans(r.s, [14100, 14130], [14376, 14690], [14720, 14888], [15424, 15616], [15706, 16092], [16330, 16764], [16846, 17645]) ? BR(r.s) : null); w.dba(ctx, rows, d, hh, 1); w.ouies(ctx, d, hh, 1);
  glissiere(w, ctx, (r) => (dans(r.s, [14980, 15316], [16184, 16330]) ? BR(r.s) + .12 : null), hh, -1);
  // viaduc de l'avenue : lisse d'acier au-dessus du muret
  for (const y of [1.05, 1.32]) for (let i = 0; i < rows.length - 1; i++) if (dans(rows[i].s, [14735, 14835], [16950, 17645])) w.barre(B.metal, P(rows[i], BR(rows[i].s) + .3, rows[i].h + y), P(rows[i + 1], BR(rows[i + 1].s) + .3, rows[i + 1].h + y), .07, rgb(0x9aa0a1));
  segments(w, ctx, LB_MURS);
  for (const [s, l] of [[14351, 13.2], [14353, 20.4], [15420, 18.0], [15700, 14.6], [15721, 24.8], [16841, 13.2]]) if (s >= s0 && s < s1) musoir(w, B, s, l);
  // balises de virage bleues, à l'extérieur de la courbe
  const T = w.T; for (const [s, l] of [[14178, 20.6], [14194, 21], [14210, 21.4], [14226, 21.7], [14242, 22], [14256, 22.3], [14270, 22.5], [14283, 22.6]]) if (s >= s0 && s < s1) { const r = w.rangee(s), t = chevronBleu(T); w.plaque(ctx, w.rangee(s - .1), l, r.h + 2.45, t.tex, t.w * 1.15, t.h * 1.15, false, .3); boxAt(B.metal, r, l, r.h - .2, .09, 2.65, .09, rgb(0x8f9598)); }
}

// ---------- éclairage ----------
const CAT = [15060, 15125, 15182, 15266, 15354, 15442, 15532, 15624, 15716, 15794, 15862, 15922, 15998, 16032, 16122, 16212, 16304, 16394, 16482, 16572, 16662, 16754, 16846, 16934, 17024, 17114, 17206, 17300, 17402, 17498, 17588, 17682, 17774, 17864, 17938];
const HM = 13, MATS = [[14020, -1.1], [14062, -1.1], [14100, -1.2], [14182, -1.2], [14222, -1.2], [14262, -1.2], [14322, -1.2], [14360, -1.2], [14397, -1.2], [14436, -1.2], [14475, -1.2], [14512, -1.1], [14558, -1.1], [14602, -1.2], [14642, -1.2], [14682, -1.2], [14727, -1.2], [14836, -1.2], [14876, -1.2], [14910, -1.2]];
const BAS = [[14862, 21.2, 1], [14400, 18.8, 0], [15335, 23.4, 0], [15408, 26, 0], [15482, 31.8, 0], [15746, 28.4, 0], [15812, 26.4, 0], [15875, 26.6, 0], [15942, 26.4, 0], [16996, 23.4, 0], [17036, 23.4, 0], [17078, 23.4, 0], [17120, 23.4, 0], [17264, 15.2, 0], [17302, 15.2, 0], [17418, 17.2, 0], [17450, 17.2, 0], [17484, 17.2, 0], [17526, 15.6, 0], [17562, 15.2, 0], [17596, 15, 0], [17634, 14.7, 0]];
export function lampesBron(w, ctx, pts) {
  catenaires(w, ctx, pts, CAT, (s) => (s < 15990 ? inter([[15060, -13.9], [15200, -12.6], [15400, -11.6], [15550, -11.2], [15700, -10.8], [15750, -9.6], [15800, -7.4], [15850, -4.8], [15900, -2.4], [15950, -1.2], [15990, -.6]], s) : -.55)); const { B } = ctx, c = rgb(0x9aa3a6);
  const mat = (s, l, h, d2) => { if (s < ctx.s0 || s >= ctx.s1) return; const r = w.rangee(s), y = (l < 0 ? r.h : Math.min(r.h, r.gR)) - (l > 14 ? 1.5 : .3), H = r.h + h - y, sg = l < 0 ? 1 : l > 16 ? -1 : 1; for (let k = 0; k < 3; k++) boxAt(B.metal, r, l, y + H * k / 3, .2 - k * .035, H / 3 + .02, .2 - k * .035, c); for (const q of d2 ? [-1, 1] : [sg]) { w.barre(B.metal, P(r, l, y + H - .1), P(r, l + q * 1.6, y + H + .25), .08, c); boxAt(B.metal, r, l + q * 1.9, y + H + .18, .75, .12, .3, rgb(0x777a7a)); pts.push(...P(r, l + q * 1.9, y + H + .1)); } };
  for (const [s, l] of MATS) mat(s, l, HM, s > 14590 && s < 14900); for (const [s, l, d] of BAS) mat(s, l, 9.5, d);
}

// ---------- portiques et panneaux ----------
export function portiquesBron(w, ctx) {
  const { B } = ctx, T = w.T, inn = (s) => s >= ctx.s0 && s < ctx.s1, bas = PI, obl = PI * .75;
  const pose = (q, x, y, L) => { for (const t of L) { w.plaque(ctx, w.rangee(q), x, y + t.h / 2, t.tex, t.w, t.h, false, .05); y += t.h + .06; } return y; };
  const potence = (s, l, h, bras, c = GALV) => { const r = w.rangee(s), y = l > BR(s) + 2 ? Math.min(r.h, r.gR) : r.h; boxAt(B.metal, r, l, y - .5, .46, r.h + h + .5 - y, .46, c); boxAt(B.metal, r, l + bras / 2, r.h + h - .5, Math.abs(bras), .46, .46, c); return r; };
  const bonn = () => pl(T, { w: 3.1, h: .58, t: [['Bd L. Bonnevay', .62, .3, .2, 'g', 1]], pic: [['anneau', .33, .29, .34]] });
  const vert = (W) => pl(T, { w: W, h: 1.2, fond: 'vert', t: [['PARIS', W / 2 - .3, .37, .3, 'g'], ['GENÈVE', W / 2 - .3, .84, .3, 'g']], pic: [['aut', W / 2 - .9, .6, .84]] });
  const lig = (W, t, o = {}) => pl(T, { w: W, h: o.h || .62, t: Array.isArray(t) ? t : [[t, o.g ? .22 : W / 2, .32, o.c || .22, o.g ? 'g' : 'c', o.it ? 1 : 0]], pic: o.pic || [], num: o.num, fl: o.fl || [], fond: o.fond });
  const centre = (W, porte, m) => pl(T, { w: W, h: 1.5, t: [[porte, W / 2, .33, .25, 'c', 1], ...(m ? [[m, W * .34, 1.12, .18, 'c', 1], [m, W * .66, 1.12, .18, 'c', 1]] : [])], fl: [[W * .13, 1.0, .58, bas], [W * .5, 1.06, .54, bas], [W * .87, 1.0, .58, bas]] });
  const sortie = (W, porte, num, m) => pl(T, { w: W, h: 1.5, t: [[porte, W / 2, .33, .23, 'c', 1], ...(m ? [[m, W - .25, 1.08, .18, 'd', 1]] : [])], num: [num, .15, 1.02, .44], fl: [[W / 2, 1.0, .58, bas]] });
  // Parilly : A43
  if (inn(14131)) { w.portique(ctx, 14131, -.95, 19.4, { tube: true, h: 6.6, c: GALV }); const r = w.rangee(14131), q = 14130.6, y = r.h + 5.6; pose(q, 5.2, y, [centre(8, 'porte du Vinatier'), vert(8), bonn()]);
    pose(q, 13.6, y, [sortie(4.6, 'porte des Essarts', '12'), lig(4.6, 'HIPPODROME DE PARILLY', { c: .2 }), pl(T, { w: 4.6, h: .66, fond: 'jaune', t: [['S20', 1.7, .33, .28], ['S23', 2.9, .33, .28]] }), pl(T, { w: 4.6, h: 1.6, fond: 'bleu', t: [['GRENOBLE', .8, .34, .26, 'g'], ['CHAMBÉRY', .8, .79, .26, 'g'], ['ST-EXUPÉRY', .8, 1.23, .25, 'g']] }), cartouche(T, 'A43', 'rouge')]); }
  if (inn(14272)) { const r = potence(14272, 22.4, 7.4, -9.6); pose(14271.6, 14.6, r.h + 5.5, [pl(T, { w: 4.2, h: 1.1, fond: 'bleu', fl: [[2.1, .55, .74, bas]] }), pl(T, { w: 4.2, h: .66, fond: 'jaune', t: [['S23', 1.5, .33, .28], ['S20', 2.7, .33, .28]] }), pl(T, { w: 4.2, h: 1.6, fond: 'bleu', t: [['GRENOBLE', .7, .34, .26, 'g'], ['CHAMBÉRY', .7, .79, .26, 'g'], ['ST-EXUPÉRY', .7, 1.23, .25, 'g']] }), cartouche(T, 'A43', 'rouge')]);
    pose(14271.6, 19.3, r.h + 5.4, [lig(3.8, [['HIPPODROME', .25, .34, .23, 'g'], ['DE PARILLY', .25, .78, .23, 'g']], { h: 1.08 }), pl(T, { w: 3.8, h: 1.15, t: [['porte des Essarts', .2, .86, .2, 'g', 1]], num: ['12', .15, .36, .42], fl: [[3.25, .5, .62, obl]] })]); }
  // Bron
  if (inn(15073)) { w.portique(ctx, 15073, .1, 18.8, { tube: true, h: 6.4, c: GALV }); const r = w.rangee(15073), q = 15072.6, y = r.h + 5.5; pose(q, 5.8, y, [centre(8, 'porte de Montchat', '250 m'), lig(8, 'LYON-CENTRE'), vert(8), bonn()]);
    pose(q, 13.4, y, [pl(T, { w: 3.5, h: 1.2, t: [['250 m', 3.3, .6, .18, 'd', 1]], num: ['11b', .15, .6, .44], fl: [[1.95, .6, .58, bas]] }), lig(3.5, 'BRON-CENTRE', { h: .66 })]); }
  if (inn(15318)) { w.portique(ctx, 15318, .1, 20.4, { tube: true, h: 6.5, c: CL }); const r = w.rangee(15318), q = 15317.6, y = r.h + 5.6; pose(q, 8.0, y, [lig(3.8, 'aire de Bron', { g: 1, it: 1, c: .24 }), lig(3.8, [['LYON-MONPLAISIR', .2, .34, .21, 'g'], ['HÔPITAUX EST', .2, .78, .23, 'g']], { h: 1.08 }), pl(T, { w: 3.8, h: 1.15, t: [['porte du Vinatier', .2, .84, .22, 'g', 1], ['220 m', 3.6, .36, .19, 'd', 1]], num: ['11a', .15, .36, .44] })]);
    pose(q, 12.6, y + .3, [pl(T, { w: 3.8, h: .95, num: ['11b', .2, .47, .44], fl: [[2.4, .47, .62, bas]] }), lig(3.8, 'BRON-CENTRE', { h: .68, c: .25 })]); }
  if (inn(15537)) { const r = potence(15537, 18.6, 7.2, -6.2, CL); pose(15536.6, 11.6, r.h + 5.4, [lig(3.8, 'aire de Bron', { g: 1, it: 1, c: .24 }), lig(3.8, [['LYON-MONPLAISIR', .2, .34, .21, 'g'], ['HÔPITAUX EST', .2, .78, .23, 'g']], { h: 1.08 }), pl(T, { w: 3.8, h: 1.15, t: [['porte du Vinatier', .2, .84, .22, 'g', 1]], num: ['11a', .15, .36, .44], fl: [[3.25, .44, .6, obl]] })]); }
  if (inn(15635)) { const r = potence(15635, 19.0, 7.2, -8.4, CL); pose(15634.6, 12.2, r.h + 5.4, [pl(T, { w: 3.7, h: 1.0, fl: [[1.85, .5, .66, bas]] }), lig(3.7, 'aire de Bron', { it: 1, c: .25 }), lig(3.7, [['complexe', 1.3, .34, .23, 'g', 1], ['sportif', 1.3, .76, .23, 'g', 1]], { h: 1.06 })]);
    pose(15634.6, 16.3, r.h + 5.4, [pl(T, { w: 3.7, h: .7, fl: [] }), lig(3.7, [['LYON-MONPLAISIR', .2, .34, .21, 'g'], ['HÔPITAUX EST', .2, .78, .23, 'g']], { h: 1.08 }), pl(T, { w: 3.7, h: 1.15, t: [['porte du Vinatier', .2, .84, .22, 'g', 1]], num: ['11a', .15, .36, .44], fl: [[3.15, .44, .6, obl]] })]); }
  if (inn(15728)) { const r = w.rangee(15728); for (const e of [-.8, .8]) boxAt(B.metal, r, 16.4 + e, r.h - .3, .12, 5.4, .12, GALV); pose(15727.8, 16.4, r.h + 2.2, [pl(T, { w: 2.2, h: 1.3, fond: 'bleu', t: [['P', 1.1, .7, .62]] }), pl(T, { w: 2.2, h: 1.0, fond: 'bleu', t: [['aire', 1.1, .32, .22, 'c', 1], ['de Bron', 1.1, .68, .22, 'c', 1]] })]); }
  if (inn(15790)) { const r = w.rangee(15790); for (const e of [-1.2, 1.2]) boxAt(B.metal, r, 18.4 + e, r.h - .3, .1, 2.4, .1, GALV); pose(15789.8, 18.4, r.h + 1.7, [pl(T, { w: 3.0, h: 1.3, fond: 'vert', t: [['1 200 m', 2.0, .66, .24]], pic: [['aut', .7, .65, .9]] })]); }
  // Montchat / Villeurbanne
  for (const [s, m, c] of [[16323, '250 m', CL], [16591, '', GALV]]) if (inn(s)) { w.portique(ctx, s, -.75, BR(s) + 1.0, { tube: true, h: 6.5, c }); const r = w.rangee(s), q = s - .4, y = r.h + 5.5; pose(q, 5.6, y, [centre(8, 'porte de la Soie', m), lig(8, 'LYON-CENTRE'), vert(8), bonn()]);
    pose(q, 12.9, y, [sortie(4.0, 'porte de Montchat', '10', m), lig(4.0, [['VILLEURBANNE', .2, .34, .23, 'g'], ['-GRANDCLÉMENT', .2, .76, .2, 'g']], { h: 1.05 }), lig(4.0, 'BRON-TERRAILLON', { g: 1 }), lig(4.0, 'LES SEPT CHEMINS', { g: 1 })]); }
  if (inn(17513)) { const r = w.rangee(17513), l = 15.4; boxAt(B.concrete, r, l, r.gR - .6, 1.4, 1.0, .9, [.6, .56, .5]); boxAt(B.metal, r, l, r.gR - .3, .55, r.h + 4.6 - r.gR, .45, GALV); pose(17512.6, l, r.h + 3.9, [lig(4.0, 'pôle sportif Cusset', { it: 1, g: 1 }), lig(4.0, [['P+R', .2, .32, .24, 'g'], ['L. Bonnevay', 1.3, .32, .22, 'g', 1]]), lig(4.0, 'MÉDIPÔLE', { c: .26 }), pl(T, { w: 4.0, h: 1.15, t: [['porte de la Soie', .2, .84, .23, 'g', 1], ['600 m', 3.8, .36, .2, 'd', 1]], num: ['9', .15, .36, .44] })]); }
  if (inn(17877)) { w.portique(ctx, 17877, -.75, 18.6, { tube: true, h: 6.3, c: CL }); const r = w.rangee(17877), q = 17876.6, y = r.h + 5.3; pose(q, 5.6, y, [centre(8, 'porte de Cusset', '200 m'), lig(8, 'LYON-CENTRE'), vert(8), bonn()]); pose(q, 13.0, y, [sortie(4.0, 'porte de la Soie', '9', '200 m'), lig(4.0, 'pôle sportif Cusset', { it: 1, g: 1 }), lig(4.0, [['P+R', .2, .32, .24, 'g'], ['L. Bonnevay', 1.3, .32, .22, 'g', 1]]), lig(4.0, 'MÉDIPÔLE', { c: .25 })]); }
  // sens opposé, vus de dos
  const dos = (s, a, b, L) => { if (inn(s)) w.portique(ctx, s, a, b, { tube: true, h: 6.1, c: GR, dos: L }); };
  dos(14862, -28, -16, [[-23, 4.4, 2.6, 5.7]]); dos(15022, -28.6, -14.6, [[-21, 7.6, 3.2, 5.7]]); dos(15466, -28.4, -11.4, [[-24.4, 4, 2.6, 5.7], [-16.6, 7.6, 3.2, 5.7]]); dos(15993, -24, -1, [[-19.6, 4.2, 2.6, 5.7], [-9, 7.6, 3.2, 5.7]]); dos(16110, -18.8, -.9, [[-14.4, 4, 2.6, 5.7]]); dos(16338, -18.4, -.9, [[-14, 4.2, 2.6, 5.7], [-6.4, 7.6, 3.2, 5.7]]); dos(17483, -18.8, -10.6, [[-14, 4.2, 2.4, 5.7]]); dos(17765, -20.6, -.9, [[-15.6, 4.4, 2.6, 5.7], [-6.8, 7.8, 3.2, 5.7]]);
  // disques et signaux au sol
  const pot = (s, l, L, h = 2.1) => { if (!inn(s)) return; const r = w.rangee(s), y1 = l > BR(s) + .5 ? Math.min(r.h, r.gR) : r.h; let y = y1 + h; for (const t of L) { const k = t.k || 1; w.plaque(ctx, w.rangee(s - .1), l, y + t.h * k / 2, t.tex, t.w * k, t.h * k, false, 0); y += t.h * k + .08; } boxAt(B.metal, r, l, y1 - .3, .09, y - y1 + .3, .09, rgb(0x8f9598)); };
  const D = (v) => ({ ...disque(T, v), k: 1.15 }), d50 = D('50'), d70 = D('70'), dep = D('dep'), ced = { ...disque(T, 'cedez'), k: 1.1 }, vir = { ...triangleVirage(T), k: .8 };
  pot(14112, -1.0, [d70, vir], 2); pot(14112, 19.8, [d70, vir], 2); pot(14384, 27, [d50], 2); pot(14700, 17.2, [ced], 1.9); pot(14896, 27.4, [dep], 2); pot(14990, 18.2, [ced], 1.8); pot(15078, 18.6, [d70], 2.0); pot(15078, .2, [d70], 1.8); pot(15616, 19, [d70, vir], 2); pot(15668, 25.4, [d50], 2); pot(16080, 25.8, [ced], 1.9); pot(16240, 20.8, [d70], 2); pot(16912, 16.6, [d50], 2); pot(17420, 15.2, [d70], 1.8); pot(17728, 20.4, [ced], 2); pot(17790, 19.6, [d70], 2.2);
}

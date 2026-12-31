// ============================================================
// Périph' Rush — Lyon : Croix-Luizet → A42 → La Doua → viaduc du Rhône → péage du périphérique nord → tunnel de Caluire (s 21000 → 24900)
//  d'après photos de rue (Panoramax, Licence Ouverte, 2020 et avril 2026), LiDAR et orthophoto 5 cm de la Métropole de Lyon
// ============================================================
import { rgb, shade, P, band, boxAt } from './geo.js';
import { lyTab, faceA, LY_FIN } from './lyon-track.js';
import { LN_MURS } from './lyon-nord-data.js';
import { disque, cartouche, carre, mention, triangleVirage, plaque71 as pl } from './lyon-panneaux.js';
import { segments } from './lyon-sud.js';
import { musoir } from './lyon-est.js';
import { clamp, lerp } from './utils.js';

const CL = rgb(0xc9c7bf), GR = rgb(0xb4b9bb), GALV = rgb(0xd2d5d6), PI = Math.PI;
const dans = (s, ...L) => L.some(([a, b]) => s >= a && s <= b);
export const NORD0 = 21000, TUN0 = 24515;
// péage : axes des huit couloirs, îlots, abscisse de la barrière
export const PEAGE = { voies: [-9.2, -5.3, -1.4, 2.3, 6.5, 10.85, 15.2, 19.6], ilots: [-7.4, -3.1, .3, 4.3, 8.7, 13, 17.4, 21.8], s: 23989.8, s0: 23966, s1: 24003, ouvertes: [0, 1, 2, 3, 4, 5, 6, 7] };
const BL = (s) => lyTab('BL', s), BR = (s) => lyTab('BR', s), VIA = [22652, 23145];

export function bordsNord(w, ctx) {
  const { rows, B, s0, s1 } = ctx, hh = (r) => r.h, hN = (r) => r.hN, no = (r) => r.NO - 1.75, hors = (s) => s < TUN0 - 1;
  const g = (r) => (hors(r.s) ? BL(r.s) : null); w.dba(ctx, rows, g, hh, -1, .84); w.ouies(ctx, g, hh, -1);
  w.dba(ctx, rows, (r) => (hors(r.s) && faceA(r.s) ? r.NI + .62 : null), hN, 1, .84);
  band(B.muret, rows, (r) => (hors(r.s) && r.NI > -3.4 && BL(r.s) > .3 ? [Math.min(-.1, r.NI + 1.0), r.hN + .8] : null), (r) => (hors(r.s) && r.NI > -3.4 && BL(r.s) > .3 ? [.2, r.h + .8] : null), [.60, .52, .40], 3, 1.2);
  // rives : murets béton, sauf sur le viaduc
  const d = (r) => (dans(r.s, [21000, 21066], [21119, 21501], [21504, 22413], [22419, 22651], [23146, 23327], [23331, 23842], [23852, 23928], [24056, 24415]) ? BR(r.s) : null); w.dba(ctx, rows, d, hh, 1); w.ouies(ctx, d, hh, 1);
  w.dba(ctx, rows, (r) => (dans(r.s, [21310, 21830], [21850, 22300], [22350, 22650], [23146, 23230], [23420, 23610], [23650, 23800], [24240, 24450]) ? no(r) : null), hN, -1, .86);
  if (s1 > VIA[0] && s0 < VIA[1]) for (const [x, y, sg] of [[(r) => BR(r.s) + .12, hh, 1], [(r) => -11.3, hN, -1]]) {   // garde-corps du viaduc : potelets de béton, trois lisses
    const c = rgb(0xa8a497), t = rgb(0xc3c8c9); let av = null;
    for (let s = Math.ceil(Math.max(s0, VIA[0]) / 2.75) * 2.75; s < Math.min(s1, VIA[1]) + 2.75; s += 2.75) { const r = w.rangee(s), q = P(r, x(r), y(r)); if (s < s1) { boxAt(B.concrete, r, x(r) + sg * .05, y(r) - .1, .34, 1.02, .22, c); boxAt(B.concrete, r, x(r) + sg * .02, y(r) - .1, .5, .32, .3, shade(c, .85)); } if (av) for (const h of [.42, .66, .88]) w.barre(B.metal, [av[0], av[1] + h, av[2]], [q[0], q[1] + h, q[2]], .1, t); av = q; }
  }
  segments(w, ctx, LN_MURS);
  for (const [s, l] of [[21118, 11.2], [22413, 14.2], [23331, 10.4]]) if (s >= s0 && s < s1) musoir(w, B, s, l);
  if (s1 > TUN0) tunnel(w, ctx);
}

// ---------- tunnel de Caluire : piédroits clairs, voûte sombre, deux rangées de luminaires orangés ----------
const lum = (s) => { const d = Math.abs(((s % 10) + 10) % 10 - 5) / 5; return .62 + .38 * (1 - d) ** 1.4; };   // 1 sous le luminaire
function tunnel(w, ctx) {
  const V = ctx.B.lumi, s0 = Math.max(ctx.s0, TUN0), s1 = Math.min(ctx.s1, LY_FIN - 1), OR = [1.0, .66, .30], n = Math.ceil((s1 - s0) / 2.5);
  const tubes = [{ y: (r) => r.h, a: .28, b: 13.55, t: [.52, 12.55] }, { y: (r) => r.hN, a: -.12, b: -8.75, t: [-.36, -8.0] }];
  for (const [it, T] of tubes.entries()) {
    const sg = Math.sign(T.b - T.a), H = 5.7, m = (T.a + T.b) / 2, W = Math.abs(T.b - T.a);
    // profil : trottoir, plinthe, piédroit en trois bandes, gousset, plafond
    const pr = [[T.t[0], .02, .05], [T.t[0], .22, .30], [T.a, .24, .16], [T.a, .9, .20], [T.a, 1.0, .30], [T.a, 3.3, .42], [T.a, 3.4, .20], [T.a, H - .6, .15], [T.a + sg * .5, H, .07], [m, H + .12, .06], [T.b - sg * .5, H, .07], [T.b, H - .6, .15], [T.b, 3.4, .20], [T.b, 3.3, .42], [T.b, 1.0, .30], [T.b, .9, .20], [T.b, .24, .16], [T.t[1], .22, .30], [T.t[1], .02, .05]];
    let av = null; for (let i = 0; i <= n; i++) {
      const s = Math.min(s1, s0 + i * 2.5), r = w.rangee(s), k = lum(s), row = pr.map(([l, y, c], j) => { const q = P(r, l, T.y(r) + y), e = c * k * (it ? .8 : 1) * 1.25, jt = 1; return V.v(...q, 0, 0, OR.map((o) => o * e * jt)); });
      if (av) for (let j = 0; j < row.length - 1; j++) V.quad(av[j], row[j], row[j + 1], av[j + 1]); av = row;
    }
    // luminaires, chemins de câbles
    for (let s = Math.ceil((s0 - 5) / 10) * 10 + 5; s < s1; s += 10) { const r = w.rangee(s); for (const f of [.27, .73]) { const l = lerp(T.a, T.b, f); boxAt(V, r, l, T.y(r) + H - .16, .34, .12, 1.5, [2.2, 1.5, .72]); boxAt(V, r, l, T.y(r) + H - .05, .5, .14, 1.7, [.05, .04, .03]); } }
    for (let s = s0; s < s1 - 4; s += 5) for (const f of [.12, .88]) { const l = lerp(T.a, T.b, f), a = w.rangee(s), b = w.rangee(s + 5); w.barre(V, P(a, l, T.y(a) + H - .34), P(b, l, T.y(b) + H - .34), .4, [.075, .05, .028], .07); }
    // joints des panneaux de paroi
    for (let s = Math.ceil(s0 / 5) * 5; s < s1; s += 5) { const r = w.rangee(s); for (const l of [T.a + sg * .012, T.b - sg * .012]) boxAt(V, r, l, T.y(r) + .95, .012, 2.4, .05, [.10, .066, .03]); }
    // accélérateurs, niches de sécurité, sorties de secours
    for (let s = Math.ceil(s0 / 120) * 120 + 40; s < s1; s += 120) { const r = w.rangee(s); for (const f of [.42, .58]) { const l = lerp(T.a, T.b, f); boxAt(V, r, l, T.y(r) + H - 1.05, .95, .95, 3.6, [.16, .11, .06]); boxAt(V, r, l, T.y(r) + H - .98, .8, .8, 3.7, [.02, .015, .01]); } }
    if (!it) for (let s = Math.ceil(s0 / 100) * 100 - 25; s < s1; s += 100) if (s > s0 + 2) { const r = w.rangee(s), l = T.b - .05; boxAt(V, r, l, T.y(r) + .24, .08, 2.5, 2.2, [.02, .30, .11]); boxAt(V, r, l - .05, T.y(r) + .3, .05, 2.2, 1.1, [.45, .42, .34]); boxAt(V, r, l - .3, T.y(r) + 2.95, .6, .42, .1, [.06, 1.1, .42]); boxAt(V, w.rangee(s + 6), l, T.y(r) + .5, .1, 1.7, .9, [.95, .36, .08]); }
    // fond du tube : on ne voit pas au travers
    if (ctx.s1 >= LY_FIN) { const r = w.rangee(LY_FIN - 1), y = T.y(r), c = [.02, .013, .006], q = [[T.a, 0], [T.b, 0], [T.b, H + .2], [T.a, H + .2]].map(([l, h]) => V.v(...P(r, l, y + h), 0, 0, c)); V.quad(...q); }
  }
}

// ---------- éclairage ----------
const TPC = [21012, 21101, 21193, 21281, 21370, 21444, 21513], COUR = [[23820, -24], [23916, 24.5], [24080, 18.9], [24172, -11.6], [24269, 27.4], [24386, 24.6], [24442, -14]];
export function lampesNord(w, ctx, pts) {
  const { B } = ctx, c = rgb(0xa9b0b2), inn = (s) => s >= ctx.s0 && s < ctx.s1;
  const crosse = (s, l, sg, H, av) => { const r = w.rangee(s), y0 = l < -2 ? r.hN : r.h; for (let k = 0; k < 3; k++) boxAt(B.metal, r, l, y0 + H * k / 3, .2 - k * .035, H / 3 + .02, .2 - k * .035, c); let p = P(r, l, y0 + H); for (let k = 1; k <= 4; k++) { const a = k / 4 * PI / 2, q = P(r, l + sg * av * (1 - Math.cos(a)), y0 + H + .9 * Math.sin(a)); w.barre(B.metal, p, q, .09, c); p = q; } boxAt(B.metal, r, l + sg * (av + .35), y0 + H + .84, .9, .12, .3, rgb(0x6f7476)); pts.push(...P(r, l + sg * (av + .3), y0 + H + .75)); };
  for (const s of TPC) if (inn(s)) { const r = w.rangee(s), l = -.6, H = 12.5; for (let k = 0; k < 3; k++) boxAt(B.metal, r, l, r.h + H * k / 3, .24 - k * .045, H / 3 + .02, .24 - k * .045, c); for (const e of [-1, 1]) { w.barre(B.metal, P(r, l, r.h + H - .1), P(r, l + e * 1.7, r.h + H + .25), .08, c); boxAt(B.metal, r, l + e * 2.0, r.h + H + .18, .8, .12, .32, rgb(0x777a7a)); pts.push(...P(r, l + e * 2, r.h + H + .1)); } }
  for (let s = 21605; s < 22620; s += 50.1) if (inn(s)) crosse(s, BR(s) + .75, -1, 10.5, 1.9);
  for (let s = 22654; s < 23145; s += 28.7) if (inn(s)) { crosse(s, 13.1, -1, 8.2, 1.6); crosse(s, -11.85, 1, 8.2, 1.6); }
  for (const [s, l] of [[23192, 19.6], [23240, 19.5], [23290, 19.6], [23350, 13], [23400, 12.4], [23450, 11], [23500, 10.8], [23550, 10.8], [23600, 10.7]]) if (inn(s)) crosse(s, Math.max(l, BR(s) + .7), -1, 10.5, 1.9);
  for (const [s, l] of COUR) if (inn(s)) { const r = w.rangee(s), H = 22, y = l < 0 ? r.hN : r.h; boxAt(B.concrete, r, l, y - 1.2, 1.1, 1.5, 1.1, [.6, .56, .5]); for (let k = 0; k < 5; k++) boxAt(B.metal, r, l, y + H * k / 5, .42 - k * .06, H / 5 + .02, .42 - k * .06, c);
    for (let k = 0; k < 6; k++) { const a = k * PI / 3, q = w.rangee(s + Math.sin(a) * 1.3); w.barre(B.metal, P(r, l, y + H), P(q, l + Math.cos(a) * 1.3, y + H), .06, c); boxAt(B.metal, w.rangee(s + Math.sin(a) * 1.6), l + Math.cos(a) * 1.6, y + H - .28, .5, .32, .5, rgb(0x6f7476)); } for (const e of [-3, 3]) pts.push(...P(r, l + e, y + H - .4)); }
}

// voyant de couloir : flèche verte ou croix rouge, et moyens de paiement
const cacheV = new Map();
function voyant(T, k) {
  if (cacheV.has(k)) return cacheV.get(k); const [ok, t1] = k.split('|'), c = document.createElement('canvas'); c.width = 320; c.height = 144; const g = c.getContext('2d'); g.fillStyle = '#0a0c0e'; g.fillRect(0, 0, 320, 144); g.strokeStyle = '#30363a'; g.lineWidth = 6; g.strokeRect(3, 3, 314, 138); g.lineCap = 'round'; g.lineWidth = 15; g.strokeStyle = ok === '1' ? '#27f07a' : '#ff3328'; g.beginPath();
  if (ok === '1') { g.moveTo(66, 26); g.lineTo(66, 112); g.moveTo(32, 80); g.lineTo(66, 116); g.lineTo(100, 80); } else { g.moveTo(34, 38); g.lineTo(100, 108); g.moveTo(100, 38); g.lineTo(34, 108); } g.stroke();
  g.fillStyle = ok === '1' ? '#1d5aa8' : '#15181b'; g.fillRect(136, 22, 164, 100); g.fillStyle = ok === '1' ? '#fff' : '#3a4046'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '700 40px Arial, Helvetica, sans-serif'; t1.split('/').forEach((t, i, a) => g.fillText(t, 218, 72 + (i - (a.length - 1) / 2) * 42, 150));
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; t.led = true; const o = { tex: t, w: 2.5, h: 1.125 }; cacheV.set(k, o); return o;
}

// ---------- portiques et panneaux ----------
export function portiquesNord(w, ctx) {
  const { B } = ctx, T = w.T, inn = (s) => s >= ctx.s0 && s < ctx.s1, bas = PI, obl = PI * .75;
  const pose = (q, x, y, L) => { for (const t of L) { w.plaque(ctx, w.rangee(q), x, y + t.h / 2, t.tex, t.w, t.h, false, .05); y += t.h + .06; } return y; };
  const lig = (W, t, o = {}) => pl(T, { w: W, h: o.h || .62, t: Array.isArray(t) ? t : [[t, o.g ? .22 : W / 2, .32, o.c || .22, o.g ? 'g' : 'c', o.it ? 1 : 0]], pic: o.pic || [], num: o.num, fl: o.fl || [], fond: o.fond });
  const peri = () => pl(T, { w: 2.9, h: .56, t: [['Périphérique', .62, .3, .21, 'g', 1]], pic: [['anneau', .33, .28, .34]] });
  const V = (W, t, o = {}) => lig(W, t, { fond: 'vert', c: .26, ...o });
  const parisP = (W) => pl(T, { w: W, h: 1.15, fond: 'vert', t: [['PARIS', W / 2 + .35, .38, .3, 'c'], ['(péage)', W / 2 + .35, .84, .22, 'c', 1]], pic: [['aut', .75, .57, .8]] });
  // nez de l'A42
  if (inn(21079)) { w.portique(ctx, 21079, -.7, 18.4, { tube: true, h: 6.4, c: GALV }); const r = w.rangee(21079), y = r.h + 5.4, q = 21078.6; pose(q, 4.5, y, [pl(T, { w: 4.6, h: 1.3, t: [['porte de La Doua', 2.3, .33, .23, 'c', 1]], fl: [[.8, .86, .56, bas], [3.8, .86, .56, bas]] }), V(4.6, 'LYON-CENTRE'), V(4.6, 'ROANNE', { h: .7 }), parisP(4.6), peri()]);
    pose(q, 11.6, y, [pl(T, { w: 4.8, h: 1.5, fond: 'bleu', t: [['Rocade Est', 2.4, .36, .27, 'c', 1]], fl: [[.7, .95, .62, obl], [4.1, .95, .62, obl]] }), lig(4.8, 'GENÈVE', { fond: 'bleu', c: .3, h: .7 }), pl(T, { w: 4.8, h: 1.1, fond: 'bleu', t: [['VILLEFRANCHE', 2.4, .36, .29, 'c'], ['par R.N.', 2.4, .8, .22, 'c', 1]] }), cartouche(T, 'A42', 'rouge')]); }
  // porte de La Doua
  const doua = (s, m, o, num) => { if (!inn(s)) return; w.portique(ctx, s, -.7, 19.4, { tube: true, h: 6.4, c: GALV }); const r = w.rangee(s), y = r.h + 5.4, q = s - .4;
    pose(q, 5.2, y, [pl(T, { w: 5.4, h: 1.35, t: [['porte de la Pape', 2.7, .33, .24, 'c', 1], ...(m ? [[m[0], 2.7, 1.0, .19, 'c', 1]] : [])], fl: [[.8, .86, .58, bas], [4.6, .86, .58, bas]] }), pl(T, { w: 5.4, h: 1.75, fond: 'vert', t: [['PARIS', 3.1, .38, .3, 'c'], ['ROANNE', 3.1, .84, .3, 'c'], ['(péage)', 3.1, 1.34, .22, 'c', 1]], pic: [['aut', 1.1, .8, .9]] }), peri()]);
    pose(q, 12.4, y, [pl(T, { w: 4.8, h: 1.35, t: [['porte de La Doua', 2.4, .33, .24, 'c', 1], ...(m ? [[m[1], 4.6, 1.02, .17, 'd', 1]] : [])], num: num ? ['5', 1.6, .92, .42] : null, fl: [[.7, .86, .58, o], [4.0, .84, .5, o]] }), V(4.8, 'LYON-CENTRE', { h: .68 }), V(4.8, 'ROANNE', { h: .7, c: .28 })]); };
  doua(21997, ['350 m', '350 m'], bas, 0); doua(22304, null, obl, 1);
  // entrée du viaduc, sortie du viaduc
  if (inn(23158)) { w.portique(ctx, 23158, -.7, 18.9, { tube: true, h: 6.4, c: CL }); const r = w.rangee(23158), y = r.h + 5.4, q = 23157.6;
    const f = pose(q, 5.4, y, [pl(T, { w: 4.9, h: 2.35, t: [['porte de Vaise', 2.45, .36, .26, 'c', 1], ['porte de Rochecardon', 2.45, .8, .26, 'c', 1], ['(péage)', 2.45, 1.22, .2, 'c', 1], ['150 m', 2.45, 1.62, .2, 'c', 1]], fl: [[.8, 1.86, .56, bas], [4.1, 1.86, .56, bas]] }), pl(T, { w: 4.2, h: .7, fond: 'vert', t: [['PARIS-ROANNE', 2.4, .36, .27, 'c']], pic: [['aut', .45, .35, .5]] })]);
    const a = carre(T, 'anneau'), D = disque(T, 'pl'), e = mention(T, 'E', .5, .5); w.plaque(ctx, w.rangee(q), 4.7, f + .45, a.tex, a.w * .7, a.h * .7, false, 0); w.plaque(ctx, w.rangee(q), 6.1, f + .3, e.tex, e.w, e.h, false, 0); w.plaque(ctx, w.rangee(q), 6.1, f + 1.3, D.tex, D.w * 1.3, D.h * 1.3, false, 0);
    pose(q, 12.2, y - .15, [pl(T, { w: 5.0, h: 2.6, t: [['porte de la Pape', 2.0, .5, .25, 'g', 1], ['porte de St Clair', 2.0, 1.22, .25, 'g', 1]], num: ['5', .25, .5, .46], fl: [[2.5, 2.1, .62, bas]] })]); const o = pl(T, { w: 1.5, h: .62, num: ['4', .16, .31, .44] }); w.plaque(ctx, w.rangee(q - .05), 10.6, y + 1.22, o.tex, 1.35, .56, false, 0); }
  // panneaux d'approche du péage
  if (inn(22596)) { const r = w.rangee(22596), l = 17; for (const e of [-1.5, 1.5]) boxAt(B.metal, r, l + e, r.h - 3, .16, 6, .16, GALV); pose(22595.8, l, r.h + 2.4, [pl(T, { w: 4.6, h: 2.2, t: [['porte de Vaise', .3, .4, .27, 'g', 1], ['porte de Rochecardon', .3, .86, .27, 'g', 1], ['péage', .3, 1.34, .24, 'g', 1], ['1 400 m', 4.3, 1.82, .24, 'd', 1]] }), pl(T, { w: 4.6, h: .75, fond: 'vert', t: [['PARIS-ROANNE', .95, .38, .3, 'g']], pic: [['aut', .48, .375, .55]] })]); }
  if (inn(23502)) { const r = w.rangee(23502), l = -.1; boxAt(B.metal, r, l, r.h + .6, .3, 3.4, .3, GALV); pose(23501.7, l, r.h + 3.6, [pl(T, { w: 3.7, h: 1.05, t: [['porte de Vaise', 1.85, .33, .23, 'c', 1], ['porte de Rochecardon', 1.85, .73, .23, 'c', 1]] }), pl(T, { w: 3.7, h: 1.1, fond: 'vert', t: [['PARIS', 2.2, .34, .27, 'c'], ['ROANNE', 2.2, .77, .27, 'c']], pic: [['aut', .62, .55, .72]] }), peri()]); }
  const pot = (s, l, L, h = 2.1) => { if (!inn(s)) return; const r = w.rangee(s), y1 = r.h; let y = y1 + h; for (const t of L) { const k = t.k || 1; w.plaque(ctx, w.rangee(s - .1), l, y + t.h * k / 2, t.tex, t.w * k, t.h * k, false, 0); y += t.h * k + .08; } boxAt(B.metal, r, l, y1 - .3, .09, y - y1 + .3, .09, rgb(0x8f9598)); };
  const D = (v, k = 1.15) => ({ ...disque(T, v), k }), men = (t, x = 1.1) => mention(T, t, x, .3), ced = { ...disque(T, 'cedez'), k: 1.1 }, tri = { ...triangleVirage(T), k: .85 };
  pot(21020, 16.6, [D('70')]); pot(21160, 13.2, [D('70')]); pot(21860, 17.7, [D('70')], 2.2); pot(22356, 18.8, [D('50'), tri], 2); pot(22395, 16.6, [D('50')], 2); pot(23172, 19.6, [D('50', 1.35)], 2.2); pot(23340, 11.6, [D('70')], 2);
  pot(23437, 10.7, [men('500 m'), D('50', 1.35)], 2); pot(23690, 11.4, [men('300 m'), D('50', 1.35)], 2); pot(23828, 9.8, [D('50', 1.35)], 2); pot(23893, 13.6, [D('30', 1.35)], 2); pot(24128, 13.2, [D('70')], 2); pot(24485, 14.4, [D('70', 1.3)], 2.2);
  if (inn(23560)) { const r = w.rangee(23560), l = 11.9; for (const e of [-1.2, 1.2]) boxAt(B.metal, r, l + e, r.h - .5, .14, 3, .14, GALV); pose(23559.8, l, r.h + 2.4, [pl(T, { w: 3.6, h: 1.5, fond: 'bleu', t: [['PÉAGE', 1.8, .5, .42, 'c'], ['450 m', 1.8, 1.08, .28, 'c', 1]] })]); }
  // barrière de péage : un voyant par couloir, sur la rive du auvent
  if (inn(PEAGE.s0)) { const r = w.rangee(23980.2), M = ['CB', 'CB', 'CB', 'TÉLÉ/PÉAGE', 'CB/TÉLÉ', 'CB', 'CB/PIÈCES', 'CB']; PEAGE.voies.forEach((l, i) => { const ok = PEAGE.ouvertes.includes(i), t = voyant(T, (ok ? '1|' : '0|') + M[i]); w.plaque(ctx, w.rangee(23980.5 - (l + 37) * .0223), l, r.h + 9.6, t.tex, t.w, t.h, false, .16); const d = disque(T, '30'); if (ok) w.plaque(ctx, w.rangee(23980.4 - (l + 37) * .0223), l, r.h + 8.35, d.tex, d.w * .8, d.h * .8, false, 0); }); }
  // entrée du tunnel
  if (inn(24505)) { const r = w.rangee(24514.9); for (const l of [3.1, 6.4, 9.8]) { const t = voyant(T, '1|70'); w.plaque(ctx, r, l, r.h + 6.5, t.tex, 1.9, .85, false, .14); } const n = pl(T, { w: 5.2, h: .8, t: [['TUNNEL DE CALUIRE', 2.6, .42, .32, 'c']] }); w.plaque(ctx, r, 6.4, r.h + 7.7, n.tex, n.w, n.h, false, .06); }
  // bretelle de Saint-Clair et sens opposé, vus de dos
  const dos = (s, a, b, L) => { if (inn(s)) w.portique(ctx, s, a, b, { tube: true, h: 6.3, c: GR, dos: L }); };
  dos(21285, -15.2, -.9, [[-5, 5, 2.8, 5.8]]); dos(21655, -14.6, -.9, [[-9, 5, 2.8, 5.8], [-3.6, 4, 2.6, 5.8]]); dos(22153, -16.2, -.9, [[-10, 5, 2.8, 5.8], [-4, 4.4, 2.8, 5.8]]); dos(23853, -27.6, -4.6, [[-20, 6, 2.6, 5.8], [-11, 6, 2.6, 5.8]]);
}
void clamp;

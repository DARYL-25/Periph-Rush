// ============================================================
// Périph' Rush — Lyon : sortie du tunnel de Fourvière → pont sur la Saône → centre d'échanges de Perrache → départ (la boucle est fermée)
//  s 35000 → 35793 ≡ 0. D'après photos de rue (Panoramax, Licence Ouverte), LiDAR et orthophoto 5 cm de la Métropole de Lyon.
// ============================================================
import { rgb, shade, P, band, boxAt } from './geo.js';
import { lyTab } from './lyon-track.js';
import { LS_RIVES, LS_SOUS } from './lyon-saone-data.js';
import { disque, plaque71 as pl, mention } from './lyon-panneaux.js';
import { musoir } from './lyon-est.js';
import { tube, glis } from './lyon-caluire.js';
import { itp, rg, pas, sur, ss, dec, murDroit, tubeF, FOUR0, FOUR1 } from './lyon-valvert.js';
import { lerp } from './utils.js';

export const SAO0 = 35000, TETE = 35062.6, FAC0 = 35536, FAC1 = 35785.6;
const PI = Math.PI, BET = rgb(0xb3ada1), BRUN = rgb(0xaa9f90), BRUNH = rgb(0xb5a996), BEIGE = rgb(0xcfc1a4), BLANC = rgb(0xeae6dc), GRIS = rgb(0xa9adad), GALV = rgb(0xb4b9ba), NOIR = [.012, .011, .010];
const BR = (s) => lyTab('BR', s), BL = (s) => lyTab('BL', s), NO = (s) => lyTab('NO', s), NI = (s) => lyTab('NI', s);
const hh = (r) => r.h, hN = (r) => r.hN;

// balustrade de béton beige : piédroit, potelets préfabriqués, main courante
function balus(w, ctx, a, b, x, y, sg, { p = .3, h = 1.05 } = {}) {
  const C = ctx.B.concrete, L = rg(w, ctx, a, b); if (L.length < 2) return; const c = BEIGE, d = shade(BEIGE, .62), e = shade(BEIGE, .16);
  band(C, L, (r) => [x(r), y(r) - .1], (r) => [x(r), y(r) + .24], d, 3, 1); band(C, L, (r) => [x(r), y(r) + .24], (r) => [x(r) + sg * .3, y(r) + .24], shade(c, .8), 3, 1); band(C, L, (r) => [x(r) + sg * .2, y(r) + .24], (r) => [x(r) + sg * .2, y(r) + h - .2], e, 3, 1);
  band(C, L, (r) => [x(r) - sg * .04, y(r) + h - .2], (r) => [x(r) - sg * .04, y(r) + h], shade(c, .92), 3, 1); band(C, L, (r) => [x(r) - sg * .04, y(r) + h], (r) => [x(r) + sg * .36, y(r) + h], shade(c, 1.12), 3, 1); band(C, L, (r) => [x(r) + sg * .36, y(r) + h], (r) => [x(r) + sg * .36, y(r) - .3], c, 3, 1);
  pas(ctx, a, b, p, (s) => { const r = w.rangee(s); boxAt(C, r, x(r) + sg * .1, y(r) + .24, .16, h - .44, .13, c); });
}
// rive et sous-face du pont : dalle, caisson, corniche
function tablier(w, ctx, a, b, xg, xd, ep) {
  const C = ctx.B.concrete, L = rg(w, ctx, a, b, 5), c = shade(BET, .86); if (L.length < 2) return;
  for (const [x, y, s] of [[xd, hh, 1], [xg, hN, -1]]) { band(C, L, (r) => [x(r) - s * .7, y(r) + .02], (r) => [x(r), y(r) + .02], shade(c, .8), 3, 1); band(C, L, (r) => [x(r), y(r) + .1], (r) => [x(r), y(r) - .75], c, 3, 1); band(C, L, (r) => [x(r), y(r) - .75], (r) => [x(r) - s * 1.9, y(r) - .95], shade(c, .45), 3, 1); band(C, L, (r) => [x(r) - s * 1.9, y(r) - .95], (r) => [x(r) - s * 2.3, y(r) - ep(r.s)], shade(c, .72), 3, 1); }
  band(C, L, (r) => [xd(r) - 2.3, r.h - ep(r.s)], (r) => [xg(r) + 2.3, r.hN - ep(r.s)], shade(c, .5), 3, 1);
}
// mât d'éclairage à couronne octogonale
function grandMat(w, ctx, s, l, y, h, pts) {
  if (!(s >= ctx.s0 && s < ctx.s1)) return; const M = ctx.B.metal, r = w.rangee(s), c = rgb(0x8d9290);
  boxAt(ctx.B.concrete, r, l, y - .5, 3.2, .95, 3.2, shade(BET, .95)); for (let k = 0; k < 5; k++) boxAt(M, r, l, y + h * k / 5, .52 - k * .07, h / 5 + .02, .52 - k * .07, c);
  for (let k = 0; k < 8; k++) { const a = k * PI / 4, b = a + PI / 4, q = (t, R) => P(dec(r, Math.sin(t) * R), l + Math.cos(t) * R, y + h + .1); w.barre(M, q(a, 1.55), q(b, 1.55), .5, rgb(0x5d625f), .34); w.barre(M, q(a, 0), q(a, 1.5), .16, c); if (pts && k % 2) pts.push(...P(dec(r, Math.sin(a) * 1.55), l + Math.cos(a) * 1.55, y + h - .1)); }
}

const epP = (s) => 1.7 + 1.2 * Math.max(Math.exp(-(((s - 35235) / 14) ** 2)), Math.exp(-(((s - 35291) / 14) ** 2)));

export function bordsSao(w, ctx) {
  const { B, s0, s1, rows } = ctx, C = B.concrete, M = B.metal, inn = (s) => s >= s0 && s < s1, br = (r) => BR(r.s), bl = (r) => BL(r.s), no = (r) => NO(r.s);
  // ---------- tête du tunnel : la rue passe au-dessus ----------
  if (s0 < TETE) { tubeF(w, ctx, FOUR0, FOUR1); tube(w, ctx, 35000, TETE - .3, 1); } if (inn(35000)) boxAt(B.lumi, w.rangee(35000.4), (NI(35000) + NO(35000)) / 2, w.rangee(35000).hN, NI(35000) - NO(35000) + 2.4, 8, .1, [.012, .009, .005]);
  if (inn(TETE)) {
    const r = w.rangee(TETE), y = r.h, bt = shade(BET, 1.0), bx = (l0, l1, y0, y1, d, ep, c, V = C) => boxAt(V, dec(r, d), (l0 + l1) / 2, y0, l1 - l0, y1 - y0, ep, c);
    bx(-24.5, 13, 13.05, 14.95, .1, .5, bt); bx(-24.5, 13, 14.9, 15.05, .15, .75, shade(bt, 1.2)); bx(-24.5, 13, 13.3, 13.45, .8, 1.7, shade(bt, .9));
    bx(-.9, .28, y - .5, 13.1, 0, .7, bt); bx(-9.0, -7.4, r.hN - .5, 13.1, 0, .7, bt); bx(-24.5, -19.7, r.hN - .5, 13.1, 0, .7, shade(bt, .92)); bx(11.4, 13, y - .5, 13.1, 1.2, 3, shade(bt, .92)); bx(10.55, 11.5, y - .5, 13.1, 0, .6, bt);
    bx(-7.6, -.8, y - .5, 14.05, 3, 6.4, shade(bt, .82)); for (let k = 0; k < 7; k++) bx(-8.4, -.6, 14.05, 14.5, .8 + k * .85, .32, shade(BLANC, 1.05)); bx(-8.5, -.5, 13.85, 14.1, 3, 6.7, shade(bt, 1.15));
    for (const d of [.9, 2.4, 3.9, 5.4]) { bx(-.79, -.76, y + 1.2, y + 4.6, d, 1.1, [.05, .05, .05]); }
    for (let l = -24; l <= 12.8; l += 1.6) boxAt(M, dec(r, .1), l, 15.0, .07, .65, .07, shade(GRIS, .7)); boxAt(M, dec(r, .1), -5.7, 15.62, 37.4, .08, .08, shade(GRIS, .8));
    // gabarit et feux d'affectation du tube d'en face
    for (const l of [-11.6, -14.4, -17.4]) bx(l - .5, l + .5, 13.2, 14.1, .45, .25, [.03, .03, .033], M);
  }
  // mur banché à gauche, garde-corps au-dessus
  murDroit(w, ctx, 35063, 35112, () => -21.3, (r) => lerp(12.4, 9.2, ss(35066, 35112, r.s)), { sg: -1, c: [1.25, 1.18, 1.05], sv: 2 });
  { const L = rg(w, ctx, 35063, 35100), y = (r) => lerp(12.4, 9.2, ss(35066, 35112, r.s)); for (let i = 0; i + 1 < L.length; i++) { const p = L[i], q = L[i + 1]; for (const e of [.55, 1.05]) w.barre(M, P(p, -21.6, y(p) + e), P(q, -21.6, y(q) + e), .07, GRIS); boxAt(M, p, -21.6, y(p), .07, 1.05, .07, GRIS); } }
  // ---------- terre-plein : deux parapets brun-beige ----------
  const cp = (h, c = BRUN) => [h, c];
  w.dba(ctx, rows, (r) => (r.s >= 35068 && r.s <= 35530 ? BL(r.s) + .06 : null), hh, -1, ...cp(.86)); w.dba(ctx, rows, (r) => (r.s >= 35068 && r.s <= 35530 ? Math.min(NI(r.s) + .32, BL(r.s) - .75) : null), hN, 1, ...cp(.86));
  band(B.muret, rows, (r) => (r.s >= 35165 && r.s <= 35530 ? [NI(r.s) + .7, r.hN + .52] : null), (r) => (r.s >= 35165 && r.s <= 35530 ? [BL(r.s) - .35, r.h + .52] : null), shade(BRUN, .6), 5, 1.7);
  if (inn(35067)) { musoir(w, B, 35067, .3); }
  // ---------- rive droite ----------
  if (inn(35082)) musoir(w, B, 35082, 9.7); glis(w, ctx, sur(35086, 35152), (r) => br(r) + .05, hh, -1, GALV);
  { const b = (a, z) => (r) => (r.s >= a && r.s <= z ? BR(r.s) + .02 : null); w.dba(ctx, rows, b(35151, 35330), hh, 1, .82, BRUN); balus(w, ctx, 35151, 35330.5, (r) => br(r) + .95, hh, 1);
    if (inn(35334)) musoir(w, B, 35334, 8.75); glis(w, ctx, sur(35336, 35452), (r) => br(r) + .02, hh, -1, shade(GALV, .45)); balus(w, ctx, 35336, 35454, (r) => br(r) + .62, hh, 1);
    w.dba(ctx, rows, b(35454, 35518), hh, 1, .38, BRUNH); }
  // ---------- pont sur la Saône et rampes ----------
  balus(w, ctx, 35130, 35395, (r) => no(r) - 1.55, hN, -1, { p: .6 }); w.dba(ctx, rows, (r) => (r.s >= 35130 && r.s <= 35395 ? NO(r.s) - .55 : null), hN, -1, .7, BRUN); balus(w, ctx, 35404, 35470, (r) => no(r) - 1.3, hN, -1, { p: .6 }); w.dba(ctx, rows, (r) => (r.s > 35404 && r.s <= 35532 ? NO(r.s) - .5 : null), hN, -1, .7, BRUN);
  tablier(w, ctx, 35153, 35331, (r) => no(r) - 2.0, (r) => br(r) + 1.36, epP); tablier(w, ctx, 35333.4, 35397, (r) => no(r) - 2.0, (r) => br(r) + 1.02, () => 1.35); tablier(w, ctx, 35402.5, 35456, (r) => no(r) - 1.75, (r) => br(r) + 1.02, () => 1.2);
  // piles : deux dans la Saône, évasées ; palées sur les quais
  const pile = (s, y0, ev, ls) => { if (!inn(s)) return; const r = w.rangee(s), top = Math.min(r.h, r.hN) - epP(s) + .1, c = shade(BET, .82); for (const l of ls) { boxAt(C, r, l, y0, 3.6, (top - y0) * .35, 2.2, shade(c, .85)); for (const e of [-1, 1]) { const A = (k) => P(dec(r, e * k), l, 0); const a = A(.5), b = A(ev ? 4.6 : .7), q = (p, dl, y) => [p[0] + r.rx * dl, y, p[2] + r.rz * dl]; w.barre(C, q(a, 0, y0 + (top - y0) * .3), q(b, 0, top), ev ? 3.2 : 2.8, c, ev ? 1.1 : 1.5); } } };
  pile(35235, -4, 1, [-7.5, 6.5]); pile(35291, -4, 1, [-7.5, 6.5]); for (const s of [35178, 35202, 35325]) pile(s, 0, 0, [-7.8, 7]); for (const s of [35345, 35365, 35385, 35405]) pile(s, 1.5, 0, [-6.8, 4.6]);
  // culées sur les quais
  for (const [s, y0] of [[35153.6, 3], [35455, 2]]) if (inn(s)) { const r = w.rangee(s); boxAt(C, r, (NO(s) + BR(s)) / 2 - .3, y0, BR(s) - NO(s) + 2, Math.min(r.h, r.hN) - y0 - .4, 1, shade(BET, .8)); }
  // garde-corps des bretelles voisines (rives lues dans le LiDAR)
  voisins(w, ctx);
  // ---------- musoir et murs devant Perrache ----------
  { const Q = rg(w, ctx, 35519.5, FAC0, 2.5); band(C, Q, (r) => [8.95, r.h - .1], (r) => [8.95, r.h + .34], shade(BET, .7), 3, 1); band(C, Q, (r) => [8.95, r.h + .34], (r) => [9.75, r.h + .34], shade(BET, .62), 3, 1); band(C, Q, (r) => [9.75, r.h + .34], (r) => [9.75, r.h - .1], shade(BET, .7), 3, 1); if (inn(35521)) boxAt(M, w.rangee(35521), 9.35, w.rangee(35521).h, .36, 1.1, .36, rgb(0xb3201c)); }
  murDroit(w, ctx, 35505, FAC0, (r) => BL(r.s) - .42, (r) => r.h + lerp(.9, 3.7, ss(35505, 35530, r.s)), { B: 'tag', c: [1, 1, 1], su: 13, sv: 5.2 }); murDroit(w, ctx, 35505, FAC0, (r) => BL(r.s) - .5, (r) => r.h + lerp(.9, 3.7, ss(35505, 35530, r.s)), { sg: -1, c: [1.1, 1.05, .95] });
  murDroit(w, ctx, 35520, FAC0, (r) => lerp(15.2, 17.6, ss(35520, 35534, r.s)), (r) => lerp(4.0, 5.4, ss(35520, 35534, r.s)), { B: 'tag', c: [1, 1, 1], su: 13, sv: 5.2 });
  if (s1 > 35500) perrache(w, ctx);
}
export function voisins(w, ctx) {
  for (const L of LS_RIVES) rive(w, ctx, L, L.length / 3);
  // sous-faces des tabliers voisins
  const { V, I } = LS_SOUS, C = ctx.B.concrete, c = shade(BET, .42); if (!w._sous) { const N = V.length / 3; w._sous = []; for (let i = 0; i < N; i++) w._sous.push(tr100(w, V[3 * i], V[3 * i + 2])); }
  for (let i = 0; i < I.length; i += 3) if (w._sous[I[i]] === ctx.k) { const q = [0, 1, 2].map((j) => { const k = 3 * I[i + j]; return C.v(V[k], V[k + 1] - 1.12, V[k + 2], 0, 0, c); }); C.tri(q[0], q[2], q[1]); }
}
const tr100 = (w, x, z) => { let b = 0, m = 1e9; for (let s = 35050; s < 35860; s += 10) { const k = s % 35793, p = (w._pt ||= {})[k] ||= w.rangee(k), d = (p.x - x) ** 2 + (p.z - z) ** 2; if (d < m) { m = d; b = k; } } return Math.floor(b / 100); };
// parapet beige et rive d'un tablier voisin : points x,y,z tous les 2 m ; n'est construit que dans le tronçon de son milieu
function rive(w, ctx, L, n) {
  const C = ctx.B.concrete, c = BEIGE; if (!w._rives) w._rives = new Map(); let k = w._rives.get(L); if (!k) { k = []; for (let i = 0; i < n; i++) k.push(tr100(w, L[3 * i], L[3 * i + 2])); w._rives.set(L, k); }
  const pt = (i, d, y) => { const a = Math.max(0, i - 1), b = Math.min(n - 1, i + 1), x = L[3 * b] - L[3 * a], z = L[3 * b + 2] - L[3 * a + 2], l = Math.hypot(x, z) || 1; return [L[3 * i] - z / l * d, L[3 * i + 1] + y, L[3 * i + 2] + x / l * d]; };
  const pr = [[-.17, .02, .7], [-.17, .82, .95], [.17, .82, 1.12], [.17, -.55, .95], [.17, -1.25, .5]];
  for (let i = 0; i + 1 < n; i++) if (k[i] === ctx.k) { for (let j = 0; j < pr.length - 1; j++) { const [a, ya, e] = pr[j], [b, yb] = pr[j + 1]; const q = [pt(i, a, ya), pt(i + 1, a, ya), pt(i + 1, b, yb), pt(i, b, yb)].map((p) => C.v(...p, i, j, shade(c, e))); C.quad(...q); } if (i % 2) w.barre(C, pt(i, 0, .05), pt(i, 0, .82), .4, shade(c, .85)); }
}

// ---------- centre d'échanges de Perrache ----------
function perrache(w, ctx) {
  const { B, s0, s1 } = ctx, C = B.concrete, M = B.metal, inn = (s) => s >= s0 && s < s1, W = shade(BLANC, 1.0), G = shade(BLANC, .84);
  const faca = (S, dir, pil, inter, L0, L1) => {   // dir : +1 = façade d'entrée (vue en arrivant), −1 = façade de sortie
    const r = w.rangee(S), bx = (l0, l1, y0, y1, d, ep, c, V = C) => boxAt(V, dec(r, d * dir), (l0 + l1) / 2, y0, l1 - l0, y1 - y0, ep, c);
    // deux étages pleins à fentes horizontales
    const fentes = [[15.0, 15.45], [18.75, 19.2]]; let y = 12.95; for (const [a, b] of [...fentes, [21.7, 21.7]]) { bx(L0, L1, y, a, .2, 1.2, W); y = b; }
    for (const [a, b] of fentes) { bx(L0, L1, a, b, .75, .3, NOIR); for (let l = L0 - .2; l < L1 + 1; l += 4.62) bx(Math.max(L0, l), Math.min(L1, l + 1.35), a, b, .2, 1.18, W); }
    for (const h of [14.2, 16.9, 20.3]) bx(L0, L1, h, h + .05, -.42, .06, shade(W, .62)); for (let l = L0 + 9.2; l < L1; l += 9.24) bx(l - .04, l + .04, 13, 21.7, -.42, .05, shade(W, .55)); bx(L0 - .1, L1 + .1, 21.7, 21.95, .3, 1.7, shade(W, 1.12));
    for (let l = L0 + 4; l < L1 - 4; l += 2.4) bx(l - .04, l + .04, 21.9, 23.2, 1, .07, GRIS, M); for (const h of [22.6, 23.2]) bx(L0 + 4, L1 - 4, h, h + .07, 1, .07, GRIS, M);
    bx(L0, L1, 12.75, 12.95, 7, 14, [.05, .047, .042]);   // sous-face
    for (let d = 2; d < 14; d += 1.5) bx(L0, L1, 12.35, 12.8, d, .35, [.075, .07, .06]);
    // piliers
    for (const l of pil) { bx(l - .55, l + .55, -4, 12.95, .1, 1.5, G); bx(l - .57, l + .57, 9.0, 9.08, .1, 1.52, shade(G, .5)); }
    for (const l of inter) bx(l - .3, l + .3, -4, 9, .1, .8, G);
    // bandeau blanc du niveau des bus, fond sombre
    for (let i = 0; i < pil.length - 1; i++) { bx(pil[i] + .5, pil[i + 1] - .5, 6.85, 9.0, 0, .35, W); bx(pil[i] + .5, pil[i + 1] - .5, 6.8, 7.0, 7, 14, [.05, .046, .04]); }
    bx(L0 + 5, L1 - 6, 8.4, 13, 14, .3, [.022, .021, .02]); return bx;
  };
  if (inn(FAC0)) {
    const bx = faca(FAC0, 1, [-38, -18.95, .12, 19.05], [-28.4, -9.3, 9.65], -43.6, 25.2), r = w.rangee(FAC0);
    // gaines de ventilation
    for (const l of [-13.7, -5.1]) { const n = 12, R = .78, y = 8.95, z = (a, d, R1 = R) => P(dec(r, d), l + Math.cos(a) * R1, y + Math.sin(a) * R1); for (let k = 0; k < n; k++) { const a = k / n * 2 * PI, b = (k + 1) / n * 2 * PI, c = shade(BLANC, .55 + .4 * Math.max(0, Math.sin(a))); C.quad(...[z(a, -1.5), z(b, -1.5), z(b, 3), z(a, 3)].map((p) => C.v(...p, 0, 0, c))); C.quad(...[z(a, -1.5), z(b, -1.5), z(b, -1.5, .62), z(a, -1.5, .62)].map((p) => C.v(...p, 0, 0, shade(BLANC, .9)))); C.quad(...[z(a, -1.2, .64), z(b, -1.2, .64), z(b, -1.2, 0), z(a, -1.2, 0)].map((p) => C.v(...p, 0, 0, NOIR))); }
      for (let k = 0; k < 5; k++) { const e = lerp(.42, 1.0, ss(0, 1, k / 4)); bx(l - e, l + e, 9.7 + k * .65, 9.7 + (k + 1) * .65 + .02, 1.6, e * 1.6, shade(BLANC, .7)); } }
    bx(-.1, .35, 4.3, 4.75, -.72, .05, rgb(0x2a78b8), M); bx(9.45, 9.85, 4.0, 4.4, -.36, .05, rgb(0x2a78b8), M);
    // fonds des baies voisines : elles s'enfoncent dans le noir
    for (const [a, b] of [[-37.5, -28.7], [-28.1, -19.5], [9.95, 18.5]]) { bx(a, b, 1.1, 1.3, 17, 34.5, [.06, .058, .055]); bx(a, b, .8, 6.85, 34, .3, NOIR); for (const l of [a, b]) bx(l - .1, l + .1, .8, 6.9, 17, 34, [.10, .09, .075]); }
    bx(-18.4, -9.6, -3.6, -3.42, 17, 34.5, [.06, .058, .055]); bx(-18.4, -9.6, -4, 6.85, 34, .3, NOIR); for (const l of [-18.4, -9.6]) bx(l - .1, l + .1, -4, 6.9, 17, 34, [.10, .09, .075]);
  }
  if (inn(FAC1)) {
    const bx = faca(FAC1, -1, [-36.7, -17.7, 0.05, 20.1], [-27.1, -8.1, 10.75], -43.4, 26.6);
    bx(-36.2, -18.2, 1.8, 6.9, 0, .4, G); bx(.5, 10.5, 1.65, 6.9, 0, .5, shade(G, .85)); bx(-17.2, -.4, 1.75, 3.2, 0, .4, G); bx(-17.2, -.4, 3.2, 6.9, 1.2, .3, NOIR);
    for (const [a, b] of [[-36.2, -27.4], [-26.8, -18.2], [-17.2, -8.4], [11, 19.6]]) { bx(a, b, -4, 6.9, 12, .3, NOIR); bx(a, b, -3.62, -3.42, 6, 12.5, [.07, .068, .064]); }
  }
  // ---------- traversée : deux files entre murs peints, plafond dans le noir, lampes à droite ----------
  const A = FAC0 + .3, Z = FAC1 - .2, a = Math.max(s0, A), b = Math.min(s1, Z); if (b - a < .5) return; const V = B.lumi, n = Math.ceil((b - a) / 2);
  const jour = (s) => .62 * Math.exp(-(s - A) / 6) + .62 * Math.exp(-(Z - s) / 8), lam = (s) => { const d = ((s - 35546) % 12.2 + 12.2) % 12.2, m = Math.min(d, 12.2 - d); return Math.exp(-((m / 2.6) ** 2)); };
  for (const [xa, xb, y, e0] of [[(s) => BL(s) - .42, (s) => BR(s) + .42, hh, 1], [(s) => NO(s) - 1.35, (s) => NI(s) + .32, hN, .7]]) {
    let av = null; for (let i = 0; i <= n; i++) { const s = lerp(a, b, i / n), r = w.rangee(s), y0 = y(r), j = jour(s), L = lam(s), g = xa(s), d = xb(s), pe = e0 === 1 ? .55 : .35;
      const G = (e, k) => [.52 * e * k, .46 * e * k, .35 * e * k], D = e0 === 1 ? (h) => .045 + j + .62 * L * Math.exp(-((h - 3.6) ** 2) / 5) : () => .04 + j, O = (h) => .042 + j + .10 * L * (h > 1 ? 1 : .8);
      const pr = [[g + .45, .02, G(O(0), .5)], [g + .45, .2, G(O(0), .55)], [g, .22, G(O(0), .42)], [g, 1.0, G(O(1), .48)], [g, 2.6, G(O(2.6), .85)], [g, 2.7, G(O(2.6), 1.0)], [g, 4.75, G(O(4), .8)], [g + .25, 5.0, G(O(4), .1)], [d - .25, 5.0, G(O(4), .1)], [d, 4.75, G(D(4.7), .8)], [d, 3.6, G(D(3.6), 1)], [d, 2.7, G(D(2.7), 1)], [d, 2.6, G(D(2.6), .82)], [d, 1.0, G(D(1), .5)], [d, .22, G(D(.3), .5)], [d - pe - .35, .2, G(D(.3), .7)], [d - pe - .35, .02, G(D(.2), .4)]];
      const row = pr.map(([l, h, c]) => V.v(...P(r, l, y0 + h), 0, 0, c)); if (av) for (let q = 0; q < row.length - 1; q++) V.quad(av[q], row[q], row[q + 1], av[q + 1]); av = row; }
  }
  pas(ctx, 35546, Z - 2, 12.2, (s) => { const r = w.rangee(s), l = BR(s) + .3; boxAt(V, r, l, r.h + 3.55, .22, .42, .3, [2.7, 2.35, 1.25]); boxAt(V, r, l + .02, r.h + 3.97, .3, .06, .38, [.05, .045, .035]); });
  pas(ctx, A + 3, Z - 1, 4.4, (s) => { const r = w.rangee(s), j = .03 + .25 * jour(s); boxAt(V, r, (BL(s) + BR(s)) / 2, r.h + 4.72, BR(s) - BL(s) + .8, .3, .5, [.6 * j, .55 * j, .42 * j]); boxAt(V, r, (NO(s) + NI(s)) / 2 - .5, r.hN + 4.72, NI(s) - NO(s) + 1.6, .3, .5, [.4 * j, .36 * j, .28 * j]); });
}

// ---------- tranchée au pied du viaduc courbe : premiers mètres du parcours ----------
export function tranchee(w, ctx, debut) {   // debut : tronçon 0 ; sinon la fin du tour (s 35785 → 35793)
  const { B } = ctx, C = B.concrete, a = debut ? 0 : FAC1, b = debut ? 40 : 35793, L = rg(w, ctx, a, b, 2.5), u = (r) => (debut ? r.s : r.s - 35793), W1 = [1, 1, 1];
  if (L.length < 2) return;
  const xd = (r) => (debut ? lyTab('SR', r.s) + 1.62 : lerp(10.2, 10.12, 0)), yd = (r) => (u(r) < 34 ? 2.2 : lerp(2.2, 3.5, ss(34, 40, u(r))));
  band(B.mur, L, (r) => [xd(r), r.h - .1], (r) => [xd(r) + .1, yd(r)], W1, 7, 6); band(B.muret, L, (r) => [xd(r) - .1, yd(r)], (r) => [xd(r) + .55, yd(r) + .02], BET, 5, 1.7); band(B.muret, L, (r) => [xd(r) - .1, yd(r) - .28], (r) => [xd(r) - .1, yd(r)], shade(BET, .9), 5, 1.7);
  band(C, L, (r) => [xd(r) - .95, r.h - .05], (r) => [xd(r) - .95, r.h + .2], shade(BET, .6), 3, 1); band(C, L, (r) => [xd(r) - .95, r.h + .2], (r) => [xd(r) + .02, r.h + .22], shade(BET, .72), 3, 1);
  // mur de gauche, plein jusqu'au viaduc, puis il s'abaisse
  const xg = (r) => .32, yg = (r) => (u(r) < 26 ? 2.35 : lerp(2.35, r.h + .84, ss(26, 35, u(r))));
  band(B.mur, L, (r) => [xg(r), r.h - .1], (r) => [xg(r), yg(r)], W1, 7, 6); band(B.mur, L, (r) => [xg(r) - .6, r.hN - .1], (r) => [xg(r) - .6, yg(r)], W1, 7, 6); band(B.muret, L, (r) => [xg(r) - .62, yg(r)], (r) => [xg(r) + .04, yg(r)], BET, 5, 1.7); band(C, L, (r) => [xg(r) + .42, r.h - .02], (r) => [xg(r), r.h + .16], shade(BET, .6), 3, 1);
  // tablettes en porte-à-faux des deux côtés
  const T = rg(w, ctx, a, debut ? 20 : b, 2.5); if (T.length > 1) { const e = (r) => lerp(3.45, 3.7, ss(-8, 20, u(r))); band(C, T, (r) => [.1, 2.35], (r) => [e(r), 2.45], shade(BET, .22), 3, 1); band(C, T, (r) => [e(r), 2.45], (r) => [e(r), 3.0], shade(BET, .75), 3, 1); band(C, T, (r) => [e(r), 3.0], (r) => [.1, 3.0], shade(BET, .8), 3, 1); band(C, T, (r) => [9.3, 2.1], (r) => [9.3, 2.9], shade(BET, .7), 3, 1); band(C, T, (r) => [9.3, 2.1], (r) => [10.4, 2.1], shade(BET, .22), 3, 1); band(C, T, (r) => [9.3, 2.9], (r) => [10.6, 2.95], shade(BET, .85), 3, 1); }
  if (!debut) return;
  voisins(w, ctx);
}

// ---------- éclairage ----------
export function lampesSao(w, ctx, pts) {
  const M = ctx.B.metal, inn = (s) => s >= ctx.s0 && s < ctx.s1, c = rgb(0x8f9592);
  grandMat(w, ctx, 35099, 17, 9.4, 29, pts); grandMat(w, ctx, 35187, -16.3, 5.2, 31, pts); grandMat(w, ctx, 35326, -16.3, 4.6, 31, pts); grandMat(w, ctx, 35449, 12.2, 6.5, 29, pts);
  for (const s of [35150, 35184, 35218, 35252, 35286, 35320, 35374, 35408]) if (inn(s)) { const l = s < 35331 ? BR(s) + 1.2 : BR(s) + .9, r = w.rangee(s); if (s === 35320) continue; for (let k = 0; k < 3; k++) boxAt(M, r, l, r.h + 3 * k, .2 - k * .04, 3.02, .2 - k * .04, c); w.barre(M, P(r, l, r.h + 8.9), P(r, l - 1.6, r.h + 9.3), .08, c); boxAt(M, r, l - 1.95, r.h + 9.24, .75, .13, .3, rgb(0x6d7274)); pts.push(...P(r, l - 1.95, r.h + 9.15)); }
}

// ---------- panneaux ----------
export function portiquesSao(w, ctx) {
  const { B } = ctx, T = w.T, M = B.metal, on = (s) => s >= ctx.s0 && s < ctx.s1, bas = PI, obl = PI * .75, dr = PI / 4, gr = rgb(0xaeb2ae);
  const pose = (q, x, y, L) => { for (const t of L) { w.plaque(ctx, w.rangee(q), x, y + t.h / 2, t.tex, t.w, t.h, false, .05); y += t.h + .06; } return y; };
  const D = (v, k = 1.15) => ({ ...disque(T, v), k }), pot = (s, l, L, h = 2.1, y0) => { if (!on(s)) return; const r = w.rangee(s), y1 = y0 ?? r.h; let y = y1 + h; for (const t of L) { const k = t.k || 1; w.plaque(ctx, w.rangee(s - .1), l, y + t.h * k / 2, t.tex, t.w * k, t.h * k, false, 0); y += t.h * k + .08; } boxAt(M, r, l, y1 - .4, .09, y - y1 + .4, .09, rgb(0x8f9598)); };
  // barrière et balises de la sortie du quai
  if (on(35090)) { const r = w.rangee(35090); boxAt(M, r, 11.0, r.h - .2, .5, 1.4, .5, rgb(0x2f6aa0)); for (let k = 0; k < 9; k++) boxAt(M, r, 11.0 + .02 * k, r.h + 1.1 + k * .62, .13, .62, .13, k % 2 ? rgb(0xb3201c) : rgb(0xe9e8e2)); }
  pot(35112, BR(35112) + .6, [D('70')], 2); pot(35140, -1.4, [D('70')], 1.2);
  if (on(35150)) { const r = w.rangee(35150), l = BR(35150) + 3.4; for (const e of [-1.2, 1.2]) boxAt(M, r, l + e, r.h - 2.2, .13, 6.9, .13, GALV); pose(35149.8, l, r.h + 2.0, [pl(T, { w: 3.4, h: 2.05, t: [['LYON-CENTRE', 1.7, .38, .28, 'c'], ['PERRACHE', 1.7, .84, .26, 'c'], ['LA CONFLUENCE', 1.7, 1.28, .26, 'c']], fl: [[2.9, 1.66, .5, dr]] })]); }
  pot(35280, -.28, [{ ...mention(T, '400 m', 1.0, .3) }, D('50', 1.35)], 1.35);
  // potence au nez de la sortie de Lyon-Centre
  if (on(35344)) { const r = w.rangee(35344), y = r.h; boxAt(M, r, 9.55, y - .6, .62, 8.3, .62, gr); boxAt(M, r, 9.0, y + 7.1, 14.2, .55, .5, gr); const q = 35343.5;
    pose(q, 4.7, y + 5.75, [pl(T, { w: 5.6, h: .95, t: [['LYON PART-DIEU', 2.8, .36, .24, 'c']], fl: [[1.1, .7, .36, bas], [4.5, .7, .36, bas]] }), pl(T, { w: 5.6, h: 1.05, fond: 'vert', t: [['MARSEILLE', 3.3, .55, .36, 'c']], cart: ['A7', .85, .53] })]);
    pose(q, 14.1, y + 5.9, [pl(T, { w: 3.7, h: 2.0, t: [['LYON-CENTRE', 1.85, .36, .29, 'c'], ['PERRACHE', 1.85, .82, .26, 'c'], ['LA CONFLUENCE', 1.85, 1.26, .26, 'c']], fl: [[1.85, 1.66, .42, obl]] })]); }
  pot(35432, -.28, [D('pl', 1.15)], 1.5);
  if (on(35458)) { const r = w.rangee(35458), y = r.h; boxAt(M, r, 11.8, y - .5, .55, 8.0, .55, gr); boxAt(M, r, 6.1, y + 6.95, 11.9, .5, .5, gr); const q = 35457.5;
    pose(q, 4.65, y + 5.7, [pl(T, { w: 6.0, h: 1.9, fond: 'vert', t: [['MARSEILLE', 3.5, .55, .38, 'c']], cart: ['A7', .95, .55], fl: [[1.3, 1.4, .56, bas], [4.7, 1.4, .56, bas]] })]); pose(q, 9.9, y + 5.7, [pl(T, { w: 3.3, h: 1.9, t: [['PERRACHE', 1.65, .5, .3, 'c'], ['GARE', 1.65, 1.0, .26, 'c']], fl: [[1.65, 1.5, .46, bas]] })]); }
  if (on(35782)) { const r = w.rangee(35782); w.plaque(ctx, r, BR(35782) + .12, r.h + 2.6, D('50').tex, .8, .8, false, .05); }
}
export { itp, NI };

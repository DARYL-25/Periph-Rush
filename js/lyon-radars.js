// ============================================================
// Périph' Rush — v88 : radars automatiques du tour de Lyon et leurs panneaux d'annonce.
// Emplacements et sens : jeu de données « Radars automatiques » (data.gouv.fr, Licence Ouverte) ; positions de la tourelle
// de Parilly et de deux panneaux d'annonce relevées sur les photos de rue de mars et août 2026 (Panoramax).
//  s : abscisse · c : côté ('m' terre-plein, 'd' rive droite) · t : 'tourelle' | 'cabine' · a : abscisse de l'annonce · ac : son côté
// ============================================================
import { rgb, shade, boxAt } from './geo.js';
import { speedLimitTexture } from './signs.js';

export const LY_RADARS = [
  { s: 2090, c: 'd', t: 'cabine', a: 1842, ac: 'd', seul: 1, name: 'M7 · La Mulatière' },
  { s: 13893, c: 'm', t: 'tourelle', a: 13581.5, ac: 'm', name: 'D383 · Parilly' },
  { s: 18970, c: 'm', t: 'cabine', a: 18600, ac: 'm', name: 'D383 · Villeurbanne' },
  { s: 28392, c: 'd', t: 'cabine', dl: -1.35, dy: .05, a: 28262, ac: 'm', name: 'Périphérique nord · Rochecardon' },
  { s: 33196, c: 'd', t: 'cabine', a: 32890, ac: 'd', name: 'M6 · tunnel de Fourvière' },
];
// sens opposé (simples cabines vues de dos) : Pierre-Bénite, Villeurbanne, Rochecardon — celui de Gerland a été démonté en 2024
const OPPOSE = [[6285, 'NO'], [28424, 'NO']];

// panneau d'annonce : bandeaux gris foncé, ondes, moto et voiture noires sur fond blanc
function annonce(T) {
  if (annonce.t) return annonce.t; const W = 384, H = 640, cv = Object.assign(document.createElement('canvas'), { width: W, height: H }), g = cv.getContext('2d'), k = '#16181a', G = '#3d4549';
  g.fillStyle = G; g.beginPath(); g.roundRect(0, 0, W, H, 18); g.fill(); g.fillStyle = '#f3f4f2'; g.fillRect(10, 104, W - 20, H - 218);
  g.fillStyle = '#f3f4f2'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '700 37px Arial, sans-serif'; g.fillText('Pour votre sécurité', W / 2, 54, W - 30); g.fillText('contrôles', W / 2, H - 78); g.fillText('automatiques', W / 2, H - 36);
  g.strokeStyle = k; g.lineCap = 'butt'; g.lineWidth = 15; g.fillStyle = k; g.beginPath(); g.arc(44, 318, 17, 0, 7); g.fill(); for (const r of [52, 92, 132]) { g.beginPath(); g.arc(40, 318, r, -.72, .72); g.stroke(); }
  // voiture de face
  g.beginPath(); g.moveTo(212, 408); g.lineTo(232, 352); g.quadraticCurveTo(236, 342, 248, 342); g.lineTo(316, 342); g.quadraticCurveTo(328, 342, 332, 352); g.lineTo(352, 408); g.quadraticCurveTo(364, 414, 364, 428); g.lineTo(364, 470); g.lineTo(200, 470); g.lineTo(200, 428); g.quadraticCurveTo(200, 414, 212, 408); g.fill(); g.fillRect(206, 466, 30, 26); g.fillRect(328, 466, 30, 26);
  g.fillStyle = '#f3f4f2'; g.beginPath(); g.moveTo(232, 402); g.lineTo(247, 358); g.lineTo(317, 358); g.lineTo(332, 402); g.closePath(); g.fill(); for (const x of [224, 340]) { g.beginPath(); g.arc(x, 436, 11, 0, 7); g.fill(); } g.fillRect(256, 438, 52, 10);
  // moto et son pilote, de profil
  g.strokeStyle = g.fillStyle = k; g.lineWidth = 11; for (const x of [218, 334]) { g.beginPath(); g.arc(x, 276, 27, 0, 7); g.stroke(); } g.lineCap = 'round'; g.lineWidth = 15; g.beginPath(); g.moveTo(218, 276); g.lineTo(256, 240); g.lineTo(304, 236); g.lineTo(334, 276); g.stroke(); g.beginPath(); g.moveTo(250, 262); g.lineTo(306, 262); g.lineTo(312, 234); g.lineTo(252, 236); g.fill();
  g.lineWidth = 22; g.beginPath(); g.moveTo(262, 226); g.lineTo(286, 178); g.stroke(); g.lineWidth = 12; g.beginPath(); g.moveTo(286, 182); g.lineTo(310, 210); g.lineTo(326, 206); g.stroke(); g.beginPath(); g.moveTo(264, 228); g.lineTo(296, 238); g.lineTo(284, 268); g.stroke(); g.beginPath(); g.arc(300, 152, 19, 0, 7); g.fill();
  const t = new T.CanvasTexture(cv); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return (annonce.t = { tex: t });
}
function rappel(T) { if (rappel.t) return rappel.t; const cv = Object.assign(document.createElement('canvas'), { width: 256, height: 72 }), g = cv.getContext('2d'); g.fillStyle = '#f3f4f2'; g.fillRect(0, 0, 256, 72); g.strokeStyle = '#16181a'; g.lineWidth = 5; g.strokeRect(5, 5, 246, 62); g.fillStyle = '#16181a'; g.font = '700 46px Arial, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('RAPPEL', 128, 39); const t = new T.CanvasTexture(cv); t.colorSpace = T.SRGBColorSpace; return (rappel.t = { tex: t }); }

const GC = rgb(0xa9adae), SOMBRE = rgb(0x131518), BLANC = rgb(0xe8eaea), MAT = rgb(0x2a2d30);
// pièce extrudée en travers de la route : profil [avance, hauteur] fermé, demi-largeur e
function extrusion(V, r, lat, y, P, e, c, cf = c) {
  const q = (a, h, l) => [r.x + r.rx * (lat + l) - r.tx * a, y + h, r.z + r.rz * (lat + l) - r.tz * a], n = P.length;   // avance positive vers le trafic qui arrive
  for (let i = 0; i < n; i++) { const a = P[i], b = P[(i + 1) % n], av = a[0] > .1 && b[0] > .1; V.quad(V.v(...q(...a, -e), 0, 0, av ? cf : c), V.v(...q(...a, e), 1, 0, av ? cf : c), V.v(...q(...b, e), 1, 1, av ? cf : c), V.v(...q(...b, -e), 0, 1, av ? cf : c)); }
  let mx = 0, my = 0; for (const p of P) { mx += p[0] / n; my += p[1] / n; }
  for (const s of [-1, 1]) for (let i = 0; i < n; i++) { const a = P[i], b = P[(i + 1) % n], A = V.v(...q(...a, s * e), 0, 0, c), B = V.v(...q(...b, s * e), 1, 0, c), M = V.v(...q(mx, my, s * e), 0, 1, c); if (s > 0) V.quad(A, M, M, B); else V.quad(B, M, M, A); }
}
function tourelle(w, ctx, s, lat, y) {
  const V = ctx.B.metal, r = w.rangee(s); boxAt(V, r, lat, y, .55, .25, .55, GC); boxAt(V, r, lat, y + .25, .26, 2.0, .30, MAT);
  const P = []; for (let i = 0; i <= 8; i++) { const a = Math.PI * i / 8; P.push([Math.cos(a) * .27, 1.42 + Math.sin(a) * .22]); } for (let i = 0; i <= 8; i++) { const a = Math.PI * (1 + i / 8); P.push([Math.cos(a) * .27, .20 + Math.sin(a) * .20]); }
  extrusion(V, r, lat, y + 2.18, P, .23, BLANC, SOMBRE);
  const f = w.rangee(s - .29); for (const [h, t] of [[1.16, .24], [.70, .30], [.28, .22]]) boxAt(V, f, lat, y + 2.18 + h, .32, t, .03, rgb(0x2f3a42)); for (const d of [-.16, .16]) { const q = w.rangee(s + d); for (const l of [-1, 1]) boxAt(V, q, lat + l * .235, y + 2.18 + .45, .012, .55, .05, rgb(0x6d7377)); }
}
function cabine(w, ctx, s, lat, y, dos) {
  const V = ctx.B.metal, r = w.rangee(s), f = (d) => w.rangee(s + (dos ? d : -d)); boxAt(V, r, lat, y, .72, .22, .8, rgb(0x9a9a94)); boxAt(V, r, lat, y + .22, .56, 1.62, .66, GC); boxAt(V, r, lat, y + 1.84, .62, .07, .72, shade(GC, .8));
  for (const [h, t] of [[1.36, .30], [.98, .30], [.62, .26]]) boxAt(V, f(.345), lat, y + h, .36, t, .03, SOMBRE); for (const l of [-.235, .235]) for (let i = 0; i < 7; i++) boxAt(V, f(.34), lat + l, y + .58 + i * .17, .075, .085, .025, i % 2 ? rgb(0xf0a818) : SOMBRE); boxAt(V, f(.34), lat, y + .32, .34, .16, .02, rgb(0xd6d9d8));
}
// rive droite : juste derrière la glissière ; terre-plein : entre les deux murets
const cote = (w, r, c) => (c === 'm' ? { l: Math.min(-.62, (r.NI + .1) / 2), y: r.h + .05 } : { l: w.track.ramps.libre(r.s, true).lat + 1.5, y: Math.max(r.h, Math.min(r.gR, r.h + 1.2)) - .05 });
export function radarsLyon(w, ctx) {
  const T = w.T, V = ctx.B.metal, inn = (s) => s >= ctx.s0 && s < ctx.s1;
  for (const R of LY_RADARS) {
    if (inn(R.s)) { const r = w.rangee(R.s), k = cote(w, r, R.c), l = k.l + (R.dl || 0), y = R.dy == null ? k.y : r.h + R.dy; (R.t === 'tourelle' ? tourelle : cabine)(w, ctx, R.s, l, y); }
    if (inn(R.a)) { const r = w.rangee(R.a), { l, y } = cote(w, r, R.ac), q = w.rangee(R.a - .12), h = R.seul ? 2.3 : 3.15, d = speedLimitTexture(T, w.track.limite(R.s));
      boxAt(V, r, l, y, .11, h + 1.55, .11, GC); w.plaque(ctx, q, l, y + h + .8, annonce(T).tex, .96, 1.6); if (!R.seul) { w.plaque(ctx, q, l, y + h - .46, d.tex, .84, .84, false, 0); w.plaque(ctx, q, l, y + h - 1.02, rappel(T).tex, .8, .225, false, .03); } else if (inn(R.a + 64)) { const s2 = R.a + 64, r2 = w.rangee(s2), k = cote(w, r2, R.ac); boxAt(V, r2, k.l, k.y, .09, 3.0, .09, GC); w.plaque(ctx, w.rangee(s2 - .1), k.l, k.y + 2.75, d.tex, .84, .84, false, 0); w.plaque(ctx, w.rangee(s2 - .1), k.l, k.y + 2.2, rappel(T).tex, .8, .225, false, .03); } }
    if (R.seul && inn(R.a + 64) && !inn(R.a)) { const s2 = R.a + 64, r2 = w.rangee(s2), k = cote(w, r2, R.ac), d = speedLimitTexture(T, w.track.limite(R.s)); boxAt(V, r2, k.l, k.y, .09, 3.0, .09, GC); w.plaque(ctx, w.rangee(s2 - .1), k.l, k.y + 2.75, d.tex, .84, .84, false, 0); w.plaque(ctx, w.rangee(s2 - .1), k.l, k.y + 2.2, rappel(T).tex, .8, .225, false, .03); }
  }
  for (const [s, k] of OPPOSE) if (inn(s)) { const r = w.rangee(s); cabine(w, ctx, s, r[k] - 1.6, Math.min(r.hN, Math.max(r.gL, r.hN - 1)), true); }
}

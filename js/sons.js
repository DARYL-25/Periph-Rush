// ============================================================
// Périph' Rush — bruitages (v57), calculés une fois au chargement puis joués en boucle ou à la demande.
// Aucun enregistrement : bruits de roulement et de vent stéréo mis en forme bande par bande, chocs par modes amortis,
// avertisseurs à membrane, crissement par adhérence-glissement. Chaque fonction renvoie [gauche, droite?].
// ============================================================
import { engineCore, MOTEURS } from './moteur-son.js';

export const SR = 44100;
const TAU = Math.PI * 2;
function alea(seed) { let s = seed | 0 || 1; return () => { s = (s * 1664525 + 1013904223) | 0; return s / 2147483648; }; }
function biq(type, f, q, g = 0) {
  const w = TAU * f / SR, c = Math.cos(w), al = Math.sin(w) / (2 * q), A = Math.pow(10, g / 40); let b0, b1, b2, a0, a1, a2;
  if (type === 'lp') { b0 = b2 = (1 - c) / 2; b1 = 1 - c; a0 = 1 + al; a1 = -2 * c; a2 = 1 - al; }
  else if (type === 'hp') { b0 = b2 = (1 + c) / 2; b1 = -(1 + c); a0 = 1 + al; a1 = -2 * c; a2 = 1 - al; }
  else if (type === 'bp') { b0 = al; b1 = 0; b2 = -al; a0 = 1 + al; a1 = -2 * c; a2 = 1 - al; }
  else { b0 = 1 + al * A; b1 = -2 * c; b2 = 1 - al * A; a0 = 1 + al / A; a1 = -2 * c; a2 = 1 - al / A; }
  let x1 = 0, x2 = 0, y1 = 0, y2 = 0; b0 /= a0; b1 /= a0; b2 /= a0; a1 /= a0; a2 /= a0;
  return (x) => { const y = b0 * x + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2; x2 = x1; x1 = x; y2 = y1; y1 = y; return y; };
}
const rms = (a) => { let e = 0; for (let i = 0; i < a.length; i++) e += a[i] * a[i]; return Math.sqrt(e / a.length) || 1; };
const niveau = (chs, v) => { const k = v / Math.max(...chs.map(rms)); for (const a of chs) for (let i = 0; i < a.length; i++) a[i] *= k; return chs; };
const crete = (chs, v) => { let m = 1e-9; for (const a of chs) for (let i = 0; i < a.length; i++) m = Math.max(m, Math.abs(a[i])); for (const a of chs) for (let i = 0; i < a.length; i++) a[i] *= v / m; return chs; };
// boucle sans couture : la fin est fondue dans le début
function boucle(gen, sec, fondu = 0.35) {
  const n = Math.round(sec * SR), f = Math.round(fondu * SR), a = gen(n + f), o = new Float32Array(n);
  for (let i = 0; i < n; i++) o[i] = a[i];
  for (let i = 0; i < f; i++) { const k = i / f; o[i] = a[i] * Math.sin(k * Math.PI / 2) + a[n + i] * Math.cos(k * Math.PI / 2); }
  return o;
}
// bruit mis en forme : somme de bandes [type, fréquence, Q, gain, profondeur de fluctuation, vitesse (Hz)]
function bruit(bandes, sec, seed) {
  return [0, 1].map((ch) => boucle((n) => {
    const o = new Float32Array(n);
    bandes.forEach(([ty, f, q, g, dep = 0, sp = 1], k) => {
      const r = alea(seed + ch * 977 + k * 131), r2 = alea(seed + k * 57), F = biq(ty, f * (ch ? 1.02 : 0.98), q), F2 = ty === 'lp' || ty === 'hp' ? biq(ty, f, q) : null; let e = 0, t = 0, c = 0;
      const step = SR / (sp * 4), al = 1 - Math.exp(-TAU * sp / SR);
      for (let i = 0; i < n; i++) { if (c-- <= 0) { t = r2(); c = step; } e += (t - e) * al; let y = F(r()); if (F2) y = F2(y); o[i] += y * g * Math.max(0, 1 + e * dep * 2); }
    }); return o;
  }, sec));
}
export const B = {
  // grondement de caisse et cavité du pneu (sous 400 Hz)
  route_bas: () => niveau(bruit([['lp', 75, 0.7, 5.5, 0.35, 3], ['bp', 125, 1.1, 2.2, 0.3, 5], ['bp', 224, 5, 2.0, 0.25, 4], ['bp', 330, 1.6, 0.9, 0.2, 6]], 7, 11), 0.2),
  // bande de roulement : le « bruit d'autoroute », bosse large vers 800-1000 Hz
  route_haut: () => niveau(bruit([['bp', 620, 0.9, 1.0, 0.18, 7], ['bp', 950, 1.1, 1.25, 0.16, 9], ['bp', 1700, 0.8, 0.42, 0.2, 8], ['bp', 3400, 0.7, 0.13, 0.2, 6]], 6.3, 23), 0.2),
  eau: () => niveau(bruit([['bp', 1400, 0.6, 0.6, 0.25, 6], ['bp', 3200, 0.6, 1.0, 0.35, 11], ['hp', 5200, 0.7, 0.5, 0.45, 14]], 5.7, 37), 0.2),
  vent: () => niveau(bruit([['lp', 160, 0.7, 3.2, 0.6, 0.9], ['bp', 330, 0.7, 1.4, 0.55, 1.7], ['bp', 800, 0.7, 0.5, 0.45, 2.3], ['bp', 1900, 0.6, 0.16, 0.5, 3.1]], 9.1, 41), 0.2),
  ville: () => niveau(bruit([['lp', 90, 0.7, 4, 0.4, 0.3], ['bp', 240, 0.6, 1.2, 0.4, 0.4], ['bp', 700, 0.6, 0.45, 0.3, 0.6]], 11, 53), 0.2),
  // pluie : nappe douce + gouttes individuelles
  pluie: () => {
    const base = bruit([['bp', 1500, 0.5, 0.5, 0.1, 1], ['hp', 3800, 0.7, 0.55, 0.1, 1.4]], 6, 61), r = alea(5);
    base.forEach((a) => { const n = a.length; for (let k = 0; k < 2600; k++) { const i0 = Math.floor((r() + 1) / 2 * n), f = 900 + Math.pow((r() + 1) / 2, 2) * 4200, g = Math.pow((r() + 1) / 2, 4) * 0.9, d = 0.0012 + 0.002 * (r() + 1); for (let i = 0; i < d * 6 * SR; i++) a[(i0 + i) % n] += g * Math.exp(-i / (d * SR)) * Math.sin(TAU * f * i / SR); } });
    return niveau(base, 0.16);
  },
  pluie_toit: () => {                                        // sur le pavillon : tapotement sourd
    const n = Math.round(5 * SR), r = alea(9), chs = [new Float32Array(n), new Float32Array(n)];
    for (let k = 0; k < 1500; k++) { const i0 = Math.floor((r() + 1) / 2 * n), f = 260 + (r() + 1) * 420, g = 0.1 + Math.pow((r() + 1) / 2, 3), p = (r() + 1) / 2, d = 0.004 + 0.006 * (r() + 1); for (let i = 0; i < d * 5 * SR; i++) { const y = g * Math.exp(-i / (d * SR)) * (Math.sin(TAU * f * i / SR) + 0.4 * Math.sin(TAU * f * 2.7 * i / SR) + (i < 40 ? r() * 0.8 : 0)); chs[0][(i0 + i) % n] += y * (1 - p * 0.7); chs[1][(i0 + i) % n] += y * (0.3 + p * 0.7); } }
    return niveau(chs, 0.14);
  },
  // crissement : gomme qui accroche et glisse, hauteur instable, deux pneus
  crissement: () => niveau([0, 1].map((c) => boucle((n) => {
    const o = new Float32Array(n), r = alea(71 + c), bp = biq('bp', 1500, 0.6), nz = biq('bp', 2300, 0.7); let p = 0, q = 0, f = 0, g = 0, a = 0;
    for (let i = 0; i < n; i++) { if (i % 500 === 0) { f = r(); g = r(); } a += (f - a) * 0.0012; const fr = (c ? 830 : 760) * (1 + a * 0.09); p += fr / SR; q += fr * 1.487 / SR; const x = (p % 1) * 2 - 1, y = (q % 1) * 2 - 1; const am = 0.75 + 0.25 * g; o[i] = bp((Math.tanh(x * 2.4) * 0.8 + y * 0.35) * am) + nz(r()) * 0.55; } return o;
  }, 2.3, 0.25)), 0.2),
  // frottement contre la glissière : tôle qui racle
  raclage: () => niveau([0, 1].map((c) => boucle((n) => {
    const o = new Float32Array(n), r = alea(83 + c), F = [[410, 9], [930, 12], [1480, 14], [2350, 16], [3900, 9]].map(([f, q]) => biq('bp', f * (1 + c * 0.03), q)), bas = biq('bp', 130, 1); let e = 0, k = 0;
    for (let i = 0; i < n; i++) { if (r() > 0.9975) k = 0.6 + 0.6 * r(); k *= 0.9988; e = 0.35 + k; const x = r() * e; let y = bas(x) * 1.6 + x * 0.1; for (const f of F) y += f(x) * 1.5; o[i] = y; } return o;
  }, 2.7, 0.3)), 0.2),
  // passage d'un véhicule voisin : roulement extérieur
  passage: () => niveau(bruit([['lp', 140, 0.7, 1.6, 0.2, 2], ['bp', 480, 0.7, 0.8, 0.2, 5], ['bp', 980, 0.9, 1.3, 0.2, 8], ['bp', 2200, 0.7, 0.4, 0.2, 9]], 4.1, 97).slice(0, 1), 0.2),
};
// boucle moteur à régime fixe (véhicules voisins) : nombre entier de cycles
export function boucleMoteur(type, rpm, load, cycles) {
  const C = MOTEURS[type], len = Math.round(cycles * 120 / rpm * SR), warm = Math.round(0.4 * SR), f = Math.round(0.05 * SR), A = new Float32Array(warm + len + f), Bb = new Float32Array(warm + len + f), e = engineCore(SR, C, rpm);
  e.set(rpm, load); e.process(A, Bb, A.length, rpm, load, 0, 0, 0);
  const o = new Float32Array(len); for (let i = 0; i < len; i++) o[i] = A[warm + i] + Bb[warm + i] * 0.8;
  for (let i = 0; i < f; i++) { const k = i / f; o[i] = o[i] * k + (A[warm + len + i] + Bb[warm + len + i] * 0.8) * (1 - k); }
  return niveau([o], 0.2);
}
// avertisseurs : membrane + pavillon ; boucle tenue de 1 s (fréquences entières : aucune couture)
export function klaxon(freqs, { dur = 0.5, brillance = 2600, q = 1.1, sale = 0.02 } = {}) {
  const n = SR, r = alea(freqs[0] | 0), F1 = biq('pk', brillance, q, 14), F2 = biq('pk', brillance * 0.42, 1.6, 7), F3 = biq('hp', 260, 0.7), F4 = biq('lp', 6200, 0.7), a = new Float32Array(2 * n);
  for (let i = 0; i < 2 * n; i++) { let x = 0; for (const f of freqs) { const p = (f * i / SR) % 1; x += p < dur ? Math.sin(Math.PI * p / dur) * 1.5 - 0.6 : -0.6 + 0.35 * Math.sin(TAU * (p - dur) * 3); } a[i] = F4(F3(F2(F1(Math.tanh(x * 0.9))))) + r() * sale; }
  return niveau([a.slice(n)], 0.2);
}
const modes = (o, i0, L, noise, r) => { for (const [f, d, g] of L) { const N = Math.min(o.length - i0, Math.round(d * 7 * SR)), ph = r() * 3; for (let i = 0; i < N; i++) o[i0 + i] += g * Math.exp(-i / (d * SR)) * Math.sin(TAU * f * i / SR + ph); } if (noise) { const lp = biq('lp', noise[0], 0.7), N = Math.min(o.length - i0, Math.round(noise[1] * 7 * SR)); for (let i = 0; i < N; i++) o[i0 + i] += lp(r()) * noise[2] * Math.exp(-i / (noise[1] * SR)); } };
export const COUPS = {
  // roue sur un joint : pneu + train roulant + caisse
  joint: () => { const o = new Float32Array(0.35 * SR), r = alea(3); modes(o, 0, [[48, 0.05, 0.9], [83, 0.04, 0.8], [172, 0.018, 0.5], [415, 0.008, 0.22]], [900, 0.009, 1.6], r); return crete([o], 0.8); },
  // choc : enfoncement grave, tôle froissée (grappe d'impacts), plastique, verre qui retombe
  choc: () => { const N = 2.2 * SR | 0, L = new Float32Array(N), R = new Float32Array(N), r = alea(17); const u = () => (r() + 1) / 2;
    for (const o of [L, R]) { modes(o, 0, [[42, 0.13, 1.5], [68, 0.10, 1.2], [118, 0.06, 0.8]], [600, 0.05, 5], r);
      for (let k = 0; k < 46; k++) { const t = Math.pow(u(), 2.2) * 0.42, g = (1 - t * 1.9) * (0.15 + 0.5 * u()), b = 180 + u() * 900; modes(o, t * SR | 0, [[b, 0.02 + 0.03 * u(), g * 0.5], [b * 1.53, 0.018, g * 0.4], [b * 2.71, 0.012, g * 0.3], [b * 4.2, 0.008, g * 0.2]], [1500 + u() * 3500, 0.004 + 0.012 * u(), g * 1.8], r); }
      for (let k = 0; k < 90; k++) { const t = 0.05 + Math.pow(u(), 1.6) * 1.3; modes(o, t * SR | 0, [[3200 + u() * 5200, 0.006 + 0.02 * u(), 0.05 * (1.4 - t)]], null, r); } }
    for (const o of [L, R]) for (let i = 0; i < N; i++) o[i] = Math.tanh(o[i] * 0.9); return crete([L, R], 0.95); },
  tole: () => { const N = 0.7 * SR | 0, o = new Float32Array(N), r = alea(29), u = () => (r() + 1) / 2; modes(o, 0, [[95, 0.05, 1]], [900, 0.02, 2.4], r); for (let k = 0; k < 14; k++) { const t = u() * 0.16, b = 260 + u() * 800; modes(o, t * SR | 0, [[b, 0.03, 0.35], [b * 1.6, 0.02, 0.25], [b * 2.9, 0.012, 0.15]], [3500, 0.006, 0.7], r); } return crete([o], 0.8); },
  // relais de clignotant : lame + boîtier plastique
  tic: () => { const o = new Float32Array(0.06 * SR | 0), r = alea(31); modes(o, 0, [[1850, 0.0022, 0.7], [3300, 0.0014, 0.5], [620, 0.004, 0.35]], [6000, 0.0008, 0.9], r); return crete([o], 0.5); },
  tac: () => { const o = new Float32Array(0.06 * SR | 0), r = alea(33); modes(o, 0, [[1420, 0.0026, 0.7], [2700, 0.0015, 0.4], [480, 0.005, 0.4]], [4500, 0.0009, 0.8], r); return crete([o], 0.5); },
  // appui sur une touche : léger choc mat
  touche: () => { const o = new Float32Array(0.07 * SR | 0), r = alea(35); modes(o, 0, [[310, 0.007, 0.8], [760, 0.004, 0.4]], [2600, 0.0012, 0.5], r); return crete([o], 0.5); },
  boite: () => { const o = new Float32Array(0.12 * SR | 0), r = alea(39); modes(o, 0, [[140, 0.014, 0.8], [330, 0.008, 0.5], [900, 0.003, 0.25]], [1500, 0.003, 0.7], r); return crete([o], 0.5); },
  // souffle d'un véhicule frôlé : onde de pression + turbulence
  souffle: () => { const N = 0.75 * SR | 0, o = new Float32Array(N), r = alea(43), a = biq('lp', 260, 0.7), b = biq('bp', 900, 0.8); for (let i = 0; i < N; i++) { const t = i / SR, e = Math.exp(-Math.pow((t - 0.24) / 0.11, 2)), e2 = Math.exp(-Math.pow((t - 0.27) / 0.075, 2)); o[i] = a(r()) * e * 5 + b(r()) * e2 * 1.3; } return crete([o], 0.7); },
  eclabousse: () => { const N = 0.9 * SR | 0, L = new Float32Array(N), R = new Float32Array(N); [L, R].forEach((o, c) => { const r = alea(47 + c), a = biq('bp', 480, 0.6), b = biq('bp', 2600, 0.6); for (let i = 0; i < N; i++) { const t = i / SR; o[i] = a(r()) * Math.exp(-t / 0.09) * 2.4 + b(r()) * (1 - Math.exp(-t / 0.02)) * Math.exp(-t / 0.2) * (0.7 + 0.3 * Math.sin(t * 90 + c)); } }); return crete([L, R], 0.7); },
  piece: () => { const o = new Float32Array(0.5 * SR | 0), r = alea(51); modes(o, 0, [[1568, 0.07, 0.35], [3140, 0.03, 0.08]], null, r); modes(o, 0.075 * SR | 0, [[2093, 0.1, 0.4], [4190, 0.04, 0.08]], null, r); return crete([o], 0.4); },
};

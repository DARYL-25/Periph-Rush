// v53 — profils réels des bretelles (écartement, hauteur, largeur) : BD TOPO IGN + relevé js/bretelles53.js → js/bretelles-prof.js
// usage : node tools/real/bretelles.mjs   (le tracé doit être chargé AVEC les limites de voies v53)
import fs from 'fs';
import { track as t } from './track-node.mjs';
import { BRET, WEAVE } from '../../js/bretelles53.js';
const L = t.length, N = Math.floor(L), LW = 3.5, IGN = JSON.parse(fs.readFileSync(new URL('../../data/real/bretelles_ign.json', import.meta.url)));
const un = (a, b) => { let d = a - b; if (d > L / 2) d -= L; if (d < -L / 2) d += L; return d; };
const sm = (a, b, x) => { const u = Math.min(1, Math.max(0, (x - a) / (b - a))); return u * u * (3 - 2 * u); };
const J = t.junctions.map((j) => ({ j, K: Math.round(j.s), X: j.kind === 'X', sg: j.kind === 'X' ? 1 : -1, b: BRET[Math.round(j.s)] })).sort((a, b) => a.j.s - b.j.s);
for (const q of J) { const Dj = 240, b = q.b; q.D = Math.max((Math.abs(un(q.j.s, b.n)) * (un(q.j.s, b.n) * q.sg > 0 ? 1 : -1)) + Dj, Math.abs(un(b.b, b.n)) + 130); q.D = Math.round(q.D / 10) * 10; q.end = 1; }
// sortie suivie d'une entrée : les deux bretelles se rejoignent (contre-allée continue), même écart au milieu
for (let i = 0; i < J.length; i++) { const a = J[i], b = J[(i + 1) % J.length]; if (!a.X || b.X) continue; const d = un(b.b.n, a.b.n); if (a.D + b.D <= d) continue; const m = d * a.D / (a.D + b.D); a.cut = b.cut = true; a.D = m; b.D = d - m; a.mate = b; b.mate = a; }
const out = {};
for (const q of J) {
  const { j, b, X, sg } = q, src = IGN[q.K], off = un(j.s, b.n) * sg; // ds IGN (depuis j.s) → ds depuis le musoir : ds + off
  const P = src ? src.pts.map((p) => [p[0] + off, p[1], p[2], p[3]]) : null, B = Math.abs(un(b.b, b.n)), W0 = b.w || LW, Wold = LW * Math.min(Math.max(j.lanes, 1), 2);
  const at = (ds, k) => { if (!P) return k === 1 ? 5 + 9 * sm(B, B + 80, ds) : k === 2 ? 0 : 2; if (ds <= P[0][0]) return P[0][k]; for (let i = 1; i < P.length; i++) if (P[i][0] >= ds) { if (k === 3) return P[i][3]; const u = (ds - P[i - 1][0]) / (P[i][0] - P[i - 1][0]); return P[i - 1][k] + (P[i][k] - P[i - 1][k]) * u; } return P[P.length - 1][k]; };
  const avg = (ds, k, h = 14) => { let s = 0, n = 0; for (let e = -h; e <= h; e += 7) { s += at(ds + e, k); n++; } return s / n; };
  const wAt = (ds) => { const v = Math.min(2, avg(Math.max(ds, B + 25), 3, 28)), wF = Math.max(W0, 4.2 + (v - 1) * 2.4); return W0 + (wF - W0) * sm(-5, B + 30, ds); };
  const Ge = 12 + 2 * Wold, n = Math.ceil(q.D / 10 - .01), st = q.D / n, g = [], w = [];
  for (let i = 0; i <= n; i++) { const ds = i * st; const W = wAt(ds); let G;
    if (ds <= B) G = b.g * Math.pow(ds / B, B > 60 ? 1.15 : 1); else G = Math.max(Math.min(b.g, 1.75 + (ds - B) * .02), b.g + avg(ds, 1) - avg(B, 1) - (W - wAt(B)) * .5);
    G = Math.min(G, Ge - W); if (!q.cut) G += (Ge - W - G) * sm(q.D - 95, q.D, ds); g.push(G); w.push(W); }
  // lissage léger après le nez
  for (let r = 0; r < 2; r++) { const o = g.slice(); for (let i = 1; i < n; i++) if ((i - 1) * st > B) g[i] = (o[i - 1] + 2 * o[i] + o[i + 1]) / 4; }
  q.g = g; q.w = w; q.st = st; q.B = B;
  // hauteur : fraction f entre la chaussée et la cible, forme IGN, pente limitée à 8 %
  const sE = j.s + sg * 240, hE = t.elevationAt(b.n + sg * q.D), hJ = t.elevationAt(j.s), tg = Math.abs(hJ) > 2 ? 0 : t.elevationAt(sE); q.tg = tg;
  const dG = tg - hE, dI = avg(q.D, 2), f = [];
  for (let i = 0; i <= n; i++) { const ds = i * st; let v = Math.abs(dI) > 2 && dI * dG > 0 ? avg(ds, 2) / dI : sm(.12, .95, ds / q.D); if (ds <= B) v = 0; f.push(Math.max(i ? f[i - 1] : 0, Math.min(1, Math.max(0, v)))); }
  f[n] = 1; const mx = .08 * st / Math.max(.5, Math.abs(dG)); for (let i = n - 1; i >= 0; i--) if (i * st > B - 1) f[i] = Math.max(f[i], f[i + 1] - mx); for (let i = 1; i <= n; i++) f[i] = Math.min(f[i], f[i - 1] + Math.max(mx, (1 - f[i - 1]) / (n - i + 1)));
  for (let i = 0; i <= n; i++) if (i * st <= B - 1) f[i] = 0; for (let r = 0; r < 3; r++) { const o = f.slice(); for (let i = 1; i < n; i++) if (o[i]) f[i] = (o[i - 1] + 2 * o[i] + o[i + 1]) / 4; }
  for (let i = 0; i <= n; i++) if (i * st <= B - 1) f[i] = 0;
  q.f = f;
}
for (const q of J) if (q.cut && !q.done) { const m = q.mate, G = Math.min(12 + 0.6 * 7, (q.g.at(-1) + m.g.at(-1)) / 2), W = Math.max(q.w.at(-1), m.w.at(-1)), T = Math.abs(q.tg) < Math.abs(m.tg) ? q.tg : m.tg; for (const a of [q, m]) { const g0 = a.g.at(-1), w0 = a.w.at(-1), n = a.g.length - 1; for (let i = 0; i <= n; i++) { const k = sm(Math.max(a.B, a.D - 80), a.D, i * a.st); a.g[i] += (G - g0) * k; a.w[i] += (W - w0) * k; } a.tg = T; a.done = 1; } }
const r1 = (v) => +v.toFixed(2), rows = [];
for (const q of J) rows.push(`  ${q.K}: { D: ${r1(q.D)}, T: ${r1(q.tg)}, g: [${q.g.map((v) => +v.toFixed(1))}], w: [${q.w.map((v) => +v.toFixed(1))}], f: [${q.f.map((v) => +v.toFixed(2))}] },`);
fs.writeFileSync(new URL('../../js/bretelles-prof.js', import.meta.url), `// GÉNÉRÉ par tools/real/bretelles.mjs — profils des bretelles depuis le musoir (pas régulier D/(n−1)) : écart g, largeur w, montée f vers la cote T\nexport const PROF = {\n${rows.join('\n')}\n};\n`);
console.log(J.length, 'bretelles ; raccordées :', J.filter((q) => q.cut && q.X).map((q) => q.K + '-' + q.mate.K).join(' '));

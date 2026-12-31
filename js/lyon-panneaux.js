// Panneaux relevés sur la M7 (textes et formats d'après photos Panoramax 2017-2026), police routière du jeu
import { drawSignText, signTextWidth, L1, L2 } from './signfont.js';
import { drawArrow } from './signs.js';
const K = 128, cache = new Map(), C = { bleu: ['#1d4f9c', '#fff'], blanc: ['#f4f5f2', '#111'], vert: ['#127548', '#fff'], jaune: ['#f0a81c', '#111'] };
const toile = (w, h) => { const c = document.createElement('canvas'); c.width = Math.round(w); c.height = Math.round(h); return c; };
function fini(T, cv, key, led) { const t = new T.CanvasTexture(cv); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; if (led) t.led = true; const o = { tex: t, w: cv.width / K, h: cv.height / K }; cache.set(key, o); return o; }
// n° de sortie : ovale cerclé, picto « échangeur » et chiffre
function ovale(g, x, y, h, n) { const f = '#111', w = h * 1.5 + signTextWidth(n, h * .52, L1); g.strokeStyle = f; g.lineWidth = h * .07; g.beginPath(); g.roundRect(x, y - h / 2, w, h, h / 2); g.stroke(); g.lineWidth = h * .1; g.beginPath(); g.moveTo(x + h * .42, y + h * .28); g.lineTo(x + h * .42, y - h * .28); g.moveTo(x + h * .62, y + h * .28); g.lineTo(x + h * .62, y - h * .05); g.lineTo(x + h * .9, y - h * .28); g.stroke(); drawSignText(g, n, x + h * 1.12, y, h * .52, f, 'left', L1); return w; }
export function panneauLyon(T, fond, lignes, o = {}) {
  const key = JSON.stringify([fond, lignes, o]); if (cache.has(key)) return cache.get(key);
  const [bg, fg] = C[fond], L = fg === '#fff' ? L2 : L1, W = o.w * K, cap = o.sorties ? 30 : Math.min(38, ...lignes.map(([t]) => 38 * (W - 56) / Math.max(1, signTextWidth(t, 38, L)))), lh = cap * 1.72, tete = o.num ? 58 : 0, bas = o.fl ? 74 : 0, H = 34 + tete + lignes.length * lh + bas + (o.sorties ? 74 : 0);
  const cv = toile(W, H), g = cv.getContext('2d'); g.fillStyle = bg; g.beginPath(); g.roundRect(0, 0, W, H, 16); g.fill(); g.strokeStyle = fg; g.lineWidth = 5; g.beginPath(); g.roundRect(8, 8, W - 16, H - 16, 12); g.stroke();
  let y = 17; const n0 = lignes.length;
  if (n0) { lignes.forEach(([t]) => { drawSignText(g, t, W / 2, y + lh * .5, cap, fg, 'center', L); y += lh; }); }
  if (o.num) { const w = ovale(g, 28, y + 30, 44, o.num); if (o.fl) drawArrow(g, W * .5, y + 40, 62, Math.PI, fg); if (o.dist && !o.sorties) drawSignText(g, o.dist, W - 26, y + 32, 28, fg, 'right', L); void w; y += tete;
    if (o.sorties) { ovale(g, 28, y + 26, 44, o.num2); g.fillStyle = fg; g.fillRect(8, y + 60, W - 16, 4); g.clearRect(0, 0, 0, 0); drawSignText(g, o.dist, W / 2, y + 88, 28, fg, 'center', L); } }
  else if (o.fl) { for (let i = 0; i < o.fl; i++) drawArrow(g, W * (i + .5) / o.fl, y + 36, 64, Math.PI + (o.obl ? .7 : 0), fg); if (o.dist) for (let i = 0; i < o.fl - 1; i++) drawSignText(g, o.dist, W * (i + 1) / o.fl, y + 40, 26, fg, 'center', L); }
  const v = g.createLinearGradient(0, 0, 0, H); v.addColorStop(0, 'rgba(255,255,255,.06)'); v.addColorStop(1, 'rgba(40,34,26,.14)'); g.fillStyle = v; g.fillRect(0, 0, W, H);
  return fini(T, cv, key);
}
export function disque(T, k) {
  const key = 'd' + k; if (cache.has(key)) return cache.get(key); const n = k === 'cedez' ? 122 : 134, cv = toile(n, n), g = cv.getContext('2d'), c = n / 2;
  if (k === 'cedez') { const tri = (r, f) => { g.fillStyle = f; g.beginPath(); for (let i = 0; i < 3; i++) { const a = Math.PI / 2 + i * 2.0944; g.lineTo(c + Math.cos(a) * r, c * .82 + Math.sin(a) * r); } g.closePath(); g.lineJoin = 'round'; g.lineWidth = 8; g.strokeStyle = f; g.stroke(); g.fill(); }; tri(60, '#c1121f'); tri(38, '#f6f6f2'); return fini(T, cv, key); }
  g.fillStyle = '#c1121f'; g.beginPath(); g.arc(c, c, c - 2, 0, 7); g.fill(); g.fillStyle = '#f6f6f2'; g.beginPath(); g.arc(c, c, c * .76, 0, 7); g.fill();
  if (k === 'dep') { for (const [x, f] of [[-22, '#c1121f'], [22, '#111']]) { g.fillStyle = f; g.beginPath(); g.roundRect(c + x - 17, c - 8, 34, 16, 5); g.fill(); g.fillRect(c + x - 10, c - 18, 20, 12); g.fillRect(c + x - 14, c + 6, 7, 7); g.fillRect(c + x + 7, c + 6, 7, 7); } } else if (k === 'pl') { g.fillStyle = '#111'; g.beginPath(); g.roundRect(c - 26, c - 24, 52, 40, 4); g.fill(); g.fillStyle = '#f6f6f2'; g.fillRect(c - 19, c - 17, 38, 13); g.fillStyle = '#111'; g.fillRect(c - 22, c + 14, 11, 9); g.fillRect(c + 11, c + 14, 11, 9); } else drawSignText(g, k, c, c, 50, '#111', 'center', L1);
  return fini(T, cv, key);
}
export function ecranLyon(T, lignes, petit) {
  const key = 'e' + lignes.join() + petit; if (cache.has(key)) return cache.get(key); const W = 5.2 * K, H = 1.95 * K, cv = toile(W, H), g = cv.getContext('2d'); g.fillStyle = '#0a0b0c'; g.fillRect(0, 0, W, H); g.strokeStyle = '#24272a'; g.lineWidth = 10; g.strokeRect(5, 5, W - 10, H - 10); g.fillStyle = '#ffb02e'; g.shadowColor = '#ff9a10'; g.shadowBlur = 8; g.textBaseline = 'middle'; g.font = `600 ${petit ? 44 : 58}px "Courier New", monospace`; lignes.forEach((l, i) => g.fillText(l, 34, H * (i + .5) / lignes.length, W - 60));
  g.shadowBlur = 0; g.globalAlpha = .5; g.fillStyle = '#0a0b0c'; for (let x = 0; x < W; x += 5) g.fillRect(x, 0, 1.4, H); for (let y = 0; y < H; y += 5) g.fillRect(0, y, W, 1.4); return fini(T, cv, key, true);
}

// ---------- v68 : panneaux relevés en 2026 — chaque ligne est une plaque séparée ----------
const it = (g, x, y, f) => { g.save(); g.translate(x, y); g.transform(1, 0, -.21, 1, 0, 0); f(); g.restore(); };   // écriture penchée des mentions locales
export function ligneLyon(T, o) {
  const key = 'l' + JSON.stringify(o); if (cache.has(key)) return cache.get(key); const W = o.w * K, H = o.h * K, cv = toile(W, H), g = cv.getContext('2d'), [bg, fg] = C[o.fond || 'blanc'], L = fg === '#fff' ? L2 : L1;
  g.fillStyle = bg; g.beginPath(); g.roundRect(0, 0, W, H, 9); g.fill(); g.strokeStyle = fg; g.lineWidth = 3.5; g.beginPath(); g.roundRect(5, 5, W - 10, H - 10, 7); g.stroke();
  const y = H / 2;
  if (o.num) { if (/^A/.test(o.num)) { const cw = 34 + signTextWidth(o.num, 34, L2); g.fillStyle = '#c8202a'; g.fillRect(20, y - 30, cw, 60); g.strokeStyle = '#fff'; g.lineWidth = 3; g.strokeRect(20, y - 30, cw, 60); drawSignText(g, o.num, 20 + cw / 2, y, 34, '#fff', 'center', L2); } else ovale(g, 20, y, 50, o.num); if (o.dist) it(g, W - 24, y, () => drawSignText(g, o.dist, 0, 0, 32, fg, 'right', L)); if (o.fl) drawArrow(g, W - 52, y, 74, Math.PI * .75, fg); }
  else if (o.musee) { g.fillStyle = '#7a4a22'; g.fillRect(24, y - 22, 44, 44); g.strokeStyle = '#f4f5f2'; g.lineWidth = 3; g.strokeRect(33, y - 13, 26, 26); g.beginPath(); g.moveTo(46, y - 13); g.lineTo(46, y + 13); g.moveTo(33, y); g.lineTo(59, y); g.stroke(); g.fillStyle = '#111'; g.font = 'italic 600 36px Arial, Helvetica, sans-serif'; g.textBaseline = 'middle'; o.musee.forEach((t, i) => g.fillText(t, 92, H * (i + .5) / o.musee.length + (i ? -3 : 3), W - 106)); }
  else {
    const n = o.t.length, lh = (H - 14 - (o.fl3 ? 62 : 0)) / n, cap = Math.min(lh * .56, 44); o.t.forEach((t, i) => { const yy = 7 + lh * (i + .5), cart = o.cart?.[i]; let x = o.g ? 26 : W / 2; if (cart) { const cw = 98; const tw = signTextWidth(t, cap, L), x0 = (W - cw - 34 - tw) / 2; g.fillStyle = '#1d4f9c'; g.fillRect(x0, yy - lh * .42, cw, lh * .84); g.strokeStyle = '#fff'; g.lineWidth = 2.5; g.strokeRect(x0 + 3, yy - lh * .42 + 3, cw - 6, lh * .84 - 6); drawSignText(g, cart, x0 + cw / 2, yy, cap * .82, '#fff', 'center', L2); drawSignText(g, t, x0 + cw + 34, yy, cap, fg, 'left', L); return; }
      const maxW = W - 44, c2 = Math.min(cap, cap * maxW / Math.max(1, signTextWidth(t, cap, L))); if (o.droit) drawSignText(g, t, x, yy, c2, fg, o.g ? 'left' : 'center', L); else it(g, x, yy, () => drawSignText(g, t, 0, 0, c2, fg, o.g ? 'left' : 'center', L)); });
    if (o.fl3) for (let i = 0; i < 3; i++) { drawArrow(g, W * [.10, .5, .90][i], H - 42, 66, Math.PI * 1.25, fg); if (i < 2) it(g, W * [.30, .70][i], H - 36, () => drawSignText(g, '250 m', 0, 0, 24, fg, 'center', L)); }
  }
  const v = g.createLinearGradient(0, 0, 0, H); v.addColorStop(0, 'rgba(255,255,255,.05)'); v.addColorStop(1, 'rgba(40,34,26,.12)'); g.fillStyle = v; g.fillRect(0, 0, W, H); return fini(T, cv, key);
}
// écran éteint : caisson bleu nuit, modules à peine visibles (état constaté de jour)
export function ecranEteint(T, w, h, picto) {
  const key = 'o' + w + h + picto; if (cache.has(key)) return cache.get(key); const W = w * K, H = h * K, cv = toile(W, H), g = cv.getContext('2d'); g.fillStyle = '#131a24'; g.fillRect(0, 0, W, H); g.strokeStyle = '#05080c'; g.lineWidth = 8; g.strokeRect(4, 4, W - 8, H - 8);
  if (picto) { g.fillStyle = '#26292a'; g.fillRect(W * .035, H * .17, W * .19, H * .44); g.fillStyle = '#1f2327'; for (let j = 0; j < 3; j++) for (let i = 0; i < 15; i++) g.fillRect(W * (.36 + i * .0405), H * (.15 + j * .15), W * .036, H * .115); g.strokeStyle = '#8d9498'; g.lineWidth = 3; g.beginPath(); g.roundRect(W * .44, H * .58, W * .125, H * .28, 6); g.stroke(); }
  else { g.fillStyle = '#1b2129'; for (let j = 0; j < 2; j++) for (let i = 0; i < 12; i++) g.fillRect(W * (.06 + i * .074), H * (.16 + j * .36), W * .064, H * .3); }
  return fini(T, cv, key);
}
// écran de la voie de covoiturage : losange et flèche blancs
export function ecranLosange(T) {
  const key = 'los'; if (cache.has(key)) return cache.get(key); const W = 1.5 * K, H = 1.9 * K, cv = toile(W, H), g = cv.getContext('2d'); g.fillStyle = '#07080c'; g.fillRect(0, 0, W, H); g.strokeStyle = '#f4f7ff'; g.lineWidth = 9; g.strokeRect(12, 12, W - 24, H - 24); const c = W / 2; g.lineWidth = 11; g.beginPath(); g.moveTo(c, 40); g.lineTo(c + 38, 98); g.lineTo(c, 156); g.lineTo(c - 38, 98); g.closePath(); g.stroke(); g.lineWidth = 10; g.beginPath(); g.moveTo(c, 168); g.lineTo(c, 212); g.moveTo(c - 22, 192); g.lineTo(c, 214); g.lineTo(c + 22, 192); g.stroke();
  g.fillStyle = '#07080c'; g.globalAlpha = .45; for (let x = 0; x < W; x += 6) g.fillRect(x, 0, 1.6, H); for (let y = 0; y < H; y += 6) g.fillRect(0, y, W, 1.6); return fini(T, cv, key, true);
}
// virage à gauche (triangle), interdiction de dépasser aux plus de 3,5 t, cartouche M7, rappel
export function triangleVirage(T) { const key = 'tv'; if (cache.has(key)) return cache.get(key); const n = 1.5 * K, cv = toile(n, n), g = cv.getContext('2d'), c = n / 2; const tri = (r, f) => { g.fillStyle = g.strokeStyle = f; g.lineJoin = 'round'; g.lineWidth = 12; g.beginPath(); for (let i = 0; i < 3; i++) { const a = -Math.PI / 2 + i * 2.0944; g.lineTo(c + Math.cos(a) * r, c * 1.2 + Math.sin(a) * r); } g.closePath(); g.stroke(); g.fill(); }; tri(92, '#c1121f'); tri(62, '#f6f6f2'); g.strokeStyle = '#111'; g.lineWidth = 13; g.beginPath(); g.moveTo(c + 20, c * 1.2 + 34); g.quadraticCurveTo(c + 24, c * 1.2 - 4, c - 14, c * 1.2 - 14); g.stroke(); g.fillStyle = '#111'; g.beginPath(); g.moveTo(c - 32, c * 1.2 - 20); g.lineTo(c - 8, c * 1.2 - 30); g.lineTo(c - 12, c * 1.2 + 1); g.fill(); return fini(T, cv, key); }
export function mention(T, t, w = .9, h = .26) { const key = 'mn' + t; if (cache.has(key)) return cache.get(key); const cv = toile(w * K, h * K), g = cv.getContext('2d'); g.fillStyle = '#f4f5f2'; g.fillRect(0, 0, cv.width, cv.height); g.strokeStyle = '#111'; g.lineWidth = 2; g.strokeRect(2, 2, cv.width - 4, cv.height - 4); drawSignText(g, t, cv.width / 2, cv.height / 2, 17, '#111', 'center', L1); return fini(T, cv, key); }
export function cartouche(T, t, rouge) { const key = 'ca' + t + (rouge || ''); if (cache.has(key)) return cache.get(key); const cv = toile((t.length > 3 ? 1.25 : .9) * K, .5 * K), g = cv.getContext('2d'); g.fillStyle = rouge === 'jaune' ? '#e9a52b' : rouge ? '#c8202a' : '#58b7e0'; g.fillRect(0, 0, cv.width, cv.height); g.strokeStyle = '#111'; g.lineWidth = 3; g.strokeRect(3, 3, cv.width - 6, cv.height - 6); drawSignText(g, t, cv.width / 2, cv.height / 2, 32, '#111', 'center', L1); return fini(T, cv, key); }

// ---------- v71 : composition libre (cotes en mètres depuis le coin haut gauche), relevés D383 ----------
export function plaque71(T, o) {
  const key = 'p71' + JSON.stringify(o); if (cache.has(key)) return cache.get(key); const W = o.w * K, H = o.h * K, cv = toile(W, H), g = cv.getContext('2d'), [bg, fg] = C[o.fond || 'blanc'], L = fg === '#fff' ? L2 : L1;
  g.fillStyle = bg; g.beginPath(); g.roundRect(0, 0, W, H, 9); g.fill(); g.strokeStyle = fg; g.lineWidth = 4; g.beginPath(); g.roundRect(6, 6, W - 12, H - 12, 7); g.stroke();
  for (const [t, x, y, c, al, pen] of o.t || []) { const cap = c * K, d = () => drawSignText(g, t, 0, 0, cap, fg, al === 'g' ? 'left' : al === 'd' ? 'right' : 'center', L); if (pen && /[a-z]/.test(t)) { g.font = `italic 600 ${Math.round(cap * 1.32)}px Arial, Helvetica, sans-serif`; g.fillStyle = fg; g.textBaseline = 'middle'; g.textAlign = al === 'g' ? 'left' : al === 'd' ? 'right' : 'center'; g.fillText(t, x * K, y * K); } else if (pen) it(g, x * K, y * K, d); else { g.save(); g.translate(x * K, y * K); d(); g.restore(); } }
  for (const [x, y, c, a] of o.fl || []) drawArrow(g, x * K, y * K, c * K, a, fg);
  for (const [k, x, y, c] of o.pic || []) picto(g, k, x * K, y * K, c * K);
  if (o.num) ovale(g, o.num[1] * K, o.num[2] * K, o.num[3] * K, o.num[0]);
  if (o.cart) { const [t, x, y] = o.cart, l = .78 * K, h = .5 * K; g.fillStyle = '#c4161c'; g.strokeStyle = '#fff'; g.lineWidth = 4; g.beginPath(); g.roundRect(x * K - l / 2, y * K - h / 2, l, h, 5); g.fill(); g.stroke(); drawSignText(g, t, x * K, y * K, .27 * K, '#fff', 'center', L2); }
  const v = g.createLinearGradient(0, 0, 0, H); v.addColorStop(0, 'rgba(255,255,255,.05)'); v.addColorStop(1, 'rgba(40,34,26,.12)'); g.fillStyle = v; g.fillRect(0, 0, W, H); return fini(T, cv, key);
}
// pictogrammes réglementaires : autoroute, voie express, anneau du périphérique
function picto(g, k, x, y, c) {
  const e = c / 2; g.save(); g.translate(x, y); g.fillStyle = k === 'anneau' ? '#2a7fb0' : '#1b63ad'; g.fillRect(-e, -e, c, c); g.strokeStyle = '#fff'; g.lineWidth = c * .035; g.strokeRect(-e + c * .05, -e + c * .05, c * .9, c * .9); g.fillStyle = '#fff';
  const P = (p) => { g.beginPath(); p.forEach(([a, b], i) => g[i ? 'lineTo' : 'moveTo'](a * c, b * c)); g.closePath(); g.fill(); };
  if (k === 'aut' || k === 'afin') { P([[-.30, .36], [-.13, .36], [-.06, -.36], [-.15, -.36]]); P([[.30, .36], [.13, .36], [.06, -.36], [.15, -.36]]); P([[-.38, -.12], [.38, -.12], [.38, -.03], [-.38, -.03]]); P([[-.34, -.03], [-.28, -.03], [-.28, .1], [-.34, .1]]); P([[.34, -.03], [.28, -.03], [.28, .1], [.34, .1]]); if (k === 'afin') { g.strokeStyle = '#d0202a'; g.lineWidth = c * .085; g.beginPath(); g.moveTo(-e * .92, e * .92); g.lineTo(e * .92, -e * .92); g.stroke(); } }
  else if (k === 'voie') { P([[-.33, .22], [-.33, .0], [-.25, -.05], [-.18, -.24], [.18, -.24], [.25, -.05], [.33, .0], [.33, .22], [.24, .22], [.24, .3], [.13, .3], [.13, .22], [-.13, .22], [-.13, .3], [-.24, .3], [-.24, .22]]); g.fillStyle = '#1b63ad'; P([[-.18, -.06], [-.13, -.19], [.13, -.19], [.18, -.06]]); for (const s of [-1, 1]) { g.beginPath(); g.arc(s * .22 * c, .08 * c, .05 * c, 0, 7); g.fill(); } }
  else { g.strokeStyle = '#fff'; g.lineWidth = c * .1; g.beginPath(); g.arc(0, 0, c * .31, .5, 5.6); g.stroke(); g.lineWidth = c * .06; g.beginPath(); g.arc(0, 0, c * .18, .3, 5.9); g.stroke(); }
  g.restore();
}
export function carre(T, k) { const key = 'cr' + k; if (cache.has(key)) return cache.get(key); const n = 1.05 * K, cv = toile(n, n), g = cv.getContext('2d'); picto(g, k, n / 2, n / 2, n); return fini(T, cv, key); }
export function losange(T) { const key = 'prio'; if (cache.has(key)) return cache.get(key); const n = 1.2 * K, cv = toile(n, n), g = cv.getContext('2d'), c = n / 2, q = (r, f) => { g.fillStyle = f; g.beginPath(); g.moveTo(c, c - r); g.lineTo(c + r, c); g.lineTo(c, c + r); g.lineTo(c - r, c); g.closePath(); g.fill(); }; q(c - 2, '#1a1a1a'); q(c - 6, '#f5f5f0'); q(c * .58, '#e2a23a'); return fini(T, cv, key); }
export function chevronBleu(T) { const key = 'chv'; if (cache.has(key)) return cache.get(key); const n = .95 * K, cv = toile(n, n), g = cv.getContext('2d'); g.fillStyle = '#f4f6f7'; g.fillRect(0, 0, n, n); g.fillStyle = '#1f6fae'; g.beginPath(); g.moveTo(n * .18, n * .06); g.lineTo(n * .5, n * .06); g.lineTo(n * .9, n * .5); g.lineTo(n * .5, n * .94); g.lineTo(n * .18, n * .94); g.lineTo(n * .55, n * .5); g.closePath(); g.fill(); return fini(T, cv, key); }
export function interdit(T, k) { // interdiction de tourner
  const key = 'int' + k; if (cache.has(key)) return cache.get(key); const n = 1.05 * K, cv = toile(n, n), g = cv.getContext('2d'), c = n / 2; g.fillStyle = '#c1121f'; g.beginPath(); g.arc(c, c, c - 2, 0, 7); g.fill(); g.fillStyle = '#f6f6f2'; g.beginPath(); g.arc(c, c, c * .76, 0, 7); g.fill(); const s = k === 'g' ? -1 : 1;
  g.save(); g.translate(c, c); g.scale(s, 1); g.strokeStyle = '#111'; g.lineWidth = n * .1; g.beginPath(); g.moveTo(-n * .1, n * .26); g.lineTo(-n * .1, -n * .02); g.quadraticCurveTo(-n * .1, -n * .1, n * .02, -n * .1); g.lineTo(n * .1, -n * .1); g.stroke(); g.fillStyle = '#111'; g.beginPath(); g.moveTo(n * .08, -n * .23); g.lineTo(n * .27, -n * .1); g.lineTo(n * .08, n * .03); g.fill(); g.restore(); g.strokeStyle = '#c1121f'; g.lineWidth = n * .08; g.beginPath(); g.moveTo(c - s * c * .55, c - c * .55); g.lineTo(c + s * c * .55, c + c * .55); g.stroke(); return fini(T, cv, key);
}

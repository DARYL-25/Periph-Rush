// Panneaux relevés sur la M7 (textes et formats d'après photos Panoramax 2017-2026), police routière du jeu
import { drawSignText, signTextWidth, L1, L2 } from './signfont.js';
import { drawArrow } from './signs.js';
const K = 128, cache = new Map(), C = { bleu: ['#1d4f9c', '#fff'], blanc: ['#f4f5f2', '#111'], vert: ['#127548', '#fff'] };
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
  if (k === 'dep') { for (const [x, f] of [[-22, '#c1121f'], [22, '#111']]) { g.fillStyle = f; g.beginPath(); g.roundRect(c + x - 17, c - 8, 34, 16, 5); g.fill(); g.fillRect(c + x - 10, c - 18, 20, 12); g.fillRect(c + x - 14, c + 6, 7, 7); g.fillRect(c + x + 7, c + 6, 7, 7); } } else drawSignText(g, k, c, c, 50, '#111', 'center', L1);
  return fini(T, cv, key);
}
export function ecranLyon(T, lignes, petit) {
  const key = 'e' + lignes.join() + petit; if (cache.has(key)) return cache.get(key); const W = 5.2 * K, H = 1.95 * K, cv = toile(W, H), g = cv.getContext('2d'); g.fillStyle = '#0a0b0c'; g.fillRect(0, 0, W, H); g.strokeStyle = '#24272a'; g.lineWidth = 10; g.strokeRect(5, 5, W - 10, H - 10); g.fillStyle = '#ffb02e'; g.shadowColor = '#ff9a10'; g.shadowBlur = 8; g.textBaseline = 'middle'; g.font = `600 ${petit ? 44 : 58}px "Courier New", monospace`; lignes.forEach((l, i) => g.fillText(l, 34, H * (i + .5) / lignes.length, W - 60));
  g.shadowBlur = 0; g.globalAlpha = .5; g.fillStyle = '#0a0b0c'; for (let x = 0; x < W; x += 5) g.fillRect(x, 0, 1.4, H); for (let y = 0; y < H; y += 5) g.fillRect(0, y, W, 1.4); return fini(T, cv, key, true);
}

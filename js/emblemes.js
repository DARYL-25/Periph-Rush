// ============================================================
// Périph' Rush — emblèmes régionaux des plaques françaises (v60)
// Même vignette blanche que l'Île-de-France, un seul symbole simple par région.
// Provence et Occitanie : écus de la v58, conservés tels quels.
// ============================================================
const GU = '#d3202a', AZ = '#1c4fa3', OR = '#f7c51e', SI = '#1a7f45', SA = '#15171a', AR = '#ffffff';

const ecuPath = (c) => { c.beginPath(); c.moveTo(-15, -17); c.lineTo(15, -17); c.lineTo(15, 3); c.bezierCurveTo(15, 11, 8, 14.5, 0, 17.2); c.bezierCurveTo(-8, 14.5, -15, 11, -15, 3); c.closePath(); };
const plein = (c, col, x = -15, y = -17, w = 30, h = 35) => { c.fillStyle = col; c.fillRect(x, y, w, h); };
const P = (c, d, col) => { c.fillStyle = col; c.fill(new Path2D(d)); };
const S = (c, d, w, col) => { c.strokeStyle = col; c.lineWidth = w; c.lineCap = c.lineJoin = 'round'; c.stroke(new Path2D(d)); };
const O = (c, x, y, r, col) => { c.fillStyle = col; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); };
const en = (c, x, y, s, f, r = 0) => { c.save(); c.translate(x, y); c.rotate(r); c.scale(s, s); f(c); c.restore(); };

// ---------- meubles ----------
const criniere = (c, x, y, r, col) => { for (let i = 0; i < 9; i++) { const a = i * 0.7; O(c, x + Math.cos(a) * r * 0.82, y + Math.sin(a) * r * 0.82, r * 0.42, col); } O(c, x, y, r * 0.95, col); };
const leopard = (col, griffe) => (c) => {
  S(c, 'M6.6 -.4 C11 -1 10.5 -6.4 5.6 -5.2 C3 -4.6 2.6 -6.6 4.4 -7.2', 1.1, col); O(c, 4.6, -7.2, 1.05, col);
  P(c, 'M-6 -2.4 C-3 -3.2 -1 -1.6 2 -1.9 C5 -2.3 7.6 -1.6 7.9 .6 C8 2.4 6.8 2.9 5.4 2.6 C3 1.9 1 2 -1.4 2.2 C-4 2.6 -6.2 2.2 -6.8 0 Z', col);
  S(c, 'M-5.4 .8 L-8.6 2.6 L-10.4 1.4', 1.7, col); S(c, 'M-3.4 1.6 L-3.8 5.4 L-5.4 5.7', 1.7, col); S(c, 'M3.6 1.8 L2.6 3.7 L2.8 5.5 L1.2 5.7', 1.7, col); S(c, 'M6.2 1.6 L7.6 3.4 L6.8 5.5 L5.2 5.7', 1.8, col);
  for (const [x, y] of [[-10.9, 1.3], [-5.9, 5.8], [0.7, 5.8], [4.7, 5.8]]) O(c, x, y, 0.55, griffe);
  criniere(c, -6.6, -3.6, 2.7, col); O(c, -8.4, -6, 0.8, col); O(c, -4.8, -6, 0.8, col); O(c, -7.6, -3.9, 0.42, SA); O(c, -5.7, -3.9, 0.42, SA); S(c, 'M-7.3 -2.3 L-6.6 -1.9 L-5.9 -2.3', 0.45, griffe);
};
const lion = (col, griffe) => (c) => {
  S(c, 'M3 4 C9 5 7.6 -1 5.8 -2.6 C4.4 -4 6 -6.4 7.4 -5.2', 1.2, col); O(c, 7.5, -5.4, 1.15, col);
  P(c, 'M-4.4 -5.4 C-1.6 -7 .8 -5 1.2 -2.4 C1.6 0 4.2 1.4 4.2 4.2 C4 6.6 1.4 6.6 .2 5 C-1.4 2.8 -4 1.6 -4.8 -1.4 Z', col);
  S(c, 'M-3.4 -4 L-7.4 -5 L-8.6 -7', 1.8, col); S(c, 'M-3.6 -1.4 L-7.4 -.4 L-9.2 -1.8', 1.8, col); S(c, 'M.8 4 L-3 5.2 L-4 8.2 L-6 8.4', 1.9, col); S(c, 'M3 5 L4 7.8 L2.6 10.6 L.4 10.8', 1.9, col);
  for (const [x, y] of [[-8.8, -7.5], [-9.7, -2.1], [-6.6, 8.5], [-0.2, 10.9]]) O(c, x, y, 0.6, griffe);
  criniere(c, -2.6, -7.4, 2.7, col); P(c, 'M-4 -9 L-7.4 -8.4 L-6 -7.6 L-7 -6.4 L-3.6 -6 Z', col); S(c, 'M-6 -7.5 L-7.6 -7.2', 0.6, griffe); O(c, -4, -8.3, 0.45, griffe);
};
const lis = (col) => (c) => {
  P(c, 'M0 -7 C2.6 -3.8 2.3 -.9 1 1 L-1 1 C-2.3 -.9 -2.6 -3.8 0 -7 Z', col);
  for (const s of [1, -1]) { c.save(); c.scale(s, 1); P(c, 'M1.4 1 C1.5 -2.6 5.6 -4.4 6 -1 C6.1 .8 4.4 1.2 3.9 .1 C3.4 -.7 2.6 -.1 2.5 1 Z M1.2 2.2 L2.6 2.2 C2.6 3.6 4 3.9 4.5 3 C4.7 5 2 5.4 1.2 3.6 Z', col); c.restore(); }
  P(c, 'M-3.4 1 H3.4 V2.2 H-3.4 Z M-.9 2.2 H.9 L0 6 Z', col);
};
const hermine = (c) => { O(c, 0, -2.6, 0.62, SA); O(c, -1.05, -1.5, 0.62, SA); O(c, 1.05, -1.5, 0.62, SA); P(c, 'M-.35 -1.2 H.35 C.5 .6 1 1.8 2 3 L.8 2.7 L0 3.8 L-.8 2.7 L-2 3 C-1 1.8 -.5 .6 -.35 -1.2 Z', SA); };
const dauphin = (col) => (c) => {
  P(c, 'M-1.6 7.4 C-7 3 -7.4 -5.6 -1.4 -7.2 C3 -8.2 6.6 -6 6.8 -2.4 L8 -1.4 L5.4 -.7 L3.6 -1.4 C3 -3.6 .2 -3.6 -.6 -1 C-1.4 1.8 .4 4 2 5 Z', col); P(c, 'M1.4 4.6 L6.4 3.4 L4.6 6 L5.4 9 L.6 7.4 L-2.4 7.2 Z', col);
  P(c, 'M-2.2 -6.8 L-4.8 -9 L-4.4 -5.6 Z M-5 -4 L-8 -4.4 L-6 -1.8 Z M-5.4 .4 L-8 1.4 L-4.4 3 Z M1 -2.4 L-.4 .6 L2.2 -.6 Z', GU); O(c, 3.6, -4.6, 0.8, AR); O(c, 3.6, -4.6, 0.4, SA);
};
const aigle = (col) => (c) => {
  for (const s of [1, -1]) { c.save(); c.scale(s, 1); P(c, 'M.6 -3.4 C2 -5.4 3.4 -7.6 6 -8.4 C5.8 -7.4 6 -7 7.4 -6.6 C6.9 -5.6 7 -5 8 -4 C7 -3.4 7 -2.6 7.6 -1.4 C6.4 -1.4 6 -.8 6.2 .6 C4.8 0 4.2 .6 4 1.8 C2.8 1 1.4 1.4 .6 2.4 Z', col); S(c, 'M1 2 L3 4.4 M3 4.4 L2.2 5.8 M3 4.4 L3.6 6 M3 4.4 L4.6 5', 0.75, col); c.restore(); }
  P(c, 'M-1.6 -4 H1.6 L2 2 L1 4 L2.6 8 L0 7 L-2.6 8 L-1 4 L-2 2 Z', col); O(c, -0.3, -6, 1.7, col); P(c, 'M-1.4 -6.8 L-4 -5.6 L-1.4 -5 Z', col); O(c, -0.8, -6.3, 0.38, AR); P(c, 'M-1.5 -8 L-1.7 -9.6 L-.8 -8.8 L-.2 -9.8 L.4 -8.8 L1.2 -9.6 L1 -8 Z', OR);
};
const alerion = (c) => { for (const s of [1, -1]) { c.save(); c.scale(s, 1); P(c, 'M.3 -1.2 C1.4 -2.8 2.8 -3 3.8 -2.6 L3.4 -1.4 L3.8 -.4 L2.8 .2 L2.6 1.2 L.4 1 Z', AR); c.restore(); } P(c, 'M-.8 -2.4 C-.6 -3.6 .6 -3.6 .8 -2.4 L.8 1 L1.4 3 H-1.4 L-.8 1 Z', AR); };
const toulouse = (col, vide) => (c) => { for (let i = 0; i < 4; i++) { c.save(); c.rotate(i * Math.PI / 2); P(c, 'M0 1 L1.3 -1.3 L4.6 -7.6 L0 -11.4 L-4.6 -7.6 L-1.3 -1.3 Z', col); P(c, 'M0 -2.4 L2.4 -7.2 L0 -9.2 L-2.4 -7.2 Z', vide); for (const [x, y] of [[0, -12.4], [4.9, -8.1], [-4.9, -8.1]]) O(c, x, y, 1.35, col); c.restore(); } O(c, 0, 0, 0.9, vide); };
const maure = (c) => {
  P(c, 'M-3.6 12.6 C-2 11 -2.6 9.6 -4.4 9.7 C-6.6 9.8 -7.4 8.8 -7 7.2 L-7.7 6.2 L-6.9 5.4 L-7.8 4.4 C-8.4 3.6 -8 3 -8.8 2.4 C-9.8 1.6 -9 .9 -8.1 -.2 C-7.6 -1.6 -8 -2.6 -7.7 -4.2 C-7.2 -9.6 -2.4 -12 2 -11 C7.4 -10 9.6 -5.4 8.4 -.6 C7.6 2.6 6 4.4 6.2 7.4 C6.3 9.6 7.4 11 8.8 12 L5.6 11.6 L5 13.4 L3 11.9 L1.2 13.8 L-.6 12 L-2.6 13.4 Z', SA);
  c.fillStyle = SA; for (const [x, y] of [[-5.6, -8.6], [-3, -10.6], [0.2, -11.4], [3.4, -10.9], [6.2, -9.2], [8.2, -6.4], [8.9, -3.2]]) O(c, x, y, 1.5, SA);
  P(c, 'M-8.3 -4.9 C-4 -7.6 3 -7.8 9.2 -4.6 L8.8 -1.9 C3 -4.8 -3.4 -4.6 -8.2 -2.2 Z', AR); P(c, 'M8.2 -4.8 L12.6 -6.8 L11.8 -3.9 L13.6 -.6 L9.8 -2.2 L8.2 -2 Z', AR); S(c, 'M9.4 -3.4 L12.2 -5.2 M9.4 -2.9 L12.2 -1.9', 0.4, '#9aa3ab');
  P(c, 'M-6.8 .3 C-5.8 -.8 -4.2 -.7 -3.5 .3 C-4.4 1.1 -5.9 1.1 -6.8 .3 Z', AR); O(c, -5.3, 0.25, 0.55, SA); S(c, 'M-7 6 C-6 5.7 -5.2 5.9 -4.6 6.4', 0.5, '#b8433a'); S(c, 'M2.4 1 C4 .2 4.8 1.8 3.8 3 C3.2 3.7 2.4 3.6 2.3 2.8', 0.5, '#5a5f66');
};

// ---------- écus ----------
const quart = (c, x, y, w, h, f) => { c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip(); f(c); c.restore(); };
const ECUS = {
  occ(c) { plein(c, GU); en(c, 0, -1.2, 1.0, toulouse(OR, GU)); },
  // Provence, Dauphiné, comté de Nice
  paca(c) {
    quart(c, -15, -17, 15, 35, () => { plein(c, OR); for (const x of [-13.1, -9.4, -5.7, -2]) plein(c, GU, x - 0.95, -17, 1.9, 35); });
    quart(c, 0, -17, 15, 17, () => { plein(c, OR); en(c, 7.5, -8.4, 0.80, dauphin(AZ)); }); quart(c, 0, 0, 15, 18, () => { plein(c, AR); en(c, 6.6, 6.4, 0.72, aigle(GU)); });
  },
};
// ---------- symboles simples (vignette carrée de 30 × 30) ----------
const rayons = (c, n, r0, r1, l, col) => { for (let i = 0; i < n; i++) { c.save(); c.rotate(i * 2 * Math.PI / n); c.fillStyle = col; c.beginPath(); c.moveTo(-l, -r0); c.lineTo(0, -r1); c.lineTo(l, -r0); c.fill(); c.restore(); } };
const onde = (c, y, a, e, col) => { c.strokeStyle = col; c.lineWidth = e; c.lineCap = 'butt'; c.beginPath(); for (let x = -16; x <= 16; x++) c[x > -16 ? 'lineTo' : 'moveTo'](x, y + a * Math.sin(x * 0.42)); c.stroke(); };
const SYM = {
  ara(c) { plein(c, '#1a63b5'); O(c, 0, 0, 9.6, AR); },
  bfc(c) { plein(c, OR); c.save(); c.rotate(Math.PI / 4); for (const y of [-15.6, -5.2, 5.2, 15.6]) plein(c, AZ, -24, y - 2.6, 48, 5.2); c.restore(); c.strokeStyle = GU; c.lineWidth = 7; c.strokeRect(-15, -15, 30, 30); },
  bre(c) { plein(c, AR); for (let i = 0; i < 5; i++) plein(c, SA, -15, -15 + i * 6.667, 30, 3.333); plein(c, AR, -15, -15, 15, 16.7); en(c, -7.6, -7.2, 1.7, hermine); },
  cvl(c) { plein(c, AZ); en(c, 0, 0.6, 1.85, lis(OR)); },
  cor(c) { plein(c, AR); en(c, -0.6, 0.2, 1.08, maure); },
  ge(c) { plein(c, GU); plein(c, AR, -2, -12, 4, 24); plein(c, AR, -6, -7.6, 12, 4); plein(c, AR, -9.4, -0.6, 18.8, 4); },
  hdf(c) { plein(c, '#1f3f86'); P(c, 'M-4.6 13 V-3.4 H-6 V-6.4 H-3.6 L0 -13.4 L3.6 -6.4 H6 V-3.4 H4.6 V13 Z', OR); O(c, 0, -0.4, 2.3, '#1f3f86'); P(c, 'M-1.7 13 V8.4 A1.7 1.7 0 0 1 1.7 8.4 V13 Z', '#1f3f86'); },
  nor(c) { plein(c, GU); plein(c, OR, -7.6, -15, 7.4, 30); plein(c, OR, -15, -3.7, 30, 7.4); plein(c, GU, -5.7, -15, 3.6, 30); plein(c, GU, -15, -1.8, 30, 3.6); },
  na(c) { plein(c, AR); O(c, 0, -2.4, 8, '#f08a1c'); c.fillStyle = AR; c.fillRect(-15, 2, 30, 14); onde(c, 4.2, 1.2, 2.8, GU); onde(c, 9.8, 1.2, 2.8, '#1a63b5'); },
  pdl(c) { plein(c, AR); P(c, 'M-1 -13 V5 H-10.4 C-5.4 0 -2 -6 -1 -13 Z', '#1a63b5'); P(c, 'M1 -10 C6 -6 8.8 -1 9.6 5 H1 Z', '#39a9d8'); onde(c, 10, 1.1, 3, '#1a63b5'); },
  971(c) { plein(c, SI); rayons(c, 16, 6, 12.4, 1.5, OR); O(c, 0, 0, 6.8, OR); },
  972(c) { plein(c, AR); en(c, 0, 0, 1, (q) => { P(q, 'M-10 -4 L-3.4 -3.6 C-1.6 -6 2 -5.6 3.4 -3 C5 0 3 4 -1 6.6 L-4.6 11 L-4 6.4 C-3 3.6 -3.6 1 -3.4 -2.4 Z', SI); P(q, 'M1 -3 C4 -9 9 -11 12 -10 C11 -5 7 0 2 1 Z', '#1a63b5'); O(q, -1.6, -4, 0.6, AR); }); },
  973(c) { plein(c, OR); P(c, 'M-15 -15 H15 L-15 15 Z', SI); P(c, 'M0 -9 L2.2 -2.6 L9 -2.6 L3.6 1.4 L5.6 8 L0 4 L-5.6 8 L-3.6 1.4 L-9 -2.6 L-2.2 -2.6 Z', GU); },
  974(c) { plein(c, '#1a63b5'); c.save(); c.translate(0, 4); for (let i = -2; i < 3; i++) en(c, 0, 0, 1, (q) => P(q, 'M-2 -30 H2 L.6 0 H-.6 Z', OR), i * 0.46); c.restore(); P(c, 'M-15 15 V11 L-3 -2 L0 0 L3 -2 L15 11 V15 Z', GU); },
  976(c) { plein(c, GU); for (let i = 0; i < 6; i++) en(c, 0, 0, 2, (q) => P(q, 'M0 0 C1.6 -2 1.3 -4.6 0 -5.8 C-1.3 -4.6 -1.6 -2 0 0 Z', OR), i * Math.PI / 3); O(c, 0, 0, 2.2, '#c98a12'); },
};
export const aEmbleme = (k) => k in SYM || k in ECUS;
export function embleme(c, cx, cy, k) {
  c.save(); c.translate(cx, cy);
  if (k in ECUS) { c.scale(1.13, 1.13); c.save(); ecuPath(c); c.clip(); ECUS[k](c); c.restore(); ecuPath(c); c.strokeStyle = '#2a2f36'; c.lineWidth = 0.9; c.lineJoin = 'round'; c.stroke(); }
  else {
    c.fillStyle = '#f7f8fa'; c.beginPath(); c.roundRect(-18, -19, 36, 38, 3); c.fill();
    c.beginPath(); c.roundRect(-15, -16.6, 30, 30, 1.6); c.clip(); c.translate(0, -1.6); SYM[k](c); c.restore(); c.save(); c.translate(cx, cy); plein(c, '#2b5fb8', -11.5, 15.2, 23, 1.7);
  }
  c.restore();
}

// ============================================================
// Périph' Rush — armoiries régionales des plaques françaises (v58)
// Blasons historiques des provinces, dessinés en vectoriel dans un écu de
// 30 × 34 unités centré sur (0, 0). L'Île-de-France garde son étoile (plates.js).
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
  // Auvergne (gonfanon), Dauphiné, Lyonnais, Savoie
  ara(c) {
    quart(c, -15, -17, 15, 17, () => { plein(c, OR); P(c, 'M-13.4 -13.6 H-1.6 V-6.6 H-13.4 Z M-13.4 -7 H-10 V-1.4 H-13.4 Z M-9.2 -7 H-5.8 V-1.4 H-9.2 Z M-5 -7 H-1.6 V-1.4 H-5 Z', GU); S(c, 'M-13.4 -2 H-10 M-9.2 -2 H-5.8 M-5 -2 H-1.6', 0.9, SI); for (const x of [-12.2, -7.5, -2.8]) { c.strokeStyle = GU; c.lineWidth = 0.8; c.beginPath(); c.arc(x, -14.7, 0.9, 0, 7); c.stroke(); } });
    quart(c, 0, -17, 15, 17, () => { plein(c, OR); en(c, 7.5, -8.4, 0.80, dauphin(AZ)); });
    quart(c, -15, 0, 15, 18, () => { plein(c, GU); en(c, -6.4, 6.0, 0.64, lion(AR, OR)); });
    quart(c, 0, 0, 15, 18, () => { plein(c, GU); plein(c, AR, 5.2, 0, 3.6, 18); plein(c, AR, 0, 4.8, 15, 3.6); });
  },
  // Bourgogne ancienne et Franche-Comté
  bfc(c) {
    quart(c, -15, -17, 15, 35, () => { plein(c, GU); c.save(); c.beginPath(); c.moveTo(-13, -15); c.lineTo(0, -15); c.lineTo(0, 14.6); c.bezierCurveTo(-7, 12.6, -13, 9.6, -13, 3); c.closePath(); c.clip(); plein(c, OR); c.strokeStyle = AZ; c.lineWidth = 3.4; for (let i = -4; i < 6; i++) { c.beginPath(); c.moveTo(-18, -24 + i * 9.6 + 4); c.lineTo(4, -2 + i * 9.6 + 4); c.stroke(); } c.restore(); });
    quart(c, 0, -17, 15, 35, () => { plein(c, AZ); for (const [x, y] of [[2.4, -14], [7, -14.6], [12, -14], [2, -7], [13, -7.5], [1.8, 0], [13.2, -0.6], [2.2, 7.4], [11.6, 6.6], [6, 11.6]]) plein(c, OR, x - 0.7, y - 1.3, 1.4, 2.6); en(c, 8.2, -1.8, 0.86, lion(OR, GU)); });
  },
  bre(c) { plein(c, AR); [[-10, 0, 10], [-5, 5], [-10, 0, 10], [-5, 5], [0]].forEach((L, i) => L.forEach((x) => en(c, x, -12.6 + i * 6.3, 1.0, hermine))); },
  // Orléanais, Touraine, Berry : lis et lambel
  cvl(c) { plein(c, AZ); en(c, -7, -5.6, 0.92, lis(OR)); en(c, 7, -5.6, 0.92, lis(OR)); en(c, 0, 7.2, 0.98, lis(OR)); P(c, 'M-12.6 -15.4 H12.6 V-13.6 H11.4 V-11 H8.6 V-13.6 H1.4 V-11 H-1.4 V-13.6 H-8.6 V-11 H-11.4 V-13.6 H-12.6 Z', AR); },
  cor(c) { plein(c, AR); en(c, -0.6, -0.8, 1.02, maure); },
  // Alsace, Lorraine, Champagne
  ge(c) {
    quart(c, -15, -17, 15, 17, () => { plein(c, GU); c.save(); c.translate(-7.5, -8.5); c.rotate(0.84); plein(c, AR, -16, -1.9, 32, 3.8); for (let i = -4; i < 5; i++) { O(c, i * 2.6, -2.7, 0.85, AR); O(c, i * 2.6, 2.7, 0.85, AR); } c.restore(); });
    quart(c, 0, -17, 15, 17, () => { plein(c, OR); c.save(); c.translate(7.5, -8.5); c.rotate(0.84); plein(c, GU, -16, -3.2, 32, 6.4); c.restore(); for (const k of [-1, 0, 1]) en(c, 7.5 + k * 4.2, -8.5 + k * 4.7, 0.62, alerion, 0.84); });
    quart(c, -15, 0, 30, 18, () => { plein(c, AZ); c.save(); c.translate(0, 7); c.rotate(0.42); plein(c, AR, -22, -2.1, 44, 4.2); for (const y of [-3.7, 3.7]) { plein(c, OR, -22, y - 0.55, 44, 1.1); for (let i = -7; i < 8; i++) plein(c, OR, i * 2.8, y + (y < 0 ? 0 : -1.2), 0.8, 1.4); } c.restore(); });
  },
  // Flandre et Picardie
  hdf(c) { quart(c, -15, -17, 15, 35, () => { plein(c, OR); en(c, -6.4, -1.4, 0.88, lion(SA, GU)); }); quart(c, 0, -17, 15, 35, () => { plein(c, AZ); for (const [x, y] of [[4, -12.4], [11.4, -12.4], [7.6, -5], [3.6, 2.2], [11.4, 2.2], [6.4, 9.6]]) en(c, x, y, 0.52, lis(OR)); }); },
  nor(c) { plein(c, GU); en(c, 0.5, -7.0, 1.0, leopard(OR, AZ)); en(c, 0.5, 5.6, 0.92, leopard(OR, AZ)); },
  // Aquitaine : léopard d'or ; en pointe, l'hermine du Limousin
  na(c) { plein(c, GU); en(c, 0.7, -4.6, 1.22, leopard(OR, AZ)); quart(c, -15, 5.2, 30, 13, () => { plein(c, AR); [[-10, -3.4, 3.4, 10], [-6.6, 0, 6.6]].forEach((L, i) => L.forEach((x) => en(c, x, 8 + i * 4.8, 0.62, hermine))); }); },
  occ(c) { plein(c, GU); en(c, 0, -1.2, 1.0, toulouse(OR, GU)); },
  // Anjou et Maine : lis à la bordure de gueules
  pdl(c) { plein(c, GU); c.save(); c.scale(0.80, 0.82); ecuPath(c); c.clip(); plein(c, AZ); c.restore(); en(c, -5.2, -6.6, 0.76, lis(OR)); en(c, 5.2, -6.6, 0.76, lis(OR)); en(c, 0, 4.6, 0.80, lis(OR)); },
  // Provence, Dauphiné, comté de Nice
  paca(c) {
    quart(c, -15, -17, 15, 35, () => { plein(c, OR); for (const x of [-13.1, -9.4, -5.7, -2]) plein(c, GU, x - 0.95, -17, 1.9, 35); });
    quart(c, 0, -17, 15, 17, () => { plein(c, OR); en(c, 7.5, -8.4, 0.80, dauphin(AZ)); }); quart(c, 0, 0, 15, 18, () => { plein(c, AR); en(c, 6.6, 6.4, 0.72, aigle(GU)); });
  },
  // outre-mer
  971(c) { plein(c, SA); plein(c, AZ, -15, -17, 30, 9); for (const x of [-9, 0, 9]) en(c, x, -12.2, 0.52, lis(OR)); for (let i = 0; i < 16; i++) en(c, 0, 3, 1, () => P(c, 'M-1 -5 L0 -9.6 L1 -5 Z', OR), i * Math.PI / 8); O(c, 0, 3, 5.4, OR); S(c, 'M0 12 L0 -3 M0 2 C3 0 4 -2 4.4 -4 M0 4 C-3 2 -4 0 -4.4 -2 M0 7 C3 5 4.4 3.4 5 1', 1.3, SI); },
  972(c) { plein(c, '#bfe3f2'); plein(c, AZ, -15, 7, 30, 12); O(c, 8, -10, 3.6, OR); P(c, 'M-10 -4 L-3.4 -3.6 C-1.6 -6 2 -5.6 3.4 -3 C5 0 3 4 -1 6.6 L-4.6 11 L-4 6.4 C-3 3.6 -3.6 1 -3.4 -2.4 Z', SI); P(c, 'M1 -3 C4 -9 9 -11 12 -10 C11 -5 7 0 2 1 Z', '#0f5f39'); P(c, 'M-3.4 -2.4 C-3.4 0 -2.4 1.6 -.6 2 C.4 0 -.6 -2 -2 -3.2 Z', GU); O(c, -1.6, -4, 0.5, AR); },
  973(c) { plein(c, OR); P(c, 'M-15 -17 H15 V-13 L-15 17 Z', SI); P(c, 'M0 -8 L2 -2.2 L8 -2.2 L3.2 1.4 L5 7.2 L0 3.8 L-5 7.2 L-3.2 1.4 L-8 -2.2 L-2 -2.2 Z', GU); },
  974(c) { plein(c, AZ); for (let i = -2; i < 3; i++) en(c, 0, 4, 1, () => P(c, 'M-1.8 -26 H1.8 L.5 0 H-.5 Z', OR), i * 0.42); P(c, 'M-15 18 V9 L-2.6 -3 L0 -1.4 L2.6 -3 L15 9 V18 Z', GU); P(c, 'M-2.6 -3 L0 -1.4 L2.6 -3 L1.4 2 L.2 .4 L-1.2 3 Z', '#ffe27a'); },
  976(c) { plein(c, AZ, -15, -17, 30, 14); plein(c, GU, -15, -3, 30, 21); O(c, 0, -9.6, 5, AR); O(c, 0, -11.6, 4.6, AZ); for (const x of [-6, 6]) en(c, x, 5.4, 1, () => { for (let i = 0; i < 6; i++) en(c, 0, 0, 1, () => P(c, 'M0 0 C1.6 -2 1.3 -4.6 0 -5.8 C-1.3 -4.6 -1.6 -2 0 0 Z', OR), i * Math.PI / 3); O(c, 0, 0, 1.1, '#c98a12'); }); },
};
export const aBlason = (k) => k in ECUS;
export function blason(c, cx, cy, h, k) {
  c.save(); c.translate(cx, cy); c.scale(h / 34.4, h / 34.4);
  c.save(); ecuPath(c); c.clip(); ECUS[k](c); c.restore();
  ecuPath(c); c.strokeStyle = '#2a2f36'; c.lineWidth = 0.9; c.lineJoin = 'round'; c.stroke(); c.restore();
}

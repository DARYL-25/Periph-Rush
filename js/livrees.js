// ============================================================
// Périph' Rush — livrées des utilitaires et des camions (v58)
// Enseignes inventées pour le jeu, dessinées au canvas : un seul modèle 3D
// par gabarit, l'habillage est projeté sur la tôle par le matériau.
// Dessins en mètres (y vers le bas). `cote(c, w, h)` : flanc derrière la
// cabine ; `ar(c, w, h)` : portes arrière ; `cab` : teinte de la cabine
// (null = peinture du véhicule). Les bords gauche et droit d'un flanc ont
// la même teinte : le dessin sert aux deux côtés du véhicule.
// ============================================================

const FONTS = [['Unb Liv', 'unbounded-latin-700-normal'], ['Outfit Liv', 'outfit-latin-700-normal'], ['Exo Liv', 'exo-2-latin-800-italic'],
  ['Sora Liv', 'sora-latin-700-normal'], ['Serif Liv', 'dm-serif-display-latin-400-normal'], ['Man Liv', 'manrope-latin-700-normal']];
let pret = null;
export function chargerPolices() {
  return pret || (pret = Promise.all(FONTS.map(async ([n, f]) => {
    try { const q = new FontFace(n, `url(${new URL(`assets/fonts/${f}.woff2`, document.baseURI).href})`); await q.load(); document.fonts.add(q); } catch (e) { console.warn('police de livrée', n, e); }
  })));
}

// ---------- outils ----------
const fond = (c, w, h, col) => { c.fillStyle = col; c.fillRect(-0.1, -0.1, w + 0.2, h + 0.2); };
// texte : hauteur de corps t (m), borné à la largeur max
function txt(c, s, x, y, t, col, { f = 'Man Liv', max = 99, al = 'center', st = null, lw = 0.04 } = {}) {
  c.save(); c.translate(x, y); c.scale(0.01, 0.01); c.font = `${t * 100}px "${f}", "Arial Black", sans-serif`; c.textAlign = al; c.textBaseline = 'middle';
  const m = c.measureText(s).width / 100; if (m > max) { const k = max / m; c.scale(k, k); }
  if (st) { c.strokeStyle = st; c.lineWidth = lw * 100; c.lineJoin = 'round'; c.strokeText(s, 0, 0); }
  c.fillStyle = col; c.fillText(s, 0, 0); c.restore();
}
const poly = (c, P, col) => { c.fillStyle = col; c.beginPath(); P.forEach((p, i) => c[i ? 'lineTo' : 'moveTo'](p[0], p[1])); c.closePath(); c.fill(); };
const disque = (c, x, y, r, col) => { c.fillStyle = col; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); };
const boite = (c, x, y, w, h, r, col) => { c.fillStyle = col; c.beginPath(); c.roundRect(x, y, w, h, r); c.fill(); };
const trait = (c, P, e, col) => { c.strokeStyle = col; c.lineWidth = e; c.lineCap = c.lineJoin = 'round'; c.beginPath(); P.forEach((p, i) => c[i ? 'lineTo' : 'moveTo'](p[0], p[1])); c.stroke(); };
const deg = (c, x0, y0, x1, y1, S) => { const g = c.createLinearGradient(x0, y0, x1, y1); S.forEach(([a, b]) => g.addColorStop(a, b)); return g; };

const anneau = (c, x, y, r, e, col, a = 0, b = 7) => { c.strokeStyle = col; c.lineWidth = e; c.lineCap = 'butt'; c.beginPath(); c.arc(x, y, r, a, b); c.stroke(); };
const bande = (c, w, y0, y1, col) => { c.fillStyle = col; c.fillRect(-0.1, y0, w + 0.2, y1 - y0); };
const G = 'left';

// Chartes de flotte (v59) : deux teintes et un gris, un mot-symbole, une information. Les bandes horizontales se prolongent sur la cabine
// (la cabine reprend la colonne de bord du flanc). Le nom reste au-dessus de la ceinture (y < 0,58 h), loin des feux et des poignées.

// 1. Movéa — location en libre-service : jaune et noir
const mv = { j: '#ffc61a', n: '#15171b' };
const movea = { nom: 'Movéa', cab: 1, cote(c, w, h) {
  fond(c, w, h, mv.j); c.save(); c.beginPath(); c.rect(0, 0, w, h - 0.28); c.clip(); anneau(c, w * 0.735, h - 0.28, h * 0.42, h * 0.125, '#ffd860'); anneau(c, w * 0.735, h - 0.28, h * 0.20, h * 0.125, '#ffd860'); c.restore(); bande(c, w, h - 0.28, h * 1.1, mv.n);
  txt(c, 'movéa', w * 0.075, h * 0.30, h * 0.34, mv.n, { f: 'Unb Liv', al: G, max: w * 0.62 }); txt(c, 'Location d’utilitaires en libre-service', w * 0.08, h - 0.43, h * 0.075, mv.n, { al: G, max: w * 0.42 });
}, ar(c, w, h) { fond(c, w, h, mv.j); bande(c, w, h - 0.28, h * 1.1, mv.n); txt(c, 'movéa', w / 2, h * 0.24, h * 0.15, mv.n, { f: 'Unb Liv', max: w * 0.70 }); txt(c, 'Ouvert 24 h/24, 7 j/7', w / 2, h * 0.42, h * 0.058, mv.n, { max: w * 0.66 }); } };

// 2. Halles & Co — location en magasin : blanc et vert profond
const hl = { v: '#0f5a3c', c: '#7cc04b' };
const halles = { nom: 'Halles & Co', cab: 1, cote(c, w, h) {
  fond(c, w, h, '#ffffff'); c.save(); c.beginPath(); c.ellipse(w * 0.71, h * 1.02, w * 0.26, h * 0.56, 0, 0, 7); c.fillStyle = hl.v; c.fill(); c.clip(); c.beginPath(); c.ellipse(w * 0.54, h * 1.10, w * 0.23, h * 0.52, 0, 0, 7); c.fillStyle = hl.c; c.fill(); c.restore(); bande(c, w, h * 0.90, h * 1.1, hl.v);
  txt(c, 'Halles & Co', w * 0.07, h * 0.27, h * 0.31, hl.v, { f: 'Outfit Liv', al: G, max: w * 0.80 }); txt(c, 'Location de véhicules en magasin', w * 0.075, h - 0.43, h * 0.075, hl.v, { al: G, max: w * 0.36 });
}, ar(c, w, h) { fond(c, w, h, '#ffffff'); c.beginPath(); c.ellipse(w * 0.72, h * 1.05, w * 0.62, h * 0.40, 0, 0, 7); c.fillStyle = hl.v; c.fill(); c.save(); c.clip(); c.beginPath(); c.ellipse(w * 0.24, h * 1.08, w * 0.50, h * 0.36, 0, 0, 7); c.fillStyle = hl.c; c.fill(); c.restore(); bande(c, w, h * 0.90, h * 1.1, hl.v); txt(c, 'Halles & Co', w / 2, h * 0.23, h * 0.155, hl.v, { f: 'Outfit Liv', max: w * 0.72 }); txt(c, 'Location de véhicules', w / 2, h * 0.40, h * 0.060, '#3a4a42', { max: w * 0.6 }); } };

// 3. Axeo — agences de location : blanc, graphite, filet orange
const ax = { g: '#20262d', o: '#ff6a13' };
const axeo = { nom: 'Axeo', cab: 1, cote(c, w, h) {
  fond(c, w, h, '#ffffff'); bande(c, w, h * 0.645, h * 1.1, ax.g); bande(c, w, h * 0.605, h * 0.645, ax.o);
  txt(c, 'AXEO', w * 0.07, h * 0.31, h * 0.44, ax.g, { f: 'Exo Liv', al: G, max: w * 0.50 }); txt(c, 'RENT', w * 0.94, h * 0.385, h * 0.24, ax.o, { f: 'Exo Liv', al: 'right', max: w * 0.30 }); txt(c, 'Utilitaires de 6 à 20 m³', w * 0.94, h - 0.43, h * 0.080, '#ffffff', { al: 'right', max: w * 0.50 });
}, ar(c, w, h) { fond(c, w, h, '#ffffff'); bande(c, w, h * 0.645, h * 1.1, ax.g); bande(c, w, h * 0.605, h * 0.645, ax.o); txt(c, 'AXEO', w / 2, h * 0.23, h * 0.24, ax.g, { f: 'Exo Liv', max: w * 0.70 }); txt(c, 'RENT', w / 2, h * 0.42, h * 0.12, ax.o, { f: 'Exo Liv', max: w * 0.5 }); } };

// 4. Colisia — messagerie : blanc et orange brûlé
const cl = { o: '#e8501a', g: '#2a2d33' };
const colisia = { nom: 'Colisia', cab: 1, cote(c, w, h) {
  fond(c, w, h, '#ffffff'); c.save(); c.beginPath(); c.rect(-0.1, -0.1, w + 0.2, h * 1.2); c.clip(); anneau(c, w * 0.215, h * 0.47, h * 0.31, h * 0.155, cl.o, 0.75, Math.PI * 2 - 0.75); c.restore();
  txt(c, 'colisia', w * 0.42, h * 0.33, h * 0.32, cl.g, { f: 'Sora Liv', al: G, max: w * 0.52 }); txt(c, 'Livraison de colis en 24 h', w * 0.425, h - 0.43, h * 0.078, cl.o, { al: G, max: w * 0.50 });
}, ar(c, w, h) { fond(c, w, h, cl.o); c.save(); anneau(c, w * 0.5, h * 0.28, h * 0.135, h * 0.066, '#ffffff', 0.75, Math.PI * 2 - 0.75); c.restore(); txt(c, 'colisia', w / 2, h * 0.535, h * 0.13, '#ffffff', { f: 'Sora Liv', max: w * 0.62 }); txt(c, 'Livraison en 24 h', w / 2, h * 0.785, h * 0.058, '#ffffff', { max: w * 0.6 }); } };

// 5. Nocta — express de nuit : noir et faisceau bleu-violet
const nc = { n: '#12151b' };
function faisceau(c, w, h, x0, n, pas, e) { for (let i = 0; i < n; i++) { const t = i / (n - 1), x = x0 + i * pas; c.strokeStyle = `rgb(${Math.round(30 + 110 * t)},${Math.round(150 - 80 * t)},${Math.round(255 - 5 * t)})`; c.lineWidth = e * (0.35 + 0.9 * t); c.lineCap = 'butt'; c.beginPath(); c.moveTo(x, h * 1.05); c.lineTo(x + h * 0.55, -h * 0.05); c.stroke(); } }
const nocta = { nom: 'Nocta', cab: 1, cote(c, w, h) {
  fond(c, w, h, nc.n); faisceau(c, w, h, w * 0.475, 9, w * 0.024, 0.042);
  txt(c, 'NOCTA', w * 0.07, h * 0.33, h * 0.30, '#ffffff', { f: 'Unb Liv', al: G, max: w * 0.52 }); txt(c, 'Transport express de nuit', w * 0.075, h - 0.43, h * 0.075, '#9fb4d8', { al: G, max: w * 0.38 });
}, ar(c, w, h) { fond(c, w, h, nc.n); c.save(); c.beginPath(); c.rect(0, h * 0.62, w, h); c.clip(); faisceau(c, w, h, -w * 0.12, 26, w * 0.045, 0.030); c.restore(); txt(c, 'NOCTA', w / 2, h * 0.24, h * 0.145, '#ffffff', { f: 'Unb Liv', max: w * 0.70 }); txt(c, 'Express de nuit', w / 2, h * 0.41, h * 0.060, '#9fb4d8', { max: w * 0.6 }); } };

// 6. Morel & Cie — messagers : bordeaux et ivoire
const mr = { b: '#4a1020', i: '#f1e4cd' };
const morel = { nom: 'Morel & Cie', cab: 1, cote(c, w, h) {
  fond(c, w, h, mr.b); bande(c, w, h * 0.605, h * 0.622, mr.i); bande(c, w, h * 0.640, h * 0.646, mr.i);
  txt(c, 'Morel & Cie', w / 2, h * 0.31, h * 0.30, mr.i, { f: 'Serif Liv', max: w * 0.74 }); txt(c, 'TRANSPORTEURS DE PÈRE EN FILLE', w / 2, h - 0.43, h * 0.055, mr.i, { max: w * 0.56 });
}, ar(c, w, h) { fond(c, w, h, mr.b); bande(c, w, h * 0.605, h * 0.622, mr.i); bande(c, w, h * 0.640, h * 0.646, mr.i); anneau(c, w / 2, h * 0.21, h * 0.115, 0.018, mr.i); txt(c, 'M', w / 2, h * 0.212, h * 0.145, mr.i, { f: 'Serif Liv' }); txt(c, 'Morel & Cie', w / 2, h * 0.44, h * 0.115, mr.i, { f: 'Serif Liv', max: w * 0.64 }); } };

// 7. Voltia — livraison électrique : blanc, courbes de niveau vert d'eau
const vt = { t: '#0b4f5c', m: '#2fc6a0' };
function niveaux(c, x, y, r0, n, pas, e, col) { c.strokeStyle = col; c.lineWidth = e; for (let i = 0; i < n; i++) { c.beginPath(); for (let k = 0; k <= 90; k++) { const a = k / 90 * Math.PI * 2, r = (r0 + i * pas) * (1 + 0.13 * Math.sin(a * 3 + 0.6 + i * 0.10) + 0.07 * Math.sin(a * 5 + i * 0.22)); c[k ? 'lineTo' : 'moveTo'](x + Math.cos(a) * r * 1.25, y + Math.sin(a) * r); } c.closePath(); c.stroke(); } }
const voltia = { nom: 'Voltia', cab: 1, cote(c, w, h) {
  fond(c, w, h, '#ffffff'); c.save(); c.beginPath(); c.rect(w * 0.03, 0, w * 0.94, h * 0.93); c.clip(); niveaux(c, w * 0.70, h * 0.54, h * 0.05, 8, h * 0.041, 0.022, vt.m); c.restore(); bande(c, w, h * 0.93, h * 1.1, vt.t);
  txt(c, 'voltia', w * 0.07, h * 0.31, h * 0.34, vt.t, { f: 'Outfit Liv', al: G, max: w * 0.38 }); txt(c, 'Livraison 100 % électrique', w * 0.075, h - 0.43, h * 0.078, '#138a72', { al: G, max: w * 0.38 });
}, ar(c, w, h) { fond(c, w, h, vt.t); niveaux(c, w * 0.5, h * 0.95, h * 0.05, 8, h * 0.050, 0.016, '#1f7f80'); txt(c, 'voltia', w / 2, h * 0.23, h * 0.21, '#ffffff', { f: 'Outfit Liv', max: w * 0.66 }); txt(c, '100 % électrique', w / 2, h * 0.42, h * 0.062, '#7fe3c8', { max: w * 0.6 }); } };

// 8. Transmova — déménagement : blanc, aplats marine et ciel
const tm = { m: '#132c55', c: '#4aa3df' };
const transmova = { nom: 'Transmova', cote(c, w, h) {
  fond(c, w, h, '#ffffff'); poly(c, [[w * 0.60, h * 1.02], [w * 0.74, h * 0.52], [w * 0.98, h * 0.52], [w * 0.84, h * 1.02]], tm.m); poly(c, [[w * 0.52, h * 1.02], [w * 0.625, h * 0.645], [w * 0.695, h * 0.645], [w * 0.59, h * 1.02]], tm.c);
  txt(c, 'Transmova', w * 0.06, h * 0.27, h * 0.25, tm.m, { f: 'Sora Liv', al: G, max: w * 0.84 }); txt(c, 'Déménagement', w * 0.065, h * 0.66, h * 0.085, tm.m, { al: G, max: w * 0.42 }); txt(c, 'Garde-meubles', w * 0.065, h * 0.785, h * 0.085, tm.c, { al: G, max: w * 0.42 });
}, ar(c, w, h) { fond(c, w, h, '#ffffff'); poly(c, [[-0.1, h * 0.72], [w * 1.1, h * 0.52], [w * 1.1, h * 1.1], [-0.1, h * 1.1]], tm.m); poly(c, [[-0.1, h * 0.66], [w * 1.1, h * 0.46], [w * 1.1, h * 0.52], [-0.1, h * 0.72]], tm.c); txt(c, 'Transmova', w / 2, h * 0.25, h * 0.14, tm.m, { f: 'Sora Liv', max: w * 0.78 }); txt(c, 'Déménagement', w / 2, h * 0.82, h * 0.075, '#ffffff', { max: w * 0.7 }); } };

// 9. Prixma — semi de distribution : rouge framboise
const px = { r: '#c5123f', f: '#a30d33' };
const prixma = { nom: 'Prixma', cote(c, w, h) {
  fond(c, w, h, px.r); c.save(); c.beginPath(); c.rect(w * 0.02, 0, w * 0.96, h); c.clip(); for (let i = 0; i < 2; i++) anneau(c, w * 0.77, h * 0.5, h * (0.62 + i * 0.30), h * 0.13, px.f); c.restore();
  txt(c, 'prixma', w * 0.06, h * 0.47, h * 0.72, '#ffffff', { f: 'Outfit Liv', al: G, max: w * 0.60 }); txt(c, 'Les prix justes,', w * 0.77, h * 0.42, h * 0.12, '#ffffff', { max: w * 0.2 }); txt(c, 'toute l’année', w * 0.77, h * 0.57, h * 0.12, '#ffffff', { max: w * 0.2 });
}, ar(c, w, h) { fond(c, w, h, '#ffffff'); txt(c, 'prixma', w / 2, h * 0.30, h * 0.24, px.r, { f: 'Outfit Liv', max: w * 0.76 }); bande(c, w, h * 0.56, h * 1.1, px.r); txt(c, 'Les prix justes,', w / 2, h * 0.70, h * 0.085, '#ffffff', { max: w * 0.7 }); txt(c, 'toute l’année', w / 2, h * 0.82, h * 0.085, '#ffffff', { max: w * 0.7 }); } };

// 10. Alpifrais — semi frigorifique : crêtes bleues en dégradé
function cretes(c, w, h, y0, amp, n, fr = 1) { const C = ['#dcebf5', '#b3d3e8', '#79aed3', '#3f7fb4', '#1d4f86']; for (let k = 0; k < 5; k++) { c.fillStyle = C[k]; c.beginPath(); c.moveTo(-0.1, h * 1.1); for (let i = 0; i <= n; i++) { const t = i / n, z = Math.abs(((t * fr * (5 + k * 1.7) + k * 0.37) % 1) - 0.5) * 2, z2 = Math.abs(((t * fr * (13 + k * 3) + k * 0.21) % 1) - 0.5) * 2; c.lineTo(-0.1 + (w + 0.2) * t, h * (y0 + k * 0.095 - amp * (1 - k * 0.12) * (z * 0.75 + z2 * 0.25))); } c.lineTo(w + 0.1, h * 1.1); c.fill(); } }
const alpifrais = { nom: 'Alpifrais', cote(c, w, h) { fond(c, w, h, '#f5fafd'); cretes(c, w, h, 0.80, 0.20, 240); txt(c, 'Alpifrais', w * 0.045, h * 0.27, h * 0.40, '#123a66', { f: 'Outfit Liv', al: G, max: w * 0.5 }); txt(c, 'Transport sous température dirigée', w * 0.955, h * 0.30, h * 0.105, '#2f6ea3', { al: 'right', max: w * 0.4 }); },
  ar(c, w, h) { fond(c, w, h, '#f5fafd'); cretes(c, w, h, 0.74, 0.18, 80, 0.3); txt(c, 'Alpifrais', w / 2, h * 0.26, h * 0.18, '#123a66', { f: 'Outfit Liv', max: w * 0.76 }); txt(c, 'Température dirigée', w / 2, h * 0.43, h * 0.062, '#2f6ea3', { max: w * 0.7 }); } };

// ordre = numéro de la livrée ; utilitaires d'abord (aussi au garage), puis caisses et semi-remorques
export const LIVREES = [movea, halles, axeo, colisia, nocta, morel, voltia, transmova, prixma, alpifrais];
export const LIV_VANS = [0, 1, 2, 3, 4, 5, 6];
export const PASTILLE = [['#ffc61a', '#15171b'], ['#ffffff', '#0f5a3c'], ['#20262d', '#ff6a13'], ['#ffffff', '#e8501a'], ['#12151b', '#4a7dff'], ['#4a1020', '#f1e4cd'], ['#ffffff', '#0b4f5c']];

// ---------- atlas ----------
const N = 2048, RG = 341, IN = 2;
// cases en pixels : [flanc x, y, l, arrière x, y, l]
const CASES = LIVREES.map((_, i) => (i < 8 ? [(i % 2) * 1024, (i >> 1) * RG, 748, (i % 2) * 1024 + 748, (i >> 1) * RG, 276] : [0, (i - 4) * RG, 1772, 1772, (i - 4) * RG, 276]));
const DIM = (i) => (i < 7 ? [3.9, 1.98, 1.95] : i < 8 ? [3.9, 2.26, 2.1] : [13.6, 2.8, 2.5]);   // largeur du flanc, hauteur, largeur arrière (m)
function dessiner(c, i, X, Y, W, X2, W2, H, dim) {
  const [w, h, wa] = dim || DIM(i), L = LIVREES[i];
  c.save(); c.beginPath(); c.rect(X, Y, W, H); c.clip(); c.translate(X, Y); c.scale(W / w, H / h); L.cote(c, w, h); c.restore();
  c.save(); c.beginPath(); c.rect(X2, Y, W2, H); c.clip(); c.translate(X2, Y); c.scale(W2 / wa, H / h); L.ar(c, wa, h); c.restore();
}
const texture = (T, cv, an) => { const t = new T.CanvasTexture(cv); t.colorSpace = T.SRGBColorSpace; t.anisotropy = an; t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.flipY = false; return t; };
const toile = (w, h) => { const cv = document.createElement('canvas'); cv.width = w; cv.height = h; return cv; };

export class Livrees {
  constructor(T) {
    this.T = T; const cv = toile(N, N); this.atlas = texture(T, cv, 4);
    // par livrée : flanc et arrière en coordonnées de texture (x, y, l, h), teinte de cabine
    this.cases = CASES.map((q) => ({ cote: [(q[0] + IN) / N, (q[1] + IN) / N, (q[2] - 2 * IN) / N, (RG - 2 * IN) / N], ar: [(q[3] + IN) / N, (q[4] + IN) / N, (q[5] - 2 * IN) / N, (RG - 2 * IN) / N] }));
    this.cab = LIVREES.map((l) => (l.cab ? new T.Color(1, 1, 1) : null));   // 1 : la cabine prolonge le flanc
    this.joueur = null; this.jIdx = -1;
    const tout = () => { const c = cv.getContext('2d'); CASES.forEach((q, i) => dessiner(c, i, q[0], q[1], q[2], q[3], q[5], RG)); this.atlas.needsUpdate = true; if (this.jIdx >= 0) this._joueur(); };
    tout(); this.pret = chargerPolices().then(tout);
  }
  _joueur() { const c = this.jcv.getContext('2d'); dessiner(c, this.jIdx, 0, 0, 1500, 1500, 548, 768, this.jDim); this.joueur.needsUpdate = true; }
  // livrée du joueur : dessinée à part, trois fois plus fine
  pourJoueur(i, z) {
    if (!this.joueur) { this.jcv = toile(2048, 768); this.joueur = texture(this.T, this.jcv, 8); }
    const d = [z[1] - z[0], z[3] - z[2], z[4] * 2];   // proportions exactes du gabarit conduit
    if (i !== this.jIdx || d.join() !== this.jDim.join()) { this.jIdx = i; this.jDim = d; this._joueur(); }
    return { map: this.joueur, cote: [IN / 2048, IN / 768, (1500 - 2 * IN) / 2048, 1 - (2 * IN) / 768], ar: [(1500 + IN) / 2048, IN / 768, (548 - 2 * IN) / 2048, 1 - (2 * IN) / 768] };
  }

  // véhicule construit à l'unité (joueur, garage, scène d'accident) : peinture mise en cache par teinte ou livrée
  peinture(zone, liv, couleur) { const k = `${zone}:${liv}:${couleur}`; this._p = this._p || new Map(); if (liv >= 0) this.pourJoueur(liv, zone); if (!this._p.has(k)) this._p.set(k, this.materiau(zone, { joueur: liv, unique: true, couleur: liv >= 0 && LIV_VANS.includes(liv) ? 0xffffff : couleur })); return this._p.get(k); }

  // peinture qui reçoit une livrée ; zone = [x arrière, x cabine, y bas, y haut, demi-largeur] dans le repère du modèle.
  // Trafic : attributs par instance (numéro de case) ; joueur : uniformes.
  materiau(zone, { joueur = -1, couleur = 0xffffff, unique = false } = {}) {
    const T = this.T, inst = !unique;
    const m = new T.MeshPhysicalMaterial({ color: couleur, metalness: 0.05, roughness: 0.42, clearcoat: 0.7, clearcoatRoughness: 0.12, envMapIntensity: 1.0 });
    const J = inst ? null : joueur >= 0 ? this.pourJoueur(joueur, zone) : { map: this.atlas, cote: [0, 0, 0, 0], ar: [0, 0, 0, 0] }, cab = inst || joueur < 0 ? null : this.cab[joueur];
    m.onBeforeCompile = (sh) => {
      Object.assign(sh.uniforms, { uLiv: { value: inst ? this.atlas : J.map }, uLz: { value: new T.Vector4(...zone) }, uLw: { value: zone[4] } });
      if (!inst) Object.assign(sh.uniforms, { uLc: { value: new T.Vector4(...J.cote) }, uLa: { value: new T.Vector4(...J.ar) }, uLb: { value: cab ? new T.Vector4(cab.r, cab.g, cab.b, 1) : new T.Vector4(0, 0, 0, 0) } });
      sh.vertexShader = (inst ? 'attribute vec4 aLc; attribute vec4 aLa; attribute vec4 aLb; varying vec4 vLc; varying vec4 vLa; varying vec4 vLb;\n' : '') + 'varying vec3 vLp; varying vec3 vLn;\n'
        + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvLp = position; vLn = normal;' + (inst ? ' vLc = aLc; vLa = aLa; vLb = aLb;' : ''));
      sh.fragmentShader = 'uniform sampler2D uLiv; uniform vec4 uLz; uniform float uLw; varying vec3 vLp; varying vec3 vLn;\n' + (inst ? 'varying vec4 vLc; varying vec4 vLa; varying vec4 vLb;\n' : 'uniform vec4 uLc; uniform vec4 uLa; uniform vec4 uLb;\n#define vLc uLc\n#define vLa uLa\n#define vLb uLb\n')
        + sh.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
        if (vLc.z > 0.0) {
          vec3 ln = normalize(vLn); float lv = (uLz.w - vLp.y) / (uLz.w - uLz.z); vec3 dX = dFdx(vLp), dY = dFdy(vLp); float ih = 1.0 / (uLz.w - uLz.z);
          if (vLp.x > uLz.y) {
            // cabine : prolonge la colonne de bord du flanc (bandes horizontales continues) ; capot et toit prennent la teinte du haut
            if (vLb.a > 0.5) { float vv = clamp(ln.y > 0.5 ? 0.02 : lv, 0.004, 0.996); diffuseColor.rgb = textureLod(uLiv, vLc.xy + vec2(vLp.z >= 0.0 ? 0.997 : 0.003, vv) * vLc.zw, 0.0).rgb; }
          }
          else if (ln.x < -0.72) {
            vec2 k = vec2(0.5 / uLw, -ih); vec2 q = clamp(vec2(0.5 + vLp.z * k.x, lv), 0.0, 1.0);
            diffuseColor.rgb = textureGrad(uLiv, vLa.xy + q * vLa.zw, dX.zy * k * vLa.zw, dY.zy * k * vLa.zw).rgb;
          } else {
            float il = 1.0 / (uLz.y - uLz.x); float s = vLp.z >= 0.0 ? 1.0 : -1.0; vec2 k = vec2(il * s, -ih); float u = (vLp.x - uLz.x) * il; vec2 q = clamp(vec2(s > 0.0 ? u : 1.0 - u, lv), 0.0, 1.0);
            if (abs(ln.z) < 0.35) q = vec2(s > 0.0 ? 0.002 : 0.998, 0.002);
            diffuseColor.rgb = textureGrad(uLiv, vLc.xy + q * vLc.zw, dX.xy * k * vLc.zw, dY.xy * k * vLc.zw).rgb;
          }
        }`);
    };
    m.customProgramCacheKey = () => (inst ? 'livI' : 'livJ');
    return m;
  }
}

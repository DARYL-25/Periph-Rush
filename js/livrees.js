// ============================================================
// Périph' Rush — livrées des utilitaires et des camions (v58)
// Enseignes inventées pour le jeu, dessinées au canvas : un seul modèle 3D
// par gabarit, l'habillage est projeté sur la tôle par le matériau.
// Dessins en mètres (y vers le bas). `cote(c, w, h)` : flanc derrière la
// cabine ; `ar(c, w, h)` : portes arrière ; `cab` : teinte de la cabine
// (null = peinture du véhicule). Les bords gauche et droit d'un flanc ont
// la même teinte : le dessin sert aux deux côtés du véhicule.
// ============================================================

const FONTS = [['Fredoka Liv', 'fredoka-latin-700-normal'], ['Pacifico Liv', 'pacifico-latin-400-normal'], ['Serif Liv', 'dm-serif-display-latin-400-normal'],
  ['Lilita Liv', 'lilita-one-latin-400-normal'], ['Mont Liv', 'montserrat-latin-900-italic'], ['Mont2 Liv', 'montserrat-latin-700-normal']];
let pret = null;
export function chargerPolices() {
  return pret || (pret = Promise.all(FONTS.map(async ([n, f]) => {
    try { const q = new FontFace(n, `url(${new URL(`assets/fonts/${f}.woff2`, document.baseURI).href})`); await q.load(); document.fonts.add(q); } catch (e) { console.warn('police de livrée', n, e); }
  })));
}

// ---------- outils ----------
const fond = (c, w, h, col) => { c.fillStyle = col; c.fillRect(-0.1, -0.1, w + 0.2, h + 0.2); };
// texte : hauteur de corps t (m), borné à la largeur max
function txt(c, s, x, y, t, col, { f = 'Mont2 Liv', max = 99, al = 'center', st = null, lw = 0.04 } = {}) {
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

// ---------- 1. kivalo : location par téléphone, corail intégral ----------
function cle(c, x, y, s, a, b) { c.save(); c.translate(x, y); c.rotate(-0.5); disque(c, 0, 0, s * 0.30, a); disque(c, -s * 0.09, 0, s * 0.10, b); boite(c, s * 0.2, -s * 0.075, s * 0.72, s * 0.15, s * 0.05, a); boite(c, s * 0.62, 0, s * 0.11, s * 0.20, s * 0.03, a); boite(c, s * 0.80, 0, s * 0.11, s * 0.16, s * 0.03, a); c.restore(); }
const kivalo = { nom: 'Kivalo', cab: '#f2543a', cote(c, w, h) {
  fond(c, w, h, '#f2543a'); for (let i = 4; i > 0; i--) { c.strokeStyle = i % 2 ? '#ff7a55' : '#e04228'; c.lineWidth = 0.17; c.beginPath(); c.arc(w * 0.5, h * 1.12, 0.55 + i * 0.30, Math.PI, 0); c.stroke(); }
  disque(c, w * 0.17, h * 0.40, h * 0.25, '#fff6e8'); cle(c, w * 0.125, h * 0.46, h * 0.40, '#2b1a4a', '#fff6e8');
  txt(c, 'kivalo', w * 0.63, h * 0.38, h * 0.50, '#fff6e8', { f: 'Fredoka Liv', max: w * 0.62 }); txt(c, 'Un camion en deux minutes, au bout du pouce', w * 0.63, h * 0.69, h * 0.095, '#2b1a4a', { max: w * 0.62 });
}, ar(c, w, h) {
  fond(c, w, h, '#2b1a4a'); txt(c, 'kivalo', w / 2, h * 0.26, h * 0.30, '#fff6e8', { f: 'Fredoka Liv', max: w * 0.72 });
  boite(c, w * 0.40, h * 0.43, w * 0.20, h * 0.30, 0.05, '#f2543a'); boite(c, w * 0.425, h * 0.46, w * 0.15, h * 0.21, 0.02, '#fff6e8'); cle(c, w * 0.465, h * 0.585, h * 0.15, '#2b1a4a', '#fff6e8'); txt(c, 'Votre téléphone est la clé', w / 2, h * 0.82, h * 0.062, '#ffb59f', { max: w * 0.76 });
} };

// ---------- 2. Margoline : location de supermarché, marguerites ----------
function fleur(c, x, y, r, pet, coeur) { for (let i = 0; i < 12; i++) { c.save(); c.translate(x, y); c.rotate(i * Math.PI / 6); c.fillStyle = pet; c.beginPath(); c.ellipse(0, -r * 0.62, r * 0.17, r * 0.38, 0, 0, 7); c.fill(); c.restore(); } disque(c, x, y, r * 0.30, coeur); }
const margoline = { nom: 'Margoline', cab: null, cote(c, w, h) {
  fond(c, w, h, '#ffffff'); c.fillStyle = '#cfe6b8'; c.beginPath(); c.ellipse(w * 0.30, h * 1.18, w * 0.42, h * 0.52, 0, 0, 7); c.fill(); c.fillStyle = '#8fc27a'; c.beginPath(); c.ellipse(w * 0.76, h * 1.22, w * 0.36, h * 0.50, 0, 0, 7); c.fill();
  trait(c, [[w * 0.17, h * 0.42], [w * 0.165, h * 1.0]], 0.045, '#3f7d4a'); fleur(c, w * 0.17, h * 0.40, h * 0.34, '#ffc93c', '#8a3b12'); trait(c, [[w * 0.90, h * 0.74], [w * 0.905, h]], 0.03, '#3f7d4a'); fleur(c, w * 0.90, h * 0.72, h * 0.15, '#ff8fb1', '#ffd84d'); fleur(c, w * 0.80, h * 0.84, h * 0.10, '#ffffff', '#ffc93c');
  txt(c, 'Margoline', w * 0.635, h * 0.33, h * 0.36, '#2e6b3c', { f: 'Pacifico Liv', max: w * 0.60 }); boite(c, w * 0.40, h * 0.54, w * 0.42, h * 0.155, 0.08, '#2e6b3c'); txt(c, 'LOCATION AU MARCHÉ', w * 0.61, h * 0.622, h * 0.085, '#ffffff', { max: w * 0.36 });
}, ar(c, w, h) {
  fond(c, w, h, '#ffffff'); c.fillStyle = '#8fc27a'; c.beginPath(); c.ellipse(w / 2, h * 1.12, w * 0.75, h * 0.34, 0, 0, 7); c.fill(); fleur(c, w / 2, h * 0.30, h * 0.24, '#ffc93c', '#8a3b12'); txt(c, 'Margoline', w / 2, h * 0.65, h * 0.17, '#2e6b3c', { f: 'Pacifico Liv', max: w * 0.70 }); txt(c, 'dès 19 € la demi-journée', w / 2, h * 0.885, h * 0.062, '#ffffff', { max: w * 0.70 });
} };

// ---------- 3. Roulotto : agences de location, biais marine et jaune ----------
const roulotto = { nom: 'Roulotto', cab: null, cote(c, w, h) {
  fond(c, w, h, '#ffffff'); poly(c, [[w * 0.10, h], [w * 0.28, h * 0.60], [w * 0.90, h * 0.60], [w * 0.80, h * 0.82], [w * 0.86, h * 0.82], [w * 0.78, h]], '#14306b'); poly(c, [[w * 0.03, h], [w * 0.21, h * 0.60], [w * 0.25, h * 0.60], [w * 0.07, h]], '#ffcf1a');
  txt(c, 'ROULOTTO', w * 0.5, h * 0.33, h * 0.36, '#14306b', { f: 'Mont Liv', max: w * 0.86 }); txt(c, '1 200 fourgons, 300 agences, 0 galère', w * 0.50, h * 0.735, h * 0.09, '#ffffff', { max: w * 0.44 });
  c.save(); c.translate(w * 0.875, h * 0.83); c.rotate(-0.10); boite(c, -w * 0.085, -h * 0.13, w * 0.17, h * 0.26, 0.05, '#ffcf1a'); txt(c, '39 €', 0, -h * 0.025, h * 0.15, '#14306b', { f: 'Mont Liv', max: w * 0.14 }); txt(c, 'la journée', 0, h * 0.075, h * 0.052, '#14306b', { max: w * 0.13 }); c.restore();
}, ar(c, w, h) {
  fond(c, w, h, '#ffcf1a'); poly(c, [[0, h * 0.62], [w, h * 0.42], [w, h], [0, h]], '#14306b'); txt(c, 'ROULOTTO', w / 2, h * 0.25, h * 0.19, '#14306b', { f: 'Mont Liv', max: w * 0.74 }); txt(c, '39 €', w / 2, h * 0.70, h * 0.22, '#ffcf1a', { f: 'Mont Liv', max: w * 0.6 }); txt(c, 'la journée, kilomètres compris', w / 2, h * 0.87, h * 0.052, '#ffffff', { max: w * 0.72 });
} };

// ---------- 4. Piafline : colis, oiseau plié ----------
function oiseau(c, x, y, s, A) { c.save(); c.translate(x, y); c.scale(s, s); [[[[-0.9, 0.18], [-0.1, 0.02], [-0.25, 0.42]], 0], [[[-0.25, 0.42], [-0.1, 0.02], [0.42, 0.30]], 1], [[[-0.1, 0.02], [0.42, 0.30], [0.60, -0.10]], 2], [[[0.60, -0.10], [0.42, 0.30], [0.98, 0.02]], 0], [[[-0.1, 0.02], [0.60, -0.10], [0.05, -0.80]], 1], [[[-0.1, 0.02], [0.05, -0.80], [-0.48, -0.62]], 3]].forEach(([P, i]) => poly(c, P, A[i])); c.restore(); }
const piafline = { nom: 'Piafline', cab: null, cote(c, w, h) {
  fond(c, w, h, '#ffffff'); oiseau(c, w * 0.215, h * 0.46, h * 0.44, ['#0b6b63', '#12938a', '#0a4f58', '#ffb11b']); for (let i = 0; i < 3; i++) trait(c, [[w * (0.03 + i * 0.02), h * (0.60 + i * 0.09)], [w * (0.12 - i * 0.005), h * (0.585 + i * 0.09)]], 0.022, '#ffb11b');
  txt(c, 'piafline', w * 0.70, h * 0.40, h * 0.40, '#0a4f58', { f: 'Fredoka Liv', max: w * 0.53 }); txt(c, 'Les colis qui ne se posent pas', w * 0.67, h * 0.67, h * 0.092, '#12938a', { max: w * 0.55 });
}, ar(c, w, h) {
  fond(c, w, h, '#0a4f58'); poly(c, [[0, h], [w, h * 0.55], [w, h]], '#0b6b63'); oiseau(c, w * 0.48, h * 0.36, h * 0.27, ['#ffffff', '#d7f0ec', '#a9dbd4', '#ffb11b']); txt(c, 'piafline', w / 2, h * 0.70, h * 0.20, '#ffffff', { f: 'Fredoka Liv', max: w * 0.70 }); txt(c, 'Oui, on a sonné.', w / 2, h * 0.87, h * 0.066, '#ffb11b', { max: w * 0.66 });
} };

// ---------- 5. Zéfix : express, indigo et citron vert ----------
const zefix = { nom: 'Zéfix', cab: '#1b1f4e', cote(c, w, h) {
  fond(c, w, h, '#1b1f4e'); for (const [a, b, col] of [[0.05, 0.05, '#c9f230'], [0.12, 0.025, '#c9f230'], [0.165, 0.10, '#3b46b8'], [0.29, 0.03, '#7b86ff']]) poly(c, [[w * a, h * 1.05], [w * (a + b), h * 1.05], [w * (a + b + 0.20), -0.05], [w * (a + 0.20), -0.05]], col);
  txt(c, 'ZÉFIX', w * 0.66, h * 0.42, h * 0.50, '#ffffff', { f: 'Mont Liv', max: w * 0.56 }); txt(c, 'EXPRESS 24 H', w * 0.62, h * 0.73, h * 0.12, '#c9f230', { f: 'Mont Liv', max: w * 0.46 });
}, ar(c, w, h) {
  fond(c, w, h, '#c9f230'); for (let i = 0; i < 4; i++) poly(c, [[w * (0.06 + i * 0.24), h * 0.92], [w * (0.18 + i * 0.24), h * 0.92], [w * (0.26 + i * 0.24), h * 0.72], [w * (0.14 + i * 0.24), h * 0.72]], '#1b1f4e'); txt(c, 'ZÉFIX', w / 2, h * 0.30, h * 0.26, '#1b1f4e', { f: 'Mont Liv', max: w * 0.70 }); txt(c, 'Déjà reparti', w / 2, h * 0.54, h * 0.10, '#1b1f4e', { max: w * 0.62 });
} };

// ---------- 6. Vauclair & Fils : messagers, vert bouteille et crème ----------
function embleme(c, x, y, r) { disque(c, x, y, r, '#f0e2c0'); disque(c, x, y, r * 0.91, '#12382c'); disque(c, x, y, r * 0.84, '#f0e2c0'); disque(c, x, y, r * 0.80, '#12382c'); txt(c, 'V&F', x, y - r * 0.02, r * 0.72, '#f0e2c0', { f: 'Serif Liv', max: r * 1.36 }); trait(c, [[x - r * 0.35, y + r * 0.45], [x + r * 0.35, y + r * 0.45]], r * 0.035, '#c98a3c'); }
const vauclair = { nom: 'Vauclair & Fils', cab: '#12382c', cote(c, w, h) {
  fond(c, w, h, '#12382c'); for (const y of [0.90, 0.935]) { c.fillStyle = '#f0e2c0'; c.fillRect(-0.1, h * y, w + 0.2, h * 0.012); } embleme(c, w * 0.17, h * 0.42, h * 0.30);
  txt(c, 'Vauclair & Fils', w * 0.65, h * 0.34, h * 0.30, '#f0e2c0', { f: 'Serif Liv', max: w * 0.60 }); txt(c, 'MESSAGERS DEPUIS 1921', w * 0.65, h * 0.60, h * 0.082, '#c98a3c', { max: w * 0.52 });
}, ar(c, w, h) { fond(c, w, h, '#12382c'); c.fillStyle = '#f0e2c0'; c.fillRect(-0.1, h * 0.90, w + 0.2, h * 0.012); embleme(c, w / 2, h * 0.36, h * 0.24); txt(c, 'Vauclair & Fils', w / 2, h * 0.75, h * 0.125, '#f0e2c0', { f: 'Serif Liv', max: w * 0.70 }); } };

// ---------- 7. Versoleil : livraison électrique, lever de soleil ----------
const versoleil = { nom: 'Versoleil', cab: null, cote(c, w, h) {
  fond(c, w, h, '#ffffff'); const A = ['#fff3c4', '#ffe28a', '#ffc64d', '#ff9f38', '#f4743b']; A.forEach((col, i) => { c.fillStyle = col; c.beginPath(); c.arc(w * 0.24, h * 1.02, h * (0.86 - i * 0.15), Math.PI, 0); c.fill(); }); c.fillStyle = '#1f7a5a'; c.beginPath(); c.ellipse(w * 0.5, h * 1.25, w * 0.47, h * 0.36, 0, 0, 7); c.fill();
  txt(c, 'versoleil', w * 0.70, h * 0.37, h * 0.34, '#1f7a5a', { f: 'Fredoka Liv', max: w * 0.50 }); txt(c, 'livré à l’électrique', w * 0.72, h * 0.62, h * 0.105, '#f4743b', { max: w * 0.44 });
}, ar(c, w, h) {
  fond(c, w, h, '#1f7a5a'); ['#ffc64d', '#ff9f38', '#f4743b'].forEach((col, i) => { c.fillStyle = col; c.beginPath(); c.arc(w / 2, h * 0.52, h * (0.36 - i * 0.10), Math.PI, 0); c.fill(); }); txt(c, 'versoleil', w / 2, h * 0.64, h * 0.17, '#ffffff', { f: 'Fredoka Liv', max: w * 0.70 }); txt(c, '100 % électrique, 0 % klaxon', w / 2, h * 0.82, h * 0.058, '#ffe28a', { max: w * 0.72 });
} };

// ---------- 8. Bazaro : semi d'enseigne discount ----------
const bazaro = { nom: 'Bazaro', cote(c, w, h) {
  fond(c, w, h, '#ffffff'); const L = 'BAZARO', C = ['#e6257e', '#7a2fd0', '#ff8a1e', '#e6257e', '#0fa3a3', '#7a2fd0'];
  [...L].forEach((q, i) => { const x = w * (0.13 + i * 0.148), y = h * (0.48 + (i % 2 ? 0.03 : -0.03)); c.save(); c.translate(x, y); c.rotate((i % 2 ? 1 : -1) * 0.05); boite(c, -h * 0.34, -h * 0.40, h * 0.68, h * 0.80, h * 0.10, C[i]); txt(c, q, 0, h * 0.02, h * 0.72, '#ffffff', { f: 'Lilita Liv' }); c.restore(); });
}, ar(c, w, h) {
  fond(c, w, h, '#7a2fd0'); poly(c, [[0, 0], [w, 0], [w, h * 0.30], [0, h * 0.38]], '#e6257e'); txt(c, 'BAZARO', w / 2, h * 0.17, h * 0.17, '#ffffff', { f: 'Lilita Liv', max: w * 0.78 }); txt(c, 'Ce camion', w / 2, h * 0.52, h * 0.085, '#ffffff', { max: w * 0.7 }); txt(c, 'roule plein.', w / 2, h * 0.65, h * 0.13, '#ffd84d', { f: 'Lilita Liv', max: w * 0.78 }); txt(c, 'Vos placards aussi.', w / 2, h * 0.80, h * 0.07, '#ffffff', { max: w * 0.74 });
} };

// ---------- 9. Fruitéa : semi frigorifique, agrumes ----------
function agrume(c, x, y, r, peau, chair, blanc = '#fff4dc') { disque(c, x, y, r, peau); disque(c, x, y, r * 0.91, blanc); for (let i = 0; i < 9; i++) { c.save(); c.translate(x, y); c.rotate(i * Math.PI * 2 / 9); c.fillStyle = chair; c.beginPath(); c.moveTo(0, -r * 0.10); c.quadraticCurveTo(r * 0.34, -r * 0.62, r * 0.23, -r * 0.80); c.quadraticCurveTo(0, -r * 0.90, -r * 0.23, -r * 0.80); c.quadraticCurveTo(-r * 0.34, -r * 0.62, 0, -r * 0.10); c.fill(); c.restore(); } }
const feuille = (c, x, y, s, a, col) => { c.save(); c.translate(x, y); c.rotate(a); c.fillStyle = col; c.beginPath(); c.moveTo(0, 0); c.quadraticCurveTo(s * 0.5, -s * 0.42, s, 0); c.quadraticCurveTo(s * 0.5, s * 0.42, 0, 0); c.fill(); c.restore(); };
const fruitea = { nom: 'Fruitéa', cote(c, w, h) {
  fond(c, w, h, '#fff4dc'); feuille(c, w * 0.17, h * 0.30, h * 0.6, -0.6, '#3b8f4c'); feuille(c, w * 0.80, h * 0.75, h * 0.6, -0.4, '#3b8f4c'); agrume(c, w * 0.12, h * 0.55, h * 0.52, '#f07f13', '#ffa62b'); agrume(c, w * 0.235, h * 0.93, h * 0.30, '#8cc63f', '#c4e36b'); agrume(c, w * 0.905, h * 0.42, h * 0.46, '#e0463f', '#ff7f6e'); agrume(c, w * 0.80, h * 0.98, h * 0.30, '#f5c518', '#ffe26a');
  txt(c, 'Fruitéa', w * 0.52, h * 0.40, h * 0.62, '#1f5f3a', { f: 'Lilita Liv', max: w * 0.46 }); txt(c, 'Du verger au marché, avant le lever du jour', w * 0.52, h * 0.79, h * 0.13, '#e0463f', { max: w * 0.44 });
}, ar(c, w, h) { fond(c, w, h, '#1f5f3a'); agrume(c, w / 2, h * 0.36, h * 0.30, '#f07f13', '#ffa62b'); feuille(c, w * 0.62, h * 0.12, h * 0.26, -0.3, '#8cc63f'); txt(c, 'Fruitéa', w / 2, h * 0.79, h * 0.19, '#fff4dc', { f: 'Lilita Liv', max: w * 0.74 }); } };

// ---------- 10. Nordalis : semi bâchée, aurore ----------
const nordalis = { nom: 'Nordalis', cote(c, w, h) {
  fond(c, w, h, '#0c1738'); for (let k = 0; k < 4; k++) { const col = ['#19c7a3', '#2f7bff', '#7be0c0', '#8a5bff'][k]; c.fillStyle = deg(c, 0, h * 0.05, 0, h * 0.95, [[0, col + '00'], [0.55, col + '88'], [1, col + '00']]); c.beginPath(); const n = 60; for (let i = 0; i <= n; i++) { const x = (w * i) / n, e = Math.sin(Math.PI * i / n); c[i ? 'lineTo' : 'moveTo'](x, h * (0.42 + k * 0.07 - 0.28 * e + 0.09 * Math.sin(i * 0.22 + k * 1.7))); } for (let i = n; i >= 0; i--) { const x = (w * i) / n, e = Math.sin(Math.PI * i / n); c.lineTo(x, h * (0.44 + k * 0.07 + 0.42 * e + 0.07 * Math.sin(i * 0.19 + k))); } c.fill(); }
  txt(c, 'N O R D A L I S', w / 2, h * 0.44, h * 0.42, '#ffffff', { f: 'Mont2 Liv', max: w * 0.74 }); txt(c, 'Paris · Oslo · Turin · Gdansk', w / 2, h * 0.76, h * 0.12, '#bfeee0', { max: w * 0.5 });
}, ar(c, w, h) { fond(c, w, h, '#0c1738'); c.fillStyle = deg(c, 0, 0, w, h, [[0, '#19c7a300'], [0.5, '#19c7a3cc'], [1, '#2f7bff00']]); c.fillRect(0, 0, w, h); txt(c, 'NORDALIS', w / 2, h * 0.36, h * 0.14, '#ffffff', { max: w * 0.76 }); txt(c, 'Le nord, sans le perdre', w / 2, h * 0.56, h * 0.065, '#bfeee0', { max: w * 0.74 }); } };

// ---------- 11. Déménago : caisse de déménagement ----------
const demenago = { nom: 'Déménago', cote(c, w, h) {
  fond(c, w, h, '#ffd23f'); c.fillStyle = '#e8b51f'; c.fillRect(-0.1, h * 0.90, w + 0.2, h * 0.2);
  for (const [x, y, a, b, col] of [[0.05, 0.62, 0.15, 0.28, '#b9793f'], [0.08, 0.38, 0.11, 0.24, '#d79a5b'], [0.21, 0.70, 0.10, 0.20, '#a5662f']]) { boite(c, w * x, h * y, w * a, h * b, 0.03, col); c.fillStyle = '#f3d9b1'; c.fillRect(w * (x + a / 2 - 0.008), h * y, w * 0.016, h * b); }
  trait(c, [[w * 0.90, h * 0.90], [w * 0.90, h * 0.42]], 0.05, '#23314f'); poly(c, [[w * 0.86, h * 0.42], [w * 0.94, h * 0.42], [w * 0.925, h * 0.22], [w * 0.875, h * 0.22]], '#e4572e'); boite(c, w * 0.70, h * 0.66, w * 0.15, h * 0.17, 0.09, '#e4572e'); boite(c, w * 0.685, h * 0.74, w * 0.18, h * 0.13, 0.05, '#c2431f');
  txt(c, 'déménago', w * 0.55, h * 0.34, h * 0.30, '#23314f', { f: 'Fredoka Liv', max: w * 0.56 }); txt(c, 'Même le piano. Surtout le piano.', w * 0.50, h * 0.565, h * 0.082, '#23314f', { max: w * 0.44 });
}, ar(c, w, h) { fond(c, w, h, '#ffd23f'); txt(c, 'déménago', w / 2, h * 0.22, h * 0.17, '#23314f', { f: 'Fredoka Liv', max: w * 0.78 }); boite(c, w * 0.18, h * 0.42, w * 0.64, h * 0.26, 0.14, '#e4572e'); boite(c, w * 0.12, h * 0.54, w * 0.76, h * 0.20, 0.08, '#c2431f'); txt(c, 'Canapé à bord', w / 2, h * 0.86, h * 0.085, '#23314f', { max: w * 0.72 }); } };

// ---------- 12. Maison Boréalia : mobilier ----------
const borealia = { nom: 'Maison Boréalia', cote(c, w, h) {
  fond(c, w, h, '#efe6d8'); disque(c, w * 0.20, h * 0.44, h * 0.34, '#d9764a'); trait(c, [[w * 0.10, h * 0.94], [w * 0.13, h * 0.66]], 0.05, '#2f3b3a'); trait(c, [[w * 0.29, h * 0.94], [w * 0.26, h * 0.66]], 0.05, '#2f3b3a'); boite(c, w * 0.095, h * 0.58, w * 0.20, h * 0.12, 0.06, '#2f5d62'); c.save(); c.translate(w * 0.10, h * 0.60); c.rotate(-0.28); boite(c, -0.05, -h * 0.40, h * 0.12, h * 0.44, 0.07, '#2f5d62'); c.restore();
  txt(c, 'Maison Boréalia', w * 0.68, h * 0.40, h * 0.26, '#2f3b3a', { f: 'Serif Liv', max: w * 0.54 }); txt(c, 'MOBILIER LIVRÉ, MONTÉ, ADMIRÉ', w * 0.65, h * 0.63, h * 0.07, '#d9764a', { max: w * 0.52 });
}, ar(c, w, h) { fond(c, w, h, '#2f5d62'); disque(c, w / 2, h * 0.34, h * 0.20, '#d9764a'); txt(c, 'Maison Boréalia', w / 2, h * 0.68, h * 0.12, '#efe6d8', { f: 'Serif Liv', max: w * 0.74 }); } };

// ordre = numéro de la livrée ; v : utilitaires (aussi au garage), c : caisses, s : semi-remorques
export const LIVREES = [kivalo, margoline, roulotto, piafline, zefix, vauclair, versoleil, demenago, borealia, bazaro, fruitea, nordalis];
export const LIV_VANS = [0, 1, 2, 3, 4, 5, 6];
export const PASTILLE = [['#f2543a', '#2b1a4a'], ['#ffffff', '#ffc93c'], ['#14306b', '#ffcf1a'], ['#ffffff', '#0a4f58'], ['#1b1f4e', '#c9f230'], ['#12382c', '#f0e2c0'], ['#ffffff', '#1f7a5a']];

// ---------- atlas ----------
const N = 2048, RG = 256, IN = 2;
// cases en pixels : [flanc x, y, l, arrière x, y, l]
const CASES = LIVREES.map((_, i) => (i < 9 ? [(i % 2) * 1024, (i >> 1) * RG, 768, (i % 2) * 1024 + 768, (i >> 1) * RG, 256] : [0, (i - 4) * RG, 1792, 1792, (i - 4) * RG, 256]));
const DIM = (i) => (i < 7 ? [4.0, 2.05, 2.0] : i < 9 ? [4.1, 2.26, 2.1] : [13.6, 2.8, 2.5]);   // largeur du flanc, hauteur, largeur arrière (m)
function dessiner(c, i, X, Y, W, X2, W2, H) {
  const [w, h, wa] = DIM(i), L = LIVREES[i];
  c.save(); c.beginPath(); c.rect(X, Y, W, H); c.clip(); c.translate(X, Y); c.scale(W / w, H / h); L.cote(c, w, h); c.restore();
  c.save(); c.beginPath(); c.rect(X2, Y, W2, H); c.clip(); c.translate(X2, Y); c.scale(W2 / wa, H / h); L.ar(c, wa, h); c.restore();
}
const texture = (T, cv, an) => { const t = new T.CanvasTexture(cv); t.colorSpace = T.SRGBColorSpace; t.anisotropy = an; t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.flipY = false; return t; };
const toile = (w, h) => { const cv = document.createElement('canvas'); cv.width = w; cv.height = h; return cv; };
const hex = (T, s) => (s ? new T.Color(s) : null);

export class Livrees {
  constructor(T) {
    this.T = T; const cv = toile(N, N); this.atlas = texture(T, cv, 4);
    // par livrée : flanc et arrière en coordonnées de texture (x, y, l, h), teinte de cabine
    this.cases = CASES.map((q) => ({ cote: [(q[0] + IN) / N, (q[1] + IN) / N, (q[2] - 2 * IN) / N, (RG - 2 * IN) / N], ar: [(q[3] + IN) / N, (q[4] + IN) / N, (q[5] - 2 * IN) / N, (RG - 2 * IN) / N] }));
    this.cab = LIVREES.map((l) => hex(T, l.cab));
    this.joueur = null; this.jIdx = -1;
    const tout = () => { const c = cv.getContext('2d'); CASES.forEach((q, i) => dessiner(c, i, q[0], q[1], q[2], q[3], q[5], RG)); this.atlas.needsUpdate = true; if (this.jIdx >= 0) this._joueur(); };
    tout(); this.pret = chargerPolices().then(tout);
  }
  _joueur() { const c = this.jcv.getContext('2d'); dessiner(c, this.jIdx, 0, 0, 1536, 1536, 512, 768); this.joueur.needsUpdate = true; }
  // livrée du joueur : dessinée à part, trois fois plus fine
  pourJoueur(i) {
    if (!this.joueur) { this.jcv = toile(2048, 768); this.joueur = texture(this.T, this.jcv, 8); }
    if (i !== this.jIdx) { this.jIdx = i; this._joueur(); }
    return { map: this.joueur, cote: [IN / 2048, IN / 768, (1536 - 2 * IN) / 2048, 1 - (2 * IN) / 768], ar: [(1536 + IN) / 2048, IN / 768, (512 - 2 * IN) / 2048, 1 - (2 * IN) / 768] };
  }

  // véhicule construit à l'unité (joueur, garage, scène d'accident) : peinture mise en cache par teinte ou livrée
  peinture(zone, liv, couleur) { const k = `${zone}:${liv}:${couleur}`; this._p = this._p || new Map(); if (liv >= 0) this.pourJoueur(liv); if (!this._p.has(k)) this._p.set(k, this.materiau(zone, { joueur: liv, unique: true, couleur: liv >= 0 && this.cab[liv] === null && LIV_VANS.includes(liv) ? 0xffffff : couleur })); return this._p.get(k); }

  // peinture qui reçoit une livrée ; zone = [x arrière, x cabine, y bas, y haut, demi-largeur] dans le repère du modèle.
  // Trafic : attributs par instance (numéro de case) ; joueur : uniformes.
  materiau(zone, { joueur = -1, couleur = 0xffffff, unique = false } = {}) {
    const T = this.T, inst = !unique;
    const m = new T.MeshPhysicalMaterial({ color: couleur, metalness: 0.05, roughness: 0.42, clearcoat: 0.7, clearcoatRoughness: 0.12, envMapIntensity: 1.0 });
    const J = inst ? null : joueur >= 0 ? this.pourJoueur(joueur) : { map: this.atlas, cote: [0, 0, 0, 0], ar: [0, 0, 0, 0] }, cab = inst || joueur < 0 ? null : this.cab[joueur];
    m.onBeforeCompile = (sh) => {
      Object.assign(sh.uniforms, { uLiv: { value: inst ? this.atlas : J.map }, uLz: { value: new T.Vector4(...zone) }, uLw: { value: zone[4] } });
      if (!inst) Object.assign(sh.uniforms, { uLc: { value: new T.Vector4(...J.cote) }, uLa: { value: new T.Vector4(...J.ar) }, uLb: { value: cab ? new T.Vector4(cab.r, cab.g, cab.b, 1) : new T.Vector4(0, 0, 0, 0) } });
      sh.vertexShader = (inst ? 'attribute vec4 aLc; attribute vec4 aLa; attribute vec4 aLb; varying vec4 vLc; varying vec4 vLa; varying vec4 vLb;\n' : '') + 'varying vec3 vLp; varying vec3 vLn;\n'
        + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvLp = position; vLn = normal;' + (inst ? ' vLc = aLc; vLa = aLa; vLb = aLb;' : ''));
      sh.fragmentShader = 'uniform sampler2D uLiv; uniform vec4 uLz; uniform float uLw; varying vec3 vLp; varying vec3 vLn;\n' + (inst ? 'varying vec4 vLc; varying vec4 vLa; varying vec4 vLb;\n' : 'uniform vec4 uLc; uniform vec4 uLa; uniform vec4 uLb;\n#define vLc uLc\n#define vLa uLa\n#define vLb uLb\n')
        + sh.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
        if (vLc.z > 0.0) {
          vec3 ln = normalize(vLn); float lv = (uLz.w - vLp.y) / (uLz.w - uLz.z); vec3 dX = dFdx(vLp), dY = dFdy(vLp); float ih = 1.0 / (uLz.w - uLz.z);
          if (vLp.x > uLz.y) { diffuseColor.rgb = mix(diffuseColor.rgb, vLb.rgb, vLb.a); }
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

// ============================================================
// Périph' Rush — livrées des utilitaires et des camions (v61)
// Couleurs, emblèmes propres au jeu et mentions de service, dessinés au canvas : un seul modèle 3D
// par gabarit, l'habillage est projeté sur la tôle par le matériau.
// Dessins en mètres (y vers le bas). `cote(c, w, h)` : flanc derrière la
// cabine ; `ar(c, w, h)` : portes arrière ; `cab` : 1 = la cabine prolonge
// le flanc, 0 = peinture du véhicule.
// ============================================================

// ---------- outils ----------
const fond = (c, w, h, col) => { c.fillStyle = col; c.fillRect(-0.1, -0.1, w + 0.2, h + 0.2); };
const poly = (c, P, col) => { c.fillStyle = col; c.beginPath(); P.forEach((p, i) => c[i ? 'lineTo' : 'moveTo'](p[0], p[1])); c.closePath(); c.fill(); };

// Flottes (v60) : couleurs seules, ni texte ni logo. Repère d'un flanc : x = 0 à l'arrière, x = w au dos de la cabine, des deux côtés
// (le shader retourne le flanc gauche). Le bord x = w se prolonge sur la cabine, y = 0 sur le pavillon, x = 0 sur les portes arrière.
const bande = (c, w, y0, y1, col) => { c.fillStyle = col; c.fillRect(-0.1, y0, w + 0.2, y1 - y0); };
// biais : bloc plein jusqu'à l'arrière, coupé en oblique (xh en haut, xb en bas)
const biais = (c, h, x0h, x0b, xh, xb, col) => poly(c, [[x0h, -0.02], [xh, -0.02], [xb, h + 0.02], [x0b, h + 0.02]], col);
// voile : bloc arrière à bord courbe
const voile = (c, h, xh, xm, xb, col) => { c.fillStyle = col; c.beginPath(); c.moveTo(-0.1, -0.02); c.lineTo(xh, -0.02); c.quadraticCurveTo(xm, h * 0.62, xb, h + 0.02); c.lineTo(-0.1, h + 0.02); c.fill(); };
const B = '#f7f8f9';

const L = (nom, cote, ar, cab = 1) => ({ nom, cab, cote, ar });
const cielC = '#0c9bd7', rougeC = '#d8062f', bleuC = '#0b86cf', vertC = '#12953a', roiC = '#1a56a5', violetC = '#6547ad', brunC = '#4a3018', orC = '#f2ac1f', nuitC = '#1f2c3a', cyanC = '#1aa3dd', marineC = '#1b2f80';

// ---------- emblèmes (dessins propres au jeu, sans lettre) : carré de 100 unités centré sur 0 ----------
const P2 = (c, d, col) => { c.fillStyle = col; c.fill(new Path2D(d), 'evenodd'); };
const rond = (c, x, y, r, col) => { c.fillStyle = col; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); };
const arc = (c, x, y, r, a, b, e, col) => { c.strokeStyle = col; c.lineWidth = e; c.lineCap = 'round'; c.beginPath(); c.arc(x, y, r, a, b); c.stroke(); };
const seg = (c, e, col, ...p) => { c.strokeStyle = col; c.lineWidth = e; c.lineCap = c.lineJoin = 'round'; c.beginPath(); p.forEach(([x, y], i) => c[i ? 'lineTo' : 'moveTo'](x, y)); c.stroke(); };
const etoile4 = (c, x, y, r, k, a, b) => { for (let i = 0; i < 4; i++) { c.save(); c.translate(x, y); c.rotate(i * Math.PI / 2); P2(c, `M0 0 L0 ${-r} L${r * k} ${-r * k} Z`, a); P2(c, `M0 0 L0 ${-r} L${-r * k} ${-r * k} Z`, b); c.restore(); } };
const EMB = {
  // repère de carte dont le cœur est un volant
  repere(c, a, f) { P2(c, 'M0 49 C-11 30 -36 12 -36 -14 A36 36 0 1 1 36 -14 C36 12 11 30 0 49 Z', a); arc(c, 0, -14, 20, 0, 7, 6.5, f); rond(c, 0, -14, 6.5, f); seg(c, 6, f, [-19, -14], [19, -14]); seg(c, 6, f, [0, -12], [0, 5]); },
  // hirondelle en vol
  oiseau(c, a, b) { P2(c, 'M48 -14 C38 -22 27 -21 19 -13 C10 -30 -8 -43 -34 -46 C-20 -33 -12 -20 -9 -5 C-20 6 -34 14 -49 17 L-30 21 L-43 37 C-22 34 -2 26 10 13 C24 10 34 2 37 -9 Z', a); P2(c, 'M10 13 C6 28 -4 41 -20 48 C-17 38 -16 30 -18 24.5 C-7 22 2 18 10 13 Z', b); },
  // chronomètre lancé
  chrono(c, a, b) { arc(c, 12, 5, 29, 0, 7, 9, a); seg(c, 9, a, [12, -38], [12, -30]); seg(c, 9, a, [2, -42], [22, -42]); seg(c, 8, a, [36, -23], [40, -27]); c.save(); c.translate(12, 5); c.rotate(0.75); P2(c, 'M-4.5 5 L0 -21 L4.5 5 Z', a); c.restore(); rond(c, 12, 5, 5.5, a); seg(c, 8, b, [-46, -12], [-27, -12]); seg(c, 8, a, [-38, 6], [-29, 6]); seg(c, 8, b, [-46, 24], [-24, 24]); },
  // feuille traversée d'un éclair
  feuille(c, a, b, f) { P2(c, 'M-34 44 C-48 6 -28 -36 44 -46 C48 14 22 46 -22 38 L-30 48 Z', a); P2(c, 'M-34 44 C-14 26 12 0 44 -46 C48 14 22 46 -22 38 L-30 48 Z', b); P2(c, 'M14 -28 L-18 6 L0 6 L-10 32 L24 -4 L6 -4 Z', f); },
  // route vers l'horizon
  route(c, a, r, f) { c.save(); c.beginPath(); c.arc(0, 0, 47, 0, 7); c.clip(); c.fillStyle = a; c.fillRect(-50, -50, 100, 100); rond(c, 0, -8, 20, r); c.fillStyle = a; c.fillRect(-50, -6, 100, 60); P2(c, 'M-5 -6 H5 L40 50 H-40 Z', f); P2(c, 'M-1.2 0 H1.2 L2 9 H-2 Z M-2.6 15 H2.6 L3.8 28 H-3.8 Z M-4.8 35 H4.8 L6.4 50 H-6.4 Z', a); c.restore(); },
  // rosace de quatre pétales
  rosace(c, a, b) { for (let i = 0; i < 4; i++) { c.save(); c.rotate(i * Math.PI / 2); P2(c, 'M3 -3 V-28 A19 19 0 0 1 22 -47 H47 V-22 A19 19 0 0 1 28 -3 Z', i % 2 ? b : a); c.restore(); } },
  // rose des vents
  vents(c, a, b) { arc(c, 0, 0, 40, 0, 7, 3.4, a); c.save(); c.rotate(Math.PI / 4); etoile4(c, 0, 0, 31, 0.20, b, a); c.restore(); etoile4(c, 0, 0, 49, 0.19, a, b); },
  // soleil sur la mer
  mer(c, a, r) { rond(c, 0, -20, 23, r); for (const [y, k] of [[8, 1], [24, 0.8], [40, 0.55]]) { c.strokeStyle = a; c.lineWidth = 8.5; c.lineCap = 'round'; c.beginPath(); for (let i = 0; i <= 40; i++) c[i ? 'lineTo' : 'moveTo']((i / 20 - 1) * 46 * k, y + 4.5 * Math.sin(i / 40 * Math.PI * 4)); c.stroke(); } },
  // lune et étoile
  lune(c, a, f, b) { rond(c, -4, 0, 45, a); rond(c, 14, -10, 37, f); etoile4(c, 22, -14, 21, 0.24, b, b); },
  // cabas
  cabas(c, a, b) { arc(c, 0, -20, 17, Math.PI, 0, 7, a); P2(c, 'M-36 -18 H36 L43 42 A6 6 0 0 1 37 48 H-37 A6 6 0 0 1 -43 42 Z', a); c.fillStyle = b; c.fillRect(-39.8, 14, 79.6, 9); },
  // cristal de neige
  neige(c, a, b) { for (let i = 0; i < 6; i++) { c.save(); c.rotate(i * Math.PI / 3); seg(c, 7, i % 2 ? b : a, [0, 0], [0, -45]); seg(c, 6, i % 2 ? b : a, [-13, -40], [0, -27], [13, -40]); c.restore(); } rond(c, 0, 0, 8, a); },
};
const pose = (c, x, y, t, n, ...col) => { c.save(); c.translate(x, y); c.scale(t / 100, t / 100); EMB[n](c, ...col); c.restore(); };
// mentions de service (corps t en mètres)
const mot = (c, s, x, y, t, col, al = 'center', max = al === 'left' ? 0.68 : 99) => { c.save(); c.translate(x, y); c.scale(0.01, 0.01); c.font = `700 ${t * 100}px "Barlow Condensed", "Arial Narrow", sans-serif`; c.textAlign = al; c.textBaseline = 'middle'; c.fillStyle = col; const lm = c.measureText(s).width / 100; if (lm > max) c.scale(max / lm, max / lm); c.fillText(s, 0, 0); c.restore(); };

// Fenêtre non retournée du flanc (emblème et mentions lisibles des deux côtés) : fond uni ou bandes horizontales obligatoires
// entre FEN[0] et FEN[1] ; emblème au centre, repris en petit sur les portes de cabine.
export const FEN = [0.50, 0.98];
const MX = 0.74, MY = 0.345, MT = 0.58;
const flanc = (c, w, h, n, col, s, ct) => { pose(c, w * MX, h * MY, h * MT, n, ...col); if (s) mot(c, s, w * MX, h * 0.80, h * 0.086, ct, 'center', w * 0.42); };
const portes = (c, w, h, n, col, L2, ct) => { pose(c, w * 0.29, h * 0.27, h * 0.20, n, ...col); L2.forEach((s, i) => mot(c, s, w * 0.56, h * (0.225 + i * 0.062), h * (i ? 0.046 : 0.054), ct, 'left')); mot(c, 'Arrêts fréquents', w * 0.56, h * 0.80, h * 0.036, ct, 'left'); };

const ciel = L('Bleu ciel', (c, w, h) => { fond(c, w, h, cielC); biais(c, h, w * 0.30, w * 0.13, w * 0.36, w * 0.19, '#ffffff'); biais(c, h, w * 0.385, w * 0.215, w * 0.405, w * 0.235, '#ffffff'); flanc(c, w, h, 'repere', ['#ffffff', cielC], 'En libre-service 24 h/24', '#ffffff'); }, (c, w, h) => { fond(c, w, h, cielC); portes(c, w, h, 'repere', ['#ffffff', cielC], ['Libre-service', '24 h/24, 7 j/7'], '#ffffff'); });
const rouge = L('Blanc et rouge', (c, w, h) => { fond(c, w, h, B); biais(c, h, -0.1, -0.1, w * 0.40, w * 0.18, rougeC); biais(c, h, w * 0.425, w * 0.205, w * 0.455, w * 0.235, '#3b3f46'); flanc(c, w, h, 'oiseau', [rougeC, '#3b3f46'], 'Livraison à domicile', '#3b3f46'); }, (c, w, h) => { fond(c, w, h, rougeC); portes(c, w, h, 'oiseau', ['#ffffff', '#ffd3d8'], ['Livraison', 'à domicile'], '#ffffff'); });
const bleu = L('Blanc et bleu', (c, w, h) => { fond(c, w, h, B); voile(c, h, w * 0.20, w * 0.20, w * 0.47, '#8fd0f2'); voile(c, h, w * 0.16, w * 0.16, w * 0.39, bleuC); flanc(c, w, h, 'chrono', [bleuC, '#8fd0f2'], 'Colis express avant 13 h', '#2b3440'); }, (c, w, h) => { fond(c, w, h, bleuC); portes(c, w, h, 'chrono', ['#ffffff', '#bfe6fa'], ['Colis express', 'avant 13 h'], '#ffffff'); });
const vert = L('Blanc et vert', (c, w, h) => { fond(c, w, h, B); voile(c, h, w * 0.47, w * 0.24, w * 0.19, '#9bd36a'); voile(c, h, w * 0.40, w * 0.19, w * 0.13, vertC); flanc(c, w, h, 'feuille', [vertC, '#58b947', '#ffffff'], 'Véhicule 100 % électrique', vertC); }, (c, w, h) => { fond(c, w, h, vertC); portes(c, w, h, 'feuille', ['#ffffff', '#d9f2cf', vertC], ['Zéro émission', '100 % électrique'], '#ffffff'); });
const roi = L('Blanc, bleu roi et rouge', (c, w, h) => { fond(c, w, h, B); biais(c, h, -0.1, -0.1, w * 0.36, w * 0.36 - h * 0.55, roiC); bande(c, w, h - 0.20, h - 0.13, rougeC); flanc(c, w, h, 'route', [roiC, rougeC, '#ffffff'], 'Location dès une heure', roiC); }, (c, w, h) => { fond(c, w, h, roiC); bande(c, w, h - 0.20, h - 0.13, rougeC); portes(c, w, h, 'route', ['#ffffff', rougeC, roiC], ['Location', 'dès une heure'], '#ffffff'); });
const violet = L('Blanc et violet', (c, w, h) => { fond(c, w, h, B); biais(c, h, w * 0.42, w * 0.42 - h * 0.45, w * 0.47, w * 0.47 - h * 0.45, '#b9a6e3'); biais(c, h, -0.1, -0.1, w * 0.40, w * 0.40 - h * 0.45, violetC); flanc(c, w, h, 'rosace', [violetC, '#a58fdc'], 'Location en magasin', violetC); }, (c, w, h) => { fond(c, w, h, violetC); portes(c, w, h, 'rosace', ['#ffffff', '#cfc0f2'], ['Location', 'en magasin'], '#ffffff'); });
const brun = L('Brun et or', (c, w, h) => { fond(c, w, h, brunC); bande(c, w, h - 0.62, h - 0.575, orC); flanc(c, w, h, 'vents', [orC, '#c98412'], 'Services internationaux', orC); }, (c, w, h) => { fond(c, w, h, brunC); bande(c, w, h - 0.62, h - 0.575, orC); portes(c, w, h, 'vents', [orC, '#c98412'], ['Services', 'internationaux'], orC); });
const ruban = (c, w, y0, y1, e, col) => { c.strokeStyle = col; c.lineWidth = e; c.lineCap = 'butt'; c.beginPath(); c.moveTo(-0.1, y0); c.bezierCurveTo(w * 0.22, y0, w * 0.22, y1, w * 0.49, y1); c.lineTo(w + 0.1, y1); c.stroke(); };
const onde = L('Blanc, bleu clair et rouge', (c, w, h) => { fond(c, w, h, B); ruban(c, w, h * 0.14, h - 0.24, 0.20, '#35a9dc'); ruban(c, w, h * 0.14 + 0.15, h - 0.09, 0.05, rougeC); flanc(c, w, h, 'mer', ['#35a9dc', rougeC], '', B); }, (c, w, h) => { fond(c, w, h, B); bande(c, w, h * 0.14 - 0.10, h * 0.14 + 0.10, '#35a9dc'); bande(c, w, h * 0.14 + 0.125, h * 0.14 + 0.175, rougeC); pose(c, w * 0.29, h * 0.38, h * 0.20, 'mer', '#35a9dc', rougeC); mot(c, 'Location', w * 0.56, h * 0.35, h * 0.054, '#1b5f8c', 'left'); mot(c, 'week-end et semaine', w * 0.56, h * 0.41, h * 0.042, '#1b5f8c', 'left'); });
const nuit = L('Bleu nuit', (c, w, h) => { fond(c, w, h, nuitC); biais(c, h, w * 0.30, w * 0.30 - h * 0.45, w * 0.33, w * 0.33 - h * 0.45, '#ffffff'); biais(c, h, -0.1, -0.1, w * 0.28, w * 0.28 - h * 0.45, cyanC); flanc(c, w, h, 'lune', [cyanC, nuitC, '#ffffff'], 'Livré demain matin', '#ffffff'); }, (c, w, h) => { fond(c, w, h, cyanC); portes(c, w, h, 'lune', ['#ffffff', cyanC, nuitC], ['Livré', 'demain matin'], '#ffffff'); });
// semi-remorques (la cabine garde sa peinture)
const semiM = L('Semi marine et vert', (c, w, h) => { fond(c, w, h, '#f7f8f9'); biais(c, h, -0.1, -0.1, w * 0.30, w * 0.30 - h * 0.6, marineC); biais(c, h, w * 0.315, w * 0.315 - h * 0.6, w * 0.345, w * 0.345 - h * 0.6, vertC); biais(c, h, w * 0.36, w * 0.36 - h * 0.6, w * 0.368, w * 0.368 - h * 0.6, '#7fb7e6'); pose(c, w * MX, h * 0.36, h * 0.52, 'cabas', marineC, '#7fb7e6'); mot(c, 'Petits prix, grands trajets', w * MX, h * 0.78, h * 0.125, marineC); }, (c, w, h) => { fond(c, w, h, vertC); bande(c, w, h * 0.20, h * 0.50, '#ffffff'); pose(c, w * 0.27, h * 0.35, h * 0.23, 'cabas', marineC, '#7fb7e6'); mot(c, 'Petits prix,', w * 0.56, h * 0.315, h * 0.055, marineC, 'left'); mot(c, 'grands trajets', w * 0.56, h * 0.38, h * 0.055, marineC, 'left'); }, 0);
const semiF = L('Semi frigorifique', (c, w, h) => { fond(c, w, h, '#f7f8f9'); ruban(c, w, h * 0.10, h * 0.76, 0.10, '#bfe3f5'); ruban(c, w, h * 0.19, h * 0.835, 0.10, '#3aa6dc'); ruban(c, w, h * 0.33, h * 0.98, 0.62, roiC); pose(c, w * MX, h * 0.37, h * 0.56, 'neige', roiC, '#3aa6dc'); }, (c, w, h) => { fond(c, w, h, '#f7f8f9'); bande(c, w, h * 0.72, h + 0.1, roiC); pose(c, w * 0.27, h * 0.33, h * 0.24, 'neige', roiC, '#3aa6dc'); mot(c, 'Froid contrôlé', w * 0.56, h * 0.31, h * 0.055, roiC, 'left'); mot(c, '−20 °C à +5 °C', w * 0.56, h * 0.375, h * 0.050, roiC, 'left'); }, 0);

// ordre = numéro de la livrée ; utilitaires d'abord (aussi au garage), puis semi-remorques
export const LIVREES = [ciel, rouge, bleu, vert, roi, violet, brun, onde, nuit, semiM, semiF];
export const LIV_VANS = [0, 1, 2, 3, 4, 5, 6, 7, 8];
export const PASTILLE = [[cielC, '#ffffff'], [B, rougeC], [B, bleuC], [B, vertC], [roiC, rougeC], [B, violetC], [brunC, orC], ['#35a9dc', rougeC], [nuitC, cyanC]];

// ---------- tôlerie des fourgons ----------
// Panneaux emboutis, portes, rail et trappe : relief calculé une fois par gabarit (pente x, pente y, noir, ombre), lu par le matériau.
// Aucun triangle de plus, même netteté à toutes les distances.
const RL = 1024, RH = 512, RF = 704;                                       // flanc 0–704, arrière 704–1024
const ESSIEU = { '-2.65': -1.51, '-2.775': -1.865, '-3.1': -2.19, '-3.425': -1.865 };   // x arrière de la zone → essieu arrière
function tolerie(T, z) {
  const ax = ESSIEU[z[0]] - z[0], w = z[1] - z[0], hw = z[4], top = z[3], h = top - z[2], bl = top < 2.2 ? 1.225 : 1.35, m = (z[1] + z[0] + 0.14) / 2 - 0.10 - z[0], by = bl - 0.17;
  const a = toile(RL, RH).getContext('2d', { willReadFrequently: true }), n = toile(RL, RH).getContext('2d', { willReadFrequently: true });
  a.fillStyle = '#c0c0c0'; a.fillRect(0, 0, RL, RH); n.fillStyle = '#000'; n.fillRect(0, 0, RL, RH);
  const face = (x0, l, W, f) => { for (const c of [a, n]) { c.save(); c.beginPath(); c.rect(x0, 0, l, RH); c.clip(); c.translate(x0, 0); c.scale(l / W, RH / h); } f((y) => top - y); a.restore(); n.restore(); };
  const rr = (c, x0, y0, x1, y1, r) => { c.beginPath(); c.roundRect(Math.min(x0, x1), Math.min(y0, y1), Math.abs(x1 - x0), Math.abs(y1 - y0), r); };
  const plaque = (c, col, x0, y0, x1, y1, r) => { c.fillStyle = col; rr(c, x0, y0, x1, y1, r); c.fill(); };
  const creux = (x0, y0, x1, y1, r = 0.07) => { if (x1 - x0 > 0.18) plaque(a, '#404040', x0, y0, x1, y1, r); };
  const joint = (x0, y0, x1, y1, r = 0.05, e = 0.013) => { for (const [c, col, k] of [[a, '#303030', 1.6], [n, '#fff', 1]]) { c.strokeStyle = col; c.lineWidth = e * k; rr(c, x0, y0, x1, y1, r); c.stroke(); } };
  const noir = (x0, y0, x1, y1, r = 0.012) => { plaque(n, '#fff', x0, y0, x1, y1, r); plaque(a, '#f0f0f0', x0, y0, x1, y1, r); };
  face(0, RF, w, (Y) => {
    creux(m + 0.10, Y(top - 0.25), w - 0.15, Y(bl + 0.05)); creux(0.30, Y(top - 0.25), m - 0.10, Y(bl + 0.05));
    creux(m + 0.10, Y(by), w - 0.15, Y(0.74)); creux(ax + 0.52, Y(by), m - 0.10, Y(0.74), 0.05);
    joint(m, Y(top - 0.16), w - 0.05, Y(0.60), 0.07); joint(0.155, Y(top - 0.13), 0.155, Y(z[2] - 0.2), 0);
    noir(0.34, Y(bl - 0.045), m - 0.02, Y(bl - 0.095), 0.02); plaque(a, '#202020', 0.36, Y(bl - 0.058), m - 0.05, Y(bl - 0.082), 0.01);
    joint(ax + 0.60, Y(1.02), ax + 0.79, Y(0.84), 0.03, 0.008);
    noir(w - 0.115, Y(1.13), w - 0.065, Y(0.95), 0.02);
  });
  face(RF, RL - RF, 2 * hw, (Y) => {
    for (const s of [-1, 1]) { const o = (f, x0, y0, x1, y1, ...k) => f(Math.min(hw + s * x0, hw + s * x1), y0, Math.max(hw + s * x0, hw + s * x1), y1, ...k);
      o(joint, 0.004, Y(top - 0.11), hw - 0.135, Y(0.575), 0.06, 0.012); o(creux, 0.085, Y(top - 0.22), hw - 0.22, Y(1.24)); o(creux, 0.085, Y(1.06), hw - 0.22, Y(0.80), 0.05); }
  });
  const pa = a.getImageData(0, 0, RL, RH).data, pn = n.getImageData(0, 0, RL, RH).data, N2 = RL * RH, H0 = new Float32Array(N2);
  for (let i = 0; i < N2; i++) H0[i] = pa[i * 4] / 255;
  const lim = (x) => (x < RF ? [0, RF - 1] : [RF, RL - 1]), clp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  const flou = (S, r) => { const D = new Float32Array(N2), E = new Float32Array(N2), q = 1 / (2 * r + 1);
    for (let y = 0; y < RH; y++) for (let x = 0; x < RL; x++) { const [lo, hi] = lim(x); let t = 0; for (let k = -r; k <= r; k++) t += S[y * RL + clp(x + k, lo, hi)]; D[y * RL + x] = t * q; }
    for (let y = 0; y < RH; y++) for (let x = 0; x < RL; x++) { let t = 0; for (let k = -r; k <= r; k++) t += D[clp(y + k, 0, RH - 1) * RL + x]; E[y * RL + x] = t * q; } return E; };
  const H = flou(flou(H0, 2), 1), V = flou(H, 8), o = new Uint8Array(N2 * 4), dep = 0.030, py = h / RH, b8 = (v) => clp(Math.round(v), 0, 255);
  for (let y = 0; y < RH; y++) for (let x = 0; x < RL; x++) { const i = y * RL + x, [lo, hi] = lim(x), px = x < RF ? w / RF : 2 * hw / (RL - RF);
    o[i * 4] = b8(128 + 127 * (H[y * RL + clp(x + 1, lo, hi)] - H[y * RL + clp(x - 1, lo, hi)]) * dep / (2 * px)); o[i * 4 + 1] = b8(128 - 127 * (H[clp(y + 1, 0, RH - 1) * RL + x] - H[clp(y - 1, 0, RH - 1) * RL + x]) * dep / (2 * py));
    o[i * 4 + 2] = pn[i * 4]; o[i * 4 + 3] = b8(255 * (1 - Math.max(0, V[i] - H[i]) * 0.9)); }
  const t = new T.DataTexture(o, RL, RH, T.RGBAFormat); t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.anisotropy = 4; t.needsUpdate = true; return t;
}

// ---------- atlas ----------
const N = 2048, RG = 292, IN = 2;
// cases en pixels : [flanc x, y, l, arrière x, y, l]
const CASES = LIVREES.map((_, i) => (i < 9 ? [(i % 2) * 1024, (i >> 1) * RG, 748, (i % 2) * 1024 + 748, (i >> 1) * RG, 276] : [0, (i - 4) * RG, 1772, 1772, (i - 4) * RG, 276]));
const DIM = (i) => (i < 9 ? [3.9, 1.98, 1.95] : [13.6, 2.8, 2.5]);   // largeur du flanc, hauteur, largeur arrière (m)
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
    tout(); this.pret = Promise.race([document.fonts.load('700 40px "Barlow Condensed"').then(tout, () => {}), new Promise((r) => setTimeout(r, 2500))]);
  }
  _joueur() { const c = this.jcv.getContext('2d'); dessiner(c, this.jIdx, 0, 0, 1500, 1500, 548, 768, this.jDim); this.joueur.needsUpdate = true; }
  // livrée du joueur : dessinée à part, trois fois plus fine
  pourJoueur(i, z) {
    if (!this.joueur) { this.jcv = toile(2048, 768); this.joueur = texture(this.T, this.jcv, 8); }
    const d = [z[1] - z[0], z[3] - z[2], z[4] * 2];   // proportions exactes du gabarit conduit
    if (i !== this.jIdx || d.join() !== this.jDim.join()) { this.jIdx = i; this.jDim = d; this._joueur(); }
    return { map: this.joueur, cote: [IN / 2048, IN / 768, (1500 - 2 * IN) / 2048, 1 - (2 * IN) / 768], ar: [(1500 + IN) / 2048, IN / 768, (548 - 2 * IN) / 2048, 1 - (2 * IN) / 768] };
  }

  relief(z) { if (!(z[0] in ESSIEU)) return null; this._r = this._r || new Map(); if (!this._r.has(z[0])) this._r.set(z[0], tolerie(this.T, z)); return this._r.get(z[0]); }

  // véhicule construit à l'unité (joueur, garage, scène d'accident) : peinture mise en cache par teinte ou livrée
  peinture(zone, liv, couleur) { const k = `${zone}:${liv}:${couleur}`; this._p = this._p || new Map(); if (liv >= 0) this.pourJoueur(liv, zone); if (!this._p.has(k)) this._p.set(k, this.materiau(zone, { joueur: liv, unique: true, couleur: liv >= 0 && LIV_VANS.includes(liv) ? 0xffffff : couleur })); return this._p.get(k); }

  // peinture qui reçoit une livrée ; zone = [x arrière, x cabine, y bas, y haut, demi-largeur] dans le repère du modèle.
  // Trafic : attributs par instance (numéro de case) ; joueur : uniformes.
  materiau(zone, { joueur = -1, couleur = 0xffffff, unique = false } = {}) {
    const T = this.T, inst = !unique;
    const m = new T.MeshPhysicalMaterial({ color: couleur, metalness: 0.05, roughness: 0.42, clearcoat: 0.7, clearcoatRoughness: 0.12, envMapIntensity: 1.0 });
    const J = inst ? null : joueur >= 0 ? this.pourJoueur(joueur, zone) : { map: this.atlas, cote: [0, 0, 0, 0], ar: [0, 0, 0, 0] }, cab = inst || joueur < 0 ? null : this.cab[joueur];
    const rel = this.relief(zone), [mw, mh] = unique && joueur >= 0 ? [zone[1] - zone[0], zone[3] - zone[2]] : DIM(0);
    m.onBeforeCompile = (sh) => {
      Object.assign(sh.uniforms, { uLiv: { value: inst ? this.atlas : J.map }, uLz: { value: new T.Vector4(...zone) }, uLw: { value: zone[4] }, uMk: { value: new T.Vector4(MX, MY, MT * 1.06 * mh / mw, MT * 1.06) }, uRel: { value: rel } });
      if (!inst) Object.assign(sh.uniforms, { uLc: { value: new T.Vector4(...J.cote) }, uLa: { value: new T.Vector4(...J.ar) }, uLb: { value: cab ? new T.Vector4(cab.r, cab.g, cab.b, 1) : new T.Vector4(0, 0, 0, 0) } });
      sh.vertexShader = (inst ? 'attribute vec4 aLc; attribute vec4 aLa; attribute vec4 aLb; varying vec4 vLc; varying vec4 vLa; varying vec4 vLb;\n' : '') + 'varying vec3 vLp; varying vec3 vLn; varying vec3 vTx; varying vec3 vTy; varying vec3 vTz;\n'
        + sh.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
          vLp = position; vLn = normal; mat3 lM = normalMatrix;
          #ifdef USE_INSTANCING
            lM = normalMatrix * mat3(instanceMatrix);
          #endif
          vTx = lM * vec3(1.0, 0.0, 0.0); vTy = lM * vec3(0.0, 1.0, 0.0); vTz = lM * vec3(0.0, 0.0, 1.0);` + (inst ? ' vLc = aLc; vLa = aLa; vLb = aLb;' : ''));
      const kf = (RF / RL).toFixed(4), kr = (1 - RF / RL).toFixed(4);
      let f = 'uniform sampler2D uLiv; uniform vec4 uLz; uniform float uLw; uniform vec4 uMk; varying vec3 vLp; varying vec3 vLn; varying vec3 vTx; varying vec3 vTy; varying vec3 vTz;\n' + (rel ? 'uniform sampler2D uRel; vec4 lRel = vec4(0.5, 0.5, 0.0, 1.0); vec3 lG = vec3(0.0);\n' : '') + (inst ? 'varying vec4 vLc; varying vec4 vLa; varying vec4 vLb;\n' : 'uniform vec4 uLc; uniform vec4 uLa; uniform vec4 uLb;\n#define vLc uLc\n#define vLa uLa\n#define vLb uLb\n')
        + sh.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
        vec3 ln = normalize(vLn); float ih = 1.0 / (uLz.w - uLz.z), lv = (uLz.w - vLp.y) * ih, il = 1.0 / (uLz.y - uLz.x), lu = (vLp.x - uLz.x) * il; vec3 dX = dFdx(vLp), dY = dFdy(vLp);
        bool lCab = vLp.x > uLz.y, lAr = !lCab && ln.x < -0.72, lToit = abs(ln.z) < 0.35 && ln.y > 0.5;
        if (vLc.z > 0.0) {
          if (lCab) {
            // cabine : prolonge la colonne de bord du flanc ; capot et toit prennent la teinte du haut ; petit emblème sur la porte
            if (vLb.a > 0.5) {
              float vv = clamp(ln.y > 0.5 ? 0.02 : lv, 0.004, 0.996); diffuseColor.rgb = textureLod(uLiv, vLc.xy + vec2(0.997, vv) * vLc.zw, 0.0).rgb;
              vec2 pq = vec2((vLp.x - uLz.y - 0.46) * (vLp.z >= 0.0 ? 1.0 : -1.0), 1.06 - vLp.y) / 0.30; vec2 pk = uMk.zw * vLc.zw / 0.30;
              if (abs(ln.z) > 0.6 && max(abs(pq.x), abs(pq.y)) < 0.5) diffuseColor.rgb = textureGrad(uLiv, vLc.xy + (uMk.xy + pq * uMk.zw) * vLc.zw, vec2(dX.x, -dX.y) * pk, vec2(dY.x, -dY.y) * pk).rgb;
            }
          } else if (lAr) {
            vec2 k = vec2(0.5 / uLw, -ih); vec2 q = clamp(vec2(0.5 + vLp.z * k.x, lv), 0.0, 1.0);
            diffuseColor.rgb = textureGrad(uLiv, vLa.xy + q * vLa.zw, dX.zy * k * vLa.zw, dY.zy * k * vLa.zw).rgb;
          } else {
            vec2 k = vec2(il, -ih); vec2 q = clamp(vec2(lu, lv), 0.0, 1.0);
            if (lToit) q.y = 0.003;   // le motif passe par-dessus le pavillon
            if (vLp.z < 0.0 && q.x > ${FEN[0].toFixed(3)} && q.x < ${FEN[1].toFixed(3)}) q.x = ${(FEN[0] + FEN[1]).toFixed(3)} - q.x;   // emblème et mentions à l'endroit des deux côtés
            diffuseColor.rgb = textureGrad(uLiv, vLc.xy + q * vLc.zw, dX.xy * k * vLc.zw, dY.xy * k * vLc.zw).rgb;
          }
        }${rel ? `
        if (!lCab) {
          if (lToit) { float rq = vLp.z / 0.21, rw = fwidth(rq), rf = fract(rq); lG.z = (smoothstep(0.10, 0.17, rf) - smoothstep(0.17, 0.24, rf) - smoothstep(0.50, 0.57, rf) + smoothstep(0.57, 0.64, rf)) * 0.45 * (1.0 - smoothstep(0.08, 0.30, rw)) * step(vLp.x, uLz.y - 0.35) * step(abs(vLp.z), uLw - 0.22); }
          else if (lAr) { vec2 q = clamp(vec2(0.5 + vLp.z * 0.5 / uLw, lv), 0.004, 0.996), k = vec2(0.5 / uLw * ${kr}, -ih); lRel = textureGrad(uRel, vec2(${kf} + q.x * ${kr}, q.y), dX.zy * k, dY.zy * k); lG = vec3(0.0, lRel.y * 2.0 - 1.004, lRel.x * 2.0 - 1.004); }
          else if (abs(ln.z) > 0.6) { vec2 q = clamp(vec2(lu, lv), 0.003, 0.997), k = vec2(il * ${kf}, -ih); lRel = textureGrad(uRel, vec2(q.x * ${kf}, q.y), dX.xy * k, dY.xy * k); lG = vec3(lRel.x * 2.0 - 1.004, lRel.y * 2.0 - 1.004, 0.0); }
          diffuseColor.rgb = mix(diffuseColor.rgb * lRel.a, vec3(0.018), lRel.b * 0.93);
        }` : ''}`);
      if (rel) f = f.replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = mix(roughnessFactor, 0.72, lRel.b);')
        .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nnormal = normalize(normal - (lG.x * vTx + lG.y * vTy + lG.z * vTz));')
        .replace('#include <clearcoat_normal_fragment_begin>', '#ifdef USE_CLEARCOAT\nvec3 clearcoatNormal = normal;\n#endif')
        .replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\n#ifdef USE_CLEARCOAT\nmaterial.clearcoat *= 1.0 - lRel.b;\n#endif');
      sh.fragmentShader = f;
    };
    m.customProgramCacheKey = () => (inst ? 'livI' : 'livJ') + (rel ? 'R' : '');
    return m;
  }
}

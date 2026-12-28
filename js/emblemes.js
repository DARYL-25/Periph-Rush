// ============================================================
// Périph' Rush — emblèmes régionaux des plaques françaises (v59)
// Vignette blanche contemporaine : contour réel de la région en deux tons,
// nom en dessous. Dessin propre au jeu (l'Île-de-France garde son étoile).
// ============================================================
import { REGIONS_TRACES } from './regions-data.js';

// [ton principal, second ton, nom, angle du partage]
const R = {
  ara: ['#0a5fb4', '#35a8e0', 'AUVERGNE-RHÔNE-ALPES', -0.5], bfc: ['#f0a400', '#d8472b', 'BOURGOGNE-FR.-COMTÉ', 0.6], bre: ['#17191d', '#5b636e', 'BRETAGNE', -0.35], cvl: ['#0b6e8f', '#7cc6b8', 'CENTRE-VAL DE LOIRE', 0.35],
  cor: ['#1f8a8a', '#0d4f63', 'CORSE', -0.4], ge: ['#e5352b', '#a01f45', 'GRAND EST', 0.5], hdf: ['#2f9e44', '#a3cf3e', 'HAUTS-DE-FRANCE', -0.45], nor: ['#c8202f', '#f2a93b', 'NORMANDIE', 0.3], na: ['#d9343f', '#8c1d3f', 'NOUVELLE-AQUITAINE', -0.6],
  occ: ['#c4122f', '#f6b51e', 'OCCITANIE', -0.3], pdl: ['#1d3f8f', '#39b0d8', 'PAYS DE LA LOIRE', 0.5], paca: ['#f39200', '#1a6fb8', 'PROVENCE-ALPES-CÔTE D’AZUR', 0.55],
  971: ['#0f8f5b', '#f4c21c', 'GUADELOUPE', 0.6], 972: ['#1767b0', '#3cc0d6', 'MARTINIQUE', -0.6], 973: ['#138a4b', '#f2c21a', 'GUYANE', 0.8], 974: ['#e0432b', '#f7a823', 'LA RÉUNION', -0.5], 976: ['#6a3fa0', '#e85a8c', 'MAYOTTE', 0.5],
};
export const aEmbleme = (k) => k in R;
export function embleme(c, cx, cy, k) {
  const [a, b, nom, an] = R[k], p = new Path2D(REGIONS_TRACES[k]);
  c.save(); c.translate(cx, cy); c.fillStyle = '#ffffff'; c.beginPath(); c.roundRect(-18.5, -20.5, 37, 41, 3.2); c.fill();
  c.save(); c.translate(0, -3.6); c.fillStyle = a; c.fill(p); c.clip(p); c.rotate(an); c.fillStyle = b; c.fillRect(-40, 2.6, 80, 60); c.fillStyle = '#ffffff'; c.fillRect(-40, 1.5, 80, 1.1); c.restore();
  c.fillStyle = '#23272d'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.save(); c.translate(0, 15.4); c.scale(0.1, 0.1); c.font = '700 52px "Barlow Condensed", "Arial Narrow", Arial, sans-serif'; const w = c.measureText(nom).width / 10; if (w > 33) c.scale(33 / w, Math.max(0.8, 33 / w)); c.fillText(nom, 0, 0); c.restore();
  c.restore();
}

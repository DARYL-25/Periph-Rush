// ============================================================
// Périph' Rush — catalogue & fabrique de véhicules procéduraux
// Carrosseries construites par LOFT de sections transversales :
// galbe en plan (nez/poupe rétrécis), ligne d'épaule, passages de
// roue avec élargisseurs, pavillon peint + bandeau vitré, jantes à
// bâtons, peinture vernie, optiques émissives. Aucun logo.
// Groupes de matériaux : 0=peinture (clearcoat), 1=vitrage,
// 2=détails mats (vertex colors), 3=métal brillant (jantes, chromes),
// 4=optiques avant, 5=optiques arrière (émissives la nuit).
// ============================================================

import { lisible } from './lisible.js';
import { mergeGeoms, colorize, xform, clamp, lerp } from './utils.js';
import { Matieres } from './matieres.js';

// ---------- palettes réalistes -------------------------------------
const P = {
  gris: 0x9aa0a6, grisF: 0x5c6166, noir: 0x1e2126, blanc: 0xe8eaed,
  argent: 0xc3c7cc, bleuF: 0x25344d, bleu: 0x3466a8, rouge: 0xa3282e,
  rougeVif: 0xc23531, bordeaux: 0x5e2430, vertF: 0x2e4638, beige: 0xcfc5ae,
  marron: 0x594636, orange: 0xc96a2e, jaune: 0xd9b430, blancVan: 0xdde0e2, bleuSemi: 0x1d3f9a,
  bleuNuit: 0x1d2738, grisBleu: 0x6e7b8c, kaki: 0x6a6a52, taxiG: 0x8f969e,
  vertParis: 0x3d5f43, rougeSport: 0xb01e28, bleuSport: 0x2c4f8f,
  grisNardo: 0x84888b, vertMamba: 0x5fae3d, blancNacre: 0xe6e4dd,
};
const commonCols = [P.gris, P.grisF, P.blanc, P.noir, P.argent, P.bleuF, P.bleu, P.rouge];

// ---------- catalogue ------------------------------------------------
// dims: [longueur, largeur, hauteur] m · wb: empattement · wr: rayon roue
// prof: silhouette {nose, hood, hoodX, roofX, roofH, roofEndX, tailH, mono?}
//   (fractions de longueur/hauteur) · glass: {belt, endX, panel?}
// perf (voitures jouables): vmax km/h, acc 0-1, man(iabilité) 0-1, frein 0-1
// w: poids d'apparition dans le trafic (0 = jamais)
export const CATALOG = {
  // citadine 5 portes au design original du jeu (modèle Blender : tools/blender/lutece_build.py)
  lutece: { name: 'Lutèce', kind: 'hatch', dims: [4.04, 1.78, 1.45], wb: 2.56, wr: 0.318, plateR: 0.7, plateF: 0.44, plateXF: 2.014, plateXR: 1.971, brakeY: 0.87,
    prof: { nose: 0.33, hood: 0.47, hoodX: 0.27, roofX: 0.45, roofH: 0.98, roofEndX: 0.76, tailH: 0.64 },
    glass: { belt: 0.55, endX: 0.94 }, lights: 'oval', cols: [P.rougeVif, P.argent, ...commonCols, P.grisBleu], w: 0,
    perf: { vmax: 165, acc: 0.47, man: 0.68, frein: 0.57 }, unlock: { start: true } },
  // ——— flotte au design ORIGINAL modélisée dans Blender (tools/blender/fleet_build.py, assets/fleet/) ———
  lutece_t: { name: 'Lutèce', kind: 'hatch', dims: [4.04, 1.78, 1.45], wb: 2.56, wr: 0.318, plateR: 0.7, plateF: 0.44, plateXF: 2.014, plateXR: 1.971, brakeY: 0.87,
    cols: [P.rougeVif, P.argent, ...commonCols, P.grisBleu], w: 8 },
  mistral: { name: 'Mistral', kind: 'hatch', dims: [3.75, 1.74, 1.52], wb: 2.5, wr: 0.312, plateR: 0.7, plateF: 0.46, plateXF: 1.87, plateXR: 1.829, brakeY: 0.89,
    cols: [P.jaune, P.beige, P.vertF, ...commonCols, P.rougeVif], w: 7 },
  aurore: { name: 'Aurore', kind: 'hatch', dims: [4.34, 1.82, 1.44], wb: 2.67, wr: 0.326, plateR: 0.71, plateF: 0.44, plateXF: 2.164, plateXR: 2.121, brakeY: 0.87,
    cols: [P.bleuNuit, ...commonCols, P.grisBleu, P.rougeVif], w: 8 },
  concorde: { name: 'Concorde', kind: 'sedan', dims: [4.68, 1.85, 1.44], wb: 2.8, wr: 0.332, plateR: 0.7, plateF: 0.44, plateXF: 2.334, plateXR: 2.31, brakeY: 0.85,
    cols: [P.noir, P.grisF, P.bleuNuit, ...commonCols], w: 6 },
  riviera: { name: 'Riviera', kind: 'wagon', dims: [4.62, 1.83, 1.47], wb: 2.73, wr: 0.328, plateR: 0.71, plateF: 0.44, plateXF: 2.304, plateXR: 2.261, brakeY: 0.85,
    cols: [P.argent, P.grisBleu, P.bordeaux, ...commonCols], w: 5 },
  atlas: { name: 'Atlas', kind: 'suv', dims: [4.45, 1.86, 1.65], wb: 2.68, wr: 0.355, plateR: 0.8, plateF: 0.54, plateXF: 2.224, plateXR: 2.178, brakeY: 0.955,
    cols: [P.kaki, P.blancVan, P.noir, ...commonCols], w: 6 },
  odyssee: { name: 'Odyssée', kind: 'mono', dims: [4.55, 1.86, 1.66], wb: 2.8, wr: 0.334, plateR: 0.74, plateF: 0.45, plateXF: 2.268, plateXR: 2.227, brakeY: 0.91,
    cols: [P.argent, P.bleuNuit, P.beige, ...commonCols], w: 4 },
  // ——— v91 : utilitaires d'après photos (tools/cars/fourgons.py → assets/cars91). Habillage découpé dans la tôle (couleurs de sommets) : `deco` = pastille du garage ; sans habillage, la même caisse unie ———
  coursier: { name: 'Fourgon colis rouge', kind: 'van', dims: [5.91, 1.99, 2.56], wb: 3.665, wr: 0.345, plateR: 0.8, plateF: 0.52, plateXF: 2.971, plateXR: 2.891, brakeY: 1.1, util: true, deco: ['#f4f5f6', '#c8141e'], livP: 0.65,
    cols: [P.blancVan, P.grisF, P.noir], colT: [P.blancVan], w: 2.4 },
  express: { name: 'Fourgon Quickpost', kind: 'van', dims: [5.99, 2.04, 2.59], wb: 3.64, wr: 0.345, plateR: 0.8, plateF: 0.52, plateXF: 3.011, plateXR: 2.932, brakeY: 1.1, util: true, deco: ['#f4f5f6', '#1f78c2'], livP: 0.65,
    cols: [P.blancVan, P.grisF, P.noir], colT: [P.blancVan], w: 2.4 },
  urbain: { name: 'Fourgon Quickpost électrique', kind: 'van', dims: [5.93, 2.02, 2.64], wb: 3.665, wr: 0.345, plateR: 0.8, plateF: 0.52, plateXF: 2.981, plateXR: 2.902, brakeY: 1.1, util: true, deco: ['#1f78c2', '#1f8f3f'], livP: 0.65,
    cols: [P.blancVan, P.grisF, P.noir], colT: [P.blancVan], w: 1.8 },
  citadin: { name: 'Compact Quickpost', kind: 'van', dims: [4.805, 1.895, 1.942], wb: 3.0, wr: 0.335, plateR: 0.74, plateF: 0.45, plateXF: 2.418, plateXR: 2.339, brakeY: 1.1, util: true, deco: ['#2b8fd8', '#f4f5f6'], livP: 0.65,
    cols: [P.blancVan, P.grisF, P.noir], colT: [P.blancVan], w: 2.2 },
  messager: { name: 'Camion brun', kind: 'van', dims: [6.62, 1.95, 2.98], wb: 3.95, wr: 0.345, plateR: 0.94, plateF: 0.52, plateXF: 3.326, plateXR: 3.27, brakeY: 1.1, util: true, gros: true, deco: ['#3a2922', '#c99a2e'], livP: 1,
    cols: [P.blancVan, P.grisF, P.noir], colT: [P.blancVan], w: 1.6 },
  bleuet: { name: 'Compact bleu ciel', kind: 'van', dims: [4.972, 1.986, 2.0], wb: 2.933, wr: 0.342, plateR: 0.74, plateF: 0.45, plateXF: 2.502, plateXR: 2.422, brakeY: 1.1, util: true, deco: ['#1a9ad8', '#f4f5f6'], livP: 0.65,
    cols: [P.blancVan, P.grisF, P.noir], colT: [P.blancVan], w: 1.6 },
  azur_h: { name: 'Fourgon bleu ciel', kind: 'van', dims: [5.413, 2.05, 2.522], wb: 3.45, wr: 0.345, plateR: 0.8, plateF: 0.52, plateXF: 2.722, plateXR: 2.643, brakeY: 1.1, util: true, deco: ['#1a9ad8', '#8fd0f0'], livP: 0.65,
    cols: [P.blancVan, P.grisF, P.noir], colT: [P.blancVan], w: 1.6 },
  longiligne: { name: 'Compact location violet', kind: 'van', dims: [5.399, 1.956, 1.967], wb: 3.498, wr: 0.335, plateR: 0.74, plateF: 0.45, plateXF: 2.715, plateXR: 2.636, brakeY: 1.1, util: true, deco: ['#f4f5f6', '#5a2ca0'], livP: 0.65,
    cols: [P.blancVan, P.grisF, P.noir], colT: [P.blancVan], w: 1.8 },
  navette_xl: { name: 'Grand fourgon location', kind: 'van', dims: [6.945, 1.993, 2.82], wb: 4.325, wr: 0.345, plateR: 0.8, plateF: 0.52, plateXF: 3.488, plateXR: 3.409, brakeY: 1.1, util: true, gros: true, deco: ['#1d3f9a', '#d01c2a'], livP: 0.65,
    cols: [P.blancVan, P.grisF, P.noir], colT: [P.blancVan], w: 1.2 },
  littoral: { name: 'Compact location à vague', kind: 'van', dims: [5.309, 1.92, 1.935], wb: 3.275, wr: 0.335, plateR: 0.74, plateF: 0.45, plateXF: 2.67, plateXR: 2.591, brakeY: 1.1, util: true, deco: ['#f4f5f6', '#2a8ac4'], livP: 0.65,
    cols: [P.blancVan, P.grisF, P.noir], colT: [P.blancVan], w: 2.0 },
  // v92 : camionnettes blanches récentes (tools/cars/recents.py), en plus des précédentes
  v6: { name: 'Fourgon 6 m³ récent', kind: 'van', dims: [5.08, 1.956, 1.97], wb: 3.098, wr: 0.345, plateR: 0.66, plateXR: 2.56, plateF: 0.62, brakeY: 1.10, livZone: [-2.54, 0.18, 0.56, 1.96, 0.95], livs: [0, 1, 2, 3, 4, 5, 6, 7, 8], livP: 0.25,
    cols: [P.blancVan, P.grisF, P.noir], colT: [P.blancVan, P.blancVan, P.blancVan, P.blancVan, P.grisF], w: 6 },
  v12: { name: 'Fourgon 12 m³ récent', kind: 'van', dims: [5.685, 2.08, 2.5], wb: 3.585, wr: 0.355, plateR: 0.66, plateXR: 2.863, plateF: 0.66, brakeY: 1.10, livZone: [-2.8425, 0.455, 0.58, 2.49, 1.0], livs: [0, 1, 2, 3, 4, 5, 6, 7, 8], livP: 0.25,
    cols: [P.blancVan, P.grisF, P.noir], colT: [P.blancVan, P.blancVan, P.blancVan, P.blancVan, P.grisF], w: 5 },
  tramontane: { name: 'Tramontane', kind: 'suv', dims: [4.19, 1.8, 1.55], wb: 2.62, wr: 0.338, plateR: 0.77, plateF: 0.5, plateXF: 2.092, plateXR: 2.046, brakeY: 0.93,
    cols: [P.orange, P.blancNacre, P.bleuNuit, ...commonCols, P.grisBleu], w: 7 },
  meridien: { name: 'Méridien', kind: 'suv', dims: [4.51, 1.87, 1.58], wb: 2.8, wr: 0.352, plateR: 0.77, plateF: 0.5, plateXF: 2.25, plateXR: 2.206, brakeY: 0.93,
    cols: [P.bleuNuit, P.blancNacre, P.grisNardo, ...commonCols, P.kaki], w: 4.5 },
  // ——— v54 : sept voitures jouables au dessin original, gabarits réels de leur catégorie (v55 : tools/cars/moderne.py) ———
  azur: { name: 'Azur', kind: 'hatch', dims: [4.05, 1.798, 1.44], wb: 2.583, wr: 0.318, plateR: 0.7, plateF: 0.4, plateXF: 2.016, plateXR: 1.976, brakeY: 0.83,
    cols: [P.bleu, P.orange, P.blancNacre, P.rougeVif, P.grisF, P.noir, P.argent, P.bleuNuit], w: 0 },
  garance: { name: 'Garance', kind: 'hatch', dims: [4.359, 1.814, 1.447], wb: 2.669, wr: 0.326, plateR: 0.71, plateF: 0.44, plateXF: 2.174, plateXR: 2.130, brakeY: 0.83,
    cols: [P.rouge, P.argent, P.bleuNuit, P.blancNacre, P.grisF, P.noir, P.grisBleu], w: 0 },
  onyx: { name: 'Onyx', kind: 'hatch', dims: [4.343, 1.816, 1.43], wb: 2.636, wr: 0.328, plateR: 0.71, plateF: 0.44, plateXF: 2.166, plateXR: 2.122, brakeY: 0.83,
    cols: [P.grisNardo, P.noir, P.bleuSport, P.blancNacre, P.rougeSport, P.argent, P.jaune], w: 0 },
  tornade: { name: 'Tornade', kind: 'hatch', dims: [4.319, 1.799, 1.434], wb: 2.67, wr: 0.328, plateR: 0.71, plateF: 0.5, plateXF: 2.165, plateXR: 2.110, brakeY: 0.82,
    cols: [P.rougeSport, P.bleuSport, P.blancNacre, P.noir, P.grisF, P.argent, P.orange], w: 0 },
  // <parc65>
  rivoli: { name: 'Rivoli', kind: 'hatch', dims: [4.05, 1.795, 1.44], wb: 2.585, wr: 0.324, plateR: 0.68, plateF: 0.385, plateXF: 2.02, plateXR: 1.982, brakeY: 0.86, mot: 'i3', hab: {"volant": [0.252, 0.7283, -0.355], "incl": 0.4, "oeil": [-0.3, 1.1103, -0.355], "combine": [0.478, 0.8663, -0.37, 0.3, 0.1125, 15.0, 0.0], "central": [0.46, 0.9003, 0.035, 0.36, 0.18, 13.0, 7.0], "retro": {"g": [-0.5315, -0.0821, -0.818], "d": [1.2415, -0.0821, -0.818], "c": [0.265, 0.1317, -0.6]}, "essuie": [-0.1003, -1.218]},
    cols: [0x9c4a1c, P.blancNacre, P.grisF, P.noir, P.argent, 0x2b4a73, 0x8c1f24], w: 9 },   // v65 parc : citadine polyvalente 5 portes, segment B (référence de marché : Renault Clio V)
  auteuil: { name: 'Auteuil', kind: 'hatch', dims: [4.06, 1.765, 1.43], wb: 2.54, wr: 0.326, plateR: 0.705, plateF: 0.36, plateXF: 2.024, plateXR: 1.986, brakeY: 0.85, mot: 'i3', hab: {"volant": [0.184, 0.7317, -0.355], "incl": 0.4, "oeil": [-0.38, 1.1137, -0.355], "combine": [0.41, 0.8837, -0.355, 0.3, 0.1125, 18.0, 0.0], "central": [0.395, 0.8717, 0.02, 0.28, 0.14, 20.0, 12.0], "retro": {"g": [-0.4984, -0.0816, -0.818], "d": [1.2084, -0.0816, -0.818], "c": [0.265, 0.1183, -0.6]}, "essuie": [-0.0987, -1.218]},
    cols: [0x2f6f8f, P.blancNacre, P.grisF, P.noir, P.argent, 0xb5392c, 0x4f5a52], w: 10 },   // v65 parc : citadine 5 portes nerveuse, segment B (référence de marché : Peugeot 208)
  republique: { name: 'République', kind: 'hatch', dims: [4.09, 1.84, 1.5], wb: 2.605, wr: 0.322, plateR: 0.71, plateF: 0.435, plateXF: 2.042, plateXR: 2.001, brakeY: 0.85, mot: 'i3', hab: {"volant": [0.252, 0.7785, -0.355], "incl": 0.4, "oeil": [-0.31, 1.1605, -0.355], "combine": [0.478, 0.9445, -0.355, 0.27, 0.1013, 12.0, 0.0], "central": [0.474, 0.9805, 0.035, 0.33, 0.165, 10.0, 4.0], "retro": {"g": [-0.5682, -0.0839, -0.818], "d": [1.2782, -0.0839, -0.818], "c": [0.265, 0.1415, -0.6]}, "essuie": [-0.1005, -1.218]},
    cols: [0x5d7a8c, P.blancNacre, P.grisF, P.noir, P.argent, 0x7a5a3a, 0x3d5a78], w: 9 },   // v65 parc : citadine économique spacieuse, dessin simple et solide (référence de marché : Dacia Sandero)
  madeleine: { name: 'Madeleine', kind: 'hatch', dims: [4.12, 1.8, 1.445], wb: 2.59, wr: 0.33, plateR: 0.69, plateF: 0.365, plateXF: 2.054, plateXR: 2.017, brakeY: 0.86, mot: 'i4', hab: {"volant": [0.242, 0.728, -0.355], "incl": 0.4, "oeil": [-0.31, 1.11, -0.355], "combine": [0.468, 0.866, -0.37, 0.3, 0.1125, 15.0, 0.0], "central": [0.45, 0.9, 0.035, 0.36, 0.18, 13.0, 7.0], "retro": {"g": [-0.5094, -0.0815, -0.818], "d": [1.2194, -0.0815, -0.818], "c": [0.265, 0.137, -0.6]}, "essuie": [-0.1, -1.218]},
    cols: [0x5f6f52, P.blancNacre, P.grisF, P.noir, P.argent, 0x7d1f2b, 0x24406b], w: 7 },   // v65 parc : citadine hybride nouvelle génération, allure de petit coupé (référence de marché : Renault Clio VI)
  trocadero: { name: 'Trocadéro', kind: 'suv', dims: [4.3, 1.8, 1.56], wb: 2.61, wr: 0.352, plateR: 0.6, plateF: 0.4, plateXF: 2.144, plateXR: 2.166, brakeY: 0.87, mot: 'i3', hab: {"volant": [0.244, 0.8332, -0.355], "incl": 0.4, "oeil": [-0.32, 1.2152, -0.355], "combine": [0.47, 0.9852, -0.355, 0.3, 0.1125, 18.0, 0.0], "central": [0.455, 0.9732, 0.02, 0.28, 0.14, 20.0, 12.0], "retro": {"g": [-0.5317, -0.0831, -0.818], "d": [1.2417, -0.0831, -0.818], "c": [0.265, 0.1469, -0.6]}, "essuie": [-0.0952, -1.218]},
    cols: [0x3f6a66, P.blancNacre, P.grisF, P.noir, P.argent, 0xa04a24, 0x2a3f5f], w: 8 },   // v65 parc : crossover urbain, segment B-SUV (référence de marché : Peugeot 2008)
  passy: { name: 'Passy', kind: 'hatch', dims: [4.02, 1.77, 1.57], wb: 2.545, wr: 0.334, plateR: 0.56, plateF: 0.5, plateXF: 2.009, plateXR: 2.026, brakeY: 0.88, mot: 'i3', hab: {"volant": [0.359, 0.83, -0.355], "incl": 0.4, "oeil": [-0.225, 1.212, -0.355], "combine": [0.585, 1.01, -0.355, 0.28, 0.105, 14.0, 0.0], "central": [0.585, 1.01, -0.025, 0.21, 0.105, 14.0, 0.0], "retro": {"g": [-0.5384, -0.0866, -0.818], "d": [1.2484, -0.0866, -0.818], "c": [0.265, 0.16, -0.6]}, "essuie": [-0.102, -1.218]},
    cols: [0x7f9a86, P.blancNacre, P.grisF, P.noir, P.argent, 0xb1583c, 0x3b5573], w: 7 },   // v65 parc : petite voiture haute et confortable (référence de marché : Citroën C3)
  magma: { name: 'Magma', kind: 'suv', dims: [5.0, 2.0, 1.68], wb: 3.0, wr: 0.402, plateR: 0.64, plateF: 0.42, plateXF: 2.494, plateXR: 2.516, brakeY: 0.98, v8: true, hab: {"volant": [0.464, 0.8726, -0.39], "incl": 0.4, "oeil": [-0.1, 1.2546, -0.39], "combine": [0.69, 1.0246, -0.39, 0.3, 0.1125, 18.0, 0.0], "central": [0.675, 1.0126, 0.02, 0.28, 0.14, 20.0, 12.0], "retro": {"g": [-0.5348, -0.0867, -0.818], "d": [1.3148, -0.0867, -0.818], "c": [0.3, 0.2274, -0.6]}, "essuie": [-0.0946, -1.218]},
    cols: [0x8c1a14, P.noir, P.grisNardo, P.blancNacre, 0x1c2c4a, 0x3a4636, 0xb8681e], w: 0.25 },   // v65 parc : SUV coupé sportif V8 (référence de marché : Audi RSQ8)
  ouragan: { name: 'Ouragan', kind: 'wagon', dims: [5.0, 1.955, 1.475], wb: 2.93, wr: 0.368, plateR: 0.69, plateF: 0.4, plateXF: 2.496, plateXR: 2.457, brakeY: 0.92, v8: true, hab: {"volant": [0.484, 0.7324, -0.385], "incl": 0.4, "oeil": [-0.08, 1.1144, -0.385], "combine": [0.71, 0.8844, -0.385, 0.3, 0.1125, 18.0, 0.0], "central": [0.695, 0.8724, 0.02, 0.28, 0.14, 20.0, 12.0], "retro": {"g": [-0.5084, -0.0873, -0.818], "d": [1.2784, -0.0873, -0.818], "c": [0.295, 0.1626, -0.6]}, "essuie": [-0.0994, -1.218]},
    cols: [P.grisNardo, P.noir, 0x7a1218, P.blancNacre, 0x18335c, 0x2f4a3a, 0x55585c], w: 0.3 },   // v65 parc : grand break sportif V8 (référence de marché : Audi RS6 Avant)
  etoile: { name: 'Étoile', kind: 'suv', dims: [4.54, 1.895, 1.64], wb: 2.74, wr: 0.366, plateR: 0.7998, plateF: 0.42500000000000004, plateXF: 2.264, plateXR: 2.227, brakeY: 0.95, mot: 'i3', hab: {"volant": [0.339, 0.8712, -0.3752], "incl": 0.4, "oeil": [-0.225, 1.2532, -0.3752], "combine": [0.565, 1.0232, -0.3752, 0.3, 0.1125, 18.0, 0.0], "central": [0.55, 1.0112, 0.02, 0.28, 0.14, 20.0, 12.0], "retro": {"g": [-0.5381, -0.0848, -0.818], "d": [1.2886, -0.0848, -0.818], "c": [0.2852, 0.1889, -0.6]}, "essuie": [-0.1012, -1.218]},
    cols: [0x2d5f7a, P.blancNacre, P.grisF, P.noir, P.argent, 0x6d2430, 0x4f5a4e], w: 7 },   // v65 parc : SUV compact à la chute de toit fuyante (référence de marché : Peugeot 3008)
  gambetta: { name: 'Gambetta', kind: 'suv', dims: [4.18, 1.765, 1.595], wb: 2.56, wr: 0.348, plateR: 0.7846124999999999, plateF: 0.42000000000000004, plateXF: 2.084, plateXR: 2.047, brakeY: 0.92, mot: 'i3', hab: {"volant": [0.262, 0.8504, -0.3495], "incl": 0.4, "oeil": [-0.3, 1.2324, -0.3495], "combine": [0.488, 1.0164, -0.3495, 0.27, 0.1013, 12.0, 0.0], "central": [0.484, 1.0524, 0.035, 0.33, 0.165, 10.0, 4.0], "retro": {"g": [-0.5206, -0.0831, -0.818], "d": [1.2195, -0.0831, -0.818], "c": [0.2595, 0.1647, -0.6]}, "essuie": [-0.1, -1.218]},
    cols: [0xa33f2e, P.blancNacre, P.grisF, P.noir, P.argent, 0x4b5d6b, 0x2b4a73], w: 6 },   // v65 parc : petit SUV hybride musclé (référence de marché : Toyota Yaris Cross)
  jasmin: { name: 'Jasmin', kind: 'hatch', dims: [3.94, 1.745, 1.5], wb: 2.56, wr: 0.318, plateR: 0.71265, plateF: 0.3975, plateXF: 1.966, plateXR: 1.926, brakeY: 0.86, mot: 'i3', hab: {"volant": [0.352, 0.7612, -0.3455], "incl": 0.4, "oeil": [-0.2, 1.1432, -0.3455], "combine": [0.578, 0.8992, -0.37, 0.3, 0.1125, 15.0, 0.0], "central": [0.56, 0.9332, 0.035, 0.36, 0.18, 13.0, 7.0], "retro": {"g": [-0.5101, -0.0853, -0.818], "d": [1.2011, -0.0853, -0.818], "c": [0.2555, 0.1588, -0.6]}, "essuie": [-0.104, -1.218]},
    cols: [0x5f8f8a, P.blancNacre, P.grisF, P.noir, P.argent, 0x8c1f24, 0x3f6ea5], w: 6 },   // v65 parc : petite citadine hybride ramassée (référence de marché : Toyota Yaris)
  nation: { name: 'Nation', kind: 'suv', dims: [4.47, 1.864, 1.575], wb: 2.785, wr: 0.366, plateR: 0.7703625, plateF: 0.41000000000000003, plateXF: 2.23, plateXR: 2.191, brakeY: 0.9, ev: true, hab: {"volant": [0.472, 0.8362, -0.3691], "incl": 0.4, "oeil": [-0.08, 1.2182, -0.3691], "combine": [0.698, 0.9742, -0.37, 0.3, 0.1125, 15.0, 0.0], "central": [0.68, 1.0082, 0.035, 0.36, 0.18, 13.0, 7.0], "retro": {"g": [-0.5373, -0.0873, -0.818], "d": [1.2754, -0.0873, -0.818], "c": [0.2791, 0.1588, -0.6]}, "essuie": [-0.1043, -1.218]},
    cols: [0x36566b, P.blancNacre, P.grisF, P.noir, P.argent, 0x4c5d4a, 0x7a2b2b], w: 4.5 },   // v65 parc : familiale électrique aux flancs tendus (référence de marché : Renault Scénic E-Tech)
  vincennes: { name: 'Vincennes', kind: 'suv', dims: [4.34, 1.813, 1.66], wb: 2.657, wr: 0.362, plateR: 0.80655, plateF: 0.435, plateXF: 2.164, plateXR: 2.127, brakeY: 0.97, mot: 'i3', hab: {"volant": [0.332, 0.8796, -0.359], "incl": 0.4, "oeil": [-0.23, 1.2616, -0.359], "combine": [0.558, 1.0456, -0.359, 0.27, 0.1013, 12.0, 0.0], "central": [0.554, 1.0816, 0.035, 0.33, 0.165, 10.0, 4.0], "retro": {"g": [-0.5414, -0.0847, -0.818], "d": [1.2594, -0.0847, -0.818], "c": [0.269, 0.2004, -0.6]}, "essuie": [-0.1009, -1.218]},
    cols: [0x6b7355, P.blancNacre, P.grisF, P.noir, P.argent, 0xa9774a, 0x3f5870], w: 6 },   // v65 parc : SUV simple et baroudeur (référence de marché : Dacia Duster)
  odeon: { name: 'Odéon', kind: 'suv', dims: [4.24, 1.797, 1.576], wb: 2.639, wr: 0.352, plateR: 0.7782, plateF: 0.42000000000000004, plateXF: 2.114, plateXR: 2.076, brakeY: 0.9, mot: 'i3', hab: {"volant": [0.364, 0.8439, -0.3558], "incl": 0.4, "oeil": [-0.22, 1.2259, -0.3558], "combine": [0.59, 1.0239, -0.3558, 0.28, 0.105, 14.0, 0.0], "central": [0.59, 1.0239, -0.025, 0.21, 0.105, 14.0, 0.0], "retro": {"g": [-0.5309, -0.0849, -0.818], "d": [1.2425, -0.0849, -0.818], "c": [0.2658, 0.1521, -0.6]}, "essuie": [-0.1018, -1.218]},
    cols: [0xb0643a, P.blancNacre, P.grisF, P.noir, P.argent, 0x2b4a73, 0x5f6f52], w: 6 },   // v65 parc : petit SUV urbain aux formes rondes (référence de marché : Renault Captur)
  voltaire: { name: 'Voltaire', kind: 'hatch', dims: [4.367, 1.852, 1.441], wb: 2.675, wr: 0.34, plateR: 0.69069, plateF: 0.395, plateXF: 2.179, plateXR: 2.14, brakeY: 0.85, mot: 'i4', hab: {"volant": [0.2675, 0.7315, -0.3667], "incl": 0.4, "oeil": [-0.2965, 1.1135, -0.3667], "combine": [0.4935, 0.8835, -0.3667, 0.3, 0.1125, 18.0, 0.0], "central": [0.4785, 0.8715, 0.02, 0.28, 0.14, 20.0, 12.0], "retro": {"g": [-0.5267, -0.0832, -0.818], "d": [1.2601, -0.0832, -0.818], "c": [0.2767, 0.1296, -0.6]}, "essuie": [-0.1026, -1.218]},
    cols: [0x4c5d4a, P.blancNacre, P.grisF, P.noir, P.argent, 0x24406b, 0x7d1f2b], w: 6 },   // v65 parc : compacte 5 portes au long capot (référence de marché : Peugeot 308)
  opera: { name: 'Opéra', kind: 'suv', dims: [4.413, 1.797, 1.575], wb: 2.638, wr: 0.352, plateR: 0.7778625, plateF: 0.41250000000000003, plateXF: 2.201, plateXR: 2.163, brakeY: 0.9, mot: 'i4', hab: {"volant": [0.3385, 0.8436, -0.3558], "incl": 0.4, "oeil": [-0.2135, 1.2256, -0.3558], "combine": [0.5645, 0.9816, -0.37, 0.3, 0.1125, 15.0, 0.0], "central": [0.5465, 1.0156, 0.035, 0.36, 0.18, 13.0, 7.0], "retro": {"g": [-0.5296, -0.085, -0.818], "d": [1.2412, -0.085, -0.818], "c": [0.2658, 0.1514, -0.6]}, "essuie": [-0.102, -1.218]},
    cols: [0x7c2f3c, P.blancNacre, P.grisF, P.noir, P.argent, 0x33505a, 0x8a7f72], w: 4 },   // v65 parc : SUV familial hybride posé (référence de marché : Renault Symbioz)
  daumesnil: { name: 'Daumesnil', kind: 'suv', dims: [4.395, 1.795, 1.66], wb: 2.67, wr: 0.35, plateR: 0.80655, plateF: 0.42500000000000004, plateXF: 2.192, plateXR: 2.154, brakeY: 0.97, mot: 'i3', hab: {"volant": [0.4465, 0.8812, -0.3554], "incl": 0.4, "oeil": [-0.1375, 1.2632, -0.3554], "combine": [0.6725, 1.0612, -0.3554, 0.28, 0.105, 14.0, 0.0], "central": [0.6725, 1.0612, -0.025, 0.21, 0.105, 14.0, 0.0], "retro": {"g": [-0.5458, -0.0864, -0.818], "d": [1.2566, -0.0864, -0.818], "c": [0.2654, 0.1988, -0.6]}, "essuie": [-0.1025, -1.218]},
    cols: [0xc2b8a3, P.blancNacre, P.grisF, P.noir, P.argent, 0x4f6b62, 0x93452f], w: 4 },   // v65 parc : SUV familial haut et simple (référence de marché : Citroën C3 Aircross)
  invalides: { name: 'Invalides', kind: 'suv', dims: [4.652, 1.902, 1.69], wb: 2.784, wr: 0.372, plateR: 0.816675, plateF: 0.42500000000000004, plateXF: 2.32, plateXR: 2.283, brakeY: 0.98, mot: 'i4', hab: {"volant": [0.415, 0.8935, -0.3766], "incl": 0.4, "oeil": [-0.169, 1.2755, -0.3766], "combine": [0.641, 1.0735, -0.3766, 0.28, 0.105, 14.0, 0.0], "central": [0.641, 1.0735, -0.025, 0.21, 0.105, 14.0, 0.0], "retro": {"g": [-0.5688, -0.0859, -0.818], "d": [1.322, -0.0859, -0.818], "c": [0.2866, 0.2165, -0.6]}, "essuie": [-0.1017, -1.218]},
    cols: [0x54616c, P.blancNacre, P.grisF, P.noir, P.argent, 0x3a4a3c, 0x6b4a34], w: 4 },   // v65 parc : grand SUV familial confortable (référence de marché : Citroën C5 Aircross)
  alesia: { name: 'Alésia', kind: 'hatch', dims: [4.074, 1.751, 1.451], wb: 2.564, wr: 0.324, plateR: 0.69759, plateF: 0.3975, plateXF: 2.033, plateXR: 1.993, brakeY: 0.85, mot: 'i3', hab: {"volant": [0.269, 0.7405, -0.3467], "incl": 0.4, "oeil": [-0.283, 1.1225, -0.3467], "combine": [0.495, 0.8785, -0.37, 0.3, 0.1125, 15.0, 0.0], "central": [0.477, 0.9125, 0.035, 0.36, 0.18, 13.0, 7.0], "retro": {"g": [-0.5136, -0.0835, -0.818], "d": [1.207, -0.0835, -0.818], "c": [0.2567, 0.1305, -0.6]}, "essuie": [-0.1027, -1.218]},
    cols: [0x3f6ea5, P.blancNacre, P.grisF, P.noir, P.argent, 0x9a2a2a, 0x55606a], w: 5 },   // v65 parc : citadine sage et précise (référence de marché : Volkswagen Polo)
  // </parc65>
  // <gamme65>
  pigalle: { name: 'Pigalle', kind: 'hatch', dims: [3.75, 1.72, 1.535], wb: 2.5, wr: 0.322, plateR: 0.575, plateF: 0.455, plateXF: 1.873, plateXR: 1.889, brakeY: 0.8, ev: true, hab: {"volant": [0.599, 0.7468, -0.335], "incl": 0.4, "oeil": [0.015, 1.1288, -0.335], "combine": [0.825, 0.9268, -0.335, 0.28, 0.105, 14.0, 0.0], "central": [0.825, 0.9268, -0.025, 0.21, 0.105, 14.0, 0.0], "retro": {"g": [-0.5272, -0.0883, -0.818], "d": [1.1972, -0.0883, -0.818], "c": [0.245, 0.2082, -0.6]}, "essuie": [-0.1138, -1.218], "km": 265},
    cols: [0xd98c86, 0xf0ece2, 0x7fb3a6, 0x2f3b52, P.argent, P.noir, 0xc9563c], w: 4 },   // v65 : mini-citadine électrique, dessin propre au jeu
  lumiere: { name: 'Lumière', kind: 'sedan', dims: [4.75, 1.86, 1.425], wb: 2.9, wr: 0.345, plateR: 0.64, plateF: 0.425, plateXF: 2.374, plateXR: 2.364, brakeY: 0.8, ev: true, hab: {"volant": [0.632, 0.6996, -0.365], "incl": 0.4, "oeil": [0.08, 1.0816, -0.365], "combine": [0.858, 0.8376, -0.37, 0.3, 0.1125, 15.0, 0.0], "central": [0.84, 0.8716, 0.035, 0.36, 0.18, 13.0, 7.0], "retro": {"g": [-0.5154, -0.0894, -0.818], "d": [1.2454, -0.0894, -0.818], "c": [0.275, 0.1454, -0.6]}, "essuie": [-0.1066, -1.218], "km": 545},
    cols: [0xb9bcbf, 0x1c2f4a, P.blancNacre, P.noir, 0x6d2430, 0x55605a, 0x8a7a68], w: 0 },   // v65 : berline électrique, dessin propre au jeu
  vauban: { name: 'Vauban', kind: 'suv', dims: [4.55, 1.9, 1.715], wb: 2.72, wr: 0.378, plateR: 0.56, plateF: 0.53, plateXF: 2.276, plateXR: 2.293, brakeY: 0.8, hab: {"volant": [0.477, 0.9111, -0.375], "incl": 0.4, "oeil": [-0.085, 1.2931, -0.375], "combine": [0.703, 1.0771, -0.375, 0.27, 0.1013, 12.0, 0.0], "central": [0.699, 1.1131, 0.035, 0.33, 0.165, 10.0, 4.0], "retro": {"g": [-0.5803, -0.0877, -0.818], "d": [1.3303, -0.0877, -0.818], "c": [0.285, 0.224, -0.6]}, "essuie": [-0.1031, -1.218]},
    cols: [0x5b6650, 0xb9ad93, P.noir, P.blancNacre, 0x7d8790, 0x8c4a2f, 0x27394a], w: 0 },   // v65 : SUV hybride carré, dessin propre au jeu
  eclipse: { name: 'Éclipse', kind: 'sedan', dims: [4.98, 1.97, 1.395], wb: 2.93, wr: 0.362, plateR: 0.56, plateF: 0.39, plateXF: 2.488, plateXR: 2.481, brakeY: 0.83, ev: true, hab: {"volant": [0.464, 0.6623, -0.385], "incl": 0.4, "oeil": [-0.1, 1.0443, -0.385], "combine": [0.69, 0.8143, -0.385, 0.3, 0.1125, 18.0, 0.0], "central": [0.675, 0.8023, 0.02, 0.28, 0.14, 20.0, 12.0], "retro": {"g": [-0.5084, -0.0869, -0.818], "d": [1.2784, -0.0869, -0.818], "c": [0.295, 0.1527, -0.6]}, "essuie": [-0.1043, -1.218], "km": 510},
    cols: [0x3a2f4f, P.noir, 0x9c1f2a, P.blancNacre, 0x1f6b6d, 0x6b6f73, 0xc7a76a], w: 0 },   // v65 : grande berline sportive électrique, dessin propre au jeu
  kyoto: { name: 'Kyoto', kind: 'suv', dims: [4.6, 1.88, 1.675], wb: 2.695, wr: 0.37, plateR: 0.61, plateF: 0.415, plateXF: 2.293, plateXR: 2.317, brakeY: 0.88, hab: {"volant": [0.397, 0.8814, -0.37], "incl": 0.4, "oeil": [-0.165, 1.2634, -0.37], "combine": [0.623, 1.0474, -0.37, 0.27, 0.1013, 12.0, 0.0], "central": [0.619, 1.0834, 0.035, 0.33, 0.165, 10.0, 4.0], "retro": {"g": [-0.5367, -0.0854, -0.818], "d": [1.2767, -0.0854, -0.818], "c": [0.28, 0.2137, -0.6]}, "essuie": [-0.0934, -1.218]},
    cols: [0xa33a2c, P.blancNacre, 0x5d6b73, 0x23413a, P.noir, P.argent, 0x2c4f8f], w: 0 },   // v65 : SUV hybride, dessin propre au jeu
  montana: { name: 'Montana', kind: 'suv', dims: [5.85, 2.03, 1.94], wb: 3.66, wr: 0.415, plateR: 0.62, plateF: 0.44, plateXF: 2.944, plateXR: 2.944, brakeY: 0.8, v8: true, hab: {"volant": [0.872, 1.0472, -0.43], "incl": 0.4, "oeil": [0.31, 1.4292, -0.43], "combine": [1.098, 1.2132, -0.43, 0.27, 0.1013, 12.0, 0.0], "central": [1.094, 1.2492, 0.035, 0.33, 0.165, 10.0, 4.0], "retro": {"g": [-0.5767, -0.0891, -0.818], "d": [1.4367, -0.0891, -0.818], "c": [0.34, 0.235, -0.6]}, "essuie": [-0.1092, -1.218]},
    cols: [0x27425c, 0x8a2420, P.blancNacre, P.noir, 0x9aa0a6, 0x5a4a3a, 0x4a5a48], w: 0 },   // v65 : pick-up double cabine, dessin propre au jeu
  mirage: { name: 'Mirage', kind: 'fastback', dims: [4.45, 1.86, 1.315], wb: 2.61, wr: 0.345, plateR: 0.56, plateF: 0.395, plateXF: 2.225, plateXR: 2.214, brakeY: 0.79, hab: {"volant": [0.019, 0.6523, -0.36], "incl": 0.4, "oeil": [-0.545, 1.0343, -0.36], "combine": [0.245, 0.8043, -0.36, 0.3, 0.1125, 18.0, 0.0], "central": [0.23, 0.7923, 0.02, 0.28, 0.14, 20.0, 12.0], "retro": {"g": [-0.4734, -0.0769, -0.818], "d": [1.1934, -0.0769, -0.818], "c": [0.27, 0.0827, -0.6]}, "essuie": [-0.0943, -1.218]},
    cols: [0xc8481e, 0xf0ece2, 0x24508f, P.noir, 0x5e676d, 0x20513c, 0xa31f2c], w: 0 },   // v65 : coupé 2+2, dessin propre au jeu
  // </gamme65>
  belleville: { name: 'Belleville', kind: 'hatch', dims: [3.95, 1.78, 1.51], wb: 2.605, wr: 0.342, plateR: 0.64, plateF: 0.47, plateXF: 1.979, plateXR: 1.976, brakeY: 0.865, ev: true,
    hab: { km: 318, volant: [0.370, 0.812, -0.35], incl: 0.40, oeil: [-0.20, 1.170, -0.35], combine: [0.595, 0.9701, -0.35, 0.28, 0.105, 14, 0], central: [0.595, 0.9701, -0.025, 0.21, 0.105, 14, 0], retro: { g: [-0.512, -0.076, -0.772], d: [1.212, -0.076, -0.772], c: [0.25, 0.155, -0.60] }, essuie: [-0.112, -1.20] },
    cols: [0x86a9b3, 0xb8432f, P.blancNacre, 0x3d5a4a, P.grisNardo, P.noir, 0xd9a441], w: 5 },   // v65 : citadine électrique, dessin propre au jeu
  bastille: { name: 'Bastille', kind: 'suv', dims: [4.75, 1.9, 1.65], wb: 2.89, wr: 0.372, plateR: 0.735, plateF: 0.485, plateXF: 2.372, plateXR: 2.362, brakeY: 0.835, ev: true,
    hab: { volant: [0.515, 0.858, -0.37], incl: 0.40, oeil: [-0.05, 1.245, -0.37], combine: [0.743, 0.9954, -0.37, 0.3, 0.1125, 15, 0], central: [0.725, 1.0295, 0.035, 0.36, 0.18, 13, 7], retro: { g: [-0.530, -0.095, -0.826], d: [1.270, -0.095, -0.826] }, essuie: [-0.122, -1.235] },
    cols: [0x2e4a52, P.blancNacre, 0x4b5057, P.noir, 0x7a2f2a, 0x9fa9ad, 0x1f3357], w: 5 },   // v64 : SUV familial électrique, dessin propre au jeu
  basalte: { name: 'Basalte', kind: 'suv', dims: [5.06, 1.992, 1.645], wb: 3.0, wr: 0.4, plateR: 0.805, plateF: 0.52, plateXF: 2.532, plateXR: 2.512, brakeY: 0.93, v8: true,
    cols: [0x4b5057, 0x1550b4, P.noir, P.blancNacre, P.vertF, P.rougeSport, P.grisNardo], w: 0 },   // v63 : SUV coupé V8, dessin propre au jeu
  foudre: { name: 'Foudre', kind: 'sedan', dims: [4.756, 1.839, 1.426], wb: 2.84, wr: 0.336, plateR: 0.7, plateF: 0.45, plateXF: 2.374, plateXR: 2.348, brakeY: 0.82, v8: true,
    cols: [P.grisF, P.noir, P.blancNacre, P.argent, P.bleuNuit, P.rougeSport, P.grisNardo], w: 0 },
  zephyr: { name: 'Zéphyr', kind: 'hatch', dims: [4.284, 1.789, 1.456], wb: 2.619, wr: 0.324, plateR: 0.71, plateF: 0.44, plateXF: 2.136, plateXR: 2.093, brakeY: 0.81,
    cols: [P.blancNacre, P.grisF, P.bleu, P.rougeVif, P.noir, P.argent, P.jaune, P.vertF], w: 0 },
  alize: { name: 'Alizé', kind: 'hatch', dims: [4.37, 1.79, 1.435], wb: 2.64, wr: 0.322, plateR: 0.7, plateF: 0.44, plateXF: 2.179, plateXR: 2.136, brakeY: 0.84,
    cols: [P.bordeaux, P.blancNacre, P.bleuNuit, P.argent, P.grisF, P.noir, P.rougeVif], w: 0 },
  furia: { name: 'Furia', kind: 'fastback', dims: [4.74, 1.9, 1.37], wb: 2.88, wr: 0.345, plateR: 0.7, plateF: 0.4, plateXF: 2.363, plateXR: 2.338, brakeY: 0.81, sport: 1,
    cols: [P.noir, P.argent, P.rougeVif, P.bleuNuit], w: 0.45 },
  gs: { glbId: 'm_trail', name: 'Grande routière', kind: 'moto', dims: [2.24, 1.0, 1.5], wb: 1.53, wr: 0.33, plateR: 0.64, plateX: -1.085, moto: 'adv',
    cols: [P.blanc, P.noir, P.bleuSport, P.rouge, P.kaki], w: 2,
    perf: { vmax: 210, acc: 0.85, man: 0.9, frein: 0.7 }, unlock: { laps: 2, coins: 3000 } },
  // ——— deux-roues ———
  tmax530: { glbId: 'm_maxi', name: 'Maxi-scooter 530', kind: 'moto', dims: [2.18, 0.82, 1.45], wb: 1.52, wr: 0.285, plateR: 0.52, plateX: -1.005, moto: 'maxiscooter',
    cols: [P.noir, P.grisF, P.blanc, P.bleuNuit], w: 5,
    perf: { vmax: 175, acc: 0.75, man: 0.95, frein: 0.6 }, unlock: { coins: 1600 } },
  tmax560: { glbId: 'm_maxi', name: 'Maxi-scooter 560', kind: 'moto', dims: [2.18, 0.82, 1.45], wb: 1.52, wr: 0.285, plateR: 0.52, plateX: -1.005, moto: 'maxiscooter',
    cols: [P.noir, P.grisNardo, P.blancNacre, P.jaune], w: 3,
    perf: { vmax: 180, acc: 0.78, man: 0.95, frein: 0.62 }, unlock: { coins: 2000 } },
  xmax: { glbId: 'm_scoot', name: 'Scooter 300', kind: 'moto', dims: [1.98, 0.82, 1.45], wb: 1.368, wr: 0.245, plateR: 0.52, plateX: -0.908, moto: 'scooter',
    cols: [P.noir, P.grisF, P.bleu, P.blanc], w: 4.5,
    perf: { vmax: 160, acc: 0.65, man: 0.92, frein: 0.55 }, unlock: { coins: 1100 } },
  xadv: { glbId: 'm_maxi', name: 'Crossover 750', kind: 'moto', dims: [2.18, 0.82, 1.45], wb: 1.52, wr: 0.285, plateR: 0.52, plateX: -1.005, moto: 'adv',
    cols: [P.noir, P.rouge, P.grisF, P.kaki], w: 2,
    perf: { vmax: 185, acc: 0.8, man: 0.88, frein: 0.65 }, unlock: { coins: 2600 } },
  // ——— trafic générique (non jouable) ———
  berline_g: { name: 'Berline', kind: 'sedan', dims: [4.6, 1.82, 1.45], wb: 2.75, wr: 0.32,
    prof: { nose: 0.34, hood: 0.45, hoodX: 0.28, roofX: 0.46, roofH: 0.95, roofEndX: 0.72, tailH: 0.56 },
    glass: { belt: 0.58, endX: 0.86 }, lights: 'oval', cols: commonCols, w: 0 },
  citadine_g: { name: 'Citadine', kind: 'hatch', dims: [3.7, 1.66, 1.47], wb: 2.4, wr: 0.28,
    prof: { nose: 0.33, hood: 0.47, hoodX: 0.27, roofX: 0.44, roofH: 0.97, roofEndX: 0.78, tailH: 0.65 },
    glass: { belt: 0.55, endX: 0.94 }, lights: 'round', cols: commonCols, w: 0 },
  suv_g: { name: 'SUV', kind: 'suv', dims: [4.5, 1.85, 1.65], wb: 2.7, wr: 0.33,
    prof: { nose: 0.43, hood: 0.55, hoodX: 0.24, roofX: 0.42, roofH: 0.96, roofEndX: 0.79, tailH: 0.71 },
    glass: { belt: 0.60, endX: 0.93 }, lights: 'oval', cols: commonCols, w: 0, clearance: 0.35 },
  // v50 : taxis parisiens (berline et break noirs, lumineux « TAXI PARISIEN ») et VTC blanc à grand marquage de porte
  taxi: { name: 'Taxi parisien', kind: 'sedan', dims: [4.68, 1.85, 1.44], wb: 2.8, wr: 0.332, plateR: 0.7, plateF: 0.44, plateXF: 2.334, plateXR: 2.31, brakeY: 0.85,
    cols: [P.noir], w: 2.4, taxi: true, sign: [-0.02, 1.475] },
  taxi_b: { name: 'Taxi parisien (break)', kind: 'sedan', dims: [4.62, 1.83, 1.47], wb: 2.73, wr: 0.328, plateR: 0.71, plateF: 0.44, plateXF: 2.304, plateXR: 2.261, brakeY: 0.85,
    cols: [P.noir], w: 1.5, taxi: true, sign: [-0.05, 1.503] },
  vtc: { name: 'VTC', kind: 'sedan', dims: [4.62, 1.83, 1.47], wb: 2.73, wr: 0.328, plateR: 0.71, plateF: 0.44, plateXF: 2.304, plateXR: 2.261, brakeY: 0.85,
    cols: [0xeeefee], w: 2.4 },
  // v23 : bus urbain (livrée blanche à bandeau vert jade) et bus de nuit (bleu nuit, bandeau bleu ciel), girouette à LED
  bus: { name: 'Bus', kind: 'bus', dims: [12.0, 2.55, 3.12], wb: 5.9, wr: 0.48, plateR: 0.66, plateF: 0.47,
    cols: [0xe9ebea], w: 1.2, day: true, livery: 'jade' },
  bus_noct: { name: 'Bus de nuit', kind: 'bus', dims: [12.0, 2.55, 3.12], wb: 5.9, wr: 0.48, plateR: 0.66, plateF: 0.47,
    cols: [0x1f2c63], w: 0, night: true, livery: 'noct' },
  depanneuse: { name: 'Dépanneuse', kind: 'tow', dims: [7.0, 2.18, 2.6], wb: 4.29, wr: 0.355, plateR: 0.52, plateF: 0.7,
    cols: [P.jaune, P.blancVan, P.orange], w: 0.5, beacon: { x: 1.67, y: 2.50, z: 0.40 } },   // v26 : gyrophares orange (intervention)
  municipal: { name: 'Ville de Paris', kind: 'box', dims: [6.2, 2.18, 2.8], wb: 3.89, wr: 0.355, plateR: 0.52, plateF: 0.7, beacon: { x: 1.27, y: 2.37, z: 0.28 },
    cols: [P.vertParis], w: 1, municipal: true },
  // v27 : engins de nettoyage de nuit (laveuse à citerne, balayeuse) — gyrophares orange, warnings, jets d'eau
  laveuse: { name: 'Laveuse', kind: 'box', dims: [6.6, 2.42, 3.1], wb: 3.55, wr: 0.45, plateR: 0.6, plateF: 0.56, cols: [P.vertParis], w: 0, municipal: true, washer: true, tank: true,
    beacon: { x: 2.30, y: 3.05, z: 0.40 } },
  balayeuse: { name: 'Balayeuse', kind: 'box', dims: [4.8, 1.75, 2.55], wb: 2.6, wr: 0.34, cols: [P.vertParis], w: 0, municipal: true, sweeper: true,
    beacon: { x: 0.9, y: 2.55, z: 0.45 } },
  // v27 : convoi exceptionnel de nuit (porte-engins surbaissé + module hors gabarit) et voitures pilotes
  convoi: { name: 'Convoi exceptionnel', kind: 'semi', trailer: 'convoi', dims: [16.5, 4.3, 4.6], wb: 3.68, wr: 0.5, plateR: 0.72, plateF: 0.6, cols: [P.blanc, P.jaune], w: 0,
    beacon: { x: 7.0, y: 4.58, z: 0.45 } },
  pilote: { name: 'Voiture pilote', glbId: 'littoral', kind: 'van', dims: [5.309, 1.92, 1.935], wb: 3.275, wr: 0.335, plateR: 0.74, plateF: 0.45, plateXF: 2.67, plateXR: 2.591, cols: [0xf2f3f4], w: 0,
    beacon: { x: 0.2, y: 2.00, z: 0.45 } },
  // v16 : variété du trafic (designs génériques)
  roadster: { glbId: 'm_road', name: 'Roadster', kind: 'moto', dims: [2.08, 0.82, 1.45], wb: 1.45, wr: 0.312, plateR: 0.62, plateX: -0.965, moto: 'naked',
    cols: [P.rougeVif, P.noir, P.grisF, P.bleu], w: 3 },
  semi: { name: 'Poids lourd', glbId: 'semi_basse', kind: 'semi', dims: [16.5, 2.55, 4.0], wb: 3.68, wr: 0.5, plateR: 0.84, plateF: 0.6, plateXR: 8.278, plateXF: 8.27,
    deco: ['#12309a', '#2a8ac4'], livP: 1, cols: [0xffffff], w: 1.2 },   // v91
  // v22 : porte-voitures, citerne, frigorifique
  semi_pv: { name: 'Porte-voitures', kind: 'semi', trailer: 'carrier', dims: [16.5, 2.55, 4.1], wb: 3.68, wr: 0.5, plateR: 0.72, plateF: 0.6,
    cols: [P.blanc, P.rouge, P.bleuF], w: 0.4 },
  semi_cit: { name: 'Citerne', kind: 'semi', trailer: 'tanker', dims: [14.6, 2.55, 4.0], wb: 3.68, wr: 0.5, plateR: 0.72, plateF: 0.6,
    cols: [P.blanc, P.rouge, P.vertF], w: 0.3 },
  semi_frigo: { name: 'Frigorifique', kind: 'semi', trailer: 'frigo', dims: [16.5, 2.55, 4.0], wb: 3.68, wr: 0.5, plateR: 0.72, plateF: 0.6,
    livZone: [-8.23, 5.46, 1.18, 3.98, 1.275], livs: [10], livP: 1, cols: [P.blanc, P.bleuF, P.grisF], w: 0.5 },
  scooter_liv: { glbId: 'm_livreur', name: 'Scooter livraison', kind: 'moto', dims: [1.98, 0.82, 1.45], wb: 1.368, wr: 0.245, plateR: 0.52, plateX: -0.908, moto: 'scooter', topbox: true,
    cols: [P.noir, P.blanc, P.grisF, P.rouge], w: 2.6 },
  // v22 : Police nationale — SUV compact gris, livrée 2020 (flèches bleue / rouge, POLICE) — tools/blender/v22_build.py
  police: { name: 'Police nationale', kind: 'suv', glbId: 'police_pn', dims: [4.64, 1.86, 1.66], wb: 2.84, wr: 0.356, plateR: 0.8, plateF: 0.53, plateXF: 2.318, plateXR: 2.272, brakeY: 0.945,
    cols: [0x8a8d91], w: 0, emergency: 'police', beacon: { x: -0.05, y: 1.72, z: 0.38 } },
  // v21 : fourgon d'intervention / de balisage (livrée réglementaire, sans logo) — tools/blender/patrol_build.py
  patrouilleur: { name: 'Fourgon d\'intervention', kind: 'van', glbId: 'patrol_van', dims: [5.6, 2.01, 2.32], wb: 3.55, wr: 0.355, plateR: 0.55, plateF: 0.7, brakeY: 1.20,
    cols: [0xd5e81e], w: 0.5, beacon: { x: 0.62, y: 2.375, z: 0.45 } },   // v24 : aussi en patrouille dans le trafic (gyrophares orange)
  // v22 : motard de la Police nationale (grande routière carénée blanche) ; patrouille en binôme en interfile
  police_moto: { glbId: 'm_police', name: 'Motard de police', kind: 'moto', dims: [2.24, 1.0, 1.6], wb: 1.53, wr: 0.33, plateR: 0.64, plateX: -1.085, moto: 'adv',
    cols: [0xf2f3f5], w: 0.18, emergency: 'police', beacon: { x: 0.86, y: 0.98, z: 0.24 } },
  // v22 : CRS — fourgon tôlé à toit haut bleu nuit, grilles, pare-buffle
  crs: { name: 'CRS', kind: 'van', glbId: 'crs_van', dims: [5.6, 2.01, 2.32], wb: 3.55, wr: 0.355, plateR: 0.55, plateF: 0.7, brakeY: 1.20,
    cols: [0x2a3542], w: 0, emergency: 'police', beacon: { x: 0.55, y: 2.32, z: 0.62 } },
  // v22 : SAMU — ambulance (UMH) à toit haut et véhicule léger SMUR (livrée SMUR : jaune, damier jaune / vert)
  samu: { name: 'SAMU', kind: 'van', glbId: 'samu_umh', dims: [5.6, 2.01, 2.32], wb: 3.55, wr: 0.355, plateR: 0.55, plateF: 0.7, brakeY: 1.20,
    cols: [0xf0f1f2], w: 0, emergency: 'samu', beacon: { x: 0.62, y: 2.375, z: 0.45 } },
  smur: { name: 'SMUR', kind: 'suv', glbId: 'smur_vl', dims: [4.51, 1.87, 1.58], wb: 2.8, wr: 0.352, plateR: 0.77, plateF: 0.5, plateXF: 2.25, plateXR: 2.206, brakeY: 0.93,
    cols: [0xf0d21a], w: 0, emergency: 'samu', beacon: { x: -0.10, y: 1.645, z: 0.36 } },
  // v22 : livraison (fourgons rapides qui zigzaguent) et utilitaires de sociétés — sans nom ni logo de marque
  // v24 : grands fourgons blancs anonymes (les plus nombreux), livreurs sous-traitants en fourgon blanc,
  // camionnette surchargée (bâche), voiture sans phares la nuit
  aurore_nl: { name: 'Aurore (sans phares)', kind: 'hatch', glbId: 'aurore', dims: [4.34, 1.82, 1.44], wb: 2.67, wr: 0.328, plateR: 0.5, plateF: 0.4, brakeY: 0.82,
    cols: [0x5c6166, 0x1e2126, 0x25344d], w: 0.25, noLights: true },
  auto_ecole: { name: 'Auto-école', kind: 'hatch', glbId: 'auto_ecole', dims: [3.75, 1.74, 1.52], wb: 2.5, wr: 0.312, plateR: 0.7, plateF: 0.46, plateXF: 1.87, plateXR: 1.829, brakeY: 0.89,
    cols: [0xdadcdf], w: 0.7, slow: true },
  pompiers: { name: 'Pompiers', kind: 'box', dims: [7.2, 2.42, 3.1], wb: 4.15, wr: 0.45, plateR: 0.6, plateF: 0.56, beacon: { x: 2.60, y: 3.08, z: 0.58 },
    cols: [0xb3121a], w: 0, emergency: 'pompiers', stripe: true, stripeCol: 0xe8eaed },
};

// ---------- calibration globale des silhouettes ----------------------
// Relève nez/capot/ceinture (proportions réelles), sauf monospaces.
for (const id of Object.keys(CATALOG)) {
  const m = CATALOG[id];
  if (!m.prof || m.prof.mono) continue;
  m.prof.nose = Math.min(m.prof.nose + 0.12, 0.56);
  m.prof.hood = Math.min(m.prof.hood + 0.12, 0.68);
  m.prof.tailH = Math.min(m.prof.tailH + 0.05, 0.8);
  if (m.glass) m.glass.belt = Math.min(m.glass.belt + 0.02, 0.66);
}

// alias « <id>_hi » (non énumérables : ni trafic, ni garage)
for (const id of ['azur', 'basalte', 'rivoli', 'auteuil', 'republique', 'madeleine', 'trocadero', 'passy', 'magma', 'ouragan', 'etoile', 'gambetta', 'jasmin', 'nation', 'vincennes', 'odeon', 'voltaire', 'opera', 'daumesnil', 'invalides', 'alesia', 'bastille', 'belleville', 'pigalle', 'lumiere', 'vauban', 'eclipse', 'kyoto', 'montana', 'mirage', 'garance', 'onyx', 'tornade', 'foudre', 'zephyr', 'alize', 'mistral', 'tramontane', 'aurore', 'meridien', 'atlas', 'riviera', 'concorde', 'odyssee', 'coursier', 'express', 'urbain', 'citadin', 'messager', 'bleuet', 'azur_h', 'longiligne', 'navette_xl', 'littoral', 'furia']) Object.defineProperty(CATALOG, id + '_hi', { value: CATALOG[id], enumerable: false });
// v65 : parc français dans le trafic. Chaque partie en tire quelques modèles au sort, pondérés par leur diffusion réelle (téléchargement et mémoire limités).
export const PARC = ['rivoli', 'auteuil', 'republique', 'madeleine', 'trocadero', 'passy', 'magma', 'ouragan', 'etoile', 'gambetta', 'jasmin', 'nation', 'vincennes', 'odeon', 'voltaire', 'opera', 'daumesnil', 'invalides', 'alesia', 'bastille', 'belleville', 'pigalle'];
// v91 : utilitaires ; `vus` = ceux chargés pour la partie (tous sur ordinateur, 6 sur téléphone ; littoral toujours : il sert de voiture pilote)
export const UTIL = ['coursier', 'express', 'urbain', 'citadin', 'messager', 'bleuet', 'azur_h', 'longiligne', 'navette_xl', 'littoral', 'v6', 'v12'];
export const utilVus = UTIL.slice();
export const tirageUtil = (n) => { const S = ['littoral', 'v6', 'v12'], t = [...S, ...tirageParc(n - S.length, Math.random, UTIL.filter((id) => !S.includes(id)))]; utilVus.splice(0, utilVus.length, ...t); return t; };
export function tirageParc(n, hasard = Math.random, liste = PARC) {
  const reste = liste.slice(), pris = [];
  while (pris.length < n && reste.length) { let t = hasard() * reste.reduce((a, id) => a + CATALOG[id].w, 0), i = 0; while (i < reste.length - 1 && (t -= CATALOG[reste[i]].w) > 0) i++; pris.push(reste.splice(i, 1)[0]); }
  return pris;
}
export const TRAFFIC_IDS = Object.keys(CATALOG).filter((id) => (CATALOG[id].w || 0) > 0);
// v46 : modèles neufs conduisibles (version _hi avec habitacle, chargée à la demande)
const PERF46 = {
  /* parc */ rivoli: [178, 0.52, 0.84, 0.64], auteuil: [185, 0.55, 0.88, 0.66], republique: [165, 0.42, 0.74, 0.56], madeleine: [185, 0.56, 0.85, 0.66], trocadero: [180, 0.52, 0.72, 0.62], passy: [165, 0.44, 0.74, 0.58], magma: [270, 1.0, 0.72, 0.94], ouragan: [280, 1.0, 0.82, 0.96], etoile: [195, 0.56, 0.7, 0.66], gambetta: [175, 0.48, 0.74, 0.62], jasmin: [180, 0.5, 0.86, 0.64], nation: [175, 0.66, 0.74, 0.7], vincennes: [175, 0.46, 0.66, 0.58], odeon: [180, 0.5, 0.74, 0.62], voltaire: [205, 0.6, 0.82, 0.7], opera: [180, 0.52, 0.72, 0.62], daumesnil: [175, 0.46, 0.68, 0.58], invalides: [195, 0.55, 0.66, 0.64], alesia: [185, 0.52, 0.84, 0.66],
  azur: [180, 0.50, 0.77, 0.60], garance: [200, 0.60, 0.72, 0.68], onyx: [215, 0.68, 0.75, 0.74], tornade: [220, 0.72, 0.84, 0.76], foudre: [250, 1.0, 0.80, 0.92], basalte: [250, 0.96, 0.70, 0.90], bastille: [190, 0.86, 0.74, 0.80], belleville: [155, 0.66, 0.90, 0.70],
  pigalle: [140, 0.58, 0.95, 0.66], lumiere: [225, 0.92, 0.82, 0.84], vauban: [185, 0.62, 0.56, 0.66], eclipse: [260, 1.0, 0.88, 0.96], kyoto: [190, 0.62, 0.64, 0.7], montana: [185, 0.78, 0.4, 0.62], mirage: [250, 0.96, 0.93, 0.92], zephyr: [205, 0.62, 0.76, 0.70], alize: [185, 0.56, 0.74, 0.68],
  mistral: [150, 0.42, 0.78, 0.55], tramontane: [175, 0.52, 0.66, 0.62], aurore: [195, 0.64, 0.74, 0.70], meridien: [185, 0.70, 0.62, 0.70],
  atlas: [185, 0.56, 0.58, 0.64], riviera: [205, 0.62, 0.66, 0.70], concorde: [215, 0.68, 0.68, 0.74], odyssee: [180, 0.48, 0.52, 0.60], coursier: [158, 0.33, 0.42, 0.48], express: [158, 0.33, 0.42, 0.48], urbain: [150, 0.4, 0.42, 0.48], citadin: [168, 0.4, 0.5, 0.53], messager: [140, 0.24, 0.28, 0.42], bleuet: [166, 0.39, 0.48, 0.52], azur_h: [156, 0.32, 0.41, 0.48], longiligne: [165, 0.38, 0.47, 0.52], navette_xl: [145, 0.25, 0.29, 0.42], littoral: [165, 0.38, 0.48, 0.52], furia: [240, 0.94, 0.78, 0.86],
};
for (const id in PERF46) { const [vmax, acc, man, frein] = PERF46[id]; CATALOG[id].perf = { vmax, acc, man, frein }; CATALOG[id].unlock = { start: true }; }
export const ajouterModeles = (c) => Object.assign(CATALOG, c);   // v86 : véhicules propres à une ville
export const isLocal = (id, m) => !!(m.emergency || m.municipal || m.taxi || m.util || /^(vtc|auto_ecole|patrouilleur|police|bus|depanneuse|dirce|autor|ambu|scooter_liv)/.test(id));
// teinte n° i d'un véhicule : habillage d'abord (utilitaires), puis couleurs de peinture
export const teinte = (id, i) => { const m = CATALOG[id], n = m.cols.length, D = m.deco ? 1 : 0, k = (i ?? 0) % (n + D); return k < D ? { liv: 0 } : m.cols[k - D]; };
export const NEW46 = Object.keys(PERF46);
// v47 : le garage ne propose plus que les modèles neufs (les anciennes voitures nommées ont été retirées à la demande de Daryl)
export const NEW54 = ['azur', 'garance', 'onyx', 'tornade', 'foudre', 'basalte', 'rivoli', 'auteuil', 'republique', 'madeleine', 'trocadero', 'passy', 'magma', 'ouragan', 'etoile', 'gambetta', 'jasmin', 'nation', 'vincennes', 'odeon', 'voltaire', 'opera', 'daumesnil', 'invalides', 'alesia', 'bastille', 'belleville', 'pigalle', 'lumiere', 'vauban', 'eclipse', 'kyoto', 'montana', 'mirage', 'zephyr', 'alize'];   // v54 : en tête du garage
export const PLAYER_IDS = [...NEW54, 'lutece', ...NEW46.filter((id) => !NEW54.includes(id))];

// ============================================================
//            OUTILS GÉOMÉTRIQUES DU LOFT
// ============================================================
// interpolation Catmull-Rom dans une polyligne [[x,y]…] triée x décroissant
// (directrices lissées : capot, pavillon, ceinture — plus d'angles durs)
function polyAt(pts, x) {
  if (x >= pts[0][0]) return pts[0][1];
  const n = pts.length;
  for (let i = 0; i < n - 1; i++) {
    const [x0, y0] = pts[i], [x1, y1] = pts[i + 1];
    if (x <= x0 && x >= x1) {
      const t = (x0 - x) / Math.max(x0 - x1, 1e-6);
      const ym = pts[Math.max(0, i - 1)][1];
      const yp = pts[Math.min(n - 1, i + 2)][1];
      const t2 = t * t, t3 = t2 * t;
      return 0.5 * ((2 * y0) + (-ym + y1) * t +
        (2 * ym - 5 * y0 + 4 * y1 - yp) * t2 +
        (-ym + 3 * y0 - 3 * y1 + yp) * t3);
    }
  }
  return pts[n - 1][1];
}

// loft d'une bande : stations = [{x, pts:[[z,y]…]}] (même nb de pts partout)
// miroir automatique (z et -z), normales lissées par bande (arêtes nettes entre bandes)
function loftStrip(T, stations) {
  const n = stations[0].pts.length;
  const pos = [], uv = [], idx = [];
  for (const side of [1, -1]) {
    const base = pos.length / 3;
    for (let s = 0; s < stations.length; s++) {
      const st = stations[s];
      for (let i = 0; i < n; i++) {
        const [z, y] = st.pts[i];
        pos.push(st.x, y, z * side);
        uv.push(s / (stations.length - 1), i / (n - 1));
      }
    }
    for (let s = 0; s < stations.length - 1; s++) {
      for (let i = 0; i < n - 1; i++) {
        const a = base + s * n + i, b = a + 1, c = a + n, d = a + n + 1;
        if (side > 0) idx.push(a, b, c, b, d, c);
        else idx.push(a, c, b, b, c, d);
      }
    }
  }
  const g = new T.BufferGeometry();
  g.setAttribute('position', new T.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}

function quad4(T, a, b, c, d) {
  const geo = new T.BufferGeometry();
  const pos = new Float32Array([...a, ...b, ...c, ...a, ...c, ...d]);
  geo.setAttribute('position', new T.BufferAttribute(pos, 3));
  const uv = new Float32Array([0, 0, 1, 0, 1, 1, 0, 0, 1, 1, 0, 1]);
  geo.setAttribute('uv', new T.BufferAttribute(uv, 2));
  geo.computeVertexNormals();
  return geo;
}

// jante à bâtons + disque de frein (géométrie partagée, matériau « bright »)
// spokes élevé (ex. 12 pour la Clio 3) → branches plus fines
function rimGeometry(T, wr, spokes = 6) {
  const parts = [];
  const rr = wr * 0.62;
  parts.push(xform(new T.CylinderGeometry(rr, rr, 0.06, 18).rotateZ(Math.PI / 2), { x: 0 })); // voile
  parts.push(xform(new T.CylinderGeometry(rr * 0.22, rr * 0.22, 0.1, 10).rotateZ(Math.PI / 2), {})); // moyeu
  const th = 0.055 * Math.sqrt(6 / spokes);
  for (let i = 0; i < spokes; i++) {
    const a = (i / spokes) * Math.PI * 2;
    const sp = new T.BoxGeometry(th, rr * 0.95, th + rr * 0.14);
    sp.translate(0, rr * 0.48, 0);
    sp.rotateX(a);
    parts.push(sp);
  }
  const g = mergeGeoms(T, parts);
  for (const p2 of parts) p2.dispose();
  return g;
}
function tireGeometry(T, wr, tw = 0.245) {
  return new T.CylinderGeometry(wr, wr, tw, 22).rotateZ(Math.PI / 2);
}

// ============================================================
//                      FABRIQUE
// ============================================================
// positions des halos : [x avant, y, z droite, vers l'avant ?]
// v60 : optique allumée avec du relief — alvéoles lumineuses, fond de cabochon plus sombre — au lieu d'un aplat uni
export function optique(m, fond, coeur) {
  m.onBeforeCompile = (sh) => {
    sh.vertexShader = 'varying vec3 vOp;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvOp = position;');
    sh.fragmentShader = 'varying vec3 vOp;\n' + sh.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
      vec2 oq = vec2(vOp.z - sign(vOp.z) * vOp.x, vOp.y) / vec2(0.034, 0.026); vec2 od = abs(fract(oq) - 0.5); float of_ = clamp(max(fwidth(oq.x), fwidth(oq.y)) * 1.4, 0.0, 1.0);
      float oc = mix(1.0 - smoothstep(0.12, 0.5, length(od)), 0.36, of_);
      diffuseColor.rgb = mix(vec3(${fond}), vec3(${coeur}), oc) * (diffuse.g > 0.05 ? 1.3 : 1.0);   // plus vif au freinage appuyé`);
  };
  m.customProgramCacheKey = () => 'optique' + fond + coeur; return m;
}
// v93 : clignotants à défilement (du centre vers l'extérieur) ; aSeq va de 0 à 1 d'un bout à l'autre du feu
export const SEQ = new Set(['ouragan', 'magma', 'etoile', 'tornade', 'zephyr']);
export function defile(m, u) {
  const avant = m.onBeforeCompile, k = m.customProgramCacheKey();
  m.onBeforeCompile = (sh) => { avant(sh); sh.uniforms.uSeq = u; sh.vertexShader = 'attribute float aSeq;\nvarying float vSeq;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvSeq = aSeq;'); sh.fragmentShader = 'uniform float uSeq;\nvarying float vSeq;\n' + sh.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\nif (vSeq > uSeq) discard;'); };
  m.customProgramCacheKey = () => k + 'seq'; return m;
}
export const STOP_ON = ['0.40, 0.0, 0.004', '1.0, 0.10, 0.06'], CLIGNO_ON = ['0.72, 0.20, 0.0', '1.0, 0.56, 0.10'];
export function haloPos(li, genre) {
  const r = [];
  if (genre === 'stop') { if (li.hs) r.push([li.hs.x - 0.07, li.hs.y, li.hs.z, 0], [li.hs.x - 0.07, li.hs.y, -li.hs.z, 0]); return r; }
  const s = genre === 'R' ? 1 : -1;
  if (li.hr) r.push([li.hr.x - 0.09, li.hr.y, s * li.hr.z, 0]); if (li.hf) r.push([li.hf.x + 0.09, li.hf.y, s * li.hf.z, 1]);
  return r;
}

export class VehicleFactory {
  // v57 : plaque du joueur — mêmes matériaux conservés, seule la texture change (toutes les voitures du garage suivent)
  setPlaque(ar, av, texte, mo) {
    const T = this.T ?? this.THREE, tex = (cv) => { const t = new T.CanvasTexture(cv); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t; };
    if (!this.plaque) this.plaque = { ar: lisible(new T.MeshBasicMaterial()), av: lisible(new T.MeshBasicMaterial()), mo: lisible(new T.MeshBasicMaterial()) };
    for (const [k, cv] of [['ar', ar], ['av', av], ['mo', mo]]) { const m = this.plaque[k]; m.map?.dispose(); m.map = tex(cv); m.needsUpdate = true; }
    this.plaque.texte = texte;
  }

  constructor(THREE, platePool) {
    this.T = THREE;
    this.plates = platePool;
    this.geomCache = new Map();
    this.rimCache = new Map();
    this.paintCache = new Map();
    this.glassMat = new THREE.MeshPhysicalMaterial({
      color: 0x0d1218, roughness: 0.06, metalness: 0.0, clearcoat: 1, clearcoatRoughness: 0.06,
      envMapIntensity: 1.5, side: THREE.DoubleSide,
    });
    this.matteMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.85, metalness: 0.05 });
    this.brightMat = new THREE.MeshStandardMaterial({ color: 0xd4d8dd, roughness: 0.22, metalness: 0.95 });
    this.lensFMat = new THREE.MeshStandardMaterial({ color: 0xeef3f8, roughness: 0.18, metalness: 0.4, emissive: 0xfff6e6, emissiveIntensity: 0.35 });
    this.lensRMat = new THREE.MeshStandardMaterial({ color: 0x6e0f0d, roughness: 0.2, metalness: 0.2, emissive: 0xff0212, emissiveIntensity: 0 });
    this.glowBrake = new THREE.MeshBasicMaterial({ color: new THREE.Color(0.5, 0.0, 0.012) });
    this.glowOrange = new THREE.MeshBasicMaterial({ color: 0xffa020 });
    this.plateGeom = new THREE.PlaneGeometry(0.52, 0.11); // 520 × 110 mm
    this.materials = [null, this.glassMat, this.matteMat, this.brightMat, this.lensFMat, this.lensRMat];
  }

  // phares/feux du parc entier (matériaux partagés)
  setNight(on) {
    this.lensFMat.emissiveIntensity = on ? 2.4 : 0.35; // feux de jour
    this.lensRMat.emissiveIntensity = on ? 0.55 : 0;
    if (this.instMats) { this.instMats[4].emissiveIntensity = this.lensFMat.emissiveIntensity; this.instMats[5].emissiveIntensity = this.lensRMat.emissiveIntensity; }
  }
  specOf(id) { return CATALOG[id]; }

  paint(hex, dirt = 0, deco = false) {
    const key = `${hex}:${dirt}${deco ? ':d' : ''}`;
    if (this.paintCache.has(key)) return this.paintCache.get(key);
    const c = new this.T.Color(hex);
    if (dirt > 0) c.lerp(new this.T.Color(0x6b5f4e), dirt * 0.2);
    const m = new this.T.MeshPhysicalMaterial({
      color: c, metalness: 0.55, roughness: 0.32 + dirt * 0.22,
      clearcoat: 1 - dirt * 0.45, clearcoatRoughness: 0.08 + dirt * 0.2,
      envMapIntensity: 1.05,
    });
    if (deco) Object.assign(m, { vertexColors: true, metalness: 0.06, roughness: 0.50, clearcoat: 0.45, clearcoatRoughness: 0.34 });   // laque opaque et adhésifs d'utilitaire
    this.paintCache.set(key, m);
    return m;
  }

  rim(wr, sport, spokes) {
    const n = spokes ?? (sport ? 10 : 6);
    const key = `${wr}:${n}`;
    if (!this.rimCache.has(key)) this.rimCache.set(key, rimGeometry(this.T, wr, n));
    return this.rimCache.get(key);
  }

  geometry(id) {
    if (this.geomCache.has(id)) return this.geomCache.get(id);
    const m = CATALOG[id];
    let g;
    const gid = m.glbId || id;
    if (this.glb?.has(gid)) g = this.glbGeometry(gid, m);
    else if (!m.prof && !['moto', 'box', 'tow', 'bus', 'semi'].includes(m.kind)) { g = this.geometry(m.kind === 'van' ? 'suv_g' : m.kind === 'suv' ? 'suv_g' : m.kind === 'sedan' ? 'berline_g' : 'citadine_g'); this.geomCache.set(id, g); return g; }
    else if (m.kind === 'moto') g = this.motoGeometry(m);
    else if (m.kind === 'box' || m.kind === 'tow') g = this.boxTruckGeometry(m);
    else if (m.kind === 'bus') g = this.busGeometry(m);
    else if (m.kind === 'semi') g = this.semiGeometry(m);
    else g = this.carGeometry(m);
    this.geomCache.set(id, g);
    return g;
  }

  // ---------- modèles Blender (GLB, matériaux nommés) --------------------
  // Charge un asset haute-fidélité : les matériaux du GLB sont remplacés
  // par ceux du jeu d'après leur NOM (paint/glass/det/bright/lensF/lensR/
  // tire/rim) ; les objets Wheel** deviennent les roues du joueur.
  async loadGLB(id, url, GLTFLoaderClass) {
    const T = this.T;
    const gltf = await new GLTFLoaderClass().loadAsync(url);
    gltf.scene.updateMatrixWorld(true);
    const tpl = { v45: /cars(45|56|57|58|86|91)/.test(url), parts: { paint: [], glass: [], det: [], bright: [], lensF: [], lensR: [] }, wheels: [] };
    const wheelMap = new Map(); // nom → {center, geoms}
    gltf.scene.traverse((o) => {
      if (!o.isMesh) return;
      let wheelName = null;
      // ancêtre « Wheel… » le plus haut (une roue multi-matériaux = un groupe de primitives)
      for (let a = o; a; a = a.parent) if (/^Wheel/.test(a.name)) wheelName = a.name.replace(/[_.]\d+$/, '');
      const g = o.geometry.clone();
      g.applyMatrix4(o.matrixWorld);
      const matName = o.material?.name || 'paint';
      if (g.getAttribute('tangent')) g.deleteAttribute('tangent');
      const ca = g.getAttribute('color');
      if (ca) { // couleurs de sommets (vêtements des pilotes…) gardées pour « det », normalisées en RGB flottant
        if (matName === 'det' || matName === 'paint') {   // peinture : habillage des utilitaires découpé dans la tôle
          const n = ca.count, arr = new Float32Array(n * 3);
          for (let i = 0; i < n; i++) { arr[i * 3] = ca.getX(i); arr[i * 3 + 1] = ca.getY(i); arr[i * 3 + 2] = ca.getZ(i); }
          g.setAttribute('color', new T.BufferAttribute(arr, 3));
        } else g.deleteAttribute('color');
      }
      if (wheelName) {
        if (!wheelMap.has(wheelName)) wheelMap.set(wheelName, { geoms: [] });
        wheelMap.get(wheelName).geoms.push({ g, matName });
      } else {
        const bucket = tpl.parts[matName] ? matName : matName === 'tire' || matName === 'rim' ? 'det' : 'paint';
        tpl.parts[bucket].push(g);
      }
    });
    // roues : géométrie recentrée sur le moyeu + centre mémorisé
    const box3 = new T.Box3();
    for (const [name, w] of wheelMap) {
      box3.makeEmpty();
      for (const { g } of w.geoms) { g.computeBoundingBox(); box3.union(g.boundingBox); }
      const c = box3.getCenter(new T.Vector3());
      const tireGs = [], rimGs = [];
      if (w.geoms.some((q) => q.g.getAttribute('uv'))) for (const { g } of w.geoms) if (!g.getAttribute('uv')) g.setAttribute('uv', new T.BufferAttribute(new Float32Array(g.getAttribute('position').count * 2), 2));   // v64 : pneus texturés
      for (const { g, matName } of w.geoms) {
        g.translate(-c.x, -c.y, -c.z);
        (matName === 'rim' ? rimGs : tireGs).push(g);
      }
      const merged = [];
      const groups = [];
      let off = 0;
      for (const [list, mi] of [[tireGs, 0], [rimGs, 1]]) {
        if (!list.length) continue;
        const g = list.length > 1 ? mergeGeoms(T, list) : list[0];
        const count = g.index ? g.index.count : g.getAttribute('position').count;
        groups.push({ start: off, count, materialIndex: mi });
        off += count;
        merged.push(g);
      }
      const geom = mergeGeoms(T, merged);
      geom.clearGroups();
      for (const gr of groups) geom.addGroup(gr.start, gr.count, gr.materialIndex);
      tpl.wheels.push({ name, center: c, geom, radius: (box3.max.y - box3.min.y) / 2 });
    }
    if (!this.glb) this.glb = new Map();
    this.glb.set(id, tpl);
    this.geomCache.delete(id); // force la reconstruction avec le GLB
    return tpl;
  }

  glbGeometry(id, spec = null, { noWheels = false } = {}) {
    const T = this.T;
    const tpl = this.glb.get(id);
    const m = spec || CATALOG[id];
    // PNJ : tout fusionné dans les 6 groupes (roues comprises sauf noWheels :
    // elles sont alors rendues à part, en rotation)
    const parts = {};
    for (const k of Object.keys(tpl.parts)) parts[k] = tpl.parts[k].map((g) => g.clone());
    for (const w of (noWheels ? [] : tpl.wheels)) {
      const g = w.geom.clone();
      g.translate(w.center.x, w.center.y, w.center.z);
      // groupes locaux 0=tire 1=rim → seaux det/bright
      const pos = g.getAttribute('position');
      for (const gr of g.groups) {
        const sub = new T.BufferGeometry();
        sub.setAttribute('position', pos);
        if (g.getAttribute('normal')) sub.setAttribute('normal', g.getAttribute('normal'));
        if (g.getAttribute('uv')) sub.setAttribute('uv', g.getAttribute('uv'));
        const idxArr = [];
        for (let i = gr.start; i < gr.start + gr.count; i++) idxArr.push(g.index.getX(i));
        sub.setIndex(idxArr);
        parts[gr.materialIndex === 1 ? 'bright' : 'det'].push(sub);
      }
    }
    const geom = this.assemble(parts);
    // dimensions réelles du modèle
    geom.computeBoundingBox();
    const bb = geom.boundingBox;
    const xs = tpl.wheels.map((w) => w.center.x);
    geom.userData = {
      fx: Math.max(...xs), rx: Math.min(...xs),
      wr: tpl.wheels[0]?.radius || m.wr,
      // gabarit de collision borné à la caisse (rétros/antenne exclus)
      W: Math.min(bb.max.z - bb.min.z, m.dims[1] + 0.05),
      L: Math.min(bb.max.x - bb.min.x, m.dims[0] + 0.05),
      H: Math.min(bb.max.y, m.dims[2] + 0.03),
      yBot: Math.max(bb.min.y, 0.05) + 0.15, glb: true,
      moto: m.kind === 'moto', wheels: tpl.wheels,
    };
    return geom;
  }

  // ---------- carrosserie par loft de sections -------------------------
  carGeometry(m) {
    const T = this.T;
    const [L, W, H] = m.dims;
    const p = m.prof;
    const X = (f) => L / 2 - f * L, Y = (f) => f * H;
    const wr = m.wr, gc = m.clearance ?? 0.26;
    const frontOver = (L - m.wb) * 0.42;
    const fx = L / 2 - frontOver - wr, rx = fx - m.wb;
    const archR = wr + 0.055;
    const axleY = wr * 0.95;
    const sport = !!m.sport;
    const flareAmt = sport ? 0.055 : m.kind === 'suv' ? 0.045 : 0.028;

    // — courbes directrices —
    const belt0 = Y(m.glass.belt);
    const cabF = X(p.hoodX), cabR = X(m.glass.endX);
    // fourgon vitré à l'avant seulement : la caisse suit le pavillon jusqu'à l'arrière
    const panel = !!m.glass.panel;
    const cabEnd = panel ? X(0.975) : cabR;
    const isHatch = ['hatch', 'mono', 'van', 'suv', 'wagon'].includes(m.kind);
    const deckPts = [
      [L / 2 + 1, Y(p.nose) - 0.02], [L / 2, Y(p.nose)], [X(0.05), Y(p.nose) + 0.06],
      [cabF, Y(p.hood)],
      [lerp(cabF, cabEnd, 0.5), belt0 + 0.03],
      [cabEnd, belt0 + 0.05],
      [X(0.985), Math.max(Y(p.tailH), panel ? belt0 : 0)], [-L / 2 - 1, Y(p.tailH) - 0.05],
    ];
    const tailGlassY = panel ? Y(p.roofH) - 0.06
      : isHatch ? Y(p.tailH) + 0.04 : belt0 + 0.08;
    const roofPts = [
      [cabF + 0.01, Y(p.hood) + 0.02],
      [cabF - 0.03, Y(p.hood) + 0.09], // cassure nette à la base du pare-brise
      [lerp(cabF, X(p.roofX), 0.55), lerp(Y(p.hood), Y(p.roofH), 0.66)],
      [X(p.roofX), Y(p.roofH)],
      [X(p.roofEndX), Y(p.roofH) - (p.mono ? 0.01 : 0.035)],
      [cabEnd - 0.01, tailGlassY],
    ];
    const deckY = (x) => polyAt(deckPts, x);
    const roofY = (x) => polyAt(roofPts, x);

    // galbe en plan : nez et poupe rétrécis
    const taper = (x) => {
      const xi = clamp((L / 2 - x) / L, 0, 1);
      const f = 1 - 0.16 * Math.pow(Math.max(0, (0.16 - xi) / 0.16), 1.7);
      const r = 1 - 0.11 * Math.pow(Math.max(0, (xi - 0.86) / 0.14), 1.7);
      return f * r;
    };
    // élargisseurs d'ailes + relevage du bas de caisse sur les passages de roue
    const archWin = (x) => {
      let w = 0;
      for (const ax of [fx, rx]) {
        const d = Math.abs(x - ax) / (archR + 0.16);
        if (d < 1) w = Math.max(w, Math.cos((d * Math.PI) / 2) ** 2);
      }
      return w;
    };
    const botAt = (x) => {
      let y = gc;
      for (const ax of [fx, rx]) {
        const dx = Math.abs(x - ax);
        if (dx < archR) y = Math.max(y, axleY + Math.sqrt(archR * archR - dx * dx));
      }
      return y;
    };

    // — stations —
    const xsSet = new Set([L / 2 - 0.01, X(0.03), X(0.08), X(0.14)]);
    for (const ax of [fx, rx]) for (const d of [-archR, -archR * 0.8, -archR * 0.45, 0, archR * 0.45, archR * 0.8, archR]) xsSet.add(ax + d);
    for (const f of [p.hoodX * 0.55, p.hoodX, p.hoodX + 0.05, p.roofX * 0.75 + p.hoodX * 0.25, p.roofX, (p.roofX + p.roofEndX) / 2, p.roofEndX, p.roofEndX + 0.04, m.glass.endX, 0.94]) xsSet.add(X(f));
    xsSet.add(-L / 2 + 0.01);
    let xs = [...xsSet].filter((x) => x <= L / 2 && x >= -L / 2).sort((a, b) => b - a);
    // pincements avant/arrière (capots de nez/poupe arrondis)
    const stationsOf = (mk) => {
      const list = [];
      // pincement léger : bouclier franc, coins arrondis
      list.push(mk(L / 2 - 0.003, 0.80, 0));
      for (const x of xs) list.push(mk(x, 1, 0));
      list.push(mk(-L / 2 + 0.003, 0.82, 0));
      return list;
    };

    const secW = (x, pinch) => (W / 2 - 0.02) * taper(x) * pinch * (1 + flareAmt * archWin(x));
    // bande basse : bas de caisse → épaule
    const stripA = stationsOf((x, pinch, lift) => {
      const w = secW(x, pinch);
      const yB = botAt(x) + lift * 0.12;
      const deck = deckY(x);
      const sh = deck - 0.075;
      return { x, pts: [[w * 0.90, yB], [w * 0.995, lerp(yB, sh, 0.42)], [w, sh]] };
    });
    // bande haute : épaule → pont central (capot/ceinture/malle)
    const stripB = stationsOf((x, pinch) => {
      const w = secW(x, pinch);
      const deck = deckY(x);
      return { x, pts: [[w, deck - 0.075], [w * 0.985, deck - 0.035], [w * 0.84, deck], [0, deck + 0.026]] };
    });
    // dessous (ferme le volume pour les ombres)
    const stripU = stationsOf((x, pinch) => {
      const w = secW(x, pinch);
      const yB = botAt(x);
      return { x, pts: [[0, yB], [w * 0.9, yB]] };
    });

    // — cabine : bandeau vitré + pavillon peint —
    const cabRange = (x0, x1) => {
      const list = xs.filter((x) => x < x0 && x > x1);
      return [x0, ...list, x1];
    };
    const cabStation = (x, mkPts) => ({ x, pts: mkPts(x) });
    const cabW = (x) => secW(x, 1) - 0.015;
    const bandPts = (xx) => {
      const w = cabW(xx), deck = deckY(xx), rY = Math.max(roofY(xx), deck + 0.02);
      const y0 = deck + 0.008;
      return [[w * 0.955, y0], [w * 0.78, Math.max(rY - 0.045, y0 + 0.004)]];
    };
    const glassStrip = loftStrip(T, cabRange(cabF, cabR).map((x) => cabStation(x, bandPts)));
    const roofStrip = loftStrip(T, cabRange(cabF, cabEnd).map((x) => cabStation(x, (xx) => {
      const w = cabW(xx), deck = deckY(xx), rY = Math.max(roofY(xx), deck + 0.02);
      return [[w * 0.78, rY - 0.045], [w * 0.60, rY], [0, rY + 0.018]];
    })));

    const paint = [loftStrip(T, stripA), loftStrip(T, stripB), roofStrip];
    // fourgon : flanc de caisse peint entre la fin du vitrage et l'arrière
    if (panel) paint.push(loftStrip(T, cabRange(cabR, cabEnd).map((x) => cabStation(x, bandPts))));
    const glass = [glassStrip];
    const det = [], bright = [], lensF = [], lensR = [];
    const box = (arr, w, h, d, tf, col) => {
      const g = xform(new T.BoxGeometry(w, h, d), tf);
      arr.push(arr === det ? colorize(T, g, col ?? 0x24262a) : g);
    };

    // — montants A/C peints (par-dessus le bandeau vitré) —
    for (const side of [-1, 1]) {
      const zA = (x) => side * (cabW(x) * 0.955 + 0.006);
      const zT = (x) => side * (cabW(x) * 0.78 + 0.006);
      const aX0 = cabF, aX1 = X(p.roofX);
      paint.push(quad4(T,
        [aX0, deckY(aX0) + 0.01, zA(aX0)], [aX0 - 0.10, deckY(aX0) + 0.01, zA(aX0)],
        [aX1 - 0.10, roofY(aX1) - 0.05, zT(aX1)], [aX1, roofY(aX1) - 0.05, zT(aX1)]));
      const cX0 = X(p.roofEndX), cX1 = cabR;
      if (!m.glass.panel) {
        paint.push(quad4(T,
          [cX1 + 0.12, deckY(cX1) + 0.01, zA(cX1)], [cX1, deckY(cX1) + 0.01, zA(cX1)],
          [cX0, roofY(cX0) - 0.05, zT(cX0)], [cX0 + 0.12, roofY(cX0) - 0.05, zT(cX0)]));
      }
    }

    // — roues fusionnées (PNJ) : pneu (mat) + jante à bâtons (chrome/anthracite) —
    const rimG = this.rim(wr, sport, m.spokes);
    for (const ax of [fx, rx]) {
      for (const side of [-1, 1]) {
        const tire = tireGeometry(T, wr * 1.04);
        xform(tire, { x: ax, y: axleY, z: side * (W / 2 - 0.105) });
        det.push(colorize(T, tire, 0x141619));
        const rim = rimG.clone();
        xform(rim, { x: ax, y: axleY, z: side * (W / 2 - 0.105) + side * 0.055 });
        if (sport) det.push(colorize(T, rim, 0x2b2e33));
        else bright.push(rim);
        // voile intérieur d'arche sombre
        box(det, archR * 1.7, archR * 1.1, 0.3, { x: ax, y: axleY + 0.2, z: side * (W / 2 - 0.3) }, 0x0d0f12);
      }
    }

    // — face avant : calandre, optiques (habillage chrome + lentille émissive) —
    const noseY = Y(p.nose);
    const ls = m.lights || 'oval';
    if (ls === 'teardrop') {
      // Clio 3 : fente de calandre étroite sous le capot + grande entrée basse + antibrouillards
      box(det, 0.08, 0.07, W * 0.36, { x: L / 2 - 0.015, y: noseY + 0.13 }, 0x101316);
      box(det, 0.09, 0.17, W * 0.46, { x: L / 2 - 0.02, y: gc + 0.16 }, 0x101316);
      for (const side of [-1, 1]) {
        bright.push(xform(new T.CylinderGeometry(0.05, 0.05, 0.05, 10).rotateZ(Math.PI / 2),
          { x: L / 2 - 0.01, y: gc + 0.17, z: side * W * 0.3 }));
      }
    } else {
      box(det, 0.08, noseY * 0.42, W * 0.52, { x: L / 2 - 0.02, y: noseY * 0.66 }, 0x101316);
    }
    box(det, 0.1, 0.12, W * 0.9, { x: L / 2 - 0.03, y: gc + 0.1 }, 0x1c1f23);         // lame av
    box(det, 0.1, 0.12, W * 0.9, { x: -L / 2 + 0.03, y: gc + 0.1 }, 0x1c1f23);        // lame ar
    const lw = { round: [0.3, 0.17], oval: [0.35, 0.13], feline: [0.46, 0.115], slim: [0.42, 0.085], blade: [0.44, 0.07], split: [0.36, 0.06], teardrop: [0.4, 0.15] }[ls];
    const hlY = noseY + 0.09;
    for (const side of [-1, 1]) {
      const zz = side * (secW(L / 2 - 0.03, 0.86) - lw[0] / 2);
      if (ls === 'teardrop') {
        // optique en goutte d'eau : lentille au coin, pointe couchée SUR l'aile
        // (ancrée à la surface réelle du capot via deckY)
        const xMain = L / 2 - 0.14;
        const zc = side * (secW(xMain, 0.94) - 0.17);
        const yMain = Math.min(hlY + 0.03, deckY(xMain) - 0.07);
        bright.push(xform(new T.BoxGeometry(0.22, 0.18, 0.26), { x: xMain - 0.02, y: yMain, z: zc, ry: -side * 0.22 }));
        lensF.push(xform(new T.BoxGeometry(0.22, 0.15, 0.24), { x: xMain, y: yMain + 0.01, z: zc, ry: -side * 0.22 }));
        // pointe effilée à demi noyée dans le capot, remontant vers l'aile
        const xTail = L / 2 - 0.36;
        const zTail = side * (secW(xTail, 1) - 0.15);
        lensF.push(xform(new T.BoxGeometry(0.3, 0.07, 0.13), {
          x: xTail, y: deckY(xTail) - 0.015, z: zTail, ry: -side * 0.42, rz: -0.1,
        }));
      } else {
        const ry = ls === 'feline' ? -side * 0.4 : -side * 0.12;
        bright.push(xform(new T.BoxGeometry(0.05, lw[1] + 0.03, lw[0] + 0.03), { x: L / 2 - 0.035, y: hlY, z: zz, ry }));
        lensF.push(xform(new T.BoxGeometry(0.05, lw[1], lw[0]), { x: L / 2 - 0.012, y: hlY, z: zz, ry }));
        if (ls === 'split' || ls === 'blade') {
          lensF.push(xform(new T.BoxGeometry(0.04, 0.035, lw[0] * 0.7), { x: L / 2 - 0.01, y: hlY + lw[1] / 2 + 0.05, z: zz, ry }));
        }
      }
      // feux arrière (bien à plat sur la face arrière, à l'intérieur du pincement)
      const tall = isHatch && m.kind !== 'wagon';
      const wRear = secW(-L / 2 + 0.02, 0.84);
      if (ls === 'teardrop') {
        // Clio 3 : blocs verticaux en goutte qui enveloppent l'angle, insert blanc central
        const zr = side * (wRear - 0.17);
        lensR.push(xform(new T.BoxGeometry(0.1, 0.32, 0.15), { x: -L / 2 + 0.03, y: Y(p.tailH) - 0.19, z: zr, ry: side * 0.3 }));
        bright.push(xform(new T.BoxGeometry(0.05, 0.11, 0.07), { x: -L / 2 + 0.005, y: Y(p.tailH) - 0.2, z: zr - side * 0.02, ry: side * 0.3 }));
      } else {
        lensR.push(xform(new T.BoxGeometry(0.06, tall ? 0.26 : 0.11, tall ? 0.13 : 0.3),
          { x: -L / 2 + 0.015, y: Y(p.tailH) - 0.13, z: side * (wRear - (tall ? 0.26 : 0.34)) }));
      }
    }
    // rétroviseurs peints + poignées chromées
    for (const side of [-1, 1]) {
      paint.push(xform(new T.BoxGeometry(0.1, 0.09, 0.17), { x: cabF - 0.02, y: deckY(cabF) + 0.07, z: side * (cabW(cabF) + 0.09) }));
      for (const hx of [cabF - L * 0.13, cabF - L * 0.3]) {
        if (hx > cabR) bright.push(xform(new T.BoxGeometry(0.14, 0.025, 0.02), { x: hx, y: deckY(hx) - 0.11, z: side * (secW(hx, 1) + 0.004) }));
      }
    }
    // équipements par type
    if (sport) {
      box(det, 0.14, 0.05, W * 0.8, { x: -L / 2 + 0.1, y: Y(p.tailH) + 0.04 }, 0x17191c);       // becquet
      for (const side of [-1, 1]) bright.push(xform(new T.CylinderGeometry(0.045, 0.045, 0.1, 10).rotateZ(Math.PI / 2), { x: -L / 2 + 0.06, y: gc + 0.08, z: side * W * 0.28 }));
    }
    if (m.kind === 'suv' || m.kind === 'wagon') {
      for (const side of [-1, 1]) box(det, L * 0.4, 0.04, 0.05, { x: X((p.roofX + p.roofEndX) / 2), y: Y(p.roofH) + 0.02, z: side * W * 0.3 }, 0x2e3236);
    }
    if (m.taxi) {
      box(det, 0.32, 0.13, 0.2, { x: X(p.roofX + 0.06), y: Y(p.roofH) + 0.08 }, 0xf2f2ea);
      box(det, 0.05, 0.05, 0.05, { x: X(p.roofX + 0.06) + 0.17, y: Y(p.roofH) + 0.08 }, 0x2fbf4f);
    }
    // baguettes de protection latérales (Clio 3 et modèles des années 2000)
    if (m.strip) {
      const sLen = (fx - rx) - archR * 2 - 0.15;
      for (const side of [-1, 1]) {
        box(det, sLen, 0.045, 0.02, { x: (fx + rx) / 2, y: Y(m.glass.belt) * 0.62, z: side * (W / 2 + 0.008) }, 0x1c1f22);
      }
    }
    if (m.antennaFront) {
      // antenne tige inclinée à l'avant du pavillon
      const ax2 = X(p.roofX + 0.03);
      det.push(colorize(T, xform(new T.CylinderGeometry(0.012, 0.016, 0.3, 6),
        { x: ax2 - 0.06, y: roofY(ax2) + 0.13, rz: 0.55 }), 0x17191c));
    } else {
      box(det, 0.16, 0.05, 0.03, { x: X(p.roofEndX + 0.02), y: roofY(X(p.roofEndX + 0.02)) + 0.03 }, 0x17191c); // antenne aileron
    }

    const geom = this.assemble({ paint, glass, det, bright, lensF, lensR });
    geom.userData = { fx, rx, wr, W, L, H, yBot: gc };
    return geom;
  }

  // ---------- roues de poids lourd (modèle Blender w_heavy.glb) ----------
  // Gabarit centré sur le moyeu, face extérieure côté -Z ; mis à l'échelle
  // (rayon, largeur) et miroité pour le côté +Z. Groupes : 0 pneu, 1 jante.
  heavyWheelGeom(side, wr, tw) {
    const T = this.T;
    const tpl = this.glb?.get('w_heavy')?.wheels?.[0];
    if (!tpl) return null;
    const key = `hw:${side}:${wr}:${tw}`;
    this.hwCache = this.hwCache || new Map();
    if (this.hwCache.has(key)) return this.hwCache.get(key);
    const g = tpl.geom.clone();
    const k = wr / (tpl.radius || 0.5);
    g.applyMatrix4(new T.Matrix4().makeScale(k, k, (tw / 0.3) * (side > 0 ? -1 : 1)));
    if (side > 0 && g.index) { // miroir : inverser l'ordre des sommets
      const ia = g.index.array;
      for (let i = 0; i < ia.length; i += 3) { const t = ia[i + 1]; ia[i + 1] = ia[i + 2]; ia[i + 2] = t; }
      g.index.needsUpdate = true;
    }
    this.hwCache.set(key, g);
    return g;
  }
  heavyWheels(parts, list, wr, tw, noWheels, cheap = false) {
    const T = this.T;
    const out = [];
    for (const w of list) {
      const side = w.z > 0 ? 1 : -1;
      const g = cheap ? null : this.heavyWheelGeom(side, wr, tw);
      if (!g) { // repli : cylindre simple
        parts.det.push(colorize(T, xform(tireGeometry(T, wr, tw), { x: w.x, y: w.y, z: w.z }), 0x141619));
        continue;
      }
      out.push({ center: new T.Vector3(w.x, w.y, w.z), geom: g, radius: wr });
      if (noWheels) continue;
      const pos = g.getAttribute('position');
      for (const gr of g.groups) {
        const sub = new T.BufferGeometry();
        sub.setAttribute('position', pos);
        if (g.getAttribute('normal')) sub.setAttribute('normal', g.getAttribute('normal'));
        const idx = [];
        for (let i = gr.start; i < gr.start + gr.count; i++) idx.push(g.index.getX(i));
        sub.setIndex(idx);
        const flat = sub.toNonIndexed();
        flat.translate(w.x, w.y, w.z);
        if (gr.materialIndex === 1) parts.bright.push(flat); else parts.det.push(colorize(T, flat, 0x141619));
      }
    }
    return out.length ? out : null;
  }

  // ---------- fourgon à caisse / dépanneuse --------------------------
  boxTruckGeometry(m, noWheels = false, cheap = false) {
    const T = this.T;
    const [L, W, H] = m.dims;
    const wr = m.wr;
    const cabL = L * 0.32, boxL = m.kind === 'tow' ? L * 0.52 : L * 0.62;
    const cabH = H * 0.62, yBot = 0.34;
    const paint = [], det = [], bright = [], lensF = [], lensR = [], glass = [];
    const shape = new T.Shape();
    shape.moveTo(L / 2, yBot + 0.05);
    shape.lineTo(L / 2, cabH * 0.42);
    shape.quadraticCurveTo(L / 2 - 0.05, cabH * 0.7, L / 2 - cabL * 0.45, cabH * 0.97);
    shape.lineTo(L / 2 - cabL, cabH);
    shape.lineTo(L / 2 - cabL, yBot + 0.05);
    shape.closePath();
    const cabW = W * 0.94;
    const cab = new T.ExtrudeGeometry(shape, { depth: cabW, bevelEnabled: true, bevelSize: 0.05, bevelThickness: 0.05, bevelSegments: 2 });
    cab.translate(0, 0, -cabW / 2);
    paint.push(cab);
    if (m.kind !== 'tow' && !m.tank) {
      const bh = H * 0.92 - yBot;
      paint.push(xform(new T.BoxGeometry(boxL, bh, W), { x: -L / 2 + boxL / 2, y: yBot + bh / 2 }));
    }
    // pare-brise + vitres de portières
    glass.push(quad4(T,
      [L / 2 + 0.01, cabH * 0.48, -W * 0.43], [L / 2 + 0.01, cabH * 0.48, W * 0.43],
      [L / 2 - cabL * 0.45, cabH * 0.96, W * 0.39], [L / 2 - cabL * 0.45, cabH * 0.96, -W * 0.39]));
    for (const side of [-1, 1]) {
      glass.push(quad4(T,
        [L / 2 - cabL * 0.5, cabH * 0.5, side * (W / 2 + 0.005)],
        [L / 2 - cabL * 0.95, cabH * 0.5, side * (W / 2 + 0.005)],
        [L / 2 - cabL * 0.95, cabH * 0.92, side * (W / 2 - 0.03)],
        [L / 2 - cabL * 0.55, cabH * 0.92, side * (W / 2 - 0.03)]));
    }
    const box = (arr, w, h, d, tf, col) => {
      const g = xform(new T.BoxGeometry(w, h, d), tf);
      arr.push(arr === det ? colorize(T, g, col ?? 0x24262a) : g);
    };
    if (m.kind === 'tow') {
      box(det, boxL, 0.12, W * 0.96, { x: -L / 2 + boxL / 2 + 0.1, y: H * 0.42 }, 0xb9bec4);
      box(det, 0.8, 0.1, W * 0.9, { x: -L / 2 + 0.4, y: H * 0.38 }, 0x8f969e);
      box(det, 0.08, 0.5, W * 0.85, { x: -L / 2 + boxL + 0.15, y: H * 0.55 }, 0x8f969e);
      box(det, 0.5, 0.12, 0.3, { x: L / 2 - cabL * 0.5, y: cabH + 0.1 }, 0xffa020);
    }
    const wl = [];
    for (const ax of [L / 2 - cabL * 0.55, -L / 2 + L * 0.22]) for (const side of [-1, 1]) wl.push({ x: ax, y: wr, z: side * (W / 2 - 0.14) });
    const wheels = this.heavyWheels({ det, bright }, wl, wr, 0.3, noWheels, cheap);
    for (const side of [-1, 1]) {
      lensF.push(xform(new T.BoxGeometry(0.05, 0.14, 0.3), { x: L / 2 - 0.005, y: yBot + 0.35, z: side * (W / 2 - 0.25) }));
      lensR.push(xform(new T.BoxGeometry(0.05, 0.22, 0.12), { x: -L / 2 + 0.005, y: yBot + 0.5, z: side * (W / 2 - 0.15) }));
    }
    if (m.municipal) box(det, 0.4, 0.12, 0.3, { x: L / 2 - cabL * 0.5, y: cabH + 0.08 }, 0xffa020);
    if (m.tank) {   // v27 : citerne de laveuse (fût cylindrique) + rampe de buses à l'avant
      det.push(colorize(T, xform(new T.CylinderGeometry(0.95, 0.95, boxL * 0.95, cheap ? 10 : 18), { x: -L / 2 + boxL / 2, y: H * 0.55, rz: Math.PI / 2 }), 0x2f7a4e));
      box(det, 0.12, 0.12, W * 1.05, { x: L / 2 + 0.25, y: 0.45 }, 0x9aa0a6);
    }
    if (m.sweeper) for (const sd of [-1, 1]) det.push(colorize(T, xform(new T.CylinderGeometry(0.42, 0.42, 0.12, 12), { x: L / 2 - cabL * 0.2, y: 0.12, z: sd * (W / 2 - 0.1) }), 0x3a3428));
    if (m.washer || m.sweeper) box(det, 0.05, 0.7, 1.4, { x: -L / 2 - 0.03, y: H * 0.78 }, 0x1a1c1f);   // flèche lumineuse arrière
    if (m.stripe) for (const sd of [-1, 1]) box(det, L * 0.6, 0.3, 0.02, { x: -L * 0.15, y: H * 0.6, z: sd * (W / 2 + 0.005) }, m.stripeCol ?? 0xd9b430);

    const geom = this.assemble({ paint, glass, det, bright, lensF, lensR });
    geom.userData = { fx: L / 2 - cabL * 0.55, rx: -L / 2 + L * 0.22, wr, W, L, H, yBot, wheels };
    return geom;
  }

  // ---------- poids lourd : tracteur + semi-remorque (design générique) ----
  semiGeometry(m, noWheels = false, cheap = false) {
    const T = this.T;
    const [L, WL, H] = m.dims;
    const W = Math.min(WL, 2.55);          // v27 : convoi hors gabarit — tracteur de largeur normale
    const wr = m.wr;
    const paint = [], det = [], bright = [], lensF = [], lensR = [], glass = [];
    const box = (arr, w, h, d, tf, col) => {
      const g = xform(new T.BoxGeometry(w, h, d), tf);
      arr.push(arr === det ? colorize(T, g, col ?? 0x24262a) : g);
    };
    const cabL = 2.35, cabH = 3.55, fx = L / 2;
    // cabine
    box(paint, cabL, cabH - 1.0, W * 0.98, { x: fx - cabL / 2, y: 1.0 + (cabH - 1.0) / 2 });
    box(det, cabL * 0.98, 0.9, W * 0.96, { x: fx - cabL / 2, y: 0.62 }, 0x2c3035);
    box(det, 0.12, 0.55, W * 0.7, { x: fx + 0.02, y: 1.3 }, 0x1b1d20); // calandre
    glass.push(xform(new T.BoxGeometry(0.04, 1.0, W * 0.9), { x: fx + 0.01, y: 2.45 }));
    for (const sd of [-1, 1]) glass.push(xform(new T.BoxGeometry(0.9, 0.75, 0.03), { x: fx - 0.6, y: 2.45, z: sd * (W * 0.49 + 0.01) }));
    box(det, 0.25, 0.32, 0.08, { x: fx - 0.1, y: 2.5, z: W / 2 + 0.28 }, 0x1b1d20);
    box(det, 0.25, 0.32, 0.08, { x: fx - 0.1, y: 2.5, z: -(W / 2 + 0.28) }, 0x1b1d20);
    box(paint, cabL * 0.8, 0.5, W * 0.9, { x: fx - cabL * 0.55, y: cabH + 0.2 }); // déflecteur
    // châssis + remorque
    box(det, L - 0.4, 0.3, W * 0.6, { x: 0, y: 0.95 }, 0x1d1f22);
    const trL = L - cabL - 0.6, trH = H - 1.25, tx = -L / 2 + trL / 2;
    if (m.trailer === 'carrier') {
      // v22 : porte-voitures — deux plateaux ajourés chargés de voitures neuves (silhouettes simples)
      for (const [y, cnt] of [[1.0, 4], [2.45, 4]]) {
        box(det, trL, 0.08, W, { x: tx, y }, 0x3a3f45);
        for (const sd of [-1, 1]) box(det, trL, 0.06, 0.06, { x: tx, y: y + 0.45, z: sd * (W / 2 - 0.03) }, 0x8a9096);
        const cc = [0xe8eaed, 0x1e2126, 0x9aa0a6, 0xa3282e, 0x25344d, 0xc3c7cc];
        for (let k = 0; k < cnt; k++) {
          const cx = -L / 2 + 1.0 + k * (trL - 1.2) / cnt + 1.6;
          const col = cc[(k * 3 + (y > 2 ? 1 : 0)) % cc.length];
          box(det, 3.6, 0.55, W * 0.82, { x: cx, y: y + 0.38 }, col);
          box(det, 1.9, 0.48, W * 0.74, { x: cx - 0.2, y: y + 0.88 }, col);
          box(det, 1.92, 0.36, W * 0.76, { x: cx - 0.2, y: y + 0.86 }, 0x1a222c);
        }
      }
      for (const dx of [0.2, trL / 2, trL - 0.2]) for (const sd of [-1, 1]) box(det, 0.12, 2.6, 0.12, { x: -L / 2 + dx, y: 2.05, z: sd * (W / 2 - 0.06) }, 0x3a3f45);
    } else if (m.trailer === 'convoi') {
      // porte-engins surbaissé + module préfabriqué hors gabarit, panneaux « convoi » jaune et rouge, fanions
      box(det, trL, 0.25, 3.0, { x: tx, y: 0.75 }, 0x2f3338);
      const mL = trL - 1.2, mH = 3.3;
      box(paint, mL, mH, WL, { x: tx - 0.2, y: 0.9 + mH / 2 });
      for (const y of [1.6, 2.6, 3.6]) box(det, mL + 0.02, 0.06, WL + 0.02, { x: tx - 0.2, y }, 0x9aa0a6);
      box(det, 0.05, 0.6, 2.2, { x: -L / 2 - 0.03, y: 1.4 }, 0xf6c400);                  // panneau arrière jaune
      for (const sd of [-1, 1]) box(det, 0.06, 0.6, 0.18, { x: -L / 2 - 0.04, y: 1.4, z: sd * 1.0 }, 0xd8202a);
      for (const [x, sd] of [[tx - 0.2 - mL / 2, 1], [tx - 0.2 - mL / 2, -1], [tx - 0.2 + mL / 2, 1], [tx - 0.2 + mL / 2, -1]]) box(det, 0.35, 0.35, 0.02, { x, y: 0.9 + mH + 0.25, z: sd * (WL / 2 + 0.02) }, 0xff5a10);
      box(det, 0.6, 0.35, 2.0, { x: fx - cabL / 2, y: cabH + 0.62 }, 0xf6c400);          // panneau sur la cabine
    } else if (m.trailer === 'tanker') {
      // citerne inox (carburant) : fût cylindrique, passerelle, losanges de danger
      const tank = xform(new T.CylinderGeometry(1.15, 1.15, trL - 0.3, cheap ? 10 : 20), { x: tx, y: 2.3, rz: Math.PI / 2 });
      bright.push(tank);
      box(det, trL - 0.6, 0.06, 0.6, { x: tx, y: 3.48 }, 0x5a6066);
      box(det, 0.04, 0.42, 0.42, { x: -L / 2 + 0.12, y: 2.0, rx: Math.PI / 4 }, 0xf08a12);
      box(det, 0.5, 0.35, 0.03, { x: tx, y: 1.5, z: W / 2 }, 0xf08a12);
      box(det, trL, 0.35, W, { x: tx, y: 1.2 }, 0x24262a);
    } else {
      box(det, trL, trH, W, { x: tx, y: 1.25 + trH / 2 }, m.trailer === 'frigo' ? 0xf1f3f4 : 0xd9dcdf);
      box(det, trL, 0.1, W + 0.02, { x: tx, y: 1.28 }, 0x6a7076);
      if (m.trailer === 'frigo') box(det, 0.35, 1.3, W * 0.8, { x: -L / 2 + trL + 0.18, y: 2.75 }, 0x2a2d31); // groupe froid
    }
    // roues : 2 essieux tracteur, 3 essieux remorque
    const axles = [fx - 0.9, fx - cabL - 1.2, -L / 2 + 1.0, -L / 2 + 2.35, -L / 2 + 3.7];
    const wl = [];
    for (const ax of axles) for (const side of [-1, 1]) wl.push({ x: ax, y: wr, z: side * (W / 2 - 0.2) });
    const wheels = this.heavyWheels({ det, bright }, wl, wr, 0.38, noWheels, cheap);
    for (const side of [-1, 1]) {
      lensF.push(xform(new T.BoxGeometry(0.05, 0.16, 0.36), { x: fx + 0.03, y: 0.85, z: side * (W / 2 - 0.3) }));
      lensR.push(xform(new T.BoxGeometry(0.05, 0.22, 0.3), { x: -L / 2 - 0.01, y: 0.95, z: side * (W / 2 - 0.25) }));
    }
    const geom = this.assemble({ paint, glass, det, bright, lensF, lensR });
    geom.userData = { fx: fx - 0.9, rx: -L / 2 + 2.35, wr, W, L, H, yBot: 0.6, wheels };
    return geom;
  }

  // ---------- bus urbain (v24 : refonte) ---------------------------------
  // Bus standard 12 m à plancher bas : caisse aux arêtes arrondies (profil extrudé biseauté),
  // grand pare-brise bombé, bandeau vitré continu à montants noirs, 3 portes doubles vitrées
  // côté trottoir, jupe gris anthracite, filet d'accent, girouettes à LED, rétroviseurs « en
  // cornes », caissons de toit (climatisation / batteries), passages de roue sombres.
  busGeometry(m, noWheels = false, cheap = false) {
    const T = this.T;
    const [L, W, H] = m.dims;
    const yBot = 0.32, night = m.livery === 'noct';
    const paint = [], det = [], bright = [], lensF = [], lensR = [], glass = [];
    const box = (arr, w, h, d, tf, col) => {
      const g = xform(new T.BoxGeometry(w, h, d), tf);
      arr.push(arr === det ? colorize(T, g, col ?? 0x24262a) : g);
    };
    // caisse : profil latéral arrondi extrudé sur la largeur
    const sh = new T.Shape();
    const bev = cheap ? 0.03 : 0.07;
    // contour réduit du biseau (le biseau d'extrusion le ramène aux cotes extérieures)
    const x0 = -L / 2 + bev, x1 = L / 2 - bev, yt = H - 0.12 - bev, rf = 0.42, rr = 0.28, rb = 0.12;
    const yb0 = yBot + bev;
    sh.moveTo(x0 + rb, yb0);
    sh.lineTo(x1 - rb, yb0);
    sh.quadraticCurveTo(x1, yb0, x1, yb0 + rb);
    sh.lineTo(x1 - 0.05, yt - rf);
    sh.quadraticCurveTo(x1 - 0.1, yt, x1 - 0.1 - rf, yt);
    sh.lineTo(x0 + rr, yt);
    sh.quadraticCurveTo(x0, yt, x0, yt - rr);
    sh.lineTo(x0, yb0 + rb);
    sh.quadraticCurveTo(x0, yb0, x0 + rb, yb0);
    const body = new T.ExtrudeGeometry(sh, { depth: W - bev * 2, bevelEnabled: true, bevelThickness: bev, bevelSize: bev, bevelSegments: cheap ? 1 : 3, curveSegments: cheap ? 3 : 8 });
    body.translate(0, 0, -(W - bev * 2) / 2);
    paint.push(body);
    const ox0 = -L / 2, ox1 = L / 2;   // cotes extérieures
    // bandeau vitré continu (côtés) + pare-brise + lunette arrière
    const gy0 = 1.18, gy1 = H - 0.42;
    glass.push(xform(new T.BoxGeometry(L - 0.9, gy1 - gy0, W + 0.025), { x: -0.1, y: (gy0 + gy1) / 2 }));
    glass.push(xform(new T.BoxGeometry(0.06, H - 0.9, W - 0.24), { x: ox1 - 0.02, y: 0.62 + (H - 0.9) / 2, rz: -0.05 }));
    glass.push(xform(new T.BoxGeometry(0.05, 0.9, W - 0.5), { x: ox0 - 0.04, y: gy1 - 0.55 }));
    // montants noirs entre les baies
    for (let x = ox0 + 0.9; x < ox1 - 1.2; x += 1.45) for (const sd of [-1, 1]) box(det, 0.14, gy1 - gy0 + 0.02, 0.02, { x, y: (gy0 + gy1) / 2, z: sd * (W / 2 + 0.016) }, 0x0d0f12);
    // cadre noir autour du pare-brise
    box(det, 0.04, 0.16, W - 0.1, { x: ox1 - 0.02, y: H - 0.33 }, 0x0d0f12);
    // jupe anthracite + filet d'accent (turquoise le jour, bleu ciel la nuit)
    box(det, L - 0.25, 0.42, W + 0.03, { y: yBot + 0.21 }, night ? 0x141b3c : 0x3a3f44);
    box(det, L - 0.25, 0.07, W + 0.032, { y: yBot + 0.46 }, night ? 0x4fb3e8 : 0x1fb3a8);
    if (night) box(det, L - 0.5, 0.18, W + 0.03, { y: gy0 - 0.2 }, 0x4fb3e8);
    // portes doubles vitrées côté trottoir (avant, milieu, arrière)
    for (const dx of [ox1 - 1.05, -0.4, ox0 + 2.6]) {
      box(det, 1.3, H - 0.62, 0.02, { x: dx, y: yBot + (H - 0.62) / 2, z: W / 2 + 0.022 }, 0x15181c);
      glass.push(xform(new T.BoxGeometry(0.55, H - 0.95, 0.02), { x: dx - 0.3, y: yBot + 0.2 + (H - 0.95) / 2, z: W / 2 + 0.035 }));
      glass.push(xform(new T.BoxGeometry(0.55, H - 0.95, 0.02), { x: dx + 0.3, y: yBot + 0.2 + (H - 0.95) / 2, z: W / 2 + 0.035 }));
    }
    // passages de roue sombres (côtés)
    const axF = ox1 - 2.6, axR = ox0 + 3.4;
    for (const ax of [axF, axR]) for (const sd of [-1, 1]) box(det, 1.25, 0.8, 0.03, { x: ax, y: m.wr + 0.05, z: sd * (W / 2 + 0.005) }, 0x08090a);
    // caissons de toit (climatisation, batteries) et trappes
    box(det, 2.6, 0.32, W - 0.5, { x: 0.8, y: H - 0.02 }, night ? 0x2a3560 : 0xc9cdd0);
    box(det, 3.2, 0.28, W - 0.6, { x: -3.2, y: H - 0.04 }, night ? 0x2a3560 : 0xc9cdd0);
    if (!cheap) box(det, 0.9, 0.08, 0.9, { x: 3.6, y: H - 0.08 }, 0x8b9196);
    // rétroviseurs « en cornes » (bras qui avancent puis retombent devant le pare-brise)
    for (const sd of [-1, 1]) {
      box(det, 0.55, 0.05, 0.05, { x: ox1 + 0.18, y: H - 0.32, z: sd * (W / 2 - 0.05), ry: sd * 0.5 }, 0x111214);
      box(det, 0.06, 0.35, 0.2, { x: ox1 + 0.38, y: H - 0.55, z: sd * (W / 2 + 0.14) }, 0x111214);
    }
    // girouettes à LED (avant, flanc, arrière) — lentilles émissives la nuit
    box(det, 0.05, 0.32, W * 0.8, { x: ox1 - 0.06, y: H - 0.32 }, 0x0b0c0e);
    lensF.push(xform(new T.BoxGeometry(0.04, 0.22, W * 0.72), { x: ox1 - 0.03, y: H - 0.32 }));
    lensF.push(xform(new T.BoxGeometry(1.6, 0.2, 0.03), { x: ox1 - 1.9, y: gy1 + 0.16, z: W / 2 + 0.02 }));
    lensF.push(xform(new T.BoxGeometry(0.04, 0.2, 0.55), { x: ox0 - 0.05, y: H - 0.4 }));
    // optiques avant (bandeau bas) et feux arrière verticaux
    for (const sd of [-1, 1]) {
      lensF.push(xform(new T.BoxGeometry(0.05, 0.16, 0.45), { x: ox1 + 0.005, y: 0.72, z: sd * (W / 2 - 0.35) }));
      lensR.push(xform(new T.BoxGeometry(0.05, 0.75, 0.14), { x: ox0 - 0.02, y: 1.1, z: sd * (W / 2 - 0.16) }));
    }
    // face arrière : grille du compartiment moteur / batteries
    box(det, 0.04, 0.55, W - 0.7, { x: ox0 - 0.02, y: 0.85 }, 0x1a1c1f);
    box(det, 0.05, 0.18, W - 0.2, { x: ox1 + 0.01, y: 0.42 }, 0x1a1c1f);   // pare-chocs avant
    const wl = [];
    for (const ax of [axF, axR]) for (const side of [-1, 1]) wl.push({ x: ax, y: m.wr, z: side * (W / 2 - 0.18) });
    const wheels = this.heavyWheels({ det, bright }, wl, m.wr, 0.32, noWheels, cheap);
    const geom = this.assemble({ paint, glass, det, bright, lensF, lensR });
    geom.userData = { fx: axF, rx: axR, wr: m.wr, W, L, H, yBot, wheels };
    return geom;
  }

  // ---------- deux-roues + pilote ---------------------------------------
  motoGeometry(m) {
    const T = this.T;
    const [L, W, H] = m.dims;
    const isMaxi = m.moto === 'maxiscooter' || m.moto === 'scooter';
    const wr = isMaxi ? 0.27 : 0.33;
    const paint = [], det = [], bright = [], lensF = [], lensR = [], glass = [];
    const box = (arr, w, h, d, tf, col) => {
      const g = xform(new T.BoxGeometry(w, h, d), tf);
      arr.push(arr === det ? colorize(T, g, col ?? 0x24262a) : g);
    };
    const fx = L / 2 - 0.36, rx = -L / 2 + 0.38;
    for (const ax of [fx, rx]) {
      det.push(colorize(T, xform(new T.CylinderGeometry(wr, wr, 0.14, 16).rotateZ(Math.PI / 2), { x: ax, y: wr }), 0x141619));
      bright.push(xform(new T.CylinderGeometry(wr * 0.45, wr * 0.45, 0.16, 12).rotateZ(Math.PI / 2), { x: ax, y: wr }));
    }
    const dark = 0x24262a, metal = 0x6a7076;
    let seatX, seatY;
    if (isMaxi) {
      seatX = rx + 0.55; seatY = 0.80;
      box(paint, 0.55, 0.66, W * 0.82, { x: fx - 0.16, y: 0.56, rz: -0.28 });
      box(paint, 0.62, 0.16, W * 0.78, { x: 0.0, y: 0.4 });
      box(paint, 0.85, 0.38, W * 0.88, { x: rx + 0.5, y: 0.58, rz: 0.1 });
      box(det, 0.68, 0.13, W * 0.8, { x: rx + 0.5, y: 0.82 }, dark);
      box(det, 0.2, 0.14, W * 0.6, { x: rx + 0.18, y: 0.94 }, dark);
      glass.push(xform(new T.BoxGeometry(0.02, 0.42, 0.42), { x: fx - 0.02, y: 1.12, rz: -0.42 }));
      lensF.push(xform(new T.BoxGeometry(0.05, 0.1, 0.3), { x: fx + 0.1, y: 0.66 }));
      box(det, 0.05, 0.05, 0.56, { x: fx - 0.06, y: 1.08 }, dark);
      box(det, 0.4, 0.09, 0.09, { x: rx + 0.32, y: 0.38, z: 0.2 }, metal);
    } else {
      seatX = -0.28; seatY = 0.88;
      box(paint, 0.5, 0.15, 0.3, { x: fx + 0.02, y: 0.82, rz: -0.14 });
      box(paint, 0.44, 0.09, 0.26, { x: fx, y: 0.66 });
      box(paint, 0.62, 0.36, 0.46, { x: 0.1, y: 0.94, rz: 0.08 });
      box(paint, 0.34, 0.12, 0.3, { x: rx + 0.3, y: 0.94, rz: 0.22 });
      box(det, 0.5, 0.42, 0.4, { x: 0.08, y: 0.5 }, 0x33363b);
      box(det, 0.62, 0.13, 0.36, { x: seatX, y: 0.86 }, dark);
      for (const sz of [-1, 1]) box(det, 0.06, 0.6, 0.06, { x: fx - 0.07, y: 0.64, z: sz * 0.09, rz: -0.34 }, 0x3a3f45);
      glass.push(xform(new T.BoxGeometry(0.02, 0.34, 0.34), { x: fx - 0.2, y: 1.3, rz: -0.32 }));
      lensF.push(xform(new T.BoxGeometry(0.05, 0.13, 0.15), { x: fx - 0.02, y: 0.95 }));
      box(det, 0.05, 0.05, 0.62, { x: fx - 0.18, y: 1.14 }, dark);
      box(det, 0.5, 0.09, 0.09, { x: rx + 0.4, y: 0.62, z: 0.17, rz: 0.22 }, metal);
      if (m.dims[1] > 0.92) {
        box(det, 0.38, 0.42, 0.2, { x: rx + 0.12, y: 0.66, z: W / 2 - 0.06 }, 0x9aa0a6);
        box(det, 0.38, 0.42, 0.2, { x: rx + 0.12, y: 0.66, z: -(W / 2 - 0.06) }, 0x9aa0a6);
      }
    }
    if (m.topbox) { // coffre isotherme de livreur (couleurs génériques)
      const bc = [0x1fb5a8, 0xe0452f, 0x2a2e33, 0xf2c200][Math.round(L * 1000) % 4];
      box(det, 0.44, 0.42, 0.44, { x: rx + 0.12, y: 1.18 }, bc);
    }
    const jacket = [0x23272c, 0x3a2e2a, 0x2c3a4a, 0x40342c][Math.round(L * 100) % 4];
    const helmet = [0x14171a, 0xc23531, 0xe8eaed, 0x3466a8][Math.round(W * 100) % 4];
    box(det, 0.36, 0.36, 0.44, { x: seatX + (isMaxi ? 0.3 : 0.18), y: seatY + 0.12 }, 0x2a2e33);
    box(det, 0.3, 0.54, 0.38, { x: seatX - 0.04, y: seatY + 0.42, rz: isMaxi ? 0.06 : 0.16 }, jacket);
    box(det, 0.5, 0.09, 0.09, { x: seatX + 0.26, y: seatY + 0.52, z: 0.16, rz: -0.3 }, jacket);
    box(det, 0.5, 0.09, 0.09, { x: seatX + 0.26, y: seatY + 0.52, z: -0.16, rz: -0.3 }, jacket);
    det.push(colorize(T, xform(new T.SphereGeometry(0.16, 12, 10), { x: seatX + 0.02, y: seatY + 0.82 }), helmet));
    box(det, 0.08, 0.1, 0.2, { x: seatX + 0.15, y: seatY + 0.82 }, 0x101418);
    lensR.push(xform(new T.BoxGeometry(0.04, 0.08, 0.15), { x: rx - 0.05, y: isMaxi ? 0.7 : 0.9 }));

    const geom = this.assemble({ paint, glass, det, bright, lensF, lensR });
    geom.userData = { fx, rx, wr, W, L, H, yBot: 0.2, moto: true };
    return geom;
  }

  // ---------- assemblage en 6 groupes de matériaux ----------------------
  assemble(parts) {
    const T = this.T;
    const order = ['paint', 'glass', 'det', 'bright', 'lensF', 'lensR'];
    const merged = [];
    const groups = [];
    let offset = 0;
    order.forEach((name, mi) => {
      const list = parts[name];
      if (!list || !list.length) return;
      // le groupe "det" exige des couleurs de sommets ; les autres non
      const cleaned = list.map((g) => {
        if (name === 'det' && !g.getAttribute('color')) colorize(T, g, 0x24262a);
        if (name === 'paint') { if (!g.getAttribute('color')) colorize(T, g, 0xffffff); }
        else if (name !== 'det' && g.getAttribute('color')) g.deleteAttribute('color');
        if (!g.getAttribute('uv')) {
          const n = g.getAttribute('position').count;
          g.setAttribute('uv', new T.BufferAttribute(new Float32Array(n * 2), 2));
        }
        return g;
      });
      const g = cleaned.length > 1 ? mergeGeoms(T, cleaned) : cleaned[0];
      const count = g.index ? g.index.count : g.getAttribute('position').count;
      groups.push({ start: offset, count, materialIndex: mi });
      offset += count;
      merged.push({ g, name });
    });
    // fusion finale : uniformise les attributs (couleur blanche là où absente)
    for (const { g } of merged) {
      if (!g.getAttribute('color')) colorize(T, g, 0xffffff);
      if (!g.getAttribute('normal')) g.computeVertexNormals();
    }
    const geom = mergeGeoms(T, merged.map((m2) => m2.g));
    geom.clearGroups();
    for (const gr of groups) geom.addGroup(gr.start, gr.count, gr.materialIndex);
    for (const { g } of merged) g.dispose();
    return geom;
  }

  // géométrie proche sans roues (roues instanciées et animées à part)
  bodyGeometry(id) {
    const key = id + '#body';
    if (this.geomCache.has(key)) return this.geomCache.get(key);
    const m = CATALOG[id];
    const gid = m.glbId || id;
    let g = this.glb?.has(gid) && this.glb.get(gid).wheels.length >= 2 ? this.glbGeometry(gid, m, { noWheels: true }) : null;
    if (!g && !m.glbId && this.glb?.has('w_heavy')) {
      if (m.kind === 'box' || m.kind === 'tow') g = this.boxTruckGeometry(m, true);
      else if (m.kind === 'bus') g = this.busGeometry(m, true);
      else if (m.kind === 'semi') g = this.semiGeometry(m, true);
    }
    this.geomCache.set(key, g);
    return g;
  }

  // v58 : optiques qui s'allument à leur vraie place. Voitures et fourgons : surfaces d'optiques exportées par tools/cars/feux.py ;
  // autres (camions, bus, deux-roues) : découpées dans les lentilles du modèle. Repère du modèle : x avant, z > 0 à droite.
  // → { stop, blinkR, blinkL } géométries ; r, f : repères (feu arrière / avant droit) ; hs, hr, hf : halos (stop, clignotants)
  lampInfo(id) {
    const T = this.T, key = id + '#lamps';
    if (this.geomCache.has(key)) return this.geomCache.get(key);
    const gid = (CATALOG[id]?.glbId || id).replace(/_hi$/, ''), tpl = this.glb?.get(CATALOG[id]?.glbId || id);
    let out = null;
    if (tpl?.v45 && tpl.parts.lensR.length) {
      const src = this.feux?.[CATALOG[id]?.feuxDe || (gid === 'lutece_t' ? 'lutece' : gid)];
      let S = [], CR = [], CF = [];                                      // triangles (9 nombres), côté droit
      const tri = (o) => { const r = []; if (o) for (let i = 0; i < o.f.length; i += 3) { const q = []; for (let k = 0; k < 3; k++) for (let a = 0; a < 3; a++) q.push(o.p[o.f[i + k] * 3 + a] / 1000); r.push(q); } return r; };
      const sym = (L) => L.concat(L.map((q) => [q[0], q[1], -q[2], q[6], q[7], -q[8], q[3], q[4], -q[5]]));
      if (src) { S = sym(tri(src.stop)); CR = tri(src.cr); CF = tri(src.cf); }
      if (!S.length || !CF.length) {   // feux absents du relevé : lus dans les lentilles
        const lire = (list) => { const r = []; for (const g of list) { const p = g.getAttribute('position'), n = g.getAttribute('normal'), ix = g.index, N = ix ? ix.count : p.count; for (let i = 0; i < N; i += 3) { const q = []; for (let k = 0; k < 3; k++) { const v = ix ? ix.getX(i + k) : i + k; q.push(p.getX(v) + n.getX(v) * 0.006, p.getY(v) + n.getY(v) * 0.006, p.getZ(v) + n.getZ(v) * 0.006); } r.push(q); } } return r; };
        const couper = (L, z0) => { const r = []; for (const q of L) { let P = [[q[0], q[1], q[2]], [q[3], q[4], q[5]], [q[6], q[7], q[8]]]; const o = []; for (let i = 0; i < 3; i++) { const a = P[i], b = P[(i + 1) % 3]; if (a[2] >= z0) o.push(a); if ((a[2] >= z0) !== (b[2] >= z0)) { const t = (z0 - a[2]) / (b[2] - a[2]); o.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z0]); } } for (let i = 2; i < o.length; i++) r.push([...o[0], ...o[i - 1], ...o[i]]); } return r; };
        const m = CATALOG[id], moto = m.kind === 'moto', R = lire(tpl.parts.lensR).filter((q) => (q[0] + q[3] + q[6]) / 3 < 0), F = lire(tpl.parts.lensF).filter((q) => moto || ((q[1] + q[4] + q[7]) / 3 < 1.5 && (q[0] + q[3] + q[6]) / 3 > 0));
        const ext = (L) => { let a = 9, b = 0; for (const q of L) for (const k of [2, 5, 8]) if (q[k] > 0) { a = Math.min(a, q[k]); b = Math.max(b, q[k]); } return [a, b]; };
        const [ra, rb] = ext(R), [fa, fb] = ext(F);
        if (!S.length) { S = R; CR = couper(R, moto ? Math.max(0.004, rb * 0.45) : rb - (rb - ra) * 0.45); } if (!CF.length) CF = couper(F, moto ? Math.max(0.004, fb * 0.5) : fb - Math.min(fb - fa, 0.5) * 0.45);
      }
      const geo = (L) => { const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(L.flat()), 3)); g.computeVertexNormals(); return g; };
      const mir = (L) => L.map((q) => [q[0], q[1], -q[2], q[6], q[7], -q[8], q[3], q[4], -q[5]]);
      const cen = (L) => { let A = 0, x = 0, y = 0, z = 0; for (const q of L) { if (q[2] + q[5] + q[8] <= 0) continue; const ux = q[3] - q[0], uy = q[4] - q[1], uz = q[5] - q[2], vx = q[6] - q[0], vy = q[7] - q[1], vz = q[8] - q[2], a = Math.hypot(uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx) + 1e-9; A += a; x += a * (q[0] + q[3] + q[6]) / 3; y += a * (q[1] + q[4] + q[7]) / 3; z += a * (q[2] + q[5] + q[8]) / 3; } return A ? { x: x / A, y: y / A, z: z / A, yaw: 0 } : null; };
      const pousse = (L, d) => L.map((q) => q.map((v, i) => (i % 3 ? v : v + d)));   // le clignotant passe devant le stop
      const cr = pousse(CR, -0.004), cf = pousse(CF, 0.004), droite = cr.concat(cf);
      out = { stop: geo(S), blinkR: geo(droite), blinkL: geo(mir(droite)), brake: null, r: cen(S), f: cen(CF), hs: cen(S), hr: cen(cr), hf: cen(cf) };
      out.brake = out.stop;
      if (SEQ.has(gid)) {
        out.seq = true;
        for (const g of [out.blinkR, out.blinkL]) { const p = g.getAttribute('position'), a = new Float32Array(p.count); for (const av of [0, 1]) { let z0 = 9, z1 = 0; for (let i = 0; i < p.count; i++) if (p.getX(i) > 0 === !!av) { const z = Math.abs(p.getZ(i)); z0 = Math.min(z0, z); z1 = Math.max(z1, z); } for (let i = 0; i < p.count; i++) if (p.getX(i) > 0 === !!av) a[i] = .02 + .96 * (Math.abs(p.getZ(i)) - z0) / Math.max(.01, z1 - z0); } g.setAttribute('aSeq', new T.BufferAttribute(a, 1)); }
      }
    }
    this.geomCache.set(key, out);
    return out;
  }

  // v64 : habitacle détaillé à part (<id>_int.glb), commun à la vue extérieure et à la vue intérieure. Matières partagées par nom.
  async loadHab(id, url, GLTFLoaderClass) {
    const T = this.T; if (!this.matieres) this.matieres = new Matieres(T);
    const [gltf] = await Promise.all([new GLTFLoaderClass().loadAsync(url), this.matieres.charger()]);
    gltf.scene.updateMatrixWorld(true);
    const lots = { corps: new Map(), volant: new Map() };
    gltf.scene.traverse((o) => { if (!o.isMesh) return; let v = false; for (let a = o; a; a = a.parent) if (/^Volant/.test(a.name)) v = true; const L = lots[v ? 'volant' : 'corps'], k = o.material.name, g = o.geometry; for (const n of Object.keys(g.attributes)) if (!['position', 'normal', 'uv', 'color'].includes(n)) g.deleteAttribute(n); const c = g.getAttribute('color'); if (c && c.itemSize !== 3) { const a = new Float32Array(c.count * 3); for (let i = 0; i < c.count; i++) { a[i * 3] = c.getX(i); a[i * 3 + 1] = c.getY(i); a[i * 3 + 2] = c.getZ(i); } g.setAttribute('color', new T.BufferAttribute(a, 3)); } if (!L.has(k)) L.set(k, []); L.get(k).push(g); });
    for (const L of Object.values(lots)) for (const [k, l] of L) L.set(k, l.length > 1 ? this.souder(l) : l[0]);
    (this.hab ||= new Map()).set(id, lots); return lots;
  }
  brightNoir() { return this._bn ||= new this.T.MeshStandardMaterial({ color: 0x0b0c0d, roughness: 0.7 }); }
  souder(l) { // fusion simple : mêmes attributs, indices décalés
    const T = this.T, g = new T.BufferGeometry(); let nv = 0, ni = 0; for (const q of l) { nv += q.attributes.position.count; ni += q.index.count; }
    for (const n of Object.keys(l[0].attributes)) { const s = l[0].attributes[n].itemSize, a = new Float32Array(nv * s); let o = 0; for (const q of l) { a.set(q.attributes[n].array, o); o += q.attributes[n].array.length; } g.setAttribute(n, new T.BufferAttribute(a, s)); }
    const ix = new (nv > 65535 ? Uint32Array : Uint16Array)(ni); let o = 0, d = 0; for (const q of l) { const a = q.index.array; for (let i = 0; i < a.length; i++) ix[o++] = a[i] + d; d += q.attributes.position.count; } g.setIndex(new T.BufferAttribute(ix, 1)); return g;
  }
  // groupe prêt à poser, repère du modèle (x avant, z droite) ; volant : pivot à part. peinture : matériau du capot (vue intérieure seulement)
  habitacle(id, peinture = null) {
    const L = this.hab?.get(id), H = CATALOG[id]?.hab; if (!L || !H) return null;
    const T = this.T, g = new T.Group(), v = new T.Group(), mettre = (lot, dans) => { for (const [k, geo] of lot) { const m = k === 'capot' ? peinture : k === 'base' ? peinture && this.brightNoir() : this.matieres.get(k); if (m) dans.add(new T.Mesh(geo, m)); } };
    mettre(L.corps, g); mettre(L.volant, v); const incl = new T.Group(); incl.position.set(...H.volant); incl.rotation.z = -H.incl; incl.add(v); g.add(incl); g.userData = { volant: v, ecrans: {} };
    for (const k of ['combine', 'central']) { const [x, y, z, l, h, i, t] = H[k], e = new T.Group(), p = new T.Mesh(this.ecranGeo ||= new T.PlaneGeometry(1, 1), this.matieres.ecran(k)); e.position.set(x, y, z); e.rotation.set(0, t * Math.PI / 180, -i * Math.PI / 180, 'YXZ'); p.rotation.y = -Math.PI / 2; p.scale.set(l, h, 1); p.position.x = 0.0005; e.add(p); g.add(e); g.userData.ecrans[k] = p; }
    return g;
  }

  // v46 : version détaillée (habitacle) d'une voiture conduisible, chargée au garage ; faux si absente
  loadHi(id, GLTFLoaderClass) {
    if (!NEW46.includes(id)) return Promise.resolve(false);
    if (!this._hi) this._hi = new Map();
    if (!this._hi.has(id)) this._hi.set(id, this.loadGLB(id + '_hi', `assets/cars${NEW54.includes(id) ? 56 : CATALOG[id].util ? 91 : 57}/${id}_hi.glb`, GLTFLoaderClass).then(() => CATALOG[id].hab ? this.loadHab(id, `assets/cars56/${id}_int.glb`, GLTFLoaderClass) : null).then(() => true, () => { this._hi.delete(id); return false; }));
    return this._hi.get(id);
  }

  // LOD lointain (GLB décimé) pour les PNJ, si disponible
  farGeometry(id, suffix = '_far') {
    const key = id + '#' + suffix;
    if (this.geomCache.has(key)) return this.geomCache.get(key);
    const m = CATALOG[id];
    const fid = (m.glbId || id) + suffix;
    let g = this.glb?.has(fid) ? this.glbGeometry(fid, m) : null;
    // poids lourds procéduraux : LOD lointain avec roues simplifiées (la roue Blender pèse lourd ×10 essieux)
    if (!g && !m.glbId && !this.glb?.has(id)) {
      if (m.kind === 'box' || m.kind === 'tow') g = this.boxTruckGeometry(m, false, true);
      else if (m.kind === 'bus') g = this.busGeometry(m, false, true);
      else if (m.kind === 'semi') g = this.semiGeometry(m, false, true);
    }
    this.geomCache.set(key, g);
    return g;
  }

  // halos lumineux (petites nappes additives) posés sur les optiques d'un véhicule construit à l'unité
  halos(group, li, genre) {
    const T = this.T;
    if (!this.haloMat) {
      const cv = document.createElement('canvas'); cv.width = cv.height = 64; const c = cv.getContext('2d'), g = c.createRadialGradient(32, 32, 1, 32, 32, 31);
      g.addColorStop(0, 'rgba(255,255,255,.95)'); g.addColorStop(0.25, 'rgba(255,255,255,.42)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(0, 0, 64, 64);
      const map = this.haloMap = new T.CanvasTexture(cv), m = (col, o) => new T.MeshBasicMaterial({ color: col, map, transparent: true, opacity: o, blending: T.AdditiveBlending, depthWrite: false, toneMapped: false });
      this.haloMat = { stop: m(0xff1408, 0.38), blink: m(0xff8c0a, 0.42) }; this.haloGeo = new T.PlaneGeometry(0.36, 0.24);
    }
    for (const [x, y, z, av] of haloPos(li, genre)) { const q = new T.Mesh(this.haloGeo, this.haloMat[genre === 'stop' ? 'stop' : 'blink']); q.position.set(-z, y, x); if (!av) q.rotation.y = Math.PI; q.renderOrder = 2; group.add(q); }
  }

  // ---------- instanciation d'un véhicule -------------------------------
  build(id, { color, dirt = 0, forPlayer = false, joueur = false } = {}) {
    const T = this.T;
    if (forPlayer && this.glb?.has(id + '_hi')) id += '_hi';
    const m = CATALOG[id];
    const src = (forPlayer && this.bodyGeometry(id)) || this.geometry(id);
    const geom = forPlayer ? src.clone() : src;
    const ud = src.userData;
    const liv = color && typeof color === 'object' ? color.liv : m.livs && m.livP === 1 ? m.livs[0] : -1;   // v58 : livrée (utilitaires, camions)
    const deco = m.deco && (color == null || typeof color === 'object');   // v91 : habillage, ou caisse unie si une couleur est demandée
    if (typeof color === 'object') color = m.cols[0];
    if (geom !== src) for (const a of ['aLc', 'aLa', 'aLb']) geom.deleteAttribute(a);
    const paintMat = m.livZone && this.livrees && liv >= 0 ? this.livrees.peinture(m.livZone, liv, color ?? m.cols[0]) : this.paint(deco ? 0xdddddd : color ?? m.cols[0], forPlayer ? 0 : dirt, deco);
    // v45 : habitacle visible à travers les vitres de la voiture du joueur
    const lamps = this.lampInfo(id);
    const inside = forPlayer && (id === 'lutece' || id.endsWith('_hi'));
    if (inside && lamps && !this.glassHero) { this.glassHero = this.glassMat.clone(); Object.assign(this.glassHero, { transparent: true, opacity: 0.66, side: T.FrontSide, depthWrite: false }); }
    if (inside && m.hab && this.glassHero && !this.glassHab) { this.glassHab = this.glassHero.clone(); this.glassHab.opacity = 0.42; }   // v64 : habitacle détaillé, vitres plus claires
    const mats = [paintMat, inside && m.hab && this.glassHab ? this.glassHab : inside && lamps ? this.glassHero : this.glassMat, this.matteMat, this.brightMat, this.lensFMat, this.lensRMat];
    const mesh = new T.Mesh(geom, mats);
    mesh.castShadow = true;
    mesh.userData.ud = ud;
    const group = new T.Group();
    const farG = forPlayer ? null : this.farGeometry(id);
    if (farG) { // bascule automatique par distance à la caméra
      const lod = new T.LOD();
      lod.addLevel(mesh, 0);
      const far = new T.Mesh(farG, mats);
      far.rotation.y = -Math.PI / 2;
      lod.addLevel(far, 34);
      group.add(lod);
    } else group.add(mesh);

    if (inside && m.hab) { const h = this.habitacle(id.replace(/_hi$/, '')); if (h) { h.rotation.y = -Math.PI / 2; group.add(h); } }

    // plaques
    const perso = joueur && this.plaque;                           // v57 : plaque choisie dans le menu
    const plate = perso ? { mat: ud.moto ? this.plaque.mo : this.plaque.ar, text: this.plaque.texte } : ud.moto ? this.plates.getMoto() : this.plates.get(false, forPlayer || isLocal(id, m));
    const rearPlate = new T.Mesh(this.plateGeom, plate.mat);
    // plaque arrière sur le hayon (Clio 3…) ou sur le bouclier selon le modèle
    rearPlate.position.set(0, m.plateR ?? (m.plateHigh ? ud.H * 0.37 : ud.yBot + 0.26), m.plateXR ? -m.plateXR : -ud.L / 2 - 0.02);
    rearPlate.rotation.y = Math.PI;
    if (ud.moto) { rearPlate.scale.set(.21 / .52, .13 / .11, 1); rearPlate.position.set(0, m.plateR ?? ud.wr + 0.35, m.plateX ?? -ud.L / 2 - 0.02); }
    group.add(rearPlate);
    if (!ud.moto) {
      const frontPlate = new T.Mesh(this.plateGeom, perso ? this.plaque.av : plate.mat);
      frontPlate.position.set(0, m.plateF ?? ud.yBot + 0.22, m.plateXF ?? ud.L / 2 + 0.02);
      group.add(frontPlate);
    }

    // feux stop (superposition brillante au freinage)
    const brakeG = new T.PlaneGeometry(ud.moto ? 0.14 : 0.3, 0.09);
    const brake = new T.Group();
    let brakeMat = null;
    if (lamps) { brakeMat = optique(this.glowBrake.clone(), ...STOP_ON); Object.assign(brakeMat, { toneMapped: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }); const q = new T.Mesh(lamps.stop, brakeMat); q.rotation.y = -Math.PI / 2; brake.add(q); this.halos(brake, lamps, 'stop'); }
    else for (const side of ud.moto ? [0] : [-1, 1]) {
      const q = new T.Mesh(brakeG, this.glowBrake);
      q.position.set(side * (ud.W / 2 - 0.42), m.brakeY ?? ud.H * (m.prof ? m.prof.tailH - 0.09 : 0.35), -ud.L / 2 - 0.03);
      q.rotation.y = Math.PI;
      brake.add(q);
    }
    brake.visible = false;
    group.add(brake);
    // v58 : clignotants gauche / droite sur les optiques
    const blinkers = [new T.Group(), new T.Group()];
    if (lamps) {
      if (!this.blinkMat) this.blinkMat = optique(new T.MeshBasicMaterial({ color: 0xff9a10, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }), ...CLIGNO_ON);
      const uSeq = lamps.seq ? { value: 1 } : null, bm = uSeq ? defile(optique(new T.MeshBasicMaterial({ color: 0xff9a10, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }), ...CLIGNO_ON), uSeq) : this.blinkMat; blinkers.uSeq = uSeq;
      [lamps.blinkL, lamps.blinkR].forEach((g, i) => { const q = new T.Mesh(g, bm); q.rotation.y = -Math.PI / 2; blinkers[i].add(q); this.halos(blinkers[i], lamps, i ? 'R' : 'L'); });
    }
    for (const q of blinkers) { q.visible = false; group.add(q); }
    const glows = new T.Group(); // compat (les lentilles émissives font le travail)
    glows.visible = false;
    group.add(glows);

    let beacon = null;
    if (m.kind === 'tow' || m.municipal) {
      beacon = new T.Mesh(new T.BoxGeometry(0.18, 0.1, 0.18), this.glowOrange);
      beacon.position.set(0, ud.H + 0.08, ud.L * 0.17);
      group.add(beacon);
    }

    // roues séparées (joueur : braquage + rotation visibles)
    let wheels = null;
    const glbTpl = this.glb?.get(m.glbId || id);
    if (forPlayer && glbTpl?.wheels?.length >= 2) {
      // roues du modèle Blender : wrapper (braquage/rotation) + mesh orienté
      wheels = [];
      const tireM = new T.MeshStandardMaterial({ color: 0x141619, roughness: 0.92 });
      const sorted = [...glbTpl.wheels].sort((a, b) => b.center.x - a.center.x);
      for (const w of sorted) {
        const wrap = new T.Group();
        const wm = new T.Mesh(w.geom, [w.geom.getAttribute('uv') && this.matieres?.get('pneu') || tireM, this.brightMat]);
        wm.rotation.y = -Math.PI / 2; // axe de roue (z) → X du groupe
        wm.castShadow = true;
        wrap.add(wm);
        wrap.position.set(-w.center.z, w.center.y, w.center.x);
        wheels.push(wrap);
        group.add(wrap);
      }
    } else if (forPlayer && !ud.moto) {
      wheels = [];
      const tireG = tireGeometry(T, ud.wr);
      const rimG = this.rim(ud.wr, !!m.sport, m.spokes);
      const tireM = new T.MeshStandardMaterial({ color: 0x141619, roughness: 0.92 });
      const rimM = m.sport
        ? new T.MeshStandardMaterial({ color: 0x2b2e33, roughness: 0.4, metalness: 0.7 })
        : this.brightMat;
      for (const ax of [ud.fx, ud.rx]) {
        for (const side of [-1, 1]) {
          const w = new T.Group();
          const t = new T.Mesh(tireG, tireM);
          const r = new T.Mesh(rimG, rimM);
          r.position.x = side * 0.055;
          t.castShadow = r.castShadow = true;
          w.add(t, r);
          w.position.set(side * (ud.W / 2 - 0.10), ud.wr * 0.95, ax);
          wheels.push(w);
          group.add(w);
        }
      }
    }

    mesh.rotation.y = -Math.PI / 2;
    return { group, mesh, spec: m, ud, brake, brakeMat, glows, blinkers: lamps ? blinkers : null, beacon, wheels, plateText: plate.text };
  }
}

// ============================================================
// Périph' Rush — relevé Look Around v28/v29 (nov. 2026) : tronçons reconstruits
// de la Porte d'Ivry à la Porte de Clichy (abscisses s de la piste, sens intérieur).
// Détail du relevé : docs/SURVEY-v28.md. Dans ces tronçons, la signalisation
// automatique est remplacée par les équipements relevés un par un et les
// bâtiments de premier rang sont modélisés avec des façades dédiées.
// Lacunes du relevé (laissées telles quelles) : 4250-4600 (couverture A6b),
// 10350-11450 (Balard, flouté), 13700-14650 (Auteuil), 17567-18300 (Maillot),
// 19850-20350 (Asnières nord).
// ============================================================

export const SECTORS = [[0, 35000]];
export const SECTOR = [0, 35000];
export const inSector = (s) => SECTORS.some(([a, b]) => s >= a && s < b);
const F = { wall: 'talus', screen: 'talus', veg: 'fourre' };   // talus couvert d'un fourré dense

// rive droite (côté Paris)
export const SIDE_R = [
  [3100, 3195, { wall: 'meuliere', crown: 'balustrade' }],
  [3195, 3255, { wall: 'meuliere', crown: 'balustrade', veg: 'arbustes' }],
  [3255, 3450, F],
  [3450, 3650, { wall: 'meuliere', veg: 'arbres' }],
  [3650, 3945, F],
  [3945, 4250, { wall: 'meuliere', crown: 'grille' }],
  [4600, 4783, F],
  [4783, 4860, { screen: 'grilleGrise' }],
  [4860, 5240, { screen: 'grilleNoire', veg: 'arbres' }],
  [5240, 5330, { screen: 'grilleBlanche', veg: 'arbres' }],
  [5330, 5430, { screen: 'beige' }],
  [5430, 5750, { screen: 'grilleGrise', veg: 'arbres' }],
  [5750, 6839, { screen: 'grilleNoire', veg: 'arbres' }],
  [6839, 7321, { wall: 'meuliere', crown: 'balustrade' }],
  [7383, 7480, { wall: 'pierre' }], [7480, 7620, { wall: 'beton', crown: 'grille' }],
  [7620, 7827, F],
  [7885, 8123, { wall: 'beton', crown: 'grille', veg: 'arbres' }],
  [8123, 8500, F],
  [8500, 8614, { wall: 'meuliere', crown: 'balustrade' }],
  [9020, 9710, { wall: 'meuliere', crown: 'balustrade', veg: 'arbres' }],
  [9710, 10350, { screen: 'grilleVerte' }],
  [11450, 11950, { screen: 'grilleVerte' }],
  [11950, 12153, { screen: 'beige', veg: 'platanes' }],
  [12153, 12360, { wall: 'dalles', crown: 'grille', veg: 'arbres' }],
  [12554, 12701, { wall: 'dalles', crown: 'grille' }],
  [12804, 12972, { wall: 'beton', crown: 'grille' }],
  [13554, 13700, { wall: 'beton' }],
  [14650, 14738, { wall: 'dalles', crown: 'grille', veg: 'bois' }],
  [15312, 15450, F], [15450, 15578, { wall: 'dalles', veg: 'bois' }],
  [15644, 15815, { wall: 'beton' }],
  [16104, 16300, { screen: 'grilleNoire', veg: 'bois' }], [16300, 16522, { wall: 'dalles', veg: 'bois' }],
  [16742, 16947, { wall: 'beton', veg: 'bois' }],
  [17183, 17567, F],
  [18300, 18561, { wall: 'dalles', crown: 'grille' }], [18772, 19000, { wall: 'beige', crown: 'grille' }],
  [19307, 19465, F],
  [20350, 20438, F], [20534, 20900, { screen: 'grilleVerte', veg: 'arbres' }],
];
// rive extérieure (au-delà du TPC)
export const SIDE_G = [
  [3100, 3450, { wall: 'meuliere', crown: 'balustrade', veg: 'platanes' }],
  [3450, 4250, { wall: 'meuliere', crown: 'balustrade' }],
  [4600, 5250, { screen: 'muret', veg: 'peupliers' }], [5250, 6839, { screen: 'muret', veg: 'pins' }],
  [6839, 7321, { wall: 'meuliere', crown: 'balustrade' }],
  [7383, 7827, { wall: 'beton', veg: 'lierre' }],
  [7885, 8500, F],
  [9020, 9200, { screen: 'tole' }], [9200, 9710, { wall: 'meuliere' }],
  [9710, 10350, { screen: 'grilleVerte' }], [11450, 11950, { screen: 'grilleVerte' }],
  [12153, 12360, { wall: 'beton', crown: 'grille' }],
  [14650, 14738, { wall: 'dalles', crown: 'grille', veg: 'bois' }],
  [15312, 15578, F], [16104, 16522, F], [16742, 16947, F],
  [17183, 17567, { wall: 'dalles' }], [18300, 18561, { wall: 'beton' }], [18772, 19000, { wall: 'beton' }],
  [19307, 19465, F], [20534, 20900, { screen: 'muret', veg: 'platanes' }],
];
export const MEDIAN_WIDE = [[5470, 5750], [12554, 12701], [20560, 20700]];
export const LAMPS = [[7650, 8200, 'edgeY'], [11450, 11950, 'medY'], [18835, 18990, 'edgeY'], [19310, 19462, 'edgeY'], [20046, 20150, 'edgeY'], [22080, 22560, 'edgeY'], [26361, 27165, 'edgeY'], [27855, 28700, 'edgeY']];

const P = (name) => ({ kind: 'porte', name });
const A10 = { kind: 'blue', text: 'BORDEAUX-NANTES', ref: 'A 10' };
const LYON = { kind: 'blue', text: 'LYON-ÉVRY' };
const ORLY = { kind: 'blue', text: 'ORLY-RUNGIS', plane: true };
const A13 = { kind: 'green', text: 'ROUEN', ref: 'A 13' };
const VERS = { kind: 'vers', ref: 'A 14-A 15-A 1' };
const CDG = { kind: 'green', text: 'CH. DE GAULLE', plane: true };
const BCDG = { kind: 'blue', text: 'CH. DE GAULLE', plane: true };
const D = (ref, dist, arrow = false) => ({ kind: 'ref', ref, dist, arrow });

// équipements relevés (at = position latérale en largeurs de voie depuis le TPC ; 'R' = au-dessus de la sortie)
export const FEATURES = [
  // ---- v40 : Porte Dorée → Gentilly, relu sur Street View (sept./oct. 2026) et calé sur la BD TOPO ----
  { type: 'limit', s: 226 }, { type: 'sos', s: 300 }, { type: 'rg', s: 398, vmsAt: 1.2, panels: [] }, { type: 'sos', s: 655 }, { type: 'limit', s: 640 },
  { type: 'rg', s: 805, panels: [{ at: 2.3, lines: [D('A 4', '700 m'), { kind: 'blue', text: 'TROYES', ref: 'A 5' }, { kind: 'blue', text: 'METZ-NANCY' }, { kind: 'blue', text: 'MARNE-LA-VALLÉE' }, { kind: 'blue', text: 'CRÉTEIL' }] }, { at: 3.6, lines: [D(null, '600 m'), { kind: 'green', text: 'PARIS-CENTRE' }, P('Porte de Bercy')] }] },
  { type: 'rg', s: 1058, panels: [{ at: .7, lines: [{ kind: 'vers', ref: 'A 6 (A 10)' }, { kind: 'green', text: 'ORLY', plane: true }] }, { at: 1.75, lines: [P("Quai d'Ivry")] }, { at: 2.75, lines: [D('A 4', '400 m'), { kind: 'blue', text: 'TROYES', ref: 'A 5' }, { kind: 'blue', text: 'METZ-NANCY' }, { kind: 'blue', text: 'MARNE-LA-VALLÉE' }, { kind: 'blue', text: 'CRÉTEIL' }] }, { at: 3.85, lines: [D(null, '300 m'), { kind: 'green', text: 'PARIS-CENTRE' }, P('Porte de Bercy')] }] },
  { type: 'sosDist', s: 1346, dist: '100 m' }, { type: 'rg', s: 1385, cantR: true, panels: [{ at: 'R', lines: [D(null, null, true), { kind: 'green', text: 'PARIS-CENTRE' }, P('Porte de Bercy')] }] },
  { type: 'rg', s: 1476, cantR: true, panels: [{ at: 'R', lines: [D('A 4', null, true), { kind: 'blue', text: 'TROYES', ref: 'A 5' }, { kind: 'blue', text: 'METZ-NANCY' }, { kind: 'blue', text: 'MARNE-LA-VALLÉE' }, { kind: 'blue', text: 'CRÉTEIL' }] }] },
  { type: 'noStop', s: 1690 }, { type: 'rg', s: 1916, cantR: true, panels: [{ at: 'R', lines: [D('D 19', null, true), P("Quai d'Ivry")] }] }, { type: 'danger', s: 2128 }, { type: 'rg', s: 2150, vmsAt: 2.2, panels: [] }, { type: 'limit', s: 2222 }, { type: 'sos', s: 2520 },
  { type: 'rg', s: 2735, cantR: true, panels: [{ at: 'R', lines: [D(null, '200 m'), P("Porte d'Ivry")] }] }, { type: 'limit', s: 2896 }, { type: 'rg', s: 2930, cantR: true, panels: [{ at: 'R', lines: [D(null, null, true), P("Porte d'Ivry")] }] },
  { type: 'danger', s: 3150 }, { type: 'obridge', s: 3237, len: 32, parapet: 'balustrade' },                                                  // avenue de la Porte d'Ivry
  { type: 'rg', s: 3462, vmsAt: 1.0, panels: [{ at: 3.45, lines: [D('D 7', '300 m'), P("Porte d'Italie")] }] }, { type: 'limit', s: 3456 }, { type: 'sos', s: 3524 }, { type: 'cctv', s: 3530 },
  { type: 'rg', s: 3690, vmsAt: .9, panels: [{ at: 2.35, lines: [D('A 6b', null), A10, LYON, ORLY] }, { at: 'R', lines: [D('D 7', '100 m'), P("Porte d'Italie")] }] },
  { type: 'obridge', s: 3757, len: 26, parapet: 'balustrade', piers: 'round' },                                                              // avenue de la Porte de Choisy
  { type: 'rg', s: 3792, cantR: true, panels: [{ at: 'R', lines: [D('D 7', null, true), P("Porte d'Italie")] }] },
  { type: 'obridge', s: 3962, len: 11, parapet: 'rail', dark: 1 },                                                                           // bretelle
  { type: 'rg', s: 4024, panels: [{ at: .95, lines: [{ kind: 'vers', ref: 'A 6a' }, { kind: 'green', text: 'ROUEN', ref: 'A 13' }, P('Porte de Gentilly'), P("Porte d'Orléans")] }, { at: 'R', lines: [D('A 6b', null), A10, LYON, ORLY] }] }, { type: 'noStop', s: 4030 }, { type: 'sos', s: 4146 },
  { type: 'obridge', s: 4220, len: 22, parapet: 'balustrade' }, { type: 'obridge', s: 4268, len: 46, parapet: 'balustrade' },                  // avenue de la Porte d'Italie
  { type: 'limit', s: 4575 }, { type: 'noStop', s: 4688 },
  { type: 'rg', s: 4768, style: 'beige', vmsAt: 1.0, panels: [{ at: 'R', lines: [D('D 920', '600 m'), P('Porte de Gentilly'), P("Porte d'Orléans")] }] }, { type: 'sosDist', s: 4880, dist: '200 m' },
  { type: 'rg', s: 5070, cant: true, panels: [{ at: 0.8, lines: [D('A 6a', '600 m'), A10, LYON, ORLY] }, { at: 2.5, lines: [D('D 920', '300 m'), P('Porte de Gentilly'), P("Porte d'Orléans")] }] },
  { type: 'sos', s: 5130 }, { type: 'noStop', s: 5250 }, { type: 'presign', s: 5292, lines: [D('D 920', null, true), P('Porte de Gentilly'), P("Porte d'Orléans")] },
  { type: 'rg', s: 5462, cant: true, panels: [{ at: 0.75, lines: [{ kind: 'green', text: 'ROUEN', ref: 'A 13' }, P('Porte de Châtillon'), P('Porte de Montrouge')] }, { at: 2.35, lines: [D('A 6a', null), A10, LYON, ORLY, { kind: 'down', n: 1 }] }] },
  { type: 'sos', s: 5600 }, { type: 'noStop', s: 5642 }, { type: 'rg', s: 5790, cantR: true, panels: [{ at: 'R', lines: [D('A 6a', null), A10, LYON, ORLY, { kind: 'down', n: 2 }] }] }, { type: 'obridge', s: 6088, len: 9, parapet: 'cage' },   // passerelle plantée de Gentilly
  // ---- Gentilly → Orléans → Châtillon ----
  { type: 'textPanel', s: 5810, lines: ['ALLUMEZ VOS', 'CODES'] },
  // v30 : positions et textes relus sur Street View (sept. 2026), ponts calés sur la BD TOPO
  { type: 'obridge', s: 6319, len: 3.4, parapet: 'rail', slim: true },                 // passerelle de la Porte de Gentilly
  { type: 'bridgeSign', s: 6317.1, cols: [{ lines: [A13, P('PÉRIPHÉRIQUE')], left: true }, { lines: [D('N 20', '400 m'), P("Porte d'Orléans")], right: true }] },
  { type: 'rg', s: 6656, panels: [{ at: 1.0, lines: [A13, P('PÉRIPHÉRIQUE')] }, { at: 2.9, lines: [D('D 920', null), P("Porte d'Orléans")] }] },
  { type: 'sos', s: 6476 },
  { type: 'rg', s: 6880, vmsAt: 1.0, panels: [{ at: 'R', lines: [D('D 906', '800 m'), P('Porte de Châtillon'), P('Porte de Montrouge')] }] },
  { type: 'limit', s: 6874 }, { type: 'limit', s: 6876, median: true },
  { type: 'sosDist', s: 6945, dist: '200 m' }, { type: 'noStop', s: 7050 },
  { type: 'rg', s: 7296, panels: [{ at: 'R', lines: [D('D 906', '400 m'), P('Porte de Châtillon'), P('Porte de Montrouge')] }] },
  { type: 'limit', s: 7240 }, { type: 'limit', s: 7302, median: true },
  { type: 'sos', s: 7450 },
  { type: 'presign', s: 7600, lines: [D('D 906', null, true), P('Porte de Châtillon'), P('Porte de Montrouge')] },
  { type: 'danger', s: 8060 }, { type: 'sos', s: 8130 },
  { type: 'limit', s: 8165 }, { type: 'limit', s: 8166, median: true },
  { type: 'rg', s: 8290, vmsAt: 1.3, panels: [{ at: 2.75, lines: [D(null, '400 m'), P('Porte Brancion'), P('Porte de Vanves')] }] },
  { type: 'obridge', s: 8302, len: 16, parapet: 'rail' },                             // pont de l'avenue Georges-Lafenestre
  // ---- Vanves, Plaine, Versailles ----
  { type: 'rg', s: 8550, style: 'beige', vmsAt: 1.2, panels: [{ at: 'R', lines: [P('Porte Brancion'), P('Porte de Vanves')] }] },
  { type: 'limit', s: 8556 }, { type: 'sos', s: 8590 }, { type: 'noStop', s: 8570 },
  { type: 'tunnelSign', s: 8585, name: 'Vanves', dist: '420 m' },
  { type: 'rg', s: 8606, panels: [
    { at: 0.6, lines: [P('Porte de Sèvres')] },
    { at: 1.9, lines: [D(null, '500 m'), P('Porte de la Plaine'), P('Porte de Versailles')] },
    { at: 'R', lines: [D(null, null, true), P('Porte Brancion'), P('Porte de Vanves')] }] },
  { type: 'sos', s: 9030 },
  { type: 'rg', s: 9078, panels: [{ at: 'R', lines: [D(null, null, true), P('Porte de la Plaine'), P('Porte de Versailles')] }] },
  { type: 'noStop', s: 9160 },
  { type: 'radarSign', s: 9250 },
  { type: 'rg', s: 9450, vmsAt: 1.2, panels: [] },
  { type: 'limit', s: 9452 }, { type: 'limit', s: 9454, median: true },
  { type: 'eqGantry', s: 9650 },
  { type: 'presign', s: 10088, lines: [D(null, '600 m'), P('Porte de Sèvres')] },
  { type: 'sos', s: 10210 },
  { type: 'rg', s: 11160, vmsAt: undefined, panels: [{ at: 0.6, lines: [A13] }, { at: 1.75, lines: [{ kind: 'green', text: 'PARIS-CENTRE' }, P('Porte de Saint-Cloud')] }, { at: 'R', lines: [D(null, '100 m'), { kind: 'green', text: 'BORDEAUX-NANTES', ref: 'A 10' }, P("Quai d'Issy"), P('Pont du Garigliano')] }] },
  { type: 'limit', s: 11164 },
  // ---- viaduc de Seine, Saint-Cloud, Molitor, Parc des Princes ----
  { type: 'sos', s: 11700 },
  { type: 'rg', s: 11990, vmsAt: 1.2, panels: [] },
  { type: 'presign', s: 12066, lines: [{ kind: 'green', text: 'PARIS-CENTRE' }, P('Porte de Saint-Cloud')] },
  { type: 'hov', s: 12330 },
  { type: 'bridgeSign', s: 12359.4, cols: [{ lines: [A13], far: true }, { lines: [P("Porte d'Auteuil"), P('Porte Molitor')], left: true }, { lines: [D('D 910', '100 m'), { kind: 'green', text: 'BOULOGNE' }], right: true }] },
  { type: 'bridgeSign', s: 12700.4, cols: [{ lines: [D(null, '700 m'), P("Porte d'Auteuil"), P('Porte Molitor')], right: true }] },
  { type: 'rg', s: 12627, vmsAt: 1.6, panels: [] }, { type: 'obridge', s: 12636, len: 4, parapet: 'rail', slim: true },   // passerelle de la Porte de Saint-Cloud
  { type: 'limit', s: 12830 }, { type: 'limit', s: 12832, median: true },
  { type: 'rg', s: 12900, vmsAt: 1.2, panels: [] },
  { type: 'bridgeSign', s: 12971.4, cols: [{ lines: [P('Porte de Passy')], far: true }, { lines: [D('A 13', '300 m'), { kind: 'blue', text: 'ROUEN' }, { kind: 'blue', text: 'ST-QUENTIN-EN-Y.' }, { kind: 'blue', text: 'VERSAILLES' }], left: true }, { lines: [D(null, '400 m'), P("Porte d'Auteuil"), P('Porte Molitor')], right: true }] },
  { type: 'noStop', s: 13565 }, { type: 'sos', s: 13570 },
  { type: 'rg', s: 13605, panels: [
    { at: 0.7, lines: [VERS, CDG] },
    { at: 2.0, lines: [P('Porte de Passy')] },
    { at: 'R', lines: [D('A 13', null, true), { kind: 'blue', text: 'ROUEN' }, { kind: 'blue', text: 'ST-QUENTIN-EN-Y.' }, { kind: 'blue', text: 'VERSAILLES' }] }] },
  // ---- bois de Boulogne : Passy, Muette, Dauphine, approche Maillot ----
  { type: 'obridge', s: 14014, len: 13, parapet: 'rail' },                            // bretelle de l'A 13 franchissant le périphérique
  { type: 'limit', s: 14085 }, { type: 'noStop', s: 14130 }, { type: 'sos', s: 14136 },
  { type: 'rg', s: 14690, vmsAt: 1.1, panels: [{ at: 'R', lines: [D(null, '400 m'), P('Porte de Passy')] }] },
  { type: 'tunnelSign', s: 14696, name: 'Lac Supérieur', dist: '580 m' },
  { type: 'rg', s: 15436, panels: [{ at: 'R', lines: [D(null, '300 m'), P('Porte de la Muette')] }] },
  { type: 'rg', s: 15528, panels: [{ at: 2.3, lines: [P('Porte Dauphine')] }, { at: 'R', lines: [P('Porte de la Muette'), D(null, '150 m')] }] },
  { type: 'noStop', s: 15346 },
  { type: 'radarSign', s: 15705 },
  { type: 'danger', s: 16130 },
  { type: 'rg', s: 16300, vmsAt: 0.9, panels: [
    { at: 2.5, lines: [VERS, CDG, { kind: 'green', text: 'LA DÉFENSE' }, P('Porte Maillot')] },
    { at: 'R', lines: [P('Porte Dauphine')] }] },
  { type: 'limit', s: 16304, median: true },
  { type: 'rg', s: 16792, panels: [{ at: 'R', lines: [D(null, null, true), P('Porte Dauphine')] }] },
  { type: 'limit', s: 16830 }, { type: 'noStop', s: 16860 },
  // ---- v31 : Maillot, Champerret, Asnières, Clichy, Saint-Ouen — relevé Street View (juin/sept. 2026) ----
  { type: 'limit', s: 17330 }, { type: 'limit', s: 17318, median: true },
  { type: 'rg', s: 17425, panels: [
    { at: 0.7, lines: [{ kind: 'vers', ref: 'A 1' }, CDG] }, { at: 2.0, lines: [P('Porte de Champerret')] },
    { at: 'R', lines: [D('N 13', null), { kind: 'green', text: 'ROUEN (péage)', ref: 'A 14' }, { kind: 'green', text: 'CERGY-PONTOISE', ref: 'A 15' }, { kind: 'green', text: 'LA DÉFENSE' }, P('Porte Maillot'), { kind: 'down', n: 1 }] }] },
  { type: 'noStop', s: 17490 }, { type: 'limit', s: 17552, median: true },
  { type: 'rg', s: 17556, cant: true, panels: [{ at: 'R', lines: [D('N 13', null), { kind: 'green', text: 'ROUEN (péage)', ref: 'A 14' }, { kind: 'green', text: 'CERGY-PONTOISE', ref: 'A 15' }, { kind: 'green', text: 'LA DÉFENSE' }, { kind: 'down', n: 2 }] }] },
  { type: 'danger', s: 17728 }, { type: 'noStop', s: 17868 }, { type: 'sos', s: 18062 },
  { type: 'obridge', s: 18345, len: 34, parapet: 'rail' },                            // avenue de la Porte des Ternes
  { type: 'bridgeSign', s: 18327.3, top: true, cols: [{ lines: [D('D 908', '500 m'), P('Porte de Champerret')], right: true }] },
  { type: 'limit', s: 18402, median: true }, { type: 'obridge', s: 18425, len: 24, parapet: 'rail' },   // boulevard d'Aurelle-de-Paladines
  { type: 'bridgeSign', s: 18560.4, cols: [{ lines: [P("Porte d'Asnières")], left: true }, { lines: [D('D 908', '250 m'), P('Porte de Champerret')], right: true }] },
  { type: 'noStop', s: 18786 }, { type: 'limit', s: 18792 },
  { type: 'rg', s: 18908, vmsAt: 1.0, panels: [] }, { type: 'radarSign', s: 18902 }, { type: 'limit', s: 18912 }, { type: 'limit', s: 18913, median: true },
  { type: 'board', s: 18938, lines: [{ kind: 'blue', text: 'P  PORTE DE CHAMPERRET' }, { kind: 'blue', text: '24h/24' }] },
  { type: 'rg', s: 19362, vmsAt: 1.3, panels: [{ at: 'R', lines: [D('D 909', '500 m'), P("Porte d'Asnières")] }] },
  { type: 'noStop', s: 19396 }, { type: 'limit', s: 19424 },
  { type: 'tourist', s: 19458, title: 'Parc Astérix', sub: 'Direction LILLE', picto: 'coaster' },
  { type: 'rg', s: 20026, cant: true, panels: [{ at: 'R', lines: [D('D 909', null, true), P("Porte d'Asnières")] }] },
  { type: 'obridge', s: 20182, len: 46, parapet: 'rail' },                            // avenue de la Porte d'Asnières
  { type: 'bridgeSign', s: 20158.4, top: true, cols: [{ lines: [D('D 911', '600 m'), P('Porte de Clichy')], right: true }] },
  { type: 'danger', s: 20285 }, { type: 'noStop', s: 20325 }, { type: 'limit', s: 20425 },
  { type: 'obridge', s: 20486, len: 96, parapet: 'rail' },                            // faisceau ferré de Saint-Lazare
  { type: 'rg', s: 20688, style: 'beige', panels: [{ at: 1.8, lines: [P('Porte de Saint-Ouen')] }, { at: 'R', lines: [D('D 911', '100 m'), P('Porte de Clichy')] }] },
  { type: 'noStop', s: 20728 },
  { type: 'rg', s: 20768, cant: true, panels: [{ at: 'R', lines: [D(null, null, true), P('Porte de Clichy')] }] },
  { type: 'sos', s: 21002 }, { type: 'limit', s: 21192 }, { type: 'limit', s: 21302, median: true },
  { type: 'sosDist', s: 21236, dist: '200 m' }, { type: 'sos', s: 21432 },
  { type: 'rg', s: 21468, vmsAt: 1.0, panels: [{ at: 'R', lines: [D('D 111', '600 m'), P('Porte de Saint-Ouen')] }] }, { type: 'fuelSign', s: 21470, dist: '600 m' },
  { type: 'rg', s: 22008, cant: true, panels: [{ at: 'R', lines: [D('D 111', null, true), P('Porte de Saint-Ouen')] }] }, { type: 'fuelSign', s: 22010, dist: '' },
  { type: 'noStop', s: 22130 }, { type: 'sos', s: 22652 }, { type: 'limit', s: 22872 }, { type: 'limit', s: 22874, median: true },
  // ---- v32 : Montmartre, Clignancourt, la Chapelle, approche d'Aubervilliers — relevé Street View (juin/sept. 2026) ----
  { type: 'sos', s: 22928 }, { type: 'noStop', s: 23236 },
  { type: 'rg', s: 23250, vmsAt: 1.0, panels: [{ at: 2.35, lines: [{ kind: 'vers', ref: 'A 1' }, CDG] }, { at: 3.4, lines: [D('N 14', '100 m'), { kind: 'vers', ref: 'A 15' }, { kind: 'green', text: 'CERGY-PONTOISE' }, P('Porte de Clignancourt')] }] },
  { type: 'rg', s: 23358, cant: true, panels: [{ at: 'R', lines: [D('N 14', null, true), P('Porte de Clignancourt')] }] },
  { type: 'limit', s: 23412 }, { type: 'sos', s: 23484 }, { type: 'limit', s: 23600, median: true },
  { type: 'sos', s: 23922 }, { type: 'rg', s: 23935, cant: true, panels: [{ at: 'R', lines: [D('A 1', '500 m'), { kind: 'blue', text: 'ST-DENIS' }, BCDG, { kind: 'blue', text: 'LILLE-BRUXELLES' }, P('Porte de la Chapelle')] }] },
  { type: 'rg', s: 24118, vmsAt: 0.95, panels: [{ at: 2.35, lines: [{ kind: 'vers', ref: 'A 3-A 4-A 6' }, { kind: 'green', text: 'ORLY', plane: true }, P("Porte d'Aubervilliers")] }, { at: 'R', lines: [D('A 1', '400 m'), { kind: 'blue', text: 'LILLE' }, BCDG, { kind: 'blue', text: 'ST-DENIS' }, P('Porte de la Chapelle')] }] }, { type: 'fuelSign', s: 24120, dist: '400 m' },
  { type: 'rg', s: 24432, cant: true, panels: [{ at: 'R', lines: [D('A 1', null, true), { kind: 'blue', text: 'LILLE' }, BCDG, { kind: 'blue', text: 'ST-DENIS' }, P('Porte de la Chapelle')] }] }, { type: 'limit', s: 24440 },
  { type: 'hov', s: 24752 }, { type: 'rg', s: 24818, cant: true, panels: [{ at: 'R', lines: [D('N 301', '400 m'), P("Porte d'Aubervilliers")] }] },
  { type: 'noStop', s: 24905 }, { type: 'limit', s: 24960, median: true },
  { type: 'rg', s: 25128, panels: [{ at: 0.6, lines: [{ kind: 'vers', ref: 'A 3-A 4-A 6' }, { kind: 'green', text: 'ORLY', plane: true }] }, { at: 2.4, lines: [P('Porte de la Villette')] }, { at: 'R', lines: [D('N 301', '150 m'), P("Porte d'Aubervilliers"), { kind: 'down', n: 2 }] }] },
  { type: 'rg', s: 25238, cant: true, panels: [{ at: 'R', lines: [D('N 301', null), P("Porte d'Aubervilliers"), { kind: 'down', n: 1 }] }] },
  { type: 'limit', s: 25290 }, { type: 'limit', s: 25318, median: true }, { type: 'noStop', s: 25672 },
  // ---- v33 : approche et Porte de la Villette, canal de l'Ourcq — relevé Street View (juin/sept. 2026) ----
  { type: 'rg', s: 25806, vmsAt: 1.6, panels: [{ at: 'R', lines: [D('N 2', '500 m'), P('Porte de la Villette')] }] }, { type: 'fuelSign', s: 25808, dist: '500 m' },
  { type: 'danger', s: 25882 }, { type: 'sos', s: 25903 },
  { type: 'rg', s: 26078, panels: [{ at: 1.0, lines: [P('Porte de Pantin')] }, { at: 'R', lines: [D('N 2', '200 m'), P('Porte de la Villette')] }] },
  { type: 'limit', s: 26118 }, { type: 'limit', s: 26111, median: true },
  { type: 'rg', s: 26250, cantR: true, panels: [{ at: 'R', lines: [D('N 2', null, true), P('Porte de la Villette')] }] }, { type: 'fuelSign', s: 26251, dist: '' },
  { type: 'limit', s: 26345 }, { type: 'sos', s: 26422 }, { type: 'sosDist', s: 26440, dist: '100 m' }, { type: 'sos', s: 26880 }, { type: 'danger', s: 26985 },
  { type: 'limit', s: 27085, median: true }, { type: 'limit', s: 27122 }, { type: 'sos', s: 27414 },
  { type: 'board', s: 27432, lines: [D('N 3', '600 m'), P('Porte de Pantin')] },
  { type: 'rg', s: 27722, vmsAt: .12, panels: [{ at: 2.3, lines: [P('Porte du Pré-Saint-Gervais')] }, { at: 'R', lines: [D('N 3', '250 m'), P('Porte de Pantin')] }] }, { type: 'noStop', s: 27724 },
  // ---- v34 : Pantin, Pré-Saint-Gervais, Lilas — relevé Street View (juin/sept. 2026) ----
  { type: 'noStop', s: 28046 }, { type: 'sos', s: 28914 }, { type: 'limit', s: 28560, median: true },
  { type: 'rg', s: 28938, panels: [{ at: 2.3, lines: [D(null, '500 m'), P('Porte des Lilas')] }, { at: 'R', lines: [D(null, '200 m'), P('Porte du Pré-Saint-Gervais')] }] },
  { type: 'rg', s: 29106, vmsAt: .9, panels: [{ at: 'R', lines: [D(null, null, true), P('Porte du Pré-Saint-Gervais')] }] },
  { type: 'rg', s: 29352, panels: [{ at: .9, lines: [{ kind: 'vers', ref: 'A 4-A 6' }, { kind: 'green', text: 'ORLY', plane: true }] }, { at: 2.1, lines: [{ kind: 'vers', ref: 'A 3' }, P('Porte de Bagnolet')] }, { at: 'R', lines: [D(null, '200 m'), P('Porte des Lilas')] }] },
  { type: 'rg', s: 29486, cantR: true, panels: [{ at: 'R', lines: [D(null, null, true), P('Porte des Lilas')] }] }, { type: 'noStop', s: 29516 }, { type: 'limit', s: 29566, median: true },
  { type: 'rg', s: 29690, vmsAt: 1.5, panels: [] }, { type: 'tunnelSign', s: 29778, name: 'Lilas', dist: '360 m' }, { type: 'radarSign', s: 29800 },
  { type: 'noStop', s: 30188 }, { type: 'rg', s: 30316, light: true, panels: [{ sig: true, at: 0.5 }, { sig: true, at: 1.5 }, { sig: true, at: 2.5 }, { sig: true, at: 3.5 }] },
  { type: 'limit', s: 30320 }, { type: 'sos', s: 30330 }, { type: 'tunnelSign', s: 30346, name: 'Fougères', dist: '320 m' }, { type: 'radarSign', s: 30360 }, { type: 'sos', s: 30732 },
  { type: 'rg', s: 30862, panels: [{ at: .9, lines: [{ kind: 'vers', ref: 'A 4-A 6' }, { kind: 'green', text: 'ORLY', plane: true }, P('Porte de Montreuil')] }, { at: 2.1, lines: [D('A 3', '250 m'), { kind: 'blue', text: 'LILLE' }, BCDG, { kind: 'blue', text: 'BOBIGNY' }] }, { at: 'R', lines: [D(null, '250 m'), P('Porte de Bagnolet')] }] },
  // ---- v35 : Bagnolet, Montreuil — relevé Street View (juin/sept. 2026) ----
  { type: 'rg', s: 31040, panels: [{ at: .9, lines: [{ kind: 'vers', ref: 'A 4-A 6' }, { kind: 'green', text: 'ORLY', plane: true }] }, { at: 2.0, lines: [P('Porte de Montreuil')] }, { at: 3.0, lines: [D('A 3', '200 m'), { kind: 'blue', text: 'LILLE' }, BCDG, { kind: 'blue', text: 'BOBIGNY' }] }, { at: 'R', lines: [D(null, null, true), P('Porte de Bagnolet')] }] },
  { type: 'rg', s: 31208, cantR: true, panels: [{ at: 'R', lines: [D('A 3', null, true), { kind: 'blue', text: 'LILLE' }, BCDG, { kind: 'blue', text: 'BOBIGNY' }] }] },
  { type: 'obridge', s: 31258, len: 32, parapet: 'rail' }, { type: 'obridge', s: 31326, len: 13, parapet: 'rail' },                          // avenue Ibsen, puis rampe de l'A 3
  { type: 'obridge', s: 31518, len: 9, parapet: 'rail', dark: 1, extL: 150, extR: 6 }, { type: 'obridge', s: 31546, len: 11, parapet: 'rail', dark: 1, extL: 130 }, { type: 'obridge', s: 31587, len: 26, parapet: 'rail', extL: 40 },   // rampes de l'échangeur et avenue Cartellier
  { type: 'limit', s: 31764, median: true }, { type: 'rg', s: 31882, cantR: true, panels: [{ at: 'R', lines: [D('N 302', '600 m'), P('Porte de Montreuil')] }] }, { type: 'rg', s: 31974, vmsAt: 1.4, panels: [] },
  { type: 'rg', s: 32226, panels: [{ at: .9, lines: [{ kind: 'vers', ref: 'A 4-A 6' }, { kind: 'green', text: 'ORLY', plane: true }] }, { at: 2.2, lines: [P('Porte de Vincennes')] }, { at: 'R', lines: [D('N 302', '200 m'), P('Porte de Montreuil')] }] },
  { type: 'obridge', s: 32273, len: 3.6, parapet: 'rail', slim: true },                                                                    // passerelle de la rue Lucien-Lambeau
  { type: 'rg', s: 32400, cantR: true, panels: [{ at: 'R', lines: [D('N 302', null, true), P('Porte de Montreuil')] }] }, { type: 'noStop', s: 32412 },
  { type: 'rg', s: 32590, panels: [{ at: 'R', lines: [D('D 120', '600 m'), P('Porte de Vincennes')] }] },
  { type: 'rg', s: 33062, panels: [{ at: 1.3, lines: [P('Porte Dorée')] }, { at: 'R', lines: [D('D 120', '200 m'), P('Porte de Vincennes')] }] }, { type: 'hov', s: 33110 },
  { type: 'obridge', s: 33242, len: 15, parapet: 'balustrade' }, { type: 'bridgeSign', s: 33234, top: true, cols: [{ lines: [D('D 120', null, true), P('Porte de Vincennes')], right: true }] }, { type: 'sos', s: 33200 }, { type: 'noStop', s: 33290 },
  // ---- v39 : Vincennes, Saint-Mandé, Porte Dorée — relevé Street View (août/oct. 2026) ----
  { type: 'limit', s: 33306 }, { type: 'danger', s: 33884 }, { type: 'limit', s: 33992 },
  { type: 'rg', s: 34122, vmsAt: 1.4, panels: [{ at: 'R', lines: [D(null, '600 m'), { ...P('Porte Dorée'), ban: 1 }] }] }, { type: 'noStop', s: 34126 },
  { type: 'rg', s: 34648, panels: [{ at: .9, lines: [{ kind: 'vers', ref: 'A 6 (A 10)' }, { kind: 'green', text: 'ORLY', plane: true }] }, { at: 2.2, lines: [{ kind: 'vers', ref: 'A 4' }, P('Porte de Bercy')] }, { at: 'R', lines: [D(null, '100 m'), { ...P('Porte Dorée'), ban: 1 }] }] },
  { type: 'rg', s: 34738, cantR: true, panels: [{ at: 'R', lines: [D(null, null, true), { ...P('Porte Dorée'), ban: 1 }] }] }, { type: 'noStop', s: 34726 }, { type: 'cctv', s: 34752, left: true }, { type: 'sos', s: 34880 },
];


// ============================================================
// Bâtiments de premier rang, un par un : [s, côté (1 = Paris, -1 = banlieue), recul d (m, de l'axe à la façade),
// longueur le long de la voie, profondeur, hauteur, façade, options]
// options : cyl (plan circulaire), tiers [[kLong, kProf, y0, h, façade?]] volumes superposés, y0
// ============================================================
export const BUILDINGS = [
  // Ivry → Italie → A6b
  [3152, 1, 27, 62, 20, 30, 'gBlue'], [3222, 1, 30, 46, 26, 9, 'beton', { tiers: [[1, 1, 9, 5, 'hall']] }],
  [3205, -1, 34, 72, 18, 28, 'gBlue'], [3472, 1, 40, 64, 14, 30, 'white50'], [3462, -1, 34, 52, 14, 25, 'brique30'],
  [3600, -1, 36, 60, 16, 20, 'bandW'], [3700, -1, 36, 80, 16, 21, 'gridW'], [3820, -1, 38, 60, 16, 26, 'gBlack'],
  [3995, 1, 26, 64, 16, 22, 'brique30'], [4085, 1, 28, 60, 16, 24, 'hbm'], [4015, -1, 44, 44, 18, 32, 'white50'], [4100, -1, 46, 60, 16, 22, 'gridW'],
  // Poterne des Peupliers, Charléty, Gentilly
  [4690, -1, 36, 84, 18, 22, 'gBronze'], [4818, 1, 23, 74, 22, 18, 'bandW', { round: true }],
  [4930, 1, 110, 2.2, 2.2, 46, 'beton', { tiers: [[4, 0.6, 46, 7, 'hall']] }], [4990, 1, 150, 2.2, 2.2, 46, 'beton', { tiers: [[4, 0.6, 46, 7, 'hall']] }],
  [4960, 1, 220, 2.2, 2.2, 46, 'beton', { tiers: [[4, 0.6, 46, 7, 'hall']] }], [5030, 1, 250, 2.2, 2.2, 46, 'beton', { tiers: [[4, 0.6, 46, 7, 'hall']] }],
  [5085, 1, 95, 42, 14, 26, 'hbm'], [5260, -1, 42, 64, 18, 28, 'gridW'], [5345, -1, 42, 56, 20, 20, 'gGreen'],
  [5565, 1, 30, 52, 14, 26, 'saumon'], [5632, 1, 46, 40, 18, 22, 'gBlue'], [5570, -1, 42, 64, 14, 24, 'haussmann'], [5650, -1, 44, 40, 12, 14, 'brique30'],
  [5720, 1, 42, 44, 16, 30, 'loggia'], [5830, 1, 46, 44, 14, 22, 'stripeRW'], [5900, 1, 50, 30, 14, 20, 'gGreen'],
  [5820, -1, 40, 50, 14, 22, 'brique30'], [5900, -1, 40, 40, 14, 26, 'hbmRose'],
  // église de Gentilly, passerelle, porte d'Orléans
  [6205, 1, 44, 44, 14, 27, 'redAllege'], [6292, 1, 24, 44, 16, 23, 'facets'], [6370, 1, 30, 40, 16, 22, 'gBlack'],
  [6300, -1, 52, 44, 18, 17, 'pierre', { tiers: [[0.18, 0.44, 17, 43, 'pierre'], [0.11, 0.26, 60, 9, 'pierre']] }],
  [6240, -1, 40, 40, 14, 20, 'hbmRose'], [6480, -1, 40, 40, 12, 13, 'brique30'], [6560, -1, 40, 60, 16, 20, 'bandW'], [6640, -1, 40, 50, 18, 20, 'gBlue', { round: true }],
  [6505, 1, 30, 26, 26, 28, 'relief', { cyl: true }], [6562, 1, 30, 28, 28, 26, 'bandW', { cyl: true }], [6625, 1, 34, 40, 14, 23, 'loggia'], [6700, 1, 40, 22, 22, 36, 'tour'],
  [6600, -1, 70, 60, 16, 20, 'gBlue'], [6880, -1, 44, 16, 16, 46, 'gridW', { tiers: [[0.9, 0.9, 46, 6, 'mesh']] }], [6950, -1, 44, 60, 16, 26, 'bandW'],
  // Montrouge, Châtillon
  [7060, -1, 40, 60, 14, 22, 'haussmann'], [7180, -1, 40, 60, 14, 22, 'hbmRose'], [7450, -1, 44, 50, 14, 28, 'white50'], [7520, -1, 46, 60, 16, 18, 'bandW'],
  [7520, 1, 46, 44, 14, 26, 'loggia'], [7560, 1, 60, 3, 3, 26, 'hbm'],
  [7640, 1, 30, 64, 30, 15, 'gBlack'], [7720, -1, 44, 50, 18, 30, 'gBlue'], [7790, -1, 44, 40, 16, 26, 'white50'],
  [7960, -1, 46, 70, 14, 24, 'hbmRose'], [8050, -1, 46, 70, 14, 24, 'hbmRose'], [8140, -1, 60, 20, 20, 48, 'tour'],
  [8300, -1, 50, 80, 14, 24, 'barre'], [8420, -1, 60, 22, 22, 54, 'tour'], [8440, -1, 110, 22, 22, 50, 'tour'],
  // Vanves, Plaine, Versailles, Parc des expositions, tour Triangle
  [8660, 1, 40, 50, 16, 28, 'white50'], [8640, -1, 44, 50, 16, 26, 'white50'],
  [9080, -1, 44, 90, 14, 28, 'barre'], [9190, -1, 50, 50, 16, 30, 'hbmRose'], [9270, -1, 56, 24, 24, 58, 'tour'],
  [9240, 1, 110, 76, 76, 13, 'beton', { cyl: true, tiers: [[0.8, 0.8, 13, 5, 'hall'], [0.5, 0.5, 18, 4, 'hall']] }],
  [9760, 1, 26, 130, 60, 17, 'hall'], [9920, 1, 26, 150, 60, 17, 'hall'], [10090, 1, 28, 120, 50, 16, 'hall'],
  [9900, 1, 150, 150, 36, 30, 'silver', { tiers: [[0.84, 0.86, 30, 30], [0.68, 0.74, 60, 30], [0.52, 0.62, 90, 30], [0.36, 0.5, 120, 30], [0.2, 0.4, 150, 30]] }],
  [9780, -1, 30, 110, 50, 16, 'hall'], [9960, -1, 34, 60, 16, 26, 'haussmann'], [10060, -1, 34, 60, 18, 18, 'bandW'], [10150, -1, 36, 50, 14, 26, 'saumon'],
  [10270, 1, 26, 72, 34, 24, 'parking'], [10250, -1, 36, 70, 18, 26, 'gBlack'], [10330, -1, 40, 40, 14, 22, 'brique30'],
  // Seine, Saint-Cloud
  [11520, -1, 34, 64, 20, 30, 'gBlue'], [12110, 1, 30, 50, 24, 12, 'hall'], [12000, 1, 46, 50, 14, 26, 'brique30'],
  // Auteuil : façade ocre à lames
  [13560, 1, 22, 150, 24, 14, 'ocreLames'],
  // Dauphine (université)
  [16810, 1, 36, 120, 20, 22, 'bandW'],
  // Champerret, Asnières
  [18350, -1, 36, 84, 18, 28, 'bandW'], [18900, -1, 24, 40, 14, 8, 'corten'], [18920, 1, 30, 110, 30, 9, 'parking'],
  [18900, -1, 60, 60, 18, 28, 'gBlue'], [19380, -1, 60, 70, 14, 36, 'brique30'], [19440, -1, 90, 70, 14, 36, 'loggia'], [19360, -1, 120, 22, 22, 56, 'tour'],
  // Clichy
  [20690, 1, 22, 64, 20, 18, 'facets'], [20610, 1, 24, 50, 14, 14, 'beton'], [20850, 1, 26, 150, 18, 28, 'gBlue'],
  [20800, -1, 40, 50, 18, 30, 'white50'], [20880, -1, 40, 70, 18, 28, 'gBlue'], [20620, -1, 40, 50, 14, 22, 'brique30'],
];

// ============================================================
// Périph' Rush — Lyon : tracé réel de la M7 puis de l'A7, de la sortie de Perrache à Pierre-Bénite (sens Paris → Marseille)
// Axe, profils en long et bords de chaussée mesurés (orthophoto 5 cm, LiDAR et photomaillage 2023 de la Métropole de Lyon).
// Même interface que Track (js/track.js). s : mètres depuis la sortie de la trémie de Perrache ; latéral > 0 = à droite.
// ============================================================
import { Track } from './track.js';
import { Ramps } from './ramps.js';
import { CFG, MS } from './config.js';
import { clamp, lerp, wrap } from './utils.js';
import { LY_AXE, LY_TAB } from './lyon-data.js';
import { Branches } from './lyon-branches.js';
import { LY_SORTIES } from './lyon-quai-data.js';
import { LY_LIGNES, LY_LIGNES0 } from './lyon-files-data.js';
import { LY_LIM_D, LY_LIM_G, LY_LIM_X } from './lyon-limites-data.js';

export const LY_FIN = 35793, LY_LONG = 35793, LY_DEBUT = 232;
const tab = (A, s) => { const f = clamp(s, 0, LY_FIN - .01) / 5, i = Math.floor(f); return lerp(A[i], A[Math.min(A.length - 1, i + 1)], f - i); };
export const lyTab = (k, s) => tab(LY_TAB[k], s);
// accotement plus large à partir d'Oullins
export const lyEp = (s) => (s < 6700 ? 1.12 * clamp((s - 3285) / 25, 0, 1) : lyTab('BR', s) - lyTab('SR', s) - .98);
// pont de Perrache (rampe), pont ferroviaire, place de La Mulatière, passerelle
export const LY_PONTS = [{ s0: 4, s1: 40 }, { s0: 294, s1: 323 }, { s0: 2524, s1: 2569 }, { s0: 5452, s1: 5470 }, { s0: 6489, s1: 6522 }, { s0: 7496, s1: 7556 }, { s0: 7636, s1: 7692 }, { s0: 8669, s1: 8682 }, { s0: 9561, s1: 9581 }, { s0: 9885, s1: 9902 }, { s0: 12041, s1: 12090 }, { s0: 14293, s1: 14306 }, { s0: 14970, s1: 14973 }, { s0: 17942, s1: 18166 }, { s0: 18470, s1: 18490 }, { s0: 18522, s1: 18545 }, { s0: 18558, s1: 18579 }, { s0: 18762, s1: 18780 }, { s0: 18850, s1: 18880 }, { s0: 18908, s1: 18922 }, { s0: 19203, s1: 19207 }, { s0: 19268, s1: 19298 }, { s0: 19331, s1: 19352 }, { s0: 21826, s1: 21850 }, { s0: 22306, s1: 22346 }, { s0: 23414, s1: 23480 }, { s0: 23608, s1: 23645 }, { s0: 23676, s1: 23702 }, { s0: 23976, s1: 24003 }, { s0: 24108, s1: 24150 }, { s0: 24192, s1: 24250 }, { s0: 24336, s1: 24360 }, { s0: 24446, s1: 24478 }, { s0: 24488, s1: 28221 }, { s0: 28421, s1: 29567 }, { s0: 29750, s1: 29766 }, { s0: 29808, s1: 29825 }, { s0: 29918, s1: 29934 }, { s0: 30000, s1: 31121 }, { s0: 31131, s1: 31149 }, { s0: 31223, s1: 31256 }, { s0: 31339, s1: 31366 }, { s0: 31503, s1: 31527 }, { s0: 31975, s1: 31993 }, { s0: 33238, s1: 35062 }, { s0: 35537, s1: 35785 }];
const VOIES = [[0, 2], [560, 3], [2212, 4], [2392, 3], [6716, 4], [7215, 2], [7768, 3], [7850, 2], [7870, 4], [8075, 3], [8840, 4], [8915, 3], [9690, 4], [9830, 2], [10250, 4], [10720, 3], [11500, 4], [11890, 3], [13235, 4], [14133, 3], [14716, 4], [14858, 3], [14974, 4], [15318, 3], [15548, 4], [15619, 3], [15790, 4], [16590, 3], [17720, 4], [18155, 3], [18345, 4], [18700, 3], [19712, 4], [19955, 3], [20580, 4], [20702, 3], [21045, 2], [21690, 3], [21960, 4], [22324, 2], [22462, 3], [23172, 4], [23288, 2], [23890, 3], [23932, 4], [24060, 3], [24108, 2], [24440, 3], [25000, 2], [28248, 3], [28288, 2], [29512, 3], [29604, 2], [30135, 3], [31010, 2], [31140, 3], [31210, 2], [31326, 1], [31770, 3], [31935, 2], [32925, 3], [33005, 2], [35178, 3], [35331, 2], [35470, 3], [35519, 2]];
// chaussée d'en face réellement voisine : [début, fin, files]
const FACES = [[0, 480, 3], [480, 7250, 3], [7405, 7558, 1], [7892, 7960, 2], [7960, 9870, 3], [10102, 10166, 2], [10166, 10790, 4], [10790, 11380, 3], [11380, 11815, 4], [11815, 13465, 3], [13465, 13890, 4], [14600, 15460, 3], [15460, 16540, 4], [16540, 17290, 3], [17290, 18160, 4], [18160, 18480, 5], [18480, 18876, 3], [18876, 19350, 4], [19350, 19430, 3], [19430, 19560, 4], [19560, 19862, 3], [19862, 20084, 4], [20084, 20500, 3], [20500, 20598, 4], [20598, 20905, 3], [20905, 21055, 4], [21055, 21290, 2], [21290, 21660, 3], [21660, 21915, 4], [21915, 22030, 3], [22030, 22200, 4], [22200, 23310, 3], [23310, 23830, 2], [23830, 24130, 4], [24130, 24900, 2], [28150, 28490, 3], [29500, 29645, 3], [29645, 30070, 2], [31000, 31126, 2], [31735, 31950, 3], [31950, 35130, 2], [35130, 35200, 2], [35200, 35400, 3], [35400, 35793, 2]];
export const faceA = (s) => { for (const [a, b, n] of FACES) if (s >= a && s <= b) return n; return 0; };
// bifurcations : les files gardent leur vraie trajectoire pendant que l'axe du jeu rejoint la bretelle.
// D(s) : écart de l'axe (m) ; n : files qui partent à gauche (n > 0) ou qui s'ajoutent à gauche (n < 0)
const GLISSES = [
  { s0: 7215, s1: 7285, s2: 7350, n: 2, D: [[7215, 0], [7230, 1.4], [7240, 2.9], [7250, 4.7], [7260, 5.9], [7270, 6.6], [7285, 7], [7300, 8], [7310, 10], [7320, 12.6], [7330, 16.5], [7340, 21], [7350, 27]] },
  { s0: 7870, s1: 7962, s2: 7962, n: -2, D: [[7870, 0], [7880, -1], [7890, -2.7], [7910, -4.2], [7930, -5.5], [7950, -6.3], [7962, -7]] },
  { s0: 9830, s1: 9905, s2: 9995, n: 2, D: [[9830, 0], [9835, .6], [9850, 2.1], [9860, 3.3], [9870, 4.5], [9880, 5.8], [9890, 6.4], [9905, 6.9], [9930, 7], [9950, 8], [9970, 11.4], [9985, 15.5], [9995, 19.5]] },
  { s0: 15790, s1: 15890, s2: 15890, n: -1, D: [[15790, 0], [15810, -.5], [15830, -1.6], [15850, -2.7], [15870, -3.4], [15890, -3.5]] },
  // Valvert : l'axe ne bouge pas, seule la numérotation des files change (fixe) ; le tableau des lignes saute au même endroit
  { s0: 31140, s1: 31152, s2: 31152, n: -1, fixe: 1, D: [[31140, 0], [31152, 0]] },
  { s0: 31210, s1: 31222, s2: 31222, n: 1, fixe: 1, vue: 70, D: [[31210, 0], [31222, 0]] },
  { s0: 31700, s1: 31769, s2: 31769, n: 0, fixe: 1, D: [[31700, 0], [31720, -.2], [31740, -1.9], [31750, -3.6], [31760, -5.5], [31769, -6]] },
  { s0: 31770, s1: 31780, s2: 31780, n: -2, fixe: 1, D: [[31770, 0], [31780, 0]] },
];
const lig = (L, s) => { let i = 0; while (i < L.length - 2 && L[i + 1][0] < s) i++; const a = L[i], b = L[i + 1]; return lerp(a[1], b[1], clamp((s - a[0]) / (b[0] - a[0]), 0, 1)); };

export class LyonTrack extends Track {
  constructor() {
    super('vide');
    this.lyon = true; this.length = LY_LONG; this.step = 2; this.kOSM = 1;
    this.n = LY_AXE.length / 2;
    this.covers = LY_PONTS.map((p) => ({ ...p })); this.tunnels = [{ s0: 24513, s1: 28221 }, { s0: 28421, s1: 29567 }, { s0: 30000, s1: 31121 }, { s0: 33238, s1: 35062 }, { s0: 35537, s1: 35785 }]; this.viaducts = []; this.junctions = []; this.entries = []; this.exits = []; this.woods = [];
    // passages où l'on marche réellement au-dessus de la M7 : bord du trottoir, cote du sol (celle du tablier construit dans lyon-world.js)
    const h = (q) => tab(LY_TAB.hS, q); this.passages = [{ s0: 2524, s1: 2569, s: 2525.4, a: -7, b: 11.5, sol: Math.max(h(2524) + 5.65, tab(LY_TAB.gR, 2524) + .1) }, { s0: 2899.5, s1: 2902.5, s: 2901, a: -16, b: 24, sol: h(2901) + 5.9 }];
    this.bridges = [{ s0: 2235, s1: 2420, seine: true }]; this.runs = [{ s0: 0, s1: LY_LONG, lanes: 3, tunnel: false, bridge: false, layer: 0 }];
    this.portes = [{ name: 'Perrache', s: 430, exitS: 60, flags: '' }, { name: 'Confluence', s: 1180, exitS: 1000, flags: '' }, { name: 'Musée des Confluences', s: 1900, exitS: 1700, flags: '' }, { name: 'La Mulatière', s: 2420, exitS: 2395, flags: '' }, { name: 'Oullins', s: 3700, exitS: 4180, flags: '' }, { name: 'Pierre-Bénite', s: 5100, exitS: 5270, flags: '' }, { name: 'Pont du Rhône', s: 6860, exitS: 6800, flags: '' }, { name: 'Saint-Fons', s: 7900, exitS: 7620, flags: '' }, { name: 'Vallée de la Chimie', s: 9100, exitS: 8486, flags: '' }, { name: 'Gerland', s: 9780, exitS: 9468, flags: '' }, { name: 'Moulin à Vent', s: 10900, exitS: 10720, flags: '' }, { name: 'États-Unis', s: 12100, exitS: 11892, flags: '' }, { name: 'Parilly', s: 13250, exitS: 13030, flags: '' }, { name: 'Porte des Essarts', s: 14360, exitS: 14133, flags: '' }, { name: 'Bron', s: 15430, exitS: 15318, flags: '' }, { name: 'Porte du Vinatier', s: 15720, exitS: 15619, flags: '' }, { name: 'Porte de Montchat', s: 16850, exitS: 16590, flags: '' }, { name: 'Porte de la Soie', s: 18260, exitS: 18100, flags: '' }, { name: 'Porte de Cusset', s: 18860, exitS: 18700, flags: '' }, { name: 'Croix-Luizet', s: 20770, exitS: 20640, flags: '' }, { name: 'Porte de La Doua', s: 22420, exitS: 22324, flags: '' }, { name: 'Viaduc du Rhône', s: 22900, exitS: 22640, flags: '' }, { name: 'Porte de la Pape', s: 23340, exitS: 23172, flags: '' }, { name: 'Péage nord', s: 24010, exitS: 23890, flags: '' }, { name: 'Tunnel de Caluire', s: 24520, exitS: 24440, flags: '' }, { name: 'Porte de Rochecardon', s: 28400, exitS: 28286, flags: '' }, { name: 'Porte de Vaise', s: 29790, exitS: 29602, flags: '' }, { name: 'Tunnel de la Duchère', s: 30010, exitS: 29960, flags: '' }, { name: 'Porte du Valvert', s: 31160, exitS: 31120, flags: '' }, { name: 'M6 Tassin', s: 31800, exitS: 31760, flags: '' }, { name: 'Tunnel de Fourvière', s: 33240, exitS: 33200, flags: '' }, { name: 'Pont sur la Saône', s: 35200, exitS: 35080, flags: '' }, { name: 'Échangeur de Perrache', s: 35540, exitS: 35331, flags: '' }];
    this.glisses = GLISSES; this.branches = new Branches(this); this.lents = [{ s0: 35440, s1: 35540, v: MS(64) }, { s0: 7262, s1: 7300, v: MS(56) }, { s0: 7300, s1: 7480, v: MS(45) }, { s0: 7480, s1: 7700, v: MS(56) }, { s0: 9960, s1: 10090, v: MS(66) }, { s0: 23720, s1: 23880, v: MS(52) }, { s0: 23880, s1: 24030, v: MS(30) }, { s0: 24030, s1: 24110, v: MS(52) }, { s0: 31190, s1: 31330, v: MS(54) }, { s0: 31330, s1: 31690, v: MS(42) }, { s0: 31690, s1: 31770, v: MS(60) }];
    this.exits = LY_SORTIES.map((q) => ({ s: q.b, kind: 'X', dests: [[q.nom]], lyon: q.nom, route: q.route })); this.exits[17].file = this.exits[20].file = this.exits[21].file = 2; this.exits[22].file = 1; this.exits[23].file = 1; this.exits[24].file = this.exits[25].file = 2; this.junctions = this.exits;
    this.startS = LY_DEBUT; this.prOrigin = 0; this._lisser();
    this.laneRuns = VOIES.map(([s0, lanes], i) => ({ s0, s1: (VOIES[i + 1] || [LY_LONG])[0], lanes }));
    this.laneDrops = this.laneRuns.filter((r) => r.lanes < CFG.LANES).map((r) => ({ s0: r.s0, s1: r.s1, lanes: Array.from({ length: CFG.LANES - r.lanes }, (_, k) => r.lanes + k), permanent: true, glisse: GLISSES.some((g) => g.s0 === r.s0) }));
  }
  // vraie boucle : la fin du tour est le début du suivant
  _c(s) { return s >= 0 && s < LY_FIN ? s : wrap(s, LY_FIN); }
  pointAt(s, out) {
    const q = this._c(s), f = (q < 14 ? q + LY_FIN : q) / 2, i = clamp(Math.floor(f), 1, this.n - 4), t = f - i, A = LY_AXE, C = (k) => { const a = A[2 * (i - 1) + k], b = A[2 * i + k], c = A[2 * i + 2 + k], d = A[2 * i + 4 + k];
      return [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t), .5 * ((c - a) + 2 * (2 * a - 5 * b + 4 * c - d) * t + 3 * (3 * b - a - 3 * c + d) * t * t)]; };
    const [x, dx] = C(0), [z, dz] = C(1), l = Math.hypot(dx, dz) || 1; out.x = x; out.z = z; out.tx = dx / l; out.tz = dz / l; out.rx = -out.tz; out.rz = out.tx; out.y = tab(LY_TAB.hS, q);
    const g = (k) => { const j = clamp(i + k, 1, this.n - 2) * 2, a = A[j] - A[j - 2], b = A[j + 1] - A[j - 1], m = Math.hypot(a, b) || 1; return [a / m, b / m]; }, u = g(-6), v = g(7); out.curv = Math.asin(clamp(u[0] * v[1] - u[1] * v[0], -1, 1)) / 26;
    return out;
  }
  elevationAt(s) { return tab(LY_TAB.hS, this._c(s)); }
  runAtS() { return this.runs[0]; }
  lanesAt(s) { s = this._c(s); let n = 2; for (const [a, l] of VOIES) if (s >= a) n = l; return n; }
  // nombre de files utile devant soi : une bifurcation ne ferme aucune file, chacun continue sur la sienne
  lanesDevant(s, d) { const g = GLISSES.find((q) => q.s0 > s && q.s0 <= s + d + 40); return Math.min(this.lanesAt(s), this.lanesAt(g ? Math.min(s + d, g.s0 - 1) : s + d)); }
  glisseA(s) { s = this._c(s); return GLISSES.find((g) => s >= g.s0 && s < g.s1) || null; }
  decale(g, s) { if (g.fixe) return -lig(g.D, Math.min(s, g.s1)); return 3.5 * g.n - lig(g.D, Math.min(s, g.s1)); }
  // glissement de l'axe entre deux abscisses : le joueur aussi garde sa file réelle sans braquer
  // v84 : la voiture suit une ligne lissée sur ± 30 m, pas les petits défauts du relevé de l'axe (surtout sous les ponts, où rien n'était visible du ciel)
  glissement(a, b) { return b <= a || b - a > 20 ? 0 : this._pas(this._G, b) - this._pas(this._G, a); }
  pente(s) { return (this._pas(this._G, s + 2) - this._pas(this._G, s - 2)) / 4; }   // cap de cette ligne par rapport à l'axe (+ à gauche)
  ecart(s) { return this._pas(this._E, this._c(s)); }                                 // écart ligne lissée / axe, pour les autres voitures
  vCourbe(s) { return this._pas(this._V, this._c(s)); }                               // allure tenable, virage anticipé
  // vitesse limite affichée
  limite(s) { s = this._c(s); return s > 1760 && s < 2650 || s > 7296 && s < 7850 || s > 22360 && s < 23340 || s > 23690 && s < 23885 || s > 24010 && s < 24120 || s > 35300 || s < 60 ? 50 : s >= 23885 && s <= 24010 ? 30 : 70; }
  _pas(T, s) { const f = clamp(s / 2, 0, T.length - 1.001), i = f | 0; return lerp(T[i], T[i + 1], f - i); }
  _lisser() {
    const H = 24, N = Math.ceil(LY_FIN / 2) + 1, M = N + 2 * H, X = new Float64Array(M), Z = new Float64Array(M), RX = new Float64Array(M), RZ = new Float64Array(M), C = new Float64Array(M), p = {};
    const cumul = (s) => { let c = 0; for (const g of GLISSES) c += lig(g.D, clamp(s, g.s0, g.s1)); return c; }, tot = cumul(LY_FIN);
    for (let i = 0; i < M; i++) { const s = 2 * (i - H); this.pointAt(s, p); X[i] = p.x; Z[i] = p.z; RX[i] = p.rx; RZ[i] = p.rz; C[i] = s < 0 ? cumul(s + LY_FIN) - tot : s > LY_FIN ? cumul(s - LY_FIN) + tot : cumul(s); }
    // noyau 2G - G*G (σ 12 m) : il efface les défauts courts sans raboter les vrais virages ; K2 : courbure
    const g = (x, t) => Math.exp(-x * x / (2 * t * t)) / t, K = [], K2 = []; let sk = 0, s2 = 0; for (let j = -H; j <= H; j++) { const x = 2 * j, k = 2 * g(x, 12) - g(x, 12 * Math.SQRT2), q = (x * x / 81 - 1) * g(x, 9); K.push(k); K2.push(q); sk += k; } for (let j = -H; j <= H; j++) { K[j + H] /= sk; } const mo = K2.reduce((a, b) => a + b, 0) / K2.length; K2.forEach((q, j) => { K2[j] = q - mo; s2 += K2[j] * (2 * (j - H)) ** 2 / 2; });
    const G = this._G = new Float32Array(N), E = this._E = new Float32Array(N), V = this._V = new Float32Array(N);
    for (let i = 0; i < N; i++) { const c = i + H; let r = 0, k = 0; for (let j = -H; j <= H; j++) { const m = c + j, d = C[c] - C[m], l = (X[m] + RX[m] * d - X[c]) * RX[c] + (Z[m] + RZ[m] * d - Z[c]) * RZ[c]; r += K[j + H] * l; k += K2[j + H] * l; } E[i] = .4 * Math.tanh(r / .4); G[i] = C[c] - E[i]; V[i] = Math.min(45, Math.sqrt(3.5 / Math.max(1e-4, Math.abs(k / s2)))); }
    for (let i = N - 2; i >= 0; i--) V[i] = Math.min(V[i], Math.sqrt(V[i + 1] ** 2 + 2 * 1.4 * 2));
  }
  // lignes réellement peintes : centre de la file k, ligne entre les files k et k + 1, file où l'on se trouve
  ligne(s, k) { const L = LY_LIGNES[clamp(k, 0, 4)], f = clamp((this._c(s) - LY_LIGNES0) / 10, 0, L.length - 1.001), i = Math.floor(f); if (s > 31130 && s < 31780) for (const e of [31140, 31210, 31770]) if (Math.abs(this._c(s) - e) <= 5.01) return L[Math.floor((e - LY_LIGNES0) / 10) + (this._c(s) < e ? 0 : 1)] / 100 + (k < 0 ? k * 3.4 : 0); return lerp(L[i], L[i + 1], f - i) / 100 + (k < 0 ? k * 3.4 : 0); }
  centre(s, k) { return k < 0 ? this.ligne(s, 0) + (k + .5) * 3.4 : (this.ligne(s, k) + this.ligne(s, k + 1)) / 2; }
  centreInter(s, g) { if (s > 31300 && s < 31770) { const d = .8 * clamp((s - 31300) / 26, 0, 1); return this.ligne(s, 1) - d; } const k = s > 23860 && s < 24060 ? Math.min(clamp((s - 23860) / 75, 0, 1), clamp((24060 - s) / 50, 0, 1)) : 0; return k ? lerp(this.ligne(s, g + 1), this.centre(s, g + 1), k * k * (3 - 2 * k)) : this.ligne(s, g + 1); }
  serre(s) { return s > 23860 && s < 24060 ? Math.min(clamp((s - 23860) / 70, 0, 1), clamp((24060 - s) / 50, 0, 1)) : 0; }
  // entre les îlots du péage, personne ne change de couloir
  couloir(s) { return s > 23924 && s < 24005; }
  fileDe(s, l) { let b = 0, m = 1e9; for (let k = 0; k < 4; k++) { const e = Math.abs(this.centre(s, k) - l); if (e < m) { m = e; b = k; } } return b; }
  bordGauche(s) { return tab(LY_TAB.BL, this._c(s)); }
  // rester à gauche aux deux bifurcations : on quitte le parcours
  quitte(s, lat) { if (lat < -1.4 && s > 7341 && s < 7420) return { lyon: 'A7 Marseille', msg: 'Tu as continué sur l’A7 vers Marseille. Il fallait suivre « Bd Périphérique », à droite !' }; if (lat < -2.2 && s > 9988 && s < 10080) return { lyon: 'Lyon-Centre', msg: 'Tu as pris la direction de Lyon-Centre et Gerland. Il fallait suivre « Périphérique », à droite !' }; if (lat < -1.3 && s > 31212 && s < 31300) return { lyon: 'Tassin-la-Demi-Lune', msg: 'Tu as pris la direction de Tassin. Il fallait garder la droite vers « porte du Valvert » !' }; return null; }
  // la 4e file devient la sortie (Moulin à Vent, contre-allée, A43, Bron, Vinatier, Montchat) : [début de l'annonce, fin, sortie]
  affectee(s) { s = this._c(s); return s > 10200 && s < 10790 ? this.exits[8] : s > 11520 && s < 12090 ? this.exits[9] : s > 13400 && s < 14350 ? this.exits[10] : s > 14985 && s < 15420 ? this.exits[11] : s > 15430 && s < 15700 ? this.exits[12] : s > 15900 && s < 16842 ? this.exits[13] : s > 17500 && s < 18206 ? this.exits[14] : s > 18360 && s < 18768 ? this.exits[15] : s > 20300 && s < 20768 ? this.exits[16] : s > 20850 && s < 21118 ? this.exits[17] : s > 21980 && s < 22413 ? this.exits[18] : s > 23172 && s < 23331 ? this.exits[19] : s > 27700 && s < 28308 ? this.exits[20] : s > 29000 && s < 29632 ? this.exits[21] : s > 31218 && s < 31326 ? this.exits[22] : s > 35180 && s < 35331 ? this.exits[24] : s > 35470 && s < 35519 ? this.exits[25] : null; }
  // tubes à deux files : le bord droit suit la vraie ligne de rive
  mainEdgeAt(s) { const q = this._c(s); return q < 24880 ? super.mainEdgeAt(s) : q > 28221 && q < 28316 || q > 29470 && q < 29645 || q > 31222 && q < 31333 || q > 35190 && q < 35333 || q > 35470 && q < 35521 ? this.ligne(q, 2) + .25 : lyTab('SR', q) + .3; }
  auxLanesAt() { return 0; }
  profileAt(s) { return this.coverAt(s) ? 'tunnel' : 'ground'; }
  zoneAt(s) { return { s, alt: this.elevationAt(s), flags: 'B', name: '' }; }
  prAt(s) { return s; }
  // position de la chaussée d'en face (elle s'écarte du terre-plein à Perrache et au musée)
  oncoming(s, lane) { const q = this._c(s), n = tab(LY_TAB.NI, q), m = tab(LY_TAB.NO, q), v = q < 150 ? 2 : q < 480 ? 3 : faceA(q); if (q > 6700 && lane >= v) return null; return { lat: n + (m - n) * (Math.min(lane, v - 1) + .5) / v, y: tab(LY_TAB.hN, q) }; }
  startPortes() { return this._starts || (this._starts = [{ name: 'Perrache', s: LY_DEBUT }, { name: 'Confluence', s: 1040 }, { name: 'Musée des Confluences', s: 1620 }, { name: 'La Mulatière', s: 2180 }, { name: 'Oullins', s: 3420 }, { name: 'Pierre-Bénite', s: 4700 }, { name: 'Pont du Rhône', s: 6560 }, { name: 'Saint-Fons', s: 7780 }, { name: 'Gerland', s: 9100 }, { name: 'Moulin à Vent', s: 10560 }, { name: 'États-Unis', s: 11700 }, { name: 'Parilly', s: 13760 }, { name: 'Bron', s: 15120 }, { name: 'Porte de Montchat', s: 16440 }, { name: 'Porte de la Soie', s: 17760 }, { name: 'Cusset', s: 19380 }, { name: 'Croix-Luizet', s: 20820 }, { name: 'Viaduc du Rhône', s: 22380 }, { name: 'Péage nord', s: 23260 }, { name: 'Porte de Rochecardon', s: 27900 }, { name: 'Porte de Vaise', s: 29200 }, { name: 'Porte du Valvert', s: 30860 }, { name: 'Tunnel de Fourvière', s: 32220 }, { name: 'Pont sur la Saône', s: 34700 }]); }
  nextExit(s) { let e = null, d = Infinity; for (const x of this.exits) { const k = wrap(x.s - s, LY_FIN); if (k > 0 && k < d) { d = k; e = x; } } return { exit: e, dist: d }; }
}

// sorties réelles : [abscisse, bord gauche, bord droit, cote de la chaussée] ; n : pointe du musoir, b : nez du muret, o : ouverture de la voie, fin : partie perdue
// v87 : limites de conduite relevées dans la géométrie construite (barrière, muret, bord de talus), tous les 2 m
const AL = Array.from({ length: 92 }, (_, i) => String.fromCharCode(35 + i)).filter((c) => !"\\'`".includes(c)).join(''), RG = {}; [...AL].forEach((c, i) => { RG[c] = i; });
const lireLim = (S) => { const n = S.length / 2, v = new Float32Array(n), d = new Uint8Array(n); for (let i = 0; i < n; i++) { const q = RG[S[2 * i]] * 89 + RG[S[2 * i + 1]]; v[i] = (q >> 1) / 10 - 16; d[i] = q & 1; } return { v, d, n }; };
const LIM = { D: lireLim(LY_LIM_D), G: lireLim(LY_LIM_G), X: Object.fromEntries(Object.entries(LY_LIM_X).map(([k, [s, g, d]]) => [k, { s, g: lireLim(g), d: lireLim(d) }])) };
const _l = { v: 0, dur: 1 };
const limA = (T, x, boucle) => { const f = boucle ? wrap(x, LY_FIN) / 2 - .5 : clamp(x / 2 - .5, 0, T.n - 1), i = Math.floor(f), a = boucle ? (i + T.n) % T.n : i, b = boucle ? (a + 1) % T.n : Math.min(i + 1, T.n - 1); _l.v = lerp(T.v[a], T.v[b], f - i); _l.dur = T.d[a] | T.d[b]; return _l; };

export class LyonRamps extends Ramps {
  constructor(track) {
    super(track); this.list = LY_SORTIES.map((q, i) => { const e = q.P[q.P.length - 1][0], j = track.exits[i]; return { i, j, K: j.s, d: { g: 0 }, kind: 'X', W: q.w, n: q.n, b: q.b, B: q.b - q.n, par: q.n - q.o - q.t, taper: q.t, div: e - q.n, s0: q.o, s1: e, q, fin: (q.fin - q.n) / (e - q.n), En: 0 }; });
    for (const r of this.list) this.byK.set(r.K, r);
  }
  raw(r, s, hMain) {
    const vv = s - r.n; if (vv > r.div || vv < -r.par - r.taper) return null; const Em = this.track.mainEdgeAt(s), P = r.q.P; let i = 0; while (i < P.length - 2 && P[i + 1][0] < s) i++;
    const a = P[i], b = P[i + 1], f = clamp((s - a[0]) / (b[0] - a[0]), 0, 1), l = lerp(a[1], b[1], f), d = lerp(a[2], b[2], f), y = a[3] === null || b[3] === null ? hMain : lerp(a[3], b[3], f);
    if (vv <= 0) { const w = d - Em; return w < .05 ? null : { g: 0, w, hr: hMain, t: 0, vv, phys: false, pave: false }; }
    const g = Math.max(0, l - Em); return { g, w: d - Em - g, hr: y, t: vv / r.div, vv, phys: s >= r.b - .5, pave: false };
  }
  talusSep() { return false; }
  // bord roulable et muret réellement construit à droite
  barrier(s, h = this.track.elevationAt(s), list = this.at(s, h)) { const Em = this.track.mainEdgeAt(s); let R = Em, RH = h; for (const o of list) if (Em + o.gap + o.w > R) { R = Em + o.gap + o.w; RH = o.hr; } return R > Em + .3 ? { R, RH, kind: 'dba', face: R + .5, c: .34 } : s > 24880 ? { R: lyTab('BR', s) - .5, RH: h, kind: 'dba', face: lyTab('BR', s) - .05, c: .6 } : { R, RH: h, kind: 'dba', face: s > 10700 ? Math.max(R + .3, lyTab('BR', s)) - .03 : Math.max(R, lyTab('SR', s)) + .95 + lyEp(s), c: .72 }; }
  // jusqu'où l'on peut vraiment rouler : .14 = la tôle touche la barrière
  libre(s, droite = true) { const q = limA(droite ? LIM.D : LIM.G, s, true); return { lat: q.v, dur: !!q.dur }; }
  mainMax(s, half) { return limA(LIM.D, s, true).v - .14 - half; }
  // limites du joueur : { min, max, minDoux, maxDoux } ; « doux » = pas de barrière, seulement un bas-côté (on est retenu, jamais détruit)
  limites(s, half, o) {
    const bord = (T, x, b) => { const a = limA(T, x, b); return [a.v, !a.dur]; }, Xd = (q) => { const X = LIM.X[q.r.i], x = X ? s - X.s : -1; return x >= 0 ? [X, x] : null; };
    let [max, maxDoux] = bord(LIM.D, s, true), min = null, minDoux = false; const e = o && Xd(o);
    if (e) { [max, maxDoux] = bord(e[0].d, e[1]); if (this.hasSep(o)) { const g = bord(e[0].g, e[1]); min = Math.min(g[0] + .14 + half, max - .14 - half - .05); minDoux = g[1]; } }
    // tant que le nez n'a pas commencé, on peut encore passer sur la sortie
    else if (!o) for (const q of this.at(s, this.track.elevationAt(s))) { if (q.parallel || this.hasSep(q)) continue; const x = Xd(q); if (!x) continue; const d = bord(x[0].d, x[1]); if (d[0] > max) [max, maxDoux] = d; }
    max -= .14 + half; if (min == null) { min = this.mainMin(s, half); minDoux = !limA(LIM.G, s, true).dur; max = Math.max(max, min + .5); }
    return { min, max, minDoux, maxDoux };
  }
  medianHalfAt() { return 0; }
  // v91 : limite entre les voies et la sortie. Avant le nez, le milieu du zébra ; au nez, le milieu de l'îlot réellement construit
  seuil(o, s) {
    const r = o.r, l = this.track.mainEdgeAt(s) + o.gap, X = LIM.X[r.i], Dm = r.Dm ??= Math.min(...[1, 3, 5, 7].map((d) => limA(LIM.D, r.b + d, true).v));
    if (s < r.b || !X || s < X.s) return (l + Math.min(l, Dm)) / 2;
    const D = limA(LIM.D, s, true).v, G = Math.max(l, limA(X.g, s - X.s, false).v); return (Math.min(Dm, D, G) + G) / 2;
  }
  mainMin(s, half) { const b = limA(LIM.G, s, true).v + .18; return s > 7341 && s < 7420 || s > 9978 && s < 10070 || s > 31188 && s < 31290 ? Math.min(b, this.gauche ? -40 : b) - .04 + half : b - .04 + half; }
}

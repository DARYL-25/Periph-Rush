// ============================================================
// Périph' Rush — Lyon : tracé réel de la M7, de la sortie de Perrache à La Mulatière (sens Paris → Marseille)
// Axe, profils en long et bords de chaussée mesurés (orthophoto 5 cm, LiDAR et photomaillage 2023 de la Métropole de Lyon).
// Même interface que Track (js/track.js). s : mètres depuis la sortie de la trémie de Perrache ; latéral > 0 = à droite.
// ============================================================
import { Track } from './track.js';
import { Ramps } from './ramps.js';
import { CFG } from './config.js';
import { clamp, lerp, wrap } from './utils.js';
import { LY_AXE, LY_TAB } from './lyon-data.js';

export const LY_FIN = 3300, LY_LONG = 3050, LY_DEBUT = 232;
const tab = (A, s) => { const f = clamp(s, 0, LY_FIN - .01) / 5, i = Math.floor(f); return lerp(A[i], A[Math.min(A.length - 1, i + 1)], f - i); };
export const lyTab = (k, s) => tab(LY_TAB[k], s);
// pont de Perrache (rampe), pont ferroviaire, place de La Mulatière, passerelle
export const LY_PONTS = [{ s0: 0, s1: 44 }, { s0: 294, s1: 323 }, { s0: 2524, s1: 2569 }];
const VOIES = [[0, 2], [560, 3], [2212, 4], [2392, 3]];

export class LyonTrack extends Track {
  constructor() {
    super('vide');
    this.lyon = true; this.length = LY_LONG; this.step = 2; this.kOSM = 1;
    this.n = LY_AXE.length / 2;
    this.covers = LY_PONTS.map((p) => ({ ...p })); this.tunnels = []; this.viaducts = []; this.junctions = []; this.entries = []; this.exits = []; this.woods = [];
    this.bridges = [{ s0: 2235, s1: 2420, seine: true }]; this.runs = [{ s0: 0, s1: LY_LONG, lanes: 3, tunnel: false, bridge: false, layer: 0 }];
    this.portes = [{ name: 'Perrache', s: 430, exitS: 60, flags: '' }, { name: 'Confluence', s: 1180, exitS: 1000, flags: '' }, { name: 'Musée des Confluences', s: 1900, exitS: 1700, flags: '' }, { name: 'La Mulatière', s: 2420, exitS: 2395, flags: '' }];
    this.startS = LY_DEBUT; this.prOrigin = 0;
    this.laneRuns = VOIES.map(([s0, lanes], i) => ({ s0, s1: (VOIES[i + 1] || [LY_LONG])[0], lanes }));
    this.laneDrops = this.laneRuns.filter((r) => r.lanes < CFG.LANES).map((r) => ({ s0: r.s0, s1: r.s1, lanes: Array.from({ length: CFG.LANES - r.lanes }, (_, k) => r.lanes + k), permanent: true }));
  }
  // au-delà de l'arrivée le décor continue : on ne replie pas l'abscisse
  _c(s) { return s >= 0 && s < LY_FIN ? s : s < 0 && s > -60 ? 0 : wrap(s, this.length); }
  pointAt(s, out) {
    const q = this._c(s), f = q / 2, i = clamp(Math.floor(f), 1, this.n - 4), t = f - i, A = LY_AXE, C = (k) => { const a = A[2 * (i - 1) + k], b = A[2 * i + k], c = A[2 * i + 2 + k], d = A[2 * i + 4 + k];
      return [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t), .5 * ((c - a) + 2 * (2 * a - 5 * b + 4 * c - d) * t + 3 * (3 * b - a - 3 * c + d) * t * t)]; };
    const [x, dx] = C(0), [z, dz] = C(1), l = Math.hypot(dx, dz) || 1; out.x = x; out.z = z; out.tx = dx / l; out.tz = dz / l; out.rx = -out.tz; out.rz = out.tx; out.y = tab(LY_TAB.hS, q);
    const g = (k) => { const j = clamp(i + k, 1, this.n - 2) * 2, a = A[j] - A[j - 2], b = A[j + 1] - A[j - 1], m = Math.hypot(a, b) || 1; return [a / m, b / m]; }, u = g(-6), v = g(7); out.curv = Math.asin(clamp(u[0] * v[1] - u[1] * v[0], -1, 1)) / 26;
    return out;
  }
  elevationAt(s) { return tab(LY_TAB.hS, this._c(s)); }
  runAtS() { return this.runs[0]; }
  lanesAt(s) { s = this._c(s); let n = 2; for (const [a, l] of VOIES) if (s >= a) n = l; return n; }
  auxLanesAt() { return 0; }
  profileAt(s) { return this.coverAt(s) ? 'tunnel' : 'ground'; }
  zoneAt(s) { return { s, alt: this.elevationAt(s), flags: 'B', name: '' }; }
  prAt(s) { return s; }
  // position de la chaussée d'en face (elle s'écarte du terre-plein à Perrache et au musée)
  oncoming(s, lane) { const q = this._c(s), n = tab(LY_TAB.NI, q), m = tab(LY_TAB.NO, q), v = q < 150 ? 2 : q < 480 ? 3 : 3; return { lat: n + (m - n) * (Math.min(lane, v - 1) + .5) / v, y: tab(LY_TAB.hN, q) }; }
  startPortes() { return this._starts || (this._starts = [{ name: 'Perrache', s: LY_DEBUT }, { name: 'Confluence', s: 1040 }, { name: 'Musée des Confluences', s: 1620 }, { name: 'La Mulatière', s: 2180 }]); }
  nextExit() { return { exit: null, dist: Infinity }; }
}

export class LyonRamps extends Ramps {
  at() { return []; }
  one() { return null; }
  barrier(s, h = this.track.elevationAt(s)) { const R = this.track.mainEdgeAt(s); return { R, RH: h, kind: 'dba', face: Math.max(R, lyTab('SR', s)) + .95, c: .72 }; }
  mainMax(s, half, h) { const b = this.barrier(s, h); return Math.max(b.R - .72, b.face - .12 - half); }
  medianHalfAt() { return 0; }
}

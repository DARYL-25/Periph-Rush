// ============================================================
// Périph' Rush — Lyon : ce que font les voitures qui ne restent pas sur le périphérique.
// Chaque branche (A7 Marseille, Lyon-Centre, sorties, entrées, D383 qui rejoint) est une vraie trajectoire dans l'espace :
// celles qui partent la suivent jusqu'à être loin, celles qui arrivent la suivent puis prennent leur file sur le périphérique.
// n.br : branche ; n.u : mètres parcourus dessus ; n.bo / n.boT : décalage dans la chaussée (réel, visé)
// ============================================================
import { LY_BRANCHES } from './lyon-branches-data.js';
import { MS } from './config.js';
import { clamp, lerp } from './utils.js';

const PRES = 130, FANTOME = 500;   // au-delà de PRES mètres du périphérique, la voiture n'a plus rien à voir avec lui

class Branche {
  constructor(d) {
    Object.assign(this, d); const P = d.P, n = this.m = P.length / 3; this.U = [0];
    for (let i = 1; i < n; i++) this.U.push(this.U[i - 1] + Math.hypot(P[3 * i] - P[3 * i - 3], P[3 * i + 1] - P[3 * i - 2]));
    this.L = this.U[n - 1];
    // allure tenable : courbure lue sur 24 m, puis anticipation du freinage en remontant le tracé
    this.V = []; for (let i = 0; i < n; i++) { const a = Math.max(0, i - 3), b = Math.min(n - 1, i + 3), h = (j, k) => Math.atan2(P[3 * k] - P[3 * j], P[3 * k + 1] - P[3 * j + 1]); let t = h(a, Math.min(a + 1, n - 1)) - h(b - 1, b); t = Math.abs(Math.atan2(Math.sin(t), Math.cos(t))); const c = t / Math.max(8, this.U[b] - this.U[a]); this.V.push(clamp(Math.sqrt(2.6 / Math.max(c, .001)), MS(20), MS(92))); }
    for (let i = n - 2; i >= 0; i--) this.V[i] = Math.min(this.V[i], Math.sqrt(this.V[i + 1] ** 2 + 2 * 1.6 * (this.U[i + 1] - this.U[i])));
  }
  idx(u) { let i = clamp(Math.floor(u / this.L * (this.m - 1)), 0, this.m - 2); while (i > 0 && this.U[i] > u) i--; while (i < this.m - 2 && this.U[i + 1] < u) i++; return i; }
  // point et direction, lissés entre les sommets
  a(u, o) {
    const P = this.P, i = this.idx(u), f = clamp((u - this.U[i]) / (this.U[i + 1] - this.U[i]), 0, 1), q = (j, k) => P[3 * clamp(j, 0, this.m - 1) + k], C = (k) => { const a = i > 0 ? q(i - 1, k) : 2 * q(i, k) - q(i + 1, k), b = q(i, k), c = q(i + 1, k), d = i < this.m - 2 ? q(i + 2, k) : 2 * c - b; return [.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3), .5 * ((c - a) + 2 * (2 * a - 5 * b + 4 * c - d) * f + 3 * (3 * b - a - 3 * c + d) * f * f)]; };
    const [x, dx] = C(0), [z, dz] = C(1), l = Math.hypot(dx, dz) || 1; o.x = x; o.z = z; o.y = lerp(q(i, 2), q(i + 1, 2), f); o.tx = dx / l; o.tz = dz / l; o.rx = -o.tz; o.rz = o.tx; o.pente = (q(i + 1, 2) - q(i, 2)) / (this.U[i + 1] - this.U[i]); o.vmax = lerp(this.V[i], this.V[i + 1], f); return o;
  }
  proche(x, z, u0 = 0, u1 = this.L) { let b = 1e9, u = u0; for (let i = 0; i < this.m; i++) { if (this.U[i] < u0 - 5 || this.U[i] > u1 + 5) continue; const d = Math.hypot(this.P[3 * i] - x, this.P[3 * i + 1] - z); if (d < b) { b = d; u = this.U[i]; } } const o = {}; for (let k = 0; k < 4; k++) { this.a(u, o); u = clamp(u + (x - o.x) * o.tx + (z - o.z) * o.tz, 0, this.L); } this.a(u, o); return { u, y: o.y, l: (x - o.x) * o.rx + (z - o.z) * o.rz }; }
}

export class Branches {
  constructor(track) {
    this.track = track; this.list = LY_BRANCHES.map((d) => new Branche(d)); this._p = {}; this._o = {}; this.t = {}; this.vues = new Set();
    this.fork = new Map([[7215, this.nom('A7')], [9830, this.nom('LC')], [31210, this.nom('TA')]]); this.sortie = this.list.filter((b) => b.k === 'part' && b.x >= 0); this.arr = this.list.filter((b) => b.k === 'arr');
  }
  nom(n) { return this.list.find((b) => b.nom === n); }
  versBranche(n, b, voie) {
    const p = this._p; this.track.pointAt(n.s, p); const q = b.proche(p.x + p.rx * n.lat, p.z + p.rz * n.lat, 0, 260);
    Object.assign(n, { mode: 'branche', br: b, u: q.u, bo: q.l, boT: voie, gl: null, ramp: null, exitPlan: null, laneT: 1, hx: 0, h: 0, steer: 0, y: null, dY: (n.y ?? p.y) - q.y }); if (!n.tard) n.blinker = 0;
  }
  // abscisse et latéral vus du périphérique, utiles seulement tout près de lui (collisions, distances)
  vuDuPeriph(n, o, player) {
    const b = n.br, d = b.k === 'part' ? n.u : b.L - n.u; if (d > PRES) { n.s = player.s + (b.k === 'part' ? 60 : 90); n.lat = n.latT = FANTOME; return; }
    let s = b.k === 'part' ? b.s0 + d : b.s0 - d; const p = this._p; for (let k = 0; k < 2; k++) { this.track.pointAt(s, p); s += clamp((o.x - p.x) * p.tx + (o.z - p.z) * p.tz, -12, 12); }
    this.track.pointAt(s, p); n.s = s; n.lat = n.latT = (o.x - p.x) * p.rx + (o.z - p.z) * p.rz;
  }
  spawn(T, b, u) {
    const id = T.pickId(T.rand() < .06), v = b.n > 1 && T.rand() < .5 ? -1.75 : b.n > 1 ? 1.75 : 0, n = T.makeNPC(id, b.s0, { mode: 'branche', br: b, u, bo: v, boT: v, hx: 0 });
    for (const o of T.npcs) if (o.br === b && Math.abs(o.u - u) < (o.len + n.len) / 2 + 12 && Math.abs(o.boT - v) < 2) return;
    const o = b.a(u, this._o); n.v = Math.min(n.v0, o.vmax) * .9; n.lat = n.latT = FANTOME; n.X = { x: o.x + o.rx * v, y: o.y, z: o.z + o.rz * v, a: Math.atan2(o.tx, o.tz), p: 0 }; n.bundle = T.acquire(id); T.npcs.push(n);
  }
  // Les entrées se peuplent bien avant d'être visibles ; ensuite les voitures partent du début de la branche, qui est caché.
  arrivees(T, dt, player) {
    const p = this._p; this.track.pointAt(player.s, p); const px = p.x, pz = p.z, W = T.LV.winA, loin = (o) => Math.hypot(o.x - px, o.z - pz);
    for (const b of this.arr) {
      const d = b.s0 - player.s, P = b.P; b.R ??= (() => { let r = 0; const e = 3 * (b.m - 1); for (let i = 0; i < P.length; i += 3) r = Math.max(r, Math.hypot(P[i] - P[e], P[i + 1] - P[e + 1])); return r; })(); b.act = Math.max(W, 330 + b.R);
      if (d < 25 || d > b.act) { this.vues.delete(b); continue; }
      if (!this.vues.has(b)) { this.vues.add(b); this.t[b.nom] = 1; for (let u = 6; u < b.L - 30; u += 34 + T.rand() * 60) if (loin(b.a(u, this._o)) > 300) this.spawn(T, b, u); continue; }
      this.t[b.nom] -= dt * (T.level === 2 ? 1.8 : T.level === 0 ? .6 : 1); if (this.t[b.nom] > 0) continue; this.t[b.nom] = (b.n > 1 ? 2.2 : 5) + T.rand() * (b.n > 1 ? 3 : 7);
      if (loin(b.a(0, this._o)) > 210 && T.npcs.filter((n) => n.br === b).length < (b.n > 1 ? 9 : 4)) this.spawn(T, b, 0);
    }
  }
  maj(T, dt, player) {
    this.arrivees(T, dt, player); const o = this._o, L = T.npcs.filter((n) => n.mode === 'branche').sort((a, b) => b.u - a.u), p = {}, p2 = {}; this.track.pointAt(player.s, p);
    for (const n of L) {
      const b = n.br; b.a(n.u, o); let v0 = Math.min(n.v0 * 1.12, o.vmax * (n.heavy ? .8 : 1)), gap = 1e9, vl = 0;
      // bout de la route : caché du périphérique presque partout (b.h) ; sinon, tant que le joueur peut le voir, il attend là, comme à un feu
      if (b.k === 'part' && !b.h && n.u > b.L - 90) { b.a(b.L, p2); const x = p2.x - p.x, z = p2.z - p.z; n.bout = Math.hypot(x, z) < 340 && x * p.tx + z * p.tz > -60; if (n.bout) gap = Math.max(.3, b.L - 2 - n.u - n.len / 2); } else n.bout = false;
      for (const q of L) if (q !== n && q.br === b && q.u > n.u && Math.abs(q.bo - n.bo) < (q.wid + n.wid) / 2 + .25) { const g = q.u - n.u - (q.len + n.len) / 2; if (g < gap) { gap = g; vl = q.v; } }
      // celui qui arrive regarde sa future file ; le joueur compte aussi
      if (b.k === 'arr' && b.L - n.u < 90) for (const q of [player, ...T.npcs]) if (q !== n && q.mode !== 'branche' && Math.abs((q.lat ?? 0) - n.lat) < (q.wid + n.wid) / 2 + .5) { const g = q.s - n.s - (q.len + n.len) / 2; if (g > -2 && g < gap) { gap = g; vl = q.v; } }
      if (b.k === 'part' && n.u < PRES) for (const q of T.npcs) if (q.mode !== 'branche' && Math.abs(q.lat - n.lat) < (q.wid + n.wid) / 2 + .2) { const g = q.s - n.s - (q.len + n.len) / 2; if (g > -2 && g < gap && g < 60) { gap = g; vl = q.v; } }
      if (b.k === 'part' && n.u < PRES && Math.abs(player.lat - n.lat) < 1.9) { const g = player.s - n.s - (player.len + n.len) / 2; if (g > -1 && g < gap) { gap = g; vl = player.v; } }
      const des = 2 + n.v * 1.1 + n.v * (n.v - vl) / 5.5; let a = 1.7 * (1 - (n.v / Math.max(v0, .5)) ** 4) - (gap < 120 ? 1.7 * (Math.max(des, 2) / Math.max(gap, .4)) ** 2 : 0); a = clamp(a, -6, 1.7); n.acc = lerp(n.acc, a, Math.min(1, dt * 5)); n.v = Math.max(0, n.v + a * dt); const ds = n.v * dt; n.u += ds;
      let e = n.boT - n.bo; if (Math.abs(e) > .25) for (const q of L) if (q !== n && q.br === b && Math.abs(q.u - n.u) < (q.len + n.len) / 2 + 1.5 && (q.bo - n.bo) * e > 0 && Math.abs(q.bo - n.bo) < (q.wid + n.wid) / 2 + .5) { e = 0; break; }   // pas la place à côté : il attend
      const vm = clamp(n.v * .17, 1.5, 3), vb = clamp(e * 1.1, -vm, vm) * clamp(n.v / 6, 0, 1); n.bo += vb * dt; n.hB = lerp(n.hB || 0, Math.atan2(vb, Math.max(n.v, 3)), Math.min(1, dt * 5)); if (Math.abs(e) < .3 && n.tard) { n.tard = false; n.blinker = 0; }
      b.a(Math.min(n.u, b.L), o); n.dY = (n.dY || 0) * Math.exp(-ds / 22); const y = o.y + n.dY;
      n.X = { x: o.x + o.rx * n.bo, y, z: o.z + o.rz * n.bo, a: Math.atan2(o.tx, o.tz), p: -Math.atan(o.pente) }; n.roll *= .95; n.pitch *= .95; n.steer = clamp(vb * .05, -.2, .2); n.brk = n.acc < -.9; n.hornCd = 5;
      if (b.k === 'arr' && n.u >= b.L - 1.5) { this.insere(T, n); continue; }
      this.vuDuPeriph(n, n.X, player); const far = Math.hypot(n.X.x - p.x, n.X.z - p.z), dv = (n.X.x - p.x) * p.tx + (n.X.z - p.z) * p.tz;
      if (n.u > b.L - n.len / 2 - 6 && b.k === 'part' && !n.bout || far > (b.act ? b.act + 120 : 520) || dv < 0 && far > 130) n.gone = true;
    }
  }
  insere(T, n) {
    const b = n.br, p = this._p, s = b.s0; this.track.pointAt(s, p); const l = (n.X.x - p.x) * p.rx + (n.X.z - p.z) * p.rz, k = b.voie ?? (b.n > 1 ? (n.boT < 0 ? 0 : 1) : this.track.lanesAt(s + 8) - 1);
    Object.assign(n, { mode: 'lane', br: null, X: null, s: s + (n.X.x - p.x) * p.tx + (n.X.z - p.z) * p.tz, lane: k, laneFrom: k, laneTo: k, laneT: 1, lat: l, y: null, dYa: n.X.y - p.y, h: 0, steer: 0, blinker: 0, glV: this.track.glisseA(s) });
  }
}

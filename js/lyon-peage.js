// ============================================================
// Périph' Rush — Lyon : gare de péage du périphérique nord (s 23 966 → 24 003)
//  Sous 30 km/h, la barrière se lève ; trop vite, on l'arrache et la partie est perdue.
//  Les autres voitures jouent le même jeu : télépéage au pas, ou arrêt à la borne puis départ.
// ============================================================
import { MS } from './config.js';
import { lyTab } from './lyon-track.js';
import { PEAGE } from './lyon-nord.js';
import { clamp } from './utils.js';

const SB = PEAGE.s, V = PEAGE.voies, LONG = 2.95, VOIR = 34, SEUIL = MS(33), DUREE = .75;
// couloirs d'en face (abscisse du bras, axe) et bretelle de Saint-Clair : décor, ouverts à l'approche d'une voiture
const FACE = [[23989.2, -13.8], [23989.2, -17.6], [23989.2, -21.7], [23989.2, -25.9]], CLAIR = [[24347.8, 16.9], [24347.8, 20.9], [24347.8, 25.2], [24345.2, -16.2], [24345.2, -20.7], [24345.2, -25.2]];

export class Peage {
  constructor(T, scene, track, traffic, quai) {
    this.T = T; this.track = track; this.traffic = traffic; this.quai = quai; this.n = 0;
    const c = document.createElement('canvas'); c.width = 256; c.height = 16; const g = c.getContext('2d'); g.fillStyle = '#c4211f'; g.fillRect(0, 0, 256, 16); g.fillStyle = '#f2f2ee'; for (const x of [58, 78, 98, 158, 178, 198]) g.fillRect(x, 0, 11, 16);
    const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; this.mat = new T.MeshLambertMaterial({ map: t, emissive: 0xffffff, emissiveMap: t, emissiveIntensity: .12 }); this.geo = new T.BoxGeometry(LONG, .1, .045).translate(LONG / 2, 0, 0);
    const p = {}, bras = (s, l, lg, face) => { track.pointAt(s, p); const x0 = l - (lg / 2 - .12), y = (l < -11 ? lyTab('hN', s) : p.y) + 1.02, G = new T.Group(), m = new T.Mesh(this.geo, this.mat); m.castShadow = true; G.add(m); G.position.set(p.x + p.rx * x0, y, p.z + p.rz * x0); G.rotation.y = Math.atan2(-p.rz, p.rx); G.visible = false; scene.add(G); return { s, l, G, m, a: 0, ouvre: false, tenu: 0, x: p.x + p.rx * l, z: p.z + p.rz * l, face }; };
    this.voies = V.map((l) => bras(SB, l, 3.05, 0)); this.deco = [...FACE, ...CLAIR].map(([s, l]) => bras(s, l, 3.05, 1)); this.vol = null;
    const L = new T.CircleGeometry(.105, 12), MR = new T.MeshBasicMaterial({ color: 0xff2a1c }), MV = new T.MeshBasicMaterial({ color: 0x25f07c }); for (const b of this.voies) { const s = SB + .28, l0 = (PEAGE.ilots[this.voies.indexOf(b) - 1] ?? -11.0); track.pointAt(s, p); for (const [k, m, y] of [['rouge', MR, 2.52], ['vert', MV, 2.2]]) { const f = new T.Mesh(L, m); f.position.set(p.x + p.rx * l0 - p.tx * .05, p.y + y - .2, p.z + p.rz * l0 - p.tz * .05); f.rotation.y = Math.atan2(-p.tx, -p.tz); scene.add(f); b[k] = f; } }
    traffic.peage = this;
    // les voitures d'en face passent la barrière au pas
    const au = this.deco.concat(this.voies[0]); for (const v of quai.voies) if (/^F[01]/.test(v.k)) { const o = {}; for (let i = 0; i < v.V.length; i++) { quai.en(v, Math.min(v.L, i * 6), o); if (this.deco.some((b) => Math.hypot(b.x - o.x, b.z - o.z) < 14)) v.V[i] = Math.min(v.V[i], 5); } for (let i = v.V.length - 2; i >= 0; i--) v.V[i] = Math.min(v.V[i], Math.sqrt(v.V[i + 1] ** 2 + 2 * 1.4 * 6)); } void au;
    for (const b of track.branches.list) if (b.k === 'arr') { let vu = false; for (let i = 0; i < b.m; i++) if (this.deco.some((d) => Math.hypot(d.x - b.P[3 * i], d.z - b.P[3 * i + 1]) < 9)) { b.V[i] = Math.min(b.V[i], 5); vu = true; } if (vu) for (let i = b.m - 2; i >= 0; i--) b.V[i] = Math.min(b.V[i], Math.sqrt(b.V[i + 1] ** 2 + 3.2 * (b.U[i + 1] - b.U[i]))); }
  }
  reset() { for (const b of this.voies) { b.a = 0; b.ouvre = false; b.m.visible = true; b.casse = false; } this.rendre(); }
  voie(lat) { let k = 0, m = 1e9; V.forEach((l, i) => { const e = Math.abs(l - lat); if (e < m) { m = e; k = i; } }); return k; }

  // distance libre devant une voiture du trafic : elle attend que son bras soit levé pour elle
  gap(n, dt) {
    if (n.s > SB + 12) { if (n.pg) n.pg = null; return null; } const av = SB - .9 - n.s - n.len / 2; if (av > 75 || n.s > SB || n.pg?.passe) return null;
    if (n.mode === 'branche') return null; const k = this.voie(n.lat), b = this.voies[k]; n.pg ||= { t: 0, tele: k === 3 || k < 6 && Math.random() < .55, att: 1.4 + Math.random() * 1.9 };
    if (n.pg.ok) { if (b.a > .8) { n.pg.passe = true; return null; } return Math.max(.3, av); }
    const devant = this.traffic.npcs.some((o) => o !== n && o.pg && o.pg.ok && Math.abs(o.lat - n.lat) < 1.6 && o.s - o.len / 2 < SB + .8 && o.s > n.s) || Math.abs(this.js_lat - n.lat) < 1.6 && this.js_s > n.s && this.js_s - 2.5 < SB + .8;
    if (!devant && (n.mode !== 'lane' && n.mode !== 'interfile' || n.pg.tele && av < 16 && n.v < MS(34))) n.pg.ok = true;
    else if (!devant && av < 2.4 && n.v < .7) { n.pg.t += dt; if (n.pg.t > n.pg.att) n.pg.ok = true; }
    return Math.max(.3, av);
  }

  // renvoie vrai si la partie vient d'être perdue
  update(dt, game) {
    const p = game.player, s = p.s, pres = Math.abs(s - SB) < 700; if (this.pres !== pres) { this.pres = pres; for (const b of [...this.voies, ...this.deco]) b.G.visible = pres; } if (game.runId !== this.run) { this.run = game.runId; this.reset(); this.av = s; }
    this.js_s = s; this.js_lat = p.lat; if (!pres) return false;
    const T = this.traffic, k = this.voie(p.lat), nez = s + p.len / 2, cul = s - p.len / 2, NP = T.npcs; let perdu = false;
    // rappels
    for (const [q, t] of [[23380, 'PÉAGE À 600 m'], [23740, '⚠ PÉAGE : RALENTIS'], [23880, '30 km/h MAX POUR LEVER LA BARRIÈRE']]) if (this.av < q && s >= q && s - this.av < 40) game.ui.popup(t, q > 23700 ? 'combo' : ''); this.av = s;
    this.voies.forEach((b, i) => {
      let o = NP.some((n) => n.pg?.ok && Math.abs(n.lat - b.l) < 1.7 && n.s - n.len / 2 < SB + .7 && n.s > SB - 45);
      if (i === k && Math.abs(p.lat - b.l) < 1.9 && game.state === 'running') {
        const d = SB - nez, seul = !NP.some((n) => n.s > s && n.s - n.len / 2 < SB + .7 && Math.abs(n.lat - b.l) < 1.6 && !n.pg?.ok);   // la voiture devant passe d'abord
        if (d > -.3 && d < VOIR && p.v <= SEUIL && seul) { if (!b.ouvre && !b.joueur) game.ui.popup('BARRIÈRE LEVÉE', ''); b.joueur = true; } if (cul > SB + .7 || d > VOIR + 6) b.joueur = false;
        if (b.joueur) o = true;
        if (d <= 0 && cul < SB && b.a < .62 && !b.casse) { b.casse = true; perdu = true; this.arrache(b, p, game); }
      } else if (i !== k) b.joueur = false;
      b.ouvre = o; b.a = clamp(b.a + (o ? dt : -dt) / DUREE, 0, 1);
    });
    // en face et bretelle de Saint-Clair
    if ((this.n++ & 3) === 0) { const L = []; for (const v of this.quai.voies) if (v.k[0] === 'F') for (const c of v.cars) L.push(c.b.group.position); for (const n of NP) if (n.X) L.push(n.X); for (const b of this.deco) b.ouvre = L.some((q) => Math.hypot(q.x - b.x, q.z - b.z) < 9); }
    for (const b of this.deco) b.a = clamp(b.a + (b.ouvre ? dt : -dt) / DUREE, 0, 1);
    for (const b of [...this.voies, ...this.deco]) { const e = b.a * b.a * (3 - 2 * b.a); b.G.rotation.z = e * 1.48; if (b.rouge) { b.rouge.visible = b.a < .8; b.vert.visible = b.a >= .8; } }
    return perdu;
  }
  arrache(b, p, game) {
    const m = b.m, q = new this.T.Vector3(); b.G.updateMatrixWorld(true); m.getWorldPosition(q); const r = b.G.rotation.y; b.G.remove(m); const sc = b.G.parent; m.position.copy(q); m.rotation.set(0, r, 0); sc.add(m); const o = {}; this.track.pointAt(SB, o); const f = Math.max(9, p.v * 1.05);
    this.vol = { m, b, v: [o.tx * f + o.rx * 1.6, 3.4 + p.v * .06, o.tz * f + o.rz * 1.6], w: [2.2, 7.5, 5.1], sol: o.y + .06, t: 0 };
    game.audio.burst?.({ dur: .16, freq: 1900, type: 'bandpass', q: 2.2, gain: .9 }); game.audio.burst?.({ dur: .5, freq: 420, type: 'lowpass', q: .8, gain: .8, sweep: -250 });
    const kmh = Math.round(p.v * 3.6); game.fin = ['BARRIÈRE ARRACHÉE', `Tu es arrivé à ${kmh} km/h au péage : la barrière n’a pas eu le temps de se lever. Il faut passer sous les 30 km/h avant la barrière.`];
  }
  // îlots : de face c'est l'accident, de côté on frotte
  ilot(p) {
    const nez = p.s + p.len / 2, cul = p.s - p.len / 2; if (nez < PEAGE.s0 + 1 || cul > PEAGE.s0 + 35.5) { this.dans = false; return false; } const m = p.wid / 2 + .5; let choc = false;
    for (const c of PEAGE.ilots) { const e = p.lat - c, o = m - Math.abs(e); if (o <= 0) continue; if (!this.dans && o > .1) choc = true; p.lat = c + Math.sign(e || 1) * m; if (p.latVel * e < 0) p.latVel = 0; p.v *= .994; }
    this.dans = true; return choc;
  }
  // le bras arraché continue de voler pendant le ralenti
  vole(dt) {
    const o = this.vol; if (!o) return; o.t += dt; o.v[1] -= 9.8 * dt; const P = o.m.position; P.x += o.v[0] * dt; P.y += o.v[1] * dt; P.z += o.v[2] * dt; if (P.y < o.sol) { P.y = o.sol; o.v[1] *= -.32; o.v[0] *= .7; o.v[2] *= .7; o.w = o.w.map((w) => w * .5); } o.m.rotation.x += o.w[0] * dt; o.m.rotation.y += o.w[1] * dt; o.m.rotation.z += o.w[2] * dt * (P.y > o.sol + .05 ? 1 : 0);
  }
  rendre() { if (this.vol) { const { m, b } = this.vol; m.parent?.remove(m); m.position.set(0, 0, 0); m.rotation.set(0, 0, 0); b.G.add(m); this.vol = null; } }
}

// ============================================================
// Périph' Rush — moteurs (v57) : modèle physique, calculé en continu dans un AudioWorklet.
// Chaque cylindre lâche une bouffée d'échappement (détente brutale puis refoulement du piston) dans son tube ;
// tubes, ligne et silencieux sont des guides d'ondes : les résonances restent en place quand le régime change,
// comme sur une vraie voiture. Admission, distribution, turbo et cognement diesel sont ajoutés à part.
// engineCore est AUTONOME (aucune référence extérieure) : son code est recopié tel quel dans le worklet,
// et sert aussi à précalculer les boucles des véhicules voisins et aux contrôles hors ligne.
// ============================================================

export const MOTEURS = {
  // v64 : électrique — un seul rapport, aucune soupape : seul le sifflement (ev, evf) s'entend
  elec: { ph: [0], a: [0], t: [1], p: 3, m: [1.5, 2.5, 3.5], damp: 0.3, br: 0, me: 0, tu: 0, kn: 0, cr: 0, idle: 500, red: 15000, g: 0, k: [12.6], elec: true },
  // t : tubes (ms) · p : ligne (ms) · m : silencieux (ms) · br : souffle · me : distribution · tu : turbo · kn : cognement diesel · cr : pétarades
  i3: { ph: [0, 1 / 3, 2 / 3], a: [1, 0.93, 0.97], t: [1.5, 1.62, 1.55], p: 5.6, m: [2.9, 4.3, 7.1], damp: 0.30, br: 0.22, me: 0.5, tu: 0.5, kn: 0.05, cr: 0, idle: 830, red: 6000, g: 0.62, k: [7.6, 13.6, 20.5, 28, 36.5, 44] },
  i4: { ph: [0, 0.25, 0.5, 0.75], a: [1, 0.95, 0.98, 0.93], t: [1.45, 1.6, 1.58, 1.47], p: 6.1, m: [3.1, 4.7, 7.9], damp: 0.28, br: 0.2, me: 0.45, tu: 0.45, kn: 0.05, cr: 0, idle: 780, red: 6200, g: 1.0, k: [8, 14.4, 21.8, 30, 39, 48] },
  i4d: { ph: [0, 0.25, 0.5, 0.75], a: [1, 0.95, 0.98, 0.93], t: [1.45, 1.6, 1.58, 1.47], p: 7.4, m: [3.1, 4.7, 7.9], damp: 0.28, br: 0.2, me: 0.55, tu: 0.65, kn: 0.55, cr: 0, idle: 800, red: 4500, g: 1.0, k: [8.6, 17, 27, 37, 47, 58] },   // v58 : diesel d'utilitaire
  i4s: { ph: [0, 0.25, 0.5, 0.75], a: [1, 0.9, 0.97, 0.88], t: [1.25, 1.45, 1.4, 1.3], p: 5.2, m: [2.3, 3.7, 5.9], damp: 0.42, br: 0.24, me: 0.4, tu: 0.7, kn: 0.04, cr: 0.35, idle: 800, red: 6700, g: 1.15, k: [8.2, 14, 21, 29, 37.5, 46.5] },
  v8: { ph: [0, 0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875], bk: [0, 1, 1, 0, 1, 0, 0, 1], a: [1, 0.93, 0.97, 0.9, 0.95, 1, 0.9, 0.96], t: [1.7, 1.9, 1.75, 2.0, 1.85, 1.7, 1.95, 1.8], p: 6.8, m: [2.7, 4.9, 8.6], damp: 0.52, br: 0.26, me: 0.3, tu: 0.25, kn: 0.03, cr: 0.8, idle: 680, red: 7000, g: 1.56, k: [8.8, 14.8, 22.6, 32, 43, 55] },
  moto: { ph: [0, 0.375], a: [1, 0.95], t: [1.0, 1.12], p: 2.6, m: [1.3, 2.1, 3.3], damp: 0.5, br: 0.3, me: 0.7, tu: 0, kn: 0.05, cr: 0.2, idle: 1250, red: 10000, g: 1.0, k: [7, 11, 15, 19, 22.5, 26] },
  scoot: { ph: [0], a: [1], t: [0.8], p: 1.7, m: [0.9, 1.6, 2.4], damp: 0.4, br: 0.35, me: 0.9, tu: 0, kn: 0.08, cr: 0, idle: 1700, red: 8500, g: 0.9, k: null },
  diesel6: { ph: [0, 1 / 6, 2 / 6, 3 / 6, 4 / 6, 5 / 6], a: [1, 0.96, 0.98, 0.95, 1, 0.93], t: [2.2, 2.3, 2.25, 2.35, 2.2, 2.3], p: 8.5, m: [3.9, 6.1, 9.7], damp: 0.3, br: 0.3, me: 0.6, tu: 0.6, kn: 0.7, cr: 0, idle: 600, red: 2200, g: 1.2, k: null },
};

export function engineCore(sr, C, seed) {
  let s = seed || 12345;
  const rnd = () => { s = (s * 1664525 + 1013904223) | 0; return s / 2147483648; };   // -1..1
  const n = C.ph.length, TAU = Math.PI * 2;
  const mk = (ms) => { const len = Math.max(2, Math.round(ms * sr / 1000)); return { b: new Float32Array(len), i: 0, z: 0 }; };
  const tubes = C.t.map(mk), lines = [mk(C.p), mk(C.p * 1.13)], muf = C.m.map(mk), bank = C.bk || C.ph.map(() => 0), two = !!C.bk;
  const last = new Float32Array(n), amp = new Float32Array(n).fill(0.5), clk = new Float32Array(n);
  let nz1 = 0, nz2 = 0, t1 = 0, t2 = 0, ph = 0, r = C.idle, ld = 0.1, m1 = 0, lo = 0, lo2 = 0, hp = 0, hx = 0, wob = 0, tick = 0, kn = 0, k1 = 0, k2 = 0, spool = 0, tp = 0, pop = 0, popN = 0, evp = 0, dc = 0, dcx = 0, bov = 0, bv1 = 0, pl = 0;
  // résonateurs (admission : boîte à air ; bloc : distribution)
  const res = (f, q) => { const w = TAU * f / sr, al = Math.sin(w) / (2 * q), a0 = 1 + al; return { b0: al / a0, a1: -2 * Math.cos(w) / a0, a2: (1 - al) / a0, x1: 0, x2: 0, y1: 0, y2: 0 }; };
  const run = (f, x) => { const y = f.b0 * (x - f.x2) - f.a1 * f.y1 - f.a2 * f.y2; f.x2 = f.x1; f.x1 = x; f.y2 = f.y1; f.y1 = y; return y; };
  const ia = res(170, 1.3), ib = res(430, 1.6), ic = res(980, 1.1), ma = res(2600, 1.4), mb = res(4700, 1.6), ka = res(1500, 1.2), kb = res(700, 1.5);
  const kr = 1 - Math.exp(-1 / (sr * 0.018)), kl = 1 - Math.exp(-1 / (sr * 0.045)), aT = 1 - Math.exp(-TAU * (520 + 900 * C.damp) / sr), aT2 = 1 - Math.exp(-TAU * (1500 + 3200 * C.damp) / sr), aLo = 1 - Math.exp(-TAU * 130 / sr);
  const o = {
    // A : échappement · B : moteur (admission, bloc) ; rpmT, loadT : cibles ; ev : moteur électrique (0..1), evf : fréquence de sifflement
    process(A, B, N, rpmT, loadT, ev, evf, off) {
      for (let i = 0; i < N; i++) {
        r += (rpmT - r) * kr; ld += (loadT - ld) * kl;
        if ((++tick & 255) === 0) wob = wob * 0.9 + rnd() * 0.1;
        const idle = r < 1300 ? 1 - Math.max(0, r - 700) / 600 : 0;
        const rr = r * (1 + wob * (0.004 + 0.02 * Math.max(0, idle)));
        const d = rr / 120 / sr; ph += d; if (ph >= 1) ph -= 1;
        let s0 = 0, s1 = 0, inn = 0, mech = 0;
        nz1 += (rnd() - nz1) * 0.16; nz2 += (nz1 * 3.4 - nz2) * 0.22;      // turbulence : souffle grave, pas de sifflement
        const press = 0.13 + 0.87 * ld;
        for (let c = 0; c < n; c++) {
          let th = ph - C.ph[c]; if (th < 0) th += 1;
          if (th < last[c]) {                                   // ouverture de la soupape d'échappement
            amp[c] = C.a[c] * (1 + rnd() * (0.05 + 0.12 * Math.max(0, idle)));
            clk[c] = 1; kn = 1;
            if (C.cr && ld < 0.2 && r > 2600 && popN > 0 && rnd() > 0.62) { pop = 0.9 + 0.5 * rnd(); popN--; }
          }
          last[c] = th;
          const t = th * 120 / rr;
          let f = 0;
          if (t < 0.02) f = Math.exp(-t / 0.0026) * (1 - Math.exp(-t / 0.0005)) * press * 1.7;
          if (th < 0.27) f += Math.sin(th * 11.6355) * 0.24 * (0.45 + 0.55 * ld);
          f *= amp[c];
          if (pop > 0.02 && c === 0) { f += pop * (0.8 + 0.6 * rnd()); pop *= 0.994; }
          f += f * nz2 * C.br * 0.55 * (0.6 + r / 5000);
          const T = tubes[c]; const y = T.b[T.i]; T.z += (y - T.z) * 0.62; T.b[T.i] = f - T.z * 0.46; if (++T.i >= T.b.length) T.i = 0;
          if (bank[c]) s1 += y; else s0 += y;
          let ti = th - 0.27; if (ti > 0 && ti < 0.29) inn += Math.sin(ti * 10.833) * amp[c];
          if (clk[c] > 0.01) { mech += clk[c] * rnd(); clk[c] *= 0.982; }
        }
        // ligne (une par banc) puis silencieux à trois chambres
        const l0 = lines[0]; let y0 = l0.b[l0.i]; l0.z += (y0 - l0.z) * 0.34; l0.b[l0.i] = s0 - l0.z * 0.42; if (++l0.i >= l0.b.length) l0.i = 0;
        let q = y0;
        if (two) { const l1 = lines[1]; const y1 = l1.b[l1.i]; l1.z += (y1 - l1.z) * 0.34; l1.b[l1.i] = s1 - l1.z * 0.42; if (++l1.i >= l1.b.length) l1.i = 0; q = y0 + y1 * 0.86; }
        let mu = 0;
        for (let k = 0; k < 3; k++) { const M = muf[k]; const y = M.b[M.i]; M.z += (y - M.z) * C.damp; M.b[M.i] = q + M.z * (k === 1 ? -0.38 : 0.34); if (++M.i >= M.b.length) M.i = 0; mu += M.z * (k === 0 ? 0.5 : 0.36); }
        const x = mu + q * 0.10 * C.damp * 2;
        lo += (x - lo) * aLo; lo2 += (lo - lo2) * 0.0016;           // grave du bout de ligne, sans la composante continue
        const rad = (x - m1) * 5.2; m1 = x;                          // rayonnement : dérivée du débit
        t1 += (rad - t1) * aT; t2 += (t1 - t2) * aT2;                 // l'oreille est derrière la voiture : l'aigu se perd vite
        let e = t2 * 1.9 + (lo - lo2) * 0.62;
        e = e / (1 + Math.abs(e) * 0.35);
        A[off + i] = e * C.g * 0.62;
        // moteur : admission (souffle pulsé), distribution, cognement, turbo
        const iw = inn * (0.12 + 0.88 * ld) * (0.35 + r / 6500) * 0.42;
        const xi = iw * (0.8 + 0.6 * nz2);
        let b = run(ia, xi) * 0.9 + run(ib, xi) * 0.55 + run(ic, xi) * 0.22;
        const xm = mech * C.me * (0.03 + r / 90000);
        b += run(ma, xm) * 0.8 + run(mb, xm) * 0.5;
        kn *= 0.9945; const xk = kn * kn * rnd() * C.kn * (0.5 + 0.5 * ld); b += run(ka, xk) * 0.9 + run(kb, xk) * 0.7;
        const want = ld * Math.min(1, r / 3000); spool += (want - spool) * (want > spool ? 3.2 : 1.6) / sr;
        if (C.tu) {
          tp += TAU * (3800 + 5200 * spool) / sr; if (tp > TAU) tp -= TAU; b += (Math.sin(tp) * 0.010 + rnd() * 0.012) * spool * C.tu;
          if (pl > 0.6 && ld < 0.35 && spool > 0.45) { bov = spool; pl = 0; } if (ld > 0.7) pl = ld;
          if (bov > 0.01) { bov *= 0.99985; const w = rnd(); bv1 += (w - bv1) * 0.35; b += (w - bv1) * bov * bov * 0.05 * C.tu; }
        }
        if (ev > 0.001) { evp += TAU * evf / sr; if (evp > 1e4) evp -= TAU * 1000; b += (Math.sin(evp) * 0.6 + Math.sin(evp * 2.01) * 0.25 + Math.sin(evp * 6.02) * 0.18) * ev * 0.03; }
        dc = b - dcx + 0.996 * dc; dcx = b; B[off + i] = dc * 0.85;
      }
    },
    lift() { if (C.cr) popN = 2 + Math.round((rnd() + 1) * 3 * C.cr); },
    set(rpm, load) { r = rpm; ld = load; },
  };
  return o;
}

// code du worklet : engineCore recopié + processeur
export function workletSource() {
  return `const engineCore=${engineCore.toString()};
class PeriphMoteur extends AudioWorkletProcessor{constructor(o){super();this.c=o.processorOptions.cfg;this.e=engineCore(sampleRate,this.c,77);this.rpm=this.c.idle;this.load=0;this.ev=0;this.evf=200;this.on=true;this.lift=0;
this.port.onmessage=(m)=>{const d=m.data;if(d.cfg){this.c=d.cfg;this.e=engineCore(sampleRate,d.cfg,77);return}if(d.stop){this.on=false;return}if(d.lift)this.e.lift();if(d.rpm!==undefined){this.rpm=d.rpm;this.load=d.load;this.ev=d.ev||0;this.evf=d.evf||200}}}
process(i,o){const A=o[0][0],B=o[0][1]||o[0][0];this.e.process(A,B,A.length,this.rpm,this.load,this.ev,this.evf,0);return this.on}}
registerProcessor('periph-moteur',PeriphMoteur);`;
}

// ------------------------------------------------------------
// Boîte de vitesses : régime et rapport à partir de la vitesse (sert au son, au compte-tours et aux à-coups)
// ------------------------------------------------------------
export class Transmission {
  constructor(type) { this.setType(type); }
  setType(type) { this.type = type; this.M = MOTEURS[type] || MOTEURS.i4; this.gear = 1; this.rpm = this.M.idle; this.shiftT = 0; this.hold = 0; this.thr = 0; this.load = 0; this.wob = 0; }
  // v en m/s ; renvoie 'up' | 'down' | null
  update(dt, v, throttle, brake, reserve = 1) {
    const M = this.M, kmh = v * 3.6; let ev = null;
    this.thr += (throttle - this.thr) * Math.min(1, dt * (throttle > this.thr ? 5 : 8));
    const demand = this.thr * (0.3 + 0.7 * Math.min(1, Math.max(0, reserve)));    // proche de la vitesse maxi, le moteur ne force plus autant
    if (!M.k) {                                                                 // variateur (scooter)
      const t = kmh < 3 ? M.idle + this.thr * 1500 : 3300 + demand * 3000 + Math.min(kmh, 140) * 13;
      this.rpm += (t - this.rpm) * Math.min(1, dt * 4); this.load = demand; return null;
    }
    this.hold = Math.max(0, this.hold - dt); this.shiftT = Math.max(0, this.shiftT - dt);
    const at = (g) => kmh / M.k[g - 1] * 1000, up = M.idle * 1.9 + (M.red * 0.86 - M.idle * 1.9) * Math.pow(demand, 1.7), dn = M.idle * 1.55 + (M.red * 0.36 - M.idle * 1.55) * demand;
    if (!this.hold) {
      if (this.gear < M.k.length && at(this.gear) > up && at(this.gear + 1) > M.idle * 1.45) { this.gear++; this.shiftT = 0.19; this.hold = 0.55; ev = 'up'; }
      else if (this.gear > 1 && at(this.gear) < Math.min(dn, up * 0.62) && at(this.gear - 1) < M.red * 0.8) { this.gear--; this.shiftT = 0.14; this.hold = brake > 0.2 ? 0.3 : 0.45; ev = 'down'; }
    }
    let t = at(this.gear);
    if (this.gear === 1) t = Math.max(t, M.idle + this.thr * 1300 * Math.max(0, 1 - kmh / 20));   // embrayage qui patine au démarrage
    t = Math.max(M.idle, Math.min(M.red, t));
    this.rpm += (t - this.rpm) * Math.min(1, dt * (this.shiftT > 0 ? 13 : 9));
    this.load = this.shiftT > 0 ? 0.12 * demand : demand;
    return ev;
  }
}

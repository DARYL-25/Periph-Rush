// ============================================================
// Périph' Rush — audio (v57, refait de zéro) · 100 % synthétisé, aucun enregistrement
// Moteur : modèle physique en continu (moteur-son.js, AudioWorklet). Bruitages : sons.js, calculés au chargement.
// Mélange pensé comme une vraie voiture : à 70 km/h, ce sont les pneus qu'on entend ; le moteur ressort quand on accélère,
// le vent prend le dessus passé 100 km/h. Vue intérieure : tout ce qui vient du dehors est étouffé, le grave reste.
// ============================================================
import { MOTEURS, engineCore, workletSource, Transmission } from './moteur-son.js';
import { SR, B, COUPS, klaxon, boucleMoteur } from './sons.js';

const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
// voix des véhicules voisins : [type, régime, charge, cycles]
const VOIX = { auto: ['i4', 1850, 0.3, 24], camion: ['diesel6', 1250, 0.6, 18], moto: ['moto', 4300, 0.45, 60], scoot: ['scoot', 5600, 0.5, 80] };
const SIRENES = { police: [435, 580, 0.55], pompiers: [435, 488, 0.6], samu: [435, 651, 0.5], smur: [435, 651, 0.5] };   // deux-tons réglementaires français

export class GameAudio {
  constructor() {
    this.ctx = null; this.enabled = true; this.engineOn = false;
    this.env = { tunnel: 0, wet: 0, cockpit: false };
    this.pcm = {}; this.buf = {}; this.vehType = 'i4'; this.surface = 'enrobe';
    // les bruitages se calculent par petites tranches derrière l'écran de chargement
    const L = [...Object.keys(COUPS).map((k) => [k, () => COUPS[k]()]), ...['route_bas', 'route_haut', 'vent', 'passage', 'ville', 'crissement', 'raclage', 'eau', 'pluie', 'pluie_toit'].map((k) => [k, () => B[k]()]),
      ['kl_auto', () => klaxon([420, 510])], ['kl_auto2', () => klaxon([392, 494], { brillance: 2200 })], ['kl_aigu', () => klaxon([440, 554], { brillance: 3100 })], ['kl_moto', () => klaxon([466], { brillance: 3400, dur: 0.38 })], ['kl_pl', () => klaxon([185, 233, 277], { brillance: 1300, dur: 0.42 })],
      ...Object.keys(VOIX).map((k) => ['v_' + k, () => boucleMoteur(...VOIX[k])])];
    this.pretes = false;
    const next = () => { const t = L.shift(); if (!t) { this.pretes = true; return; } this.pcm[t[0]] = t[1](); if (this.ctx) this.install(t[0]); setTimeout(next, 12); };
    if (typeof window !== 'undefined') setTimeout(next, 200);
  }

  unlock() {
    if (this.ctx) { if (this.ctx.state === 'suspended') this.ctx.resume(); return; }
    try { this.ctx = new (window.AudioContext || window.webkitAudioContext)({ latencyHint: 'interactive' }); } catch (e) { return; }
    const ctx = this.ctx, G = (v = 0) => { const g = ctx.createGain(); g.gain.value = v; return g; }, F = (type, f, q = 0.7, g = 0) => { const b = ctx.createBiquadFilter(); b.type = type; b.frequency.value = f; b.Q.value = q; b.gain.value = g; return b; };
    this._G = G; this._F = F;
    this.master = G(this.enabled ? 0.9 : 0);
    const lim = ctx.createDynamicsCompressor(); lim.threshold.value = -14; lim.knee.value = 12; lim.ratio.value = 5; lim.attack.value = 0.004; lim.release.value = 0.18;
    this.master.connect(lim).connect(ctx.destination);
    this.dry = G(1); this.dry.connect(this.master);
    this.verb = ctx.createConvolver(); this.verb.buffer = this.makeIR(1.9);
    this.verbGain = G(0); this.verb.connect(this.verbGain).connect(this.master);
    this.out = G(1); this.out.connect(this.dry); this.out.connect(this.verb);
    const nb = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate), d = nb.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; this.noiseBuf = nb;
    // — moteur : canal 0 échappement, canal 1 bloc et admission —
    const sp = ctx.createChannelSplitter(2); this.motIn = sp;
    this.exhF = F('lowpass', 3000); this.exhB = F('peaking', 95, 0.9, 3); this.exhG = G(); this.intF = F('lowpass', 5000); this.intG = G();
    const h0 = F('highpass', 32), h1 = F('highpass', 45);
    sp.connect(h0, 0); sp.connect(h1, 1);
    h0.connect(this.exhB).connect(this.exhF).connect(this.exhG).connect(this.out); h1.connect(this.intF).connect(this.intG).connect(this.out);
    this.startMotor();
    // — boucles permanentes : [filtre, gain] —
    this.L = {};
    const lp = (k, dest, f) => { const flt = f || F('lowpass', 18000), g = G(); flt.connect(g).connect(dest); this.L[k] = { in: flt, f: flt, g, src: null }; };
    lp('route_bas', this.out); lp('route_haut', this.out); lp('eau', this.out); lp('vent', this.dry); lp('pluie', this.dry); lp('pluie_toit', this.dry); lp('ville', this.dry); lp('crissement', this.out); lp('raclage', this.out);
    // — véhicules voisins —
    this.voicePool = [];
    for (let i = 0; i < 4; i++) {
      const f = F('lowpass', 1400), pan = ctx.createStereoPanner ? ctx.createStereoPanner() : G(1); f.connect(pan).connect(this.out);
      const v = { f, pan, s: {}, w: 0 }; for (const k of ['auto', 'camion', 'moto', 'scoot', 'passage']) { const g = G(); g.connect(f); v.s[k] = { g, src: null }; }
      this.voicePool.push(v);
    }
    // — sirène : haut-parleur à pavillon —
    this.sirOsc = ctx.createOscillator(); this.sirOsc.type = 'square'; this.sirOsc2 = ctx.createOscillator(); this.sirOsc2.type = 'sawtooth'; this.sirOsc2.detune.value = 5;
    const sh = ctx.createWaveShaper(); { const c = new Float32Array(512); for (let i = 0; i < 512; i++) c[i] = Math.tanh((i / 255.5 - 1) * 2.2); sh.curve = c; }
    this.sirF = F('lowpass', 3200); this.sirPan = ctx.createStereoPanner ? ctx.createStereoPanner() : G(1); this.sirGain = G(); const sm = G(0.5), echo = ctx.createDelay(0.5), eg = G(0.22); echo.delayTime.value = 0.13;
    this.sirOsc.connect(sm); this.sirOsc2.connect(sm); sm.connect(sh).connect(F('highpass', 420)).connect(this._bp = F('peaking', 1350, 1.2, 9)); this._bp.connect(this.sirF).connect(this.sirGain).connect(this.sirPan).connect(this.out); this.sirGain.connect(echo).connect(eg).connect(this.sirPan);
    this.sirOsc.start(); this.sirOsc2.start(); this.sirT = 0;
    this.engineOn = true;
    for (const k in this.pcm) this.install(k);
  }
  // crée le tampon audio d'un bruitage et branche les boucles qui l'attendaient
  install(k) {
    const chs = this.pcm[k], b = this.ctx.createBuffer(chs.length, chs[0].length, SR); chs.forEach((a, i) => b.getChannelData(i).set(a)); this.buf[k] = b;
    const loop = (dest) => { const s = this.ctx.createBufferSource(); s.buffer = b; s.loop = true; s.connect(dest); s.start(0, Math.random() * b.duration); return s; };
    if (this.L[k]) this.L[k].src = loop(this.L[k].in);
    const v = k === 'passage' ? k : k.startsWith('v_') ? k.slice(2) : null;
    if (v) for (const p of this.voicePool) p.s[v].src = loop(p.s[v].g);
  }
  async startMotor() {
    const ctx = this.ctx, cfg = () => MOTEURS[this.vehType] || MOTEURS.i4;
    try {
      const url = URL.createObjectURL(new Blob([workletSource()], { type: 'text/javascript' }));
      await ctx.audioWorklet.addModule(url); URL.revokeObjectURL(url);
      const n = new AudioWorkletNode(ctx, 'periph-moteur', { numberOfInputs: 0, numberOfOutputs: 1, outputChannelCount: [2], processorOptions: { cfg: cfg() } });
      n.connect(this.motIn); this.motor = { set: (m) => n.port.postMessage(m), cfg: (c) => n.port.postMessage({ cfg: c }) };
    } catch (e) {                                              // vieux navigateur : même modèle, calculé sur le fil principal
      const n = ctx.createScriptProcessor(1024, 0, 2); let core = engineCore(ctx.sampleRate, cfg(), 77), p = { rpm: 800, load: 0 };
      n.onaudioprocess = (ev) => { const o = ev.outputBuffer; core.process(o.getChannelData(0), o.getChannelData(1), o.length, p.rpm, p.load, p.ev || 0, p.evf || 200, 0); };
      n.connect(this.motIn); this.motor = { set: (m) => { if (m.lift) core.lift(); if (m.rpm !== undefined) p = m; }, cfg: (c) => { core = engineCore(ctx.sampleRate, c, 77); } };
    }
  }

  // réponse de tunnel : premières réflexions sur les piédroits et la dalle, puis queue qui s'assombrit
  makeIR(sec) {
    const ctx = this.ctx, sr = ctx.sampleRate, n = Math.floor(sr * sec), ir = ctx.createBuffer(2, n, sr);
    for (let c = 0; c < 2; c++) {
      const d = ir.getChannelData(c); let y = 0;
      for (let i = 0; i < n; i++) { const t = i / sr, k = 0.6 * Math.exp(-t / 0.35) + 0.05; y += ((Math.random() * 2 - 1) - y) * k; d[i] = y * Math.exp(-t / 0.42) * Math.min(1, t / 0.02) * 0.5; }
      for (const [ms, g] of [[11, 0.5], [17, -0.4], [23, 0.36], [31, 0.28], [44, -0.22], [58, 0.18]]) d[Math.floor((ms + c * 1.7) * sr / 1000)] += g;
    }
    return ir;
  }
  setEnabled(on) { this.enabled = on; if (this.master) this.master.gain.value = on ? 0.9 : 0; if (!on && window.speechSynthesis) speechSynthesis.cancel(); }
  setEnv({ tunnel = 0, wet = 0, cockpit = false }) {
    this.env = { tunnel, wet, cockpit }; if (!this.ctx) return;
    const t = this.ctx.currentTime; this.verbGain.gain.setTargetAtTime(tunnel ? (cockpit ? 0.35 : 0.75) : 0, t, 0.25);
  }
  setVehicle(type) { if (this.vehType === type) return; this.vehType = type; this.motor?.cfg(MOTEURS[type] || MOTEURS.i4); this.tr = null; }
  to(p, v, tc = 0.06) { p.setTargetAtTime(v, this.ctx.currentTime, tc); }

  // v, vmax en m/s · throttle 0..1 · tr : transmission du joueur (régime, rapport, charge)
  engine(v, vmax, throttle, dt = 0.016, tr = null, hyb = false) {
    if (!this.ctx || !this.engineOn) return;
    if (!tr) { tr = this.tr || (this.tr = new Transmission(this.vehType)); tr.update(dt, v, throttle, 0, 1 - Math.pow(v / vmax, 2.2)); }
    const kmh = v * 3.6, ck = this.env.cockpit, M = tr.M, load = tr.load;
    if (this._ld > 0.55 && load < 0.3 && tr.shiftT <= 0) this.motor?.set({ lift: 1 });
    this._ld = load;
    // hybride : électrique seul à faible allure et faible charge
    const el = M.elec ? 1 : hyb ? clamp(1 - Math.max(kmh - 38, 0) / 22, 0, 1) * clamp(1.5 - load * 1.8, 0, 1) : 0;
    this.motor?.set({ rpm: tr.rpm, load, ev: M.elec ? Math.min(1, kmh / 12) * (0.30 + 0.7 * load) : hyb ? 0.35 + 0.65 * Math.max(el, load) : 0, evf: M.elec ? 90 + kmh * 9 : 60 + kmh * 11 });
    const th = 1 - el;
    this.to(this.exhF.frequency, (ck ? 420 : 1900) + load * (ck ? 700 : 3600)); this.to(this.exhB.gain, (ck ? 5 : 2) + load * 3, 0.1);
    this.to(this.exhG.gain, th * (ck ? 1.0 : 1.25)); this.to(this.intF.frequency, ck ? 1500 + load * 1200 : 3800); this.to(this.intG.gain, (ck ? 0.8 : 0.42));
    // roulement : l'énergie croît vite avec la vitesse ; béton plus sonore, enrobé neuf plus feutré
    const x = clamp(kmh / 70, 0, 2.4), e = Math.pow(x, 1.45), sk = { neuf: 0.72, enrobe: 1, beton: 1.4 }[this.surface] || 1, L = this.L;
    this.to(L.route_bas.g.gain, e * (ck ? 0.36 : 0.2) * (0.6 + 0.4 * sk), 0.15); this.to(L.route_haut.g.gain, e * (ck ? 0.13 : 0.24) * sk * (1 - 0.35 * this.env.wet), 0.15);
    this.to(L.route_haut.f.frequency, ck ? 900 : 1500 + 3600 * clamp(x, 0, 1.6), 0.2);
    if (L.route_haut.src) { const r = 0.86 + 0.16 * clamp(x, 0, 2); this.to(L.route_haut.src.playbackRate, r, 0.3); }
    this.to(L.eau.g.gain, Math.pow(x, 1.7) * this.env.wet * (ck ? 0.1 : 0.26), 0.2); this.to(L.eau.f.frequency, ck ? 1800 : 9000, 0.3);
    // vent : négligeable en ville, dominant sur voie rapide
    this.gustT = (this.gustT || 0) + dt; const gust = 0.85 + 0.15 * Math.sin(this.gustT * 0.7) * Math.sin(this.gustT * 1.9 + 1), w = clamp(kmh / 130, 0, 1.5);
    this.to(L.vent.g.gain, Math.pow(w, 2.5) * gust * (ck ? 0.34 : 0.5), 0.2); this.to(L.vent.f.frequency, ck ? 700 + 900 * w : 1200 + 3000 * w, 0.3);
    if (L.vent.src) this.to(L.vent.src.playbackRate, 0.85 + 0.3 * w, 0.4);
  }
  // joue un bruitage ponctuel
  play(k, { gain = 0.5, rate = 1, pan = 0, dest = null, when = 0, lp = 0 } = {}) {
    const b = this.buf[k]; if (!this.ctx || !this.enabled || !b) return null;
    const ctx = this.ctx, s = ctx.createBufferSource(), g = ctx.createGain(); s.buffer = b; s.playbackRate.value = rate; g.gain.value = gain; let n = s;
    if (lp) { const f = this._F('lowpass', lp); n.connect(f); n = f; }
    n.connect(g); let o = g; if (pan && ctx.createStereoPanner) { const p = ctx.createStereoPanner(); p.pan.value = clamp(pan, -1, 1); g.connect(p); o = p; }
    o.connect(dest || this.out); s.start(ctx.currentTime + when); s.onended = () => o.disconnect(); return s;
  }
  shift(kind = 'up') { if (this.env.cockpit) this.play('boite', { gain: kind === 'up' ? 0.14 : 0.09, rate: 0.9 + Math.random() * 0.2 }); }
  // roue sur un joint (feel.js appelle une fois par essieu)
  joint(amp = 1) {
    const ck = this.env.cockpit, g = (0.22 + amp * 0.38) * (ck ? 1.15 : 0.8), r = 0.92 + Math.random() * 0.16;
    this.play('joint', { gain: g, rate: r, lp: ck ? 700 : 0 });
  }
  thump() { this.joint(0.8); }
  splash(k = 1) { this.play('eclabousse', { gain: 0.25 + 0.4 * k, rate: 0.9 + Math.random() * 0.2, lp: this.env.cockpit ? 1600 : 0 }); }
  whoosh(pan = 0) { this.play('souffle', { gain: 0.4, rate: 1.1, pan }); }
  nearMiss() { this.play('souffle', { gain: this.env.cockpit ? 0.45 : 0.65, rate: 0.9 + Math.random() * 0.2, lp: this.env.cockpit ? 900 : 0 }); }
  scrape() { this.play('tole', { gain: 0.5, rate: 0.9 + Math.random() * 0.3 }); }
  // frottement continu contre la glissière
  scraping(on, v = 0) { if (!this.ctx) return; const L = this.L.raclage; this.to(L.g.gain, on && this.enabled ? clamp(v / 25, 0.15, 1) * (this.env.cockpit ? 0.4 : 0.55) : 0, 0.04); this.to(L.f.frequency, this.env.cockpit ? 1800 : 7000, 0.1); if (L.src) this.to(L.src.playbackRate, 0.75 + clamp(v / 40, 0, 0.6), 0.1); }
  flash() { this.play('tic', { gain: 0.35, rate: 0.8, dest: this.dry }); }
  crash(severity) {
    const s = clamp(severity, 0.1, 1); this.play(s > 0.35 ? 'choc' : 'tole', { gain: 0.45 + s * 0.6, rate: 1.12 - s * 0.2 });
    if (s > 0.7) this.play('joint', { gain: 1, rate: 0.6 });
  }

  // pneus : crissement en dérive, pulsations de l'ABS dans la pédale
  tires(slip, abs, v, dt = 0.016) {
    if (!this.ctx) return; this.v = v;
    const L = this.L.crissement, k = clamp((slip - 0.05) * 7, 0, 1) * Math.min(1, v / 8) * (1 - 0.75 * this.env.wet), g = Math.max(k * 0.42, abs && v > 4 ? 0.10 * (1 - this.env.wet) : 0);
    this.to(L.g.gain, this.enabled ? g * (this.env.cockpit ? 0.6 : 1) : 0, 0.05); this.to(L.f.frequency, this.env.cockpit ? 1600 : 6000, 0.1); if (L.src) this.to(L.src.playbackRate, 0.88 + clamp(v / 60, 0, 0.35), 0.08);
    this.absT = (this.absT || 0) - dt; if (abs && v > 2 && this.absT <= 0) { this.absT = 0.075; this.play('boite', { gain: this.env.cockpit ? 0.26 : 0.12, rate: 0.75 + Math.random() * 0.12 }); }
  }
  // véhicules proches : [{ id, dist, pan, doppler, rpm, moto, scoot, heavy, v, acc }]
  voices(list) {
    if (!this.ctx) return; const ck = this.env.cockpit;
    this.voicePool.forEach((p, i) => {
      const o = this.enabled ? list[i] : null; if (!o) { for (const k in p.s) this.to(p.s[k].g.gain, 0, 0.12); p.id = null; return; }
      if (p.id !== o.id) { p.id = o.id; p.v = o.v; }
      const ty = o.moto ? (o.scoot ? 'scoot' : 'moto') : o.heavy ? 'camion' : 'auto', near = Math.min(1, 2.6 / Math.max(2.6, o.dist)), ref = VOIX[ty][1], r = clamp(o.rpm / ref * o.doppler, 0.45, 1.9), ld = 0.55 + 0.45 * clamp((o.acc || 0) / 1.5, 0, 1);
      const eg = { auto: 0.16, camion: 0.5, moto: 0.55, scoot: 0.4 }[ty];
      for (const k in p.s) { const S = p.s[k]; if (k === 'passage') { this.to(S.g.gain, near * Math.pow(clamp(o.v / 20, 0, 1.8), 1.5) * (o.heavy ? 0.75 : o.moto ? 0.12 : 0.42), 0.08); if (S.src) this.to(S.src.playbackRate, clamp((0.8 + o.v * 0.011) * o.doppler * (o.heavy ? 0.82 : 1), 0.5, 1.8), 0.05); } else { this.to(S.g.gain, k === ty ? near * eg * ld : 0, 0.08); if (k === ty && S.src) this.to(S.src.playbackRate, r, 0.06); } }
      this.to(p.f.frequency, (500 + 6500 * near) * (ck ? 0.16 : 1), 0.08); if (p.pan.pan) this.to(p.pan.pan, clamp(o.pan, -1, 1), 0.06);
      // poids lourd qui s'arrête : purge des freins à air
      if (o.heavy && p.v > 0.8 && o.v <= 0.8 && near > 0.12) this.burst({ dur: 0.7, freq: 2600, type: 'highpass', gain: 0.10 * near, dest: this.out });
      p.v = o.v;
    });
  }
  rain(a) { if (!this.ctx) return; const ck = this.env.cockpit; this.to(this.L.pluie.g.gain, a * (ck ? 0.10 : 0.34), 0.4); this.to(this.L.pluie.f.frequency, ck ? 1500 : 14000, 0.4); this.to(this.L.pluie_toit.g.gain, a * (ck ? 0.42 : 0), 0.4); }
  // v88 : roulement d'un train proche (grondement, souffle, passage des essieux sur les joints)
  train(a, pan = 0, v = 20) {
    if (!this.ctx) return; const ctx = this.ctx; let t = this._tr; if (!t) { if (a < .01) return; const s = ctx.createBufferSource(); s.buffer = this.noiseBuf; s.loop = true; t = this._tr = { g: this._G(), b: this._F('lowpass', 170, .8), h: this._F('bandpass', 950, .6), hg: this._G(.10), p: ctx.createStereoPanner ? ctx.createStereoPanner() : this._G(1), n: 0 }; s.connect(t.b).connect(t.g); s.connect(t.h).connect(t.hg).connect(t.g); t.g.connect(t.p).connect(this.out); s.start(); }
    this.to(t.g.gain, this.enabled ? a * (this.env.cockpit ? .55 : .95) : 0, .15); this.to(t.h.frequency, 700 + v * 22, .3); if (t.p.pan) this.to(t.p.pan, pan, .15);
    if (a > .08 && ctx.currentTime > t.n) { t.n = ctx.currentTime + 18.7 / Math.max(8, v) * (t.k = !t.k ? .16 : .84); this.burst({ dur: .07, freq: 150, type: 'lowpass', q: 1.2, gain: a * .5 }); }
  }
  cityBed(level = 1, hour = 14) { if (!this.ctx) return; this.to(this.L.ville.g.gain, this.enabled ? 0.10 * level * (hour < 6 || hour > 22.5 ? 0.45 : 1) * (this.env.cockpit ? 0.35 : 1) : 0, 1); }
  stopEngine() {
    if (!this.ctx) return; this.playerHorn(false); this.setStation('off');
    for (const g of [this.exhG, this.intG, ...Object.values(this.L).map((l) => l.g)]) this.to(g.gain, 0, 0.2);
    this.voices([]);
  }
  // souffle utilitaire (grêle, purge d'air)
  burst({ dur = 0.3, freq = 800, type = 'bandpass', q = 1, gain = 0.3, sweep = 0, rate = 1, dest = null }) {
    if (!this.ctx || !this.enabled) return; const ctx = this.ctx, src = ctx.createBufferSource(); src.buffer = this.noiseBuf; src.playbackRate.value = rate;
    const f = this._F(type, freq, q), g = ctx.createGain(), t = ctx.currentTime; g.gain.setValueAtTime(gain, t); g.gain.exponentialRampToValueAtTime(0.0008, t + dur); if (sweep) f.frequency.exponentialRampToValueAtTime(Math.max(40, freq + sweep), t + dur);
    src.connect(f).connect(g).connect(dest || this.out); src.start(t, Math.random()); src.stop(t + dur + 0.05);
  }

  // ---------- avertisseurs ----------
  corne(k, { rate = 1, vol = 0.2, pan = 0, dist = 5, far = false } = {}) {
    const b = this.buf[k]; if (!b) return null; const ctx = this.ctx, s = ctx.createBufferSource(); s.buffer = b; s.loop = true; const t = ctx.currentTime;
    s.playbackRate.setValueAtTime(rate * 0.93, t); s.playbackRate.setTargetAtTime(rate, t, k === 'kl_pl' ? 0.07 : 0.015);       // la membrane met un instant à trouver sa note
    const f = this._F('lowpass', clamp(16000 / (1 + dist * 0.09), 900, 9000) * (this.env.cockpit && far ? 0.35 : 1)), g = ctx.createGain(); g.gain.value = 0.0001; s.connect(f).connect(g); let o = g;
    if (ctx.createStereoPanner) { const p = ctx.createStereoPanner(); p.pan.value = clamp(pan, -1, 1); g.connect(p); o = p; } o.connect(this.out); s.start(t, Math.random() * 0.9); return { s, g, o, vol };
  }
  hornAt(type = 'horn', pan = 0, dist = 10) {
    if (!this.ctx || !this.enabled) return; const pl = type === 'airhorn', mo = type === 'mhorn', k = pl ? 'kl_pl' : mo ? 'kl_moto' : ['kl_auto', 'kl_auto2', 'kl_aigu'][Math.random() * 3 | 0];
    const c = this.corne(k, { rate: 0.95 + Math.random() * 0.1, vol: clamp((pl ? 4.2 : 2.6) / (6 + dist), 0, 0.42), pan, dist, far: true }); if (!c) return;
    const t = this.ctx.currentTime, r = Math.random(), P = mo ? [[0, 0.12], [0.2, 0.16]] : r < 0.4 ? [[0, 0.14]] : r < 0.65 ? [[0, 0.13], [0.24, 0.2]] : [[0, 0.45 + Math.random() * 0.7]]; let end = 0;
    for (const [a, l] of P) { c.g.gain.setTargetAtTime(c.vol, t + a, pl ? 0.03 : 0.008); c.g.gain.setTargetAtTime(0.0001, t + a + l, 0.022); end = a + l; }
    c.s.stop(t + end + 0.3); c.s.onended = () => c.o.disconnect();
  }
  horn(far = false) { this.hornAt('horn', 0, far ? 40 : 8); }
  playerHorn(on, moto = false) {
    if (!this.ctx) return; const t = this.ctx.currentTime;
    if (on && this.enabled && !this._ph) { const c = this.corne(moto ? 'kl_moto' : 'kl_auto', { dist: this.env.cockpit ? 25 : 6 }); if (!c) return; c.g.gain.setTargetAtTime(this.env.cockpit ? 0.26 : 0.36, t, 0.008); this._ph = c; }
    else if (!on && this._ph) { const c = this._ph; this._ph = null; c.g.gain.cancelScheduledValues(t); c.g.gain.setTargetAtTime(0.0001, t, 0.02); c.s.stop(t + 0.25); c.s.onended = () => c.o.disconnect(); }
  }
  // ---------- sirènes ----------
  siren(level, doppler = 1, pan = 0, dt = 0.016, kind = 'police') {
    if (!this.ctx) return; const S = SIRENES[kind] || SIRENES.police; this.sirT += dt;
    const f = (Math.floor(this.sirT / S[2]) % 2 ? S[1] : S[0]) * doppler, k = clamp(level / 0.16, 0, 1);
    this.to(this.sirOsc.frequency, f, 0.006); this.to(this.sirOsc2.frequency, f, 0.006); this.to(this.sirF.frequency, (700 + 3600 * k) * (this.env.cockpit ? 0.45 : 1), 0.15);
    this.to(this.sirGain.gain, this.enabled ? k * 0.15 : 0, 0.1); if (this.sirPan.pan) this.to(this.sirPan.pan, clamp(pan, -1, 1), 0.1);
  }
  distantSiren(kind = 'pompiers') {
    if (!this.ctx || !this.enabled) return; const ctx = this.ctx, t = ctx.currentTime, dur = 16, S = SIRENES[kind] || SIRENES.police, o = ctx.createOscillator(), f = this._F('lowpass', 500), h = this._F('peaking', 900, 1, 6), g = ctx.createGain(), p = ctx.createStereoPanner ? ctx.createStereoPanner() : ctx.createGain();
    o.type = 'square'; o.connect(h).connect(f).connect(g).connect(p).connect(this.out); p.connect(this.verb); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.022, t + dur * 0.45); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    f.frequency.setValueAtTime(450, t); f.frequency.linearRampToValueAtTime(1500, t + dur * 0.45); f.frequency.linearRampToValueAtTime(400, t + dur);
    if (p.pan) { p.pan.setValueAtTime(-0.9, t); p.pan.linearRampToValueAtTime(-0.2, t + dur * 0.5); p.pan.linearRampToValueAtTime(-0.95, t + dur); }
    for (let x = 0, i = 0; x < dur; x += S[2], i++) o.frequency.setTargetAtTime(S[i % 2] * (1.035 - 0.07 / (1 + Math.exp(-(x - dur * 0.45) * 1.6))), t + x, 0.008);
    o.start(t); o.stop(t + dur + 0.1);
  }
  click() { this.play('touche', { gain: 0.4, dest: this.dry }); }
  tick(on) { this.play(on ? 'tic' : 'tac', { gain: this.env.cockpit ? 0.34 : 0.13, dest: this.dry }); }
  coin() { this.play('piece', { gain: 0.35, dest: this.dry }); }

  // ---------- radio info-trafic (fictive) ------------------------------------
  jingle() {
    if (!this.ctx || !this.enabled) return;
    const ctx = this.ctx, t = ctx.currentTime;
    [[659, 0], [784, 0.16], [988, 0.32], [1319, 0.5]].forEach(([fq, d]) => {
      const o = ctx.createOscillator(), g = ctx.createGain();
      o.type = 'triangle'; o.frequency.value = fq;
      g.gain.setValueAtTime(0.0001, t + d); g.gain.linearRampToValueAtTime(0.07, t + d + 0.02);
      g.gain.exponentialRampToValueAtTime(0.001, t + d + 0.45);
      o.connect(g).connect(this.dry); o.start(t + d); o.stop(t + d + 0.5);
    });
  }
  radio(text) {
    if (!this.enabled || !window.speechSynthesis || !window.SpeechSynthesisUtterance) return false;
    try {
      this.jingle();
      const u = new SpeechSynthesisUtterance(text);
      u.lang = 'fr-FR';
      const v = speechSynthesis.getVoices().find((x) => /^fr/i.test(x.lang));
      if (v) u.voice = v;
      u.rate = 1.04; u.volume = 0.9;
      setTimeout(() => speechSynthesis.speak(u), 900);
      return true;
    } catch (e) { return false; }
  }
  stopRadio() { if (window.speechSynthesis) speechSynthesis.cancel(); this.setStation('off'); if (this._crk && this.ctx) { this._crk.gain.cancelScheduledValues(this.ctx.currentTime); this._crk.gain.setTargetAtTime(0, this.ctx.currentTime, 0.05); } this._rTun = false; }

  // v27 : la radio grésille puis coupe dans les tunnels, revient en sortie (avec un dernier grésillement)
  radioTunnel(on, active = true) {
    if (!this.ctx || !this.enabled) return;
    if (on === this._rTun) return;
    this._rTun = on;
    const ctx = this.ctx, t = ctx.currentTime;
    if (!this._crk) {
      const b = ctx.createBuffer(1, ctx.sampleRate * 1.5, ctx.sampleRate), d = b.getChannelData(0);
      let hold = 0, v = 0;
      for (let i = 0; i < d.length; i++) { if (--hold <= 0) { hold = 30 + Math.random() * 900; v = Math.random() < 0.35 ? 1 : 0.25; } d[i] = (Math.random() * 2 - 1) * v; }
      const src = ctx.createBufferSource(); src.buffer = b; src.loop = true;
      const bp = ctx.createBiquadFilter(); bp.type = 'bandpass'; bp.frequency.value = 2600; bp.Q.value = 0.7;
      const g = ctx.createGain(); g.gain.value = 0;
      src.connect(bp).connect(g).connect(this.dry); src.start();
      this._crk = g;
    }
    if (!active) { this._crk.gain.setTargetAtTime(0, t, 0.1); return; }
    const g = this._crk.gain;
    g.cancelScheduledValues(t);
    if (on) {
      g.setValueAtTime(g.value, t); g.linearRampToValueAtTime(0.11, t + 0.4); g.linearRampToValueAtTime(0.05, t + 1.6); g.linearRampToValueAtTime(0.015, t + 3);
      if (this.musBus) this.musBus.gain.setTargetAtTime(0.008, t, 0.5);
      try { if (window.speechSynthesis?.speaking) speechSynthesis.pause(); } catch (e) { /* */ }
    } else {
      g.setValueAtTime(g.value, t); g.linearRampToValueAtTime(0.09, t + 0.15); g.linearRampToValueAtTime(0, t + 1.1);
      if (this.musBus) this.musBus.gain.setTargetAtTime(this.station === 'lounge' ? 0.22 : 0.18, t + 0.6, 0.4);
      try { if (window.speechSynthesis?.paused) speechSynthesis.resume(); } catch (e) { /* */ }
    }
  }

  // ---------- stations musicales (v20) : musique générée à la volée -------------
  // Rien n'est enregistré (aucun morceau existant) : accords, basse et batterie
  // synthétisés, programmés ~0,5 s à l'avance (coût CPU négligeable).
  setStation(key) {
    if (key === this.station) return;
    this.station = key;
    clearInterval(this._musT);
    this._musT = null;
    if (this.musBus) {
      const t = this.ctx.currentTime;
      this.musBus.gain.setTargetAtTime(0, t, 0.15);
      const old = this.musBus;
      setTimeout(() => { try { old.disconnect(); } catch (e) { /* déjà déconnecté */ } }, 600);
      this.musBus = null;
    }
    if (!this.ctx || !this.enabled || (key !== 'lounge' && key !== 'electro')) return;
    const ctx = this.ctx;
    this.musBus = ctx.createGain();
    this.musBus.gain.value = 0;
    this.musBus.gain.setTargetAtTime(key === 'lounge' ? 0.22 : 0.18, ctx.currentTime, 0.4);
    // petit filtre « autoradio » (bande passante réduite) + compression douce
    const hp = ctx.createBiquadFilter(); hp.type = 'highpass'; hp.frequency.value = 70;
    const lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 7000;
    const comp = ctx.createDynamicsCompressor(); comp.threshold.value = -18; comp.ratio.value = 3;
    this.musBus.connect(hp).connect(lp).connect(comp).connect(this.dry);
    const bpm = key === 'lounge' ? 84 : 122;
    const spb = 60 / bpm;
    let seed = (Math.random() * 1e9) | 0;
    const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
    // progressions (degrés en demi-tons depuis la tonique), tonalité tirée au hasard
    const root = 45 + ((rnd() * 7) | 0); // La..Mi♭ grave
    const progs = key === 'lounge'
      ? [[[0, 3, 7, 10], [5, 8, 12, 15], [-2, 2, 5, 9], [3, 7, 10, 14]], [[0, 3, 7, 10], [-4, 0, 3, 7], [-2, 2, 5, 9], [-5, -2, 2, 5]]]
      : [[[0, 3, 7], [-4, 0, 3], [3, 7, 10], [-2, 2, 5]], [[0, 3, 7], [5, 8, 12], [3, 7, 10], [-2, 2, 5]]];
    let prog = progs[(rnd() * progs.length) | 0];
    const mtof = (m) => 440 * Math.pow(2, (m - 69) / 12);
    const bus = this.musBus;
    const note = (t, f, dur, { type = 'sine', vol = 0.1, attack = 0.01, release = 0.2, detune = 0, cutoff = 0 } = {}) => {
      const o = ctx.createOscillator(); o.type = type; o.frequency.value = f; o.detune.value = detune;
      const g = ctx.createGain();
      g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(vol, t + attack);
      g.gain.setValueAtTime(vol, t + Math.max(attack, dur - release));
      g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
      let out = o;
      if (cutoff) { const f2 = ctx.createBiquadFilter(); f2.type = 'lowpass'; f2.frequency.value = cutoff; f2.Q.value = 3; o.connect(f2); out = f2; }
      out.connect(g).connect(bus); o.start(t); o.stop(t + dur + 0.05);
    };
    const noiseBuf = this._musNoise || (this._musNoise = (() => {
      const b = ctx.createBuffer(1, ctx.sampleRate * 0.3, ctx.sampleRate), d = b.getChannelData(0);
      for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
      return b;
    })());
    const hat = (t, vol, len = 0.05) => {
      const sN = ctx.createBufferSource(); sN.buffer = noiseBuf;
      const f = ctx.createBiquadFilter(); f.type = 'highpass'; f.frequency.value = 7000;
      const g = ctx.createGain(); g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.0001, t + len);
      sN.connect(f).connect(g).connect(bus); sN.start(t); sN.stop(t + len + 0.02);
    };
    const kick = (t, vol) => {
      const o = ctx.createOscillator(), g = ctx.createGain();
      o.frequency.setValueAtTime(140, t); o.frequency.exponentialRampToValueAtTime(42, t + 0.14);
      g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.3);
      o.connect(g).connect(bus); o.start(t); o.stop(t + 0.32);
    };
    let beat = 0;
    let next = ctx.currentTime + 0.25;
    const schedule = () => {
      if (this.musBus !== bus) return;
      while (next < ctx.currentTime + 0.6) {
        const bar = Math.floor(beat / 4), b4 = beat % 4;
        if (bar % 8 === 0 && b4 === 0 && rnd() < 0.5) prog = progs[(rnd() * progs.length) | 0];
        const ch = prog[bar % prog.length];
        if (key === 'lounge') {
          if (b4 === 0) for (const iv of ch) note(next, mtof(root + 12 + iv), spb * 3.8, { type: 'triangle', vol: 0.035, attack: 0.03, release: 1.2, detune: (rnd() - 0.5) * 8 });
          if (b4 === 0 || (b4 === 2 && rnd() < 0.6)) note(next, mtof(root + ch[0] - (b4 === 2 ? 0 : 12) + 12), spb * 1.6, { type: 'sine', vol: 0.11, release: 0.4 });
          if (b4 === 0) kick(next, 0.32);
          if (b4 === 2) { hat(next, 0.05, 0.12); }
          hat(next + spb * 0.5, 0.025);
          if (rnd() < 0.35) note(next + spb * (rnd() < 0.5 ? 0 : 0.5), mtof(root + 24 + ch[(rnd() * ch.length) | 0]), spb * 0.9, { type: 'sine', vol: 0.03, release: 0.5 });
        } else {
          kick(next, 0.36);
          hat(next + spb * 0.5, 0.06);
          if (b4 % 2 === 1) hat(next, 0.035, 0.1);
          for (let k = 0; k < 2; k++) note(next + k * spb * 0.5, mtof(root + ch[0] + (k ? 12 : 0)), spb * 0.42, { type: 'sawtooth', vol: 0.05, release: 0.08, cutoff: 500 + 400 * Math.sin(beat * 0.2) + 400 });
          for (let k = 0; k < 4; k++) if (rnd() < 0.7) note(next + k * spb * 0.25, mtof(root + 24 + ch[(beat + k) % ch.length]), spb * 0.2, { type: 'square', vol: 0.016, release: 0.05, cutoff: 2600 });
          if (b4 === 0 && bar % 2 === 0) for (const iv of ch) note(next, mtof(root + 12 + iv), spb * 7.5, { type: 'sawtooth', vol: 0.012, attack: 0.6, release: 2, cutoff: 1400, detune: (rnd() - 0.5) * 14 });
        }
        beat++;
        next += spb;
      }
    };
    schedule();
    this._musT = setInterval(schedule, 150);
  }
}

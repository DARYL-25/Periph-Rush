// ============================================================
// Périph' Rush — IA de trafic (v16)
// Suivi IDM, changements de voie avec clignotant, personnalités
// (normal / pressé / « du dimanche »), motos en interfile, bouchons
// et ondes accordéon selon le niveau, voie de gauche réservée en
// heure de pointe, insertions depuis les bretelles d'entrée et
// sorties par les bretelles (files d'attente aux sorties chargées),
// véhicules de secours avec corridor, warnings, klaxons.
// Rendu : poignées instanciées (fleet.js).
// ============================================================

import { service69, URGENCES69 } from './lyon-secours.js';
import { CFG, MS, laneCenter, interfileCenter } from './config.js';
import { CATALOG, PARC, TRAFFIC_IDS, UTIL, utilVus } from './vehicles.js';
import { rng, clamp, lerp, wrap, loopDelta, wave1, pickWeighted, pick, smoothstep } from './utils.js';

const CAR_IDS = TRAFFIC_IDS.filter((id) => CATALOG[id].kind !== 'moto');
const CAR_W = CAR_IDS.map((id) => CATALOG[id].w);
// v65 : seuls les modèles du parc chargés pour cette partie circulent ; les voitures génériques leur laissent la place
const GENERIQUES = ['lutece', 'lutece_t', 'mistral', 'aurore', 'concorde', 'riviera', 'atlas', 'odyssee', 'tramontane', 'meridien'];
// Lyon : pas de bus RATP ni de taxis parisiens
export function parcLyon() { CAR_IDS.forEach((id, i) => { if (['bus', 'bus_noct', 'taxi', 'taxi_b', 'patrouilleur'].includes(id)) CAR_W[i] = 0; }); }
export function parcEnCirculation(ids) { const som = (l) => l.reduce((a, id) => a + CATALOG[id].w, 0), kU = som(UTIL) / som(utilVus);   // v91 : autant d'utilitaires, quel que soit le nombre de modèles chargés
  CAR_IDS.forEach((id, i) => { CAR_W[i] = PARC.includes(id) && !ids.includes(id) ? 0 : UTIL.includes(id) ? (utilVus.includes(id) ? CATALOG[id].w * kU : 0) : CATALOG[id].w * (ids.length && GENERIQUES.includes(id) ? .4 : 1); }); }
const MOTO_IDS = TRAFFIC_IDS.filter((id) => CATALOG[id].kind === 'moto');
const MOTO_W = MOTO_IDS.map((id) => CATALOG[id].w);
const SPORT_IDS = ['furia'];
const HEAVY = ['bus', 'bus_noct', 'depanneuse', 'municipal', 'trafic', 'semi', 'semi_pv', 'semi_cit', 'semi_frigo', ...UTIL, 'patrouilleur', 'dirce', 'autor', 'bus_tcl', 'bus_tcl2'];
const EMERG_IDS = ['police', 'police', 'police', 'samu', 'smur', 'pompiers'];   // v47 : les CRS ont leur propre rythme (spawnCRS)

// niveaux de trafic : 0 fluide · 1 chargé · 3 dense (accordéon) · 2 heure de pointe (très bouché)
// (l'indice 3 a été ajouté en v19 : l'ordre d'affichage est 0, 1, 3, 2)
export const TRAFFIC_LEVELS = [
  { key: 'fluide', label: 'Fluide', countMul: 0.75, cap: 44, winA: 420, winB: 160, onc: 1, moto: 0.10, inter: 0.68, gap0: 0.6, jamEvery: [3600, 6000], jamLen: [160, 300], jamSev: [0.4, 0.7], jamMin: 6, vms: 52, startV: 48, pExit: 0.10, entryEvery: 6, emergEvery: [110, 200] },
  { key: 'charge', label: 'Chargé', countMul: 1.6, cap: 80, winA: 400, winB: 140, onc: 1.4, moto: 0.15, inter: 0.8, gap0: 0.72, jamEvery: [1500, 3200], jamLen: [280, 560], jamSev: [0.65, 0.95], jamMin: 3, vms: 29, startV: 40, pExit: 0.16, entryEvery: 3.4, emergEvery: [80, 150] },
  { key: 'bouche', label: 'Heure de pointe', countMul: 5.2, cap: 150, winA: 280, winB: 90, onc: 2.6, moto: 0.24, inter: 0.9, gap0: 0.86, jamEvery: [700, 1400], jamLen: [400, 800], jamSev: [0.9, 1], jamMin: 5, vms: 12, startV: 24, pExit: 0.2, entryEvery: 2.1, emergEvery: [60, 120] },
  // v19 : très chargé mais ça roule — coups de frein soudains (ondes de freinage qui remontent la file)
  // puis ça repart vite, sans arrêt prolongé
  { key: 'accordeon', label: 'Dense', countMul: 3.1, cap: 120, winA: 330, winB: 115, onc: 2.0, moto: 0.2, inter: 0.85, gap0: 0.8, jamEvery: [1100, 2100], jamLen: [220, 480], jamSev: [0.8, 0.97], jamMin: 6, vms: 24, startV: 36, pExit: 0.18, entryEvery: 2.5, emergEvery: [70, 140] },
];
export const TRAFFIC_ORDER = [0, 1, 3, 2];

// personnalités de conduite
// dur : durée du changement de voie (s) ; aLat : accélération latérale max (m/s²)
const PERSONAS = {
  normal: { T: 1, v0: 1, lc: 1, accept: 1, dur: 2.7, aLat: 2.9 },
  presse: { T: 0.72, v0: 1.12, lc: 2.4, accept: 0.62, dur: 1.9, aLat: 4.0 },
  dimanche: { T: 1.55, v0: 0.85, lc: 0.35, accept: 1.45, dur: 3.4, aLat: 2.1 },
  // v22 : livreurs pressés et chauffards — collent, déboîtent à gauche comme à droite, se rabattent sec
  fusee: { T: 0.34, v0: 1, lc: 9, accept: 0.24, dur: 0.95, aLat: 4.2 },   // v93 : motard en très gros excès
  zigzag: { T: 0.5, v0: 1, lc: 7, accept: 0.36, dur: 1.25, aLat: 4.8 },
};

export class Traffic {
  constructor(THREE, scene, track, factory, fleet) {
    this.T = THREE;
    this.scene = scene;
    this.track = track;
    this.factory = factory;
    this.fleet = fleet;
    this.rand = rng(20260710);
    this.npcs = [];
    this.oncoming = [];
    this.jams = [];
    this.closures = [];
    this.slowZones = [];
    this.sfx = [];          // klaxons, sirènes… (consommés par game.js → audio)
    this.lap = 0;
    this.time = 0;
    this.nextJamAt = 2500;
    this.level = 1;
    this.wet = 0;
    this.dayFactor = 1;     // densité selon l'heure (nuit plus calme)
    this.quality = 1;
    this._p = {};
  }

  // Lyon : les files suivent les lignes réellement peintes ; on n'apparaît jamais à moins de 300 m devant
  get LV() { const L = TRAFFIC_LEVELS[this.level] || TRAFFIC_LEVELS[1]; if (!this.track?.lyon || L.winA >= 400) return L; return (this._lv ||= {})[L.key] ||= { ...L, winA: 400 }; }
  lc(k, s) { return this.track.centre ? this.track.centre(s, k) : laneCenter(k); }
  ic(g, s) { return this.track.centreInter ? this.track.centreInter(s, g) : interfileCenter(g); }
  // v86, Lyon : le long d'une voie neutralisée, motos et véhicules prioritaires s'écartent des cônes
  ecarte(s, g, large) {
    if (!this.evC?.length) return 0; const L = this.track.length, m = large ? 1.05 : .55; let d = 0;
    for (const c of this.evC) { if (c.lanes.length !== 1) continue; const l = c.lanes[0], sg = l === g ? 1 : l === g + 1 ? -1 : 0; if (!sg) continue; const a = loopDelta(s, c.s0, L), b = loopDelta(c.s1, s, L), k = Math.min(clamp((a + 90) / 80, 0, 1), clamp((b + 50) / 45, 0, 1)); if (k > 0) d = sg * m * k * k * (3 - 2 * k); }
    return d;
  }
  get reserved() { return this.level === 2; }
  get busy() { return this.level === 2 || this.level === 3; } // très chargé (pointe ou accordéon)

  // ---------- poignées de rendu -----------------------------------------
  acquire(id) {
    const m = CATALOG[id];
    const cols = m.colT || m.cols, liv = (m.livs || m.deco) && this.rand() < m.livP ? (m.deco ? 0 : pick(this.rand, m.livs)) : -1;   // v91 : deux utilitaires sur trois portent leur habillage, les autres sont blancs
    const h = this.fleet.add(id, { color: cols[(this.rand() * cols.length) | 0], liv });
    if (id === 'depanneuse') h.sirenOn = false;   // v26 : gyrophare seulement en intervention
    return h;
  }
  release(h) { if (h) { if (h.group) h.group.visible = true; this.fleet.remove(h); } }

  // ---------- difficulté --------------------------------------------------
  params() {
    const lap = this.lap, LV = this.LV;
    const q = this.busy ? Math.max(this.quality, 0.75) : this.quality;
    const day = this.busy ? 1 : this.dayFactor;
    return {
      density: (1 + lap * CFG.LAP_DENSITY_GAIN) * LV.countMul,
      speederFrac: clamp((this.busy ? 0.03 : 0.05) + lap * CFG.LAP_SPEEDER_GAIN, 0, 0.3),
      chauffardFrac: clamp((this.busy ? 0.035 : 0.05) + lap * 0.015, 0, 0.12),
      motoFrac: clamp(LV.moto + lap * CFG.LAP_MOTO_GAIN, 0, 0.45),
      count: Math.min(Math.round(CFG.NPC_BASE_COUNT * LV.countMul * (1 + lap * CFG.LAP_DENSITY_GAIN) * q * day), Math.round(LV.cap * Math.max(this.quality, 0.75))),
    };
  }

  localDensity(s) {
    const w = wave1(s * 0.00045 + this.time * 0.004, 3.7);
    const w2 = wave1(this.time * 0.01, 8.2);
    if (this.level === 2) return clamp(0.92 + w * 0.12 + w2 * 0.06, 0.8, 1.12);
    if (this.level === 3) return clamp(0.9 + w * 0.12 + w2 * 0.08, 0.78, 1.12);
    return clamp(0.55 + w * 0.45 + w2 * 0.2, 0.08, 1.35);
  }

  // congestion de fond : zones lentes (dense), ondes accordéon avec arrêts (pointe)
  baseLimit(s, lane) {
    if (this.level === 0) return Infinity;
    const t = this.time;
    const LY = this.track.lyon, g = 0.5 + 0.5 * wave1(s * 0.0006 + t * 0.004, 4.4);
    if (this.level === 1) return LY ? lerp(MS(74), MS(52 + lane * 2), smoothstep(0.2, 0.9, 0.5 + 0.5 * wave1(s * 0.0011 + t * 0.012, 5.3))) : lerp(MS(52), MS(24 + lane * 2), smoothstep(0.15, 0.85, 0.5 + 0.5 * wave1(s * 0.0011 + t * 0.012, 5.3)));
    // v93 : vrais bouchons. Une même onde traverse toutes les files (à une ou deux voitures près) et remonte vers l'arrière à 17 km/h :
    // on ralentit, on s'arrête pare-chocs contre pare-chocs, on attend, puis la tête repart et la relance se propage
    const P2 = this.level === 2, x = this.phaseOnde(s, lane);
    const haut = P2 ? MS((LY ? 36 : 28) + g * 15 - lane * 1.2) : MS((LY ? 62 : 46) + g * 9), arr = P2 ? 0.30 : 0.11, d0 = P2 ? 0.10 : 0.06, d1 = P2 ? 0.20 : 0.10;
    let v = x > 1 - d0 ? lerp(haut, MS(5), smoothstep(1 - d0, 1, x)) : x < arr ? 0 : lerp(MS(3), haut, smoothstep(arr, arr + d1, x));
    if (P2 && lane === 0 && this.reserved) v = Math.max(v, MS((LY ? 30 : 24) + g * 14)); // voie réservée : ça roule
    return v;
  }
  phaseOnde(s, lane) { const W = this.level === 2 ? 430 : 950, ph = (s + this.time * 4.7) / W + lane * 9 / W + 0.35 * wave1(s * 0.0003, 9.1); return ph - Math.floor(ph); }
  // allure moyenne des voitures devant (sur `portee` m) : file donnée, ou toute la chaussée
  flux(s, portee = 90, lat = null, sauf = null) {
    let n = 0, v = 0; for (const o of this.npcs) { if (o === sauf || o.moto || o.mode !== 'lane' || o.cleaner) continue; const d = loopDelta(o.s, s, this.track.length); if (d < 2 || d > portee || lat != null && Math.abs(o.lat - lat) > 1.7) continue; n++; v += o.v; if (lat != null && n > 3) break; }
    return n ? { n, v: v / n } : null;
  }

  laneCount(s) { return this.track.lanesDevant ? this.track.lanesDevant(s, 120) : this.track.lanesAt ? Math.min(this.track.lanesAt(s), this.track.lanesAt(s + 120)) : CFG.LANES; }
  rightLane(s) { return Math.max(0, this.laneCount(s) - 1); }

  get ramps() { return this.track.ramps; }
  rampOf(j, kind) {
    if (!this._rampMap) {
      this._rampMap = new Map();
      for (const r of this.ramps?.list || []) if (r.j) this._rampMap.set(r.j, r);
    }
    const r = this._rampMap.get(j);
    return r && r.kind === kind ? r : null;
  }
  rampGeom(n) {
    const p = this._p;
    this.track.pointAt(n.s, p);
    return this.ramps.one(n.ramp, n.s, p.y);
  }

  // ---------- apparition --------------------------------------------------
  pickId(isMoto) {
    const P = this.params();
    if (isMoto) {
      // v26 : aux heures des repas, les scooters de livraison (gros caisson isotherme) pullulent
      const hm = this.hour ?? 14;
      if (((hm >= 11.5 && hm < 14) || (hm >= 19 && hm < 22.5)) && this.rand() < 0.38) return 'scooter_liv';
      return pickWeighted(this.rand, MOTO_IDS, MOTO_W);
    }
    if (this.track.lyon) { const q = service69(this.rand(), wrap((this.ps ?? 0) + 250, this.track.length)); if (q) return q; }
    if (this.rand() < P.speederFrac * 0.35) return pick(this.rand, SPORT_IDS);
    let id = pickWeighted(this.rand, CAR_IDS, CAR_W);
    const h = this.hour ?? 14, night = h >= 0.5 && h < 5.5;
    if (CATALOG[id].night && !night) id = pickWeighted(this.rand, CAR_IDS, CAR_W);
    if (CATALOG[id].night && !night) id = 'concorde';
    if (CATALOG[id].day && night) id = 'bus_noct';
    // v26 : la nuit, les semi-remorques en transit (souvent étrangers) sont bien plus nombreux
    if ((h >= 21.5 || h < 5.5) && this.rand() < 0.11) id = pick(this.rand, ['semi', 'semi', 'semi_frigo', 'semi_pv']);
    return id;
  }

  makeNPC(id, s, extra = {}) {
    const m = CATALOG[id];
    const r = this.rand();
    // v22 : zigzagueurs — la plupart des fourgons de livraison, quelques chauffards en voiture
    const zz = !extra.mode && m.kind !== 'moto' && !m.emergency && (m.util ? this.rand() < 0.22
      : !HEAVY.includes(id) && m.kind !== 'bus' && this.rand() < this.params().chauffardFrac);
    const personaKey = zz || SPORT_IDS.includes(id) ? 'presse' : r < 0.18 ? 'presse' : r < 0.32 ? 'dimanche' : 'normal';
    const persona = zz ? PERSONAS.zigzag : PERSONAS[personaKey];
    const heavy = HEAVY.includes(id);
    const sport = SPORT_IDS.includes(id) || (m.sport && this.rand() < 0.5);
    let v0;
    if (zz) v0 = m.util ? MS(70 + this.rand() * 16) : MS(84 + this.rand() * 30);
    else if (sport || this.rand() < this.params().speederFrac) v0 = MS(82 + this.rand() * 32);
    else if (heavy) v0 = MS(42 + this.rand() * 10);
    else v0 = MS(44 + this.rand() * 16);
    if (m.slow) v0 = MS(40 + this.rand() * 8);   // auto-école : prudente
    v0 *= persona.v0;
    // v84, Lyon : chacun roule par rapport à la limite affichée — la plupart à ± 8 %, un sur sept en excès, de rares fous du volant
    let kL = 0;
    if (this.track.lyon && !m.emergency) {
      const u = this.rand(), f = this.rand();
      kL = m.slow ? .78 + f * .08 : m.gros || /^(semi|bus|municipal|depann)/.test(id) || m.kind === 'bus' ? .9 + f * .12 : zz ? (m.util ? 1.12 + f * .25 : 1.3 + f * .4) : m.kind === 'moto' ? 1 + f * .4 : u < .022 ? 1.6 + f * .4 : sport || u < .16 ? 1.14 + f * .24 : personaKey === 'dimanche' ? .84 + f * .1 : (personaKey === 'presse' ? 1.04 : .93) + f * .14;
      v0 = MS(this.track.limite(s)) * kL;
    }
    // style de freinage : la grande majorité anticipe et freine en douceur ; une minorité
    // freine tard et fort (plus fréquente chez les pressés) ; de rares conducteurs
    // « erratiques » donnent des coups de frein sans raison
    // v23 : distraits au téléphone (louvoient, réagissent tard) et warnings oubliés
    const plain = !zz && !extra.mode && m.kind !== 'moto' && !m.emergency && !HEAVY.includes(id) && m.kind !== 'bus';
    const phone = plain && kL < 1.12 && this.rand() < 0.025;
    if (phone) { v0 *= 0.84; kL *= .84; }
    // v93 : motards en très gros excès de vitesse, qui slaloment
    const fusee = !extra.mode && m.kind === 'moto' && !m.emergency && id !== 'scooter_liv' && this.rand() < .17;
    if (fusee) { const k = 1.7 + this.rand() * .75; if (kL) { kL = k; v0 = MS(this.track.limite(s)) * k; } else v0 = MS(50) * k * 1.05; }
    const rb = this.rand();
    const lateP = personaKey === 'presse' ? 0.38 : personaKey === 'dimanche' ? 0.06 : 0.16;
    const style = zz || phone ? 'tardif' : m.slow ? 'doux' : rb < 0.035 ? 'erratique' : rb < 0.035 + lateP ? 'tardif' : 'doux';
    return {
      zz: zz || fusee, fusee, phone, phPh: this.rand() * 10,
      // v57 : chacun a sa place dans la voie, son temps de réaction au redémarrage, et une allure qui flotte un peu
      bias: m.kind === 'moto' || m.emergency ? 0 : (this.rand() + this.rand() - 1) * (HEAVY.includes(id) || m.kind === 'bus' ? 0.10 : 0.30),
      react: phone ? 2.2 + this.rand() * 1.6 : (personaKey === 'presse' ? 0.35 : 0.65) + this.rand() * 0.7, goT: 0, polite: this.rand(),
      forgotHaz: plain && !phone && this.rand() < 0.012,
      // v24 : épaves roulantes (fument) ; motards qui lèvent la roue avant (rare)
      smoky: plain && this.rand() < 0.02,
      wheelieAt: m.kind === 'moto' && !m.emergency && this.rand() < 0.06 ? 200 + this.rand() * 900 : -1, wheelie: 0,
      style, b: style === 'tardif' ? 4.2 + this.rand() * 0.8 : style === 'erratique' ? 3.0 : 1.5 + this.rand() * 0.5,
      id, bundle: null, s, v: v0 * 0.9, v0,
      lane: 1, laneFrom: 1, laneTo: 1, laneT: 1, laneDur: fusee ? .95 : persona.dur,
      mode: 'lane', gap: 0, gapFrom: 0, gapTo: 0, gapT: 1,
      len: m.dims[0], wid: m.dims[1], heavy,
      persona: fusee ? PERSONAS.fusee : persona, personaKey, kL, fou: kL > 1.5 && !fusee, aggro: zz || kL > 1.5 ? 0.97 : kL > 1.12 ? .8 + this.rand() * .15 : m.slow ? 0.1 : sport ? 0.85 : personaKey === 'presse' ? 0.75 : this.rand() * 0.55,
      eligible: !!(m.taxi || id === 'bus' || m.emergency || this.rand() < 0.28), // covoiturage, taxis, bus
      blinker: 0, hazardT: 0, brakeFlash: 0, panicAt: 1500 + this.rand() * 4000,
      yaw: 0, yieldOff: 0, passed: false,
      ramp: null, rampBlend: 0, exitPlan: null, decided: null, hornCd: 2 + this.rand() * 6, stuckT: 0,
      lat: 0, latT: 0, y: null, acc: 0,
      // dynamique : cap (rad, + vers la droite), braquage, roulis/tangage suspendus, inclinaison moto
      h: 0, steer: 0, latAcc: 0, roll: 0, rollV: 0, pitch: 0, pitchV: 0, lean: 0,
      wb: m.wb || m.dims[0] * 0.6, moto: m.kind === 'moto',
      aLat: (m.kind === 'moto' ? 1.6 : HEAVY.includes(id) ? 0.6 : 1) * persona.aLat,
      ...extra,
    };
  }

  collides(npc, lat) {
    if (this.evObs?.length) for (const o of this.evObs) if (Math.abs(loopDelta(o.s, npc.s, this.track.length)) < (o.len + npc.len) / 2 + 3 && Math.abs(o.lat - lat) < (o.wid + npc.wid) / 2 + .1) return true;
    for (const o of this.npcs) {
      if (Math.abs(loopDelta(o.s, npc.s, this.track.length)) < (o.len + npc.len) / 2 + 3.5 + Math.min(npc.v, 15) * 0.6
        && Math.abs(o.lat - lat) < ((o.mode === 'interfile' || npc.mode === 'interfile') ? 1.2 : 2.4)) return true;
    }
    return false;
  }

  enVue(s, playerS, r) {
    const a = this._va ||= {}, b = this._vb ||= {}; this.track.pointAt(playerS, a); this.track.pointAt(s, b); const x = b.x - a.x, z = b.z - a.z, d = Math.hypot(x, z);
    return d < r && x * a.tx + z * a.tz > d * .3;
  }

  spawnNPC(playerS, ahead, init = false) {
    const P = this.params(), LV = this.LV;
    const isMoto = this.rand() < P.motoFrac;
    const id = this.pickId(isMoto);
    const s = wrap(playerS + (ahead
      ? init || !this.track.lyon ? LV.winA * (init ? 0.04 + this.rand() * 0.96 : (this.busy ? 0.72 : 0.55) + this.rand() * (this.busy ? 0.28 : 0.45)) : 310 + this.rand() * (LV.winA - 310)
      : -LV.winB * (init ? 0.2 + this.rand() * 0.8 : 0.6 + this.rand() * 0.4)), this.track.length);
    // Lyon : les boucles de l'échangeur ramènent le lointain tout près, on ne crée rien là où le joueur regarde
    if (this.track.lyon && ahead && !init && this.enVue(s, playerS, 290)) return null;
    let npc = this.makeNPC(id, s);
    // Lyon : derrière le joueur, seuls ceux qui vont plus vite que lui le rattraperont ; devant, ceux qu'il rattrape
    if (this.track.lyon && !init) for (let k = 0; k < 4 && (ahead ? npc.v0 > (this._pv0 || 0) * 1.5 : npc.v0 < (this._pv0 || 0) * 1.08); k++) npc = this.makeNPC(id, s);
    const fl = isMoto ? this.flux(s, 110) : null, interfile = isMoto && !!(fl && fl.n > 2 && fl.v < MS(this.track.lyon ? 42 : 32)) && this.rand() < LV.inter;   // v93 : entre les files seulement quand ça bouchonne
    const nl = this.laneCount(s);
    let lane;
    if (interfile) lane = 0;
    else if (npc.zz) lane = (this.rand() * 4) | 0;
    else if (npc.v0 > (npc.kL ? MS(this.track.limite(s)) * 1.1 : MS(70))) lane = this.rand() < 0.7 ? 0 : 1;
    else if (npc.heavy) lane = this.rand() < 0.65 ? 3 : 2;
    else lane = 1 + ((this.rand() * 3) | 0);
    if (lane > nl - 1) lane = Math.max(0, nl - 1 - ((this.rand() * Math.min(2, nl)) | 0));
    if (this.reserved && lane === 0 && !npc.eligible && nl > 2) lane = 1;
    if (this.reserved && npc.eligible && !interfile && this.rand() < 0.55) lane = 0;
    // v87 : jamais dans une voie neutralisée par un accident ou des travaux
    if (!interfile && this.evL?.length && this.laneClosedAt(s, lane, 70)) { const o = [lane - 1, lane + 1, lane - 2, lane + 2].find((k) => k >= 0 && k < nl && !this.laneClosedAt(s, k, 70)); if (o == null) return null; lane = o; }
    npc.lane = npc.laneFrom = npc.laneTo = lane;
    // motos dans leur voie : calées sur le tiers gauche, plutôt vives
    if (isMoto && !interfile) { npc.laneOff = this.placeMoto(npc); npc.lc = 1.6; }
    if (interfile) {
      npc.mode = 'interfile';
      // v23 : une partie des deux-roues remonte par la droite (entre les voies 3 et 4)
      if (nl >= 4 && this.rand() < 0.2) npc.rgt = true;
      const g = npc.rgt ? 2 : this.rand() < LV.gap0 ? 0 : this.gapMaxAt(s);
      npc.gap = npc.gapFrom = npc.gapTo = g;
    }
    npc.lat = npc.latT = this.computeLat(npc);
    const lim = Math.min(this.localLimit(s, interfile ? 1 : lane), this.baseLimit(s, interfile ? 1 : lane));
    npc.v = Math.min(npc.v, interfile ? Math.max(lim + MS(15), MS(22)) : lim);
    if (this.collides(npc, npc.lat)) return null;
    npc.bundle = this.acquire(id);
    if (CATALOG[id].emergency) npc.bundle.sirenOn = false;   // motards en patrouille : feux éteints
    this.npcs.push(npc);
    // v22 : les motards de la police patrouillent en binôme
    if (id === 'police_moto' && interfile && !this._pairing) {
      this._pairing = true;
      const s2 = wrap(s - 14 - this.rand() * 8, this.track.length);
      const n2 = this.makeNPC(id, s2);
      Object.assign(n2, { mode: 'interfile', gap: npc.gap, gapFrom: npc.gap, gapTo: npc.gap, v: npc.v, v0: npc.v0, kL: npc.kL, lane: 0, laneFrom: 0, laneTo: 0 });
      n2.lat = n2.latT = this.computeLat(n2);
      if (!this.collides(n2, n2.lat)) { n2.bundle = this.acquire(id); n2.bundle.sirenOn = false; this.npcs.push(n2); }
      this._pairing = false;
    }
    return npc;
  }

  // v93 : sans bouchon, une moto roule au milieu de sa voie, ou un peu à gauche
  placeMoto(n) { return n.fusee || this.rand() < .6 ? (this.rand() - .5) * .3 : -0.35 - this.rand() * 0.3; }
  // v93 : une moto passe entre les files quand ça bouchonne et reprend sa voie dès que ça roule ; les fous du guidon slaloment et forcent le passage
  majMoto(n, leader, gap, playerObs, dt) {
    n.motoT2 = (n.motoT2 ?? this.rand() * .6) - dt; if (n.motoT2 > 0 || n.gl || n.exitPlan || n.ramp) return; n.motoT2 = .35 + this.rand() * .3;
    const LY = this.track.lyon, f = this.flux(n.s, 75), lent = f && f.n > 2 && f.v < MS(LY ? 40 : 30), file = f && f.n > 2 && f.v < MS(LY ? 56 : 44);
    if (n.mode === 'lane') {
      if (n.presC > 0) return;
      const gene = leader && gap < 26 && leader.v < n.v0 * .8; n.geneT = gene ? (n.geneT || 0) + .5 : 0;
      if (n.laneT < 1 || !(lent && n.polite > .08 || n.fusee && gene && n.geneT > .9 && f && f.n > 2)) return;
      const gm = this.gapMaxAt(n.s), g = n.lane <= gm ? (n.lane > 0 && this.gapFree(n, n.lane - 1) ? n.lane - 1 : n.lane) : n.lane - 1 === gm ? gm : -1;
      if (g < 0) { if (this.gapOK(n, n.lane - 1, playerObs, .35)) { this.startLaneChange(n, n.lane - 1); n.signalT = .2; } return; }
      if (!this.gapFree(n, g)) return; const c = this.ic(g, n.s);
      if (Math.abs(loopDelta(playerObs.s, n.s, this.track.length)) < (playerObs.len + n.len) / 2 + 2 && Math.abs(playerObs.lat - c) < 1.5) return;
      n.mode = 'interfile'; n.gap = n.gapFrom = n.gapTo = g; n.gapT = 1; n.rgt = false; n.blinker = 0; n.laneOff = 0; n.interT = 0;
    } else if (n.mode === 'interfile') {
      n.interT = (n.interT || 0) + .5; if (n.gapT < 1 || lent || n.interT < 3) return;
      if (n.fusee ? leader && gap < 30 || f && file : file && n.interT < 9) return;
      for (const k of n.fusee || this.rand() < .6 ? [n.gapTo, n.gapTo + 1] : [n.gapTo + 1, n.gapTo]) if (k <= this.rightLane(n.s) && !(this.reserved && k === 0 && !n.eligible) && !this.laneClosedAt(n.s, k, 120) && this.gapOK(n, k, playerObs, n.fusee ? .3 : .5)) {
        n.mode = 'lane'; n.lane = n.laneFrom = n.laneTo = k; n.laneT = 1; n.laneOff = this.placeMoto(n); n.lcAt = this.time; n.geneT = 0; return;
      }
    }
  }

  // voiture qui arrive par une bretelle d'entrée (hors de vue, devant)
  spawnEntry(playerS) {
    const L = this.track.length, LV = this.LV;
    const cands = this.track.entries.filter((e) => {
      const d = wrap(e.s - playerS, L);
      return d > 150 && d < LV.winA + 120 && this.rampOf(e, 'E');
    });
    if (!cands.length) return;
    const e = pick(this.rand, cands), r = this.rampOf(e, 'E');
    const s = wrap(r.b - (6 + this.rand() * Math.max(20, Math.min(130, r.div - r.B - 16))), L);
    if (wrap(s - playerS, L) < 110 || wrap(s - playerS, L) > LV.winA) return;
    const id = this.pickId(this.rand() < 0.08);
    const npc = this.makeNPC(id, s, { mode: 'enter', ramp: r, rampBlend: 1 });
    const right = this.rightLane(e.s);
    npc.lane = npc.laneFrom = npc.laneTo = right;
    npc.v = MS(28 + this.rand() * 14);
    npc.lat = npc.latT = this.computeLat(npc);
    if (this.collides(npc, npc.lat)) return;
    npc.bundle = this.acquire(id);
    this.npcs.push(npc);
  }

  // file d'attente à une sortie chargée : la bretelle est pleine et la file
  // déborde sur la voie de droite du périph (créée hors de vue, devant)
  spawnExitQueue(playerS) {
    if (!this.ramps || this.level === 0) return;
    const L = this.track.length;
    const nx = this.track.nextExit(wrap(playerS + 120, L));
    if (!nx.exit || nx.dist > this.LV.winA - 40) return;
    const j = nx.exit, r = this.rampOf(j, 'X');
    if (!r || !this.isBusyExit(j)) return;
    if (this._queued === j) return;          // une seule fois par passage
    this._queued = j;
    const want = this.level === 2 ? 14 : this.level === 3 ? 10 : 6;
    const spill = this.level === 2 ? 5 : this.level === 3 ? 3 : 0; // véhicules qui attendent sur la voie de droite
    let sq = wrap(r.n + r.div * 0.8, L);
    let onR = 0, onL = 0;
    for (let k = 0; k < 40; k++) {
      const dp = loopDelta(sq, playerS, L);
      if (dp < (this.track.lyon ? 300 : 110)) break;                   // jamais sous les yeux du joueur
      if (dp > this.LV.winA + 40) { sq = wrap(sq - 7, L); continue; } // hors fenêtre de simulation
      const onRamp = loopDelta(sq, r.n, L) > -r.par + 6;
      if (onRamp ? onR >= want : onL >= spill) { if (!onRamp) break; sq = wrap(sq - 7, L); continue; }
      const id = this.pickId(this.rand() < 0.06);
      const npc = this.makeNPC(id, sq, onRamp ? { mode: 'exit', ramp: r, rampBlend: 1 } : {});
      const right = this.rightLane(sq);
      npc.lane = npc.laneFrom = npc.laneTo = right;
      npc.exitPlan = { j, r, busy: true };
      npc.decided = j;
      npc.blinker = 1;
      npc.v = 0;
      npc.lat = npc.latT = this.computeLat(npc);
      // pas de test de collision entre véhicules de la file (espacement maîtrisé) : seulement le reste du trafic
      const clash = this.npcs.some((o) => !o.exitPlan && Math.abs(loopDelta(o.s, npc.s, L)) < (o.len + npc.len) / 2 + 1.5 && Math.abs(o.lat - npc.lat) < 2.2);
      if (!clash) { npc.bundle = this.acquire(id); this.npcs.push(npc); if (onRamp) onR++; else onL++; }
      sq = wrap(sq - npc.len - 2.2 - this.rand() * 1.8, L);
    }
  }

  // véhicule de secours qui remonte par le corridor (entre voie 1 et voie 2)
  spawnEmergency(playerS) {
    const id = pick(this.rand, this.track.lyon ? URGENCES69 : EMERG_IDS);
    this.column([id], playerS);
  }

  // file de véhicules prioritaires, sirènes en marche, entre les voies 1 et 2
  column(convoy, playerS) {
    const v0 = MS((this.level === 2 ? 58 : this.level === 3 ? 72 : 95) * (this.track.lyon ? 1.2 : 1));
    convoy.forEach((cid, k) => {
      const s = wrap(playerS - this.LV.winB * 0.8 - k * (convoy.length > 1 ? 19 : 15), this.track.length);
      const npc = this.makeNPC(cid, s, { mode: 'emerg', eligible: true });
      npc.kL = 0; npc.v0 = v0 * (1 - k * 0.01);
      npc.v = npc.v0 * (convoy.length > 1 ? 0.5 : 0.8);
      if (convoy.length > 1) npc.wid = Math.min(npc.wid, 1.84);   // les files s'écartent : passage au plus juste
      this.choisirCouloir(npc, k ? this.npcs[this.npcs.length - 1] : null);
      npc.lat = npc.latT = this.computeLat(npc);
      npc.persona = convoy.length > 1 ? { ...PERSONAS.normal, T: 0.36 } : PERSONAS.normal;   // file serrée
      npc.convoy = k; npc.crsCol = convoy.length > 1;
      npc.bundle = this.acquire(cid);
      npc.bundle.sirenOn = true;
      this.npcs.push(npc);
      if (k === 0) this.sfx.push({ type: 'sirenStart', npc });
    });
  }

  // v47 : convoi de CRS — cinq ou six véhicules qui se suivent, parfois ouvert par une voiture de police.
  // Soit pressé (sirènes, remontée entre les files), soit en déplacement : dans une voie, gyrophares allumés, sans sirène.
  spawnCRS(playerS, calm = this.rand() < 0.5) {
    const n = this.rand() < 0.5 ? 5 : 6, ids = Array.from({ length: n }, (_, k) => (k === 0 && this.rand() < 0.45 ? (this.track.lyon ? 'crs_auto' : 'police') : 'crs'));
    if (this.track.lyon && this.rand() < .45) for (let k = 0; k < n; k++) if (ids[k] === 'crs') ids[k] = 'crs_blanc';   // v86 : les anciens fourgons roulent toujours à Lyon
    if (!calm) { this.column(ids, playerS); return true; }
    const L = this.track.length, gap = 17, span = n * gap, s0 = wrap(playerS + (this.track.lyon ? 320 + span : Math.min(this.LV.winA - 30, 190 + span)), L);
    if (this.laneCount(s0) < 3 || this.laneCount(wrap(s0 - span, L)) < 3) return false;
    const lane = Math.max(1, this.rightLane(s0) - 1), lat = this.lc(lane, s0);
    for (const o of this.npcs) { const d = loopDelta(o.s, s0, L); if (d > -span - 14 && d < 26 && (o.mode === 'lane' || o.mode === 'interfile') && Math.abs(o.lat - lat) < 2.6) o.gone = true; }
    this.purgeGone();
    const v = MS((this.level === 2 ? 30 : this.level === 3 ? 48 : 58) * (this.track.lyon ? 1.15 : 1));
    ids.forEach((id, k) => {
      const c = this.makeNPC(id, wrap(s0 - k * gap, L));
      Object.assign(c, { mode: 'lane', lane, laneFrom: lane, laneTo: lane, laneT: 1, kL: 0, v0: v * (1 + Math.min(k, 3) * 0.02), v: v * 0.95, phone: false, zz: false, crsCol: true, lc: 0, style: 'doux', eligible: false });
      c.persona = { ...PERSONAS.normal, T: 0.48, lc: 0 }; c.personaKey = 'normal';
      c.lat = c.latT = this.computeLat(c);
      c.bundle = this.acquire(id);
      c.bundle.sirenOn = true;
      this.npcs.push(c);
    });
    return true;
  }

  // v93 : la voie la plus dégagée au départ, ou le couloir entre les files si tout est à l'arrêt
  choisirCouloir(n, tete = null) {
    const f = this.flux(n.s, 120); n.cor = tete ? tete.cor : !!(f && f.n > 3 && f.v < MS(22)); const right = this.rightLane(n.s);
    let b = Math.min(1, right), bn = 1e9; for (let k = 0; k <= Math.min(2, right); k++) { if (this.laneClosedAt(n.s, k, 300)) continue; const c = this.lc(k, n.s), q = this.npcs.filter((o) => Math.abs(loopDelta(o.s, n.s, this.track.length)) < 70 && Math.abs(o.lat - c) < 1.9).length + k * .3; if (q < bn) { bn = q; b = k; } }
    n.lane = n.laneFrom = n.laneTo = tete ? tete.laneTo : b; n.laneT = 1;
  }
  majUrgence(n, leader, gap, playerObs, dt) {
    if (n.laneT < 1) { n.laneT = Math.min(1, n.laneT + dt / 1.9 * clamp(n.v / 4, .15, 1)); if (n.laneT >= 1) { n.lane = n.laneFrom = n.laneTo; n.blinker = 0; } }
    n.urgT = (n.urgT ?? 0) - dt; if (n.urgT > 0) return; n.urgT = .3;
    const f = this.flux(n.s, 100), right = this.rightLane(n.s), nl = right + 1;
    n.arretT = f && f.n > 3 && f.v < MS(20) ? (n.arretT || 0) + .3 : 0; n.roulT = !f || f.n < 3 || f.v > MS(36) ? (n.roulT || 0) + .3 : 0;
    if (!n.cor) {
      if (nl > 1 && n.arretT > 1 && n.laneT >= 1 && (n.lane <= 1 || gap < 15)) { if (n.lane <= 1) { n.cor = true; n.corT = this.time; return; } }
      if (n.laneT < 1) return; if (n.lane > right) { this.startLaneChange(n, right); n.signalT = 0; return; }
      if (this.laneClosedAt(n.s, n.lane, 190)) {   // voie fermée devant : il se rabat tôt
        for (let k = 0, e = 9, m = -1; k <= right; k++) { if (!this.laneClosedAt(n.s, k, 190) && Math.abs(k - n.lane) < e) { e = Math.abs(k - n.lane); m = k; } if (k === right && m >= 0) { const q = n.lane + Math.sign(m - n.lane); if (this.gapOK(n, q, playerObs, .3)) { this.startLaneChange(n, q); n.signalT = 0; } } }
        return;
      }
      if (leader && gap < 12 + n.v * 1.6 && leader.v < n.v0 * .85 || n.arretT > 1 && n.lane > 1) {
        const T = [n.lane - 1, n.lane + 1].filter((k) => k >= 0 && k <= right && !this.laneClosedAt(n.s, k, 120)).map((k) => { const l = this.laneLeader(n, k, playerObs); return [k, (l ? Math.min(l.gap, 60) + l.o.v * 3 : 100) + (n.arretT > 1 ? (k < n.lane ? 80 : -80) : 0)]; }).sort((a, b) => b[1] - a[1]);
        for (const [k, q] of T) if (q > gap + leader?.v * 3 + 8 && this.gapOK(n, k, playerObs, .38)) { this.startLaneChange(n, k); n.signalT = 0; break; }
      }
    } else if (n.roulT > 1.5 && this.time - (n.corT || 0) > 4) for (const k of [1, 0]) if (k <= right && !this.laneClosedAt(n.s, k, 120) && this.gapOK(n, k, playerObs, .45)) { n.cor = false; n.lane = n.laneFrom = n.laneTo = k; n.laneT = 1; break; }
  }

  purgeGone() {
    for (const o of this.npcs) if (o.gone && o.mode !== 'chase') this.release(o.bundle);
    this.npcs = this.npcs.filter((o) => !o.gone || o.mode === 'chase');
  }
  // v27 : convoi exceptionnel — porte-engins à cheval sur les voies 2 et 3, voiture pilote devant et derrière
  spawnConvoy(playerS) {
    const L = this.track.length, s0 = wrap(playerS + (this.track.lyon ? 360 + this.rand() * 30 : Math.min(this.LV.winA - 80, 260 + this.rand() * 80)), L);
    if (this.track.coverAt(s0) || this.laneCount(s0) < 4) return;
    const right = this.rightLane(s0);
    // on dégage la place (les véhicules présents sur les deux voies concernées s'effacent)
    for (const o of this.npcs) { const d = loopDelta(o.s, s0, L); if (d > -45 && d < 60 && (o.mode === 'lane' || o.mode === 'interfile') && o.lat > this.lc(Math.max(1, right - 1), s0) - 2.2) o.gone = true; }
    this.purgeGone();
    const mk = (id, s, lane, off) => {
      const n = this.makeNPC(id, wrap(s, L));
      Object.assign(n, { mode: 'lane', lane, laneFrom: lane, laneTo: lane, laneT: 1, laneOff: off, kL: 0, v0: MS(42), v: MS(38), phone: false, zz: false, convoy2: true, lc: 0 });
      n.persona = PERSONAS.normal; n.personaKey = 'normal';
      n.lat = n.latT = this.computeLat(n);
      n.bundle = this.acquire(id);
      this.npcs.push(n);
      return n;
    };
    const lane = Math.max(1, right - 1);
    mk('pilote', s0 + 45, lane, 1.75);
    const c = mk('convoi', s0, lane, 1.75);
    if (c) c.hazardT = 1e9;
    mk('pilote', s0 - 30, lane, 1.75);
  }
  // v27 : laveuse ou balayeuse de la Ville, lente sur la voie de droite, warnings + gyrophares
  spawnCleaner(playerS) {
    const L = this.track.length, s = wrap(playerS + (this.track.lyon ? 330 + this.rand() * 50 : Math.min(this.LV.winA - 60, 240 + this.rand() * 120)), L);
    if (this.track.coverAt(s)) return;
    for (const o of this.npcs) { const d = loopDelta(o.s, s, L); if (d > -15 && d < 15 && (o.mode === 'lane' || o.mode === 'interfile') && o.lat > this.lc(this.rightLane(s), s) - 2) o.gone = true; }
    this.purgeGone();
    const id = this.rand() < 0.55 ? 'laveuse' : 'balayeuse', lane = this.rightLane(s);
    const n = this.makeNPC(id, s);
    Object.assign(n, { mode: 'lane', lane, laneFrom: lane, laneTo: lane, laneT: 1, kL: 0, v0: MS(16), v: MS(14), phone: false, zz: false, cleaner: true, lc: 0, hazardT: 1e9 });
    n.persona = PERSONAS.normal; n.personaKey = 'normal';
    n.lat = n.latT = this.computeLat(n);
    if (this.collides(n, n.lat)) return;
    n.bundle = this.acquire(id);
    this.npcs.push(n);
  }

  // v26 : dépanneuse appelée sur un accident — remonte la file en interfile, gyrophare orange
  spawnTow(playerS) {
    const s = wrap(playerS - this.LV.winB * 0.8, this.track.length);
    const npc = this.makeNPC('depanneuse', s, { mode: 'emerg', eligible: true });
    npc.kL = 0; npc.v0 = this.level === 2 ? MS(42) : MS(58);
    npc.v = npc.v0 * 0.8;
    this.choisirCouloir(npc); npc.lat = npc.latT = this.computeLat(npc);
    npc.persona = PERSONAS.normal;
    npc.tow = true;
    npc.bundle = this.acquire('depanneuse');
    npc.bundle.sirenOn = true;
    this.npcs.push(npc);
    return npc;
  }

  gapMaxAt(s) {
    if (!this.track.lanesAt) return 1;
    return (this.track.lanesDevant ? this.track.lanesDevant(s, 160) : Math.min(this.track.lanesAt(s), this.track.lanesAt(s + 160))) < 3 ? 0 : 1;
  }

  // Lyon : à une bifurcation, les files changent de numéro sans que personne ne se déporte ; celles qui partent quittent le jeu avec leur route
  glisser(track) {
    const B = track.branches;
    for (const n of this.npcs) {
      if (n.mode === 'branche') continue;
      const g = track.glisseA(n.s);
      if (n.mode === 'exit' && B && n.ramp && (n.s > n.ramp.q.n + 4 && n.rampBlend > 0.98 || n.s > n.ramp.b)) { const b = B.sortie.find((q) => q.x === n.ramp.i); if (b) { B.versBranche(n, b, 0); continue; } }
      if (n.gl && n.gl !== g) { if (n.mode === 'interfile') { n.gapFrom = n.gapTo; n.gapTo = Math.min(1, n.gapTo); n.gapT = 0; } n.gl = null; n.glD = null; n.hx = 0; }
      if (g && !n.gl && n.glV !== g) {
        n.glV = g; if (n.mode !== 'lane' && n.mode !== 'interfile' || n.s > g.s0 + 40) continue;
        if (n.mode === 'interfile') {
          if (g.n < 0) { n.gapFrom = n.gapTo = Math.min(2, n.gapTo - g.n); n.gapT = 1; } else if (g.fixe) { if (g.n > 0 && n.lat < 1) { B.versBranche(n, B.fork.get(g.s0), 1.75); continue; } n.gapFrom = n.gapTo = Math.max(0, n.gapTo - g.n); n.gapT = 1; } else if (n.gapTo < 2) { B.versBranche(n, B.fork.get(g.s0), n.gapTo ? 1.9 : 0); continue; } else { n.gapFrom = n.gapTo = 0; n.gapT = 1; }
          n.gl = g; continue;
        }
        const but = track.fileDe(g.fixe ? g.s0 - .5 : n.s, n.lat);   // la file où il se trouve vraiment
        if (g.n > 0) {
          let v = but - g.n; const b = B.fork.get(g.s0), bord = v === -1 || v === 0;
          // le distrait : il s'aperçoit au dernier moment qu'il n'est pas dans la bonne file (rare, et seulement si la place est libre)
          if (bord && !g.fixe && !n.heavy && n.v > MS(25) && this.rand() < 0.13) { const w = v < 0 ? 1 : -1, lx = n.lat + 3.5 * w; if (!this.npcs.some((o) => o !== n && Math.abs(o.s - n.s) < (o.len + n.len) / 2 + 9 && Math.abs(o.lat - lx) < 2.4) && !(Math.abs(this._ps - n.s) < 22 && Math.abs(this._pl - lx) < 2.6)) { n.tard = true; n.blinker = w; if (w < 0) v = -1; else { v = 0; n.laneFrom = -1; n.lane = n.laneTo = 0; n.laneT = 0; n.signalT = 0.2; n.laneDur = 2.3; n.forced = true; } } }
          if (v < 0) { B.versBranche(n, b, v >= -1 ? 1.75 : -1.75); continue; }
          if (!(n.tard && n.laneT < 1)) { n.lane = n.laneFrom = n.laneTo = v; n.laneT = 1; }
          n.tard = false; n.exitPlan = null;
        } else {
          n.lane = n.laneFrom = n.laneTo = but - g.n; n.laneT = 1; n.exitPlan = null;
          if (n.lane > 3) { n.laneFrom = n.lane; n.laneTo = 3; n.laneT = 0; n.signalT = 0; }
        }
        n.gl = g; n.glD = null;
      }
      if (!g) n.glV = null;
      // l'axe du jeu glisse sous la voiture, pas la voiture : elle garde exactement sa file
      if (n.gl) { const d = track.decale(n.gl, n.s); if (n.glD != null) { n.lat += d - n.glD; const ds = Math.max(0.02, n.s - n.glS); n.hx = lerp(n.hx || 0, n.s - n.glS > 0.02 ? clamp(Math.atan2(d - n.glD, ds), -0.35, 0.35) : n.hx || 0, 0.15); } n.glD = d; n.glS = n.s; }
    }
  }

  // Lyon : bien avant une bifurcation, chacun choisit sa direction et se range calmement
  sePlacer(n, playerObs, dt) {
    const track = this.track; let g = null; for (const q of track.glisses) if (q.n > 0 && q.s0 > n.s && q.s0 - n.s < (q.vue || 520)) g = q;
    if (!g) { n.dirV = null; return false; }
    const d = g.s0 - n.s; if (n.dirV !== g) { n.dirV = g; n.dir2 = g.fixe ? n.lane >= g.n || this.rand() < 0.4 : n.heavy ? n.lane >= 2 : this.rand() < 0.8 ? n.lane >= 2 : n.lane < 2; }
    if (n.laneT < 1) return true;
    if (n.lane >= g.n !== n.dir2 && d > 70 && n.v > 3) { const t = n.lane + (n.dir2 ? 1 : -1); if (d < 330) n.blinker = n.dir2 ? 1 : -1; if (this.rand() < dt * 0.9 && this.gapOK(n, t, playerObs, 0.9 * n.persona.accept)) this.startLaneChange(n, t); }
    else if (d < 70) n.blinker = 0;
    return d < 260;
  }

  // position latérale (repère de la chaussée principale)
  computeLat(n) {
    const ky = 1 - (this.track.serre?.(n.s) || 0);
    if (n.mode === 'interfile') {
      const base = (n.gapT >= 1 ? this.ic(n.gapTo, n.s) : lerp(this.ic(n.gapFrom, n.s), this.ic(n.gapTo, n.s), smoothstep(0, 1, n.gapT))) + this.ecarte(n.s, n.gapTo, false);
      // v93 : il vise le milieu de l'espace réellement libre entre les deux files
      const L = this.track.length, c0 = base + (n.yieldOff || 0) * ky; let g = -9, d = 9, go = null, dO = null;
      for (const o of this.npcs) { if (o === n || o.mode === 'branche' || o.mode === 'interfile') continue; const ds = loopDelta(o.s, n.s, L), m = (o.len + n.len) / 2; if (ds < -m || ds > m + 5 + n.v * .6) continue; const e = o.lat - c0; if (Math.abs(e) > 3) continue; if (o.lat < n.lat) { if (e + o.wid / 2 > g) { g = e + o.wid / 2; go = o; } } else if (e - o.wid / 2 < d) { d = e - o.wid / 2; dO = o; } }
      if (this.evCones?.length) for (const o of this.evCones) { const ds = loopDelta(o.s, n.s, L); if (ds < -n.len || ds > 14 + n.v) continue; const e = o.lat - c0; if (Math.abs(e) > 2) continue; const w = (o.wid || .4) / 2 + .15; if (e < .1) g = Math.max(g, e + w); else d = Math.min(d, e - w); }
      if (d - g < n.wid + .3) { if (go) go.pousT = -.9; if (dO) dO.pousT = .9; }   // trop étroit : les deux voitures se décalent d'un souffle
      const q = n.wid / 2 + .22, vis = d - g < 2 * q ? (g > -9 && d < 9 ? (g + d) / 2 : 0) : clamp(0, g + q, d - q);
      n.fil = lerp(n.fil || 0, n.niche ? 0 : clamp(vis, -.8, .8), .06);
      return c0 + n.fil + (n.gl && !n.gl.fixe ? this.track.decale(n.gl, n.s) : 0);
    }
    if (n.mode === 'emerg') return n.cor ? this.ic(0, n.s) + this.ecarte(n.s, 0, true) : lerp(this.lc(n.laneFrom, n.s), this.lc(n.laneTo, n.s), n.laneT);
    let laneLat = lerp(this.lc(n.laneFrom, n.s), this.lc(n.laneTo, n.s), n.laneT) + (n.yieldOff + (n.laneOff || 0)) * ky + (n.gl && !n.gl.fixe ? this.track.decale(n.gl, n.s) : 0);
    if (!n.laneOff && !n.crsCol && !n.convoy2) laneLat += (n.laneTo === 0 ? -Math.abs(n.bias) : n.laneTo === 1 ? Math.abs(n.bias) : n.bias) * (this.track.lyon ? 0.5 : 1) + 0.07 * Math.sin(this.time * 0.31 + n.phPh * 3) * Math.min(1, n.v / 6);
    // v23 : conducteur au téléphone — dérive lente dans sa voie, puis se recale d'un coup de volant
    if (n.pousT) { const sg = Math.sign(n.pousT); n.pousT = Math.abs(n.pousT) < .02 ? 0 : n.pousT - sg * .016; laneLat += sg * .38 * ky * Math.min(1, Math.abs(n.pousT) * 3); }
    if (n.phone && n.mode === 'lane') {
      const t = this.time * 0.45 + n.phPh;
      laneLat += (this.track.lyon ? 0.25 : 0.55) * Math.sin(t) * Math.max(0, Math.sin(t * 0.37));
    }
    if ((n.mode === 'exit' || n.mode === 'enter') && n.ramp) {
      const o = this.rampGeom(n);
      if (!o) return laneLat;
      n.y = o.hr;
      const rl = this.track.mainEdgeAt(n.s) + o.gap + o.w * 0.5;
      return lerp(laneLat, rl, smoothstep(0, 1, n.rampBlend));
    }
    n.y = null;
    // v87 : le long d'une scène d'accident, on serre du côté opposé
    if (this.track.lyon && this.evL?.length && n.mode === 'lane' && n.laneT >= 1) { const c = this.lc(n.laneTo, n.s); if (this.laneClosedAt(n.s, n.laneTo + 1, 25)) laneLat = Math.min(laneLat, c - .18); else if (this.laneClosedAt(n.s, n.laneTo - 1, 25)) laneLat = Math.max(laneLat, c + .18); }
    return laneLat;
  }
  latOf(n) { return n.lat; }

  // le couloir d'interfile visé est-il libre (autre moto proche) ?
  gapFree(n, gap) {
    for (const o of this.npcs) {
      if (o === n || o.mode !== 'interfile') continue;
      if (o.gapTo !== gap && o.gapFrom !== gap) continue;
      const d = loopDelta(o.s, n.s, this.track.length);
      if (d > -12 && d < 18) return false;
    }
    return true;
  }

  // vitesse cible locale (bouchons, fermetures, chantiers)
  localLimit(s, lane) {
    let lim = Infinity;
    for (const j of this.jams) {
      const d = loopDelta(s, j.s, this.track.length);
      if (d > -j.len / 2 && d < j.len / 2) {
        const ease = Math.sin(Math.min(Math.max(0, j.age) / 4, 1) * Math.PI / 2) * Math.min(1, Math.max(0, (j.life - j.age) / 6));
        const laneEase = 1 - (this.level === 2 ? 0.12 : 0.35) * Math.abs(Math.sin(j.age * 0.5 + lane * 1.8));
        let floor = MS(this.LV.jamMin + lane * (this.level === 2 ? 1.2 : 2.4));
        if (this.reserved && lane === 0) floor = MS(14);
        lim = Math.min(lim, Math.max(0, lerp(this.track.lyon ? MS(75) : MS(50), floor, j.sev * ease * laneEase)));
      }
    }
    for (const z of this.slowZones) {
      const d = wrap(s - z.s0, this.track.length);
      if (d < wrap(z.s1 - z.s0, this.track.length)) lim = Math.min(lim, z.v);
    }
    return lim;
  }

  laneClosedAt(s, lane, lookahead = 0) {
    for (const c of this.closures) {
      const d = wrap(c.s0 - s, this.track.length);
      const inside = wrap(s - c.s0, this.track.length) < wrap(c.s1 - c.s0, this.track.length);
      if ((inside || d < lookahead && !c.glisse) && c.lanes.includes(lane)) return true;
    }
    return false;
  }

  // ---------- mise à jour principale --------------------------------------
  update(dt, player, events) {
    this.time += dt; this._pv0 = player.v;
    this.sfx.length = 0;
    this.flashBehindPlayer = Math.max(0, (this.flashBehindPlayer || 0) - dt);
    const track = this.track;
    const L = track.length;
    const playerS = player.s;
    const LV = this.LV;
    this.ps = playerS;
    this.evL = events ? events.closures : null;
    const obs = events ? events.obstacles() : null; this.evObs = obs && obs.filter((o) => !o.cone); this.evCones = obs && obs.filter((o) => o.cone);
    this.evC = track.lyon && events ? events.closures : null;
    this.closures = (events ? events.closures : []).concat(this.track.laneDrops || []);
    this.slowZones = events ? events.slowZones : []; if (track.lents) this.slowZones = this.slowZones.concat(track.lents);
    if (track.glisses) { this._ps = playerS; this._pl = player.lat; this.glisser(track); track.branches.maj(this, dt, player); this.npcs = this.npcs.filter((n) => !(n.gone && n.mode === 'branche' && (this.release(n.bundle), true))); }
    this.oppZones = events && events.oppZones ? events.oppZones : [];

    // bouchons fantômes
    this.nextJamAt -= Math.max(player.v, MS(8)) * dt * (track.lyon ? [0, .45, 1, .7][this.level] : 1);
    if (this.nextJamAt <= 0) {
      this.jams.push({
        s: wrap(playerS + 700 + this.rand() * 900, L),
        len: lerp(LV.jamLen[0], LV.jamLen[1], this.rand()),
        sev: lerp(LV.jamSev[0], LV.jamSev[1], this.rand()),
        age: 0, life: (this.level === 2 ? 40 : 26) + this.rand() * 30,
      });
      this.nextJamAt = lerp(LV.jamEvery[0], LV.jamEvery[1], this.rand()) / (1 + this.lap * CFG.LAP_DENSITY_GAIN);
    }
    // v26 : accordéon des heures de pointe — train de vagues d'arrêt / redémarrage qui remonte la file
    // (≈ 16 km/h vers l'arrière) : on pile, on repart, on repile… sans cause visible
    {
      const h = this.hour ?? 14, rush = (h >= 7 && h < 10) || (h >= 16.5 && h < 20);
      this.nextWaveAt = (this.nextWaveAt ?? 900) - Math.max(player.v, MS(6)) * dt;
      if (this.level >= 1 && this.nextWaveAt <= 0) {
        this.nextWaveAt = (rush ? 1300 : 3200) + this.rand() * (rush ? 1200 : 2500);
        const s0 = wrap(playerS + 650 + this.rand() * 500, L), n = 3 + Math.floor(this.rand() * 3);
        for (let k = 0; k < n; k++) this.jams.push({ s: wrap(s0 + k * (150 + this.rand() * 60), L), len: 45 + this.rand() * 25, sev: track.lyon && this.level === 1 ? .5 + this.rand() * .2 : 0.88 + this.rand() * 0.1, age: -k * 0.5, life: 75 + this.rand() * 30, wave: true });
      }
    }
    // v23 : un accident (ou une panne qui mord sur la voie) crée une vraie file qui remonte en amont
    if (events && this.level >= 1) {
      for (const e of events.active || []) {
        if (e.type !== 'accident' && e.type !== 'panne' || !e.lanes.length) continue;
        if (!this.jams.some((j) => j.ev === e)) this.jams.push({ ev: e, s: e.s0, len: 40, sev: (e.type === 'accident' ? 0.9 : 0.6) * (track.lyon ? .68 : 1), age: 0, life: 1e9, grow: true });
      }
    }
    for (const j of this.jams) {
      j.age += dt;
      if (j.ev) {
        // la queue s'allonge (jusqu'à ~600 m en trafic chargé), la tête reste au droit de l'accident
        const maxLen = (this.level === 2 ? 650 : this.level === 3 ? 480 : 320) * (j.ev.type === 'panne' ? 0.5 : 1) * (track.lyon ? .45 : 1);
        j.len = Math.min(maxLen, j.len + dt * 5);
        j.s = wrap(j.ev.s0 + 30 - j.len / 2, L);
        if (!(events?.active || []).includes(j.ev) && j.life > j.age + 8) j.life = j.age + 8;
      } else j.s = wrap(j.s - dt * (j.wave ? 4.5 : 1.2), L);
    }
    this.jams = this.jams.filter((j) => j.age < j.life);

    // population, entrées, secours
    const laneK = Math.max(0.6, this.laneCount(playerS) / CFG.LANES);
    const target = Math.round(this.params().count * this.localDensity(playerS) * laneK);
    const tries = this.level === 2 ? 6 : this.level === 3 ? 5 : this.level === 1 ? 3 : 1;
    for (let k = 0; k < tries && this.npcs.length < target; k++) {
      if (this.rand() < 0.4) this.spawnNPC(playerS, this.rand() < (player.v > MS(20) ? 0.72 : 0.5));
    }
    if (this.ramps) {
      this.entryT = (this.entryT ?? 2) - dt;
      if (this.entryT <= 0) { this.entryT = LV.entryEvery * (0.5 + this.rand()); if (this.npcs.length < target * 1.2) this.spawnEntry(playerS); }
      this.queueT = (this.queueT ?? 0) - dt;
      if (this.queueT <= 0) { this.queueT = 1.5; this.spawnExitQueue(playerS); }
    }
    // v27 : la nuit — convoi exceptionnel escorté, engins de nettoyage de la Ville
    {
      const h = this.hour ?? 14, night = h >= 22 || h < 5.5;
      this.convoyT = (this.convoyT ?? 40 + this.rand() * 60) - dt;
      if (night && this.convoyT <= 0) { this.convoyT = 200 + this.rand() * 200; if (!this.npcs.some((n) => n.convoy2)) this.spawnConvoy(playerS); }
      this.washT = (this.washT ?? 20 + this.rand() * 40) - dt;
      if (night && this.washT <= 0) { this.washT = 120 + this.rand() * 150; if (!this.npcs.some((n) => n.cleaner)) this.spawnCleaner(playerS); }
    }
    this.emergT = (this.emergT ?? lerp(LV.emergEvery[0], LV.emergEvery[1], this.rand()) * 0.5) - dt;
    if (this.emergT <= 0 && !this.npcs.some((n) => n.mode === 'emerg')) {
      this.emergT = lerp(LV.emergEvery[0], LV.emergEvery[1], this.rand());
      this.spawnEmergency(playerS);
    }

    this.crsT = (this.crsT ?? 70 + this.rand() * 80) - dt;
    if (this.crsT <= 0 && !this.npcs.some((n) => n.mode === 'emerg' || n.crsCol)) this.crsT = this.spawnCRS(playerS) ? 200 + this.rand() * 160 : 8;

    // pré-calcul des positions latérales
    for (const n of this.npcs) if (n.mode !== 'branche') { n.latT = this.computeLat(n) + (track.ecart ? track.ecart(n.s) : 0); if (n.kL) n.v0 = MS(Math.min(track.limite(n.s), track.limite(n.s + 45))) * n.kL; } // trajectoire visée ; n.lat = position réelle
    const rel = (npc) => loopDelta(npc.s, playerS, L);
    this.npcs.sort((a, b) => rel(a) - rel(b));
    // positions relatives figées pour cette image : la recherche du meneur ne parcourt
    // que les véhicules situés devant (tableau trié), au lieu de tout le trafic
    const relArr = this.npcs.map(rel);
    const playerObs = { s: playerS, lat: player.lat, v: player.v, len: player.len, wid: player.wid, isPlayer: true };
    const emergs = this.npcs.filter((n) => n.mode === 'emerg' || n.mode === 'chase');
    const prios = emergs.map((e) => e._pr = Object.assign(e._pr || {}, { ref: e, s: e.s, lat: e.lat, v: e.v, wid: e.wid, genre: e.tow ? 'orange' : 'bleu', cor: e.mode === 'chase' || e.cor }));
    if (player.gyro) prios.push(this._prJ = Object.assign(this._prJ || { ref: player }, { s: playerS, lat: player.lat, v: player.v, wid: player.wid, genre: player.gyro, cor: null }));   // gyrophares du joueur : 'bleu' (deux-tons), 'muet' (bleu sans son), 'orange'
    this.motoBehindPlayer = false;
    this.emergBehindPlayer = null;
    for (const e of emergs) {
      const d = loopDelta(playerS, e.s, L);
      if (d > 0 && d < 110) this.emergBehindPlayer = { npc: e, dist: d };
    }
    const wet = this.wet;
    player._acc = dt > 0 ? lerp(player._acc || 0, clamp((player.v - (player._pv ?? player.v)) / dt, -9, 5), 0.35) : 0; player._pv = player.v;
    playerObs.acc = player._acc;
    this.pairMerges();

    for (let i = 0; i < this.npcs.length; i++) {
      const n = this.npcs[i];
      if (n.mode === 'chase' || n.mode === 'branche') continue; // motard en poursuite : piloté par police.js
      const myLat = n.lat;
      const myMoving = Math.abs(n.latT - n.lat) > 0.4;
      const special = n.mode === 'interfile' || n.mode === 'emerg' && n.cor;

      // — leader (même couloir) —
      let leader = null, gap = 1e9;
      for (let j = Math.max(0, i - 4); j < this.npcs.length; j++) {
        if (j === i) continue;
        if (relArr[j] - relArr[i] > 140) break;
        const o = this.npcs[j];
        const d = loopDelta(o.s, n.s, L);
        if (d <= 0.1 || d > 130) continue;
        const sp = special || o.mode === 'interfile' || o.mode === 'emerg' && o.cor || o.mode === 'chase';
        const thr = sp ? (o.wid + n.wid) / 2 + 0.15 : (o.wid + n.wid) / 2 + 0.55;
        // couloir occupé maintenant, couloir visé pendant un déport, et
        // véhicule devant qui se rabat dans notre couloir (on lui laisse la place)
        const hit = Math.abs(o.lat - myLat) < thr
          || (myMoving && Math.abs(o.lat - n.latT) < thr && d < 45)
          || (Math.abs(o.latT - o.lat) > 0.4 && Math.abs(o.latT - myLat) < thr - 0.2 && d < 30);
        // fermeture à franchir : on laisse s'insérer « en fermeture éclair » le véhicule arrêté devant
        const zip = !hit && n.mode === 'lane' && o.mode !== 'enter' && o.mergeReq != null && o.mergeReq === n.laneTo && n.laneT >= 1 && d < 24 && d > (o.len + n.len) / 2 + 0.6   // v53 : à sa hauteur, on ne l'attend pas (sinon blocage mutuel)
          && Math.abs(o.lat - myLat) < 4.4 && !(n.personaKey === 'presse' && n.aggro > 0.8);
        if (hit || zip) {
          const g = d - (o.len + n.len) / 2;
          if (g < gap) { gap = g; leader = o; }
        }
      }
      {
        const d = loopDelta(playerObs.s, n.s, L);
        const thr = special ? (playerObs.wid + n.wid) / 2 + 0.2 : (playerObs.wid + n.wid) / 2 + 0.55;
        if (d > 0.1 && d < 130 && Math.abs(playerObs.lat - myLat) < thr) {
          const g = d - (playerObs.len + n.len) / 2;
          if (g < gap) { gap = g; leader = playerObs; }
        }
      }

      // fermeture de voie (accident, travaux, voie supprimée) : obstacle fixe
      if (n.mode === 'lane') {
        for (const c of this.closures) {
          if (c.glisse || !c.lanes.includes(n.lane) || n.exitPlan && this.track.affectee?.(n.s) === n.exitPlan.j || (n.laneT < 1 && !c.lanes.includes(n.laneTo) && n.laneT > 0.5)) continue;
          const d = loopDelta(c.s0, n.s, L);
          if (d > 0 && d < 140) {
            const g2 = d - n.len / 2 - 1.5;
            if (g2 < gap) { gap = Math.max(0.3, g2); leader = { v: 0, s: c.s0, len: 0, wid: 0 }; }
          }
        }
      }

      // v87 : épaves, fourgons, personnes : personne ne leur passe au travers, quelle que soit la façon de rouler
      if (this.evObs?.length) for (const o of this.evObs) {
        const d = loopDelta(o.s, n.s, L); if (d < -(n.len + o.len) / 2 || d > 110) continue;
        const ec = Math.abs(o.lat - myLat) - (o.wid + n.wid) / 2; if (ec > .12) continue;
        const g2 = d - (n.len + o.len) / 2 - .8; if (g2 < gap) { gap = Math.max(.1, g2); leader = { v: 0, s: o.s, len: o.len, wid: o.wid }; }
      }

      // péage : on attend que la barrière se lève
      if (this.peage && n.s > 23850 && n.s < 24010) { const g2 = this.peage.gap(n, dt); if (g2 != null && g2 < gap) { gap = g2; leader = { v: 0, s: n.s + g2, len: 0, wid: 0 }; } }

      // v23 : feu de régulation d'accès au rouge sur la bretelle : arrêt à la ligne
      if (n.mode === 'enter' && n.ramp && this.rampLife) {
        const st = this.rampLife.stopGap(n);
        if (st != null && st < gap) { gap = st; leader = { v: 0, s: n.s + st, len: 0, wid: 0 }; }
      }

      // — vitesse désirée —
      const laneForLim = special ? 1 : n.lane;
      // ondes de ralentissement de fond : elles ne concernent que les véhicules en peloton
      // (quelqu'un devant à moins de ~45 m) — personne ne freine sur une route dégagée
      const inPlatoon = n.mode !== 'lane' || (leader && gap < 45);
      let lim = Math.min(this.localLimit(n.s, laneForLim), n.mode === 'emerg' || !inPlatoon ? Infinity : this.baseLimit(n.s, n.mode === 'interfile' ? n.gapTo : n.laneTo));
      if (lim < MS(11) && n.mode === 'lane') {   // v93 : on referme l'espace jusqu'au pare-chocs arrêté devant ; on repart dès que ça repart ; jamais arrêté devant une route vide
        if (leader && gap < 70) { if (leader.v < 1.2) { if (gap > 4) lim = MS(11); } else if (gap > (this.level === 2 ? 12 : 9)) lim = Math.max(lim, Math.min(MS(this.level === 2 ? 11 : 16), leader.v + 1.2)); }
        else if (Math.abs(loopDelta(n.s, playerS, L)) < 150) lim = MS(25);
      }
      let v0 = Math.min(n.v0 * (1 - (this.track.lyon ? 0.05 : 0.12) * wet) * (1 - 0.45 * (this.snow || 0)), lim);   // v24 : neige : on roule au pas
      if (n.mode === 'interfile') v0 = n.fusee ? Math.min(n.v0, Math.max(lim + MS(48), MS(62))) : Math.min(n.v0, Math.max(lim + MS(this.level === 2 ? 22 : 18), MS(this.level === 2 ? 28 : 25))); if (this.peage && n.s > 23870 && n.s < 24020) v0 = Math.min(v0, MS(28));
      if (n.moto && this.closures.length) for (const c of this.closures) { if (c.glisse) continue; const d = loopDelta(c.s0, n.s, L), e = loopDelta(c.s1 ?? c.s0 + 60, n.s, L); if (d < 150 && e > -5) { v0 = Math.min(v0, MS(d > 60 ? 45 : 26)); n.presC = .5; } }   // v93 : près d'un accident, les motos ralentissent et ne slaloment plus
      if (n.presC > 0) n.presC -= dt;
      if (n.fuite > 0 && !(n.presC > 0)) { n.fuite -= dt; v0 = Math.max(v0, MS(62)); } if (n.stopT > 0) { n.stopT -= dt; v0 = Math.min(v0, .9); }
      if (n.mode === 'emerg') v0 = n.v0;
      if (track.vCourbe) v0 = Math.min(v0, track.vCourbe(n.s + n.v * .4) * (n.heavy ? .84 : n.fou ? 1.14 : n.kL > 1.12 ? 1.07 : 1));   // v84 : on ralentit pour les virages
      if (n.mode === 'exit' || n.mode === 'enter') v0 = Math.min(v0, this.rampSpeed(n));
      if (n.mode === 'lane') v0 *= 1 + 0.045 * Math.sin(this.time * 0.09 + n.phPh * 5);   // v57 : personne ne tient une vitesse au km/h près
      if (n.exitPlan && n.mode === 'lane') v0 = Math.min(v0, this.exitApproachSpeed(n));
      if (n.reactCd > 0) n.reactCd -= dt;
      if (n.blockT > 0) { // conducteur vexé : il cale sa vitesse sous la vôtre et ne cède pas
        n.blockT -= dt;
        const dp = loopDelta(n.s, playerS, L);
        if (dp > 0 && dp < 40) v0 = Math.min(v0, Math.max(MS(15), player.v - 2.5));
        else n.blockT = 0;
      }
      // coups de frein inexpliqués : seulement les rares conducteurs erratiques, espacés
      if (n.style === 'erratique' && n.mode === 'lane' && n.v > MS(25)) {
        n.panicAt -= n.v * dt;
        if (n.panicAt < 0) { n.panicAt = 2500 + this.rand() * 5000; n.brakeFlash = 0.6 + this.rand() * 0.6; }
      }
      if (n.brakeFlash > 0) { n.brakeFlash -= dt; v0 = Math.min(v0, n.v * 0.7); }
      if (n.courtesyT > 0) { n.courtesyT -= dt; v0 = Math.min(v0, Math.max(n.v * 0.86, MS(6))); }   // v26 : laisse la place (clignotant du joueur)

      // — IDM —
      let free = Math.max(1 - Math.pow(n.v / Math.max(v0, 0.1), 4), -2);
      // accélération de confort : relances franches en trafic dense (on « recolle » vite)
      const A = CFG.IDM_A * (this.level === 3 ? 1.25 : 1) * (n.heavy ? 0.7 : 1) * (n.personaKey === 'presse' ? 1.15 : n.personaKey === 'dimanche' ? 0.85 : 1);
      // ralentir vers une vitesse cible plus basse (bouchon annoncé, zone lente) : décélération
      // de confort propre au conducteur, pas un coup de frein
      if (free < 0 && n.mode !== 'emerg' && !(n.brakeFlash > 0)) free = Math.max(free, -(n.b * (n.style === 'tardif' ? 0.9 : 0.55)) / A);
      const Tg = CFG.IDM_T * n.persona.T * (1 + 0.35 * wet + 0.8 * (this.snow || 0)) * (n.style === 'tardif' ? 0.85 : 1);
      const s0 = this.level === 2 ? 1.6 : this.level === 3 ? 1.9 : CFG.IDM_S0;
      // v57 : IDM « amélioré » + heuristique d'accélération constante (Kesting 2010) : quand quelqu'un se rabat devant,
      // on lève le pied et on recrée la distance au lieu de piler ; on ne freine fort que s'il le faut vraiment
      const suivre = (g, vl, al, T, coop) => {
        g = Math.max(g, 0.4);
        const dv = n.v - vl, z = (s0 + Math.max(0, n.v * T + (n.v * dv) / (2 * Math.sqrt(A * (n.b || CFG.IDM_B))))) / g, af = A * free;
        const a = af >= 0 ? (z >= 1 ? A * (1 - z * z) : af < 0.02 ? af : af * (1 - Math.pow(z, (2 * A) / af))) : z >= 1 ? af + A * (1 - z * z) : af;
        al = Math.min(al || 0, A);
        const cah = vl * dv <= -2 * g * al ? (n.v * n.v * al) / Math.max(0.5, vl * vl - 2 * g * al) : al - (dv > 0 ? (dv * dv) / (2 * g) : 0);
        const b = n.b || 2;
        return a >= cah ? a : (1 - coop) * a + coop * (cah + b * Math.tanh((a - cah) / b));
      };
      let acc = A * free;
      if (leader) {
        acc = suivre(gap, leader.v, leader.acc, Tg, 0.88);
        // regarder deux voitures devant : on lève le pied dès que ça freine plus loin (sauf distraits et freineurs tardifs)
        const l2 = leader._ld;
        if (l2 && n.style !== 'tardif' && leader._gap < 45 && l2.v < n.v) acc = Math.min(acc, Math.max(-2.6, suivre(gap + leader.len + leader._gap, l2.v, l2.acc, Tg * 1.5, 0.9)));
      }
      // fermeture éclair : on vise l'arrière de celui qui nous précédera (freinage doux seulement)
      if (n.zipLead) {
        const o = n.zipLead, g = loopDelta(o.s, n.s, L) - (o.len + n.len) / 2;
        if (g > -1) acc = Math.min(acc, Math.max(n.mode === 'enter' ? -2.8 : -2.0, suivre(g + 0.4, o.v, o.acc, Tg * 0.6, 0.9)));
      }
      n._ld = leader && leader.len ? leader : null; n._gap = gap;
      // redémarrage : on ne repart qu'une fois que celui de devant a vraiment bougé, après son temps de réaction
      if (n.v < 0.25 && n.mode !== 'emerg' && n.mode !== 'interfile') {
        if (!leader || gap > s0 + 1.1 || leader.v > 0.9) n.goT += dt; else n.goT = 0;
        if (n.goT < n.react) acc = Math.min(acc, 0);
      } else if (n.v > 0.8) n.goT = 0;
      if (v0 < 0.3 && n.v < 0.4) acc = Math.min(acc, 0);
      acc = clamp(acc, -8.5 * (1 - 0.25 * wet), 3.2);
      // temps de réaction / douceur : la pédale ne passe pas instantanément d'un extrême à l'autre
      // (le freinage peut s'établir vite, l'accélération reprend progressivement)
      // mise en freinage progressive pour les conducteurs doux (sauf urgence : distance très courte)
      const urgent = leader && gap < Math.max(4, n.v * 0.6);
      const onset = urgent || n.style !== 'doux' || n.brakeFlash > 0 ? 24 : 7;
      acc = acc < n.acc ? Math.max(acc, n.acc - onset * dt) : Math.min(acc, n.acc + 5.5 * dt);
      // warnings : gros freinage à l'approche d'un ralentissement
      if (acc < -3.2 && n.v > MS(30) && n.hazardT <= 0 && this.rand() < (n.style === 'tardif' ? 0.7 : 0.45) && n.mode === 'lane') n.hazardT = 3 + this.rand() * 4;
      // v23 : à l'approche d'une file arrêtée, on allume ses warnings (queue de bouchon)
      if (n.mode === 'lane' && leader && leader !== playerObs && leader.v < MS(12) && n.v > MS(28) && gap < 70 && n.hazardT <= 0 && this.rand() < 0.6) n.hazardT = 4 + this.rand() * 4;
      if (n.forgotHaz) n.hazardT = 1;
      if (n.hazardT > 0) n.hazardT -= dt;
      n.acc = acc;
      n.v = Math.max(0, n.v + acc * dt);
      const sA = n.s; n.s = wrap(n.s + n.v * dt, L); if (track.ecart && n.s > sA) { n.lat += track.ecart(n.s) - track.ecart(sA); n.hy = Math.atan((track.ecart(n.s + 2) - track.ecart(n.s - 2)) / 4); }

      // — klaxons —
      n.hornCd -= dt;
      if (leader === playerObs && gap < 7 && n.v < MS(12) && player.v < n.v0 * 0.5) n.stuckT += dt; else n.stuckT = Math.max(0, n.stuckT - dt);
      if (n.hornCd <= 0) {
        const near = Math.abs(loopDelta(n.s, playerS, L)) < 90;
        if (n.stuckT > 2.2 && near) {
          this.sfx.push({ type: n.mode === 'emerg' ? 'airhorn' : CATALOG[n.id].kind === 'moto' ? 'mhorn' : 'horn', s: n.s, lat: n.lat });
          if (n.mode === 'interfile') this.motoBehindPlayer = true;
          n.hornCd = 2.5 + this.rand() * 3;
        } else if (this.level >= 1 && n.v < MS(8) && near && this.rand() < (this.level === 2 ? 0.05 : this.level === 3 ? 0.035 : 0.02)) {
          this.sfx.push({ type: 'horn', s: n.s, lat: n.lat, far: true });
          n.hornCd = 8 + this.rand() * 12;
        } else n.hornCd = 1 + this.rand() * 2;
      }
      if (n.mode === 'interfile' && leader === playerObs && gap < 14) this.motoBehindPlayer = true;

      // v24 : roue arrière (rare, motard en voie, route dégagée devant)
      if (n.wheelieAt > 0) {
        n.wheelieAt -= n.v * dt;
        if (n.wheelieAt <= 0) { n.wheelieT = 2.5 + this.rand() * 2; n.wheelieAt = 1500 + this.rand() * 3000; }
      }
      if (n.wheelieT > 0 && (!leader || gap > 30) && n.v > MS(25)) { n.wheelieT -= dt; n.wheelie += (0.32 - n.wheelie) * Math.min(1, dt * 3); }
      else { n.wheelieT = 0; n.wheelie = Math.max(0, (n.wheelie || 0) - dt * 0.9); }
      // v24 : collé derrière le joueur qui traîne à gauche → appel de phares (et parfois klaxon)
      n.flashT = Math.max(0, (n.flashT || 0) - dt);
      if (n.mode === 'lane' && leader === playerObs && gap < 16 && n.v0 > player.v + 2.5 && n.laneTo === 0 && player.lat < this.lc(0, player.s) + 1.5) {
        n.tailT = (n.tailT || 0) + dt;
        if (n.tailT > 1.6 && !(n.flashCd > 0)) {
          n.flashT = 0.7; n.flashCd = 4 + this.rand() * 4; this.flashBehindPlayer = 1.5;
          if (this.rand() < 0.35 || n.zz) this.sfx.push({ type: 'horn', s: n.s, lat: n.lat });
        }
      } else n.tailT = 0;
      if (n.flashCd > 0) n.flashCd -= dt;
      if (track.lyon) this.presser(n, leader, gap, playerObs, dt);

      // — modes —
      if (n.moto && (n.mode === 'lane' || n.mode === 'interfile')) this.majMoto(n, leader, gap, playerObs, dt);
      if (n.mode === 'lane') this.updateLaneMode(n, leader, gap, playerObs, dt);
      else if (n.mode === 'emerg') this.majUrgence(n, leader, gap, playerObs, dt);
      else if (n.mode === 'interfile') this.updateInterfile(n, dt);
      else if (n.mode === 'exit') this.updateExit(n, dt);
      else if (n.mode === 'enter') this.updateEnter(n, playerObs, dt);

      // v93 : véhicules prioritaires — la plupart s'écartent, certains tardent, d'autres s'en moquent
      let yt = n.mode === 'emerg' || n.mode === 'chase' ? 0 : this.ceder(n, prios, playerObs, dt);
      // v57 : les files de gauche s'écartent un peu quand un deux-roues remonte
      if (!yt && n.mode === 'lane' && n.motoT > 0) { n.motoT -= dt; yt = n.laneTo === 0 ? -0.28 : n.laneTo === 1 ? 0.28 : 0; }
      n.yieldOff = lerp(n.yieldOff, yt, Math.min(1, dt * 1.3));

      // lacet visuel
      this.dynamics(n, dt);
    }
    this.resolveOverlaps(playerObs);

    // recyclage hors fenêtre / fin de bretelle
    for (let i = this.npcs.length - 1; i >= 0; i--) {
      const n = this.npcs[i];
      const d = loopDelta(n.s, playerS, L);
      if ((n.mode === 'chase' || n.mode === 'branche') && !n.gone) continue;
      if (n.gone || (d > LV.winA + 60 && !(n.tow && d < 1800)) || d < -LV.winB - (n.crsCol ? 260 : n.mode === 'emerg' ? 120 : this.track.lyon && d > -LV.winB - 400 && this.enVue(n.s, playerS, 300) ? 420 : 60)) {   // v26 : la dépanneuse reste simulée jusqu'à l'accident
        this.release(n.bundle);
        this.npcs.splice(i, 1);
      }
    }

    // — sens extérieur (décoratif) —
    while (!this.track.lyon && this.oncoming.length < CFG.ONCOMING_COUNT * LV.onc * this.quality) {
      const id = pickWeighted(this.rand, CAR_IDS, CAR_W);
      const so = wrap(playerS + this.rand() * 700 - 100, L);
      const laneO = (this.rand() * (this.track.lanesAt ? this.track.lanesAt(playerS) : CFG.LANES)) | 0;
      if (this.oncoming.some((q) => q.lane === laneO && Math.abs(loopDelta(q.s, so, L)) < 14)) break;
      this.oncoming.push({
        id, bundle: this.acquire(id),
        s: so,
        v: this.level === 2 ? MS(6 + this.rand() * 26) : this.level === 3 ? MS(18 + this.rand() * 30) : MS(40 + this.rand() * 25),
        lane: laneO,
        len: CATALOG[id].dims[0],
      });
    }
    // sens extérieur : suivi simple par voie (ils roulent vers les s décroissants)
    for (const o of this.oncoming) {
      o.v0 = o.v0 ?? o.v;
      let gap = 1e9, lead = null;
      for (const q of this.oncoming) {
        if (q === o || q.lane !== o.lane) continue;
        const d = loopDelta(o.s, q.s, L) - (o.len + q.len) / 2; // q devant o si o.s > q.s
        if (d > -0.5 && d < gap) { gap = d; lead = q; }
      }
      let want = lead ? Math.min(o.v0, lead.v + (gap - 6) * 0.5) : o.v0;
      for (const z of this.oppZones) if (wrap(o.s - z.s0, L) < wrap(z.s1 - z.s0, L)) want = Math.min(want, MS(16)); // curiosité
      o.v = Math.max(0, o.v + clamp(want - o.v, -6 * dt, 2 * dt));
      if (lead && gap < 1.5) o.v = Math.min(o.v, lead.v);
    }
    for (let i = this.oncoming.length - 1; i >= 0; i--) {
      const o = this.oncoming[i];
      o.s = wrap(o.s - o.v * dt, L);
      const d = loopDelta(o.s, playerS, L);
      if (d < -120 || d > 850) {
        this.release(o.bundle);
        this.oncoming.splice(i, 1);
      }
    }

    this.place(player);
  }

  // v57 : insertions coopératives — chaque entrant choisit son créneau ; celui de derrière lui ouvre la porte
  // (un sur un, en alternance), l'entrant cale son allure sur celui de devant
  pairMerges() {
    const L = this.track.length;
    for (const n of this.npcs) { n.zipLead = null; if (n.mode === 'interfile' && n.v > 3) for (const o of this.npcs) if (o.mode === 'lane' && o.laneTo < 2 && o.polite > 0.3) { const d = loopDelta(o.s, n.s, L); if (d > 0 && d < 32) o.motoT = 0.6; } }
    for (const e of this.npcs) {
      if (e.mode !== 'enter' || e.merging || !e.ramp) continue;
      const g = this.rampGeom(e); if (!g || g.vv < -(e.ramp.par + e.ramp.taper) - 25 || g.vv > 45) continue;
      if (e.v < 1.2) e.enterW = Math.max(e.enterW || 0, 0.01);
      const right = this.rightLane(e.s); let f = null, fd = 1e9, b = null, bd = 1e9;
      for (const o of this.npcs) {
        if (o === e || o.mode !== 'lane' && !o.merging || o.laneTo !== right && o.lane !== right) continue;
        const d = loopDelta(o.s, e.s, L), lon = (o.len + e.len) / 2;
        // celui qui est à sa hauteur passe devant ; celui qui est nettement derrière laisse la place
        if (d > -lon - 0.4) { if (d < 45 && d < fd) { f = o; fd = d; } }
        else if (-d < bd && -d < 55) { b = o; bd = -d; }
      }
      if (f) e.zipLead = f;
      if (b && !b.zipLead && (e.enterW || 0) > 3) b.zipLead = e;   // il attend depuis un moment : le suivant s'arrête pour le laisser passer
      else if (b && !b.zipLead && !(b.personaKey === 'presse' && b.polite < 0.55) && !b.phone && !b.exitPlan) b.zipLead = e;
      e.flowV = f && fd < 30 ? f.v : b ? b.v : null;
    }
  }

  ceder(n, prios, playerObs, dt) {
    if (n.fuyard || n.mode === 'exit' || n.mode === 'enter' || n.mode === 'branche') return 0;
    const L = this.track.length; let P = null, pd = 1e9; for (const e of prios) { const d = loopDelta(n.s, e.s, L); if (d > -10 && d < (e.genre === 'bleu' ? 130 : 80) && Math.abs(d) < pd) { P = e; pd = Math.abs(d); } }
    if (!P) { n.ced = null; n.niche = 0; return 0; }
    if (!n.ced || n.ced.ref !== P.ref || n.ced.g !== P.genre) {
      // part de ceux qui s'écartent vite / qui mettent du temps ; les autres ne bougent pas
      const [a, b] = P.genre === 'bleu' ? [.70, .90] : P.genre === 'muet' ? [.48, .74] : [.04, .08], u = this.rand() * (n.personaKey === 'dimanche' ? 1.06 : n.personaKey === 'presse' ? 1.04 : .98);
      n.ced = { ref: P.ref, g: P.genre, type: n.moto ? 'vite' : u < a && !n.phone ? 'vite' : u < b || n.phone && P.genre === 'bleu' ? 'lent' : 'non', t: 0, colle: 0 };
      n.ced.delai = n.ced.type === 'vite' ? .3 + this.rand() * 1.3 : 3 + this.rand() * 5;
    }
    const c = n.ced, d = loopDelta(n.s, P.s, L); c.t += dt;
    if (d > 0 && d < 16 && Math.abs(P.lat - n.lat) < 2.4) c.colle += dt;   // deux-tons collé au pare-chocs : même les têtus finissent par bouger, sauf pour un gyrophare orange
    if (c.type === 'non' && P.genre !== 'orange' && c.colle > 1.2 + n.polite * 3) { c.type = 'lent'; c.delai = 0; }
    if (c.type === 'non' || c.t < c.delai && c.colle < 1.2) return 0;
    if (n.mode === 'interfile') {   // moto entre les files : elle file devant, et se glisse entre deux voitures dès qu'une place se présente
      if (d > 50 || d < -n.len - 3 || Math.abs(P.lat - n.lat) > 2.6) return 0;
      if (n.niche) { n.nicheT += dt; if (n.nicheT > 3 && Math.abs(P.lat - n.lat) < (P.wid + n.wid) / 2 + .12) { n.niche = 0; n.nicheCd = 4; } else { n.stopT = .2; return n.niche; } }   // mal rangé : il repart devant plutôt que de bloquer
      n.fuite = .2; if ((n.nicheCd = (n.nicheCd || 0) - dt) > 0) return 0; const c0 = n.lat;
      for (const sg of P.lat > c0 ? [-1, 1] : [1, -1]) { const y = sg * 1.75; let ok = true; for (const o of this.npcs) { if (o === n || o.mode === 'branche') continue; const ds = Math.abs(loopDelta(o.s, n.s + n.v * .5, L)); if (ds < (o.len + n.len) / 2 + .35 && Math.abs(o.lat - c0 - y) < (o.wid + n.wid) / 2 + .1) { ok = false; break; } } const ds = Math.abs(loopDelta(playerObs.s, n.s, L)); if (ds < (playerObs.len + n.len) / 2 + .4 && Math.abs(playerObs.lat - c0 - y) < 1.5) ok = false; if (ok && d < 30 && n.v < 6) { n.nicheT = 0; return n.niche = y; } }
      return 0;
    }
    const ecart = n.latT - n.yieldOff - P.lat, right = this.rightLane(n.s);
    // dans sa voie : il change de file si ça roule (à droite d'abord), sinon il se serre sur le bord le plus proche
    if (P.cor !== true && Math.abs(ecart) < 1.35) {
      if (n.laneT >= 1 && !n.gl && !n.exitPlan && d > 3 && n.v > 2.2 && (c.chT = (c.chT || 0) - dt) <= 0) {
        c.chT = .4; const o = [n.lane + 1, n.lane - 1].filter((k) => k >= 0 && k <= right && !(this.reserved && k === 0 && !n.eligible) && !this.laneClosedAt(n.s, k, 120));
        for (const k of o) if (this.gapOK(n, k, playerObs, .5)) { this.startLaneChange(n, k); n.signalT = .2; return 0; }
      }
      if (n.laneT < 1) return 0; const cote = n.lane === 0 ? -1 : n.lane === right ? 1 : Math.abs(ecart) > .25 ? Math.sign(ecart) : 1; if (d > 5 && d < 40 && n.v > MS(18)) n.courtesyT = Math.max(n.courtesyT || 0, .3);
      return cote * (n.lane === 0 ? .75 : .95);
    }
    if (Math.abs(ecart) < 2.9) return ecart < 0 ? -.75 : 1.0;
    return Math.abs(ecart) < 6 && (P.cor || n.v < MS(25)) ? Math.sign(ecart) * .45 : 0;
  }

  // v84 : conducteurs pressés — ils collent, font des appels de phares, klaxonnent parfois ; celui de devant se range, hésite ou s'en moque
  presser(n, leader, gap, playerObs, dt) {
    if (n.mode !== 'lane' || n.aggro < .72 || !leader || !leader.len || n.heavy || n.exitPlan || n.v < MS(24) || gap > 5 + n.v * .95 || n.v0 < leader.v + 2.2) { n.presT = Math.max(0, (n.presT || 0) - dt); return; }
    n.presT = (n.presT || 0) + dt; if (n.presT < 1.1 + (1 - n.aggro) * 4 || n.flashCd > 0) return;
    const moi = leader === playerObs; n.flashT = .85 + (this.rand() < .4 ? .6 : 0); n.flashCd = 3.5 + this.rand() * 5; n.presT = .4;
    if (moi) this.flashBehindPlayer = 1.5;
    if (Math.abs(loopDelta(n.s, playerObs.s, this.track.length)) < 120 && this.rand() < (n.fou || n.zz ? .4 : .18)) this.sfx.push({ type: n.moto ? 'mhorn' : 'horn', s: n.s, lat: n.lat, far: !moi });
    if (moi || leader.mode !== 'lane' || leader.laneT < 1 || leader.crsCol || leader.convoy2 || leader.exitPlan || leader.gl) return;
    const u = this.rand(), t = leader.lane + 1;
    if (u < .62 && t <= this.rightLane(leader.s) && !this.laneClosedAt(leader.s, t, 120) && this.gapOK(leader, t, playerObs, .7)) { this.startLaneChange(leader, t); leader.signalT = .35; }
    else if (u > .93 && !leader.heavy) leader.brakeFlash = .5;   // vexé : un petit coup de frein
  }

  // ---------- voie normale : changements, plan de sortie ------------------
  updateLaneMode(n, leader, gap, playerObs, dt) {
    const L = this.track.length;
    const right = this.rightLane(n.s);
    if (n.gl && n.laneT >= 1) return;   // bifurcation : on garde sa file
    if (this.track.glisses && !n.crsCol && this.sePlacer(n, playerObs, dt) && n.laneT >= 1) return;
    if (n.laneT < 1) {
      // un changement de voie ne progresse que si le véhicule avance (pas de glissade latérale à l'arrêt)
      n.signalT = (n.signalT || 0) - dt;
      // arrêté en plein déport : on termine au pas (ou on renonce en première moitié, cf. ci-dessous)
      n.stopMidT = n.v < 0.8 && n.signalT <= 0 ? (n.stopMidT || 0) + dt : 0;
      const moveF = n.signalT > 0 ? 0 : Math.max(clamp((n.v - 0.3) / 4.5, 0, 1), n.stopMidT > 1.5 ? 0.35 : 0);
      n.laneT = Math.min(1, n.laneT + (dt / n.laneDur) * moveF);
      // on s'engage franchement ou on renonce : en première moitié, si la place se referme, retour dans sa voie
      n.lcCheck = (n.lcCheck || 0) - dt;
      if (!n.forced && n.laneT < 0.5 && n.lcCheck <= 0) {
        n.lcCheck = 0.2;
        if (!this.gapOK(n, n.laneTo, playerObs, 0.42 * n.persona.accept)) this.abortLaneChange(n);
      }
      if (n.laneT >= 1) { n.lane = n.laneTo; n.laneFrom = n.laneTo; n.forced = false; if (!n.exitPlan) n.blinker = 0; n.laneDur = n.persona.dur; }
    } else {
      // voie réservée en heure de pointe : les non-autorisés la quittent
      if (this.reserved && n.lane === 0 && !n.eligible && this.laneCount(n.s) > 2 && this.rand() < dt * 0.8) {
        if (this.gapOK(n, 1, playerObs, 0.8)) this.startLaneChange(n, 1);
      } else if (this.track.lyon && n.lane >= this.track.lanesAt(n.s) && !n.exitPlan && !n.gl) {
        this.startLaneChange(n, this.track.lanesAt(n.s) - 1); n.signalT = 0; n.forced = true;   // la file n'existe plus : on se rabat tout de suite
      } else if (n.lane > right) {
        if (this.gapOK(n, n.lane - 1, playerObs, 0.6)) this.startLaneChange(n, n.lane - 1);
      } else if (!(n.blockT > 0) && n.v > 3 && this.rand() < dt * (0.1 + n.aggro * 0.26) * n.persona.lc * (this.busy && !n.zz ? 0.5 : 1)) {
        // changements de confort seulement en roulant (jamais dans une file arrêtée)
        this.considerLaneChange(n, leader, gap, playerObs);
      }
    }
    // approche du péage : chacun vise un couloir, les quatre se remplissent
    if (this.peage && n.s > 23876 && n.s < 23940 && n.laneT >= 1) {
      if (n.pgL == null) { n.pgL = n.lane === 0 ? (this.rand() < .5 ? 0 : 1) : n.lane === 1 ? (this.rand() < .15 ? 1 : this.rand() < .5 ? 2 : 3) : n.lane; }
      if (n.lane !== n.pgL) { const t = n.lane + Math.sign(n.pgL - n.lane); if (t < this.track.lanesAt(n.s + 6) && this.gapOK(n, t, playerObs, .45)) { this.startLaneChange(n, t); n.laneDur = Math.min(n.laneDur, 1.9); } }
      n.mergeReq = null; return;
    }
    if (n.pgL != null && n.s > 24010) n.pgL = null;
    // fermeture de voie devant → rabattement obligatoire, en fermeture éclair si ça bouchonne
    n.mergeReq = null;
    // file affectée à une sortie : ceux qui sortent y restent
    const aff = this.track.affectee?.(n.s), fs = aff?.file ?? 3, sort = aff && n.lane >= fs && n.exitPlan?.j === aff;
    if (!sort && this.laneClosedAt(n.s, n.laneTo, 170) && n.laneT >= 1) {
      const dir = n.laneTo >= 3 ? -1 : (n.laneTo <= 0 ? 1 : (this.laneClosedAt(n.s, n.laneTo - 1, 170) ? 1 : -1));
      const target = clamp(n.laneTo + dir, 0, CFG.LANES - 1);
      const close = n.v < 3;
      n.mergeWait = close ? (n.mergeWait || 0) + dt : Math.max(0, (n.mergeWait || 0) - dt);
      if (close) n.mergeReq = target;
      n.blinker = dir;
      const accept = Math.max(0.22, 0.55 - (n.mergeWait || 0) * 0.06);
      if (this.gapOK(n, target, playerObs, accept, close)) { this.startLaneChange(n, target); n.forced = true; n.laneDur = Math.min(n.laneDur, 2.2); }
    } else n.mergeWait = 0;
    // — sorties —
    if (!this.ramps || n.crsCol || CATALOG[n.id].kind === 'moto' && n.mode !== 'lane') return;
    const nx = this.track.nextExit(n.s);
    if (nx.exit && nx.exit !== n.decided && nx.dist < 480 && nx.dist > 200) {
      n.decided = nx.exit;
      const r = this.rampOf(nx.exit, 'X');
      const pE = aff === nx.exit && aff && n.lane >= fs ? 0.72 : (aff === nx.exit && aff ? 0.1 : 0) + this.LV.pExit + (n.lane >= right - 1 ? 0.12 : 0) + (n.heavy ? 0.05 : 0);
      if (r && this.rand() < pE) n.exitPlan = { j: nx.exit, r, busy: this.isBusyExit(nx.exit) };
    }
    if (n.exitPlan) {
      const dj = loopDelta(n.exitPlan.r.n, n.s, L); // >0 : sortie devant
      if (dj < -40) { n.exitPlan = null; n.blinker = 0; return; }
      if (dj < 320) n.blinker = 1;
      if (this.track.lyon && dj < 75 && n.lane < right && n.laneT >= 1 && !(n.tardX ??= this.rand() < 0.12)) { n.exitPlan = null; n.blinker = 0; return; }   // trop tard : il continue tout droit
      if (n.laneT >= 1 && n.lane < right) {
        // se rabattre à droite, de plus en plus pressé
        const urg = clamp(1 - dj / 300, 0, 1);
        const accept = lerp(1, 0.45, urg) * n.persona.accept;
        if (this.rand() < dt * (1.2 + urg * 4) && this.gapOK(n, n.lane + 1, playerObs, accept)) {
          if (dj < 70) n.laneDur = 1.6; // changement de voie de dernière seconde
          this.startLaneChange(n, n.lane + 1);
          n.forced = dj < 120;
        } else if (dj < 25 && n.lane < right - 1) { n.exitPlan = null; n.blinker = 0; } // sortie ratée
      } else if (n.laneT >= 1 && (n.lane === right || sort)) {
        // v84, Lyon : on se déporte avant le nez du muret, sur la longueur réellement disponible ; trop tard, on continue tout droit
        const reste = this.track.lyon ? n.exitPlan.r.b - n.s : 99; if (!sort && (reste < 17 || reste < n.v * 2.3)) { n.exitPlan = null; n.blinker = 0; return; }
        const o = this.ramps.one(n.exitPlan.r, n.s, 0);
        if (o && o.w > (this.track.lyon ? .25 : n.wid + 0.4) && o.g < 1.2 && (sort && reste < 45 || this.rampFree(n, n.exitPlan.r))) {
          n.mode = 'exit'; n.ramp = n.exitPlan.r; n.rampBlend = 0; n.blinker = 1; n.rampL = clamp(reste - 12, 7, 45);
        }
      }
    }
  }

  isBusyExit(j) {
    if (this.level === 0) return false;
    const h = Math.abs(Math.sin(j.s * 12.9898) * 43758.5453) % 1;
    return h < (this.level === 2 ? 0.55 : this.level === 3 ? 0.4 : 0.3);
  }
  // voie de décélération / bretelle libre devant le véhicule ?
  rampFree(n, r) {
    for (const o of this.npcs) {
      if (o === n || o.ramp !== r) continue;
      const d = loopDelta(o.s, n.s, this.track.length);
      if (d > -(o.len + n.len) / 2 - 3 && d < (o.len + n.len) / 2 + 4 + n.v * 0.6) return false;
    }
    return true;
  }
  exitApproachSpeed(n) {
    // attente en voie de droite si la bretelle est saturée
    const L = this.track.length, dj = loopDelta(n.exitPlan.r.n, n.s, L);
    if (this.track.lyon && n.lane >= this.rightLane(n.s) - (this.track.affectee?.(n.s) ? 1 : 0)) { const r = n.exitPlan.r, ve = this.vSortie(r), d = r.s0 - n.s; if (d < 170 && !(dj < 90 && !this.rampFree(n, r))) return Math.sqrt(ve * ve + 3 * Math.max(0, d)); }
    if (n.lane !== this.rightLane(n.s) || dj > 160) return Infinity;
    return this.rampFree(n, n.exitPlan.r) || dj > 90 ? Infinity : MS(6);
  }
  // allure qui laisse le temps de se déporter : les sorties très courtes se prennent doucement
  vSortie(r) { return clamp((r.b - r.s0 - 9) / 1.9, 6.5, 18); }
  rampSpeed(n) {
    const o = this.rampGeom(n);
    if (o && n.mode === 'exit' && this.track.lyon && n.rampBlend < 1 && !(n.exitPlan?.busy && o.t > .25)) return this.vSortie(n.ramp);
    if (!o) return n.mode === 'exit' && this.track.lyon ? this.vSortie(n.ramp) : MS(40);
    if (n.mode === 'exit') {
      if (n.exitPlan?.busy && o.t > 0.25) return this.level === 2 ? MS(5 + 10 * (0.5 + 0.5 * Math.sin(this.time * 0.35 + n.s * 0.01))) : MS(16);
      return this.track.lyon ? (o.vv > 0 ? MS(48) : MS(58)) : o.vv > 0 ? MS(38) : MS(46);
    }
    // entrée : on attend en bout de voie d'accélération si personne ne laisse passer
    if (o.vv < 0) {
      const remain = n.ramp.par + n.ramp.taper * 0.6 + o.vv;
      if (remain < 14) return MS(Math.max(0, remain - 4));
    }
    return MS(48);
  }

  updateExit(n, dt) {
    if (n.rampBlend < 1) n.rampBlend = Math.min(1, n.rampBlend + (this.track.lyon ? n.v * dt / (n.rampL || 40) : dt / 3.0));
    else n.blinker = 0;
    const o = this.rampGeom(n);
    if (this.track.lyon && n.ramp && loopDelta(n.s, n.ramp.b, this.track.length) < 6) return;   // v91 : avant le nez, la chaussée peut se confondre un moment avec les voies : on continue
    if (!o || o.t > 0.9) n.gone = true; // a quitté le périphérique
  }

  updateEnter(n, playerObs, dt) {
    const o = this.rampGeom(n);
    if (!o) { n.mode = 'lane'; n.ramp = null; n.rampBlend = 0; return; }
    if (n.rampBlend < 1 && n.merging) {
      n.rampBlend = Math.max(0, n.rampBlend - dt / n.laneDur);
      if (n.rampBlend <= 0) { n.mode = 'lane'; n.ramp = null; n.merging = false; n.blinker = 0; }
      return;
    }
    if (o.parallel && o.vv < 0) {
      n.blinker = -1;
      const remain = n.ramp.par + n.ramp.taper * 0.6 + o.vv;
      // priorité aux véhicules qui entrent : on force le passage, de plus en plus au bout de la voie
      // v27 : priorité à droite (comme sur le vrai périph) — l'entrant s'insère franchement
      n.enterW = n.v < 1.2 ? (n.enterW || 0) + dt : Math.max(0, (n.enterW || 0) - dt * 0.5);   // v53 : voie d'insertion réelle (courte) — il force après deux secondes d'arrêt
      const accept = (n.enterW > 2 ? 0.04 : remain < 40 ? 0.12 : remain < 80 ? 0.24 : 0.4) * n.persona.accept;
      n.mergeReq = this.rightLane(n.s);
      const right = this.rightLane(n.s);
      // v24 : en bout de voie d'accélération, ça force — klaxon si le joueur ne laisse pas la place
      if (remain < 50 && !n._mergeHorn) {
        const dp = loopDelta(playerObs.s, n.s, this.track.length);
        if (Math.abs(dp) < 18 && Math.abs(playerObs.lat - this.lc(right, n.s)) < 2) { n._mergeHorn = true; this.sfx.push({ type: 'horn', s: n.s, lat: n.lat }); }
      }
      if (this.gapOK(n, right, playerObs, accept * (remain < 30 ? 0.6 : 1), true)) {
        n.lane = n.laneFrom = n.laneTo = right; n.laneT = 1;
        n.merging = true; n.rampBlend = 0.999;
        n.laneDur = 1.4 + this.rand() * 0.9; // insertion franche
      }
    }
  }

  updateInterfile(n, dt) {
    const gmax = n.rgt && this.laneCount(n.s) >= 4 ? 2 : this.gapMaxAt(n.s);
    if (n.gapT < 1) {
      n.gapT = Math.min(1, n.gapT + dt / 2.2);
      if (n.gapT >= 1) { n.gapFrom = n.gapTo; n.gap = n.gapTo; }
    } else if (n.gapTo > gmax) {
      n.gapFrom = n.gapTo; n.gapTo = 0; n.gapT = 0;
    } else if (gmax >= 1 && this.rand() < dt * 0.025) {
      const want = n.rgt ? 2 : this.rand() < this.LV.gap0 ? 0 : 1;
      if (want !== n.gapTo && this.gapFree(n, want)) { n.gapFrom = n.gapTo; n.gapTo = want; n.gapT = 0; }
    }
  }

  considerLaneChange(n, leader, gap, playerObs) {
    if (n.convoy2 || n.cleaner || n.crsCol) return;
    const right = this.rightLane(n.s);
    if (n.zz) { this.zigzag(n, leader, gap, playerObs, right); return; }
    if (n.phone) return;   // au téléphone : il ne pense pas à changer de voie
    // v23 : poids lourd qui en double un autre à 2-3 km/h d'écart (et bouche deux voies)
    const truckPass = n.heavy && leader && leader.heavy && gap < 40 && leader.v < n.v0 - 0.4 && n.lane > Math.max(1, right - 2);
    const wantFaster = truckPass || (leader && gap < 45 && leader.v < n.v0 * 0.82);
    const wantLeft = n.aggro > 0.7 && n.lane > 0;
    // v57 : on se rabat à droite une fois le dépassement fini, si la voie est vraiment libre
    const wantRight = n.lane < right && n.personaKey !== 'presse' && !(leader && gap < 25 && leader.v < n.v - 0.5) && this.rand() < (n.aggro < 0.3 ? 0.35 : 0.16);
    // courtoisie : laisser s'insérer une voiture en bout de voie d'accélération
    let courtesy = false;
    if (n.lane === right && n.lane > 0) {
      for (const o of this.npcs) {
        if (o.mode !== 'enter') continue;
        const d = loopDelta(o.s, n.s, this.track.length);
        if (d > -5 && d < 60) {
          courtesy = this.rand() < (n.personaKey === 'dimanche' ? 0.8 : n.personaKey === 'presse' ? 0.15 : 0.5);
          // v27 : priorité à droite — si on ne peut pas se décaler, on lève le pied pour laisser entrer
          if (!courtesy && n.personaKey !== 'presse' && d > 6 && d < 35) n.courtesyT = Math.max(n.courtesyT || 0, 2.5);
          break;
        }
      }
    }
    if (!wantFaster && !wantLeft && !wantRight && !courtesy) return;
    const options = [];
    if (n.lane > 0 && !(this.reserved && n.lane - 1 === 0 && !n.eligible)) options.push(n.lane - 1);
    if (n.lane < right && !courtesy && !n.exitPlan) options.push(n.lane + 1);
    if (n.exitPlan) return;
    // intérêt réel du changement (MOBIL simplifié) : la voie visée doit avancer mieux
    // v93 : on juge une file sur ses quatre prochaines voitures, pas sur la seule qui nous précède ; et on ne revient pas aussitôt sur son choix
    const calme = this.time - (n.lcAt ?? -99); if (!courtesy && calme < (n.personaKey === 'presse' ? 5 : 9) + (this.busy ? 5 : 0)) return;
    const jugeF = (k, l, g0) => { const f = this.flux(n.s, 85, this.lc(k, n.s), n), p = l && g0 < 60 ? Math.min(l.v, n.v0) : n.v0; return f && f.n > 1 ? Math.min(n.v0, .4 * p + .6 * f.v) : p; };
    const here = jugeF(n.lane, leader, gap);
    for (const target of options) {
      if (this.laneClosedAt(n.s, target, 120)) continue;
      const tl = this.laneLeader(n, target, playerObs);
      const there = jugeF(target, tl?.o, tl ? tl.gap : 1e9);
      if (!courtesy && this.busy && this.phaseOnde(n.s + 25, target) < .1) continue;   // v93 : on ne déboîte pas juste avant l'arrêt
      const keepRight = target > n.lane && (wantRight || courtesy);
      if (n.heavy && target < Math.max(1, right - 2)) continue;   // les camions restent sur les voies de droite
      const need = keepRight ? (courtesy ? -1.2 : -0.4) : truckPass && target < n.lane ? 0.2 : (n.personaKey === 'presse' ? 1.0 : 2.2) + (this.busy ? 1.2 : 0);
      if (there - here < need) continue;
      if (tl && tl.gap < Math.max(8, n.v * (keepRight && !courtesy ? 2.6 : 1.2))) continue; // pas de place pour s'y installer
      if (this.gapOK(n, target, playerObs, n.persona.accept)) {
        // « queue de poisson » des pressés : changement court
        n.laneDur = n.personaKey === 'presse' && this.rand() < 0.4 ? 1.5 : n.persona.dur;
        this.startLaneChange(n, target);
        return;
      }
    }
  }

  // v22 : zigzagueur — dès qu'il est gêné, il déboîte du côté qui avance le mieux (à droite aussi),
  // accepte des créneaux courts et se rabattra sec devant celui qu'il vient de dépasser
  zigzag(n, leader, gap, playerObs, right) {
    if (n.exitPlan || !n.fusee && this.time - (n.lcAt ?? -99) < (this.busy ? 5 : 2.2)) return;
    const here = leader && gap < 80 ? Math.min(leader.v, n.v0) : n.v0;
    if (!(leader && gap < 70 && leader.v < n.v0 * 0.95)) return;
    let best = null;
    for (const target of [n.lane - 1, n.lane + 1]) {
      if (target < 0 || target > right) continue;
      if (this.reserved && target === 0 && !n.eligible) continue;
      if (this.laneClosedAt(n.s, target, 120)) continue;
      const tl = this.laneLeader(n, target, playerObs);
      const there = tl && tl.gap < 70 ? Math.min(tl.o.v, n.v0) : n.v0;
      if (there - here < 0.3 && !(tl && tl.gap > gap + 12)) continue;
      if (tl && tl.gap < Math.max(6, n.v * 0.7)) continue;
      const score = there + (target < n.lane ? 0.4 : 0) + this.rand() * 0.8;
      if (!best || score > best.score) best = { target, score };
    }
    if (best && this.gapOK(n, best.target, playerObs, n.persona.accept)) {
      n.laneDur = n.persona.dur * (0.85 + this.rand() * 0.3);
      this.startLaneChange(n, best.target);
      n.signalT = this.rand() < 0.5 ? 0.05 : 0.25;   // clignotant au dernier moment… ou pas du tout
      if (this.rand() < 0.35) n.blinker = 0;
    }
  }

  // ---------- klaxon / appel de phares du joueur ---------------------------
  // Le conducteur devant réagit selon son tempérament : il s'écarte, s'en
  // moque, pile d'un coup (« coup de frein ») ou devient agressif (bouche le
  // passage, klaxonne en retour). Jamais systématique : sinon trop facile.
  playerSignal(kind, player) {
    const L = this.track.length;
    let target = null, best = 1e9;
    const range = kind === 'flash' ? 55 : 35;
    for (const n of this.npcs) {
      if (n.mode !== 'lane' && n.mode !== 'interfile') continue;
      const d = loopDelta(n.s, player.s, L);
      if (d <= 0 || d > range || Math.abs(n.lat - player.lat) > 1.7) continue;
      if (d < best) { best = d; target = n; }
    }
    if (!target) return null;
    const n = target;
    if (n.reactCd > 0) return null;          // déjà sollicité il y a peu : il ne change pas d'avis
    n.reactCd = 5 + this.rand() * 4;
    const r = this.rand();
    const P = n.personaKey === 'dimanche' ? [0.42, 0.75, 0.97] : n.personaKey === 'presse' ? [0.1, 0.38, 0.7] : [0.28, 0.72, 0.88];
    let type = r < P[0] ? 'move' : r < P[1] ? 'ignore' : r < P[2] ? 'brake' : 'block';
    if (n.mode === 'interfile') type = r < 0.4 ? 'ignore' : 'move';
    if (type === 'move') {
      if (n.mode === 'interfile') { n.yieldOff = (n.yieldOff || 0) + 0.6; type = 'ignore'; }
      else {
        const right = this.rightLane(n.s);
        const playerObs = { s: player.s, lat: player.lat, v: player.v, len: player.len, wid: player.wid, isPlayer: true };
        const opts = n.laneTo < right ? [n.laneTo + 1, n.laneTo - 1] : [n.laneTo - 1];
        const ok = opts.find((t) => t >= 0 && t <= right && n.laneT >= 1 && !this.laneClosedAt(n.s, t, 80) && this.gapOK(n, t, playerObs, 0.7));
        if (ok != null) { this.startLaneChange(n, ok); n.signalT = 0.3; }
        else type = 'ignore';
      }
    }
    if (type === 'brake') { n.brakeFlash = 0.6 + this.rand() * 0.6; n.hazardT = 0; }
    if (type === 'block') {
      n.blockT = 5 + this.rand() * 5;      // reste devant, ralentit pour vous embêter
      this.sfx.push({ type: n.moto ? 'mhorn' : 'horn', s: n.s, lat: n.lat });
    } else if (type === 'ignore' && this.rand() < 0.25) this.sfx.push({ type: n.moto ? 'mhorn' : 'horn', s: n.s, lat: n.lat });
    return type;
  }

  // v27 : véhicule qui entre (prioritaire) à hauteur du joueur, sur la voie d'insertion
  entrantNear(player) {
    const L = this.track.length;
    for (const n of this.npcs) {
      if (n.mode !== 'enter' || n.merging) continue;
      const d = loopDelta(n.s, player.s, L);
      if (d > -12 && d < 30) return n;
    }
    return null;
  }

  // v26 : véhicule dans l'angle mort (voie adjacente, de l'arrière de la caisse à ~12 m derrière)
  blindSpot(player) {
    const L = this.track.length;
    let l = false, r = false;
    for (const n of this.npcs) {
      const d = loopDelta(n.s, player.s, L);
      if (d < -13 || d > 1.2) continue;
      const dl = n.lat - player.lat;
      if (dl < -1.7 && dl > -5.4) l = true;
      else if (dl > 1.7 && dl < 5.4) r = true;
    }
    return { l, r };
  }
  // v26 : le joueur met son clignotant — le conducteur qui arrive dans la voie visée le laisse passer… ou pas
  playerBlinker(player, dir) {
    const L = this.track.length, tl = player.lat + dir * CFG.LANE_WIDTH;
    let best = null, bd = 1e9;
    for (const n of this.npcs) {
      if (n.mode !== 'lane') continue;
      const d = loopDelta(player.s, n.s, L);           // > 0 : derrière le joueur
      if (d < 2 || d > 38 || Math.abs(n.lat - tl) > 1.5) continue;
      if (d < bd) { bd = d; best = n; }
    }
    if (!best) return null;
    if (best.personaKey === 'presse' || this.rand() < 0.22) {
      if (this.rand() < 0.5) { best.flashT = 0.6; this.sfx.push({ type: best.moto ? 'mhorn' : 'horn', s: best.s, lat: best.lat }); }
      return 'refuse';
    }
    best.courtesyT = 3.5;
    if (this.rand() < 0.3) best.flashT = 0.35;          // petit appel de phares : « passe »
    return 'yield';
  }
  // v26 : le joueur se rabat sans clignotant juste devant quelqu'un : klaxon, appel de phares, coup de frein
  playerCutIn(player, lane) {
    const L = this.track.length, c = this.lc(lane, player.s);
    for (const n of this.npcs) {
      if (n.mode !== 'lane' || Math.abs(n.lat - c) > 1.5) continue;
      const d = loopDelta(player.s, n.s, L);
      if (d < 2 || d > 16) continue;
      n.flashT = 0.8; n.brakeFlash = 0.5;
      this.sfx.push({ type: n.moto ? 'mhorn' : 'horn', s: n.s, lat: n.lat });
      return true;
    }
    return false;
  }

  // meneur dans une voie donnée (devant n)
  laneLeader(n, lane, playerObs) {
    const L = this.track.length, c = this.lc(lane, n.s);
    let best = null;
    const test = (o) => {
      if (o === n) return;
      const d = loopDelta(o.s, n.s, L);
      if (d <= 0 || d > 90) return;
      const xw = Math.max(0, ((o.wid || 1.8) - 1.8) / 2);   // v27 : convoi hors gabarit à cheval sur deux voies
      if (Math.abs(o.lat - c) > 1.6 + xw && Math.abs((o.latT ?? o.lat) - c) > 1.0 + xw) return;
      const g = d - (o.len + n.len) / 2;
      if (!best || g < best.gap) best = { o, gap: g };
    };
    for (const o of this.npcs) if (o.mode !== 'exit') test(o);
    if (playerObs) test(playerObs);
    return best;
  }

  abortLaneChange(n) {
    const f = n.laneFrom;
    n.laneFrom = n.laneTo;
    n.laneTo = f;
    n.lane = f;
    n.laneT = 1 - n.laneT;
    n.laneDur = Math.min(n.laneDur, 2.0);
    n.blinker = 0;
    n.forced = true; // on ne renonce qu'une fois : retour franc dans sa voie
  }

  gapOK(n, lane, playerObs, accept = 1, fromRamp = false) {
    if (this.track.couloir?.(n.s)) return false;
    const lat = this.lc(lane, n.s);
    const check = (o, oLat) => {
      const d = loopDelta(o.s, n.s, this.track.length);
      if (Math.abs(oLat - lat) > (o.wid + n.wid) / 2 + 0.5) return true;
      if (d > 0) return d - (o.len + n.len) / 2 > (n.v * 0.9 + 4) * accept;
      return -d - (o.len + n.len) / 2 > Math.max(fromRamp ? (n.enterW > 2 ? 0.7 : 3) : 6, ((o.v - n.v) * 2.2 + 5) * accept);
    };
    for (const o of this.npcs) {
      if (o === n || o.mode === 'exit' || o.mode === 'enter' && !o.merging) continue;
      if (fromRamp && o.mode === 'interfile' && Math.abs(o.lat - lat) > 1.2) continue;   // v53 : les deux-roues qui remontent entre les files n'empêchent pas de s'insérer
      if (Math.abs(loopDelta(o.s, n.s, this.track.length)) < 80 && (!check(o, o.lat) || (Math.abs(o.latT - o.lat) > 0.4 && !check(o, o.latT)))) return false;
    }
    if (!check(playerObs, playerObs.lat)) return false;
    return true;
  }

  startLaneChange(n, target) {
    if (target === n.laneTo) return;
    // v88 : jamais vers une voie neutralisée, même pour suivre son itinéraire ou viser sa sortie
    if (this.track.lyon && this.evL?.length && this.laneClosedAt(n.s, target, 90) && !this.laneClosedAt(n.s, n.lane, 90)) return;
    n.lcAt = this.time; n.laneFrom = n.lane;
    n.laneTo = target;
    n.laneT = 0;
    n.forced = false;
    n.lcCheck = 0.35;
    // clignotant AVANT de se déporter (les pressés le mettent au dernier moment)
    n.signalT = n.personaKey === 'presse' ? 0.3 + this.rand() * 0.4 : 0.7 + this.rand() * 0.7;
    n.blinker = target > n.lane ? 1 : -1;
  }

  // ---------- dynamique du véhicule ----------------------------------------
  // Modèle « bicyclette » : le conducteur vise la trajectoire (latT) par
  // poursuite pure ; braquage borné par l'accélération latérale admise et
  // par la vitesse de rotation du volant ; le cap fait avancer le véhicule
  // de côté (pas de translation latérale « magique »). Roulis et tangage
  // passent par une suspension amortie ; la moto s'incline dans le virage.
  dynamics(n, dt) {
    const v = Math.max(n.v, 0.9);
    const err = n.latT - n.lat;
    const sortL = n.mode === 'exit' && this.track.lyon, look = sortL ? Math.max(4.5, v * .95) : Math.max(6, v * 1.6);
    const hd = Math.atan2(err * 1.15, look);
    const wb = n.wb;
    let dDes = Math.atan((2 * wb * Math.sin(hd - n.h)) / look);
    const aMax = n.mode === 'emerg' ? 4 : n.mode === 'chase' ? 6.5 : (sortL ? Math.max(n.aLat, 3.6) : n.aLat) * (1 - 0.3 * this.wet);
    const dMax = Math.min(0.5, Math.atan((aMax * wb) / (v * v)));
    dDes = clamp(dDes, -dMax, dMax);
    const rate = n.moto ? 1.5 : n.heavy ? 0.6 : 0.85;   // vitesse de braquage (rad/s aux roues)
    n.steer += clamp(dDes - n.steer, -rate * dt, rate * dt);
    // cinématique avec la VRAIE vitesse : à l'arrêt, ni lacet ni déplacement latéral
    const vr = Math.max(n.v, 0);
    const hDot = (vr / wb) * Math.tan(n.steer);
    n.h = clamp(n.h + hDot * dt, -0.32, 0.32);
    n.lat += vr * Math.sin(n.h) * dt;
    // quasi à l'arrêt mais à cheval (corridor des secours, fin de déport) : on se recale
    // en avançant au pas, volant braqué — jamais plus de quelques secondes entre deux voies
    if (n.v < 0.8 && Math.abs(err) > 0.25 && n.mode !== 'exit' && n.mode !== 'enter') {
      n.creepT = (n.creepT || 0) + dt;
      if (n.creepT > (Math.abs(n.yieldOff) > 0.2 ? 0.3 : 1.2)) {
        const st = Math.sign(err) * Math.min(Math.abs(err), 0.45 * dt);
        n.lat += st;
        n.h += (clamp(err * 0.12, -0.12, 0.12) - n.h) * Math.min(1, dt * 3);
        n.steer += (clamp(err * 0.3, -0.45, 0.45) - n.steer) * Math.min(1, dt * 3);
      }
    } else n.creepT = 0;
    if (Math.abs(err) < 0.02 && Math.abs(n.h) < 0.002) { n.h *= 0.9; n.steer *= 0.9; }
    const latAcc = vr * hDot;
    n.latAcc = lerp(n.latAcc, latAcc, Math.min(1, dt * 8));
    if (n.moto) {
      // contre-braquage / inclinaison d'équilibre + léger louvoiement à basse vitesse
      const weave = n.v < 4 ? Math.sin(this.time * 3 + n.s) * 0.05 * (1 - n.v / 4) : 0;
      const leanT = Math.atan(n.latAcc / 9.81) + weave;
      n.lean += (leanT - n.lean) * Math.min(1, dt * 7);
      n.pitch += (-n.acc * 0.006 - n.pitch) * Math.min(1, dt * 6);
      return;
    }
    // suspension : ressort-amortisseur sur le roulis et le tangage
    const kR = n.heavy ? 0.024 : 0.015, kP = n.heavy ? 0.009 : 0.011;
    const rT = clamp(-n.latAcc * kR, -0.08, 0.08), pT = clamp(-n.acc * kP, -0.04, 0.07);
    const w = 9, z = 0.55;
    n.rollV += ((rT - n.roll) * w * w - 2 * z * w * n.rollV) * dt;
    n.roll += n.rollV * dt;
    n.pitchV += ((pT - n.pitch) * w * w - 2 * z * w * n.pitchV) * dt;
    n.pitch += n.pitchV * dt;
  }

  // ---------- garde-fou : aucun véhicule ne doit en traverser un autre -------
  resolveOverlaps(playerObs) {
    const L = this.track.length;
    const list = this.npcs;
    for (let i = 0; i < list.length; i++) {
      const a = list[i];
      for (let j = i + 1; j < list.length; j++) {
        const b = list[j];
        const ds = loopDelta(b.s, a.s, L); // > 0 : b devant a
        const lon = (a.len + b.len) / 2 + 0.35 - Math.abs(ds);
        if (lon <= 0) { if (ds > 0) break; else continue; }
        if (a.mode === 'branche' || b.mode === 'branche') continue;
        const ia = a.mode === 'interfile', ib = b.mode === 'interfile';
        const latOv = (a.wid + b.wid) / 2 + (ia !== ib ? 0 : 0.1) - Math.abs(b.lat - a.lat);
        if (latOv <= 0) continue;
        if (a.v < 0.3 && b.v < 0.3 && latOv < 0.75) {   // v57 : à l'arrêt, personne ne tremble ; v93 : deux véhicules trop serrés s'écartent d'un souffle, puis ne bougent plus
          if (latOv > 0.14) { const sg = Math.sign(b.lat - a.lat) || 1, ea = Math.abs(a.latT - a.lat), eb = Math.abs(b.latT - b.lat), k = a.moto !== b.moto ? (a.moto ? 1 : 0) : ea > eb + .05 ? .85 : eb > ea + .05 ? .15 : .5; a.lat -= sg * .008 * k; b.lat += sg * .008 * (1 - k); a.creepT = b.creepT = -1.5; }
          continue;
        }
        if (ia !== ib && latOv < 0.5) { const m = ia ? a : b, o = ia ? b : a; m.lat += (Math.sign(m.lat - o.lat) || 1) * Math.min(latOv, 0.03); continue; }
        // celui qui se déporte renonce et se remet dans son couloir ;
        // sinon le suiveur recule et cale sa vitesse sur celle du meneur
        const aMoving = Math.abs(a.latT - a.lat) > 0.25, bMoving = Math.abs(b.latT - b.lat) > 0.25;
        const mover = aMoving && !bMoving ? a : bMoving && !aMoving ? b : null;
        if (mover && latOv < 0.9) {
          const other = mover === a ? b : a;
          const sgn = Math.sign(mover.lat - other.lat) || 1;
          mover.lat += sgn * Math.min(latOv, 0.035);   // v57 : écart progressif, jamais de saut de côté
          mover.h *= 0.3; mover.steer = 0;
          if (mover.mode === 'lane' && mover.laneT < 1 && !mover.forced) this.abortLaneChange(mover);
          continue;
        }
        const lead = ds > 0 ? b : a, foll = ds > 0 ? a : b;
        foll.s = wrap(lead.s - Math.sign(ds || 1) * 0 - ((a.len + b.len) / 2 + 0.36), L);
        foll.v = Math.min(foll.v, lead.v);
      }
    }
  }

  // ---------- placement (poignées instanciées) ----------------------------
  place() {
    const track = this.track;
    const p = this._p;
    for (const n of this.npcs) {
      track.pointAt(n.s, p);
      const lat = n.lat;
      const h = n.bundle;
      const g = h.group;
      g.position.set(p.x + p.rx * lat, (n.y ?? p.y) + (n.dYa ? (n.dYa *= 0.985) : 0) + (n.moto ? 0 : -Math.abs(n.roll) * 0.15), p.z + p.rz * lat);
      g.rotation.order = 'YXZ';
      // cap : + à gauche dans le repère du véhicule ; roulis de caisse / inclinaison de la moto
      g.rotation.set(n.pitch - (n.wheelie || 0), Math.atan2(p.tx, p.tz) - n.h - (n.hx || 0) - (n.hy || 0), n.moto ? n.lean : n.roll);
      if (n.wheelie > 0) g.position.y += Math.sin(n.wheelie) * (n.wb || 1.5) * 0.5;
      if (n.X) { g.position.set(n.X.x, n.X.y, n.X.z); g.rotation.set(n.X.p, n.X.a - (n.hB || 0), 0); }
      h.steer = -n.steer;
      h.flash = track.lyon ? (n.flashT > 0 && n.flashT % .3 > .13 ? 2 : 0) : n.flashT > 0;   // Lyon : éclats répétés
      h.speed = n.v;
      // v57 : la pédale ne clignote pas — un appui dure au moins une demi-seconde
      if (n.acc < -0.95 || n.brakeFlash > 0 || (n.v < 0.4 && n.polite < 0.85)) { n.brk = true; n.brkT = this.time; }
      else if (n.brk && (n.acc > 0.25 || n.acc > -0.45 && this.time - n.brkT > 0.5)) n.brk = false;
      h.brake.visible = !!n.brk;
      h.blink = n.hazardT > 0 ? 2 : n.blinker;
    }
    for (const o of this.oncoming) {
      track.pointAt(o.s, p);
      let lat = -laneCenter(o.lane);
      if (track.oncoming) { const q = track.oncoming(o.s, o.lane); o.bundle.group.visible = !!q; if (!q) continue; lat = q.lat; p.y = q.y; }   // Lyon : chaussées séparées
      const g = o.bundle.group;
      g.position.set(p.x + p.rx * lat, p.y, p.z + p.rz * lat);
      g.rotation.set(0, Math.atan2(p.tx, p.tz) + Math.PI, 0);
      o.bundle.speed = o.v;
      o.bundle.steer = 0;
      o.bundle.brake.visible = o.v < MS(10);
    }
  }

  setNightGlows(on) { this.fleet.night = on; }

  jamAhead(playerS) {
    for (const j of this.jams) {
      const d = wrap(j.s - playerS, this.track.length);
      if (d < 1500 && j.age < j.life * 0.7) return { dist: d, jam: j };
    }
    return null;
  }

  reset(playerS) {
    for (const n of this.npcs) this.release(n.bundle);
    for (const o of this.oncoming) this.release(o.bundle);
    this.npcs = [];
    this.oncoming = [];
    this.jams = [];
    this.lap = 0;
    this.time = 0;
    this.entryT = 2;
    this.emergT = undefined;
    this.nextJamAt = lerp(this.LV.jamEvery[0], this.LV.jamEvery[1], this.rand()) * 0.6;
    const n0 = Math.round(this.params().count * (this.busy ? 0.9 : 0.6));
    for (let i = 0; i < n0 * 3 && this.npcs.length < n0; i++) this.spawnNPC(playerS, this.rand() < 0.78, true);
  }
}

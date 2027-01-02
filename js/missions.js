// ============================================================
// Périph' Rush — v94 : mode Missions et gyrophares du joueur
//  • livraison, SAMU / SMUR, ambulance privée, CRS autoroutière, Police nationale, CRS,
//    patrouilleur, fourgon rouge de secours ;
//  • les hôpitaux sont les vrais, à la sortie qui les dessert ;
//  • gyrophares au bouton : bleus avec deux-tons, bleus sans son (ambulance privée), orange (patrouilleur).
// ============================================================
import { MS } from './config.js';
import { CATALOG } from './vehicles.js';
import { CATALOGUE86, periphNord } from './lyon-secours.js';
import { clamp, wrap, loopDelta } from './utils.js';

// sortie (reconnue à son nom) → hôpital desservi
const HOPITAUX = {
  paris: [[/Porte d'Italie/, 'Hôpital Bicêtre'], [/Porte d'Orléans/, 'Institut Montsouris'], [/Porte Brancion/, 'Hôpital Saint-Joseph'], [/Quai d'Issy/, 'Hôpital Georges-Pompidou'], [/^Boulogne$/, 'Hôpital Ambroise-Paré'],
    [/Porte de Clichy/, 'Hôpital Beaujon'], [/Porte de Saint-Ouen/, 'Hôpital Bichat'], [/Porte des Lilas/, 'Hôpital Robert-Debré'], [/Porte de Bagnolet/, 'Hôpital Tenon'], [/Porte de Vincennes/, 'Hôpital Bégin']],
  lyon: [[/Pierre-Bénite, Les Lônes/, 'Hôpital Lyon Sud'], [/porte de Montchat/, 'Hôpitaux Est (Pradel, Mère-Enfant)'], [/porte de la Soie/, 'Médipôle Lyon-Villeurbanne'], [/porte du Valvert/, 'Clinique de la Sauvegarde']],
};
const PERF = { van: { vmax: 165, acc: 0.50, man: 0.52, frein: 0.62 }, suv: { vmax: 205, acc: 0.68, man: 0.68, frein: 0.76 }, box: { vmax: 130, acc: 0.34, man: 0.36, frein: 0.55 } };

// genre des gyrophares : 'bleu' (avec deux-tons), 'muet' (bleus sans son), 'orange'
export const MISSIONS = [
  { id: 'colis', icone: '📦', nom: 'Livraison express', texte: 'Livre le colis à la bonne sortie, sans le casser.', base: 250, etapes: ['sortie'], etat: 'COLIS', fragile: 1.0, paris: ['express', 'urbain', 'coursier', 'littoral', 'messager'], lyon: ['express', 'urbain', 'coursier', 'littoral', 'messager'] },
  { id: 'samu', icone: '🚑', nom: 'SAMU et SMUR', texte: 'Rejoins l’accident, prends le patient en charge, puis file à l’hôpital.', base: 450, gyro: 'bleu', son: 'samu', etapes: ['scene', 'hopital'], etat: 'PATIENT', fragile: .5, paris: ['samu', 'smur'], lyon: ['samu69', 'samu69_j', 'smur_ly'] },
  { id: 'ambu', icone: '🏥', nom: 'Ambulance privée', texte: 'Transport d’un patient vers un vrai hôpital. Conduite douce, gyrophares bleus sans sirène.', base: 320, gyro: 'muet', etapes: ['hopital'], etat: 'CONFORT', fragile: 1.4, paris: ['ambu'], lyon: ['ambu'] },
  { id: 'vsav', icone: '🚒', nom: 'Fourgon de secours', texte: 'Le fourgon rouge est attendu sur un accident, puis à l’hôpital.', base: 450, gyro: 'bleu', son: 'pompiers', etapes: ['scene', 'hopital'], etat: 'PATIENT', fragile: .5, paris: ['pompiers'], lyon: ['vsav69'] },
  { id: 'crsauto', icone: '🛣️', nom: 'CRS autoroutière', texte: 'Un accident bloque une voie : arrive vite et protège les lieux.', base: 350, gyro: 'bleu', son: 'police', etapes: ['scene'], paris: ['crs_auto'], lyon: ['crs_auto'] },
  { id: 'police', icone: '🚓', nom: 'Police nationale', texte: 'Un chauffard s’enfuit : rattrape-le et colle-le jusqu’à ce qu’il se range.', base: 500, gyro: 'bleu', son: 'police', etapes: ['poursuite'], paris: ['police'], lyon: ['police'] },
  { id: 'crs', icone: '🚐', nom: 'Renfort CRS', texte: 'L’unité attend des renforts : rejoins la sortie indiquée avant la fin du chrono.', base: 380, gyro: 'bleu', son: 'police', etapes: ['sortie'], paris: ['crs'], lyon: ['crs_blanc', 'crs'] },
  { id: 'patrouille', icone: '🚧', nom: 'Patrouilleur', texte: 'Gyrophares orange : presque personne ne s’écarte. Va protéger un véhicule arrêté.', base: 340, gyro: 'orange', etapes: ['scene'], paris: ['patrouilleur'], lyon: ['dirce'] },
];
export const GRADES = [[0, 'Débutant'], [5, 'Titulaire'], [12, 'Confirmé'], [25, 'Expert'], [45, 'Légende du périph']];
export const gradeDe = (n) => GRADES.filter(([k]) => n >= k).pop()[1];

// allure moyenne tenue dans le trafic (m/s), par niveau : fluide, chargé, pointe, dense
const ALLURE = { paris: [15, 12, 3.3, 7.2], lyon: [21, 17, 3.5, 9.5] }, TRAJET = [[4200, 7000], [3200, 5600], [1100, 1700], [2100, 3400]];

export class Missions {
  constructor(game) { Object.assign(this, { game, T: game.T, track: game.track, m: null, t: 0 }); this.ville = this.track.lyon ? 'lyon' : 'paris'; this.mat = {}; }
  get prog() { return this.game.ui.prog; }
  fiche(id) { return (this.prog.data.missions ||= {})[`${this.ville}:${id}`] || { n: 0, etoiles: 0 }; }
  total() { return Object.values(this.prog.data.missions || {}).reduce((a, f) => a + (f.etoiles || 0), 0); }

  hopital(x) { for (const d of x.dests || []) for (const [r, nom] of HOPITAUX[this.ville]) if (r.test(d[0])) return nom; return null; }
  nomSortie(x) { return x.dests?.find((q) => /^Porte/.test(q[0]))?.[0] || x.dests?.[0]?.[0] || 'la sortie'; }

  // modèles absents de la ville (ambulance, CRS autoroutière à Paris) : chargés à la demande
  async charger(id) {
    const def = MISSIONS.find((q) => q.id === id), F = this.game.player.factory, l = def[this.ville], dispo = l.filter((v) => F.glb?.has(v) || CATALOG[v]?.glbId && F.glb?.has(CATALOG[v].glbId));
    const v = (dispo.length ? dispo : l)[(Math.random() * (dispo.length || l.length)) | 0];
    if (!CATALOG[v]) CATALOG[v] = { ...CATALOGUE86[v] };
    if (!F.glb?.has(CATALOG[v].glbId || v) && CATALOGUE86[v]) { const { GLTFLoader } = await import('../vendor/GLTFLoader.js'); await F.loadGLB(v, `assets/cars86/${v}.glb`, GLTFLoader); }
    CATALOG[v].perf ||= PERF[CATALOG[v].kind] || PERF.van;
    return v;
  }

  // prépare le trajet : point de départ, destination ; appelé au lancement d'une manche
  preparer(id, vehicule) {
    const def = MISSIONS.find((q) => q.id === id), t = this.track, L = t.length, lv = this.prog.data.settings.traffic ?? 1, [d0, d1] = TRAJET[lv];
    const m = this.m = { def, id, lv, vehicule, etape: 0, etat: 100, pose: 0, bref: 7, duree: 0, debut: 0, dest: null, hopital: null, echec: null };
    const veutH = def.etapes.includes('hopital') && !/^smur|^pompiers$/.test(vehicule);
    m.etapes = def.etapes.filter((e) => e !== 'hopital' || veutH);
    const sorties = t.exits.map((x) => ({ x, h: this.hopital(x) })).filter(({ x, h }) => (veutH ? h : this.ville === 'paris' ? x.dests?.some((d) => /^Porte/.test(d[0])) : x.s < 32000 && !/A450|A43|A42/.test(x.lyon)));
    for (let k = 0; k < 60; k++) {
      const { x, h } = sorties[(Math.random() * sorties.length) | 0], d = (d0 + Math.random() * (d1 - d0)) * (m.etapes.includes('scene') && veutH ? 1.15 : 1); let s = x.s - d;
      if (t.lyon) { if (s < 260) { if (x.s < 1400) continue; s = 260; } if (s < 24300 && x.s > 23500) { if (x.s < 26000) continue; s = 24400; } if (m.etapes.includes('scene') && s > 22600) continue; }
      s = wrap(s, L); if (t.coverAt(s) && k < 40 || wrap(x.s - s, L) < d0 * .6 && k < 50) continue; m.depart = s; m.trajet = wrap(x.s - s, L); if (m.etapes.some((e) => e === 'sortie' || e === 'hopital')) { m.dest = x; m.hopital = veutH ? h : null; } break;
    }
    if (m.etapes[0] === 'poursuite') m.trajet = 2600 + (lv === 2 ? -1200 : 0);
    const vit = ALLURE[this.ville][lv] * (def.gyro === 'bleu' ? 1.22 : def.gyro === 'muet' ? 1.1 : 1);
    m.trajetT = (d) => Math.round((d / vit * 1.06 + 18) / 5) * 5;
    return m;
  }

  // une fois le trafic en place
  lancer() {
    const m = this.m, G = this.game, p = G.player, t = this.track, L = t.length; if (!m) return;
    G.events.nextAt = m.etapes.includes('scene') ? 1e9 : 1800; G.police.enabled = false;
    if (m.etapes[0] === 'scene') {
      const fin = m.dest ? m.trajet * .55 : m.trajet * .8; let e = null;
      for (let d = Math.max(620, fin * .6); d < fin + 2600 && !e; d += 60) e = this.poserScene(wrap(p.s + d, L));
      if (e) { e.towTried = e.garde = true; m.scene = e;   // pas de dépanneuse avant l'arrivée du joueur
        m.sceneS = wrap(e.s0 + (t.lyon ? (e.type === 'panne' ? 62 : 22) : 18), L); m.temps = m.trajetT(wrap(m.sceneS - p.s, L)); if (m.dest && wrap(m.dest.s - p.s, L) < wrap(m.sceneS - p.s, L) + 500) this.hopitalSuivant(m.sceneS); }
      else { m.etapes.shift(); if (!m.etapes.length) { m.etapes = ['sortie']; } if (!m.dest) this.sortieSuivante(p.s, m.trajet * .7); m.temps = m.trajetT(wrap(m.dest.s - p.s, L)); }
    } else if (m.etapes[0] === 'poursuite') { this.fuyard(); m.temps = m.trajetT(m.trajet); } else m.temps = m.trajetT(wrap(m.dest.s - p.s, L));
    m.reste = m.temps;
  }
  poserScene(s) {
    const ev = this.game.events, t = this.track;
    if (t.lyon) return this.m.id === 'patrouille' && Math.random() < .5 && ev.secours.panne(s) || ev.secours.lancer(s, { phase: 'frais' });
    for (const d of [0, 90, 200]) { const q = wrap(s + d, t.length); if (t.coverAt(q) || t.onBridge(q) || t.lanesAt(q) < 4 || t.ramps?.at(q, 0).some((o) => !o.parallel && o.g < 3)) return null; }
    ev.spawnAccident(s, { phase: 'frais' }); return ev.active[ev.active.length - 1];
  }
  hopitalSuivant(s) { const L = this.track.length, l = this.track.exits.map((x) => ({ x, h: this.hopital(x), d: wrap(x.s - s, L) })).filter((o) => o.h && o.d > 700).sort((a, b) => a.d - b.d)[0]; this.m.dest = l.x; this.m.hopital = l.h; }
  sortieSuivante(s, d) { const L = this.track.length; this.m.dest = this.track.exits.map((x) => ({ x, d: wrap(x.s - s, L) })).filter((o) => o.d > d).sort((a, b) => a.d - b.d)[0].x; }

  fuyard() {
    const G = this.game, T = G.traffic, p = G.player, L = this.track.length, ids = ['ouragan', 'foudre', 'onyx', 'tornade', 'furia', 'basalte'].filter((i) => G.player.factory.glb?.has(i)), id = ids[(Math.random() * ids.length) | 0] || 'concorde';
    const s = wrap(p.s + 170, L), lane = Math.min(1, T.rightLane(s)), lat = T.lc(lane, s);
    for (const o of T.npcs) if (Math.abs(loopDelta(o.s, s, L)) < 14 && Math.abs(o.lat - lat) < 2.4) { T.release(o.bundle); o.gone = true; } T.npcs = T.npcs.filter((o) => !o.gone);
    const n = T.makeNPC(id, s, {}); Object.assign(n, { zz: true, fusee: true, phone: false, fuyard: true, persona: { ...n.persona, T: .42, lc: 6, accept: .28 }, kL: 0, lane, laneFrom: lane, laneTo: lane, lat, latT: lat, personaKey: 'presse', aggro: .97, laneDur: 1.3, smoky: false, forgotHaz: false, eligible: true });
    n.v0 = n.v = Math.max(p.v, MS(40)); n.bundle = T.acquire(id); T.npcs.push(n); this.m.cible = n; this.m.cibleV = MS([[92, 82, 40, 64], [132, 118, 52, 92]][this.track.lyon ? 1 : 0][this.m.lv]); this.m.cibleNom = CATALOG[id].name;
  }

  // ---------- gyrophares ----------
  genre() { const s = this.m?.def; return s?.gyro || null; }
  basculer() {
    const g = this.genre(), p = this.game.player; if (!g) return; p.gyro = p.gyro ? null : g; this.majBouton(); this.game.ui.haptic(15);
    if (p.gyro && !this.m.ditG) { this.m.ditG = true; this.game.ui.popup(g === 'bleu' ? '🚨 DEUX-TONS ET GYROPHARES' : g === 'muet' ? '🔵 GYROPHARES SANS SIRÈNE' : '🟠 GYROPHARES ORANGE', ''); }
  }
  majBouton() { const b = document.getElementById('btn-gyro'), g = this.game.state === 'running' && this.genre(); b.classList.toggle('hidden', !g); b.classList.toggle('on', !!this.game.player.gyro); b.classList.toggle('orange', g === 'orange'); }
  feux() {   // lampes posées sur la rampe du véhicule
    const p = this.game.player, T = this.T; if (this.lampes?.b === p.bundle) return this.lampes; if (this.lampes) for (const q of this.lampes.l) q.g.parent?.remove(q.g);
    const g = this.genre(), or = g === 'orange', col = or ? 0xff8a10 : 0x2f7bff, B = p.spec.beacon || (p.carId === 'ambu' ? { x: .62, y: 2.03, z: .66 } : { x: 0, y: p.spec.dims[2] + .06, z: .4 }), pos = [[B.x, 1], [B.x, -1]]; if (p.carId === 'ambu') pos.push([-2.2, 1], [-2.2, -1]);
    const M = this.mat[col] ||= new T.MeshBasicMaterial({ color: col, toneMapped: false });
    if (!this.halo) { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), r = x.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(.18, 'rgba(255,255,255,.55)'); r.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = r; x.fillRect(0, 0, 64, 64); this.halo = new T.CanvasTexture(c); this.geo = new T.BoxGeometry(.34, .11, .2); }
    const H = this.mat['h' + col] ||= new T.SpriteMaterial({ map: this.halo, color: col, transparent: true, opacity: .75, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false });
    const l = pos.map(([x, s]) => { const q = new T.Group(), b = new T.Mesh(this.geo, M), h = new T.Sprite(H); h.scale.set(1.5, 1.5, 1); q.add(b, h); q.position.set(s * B.z, B.y, x); q.visible = false; p.bundle.group.add(q); return { g: q, s }; });
    return this.lampes = { b: p.bundle, l };
  }
  clignote(dt) {
    const p = this.game.player; this.t += dt; if (!this.genre()) return; const u = (this.t * 1.9) % 1, or = p.gyro === 'orange', F = this.feux();
    for (const q of F.l) { const k = (u + (q.s > 0 ? 0 : .5)) % 1; q.g.visible = !!p.gyro && (or ? k < .42 : k < .09 || k > .16 && k < .25 || k > .32 && k < .41); }
  }

  // ---------- déroulé ----------
  update(dt) {
    const m = this.m, G = this.game, p = G.player, L = this.track.length; if (!m) return; this.clignote(dt);
    m.reste -= dt; m.duree += dt; if (m.bref > 0) m.bref -= dt;
    // confort du patient, état du colis
    if (m.def.etat && (m.id === 'colis' || m.id === 'ambu' || m.charge)) { const ax = (p.v - (m.v0 ?? p.v)) / Math.max(dt, .008), lat = Math.abs(p.ay || 0); m.axL = (m.axL || 0) + (ax - (m.axL || 0)) * Math.min(1, dt * 6); const f = Math.max(0, -m.axL - 5.2) * 2.4 + Math.max(0, lat - 4.2) * 2.2; if (f > 0) m.etat -= f * m.def.fragile * dt; }
    m.v0 = p.v;
    if (m.etat <= 0) return this.finir(false, m.id === 'colis' ? 'Le colis est en miettes.' : 'Le patient a été trop secoué.');
    if (m.reste <= 0) return this.finir(false, m.id === 'police' ? 'Le chauffard s’est échappé.' : 'Trop tard : le temps est écoulé.');
    const e = m.etapes[m.etape];
    if (e === 'scene') {
      const d = loopDelta(m.sceneS, p.s, L) - p.len / 2 - 2.4; m.distS = d;
      if (d < -30) return this.finir(false, 'Tu as dépassé le lieu de l’intervention.');
      if (d < 55 && p.v < .9) { m.pose += dt; if (m.pose > 4.5) { G.audio.coin(); m.etape++; m.pose = 0; if (m.etape >= m.etapes.length) return this.finir(true); m.charge = true; m.bref = 6; const q = m.trajetT(wrap(m.dest.s - p.s, L)); m.temps += q; m.reste = Math.max(m.reste, 0) * .4 + q; G.ui.popup('🧑‍⚕️ PATIENT À BORD', 'combo'); } }
      else if (p.v > 2) m.pose = 0;
    } else if (e === 'poursuite') {
      const n = m.cible, d = loopDelta(n.s, p.s, L), g = d - (n.len + p.len) / 2; m.distC = g;
      if (!G.traffic.npcs.includes(n)) return this.finir(false, 'Le chauffard s’est échappé.');
      n.exitPlan = null; n.decided = this.track.nextExit ? this.track.nextExit(n.s).exit : null; n.v0 = m.pris ? MS(14) : g > 260 ? p.v * .5 : g > 190 ? Math.max(4, p.v * .8) : m.cibleV * (g < 30 ? 1.08 : 1); n.kL = 0;
      if (m.pris) { n.hazardT = 9; if ((m.pris += dt) > 2.6) return this.finir(true); return; }
      if (d < -15) n.v0 = Math.max(n.v0, p.v * 1.15);
      const colle = g > -n.len && g < 20 && p.gyro; m.pose = clamp(m.pose + (colle ? dt : -dt * .35), 0, 9); if (m.pose > 6) { m.pris = .01; G.ui.popup('✋ IL SE RANGE', 'combo'); G.audio.coin(); }
    } else {
      const d = loopDelta(m.dest.s, p.s, L); if (!p.ramp && d < (this.track.lyon ? -140 : -60)) return this.finir(false, `Sortie manquée : il fallait prendre ${this.nomSortie(m.dest)}.`);
    }
  }
  choc(dmg) { const m = this.m; if (m?.def.etat && (m.id === 'colis' || m.id === 'ambu' || m.charge)) m.etat -= dmg * 1.1 * m.def.fragile + 4; }
  // le joueur a quitté l'axe : bonne sortie ?
  sortie(j) { const m = this.m, e = m.etapes[m.etape]; if ((e === 'sortie' || e === 'hopital') && j === m.dest) return this.finir(true); return this.finir(false, e === 'scene' ? 'Tu as quitté l’axe avant d’arriver sur les lieux.' : e === 'poursuite' ? 'Tu as quitté l’axe, le chauffard s’est échappé.' : `Mauvaise sortie : il fallait prendre ${this.nomSortie(m.dest)}.`); }

  finir(ok, motif = '') {
    const m = this.m, G = this.game; if (!m || m.fini) return; m.fini = true;
    const k = clamp(m.reste / Math.max(1, m.temps), 0, 1), et = m.def.etat ? m.etat : 100, sante = G.player.health, etoiles = !ok ? 0 : k > .30 && et > 80 && sante > 80 ? 3 : k > .10 && et > 50 && sante > 50 ? 2 : 1;
    const gain = ok ? Math.round(m.def.base * [0, 1, 1.5, 2.1][etoiles] * [1, 1.15, 1.6, 1.35][m.lv] / 10) * 10 : 0, avant = gradeDe(this.total());
    if (ok) { const f = this.fiche(m.id); f.n++; f.etoiles = Math.max(f.etoiles, etoiles); this.prog.data.missions[`${this.ville}:${m.id}`] = f; }
    const apres = gradeDe(this.total()); G.player.gyro = null;
    const texte = ok ? `${m.def.nom} : ${m.hopital ? `patient remis à ${m.hopital}` : m.id === 'colis' ? 'colis livré' : m.id === 'police' ? 'chauffard arrêté' : m.id === 'crs' ? 'renforts sur place' : m.id === 'samu' || m.id === 'vsav' ? 'équipe de secours sur place' : 'les lieux sont protégés'}, avec ${this.mmss(m.reste)} d’avance.${m.def.etat && (m.charge || m.id === 'colis' || m.id === 'ambu') ? ` ${{ COLIS: 'Colis intact', PATIENT: 'État du patient', CONFORT: 'Confort' }[m.def.etat]} : ${Math.round(et)}\u00a0%.` : ''}` : motif;
    G.finMission({ ok, etoiles, gain, texte, grade: apres !== avant ? apres : null, id: m.id });
  }
  quitter() { this.m = null; this.game.player.gyro = null; this.lampes = null; document.getElementById('btn-gyro').classList.add('hidden'); }
  mmss(t) { t = Math.max(0, Math.ceil(t)); return `${Math.floor(t / 60)}:${String(t % 60).padStart(2, '0')}`; }

  // ---------- affichage ----------
  hud() {
    const m = this.m; if (!m) return null; const p = this.game.player, L = this.track.length, e = m.etapes[m.etape], r = (d) => d < 1000 ? `${Math.max(0, Math.round(d / 10) * 10)} m` : `${(d / 1000).toFixed(1).replace('.', ',')} km`;
    const o = { chrono: this.mmss(m.reste), presse: m.reste < 20, etat: m.def.etat && (m.id === 'colis' || m.id === 'ambu' || m.charge) ? `${m.def.etat} ${Math.max(0, Math.round(m.etat))} %` : null, etatBas: m.etat < 50 };
    if (e === 'scene') { o.gps = { tag: 'INTERVENTION', name: m.scene.type === 'panne' ? 'Véhicule en panne' : 'Accident', d: Math.max(0, m.distS ?? 0), libre: true }; const v = m.scene.lanes.length ? (m.scene.lanes.includes(0) ? ' · VOIE GAUCHE' : ' · VOIE DROITE') : ' · À DROITE'; o.warning = m.pose > 0 ? `⏳ INTERVENTION EN COURS ${Math.min(99, Math.round(m.pose / 4.5 * 100))} %` : (m.distS ?? 1e9) < 700 ? `🛑 ARRÊTE-TOI JUSTE DERRIÈRE · ${r(m.distS)}${v}` : null; }
    else if (e === 'poursuite') { const g = m.distC ?? 100; o.gps = { tag: 'CHAUFFARD', name: m.cibleNom, d: Math.max(0, g), libre: true }; o.warning = m.pris ? '✋ IL SE RANGE' : !p.gyro ? '🚨 ALLUME LES GYROPHARES' : m.pose > .2 ? `🎯 RESTE DERRIÈRE LUI ${Math.round(m.pose / 6 * 100)} %` : g < -4 ? '⬇ IL EST DERRIÈRE TOI : RALENTIS' : `🚓 RATTRAPE-LE · ${r(Math.max(0, g))}`; }
    else { const d = loopDelta(m.dest.s, p.s, L); o.gps = { tag: 'DESTINATION', name: this.nomSortie(m.dest), other: m.hopital || '', d: d < -400 ? wrap(d, L) : Math.max(0, d) }; if (p.ramp?.kind === 'X' && p.ramp.j === m.dest) o.warning = '✅ BONNE SORTIE, CONTINUE'; else if (d < 900 && d > 0) o.warning = `↘ PRENDS LA PROCHAINE SORTIE · ${r(d)}`; }
    if (!o.warning && p.gyro && p.gyro !== 'orange' && p.v < 5 && m.duree > 12) o.warning = '🚨 PASSE ENTRE LES DEUX FILES DE GAUCHE, ON S’ÉCARTE';
    if (m.bref > 0 && !(e === 'scene' && m.pose > 0)) o.warning = `${m.def.icone} ${m.charge ? `DIRECTION ${m.hopital.toUpperCase()}` : e === 'poursuite' ? 'RATTRAPE LE CHAUFFARD' : e === 'scene' ? 'REJOINS LES LIEUX' : m.hopital ? m.hopital.toUpperCase() : `SORTIE ${this.nomSortie(m.dest).toUpperCase()}`}${this.genre() && !p.gyro ? ' · BOUTON GYROPHARES À DROITE' : ''}`;
    return o;
  }
}

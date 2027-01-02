// ============================================================
// Périph' Rush — HUD, menus et entrées (tactile multi-touch + clavier)
// ============================================================

import { PAYS, paysDe, dessinerPlaque, plaqueMoto, plaqueDebloquee, PLAQUE_DEFAUT } from './plaques-monde.js';
import { CATALOG, PLAYER_IDS } from './vehicles.js';
import { MISSIONS, gradeDe } from './missions.js';
import { Records, DISTANCES, fmtT, ech, lienDefi, lireDefi } from './records.js';
import { fmtInt, fmtKm, clamp } from './utils.js';

const $ = (id) => document.getElementById(id);

export class UI {
  constructor(progression, audio) {
    this.prog = progression;
    this.audio = audio;
    this.input = { steer: 0, throttle: 0, brake: 0 };
    this.keys = new Set();
    this.garageIndex = 0;
    this.garageColor = 0;
    this.cb = {}; // callbacks du jeu
    this.records = new Records();   // v95
    this.vueRec = { type: 'score', duree: 'total', dist: '5' };
    this.bindButtons();
    this.bindKeyboard();
    this.refreshRadio();
  }

  on(name, fn) { this.cb[name] = fn; return this; }
  emit(name, ...a) { this.cb[name]?.(...a); }

  // ---------- écrans ------------------------------------------------------
  show(id) {
    $('porte-sheet').classList.add('hidden');
    for (const s of ['menu', 'garage', 'defis', 'missions', 'chrono', 'records', 'reglages', 'pause', 'gameover', 'photo']) {
      $(s).classList.toggle('hidden', s !== id);
    }
    $('hud').classList.toggle('hidden', id !== null);
    if (id === 'menu') this.refreshMenu();
    if (id === 'defis') this.refreshDefis();
    if (id === 'missions') this.refreshMissions();
    if (id === 'chrono') this.refreshChrono();
    if (id === 'records') this.refreshRecords();
    if (id === 'reglages') this.refreshReglages();
    if (id === 'garage') this.refreshGarage();
  }
  showHUD() { this.show(null); }

  // ---------- entrées -------------------------------------------------------
  bindButtons() {
    const hold = (id, on, off) => {
      const el = $(id);
      const set = (v, e) => {
        e.preventDefault();
        el.classList.toggle('pressed', v);
        (v ? on : off)();
      };
      el.addEventListener('pointerdown', (e) => { el.setPointerCapture(e.pointerId); set(true, e); });
      el.addEventListener('pointerup', (e) => set(false, e));
      el.addEventListener('pointercancel', (e) => set(false, e));
      el.addEventListener('contextmenu', (e) => e.preventDefault());
    };
    hold('btn-left', () => { this.touchL = true; this.applySteer(); }, () => { this.touchL = false; this.applySteer(); });
    hold('btn-right', () => { this.touchR = true; this.applySteer(); }, () => { this.touchR = false; this.applySteer(); });
    hold('btn-gas', () => { this.input.throttle = 1; }, () => { this.input.throttle = 0; });
    // klaxon (maintenu) et appel de phares (impulsion)
    hold('btn-horn', () => { this.input.horn = true; this.emit('horn', true); }, () => { this.input.horn = false; this.emit('horn', false); });
    hold('btn-flash', () => { this.emit('flash'); }, () => {});
    hold('btn-gyro', () => { this.emit('gyro'); }, () => {});   // v94
    // v26 : clignotants
    hold('btn-bl', () => { this.emit('blink', -1); }, () => {});
    hold('btn-br', () => { this.emit('blink', 1); }, () => {});
    $('btn-radio').addEventListener('click', () => this.cycleRadio());
    hold('btn-brake', () => { this.input.brake = 1; }, () => { this.input.brake = 0; });
    $('btn-pause').addEventListener('click', () => this.emit('pause'));

    // menus
    const tiltGesture = () => { if (this.prog.data.settings.steerMode === 'inclinaison') { (this.tiltOn ? Promise.resolve() : this.enableTilt()).then(() => setTimeout(() => this.calibrateTilt(), 60)); } };
    $('m-play').onclick = () => { this.audio.click(); tiltGesture(); this.emit('play'); };
    for (const b of document.querySelectorAll('#ville-seg button')) b.onclick = () => { if (b.dataset.v === this.prog.ville) return; this.audio.click(); this.prog.data.settings.ville = b.dataset.v; this.prog.save(); const u = new URL(location.href); u.searchParams.delete('ville'); setTimeout(() => location.replace(u.href), 120); };
    $('m-garage').onclick = () => { this.audio.click(); this.emit('garage'); };
    $('m-defis').onclick = () => { this.audio.click(); this.show('defis'); };
    $('m-reglages').onclick = () => { this.audio.click(); this.show('reglages'); };
    $('g-back').onclick = () => { this.audio.click(); this.emit('garageBack'); };
    this.initRecords(tiltGesture);
    $('m-missions').onclick = () => { this.audio.click(); this.show('missions'); };
    $('mi-back').onclick = () => { this.audio.click(); this.show('menu'); };
    this.lancerMission = (id) => { this.audio.click(); tiltGesture(); this.emit('mission', id); };
    $('d-back').onclick = () => { this.audio.click(); this.show('menu'); };
    $('r-back').onclick = () => { this.audio.click(); this.show('menu'); };
    $('g-prev').onclick = () => { this.audio.click(); this.garageMove(-1); };
    $('g-next').onclick = () => { this.audio.click(); this.garageMove(1); };
    $('g-action').onclick = () => this.garageAction();
    $('p-resume').onclick = () => { this.audio.click(); tiltGesture(); this.emit('resume'); };
    $('p-restart').onclick = () => { this.audio.click(); tiltGesture(); this.emit('restart'); };
    $('p-menu').onclick = () => { this.audio.click(); this.emit('quitToMenu'); };
    $('p-photo').onclick = () => { this.audio.click(); this.emit('photo'); };
    $('ph-exit').onclick = () => { this.audio.click(); this.emit('photoExit'); };
    $('ph-shot').onclick = () => { this.emit('photoShot'); };
    $('go-retry').onclick = () => { this.audio.click(); tiltGesture(); this.emit('restart'); };
    $('go-garage').onclick = () => { this.audio.click(); this.emit('garage'); };
    $('go-menu').onclick = () => { this.audio.click(); this.emit('quitToMenu'); };

    // réglages
    $('set-audio').onchange = (e) => { this.prog.data.settings.audio = e.target.checked; this.prog.save(); this.audio.setEnabled(e.target.checked); };
    $('set-haptics').onchange = (e) => { this.prog.data.settings.haptics = e.target.checked; this.prog.save(); };
    $('set-auto').onchange = (e) => { this.prog.data.settings.autoThrottle = e.target.checked; this.prog.save(); this.emit('settings'); };
    $('set-sens').oninput = (e) => { this.prog.data.settings.sensitivity = parseFloat(e.target.value); this.prog.save(); this.emit('settings'); };
    $('set-render').onchange = (e) => { this.prog.data.settings.render = e.target.value; this.prog.save(); this.emit('render'); };
    $('set-quality').onchange = (e) => { this.prog.data.settings.quality = e.target.value; this.prog.save(); this.emit('settings'); };
    $('set-traffic').onchange = (e) => this.setTraffic(parseInt(e.target.value, 10));
    $('set-weather').onchange = (e) => { this.prog.data.settings.weather = e.target.value; this.prog.save(); this.queuePreview(); };
    $('set-hour').onchange = (e) => { this.prog.data.settings.startHour = e.target.value; this.prog.save(); this.queuePreview(); };
    $('set-camera').onchange = (e) => { this.prog.data.settings.camera = e.target.value; this.prog.save(); this.emit('camera'); };
    $('set-radio').onchange = (e) => { this.prog.data.settings.radio = e.target.value; this.prog.save(); this.refreshRadio(); this.emit('radio'); };
    $('set-mirror').onchange = (e) => { this.prog.data.settings.mirror = e.target.checked; this.prog.save(); this.emit('settings'); };
    $('set-gauges').onchange = (e) => { this.prog.data.settings.gauges = e.target.checked; this.prog.save(); };
    $('set-radars').onchange = (e) => { this.prog.data.settings.radars = e.target.checked; this.prog.save(); this.emit('settings'); };
    $('set-jumelles').onchange = (e) => { this.prog.data.settings.jumelles = e.target.checked; this.prog.save(); this.emit('settings'); };
    $('set-steer').onchange = (e) => {
      this.prog.data.settings.steerMode = e.target.value; this.prog.save();
      if (e.target.value === 'inclinaison') this.enableTilt(); else this.disableTilt();
    };
    $('btn-cam').addEventListener('click', () => {
      const st = this.prog.data.settings;
      st.camera = st.camera === 'cockpit' ? 'chase' : 'cockpit';
      this.prog.save();
      this.emit('camera');
    });

    // menu : porte de départ + niveau de trafic
    $('start-prev').onclick = () => { this.audio.click(); this.stepStart(-1); };
    $('start-next').onclick = () => { this.audio.click(); this.stepStart(1); };
    this.initPlaque();
    $('start-open').onclick = () => { this.audio.click(); this.openPorteSheet(); };
    $('sheet-close').onclick = () => { this.audio.click(); $('porte-sheet').classList.add('hidden'); };
    $('porte-sheet').onclick = (e) => { if (e.target.id === 'porte-sheet') $('porte-sheet').classList.add('hidden'); };
    const cycle = (key, vals, ev) => () => {
      this.audio.click();
      const st = this.prog.data.settings;
      st[key] = vals[(vals.indexOf(st[key] || vals[0]) + 1) % vals.length];
      this.prog.save();
      this.refreshSetup();
      if (ev === 'preview') this.queuePreview(); else this.emit(ev);
    };
    $('pill-wx').onclick = cycle('weather', ['auto', 'soleil', 'pluie', 'neige'], 'preview');
    $('pill-hour').onclick = cycle('startHour', ['auto', 'matin', 'midi', 'soir', 'nuit'], 'preview');
    $('pill-cam').onclick = cycle('camera', ['chase', 'cockpit'], 'camera');
    for (const b of document.querySelectorAll('#traffic-seg button')) {
      b.onclick = () => { this.audio.click(); this.setTraffic(parseInt(b.dataset.lv, 10)); };
    }
  }

  applySteer() {
    if (this.tiltOn) return;
    this.input.steer = (this.touchR ? 1 : 0) - (this.touchL ? 1 : 0);
  }

  // ---------- radio : stations ----------------------------------------------
  static radioKey(v) { return v === false ? 'off' : v === true || v == null ? 'info' : v; }
  cycleRadio() {
    const order = ['info', 'lounge', 'electro', 'off'];
    const st = this.prog.data.settings;
    st.radio = order[(order.indexOf(UI.radioKey(st.radio)) + 1) % order.length];
    this.prog.save();
    this.refreshRadio();
    this.emit('radio');
  }
  refreshRadio() {
    const k = UI.radioKey(this.prog.data.settings.radio);
    $('radio-name').textContent = { info: 'PÉRIPH INFO', lounge: 'NUIT LOUNGE', electro: 'ÉLECTRO PARIS', off: 'RADIO OFF' }[k];
    $('btn-radio').classList.toggle('off', k === 'off');
  }

  // ---------- direction par inclinaison du téléphone ---------------------------
  async enableTilt() {
    try {
      const DOE = window.DeviceOrientationEvent;
      if (DOE && typeof DOE.requestPermission === 'function') {
        const r = await DOE.requestPermission(); // iOS : doit venir d'un geste utilisateur
        if (r !== 'granted') { this.popup?.('Inclinaison refusée : direction par boutons', 'fine'); this.prog.data.settings.steerMode = 'boutons'; this.prog.save(); this.refreshReglages?.(); return; }
      }
    } catch (e) { /* ancien navigateur : pas de permission à demander */ }
    if (!this._onTilt) {
      this._onTilt = (ev) => {
        if (ev.gamma == null) return;
        const ang = (screen.orientation && screen.orientation.angle) ?? window.orientation ?? 0;
        let t = ev.gamma;
        if (ang === 90) t = ev.beta; else if (ang === -90 || ang === 270) t = -ev.beta; else if (ang === 180) t = -ev.gamma;
        this.tiltRaw = t;
        if (this.tiltZero == null) this.tiltZero = t;
        if (!this.tiltOn) return;
        let x = t - this.tiltZero;
        const dead = 1.2, full = 24;
        x = Math.sign(x) * Math.max(0, Math.abs(x) - dead) / (full - dead);
        x = Math.sign(x) * Math.pow(Math.min(1, Math.abs(x)), 1.35); // plus fin au centre : placement au millimètre
        this.input.steer = clamp(x, -1, 1);
      };
      window.addEventListener('deviceorientation', this._onTilt);
    }
    this.tiltOn = true;
    this.tiltZero = this.tiltRaw ?? null;
    document.body.classList.add('tilt-steer');
  }
  disableTilt() {
    this.tiltOn = false;
    this.input.steer = 0;
    document.body.classList.remove('tilt-steer');
  }
  // position « neutre » = façon dont on tient le téléphone au départ
  calibrateTilt() {
    if (!this.tiltOn) return;
    this.tiltZero = this.tiltRaw ?? null;
    const h = $('tilt-hint');
    h.classList.remove('hidden');
    clearTimeout(this._tiltHintT);
    this._tiltHintT = setTimeout(() => h.classList.add('hidden'), 2500);
  }

  bindKeyboard() {
    const upd = () => {
      const k = this.keys;
      const left = k.has('ArrowLeft') || k.has('KeyA') || k.has('KeyQ');
      const right = k.has('ArrowRight') || k.has('KeyD');
      this.input.steer = (right ? 1 : 0) - (left ? 1 : 0);
      this.input.throttle = (k.has('ArrowUp') || k.has('KeyW') || k.has('KeyZ')) ? 1 : 0;
      this.input.brake = (k.has('ArrowDown') || k.has('KeyS') || k.has('Space')) ? 1 : 0;
    };
    window.addEventListener('keydown', (e) => {
      if (e.repeat) return;
      this.keys.add(e.code);
      if (e.code === 'Escape' || e.code === 'KeyP') this.emit('pause');
      if (e.code === 'KeyH') this.emit('horn', true);
      if (e.code === 'KeyF') this.emit('flash');
      if (e.code === 'KeyG') this.emit('gyro');   // v94 : gyrophares
      if (e.code === 'KeyV') this.emit('blink', -1);   // v26 : clignotant gauche
      if (e.code === 'KeyB') this.emit('blink', 1);    //       clignotant droit
      if (e.code === 'KeyR') this.cycleRadio();
      upd();
    });
    window.addEventListener('keyup', (e) => { this.keys.delete(e.code); if (e.code === 'KeyH') this.emit('horn', false); upd(); });
    window.addEventListener('blur', () => { this.keys.clear(); upd(); });
  }

  // ---------- HUD en jeu -----------------------------------------------------
  updateHUD(state) {
    $('speed-val').textContent = Math.round(state.kmh);
    $('speed-val').classList.toggle('over', state.kmh > 62);
    $('hud-score').textContent = fmtInt(state.score);
    $('hud-coins').textContent = `🪙 ${fmtInt(state.coins)}`;
    const mi = state.mission;   // v94 : en mission, le chrono remplace le compteur de tours
    $('hud-lap').textContent = mi ? `⏱ ${mi.chrono}` : state.laps > 0 ? `TOUR ${state.laps + 1}` : 'TOUR 1';
    $('hud-lap').classList.toggle('presse', !!mi?.presse); $('hud').classList.toggle('en-mission', !!mi);
    $('hud-etat').classList.toggle('hidden', !mi?.etat); if (mi?.etat) { $('hud-etat').textContent = mi.etat; $('hud-etat').classList.toggle('bad', !!mi.etatBas); $('hud-etat').classList.toggle('bon', !!mi.etatBon); }
    $('hud-mult').textContent = `×${state.mult.toFixed(1).replace('.', ',')}`;
    if (state.clock) {
      $('hud-time').textContent = state.clock;
      $('hud-wx').textContent = { soleil: '☀', nuit: '☾', pluie: '☂', brouillard: '≋', neige: '❄', grele: '☄' }[state.weather] || '☀';
    }
    if (state.permis != null) {
      $('hud-permis').textContent = `${state.permis} pts${state.fines ? ` · ${state.fines.toLocaleString('fr-FR')} €` : ''}`;
      $('hud-permis').classList.toggle('bad', state.permis < 12);
    }
    if (state.health != null) {
      const f = $('hud-health-fill');
      f.style.width = `${Math.max(0, state.health)}%`;
      f.style.background = state.health > 60 ? '#3ddc84' : state.health > 30 ? '#ffb020' : '#ff4b3e';
      $('hud-health').classList.toggle('hidden', state.health >= 100);
    }
    if (state.gps) {
      state.gps.forEach((g, i) => {
        const el = $('gps-' + i);
        if (!el) return;
        const d = g.d < 1000 ? `${Math.max(0, Math.round(g.d / 50) * 50)} m` : `${(g.d / 1000).toFixed(1).replace('.', ',')} km`;
        const soon = i === 0 && g.d < 650 && !g.libre;
        const key = `${g.name}|${d}|${soon}|${g.tag || ''}`;
        if (el._k === key) return;
        el._k = key;
        // v23 : destination autoroutière éventuelle, et « voie de droite » à l'approche
        const other = g.other && i === 0 ? `<em>${g.other}</em>` : '';
        el.classList.toggle('soon', soon);
        el.classList.toggle('but', !!g.tag);
        el.innerHTML = `<i>${g.tag ? (soon ? '↘ À DROITE' : g.tag) : i ? 'PUIS' : soon ? '↘ À DROITE' : 'SORTIE'}</i><b>${g.name.replace(/^Porte /, 'P<sup>te</sup> ')}${other}</b><span>${d}</span>`;
      });
    }
    const w = $('hud-warning');
    if (state.warning) {
      w.textContent = state.warning;
      w.classList.remove('hidden');
    } else w.classList.add('hidden');
  }

  flashRadar() {
    const f = $('radar-flash');
    f.classList.remove('hidden');
    f.classList.add('on');
    requestAnimationFrame(() => requestAnimationFrame(() => f.classList.remove('on')));
    setTimeout(() => f.classList.add('hidden'), 700);
  }

  setCameraButton(mode) { $('btn-cam').textContent = mode === 'cockpit' ? '◎' : '◉'; }

  popup(text, cls = '') {
    const el = document.createElement('div');
    el.className = `popup ${cls}`;
    el.textContent = text;
    $('hud-popups').appendChild(el);
    setTimeout(() => el.remove(), 1150);
  }

  // ---------- menu ------------------------------------------------------------
  setTrack(track) {
    this.track = track;
    this.starts = track.startPortes();
    // contour de l'anneau pour la mini-carte
    const pts = [], p = {};
    for (let i = 0; i < 360; i++) { track.pointAt((i / 360) * track.length, p); pts.push([p.x, p.z]); }
    this.ringPts = pts;
  }

  startIndex() {
    const name = this.prog.data.settings.startPorte;
    return Math.max(0, this.starts.findIndex((o) => o.name === name));
  }
  stepStart(dir) {
    const n = this.starts.length;
    this.setStart(this.starts[(this.startIndex() + dir + n) % n].name);
  }
  setStart(name) {
    this.prog.data.settings.startPorte = name;
    this.prog.save();
    this.refreshSetup();
    this.queuePreview();
  }
  setTraffic(lv) {
    this.prog.data.settings.traffic = lv;
    this.prog.save();
    this.refreshSetup();
    this.queuePreview();
  }
  queuePreview() { // évite de reconstruire la scène à chaque appui rapide
    clearTimeout(this._prevT);
    this._prevT = setTimeout(() => this.emit('preview'), 380);
  }

  // ---------- v57 : plaque d'immatriculation ----------
  initPlaque() {
    const st = this.prog.data.settings; if (!st.plaque) { st.plaque = { ...PLAQUE_DEFAUT, graine: 1 + Math.floor(Math.random() * 1e8) }; this.prog.save(); }
    const P = $('plaque-pays'), G = $('plaque-region'); P.innerHTML = PAYS.map((p) => `<option value="${p.id}">${p.drap} ${p.nom}</option>`).join('');
    const vue = () => { const c = $('plaque-vue').getContext('2d'), r = dessinerPlaque(this._pl); c.clearRect(0, 0, 1040, 220); c.drawImage(r.canvas, 0, 0, 1040, 220); };
    const regions = () => { const p = paysDe(this._pl.pays); $('plaque-region-l').classList.toggle('hidden', !p.liste); $('plaque-note').classList.toggle('hidden', !!p.liste); if (!p.liste) return; $('plaque-region-n').textContent = p.region; G.innerHTML = p.liste.map(([k, n]) => `<option value="${k}">${k === n ? n : `${k} · ${n}`}</option>`).join(''); if (!p.liste.some((q) => q[0] === this._pl.region)) this._pl.region = p.liste[0][0]; G.value = this._pl.region; };
    const ouvrir = () => { this.audio.click(); if (!plaqueDebloquee(this.prog)) { this.popup?.('OPTION À DÉBLOQUER', ''); return; } this._pl = { ...st.plaque }; P.value = this._pl.pays; regions(); vue(); $('plaque-sheet').classList.remove('hidden'); };
    $('m-plaque').onclick = ouvrir; $('g-plaque').onclick = ouvrir;
    $('plaque-close').onclick = () => { this.audio.click(); $('plaque-sheet').classList.add('hidden'); };
    P.onchange = () => { this._pl.pays = P.value; this._pl.region = null; regions(); vue(); };
    G.onchange = () => { this._pl.region = G.value; vue(); };
    $('plaque-autre').onclick = () => { this.audio.click(); this._pl.graine = 1 + Math.floor(Math.random() * 1e8); vue(); };
    $('plaque-ok').onclick = () => { this.audio.click(); st.plaque = { ...this._pl }; this.prog.save(); this.poserPlaque(); $('plaque-sheet').classList.add('hidden'); };
    this.poserPlaque();
  }
  poserPlaque() { const s = this.prog.data.settings.plaque, ar = dessinerPlaque(s), av = dessinerPlaque(s, true), p = paysDe(s.pays); $('tile-plaque').textContent = p.liste ? `${p.nom} · ${s.region}` : p.nom; this.emit('plaque', { ar: ar.canvas, av: av.canvas, texte: ar.text, mo: plaqueMoto(p.id, s.region, ar) }); }
  openPorteSheet() {
    const list = $('porte-list');
    list.innerHTML = '';
    const cur = this.startIndex();
    this.starts.forEach((o, i) => {
      const b = document.createElement('button');
      b.className = 'porte-item' + (i === cur ? ' sel' : '');
      b.innerHTML = `<i>${String(i + 1).padStart(2, '0')}</i><span>${o.name.replace(/^Porte /, 'Pte ')}</span>`;
      b.onclick = () => { this.audio.click(); $('porte-sheet').classList.add('hidden'); this.setStart(o.name); };
      list.appendChild(b);
    });
    $('porte-sheet').classList.remove('hidden');
    list.children[cur]?.scrollIntoView({ block: 'center' });
  }

  refreshSetup() {
    if (!this.starts) return;
    const set = this.prog.data.settings;
    const i = this.startIndex(), o = this.starts[i];
    $('start-name').textContent = o.name; const LY = this.prog.ville === 'lyon';
    for (const b of document.querySelectorAll('#ville-seg button')) b.classList.toggle('sel', b.dataset.v === this.prog.ville);
    $('ville-desc').textContent = LY ? 'M7, A7 et D383, de Perrache à Montchat : 17,5 km' : 'Boulevard périphérique, 35 km';
    const km = ((o.s - this.track.startS + this.track.length) % this.track.length) / 1000;
    $('start-sub').textContent = `${i + 1}/${this.starts.length} · ${i === 0 ? (LY ? 'sortie de la trémie' : 'départ historique') : `${km.toFixed(1).replace('.', ',')} km après ${LY ? 'Perrache' : 'Maillot'}`}`;
    for (const b of document.querySelectorAll('#traffic-seg button')) b.classList.toggle('sel', +b.dataset.lv === set.traffic);
    $('traffic-desc').textContent = ['Ça roule, place aux chronos', 'Quelques ralentissements', 'Saturé, arrêts, motos en interfile', 'Très chargé, coups de frein, ça repart'][set.traffic] || '';
    $('set-traffic').value = String(set.traffic);
    $('pill-wx-v').textContent = { auto: 'Variable', soleil: 'Sec', pluie: 'Pluie', neige: 'Neige' }[set.weather || 'auto'];
    $('pill-hour-v').textContent = { auto: 'Selon trafic', matin: 'Matin', midi: 'Midi', soir: 'Soir', nuit: 'Nuit' }[set.startHour || 'auto'];
    $('pill-cam-v').textContent = set.camera === 'cockpit' ? 'Cockpit' : 'Extérieure';
    this.drawRing(o.s);
  }

  drawRing(selS) {
    const cv = $('ring-map');
    const r = cv.getBoundingClientRect();
    const dpr = Math.min(devicePixelRatio || 1, 2);
    const W = Math.max(200, Math.round((r.width || 300) * dpr)), H = Math.max(80, Math.round((r.height || 132) * dpr));
    if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; }
    const ctx = cv.getContext('2d');
    ctx.clearRect(0, 0, W, H);
    const pts = this.ringPts;
    let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
    for (const [x, z] of pts) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); }
    const pad = 12 * dpr;
    const k = Math.min((W - 2 * pad) / (x1 - x0), (H - 2 * pad) / (z1 - z0));
    const ox = W / 2 - ((x0 + x1) / 2) * k, oy = H / 2 - ((z0 + z1) / 2) * k;
    const P = (x, z) => [ox + x * k, oy + z * k];
    ctx.lineJoin = 'round';
    const path = () => { ctx.beginPath(); pts.forEach(([x, z], i) => ctx[i ? 'lineTo' : 'moveTo'](...P(x, z))); if (!this.track.lyon) ctx.closePath(); };
    path(); ctx.strokeStyle = 'rgba(255,255,255,0.10)'; ctx.lineWidth = 9 * dpr; ctx.stroke();
    path(); ctx.strokeStyle = 'rgba(255,209,43,0.75)'; ctx.lineWidth = 2.2 * dpr; ctx.stroke();
    // trafic : teinte de l'anneau
    const col = ['#3ddc84', '#ffb020', '#ff4b3e', '#ff8a3d'][this.prog.data.settings.traffic] || '#ffb020';
    path(); ctx.strokeStyle = col; ctx.globalAlpha = 0.28; ctx.lineWidth = 5 * dpr; ctx.stroke(); ctx.globalAlpha = 1;
    // portes
    const p = {};
    ctx.fillStyle = 'rgba(255,255,255,0.55)';
    for (const o of this.starts) {
      this.track.pointAt(o.s, p);
      const [x, y] = P(p.x, p.z);
      ctx.beginPath(); ctx.arc(x, y, 1.8 * dpr, 0, Math.PI * 2); ctx.fill();
    }
    // départ choisi + sens de circulation
    this.track.pointAt(selS, p);
    const [sx, sy] = P(p.x, p.z);
    const q = {};
    this.track.pointAt(selS + 400, q);
    const [qx, qy] = P(q.x, q.z);
    const a = Math.atan2(qy - sy, qx - sx);
    ctx.fillStyle = 'rgba(255,209,43,0.25)';
    ctx.beginPath(); ctx.arc(sx, sy, 11 * dpr, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#ffd12b'; ctx.strokeStyle = '#111'; ctx.lineWidth = 1.5 * dpr;
    ctx.beginPath(); ctx.arc(sx, sy, 5.5 * dpr, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.save(); ctx.translate(sx, sy); ctx.rotate(a);
    ctx.beginPath(); ctx.moveTo(18 * dpr, 0); ctx.lineTo(10 * dpr, -5 * dpr); ctx.lineTo(10 * dpr, 5 * dpr); ctx.closePath(); ctx.fill();
    ctx.restore();
    ctx.fillStyle = 'rgba(255,255,255,0.5)';
    ctx.font = `700 ${10 * dpr}px -apple-system, sans-serif`;
    ctx.fillText('PARIS', W / 2 - 15 * dpr, H / 2 + 4 * dpr);
  }

  refreshMenu() {
    const d = this.prog.data;
    $('menu-coins').textContent = fmtInt(d.coins);
    $('menu-records').innerHTML =
      `<div class="rec best"><small>Record</small><b>${fmtInt(d.bestScore)}</b></div>` +
      `<div class="rec"><small>Distance max</small><b>${fmtKm(d.bestDistance)}</b></div>` +
      `<div class="rec"><small>Tours bouclés</small><b>${d.totalLaps}</b></div>`;
    $('tile-car').textContent = CATALOG[d.selected]?.name || '';
    const ch = d.challenges?.list || [];
    $('tile-defis').textContent = `${ch.filter((c) => c.done).length}/${ch.length} réussis aujourd’hui`;
    { const l = this.records.total(Records.score(this.prog.ville, d.settings.traffic ?? 1))[0]; $('tile-records').textContent = l ? `${fmtInt(l.v)} · ${l.n}` : 'Score et chrono'; }
    this.refreshSetup();
    const standalone = window.matchMedia('(display-mode: standalone)').matches || navigator.standalone;
    $('menu-hint').style.display = standalone ? 'none' : '';
  }

  // ---------- v95 : contre-la-montre, records, joueurs ----------
  initRecords(tilt) {
    const clic = (id, f) => { $(id).onclick = () => { this.audio.click(); f(); }; };
    clic('m-chrono', () => this.show('chrono')); clic('m-records', () => this.show('records')); clic('ch-back', () => this.show('menu')); clic('rc-back', () => this.show('menu'));
    clic('ch-go', () => { if (this.chrono.opt.ref === 'ami' && !this.chrono.defi) { $('ch-lien').focus(); return; } tilt(); this.emit('chrono'); });
    clic('rc-vider', () => { this.records.nouvelleSession(); this.refreshRecords(); });
    for (const q of ['ch-dist', 'rc-dist']) $(q).innerHTML = DISTANCES.map(([k, n]) => `<button data-k="${k}">${n}</button>`).join('');
    const groupe = (id, cle, f) => { for (const b of $(id).children) b.onclick = () => { this.audio.click(); f(b.dataset[cle]); }; };
    groupe('ch-dist', 'k', (k) => { this.chrono.opt.dist = k; this.refreshChrono(); }); groupe('ch-ref', 'r', (k) => { this.chrono.opt.ref = k; this.refreshChrono(); });
    groupe('rc-type', 't', (k) => { this.vueRec.type = k; this.refreshRecords(); }); groupe('rc-duree', 'd', (k) => { this.vueRec.duree = k; this.refreshRecords(); }); groupe('rc-dist', 'k', (k) => { this.vueRec.dist = k; this.refreshRecords(); });
    $('ch-lien').oninput = (e) => { const d = lireDefi(e.target.value); if (d) { e.target.value = ''; e.target.blur(); this.recevoirDefi(d); } else if (e.target.value.length > 20) $('ch-ami-txt').textContent = 'Ce lien n’est pas un défi Périph’Rush.'; };
  }
  recevoirDefi(d) {
    if (d.ville !== this.prog.ville) { this.prog.data.settings.ville = d.ville; this.prog.save(); const u = new URL(lienDefi({ ...d, nom: d.nom })); location.href = u.href; if (u.pathname === location.pathname && u.search === location.search) location.reload(); return; }
    this.chrono.defi = d; this.chrono.opt.ref = 'ami'; this.show('chrono');
  }
  tableau(l, chrono, moi = null) { return l.length ? `<ol>${l.map((e, i) => `<li class="${moi != null && Math.abs(e.v - moi) < .06 ? 'moi' : ''}"><i>${i + 1}</i><b>${ech(e.n)}</b><small>${ech(CATALOG[e.c]?.name || '')}</small><span>${chrono ? fmtT(e.v) : fmtInt(e.v)}</span></li>`).join('')}</ol>` : '<p class="vide">Personne pour l’instant : à toi de jouer.</p>'; }
  ligneRang(tb) { const s = this.records.session(tb.id), q = tb.total === 0 ? '🏆 Nouveau record all time<br>' : tb.total > 0 ? `🏆 ${tb.total + 1}<sup>e</sup> meilleur score all time<br>` : ''; return q + (s.length > 1 ? `Session : ${tb.session + 1}<sup>${tb.session ? 'e' : 'er'}</sup> sur ${s.length}, en tête ${ech(s[0].n)} avec ${fmtInt(s[0].v)}<br>` : ''); }
  choixJoueur() { const r = this.records; return r.s.joueurs.length > 1 ? `<div class="joueurs"><em>Prochain joueur</em>${r.s.joueurs.map((n) => `<button data-j="${ech(n)}" class="${n === r.joueur ? 'sel' : ''}">${ech(n)}</button>`).join('')}</div>` : ''; }
  brancherJoueurs(el, suite) { const l = el.querySelectorAll('button[data-j]'); for (const b of l) b.onclick = () => { this.audio.click(); this.records.choisir(b.dataset.j); for (const q of l) q.classList.toggle('sel', q === b); suite?.(); }; }
  poserJoueurs(id, suite) {
    const r = this.records, el = $(id); el.innerHTML = r.s.joueurs.map((n) => `<button data-j="${ech(n)}" class="${n === r.joueur ? 'sel' : ''}">${ech(n)}</button>`).join('') + (r.s.joueurs.length < 8 ? '<input type="text" maxlength="14" placeholder="+ Ajouter" autocomplete="off" spellcheck="false">' : '');
    this.brancherJoueurs(el, suite); const i = el.querySelector('input'); if (i) i.onchange = () => { if (!i.value.trim()) return; if (r.s.joueurs.length === 1 && r.s.joueurs[0] === 'Moi' && !Object.keys(r.s.t).length) r.s.joueurs = []; r.choisir(i.value); this.poserJoueurs(id, suite); suite?.(); };
  }
  refreshChrono() {
    const C = this.chrono, c = C.course(), ami = C.opt.ref === 'ami', D = ami && C.defi, r = C.reference(c), lv = ['fluide', 'chargé', 'heure de pointe', 'dense'][c.lv];
    for (const b of $('ch-dist').children) { b.classList.toggle('sel', b.dataset.k === c.dist); b.disabled = !!D; } for (const b of $('ch-ref').children) b.classList.toggle('sel', b.dataset.r === C.opt.ref);
    $('ch-course').textContent = `${c.depart} · trafic ${lv}`; $('ch-ref-txt').textContent = r ? `À battre : ${fmtT(r.v)} (${r.n})` : ami ? 'Aucun défi reçu' : 'Aucun temps à battre';
    $('ch-ami').classList.toggle('hidden', !ami); $('ch-ami-txt').textContent = D ? `${D.nom} te défie : ${fmtT(D.t)}. Départ, distance et trafic sont ceux de sa course.` : 'Ouvre le lien reçu, ou colle-le ici. Pour défier quelqu’un, finis une course puis touche « Défier un ami ».';
    $('ch-go').classList.toggle('inactif', ami && !D); $('ch-tab-nom').textContent = C.opt.ref === 'session' ? 'CETTE SESSION' : 'ALL TIME'; $('ch-tab').innerHTML = this.tableau((C.opt.ref === 'session' ? this.records.session(c.id) : this.records.total(c.id)).slice(0, 6), true); this.poserJoueurs('ch-joueurs');
  }
  refreshRecords() {
    const v = this.vueRec, lv = this.prog.data.settings.traffic ?? 1, ch = v.type === 'chrono', c = { ...this.chrono.course(), depart: this.starts[this.startIndex()].name }, id = ch ? Records.chrono(this.prog.ville, v.dist, lv, c.depart) : Records.score(this.prog.ville, lv), nlv = ['fluide', 'chargé', 'pointe', 'dense'][lv];
    for (const [q, k, s] of [['rc-type', 't', v.type], ['rc-duree', 'd', v.duree], ['rc-dist', 'k', v.dist]]) for (const b of $(q).children) b.classList.toggle('sel', b.dataset[k] === s);
    $('rc-dist').classList.toggle('hidden', !ch); $('rc-nom').textContent = `${this.prog.ville === 'lyon' ? 'LYON' : 'PARIS'} · ${nlv.toUpperCase()}${ch ? ` · ${c.depart.toUpperCase()}` : ''}`;
    $('rc-tab').innerHTML = this.tableau(v.duree === 'session' ? this.records.session(id).slice(0, 10) : this.records.total(id), ch); this.poserJoueurs('rc-joueurs');
  }
  async partagerDefi() {
    const d = this.chrono.dernier; if (!d) return; const url = lienDefi(d), text = `Je te défie sur Périph’Rush : ${fmtT(d.t)} au départ de ${d.depart}. Fais mieux !`, b = $('go-defi');
    try { if (navigator.share) { await navigator.share({ title: 'Périph’Rush', text, url }); return; } } catch (e) { if (e?.name === 'AbortError') return; }
    try { await navigator.clipboard.writeText(`${text} ${url}`); if (b) b.textContent = '✔ LIEN COPIÉ'; } catch (e) { if (b) { const i = document.createElement('input'); i.value = url; i.readOnly = true; i.className = 'lien'; b.replaceWith(i); i.select(); } }
  }

  // v94 : liste des missions
  refreshMissions() {
    const d = this.prog.data, l = $('missions-liste'), tot = Object.values(d.missions || {}).reduce((a, f) => a + (f.etoiles || 0), 0); l.innerHTML = '';
    $('mi-grade').textContent = `${gradeDe(tot)} · ${tot} ★`;
    for (const m of MISSIONS) {
      const f = d.missions?.[`${this.prog.ville}:${m.id}`] || { etoiles: 0 }, b = document.createElement('button'); b.className = 'mission';
      b.innerHTML = `<i>${m.icone}</i><span><b>${m.nom}</b><small>${m.texte}</small></span><em><u>${[1, 2, 3].map((k) => `<s class="${k <= f.etoiles ? 'on' : ''}">★</s>`).join('')}</u>jusqu’à ${fmtInt(Math.round(m.base * 2.1 * [1, 1.15, 1.6, 1.35][d.settings.traffic ?? 1] / 10) * 10)} 🪙</em>`;
      b.onclick = () => this.lancerMission(m.id); l.appendChild(b);
    }
  }

  refreshDefis() {
    const d = this.prog.data;
    const list = $('defis-list');
    list.innerHTML = '';
    for (const ch of d.challenges.list) {
      const div = document.createElement('div');
      div.className = 'defi' + (ch.done ? ' done' : '');
      const prog = ch.done ? '✔' : `${Math.min(ch.progress, ch.goal).toFixed(ch.id === 'dist' ? 1 : 0)}/${ch.goal}`;
      div.innerHTML = `<span>${this.prog.challengeLabel(ch)}<br><small style="opacity:.6">${prog}</small></span>
        <span class="reward">+${ch.reward} 🪙</span>`;
      list.appendChild(div);
    }
    $('stats-globales').innerHTML =
      `<div class="defi"><span>Manches jouées</span><b>${d.runs}</b></div>` +
      `<div class="defi"><span>Kilométrage total</span><b>${d.totalKm.toFixed(1)} km</b></div>` +
      `<div class="defi"><span>Tours du périph cumulés</span><b>${d.totalLaps}</b></div>` +
      `<div class="defi"><span>Meilleur combo</span><b>×${d.bestCombo}</b></div>`;
  }

  refreshReglages() {
    const s = this.prog.data.settings;
    $('set-audio').checked = s.audio;
    $('set-haptics').checked = s.haptics;
    $('set-auto').checked = s.autoThrottle;
    $('set-sens').value = s.sensitivity;
    $('set-quality').value = s.quality;
    $('set-render').value = s.render || 'cine';
    $('set-traffic').value = String(s.traffic ?? 1);
    $('set-weather').value = s.weather || 'auto';
    $('set-hour').value = s.startHour || 'auto';
    $('set-camera').value = s.camera || 'chase';
    $('set-radio').value = UI.radioKey(s.radio);
    $('set-mirror').checked = !!s.mirror;
    $('set-gauges').checked = s.gauges !== false;
    $('set-radars').checked = s.radars !== false;
    $('set-jumelles').checked = s.jumelles !== false;
    $('set-steer').value = s.steerMode || 'boutons';
  }

  // ---------- garage -------------------------------------------------------------
  refreshGarage() {
    const id = PLAYER_IDS[this.garageIndex];
    const m = CATALOG[id];
    const st = this.prog.carState(id);
    $('g-coins').textContent = `🪙 ${fmtInt(this.prog.data.coins)}`;
    $('g-name').textContent = m.name;
    $('st-vmax').style.width = `${clamp((m.perf.vmax - 130) / 120, 0.08, 1) * 100}%`;
    $('st-acc').style.width = `${m.perf.acc * 100}%`;
    $('st-man').style.width = `${m.perf.man * 100}%`;
    $('st-frein').style.width = `${m.perf.frein * 100}%`;
    // pastilles couleurs
    const cols = $('g-colors');
    cols.innerHTML = '';
    const saved = this.prog.data.colors[id] ?? 0;
    this.garageColor = Math.min(this.garageColor, m.cols.length + (m.deco ? 1 : 0) - 1);
    // v91 : habillage d'origine en premier (pastille bicolore), puis les peintures unies
    [...(m.deco ? [m.deco] : []), ...m.cols].forEach((c, i) => {
      const dot = document.createElement('button'), bi = Array.isArray(c);
      dot.className = 'color-dot' + (bi ? ' liv' : '') + (i === (st.owned ? this.garageColor : saved) ? ' sel' : '');
      dot.style.background = bi ? `linear-gradient(135deg, ${c[0]} 50%, ${c[1]} 50%)` : '#' + c.toString(16).padStart(6, '0');
      if (bi) { dot.title = 'Habillage'; dot.setAttribute('aria-label', 'Habillage'); }
      dot.onclick = () => { this.garageColor = i; this.emit('garageColor', id, i); this.refreshGarage(); };
      cols.appendChild(dot);
    });
    const action = $('g-action');
    if (st.owned) {
      const isSel = this.prog.data.selected === id;
      $('g-status').textContent = isSel ? 'Sélectionnée' : '';
      action.textContent = isSel ? '✔ SÉLECTIONNÉE' : 'CHOISIR';
      action.disabled = false;
    } else if (st.canBuy) {
      $('g-status').textContent = `Prix : ${fmtInt(st.price)} 🪙`;
      action.textContent = `ACHETER · ${fmtInt(st.price)} 🪙`;
      action.disabled = false;
    } else {
      $('g-status').textContent = `🔒 ${st.lockText}`;
      action.textContent = 'VERROUILLÉE';
      action.disabled = true;
    }
  }

  garageMove(dir) {
    this.garageIndex = (this.garageIndex + dir + PLAYER_IDS.length) % PLAYER_IDS.length;
    const id = PLAYER_IDS[this.garageIndex];
    this.garageColor = this.prog.data.colors[id] ?? 0;
    this.emit('garageCar', id, this.garageColor);
    this.refreshGarage();
  }

  garageAction() {
    const id = PLAYER_IDS[this.garageIndex];
    const st = this.prog.carState(id);
    if (st.owned) {
      this.prog.select(id, this.garageColor);
      this.audio.coin();
    } else if (st.canBuy && this.prog.buy(id)) {
      this.audio.coin();
      this.prog.select(id, this.garageColor);
    }
    this.refreshGarage();
  }

  currentGarageCar() { return PLAYER_IDS[this.garageIndex]; }

  // ---------- fin de partie ---------------------------------------------------------
  showGameOver(result, severity, damageText, extras, customTitle = null) {
    const title = $('go-title');
    title.textContent = customTitle || (severity < 0.35 ? 'ACCROCHAGE !' : severity < 0.7 ? 'ACCIDENT !' : 'GROS ACCIDENT !');
    title.classList.toggle('small-hit', severity < 0.35);
    $('go-damage').textContent = damageText;
    $('go-score').textContent = fmtInt(result.points);
    $('go-dist').textContent = fmtKm(result.distance);
    $('go-laps').textContent = result.laps;
    $('go-near').textContent = result.nearMisses;
    $('go-combo').textContent = '×' + result.bestCombo;
    $('go-coins').textContent = '+' + fmtInt(result.coins);
    let extra = '';
    for (const r of extras.rewards) extra += `🏁 Défi réussi : ${r.label} (+${r.reward} 🪙)<br>`;
    for (const id of extras.unlocked) extra += `🔓 Nouveau véhicule débloqué : ${CATALOG[id].name} !<br>`;
    const mi = result.mission, co = result.chrono, tb = result.tableau;   // v94, v95
    if (mi) { extra = `<div class="go-etoiles">${[1, 2, 3].map((k) => `<span class="${k <= mi.etoiles ? 'on' : ''}">★</span>`).join('')}</div>` + (mi.ok ? `Prime : +${fmtInt(mi.gain)} 🪙<br>` : '') + (mi.grade ? `🎖 Nouveau grade : ${mi.grade}<br>` : '') + extra; }
    if (tb) extra += this.ligneRang(tb) + this.choixJoueur();
    if (co?.ok) extra = this.tableau(this.records.session(co.id).slice(0, 4), true, co.t) + this.choixJoueur() + '<button class="btn small" id="go-defi">📨 DÉFIER UN AMI</button>' + extra;
    $('gameover').classList.toggle('en-mission', !!mi || !!co); $('gameover').classList.toggle('en-chrono', !!co?.ok);
    title.classList.toggle('gagne', !!mi?.ok || !!(co?.ok && co.gagne)); $('go-retry').textContent = mi && !mi.ok ? 'RÉESSAYER' : 'REJOUER'; $('go-garage').textContent = mi ? 'MISSIONS' : co ? 'CHRONO' : 'GARAGE';
    $('go-garage').onclick = () => { this.audio.click(); if (mi) { this.emit('quitToMenu'); this.show('missions'); } else if (co) { this.emit('quitToMenu'); this.show('chrono'); } else this.emit('garage'); };
    $('go-extra').innerHTML = extra; this.brancherJoueurs($('go-extra')); if (co?.ok) $('go-defi').onclick = () => { this.audio.click(); this.partagerDefi(); };
    // v26 : bilan de conduite
    const st = result.stats;
    if (st) {
      const mm = Math.floor(st.time / 60), ss = Math.floor(st.time % 60);
      const sig = st.laneCh ? Math.round((st.signalled / st.laneCh) * 100) : 100;
      const cells = [
        ['Temps au volant', `${mm} min ${String(ss).padStart(2, '0')}`],
        ['Vitesse moyenne', `${Math.round(st.avg)} km/h`],
        ['Vitesse maxi', `${Math.round(st.max)} km/h`],
        ['Dépassements', fmtInt(st.overtakes)],
        ['Radars passés sans flash', `${st.radars[0]} / ${st.radars[1]}`],
        ['Clignotant mis', `${sig} % (${st.signalled}/${st.laneCh})`],
      ];
      if (st.cutIns) cells.push(['Queues-de-poisson', String(st.cutIns)]);
      $('go-stats').innerHTML = '<div class="go-stats-t">BILAN DE CONDUITE</div>' + cells.map(([k, v]) => `<div class="go-stat"><span>${k}</span><b>${v}</b></div>`).join('');
    } else $('go-stats').innerHTML = '';
    this.show('gameover');
  }

  loading(pct, txt) {
    $('loading-fill').style.width = `${25 + pct * 0.75}%`;   // les 25 premiers % : téléchargement (index.html)
    if (txt) $('loading-txt').textContent = txt;
    if (pct >= 100) $('loading').style.display = 'none';
  }

  haptic(pattern) {
    if (this.prog.data.settings.haptics && navigator.vibrate) navigator.vibrate(pattern);
  }

  flashCrack(severity) {
    if (severity > 0.45) {
      $('crack').classList.remove('hidden');
      setTimeout(() => $('crack').classList.add('hidden'), 2400);
    }
    const f = $('flash');
    f.classList.remove('hidden');
    f.classList.add('on');
    requestAnimationFrame(() => requestAnimationFrame(() => f.classList.remove('on')));
    setTimeout(() => f.classList.add('hidden'), 600);
  }
}

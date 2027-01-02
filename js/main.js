// ============================================================
// Périph' Rush — point d'entrée
// Boot Three.js, machine à états (menu / garage / course / pause /
// fin), showroom garage, qualité adaptative 60 FPS, PWA.
// ============================================================

import * as THREE0 from '../vendor/three.module.min.js';
import { cineThree, CineEnv, CinePipeline, CoverMap, CU } from './cine.js';
import { CFG } from './config.js';
import { rng } from './utils.js';
import { Track } from './track.js';
import { PlatePool, plaquesLyon } from './plates.js';
import { Mirror } from './mirror.js';
import { Fleet } from './fleet.js';
import { VehicleFactory, CATALOG, PARC, PLAYER_IDS, teinte, tirageParc, tirageUtil, UTIL, ajouterModeles } from './vehicles.js';
import { CATALOGUE86, IDS86 } from './lyon-secours.js';
import { lireDefi } from './records.js';
import { World } from './world.js';
import { LyonTrack } from './lyon-track.js';
import { LyonWorld } from './lyon-world.js';
import { Peage } from './lyon-peage.js';
import { outilsLyon, texLyon, boucleLyon } from './lyon-boot.js';
import { Quai } from './lyon-quai.js';
import { loadSignFont } from './signs.js';
import { Livrees } from './livrees.js';
import { Ambience } from './weather.js';
import { loadReal } from './real.js';
import { Traffic, parcEnCirculation, parcLyon } from './traffic.js';
import { Events } from './events.js';
import { Player } from './player.js';
import { Score } from './score.js';
import { Progression } from './progression.js';
import { GameAudio } from './audio.js';
import { UI } from './hud.js';
import { Game } from './game.js';

const canvas = document.getElementById('gl');

// ---------- boot asynchrone avec barre de progression ----------
// v36 : si les deux derniers chargements n'ont pas abouti (page fermée par le téléphone, faute de mémoire),
// on passe en textures allégées pour cette version ; le compteur est remis à zéro dès que le jeu tourne.
const BOOT = 'periph-boot', LIGHT = 'periph-light', VER = '?v=' + window.PERIPH_V;
const store = { get: (k) => { try { return localStorage.getItem(k); } catch (e) { return null; } }, set: (k, v) => { try { if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, v); } catch (e) { /* stockage indisponible */ } } };
async function boot() {
  const fails = +(store.get(BOOT) || 0); store.set(BOOT, String(fails + 1));
  // v42 : rendu « Cinéma » (réglages) ; deux démarrages avortés de suite → retour automatique au rendu « Classique »
  const urlR = new URLSearchParams(location.search).get('rendu'), CINE_OFF = 'periph-cine-off';
  let wantCine = !/^classi/.test(urlR || '');
  if (wantCine && !urlR) { try { wantCine = (JSON.parse(localStorage.getItem('periph-rush-save-v1') || '{}').settings || {}).render !== 'classic'; } catch (e) { /* réglages illisibles */ } }
  if (fails >= 2 && wantCine && store.get(CINE_OFF) !== VER) { store.set(CINE_OFF, VER); store.set(BOOT, '1'); } else if (fails >= 2) store.set(LIGHT, VER);
  if (store.get(CINE_OFF) === VER && !urlR) wantCine = false;
  if (wantCine) { try { const g = document.createElement('canvas').getContext('webgl2'); wantCine = !!g && CinePipeline.supported(g); g?.getExtension('WEBGL_lose_context')?.loseContext(); } catch (e) { wantCine = false; } }
  const cineEnv = wantCine ? new CineEnv(THREE0) : null;
  if (cineEnv) { try { await cineEnv.load(); cineEnv.CU = CU; } catch (e) { console.warn('Rendu cinéma indisponible', e); wantCine = false; } }
  const cine = wantCine, THREE = cine ? cineThree(THREE0) : THREE0;
  const light = store.get(LIGHT) === VER;
  addEventListener('pagehide', () => store.set(BOOT, null));   // fermeture volontaire : ce n'est pas un échec
  const prog = new Progression();
  const audio = new GameAudio();
  const ui = new UI(prog, audio);
  // setTimeout (pas rAF : jamais déclenché si l'onglet charge en arrière-plan)
  const step = (pct, txt) => new Promise((r) => { ui.loading(pct, txt); setTimeout(r, 16); });

  await step(5, 'Allumage des moteurs…');
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: !cine, powerPreference: 'high-performance' });
  // dimensions de secours si la fenêtre démarre repliée/cachée
  const W0 = innerWidth || 390, H0 = innerHeight || 844;
  renderer.setSize(W0, H0);
  renderer.setPixelRatio(Math.min(devicePixelRatio, CFG.PIXEL_RATIO_MAX));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(CFG.FOV_BASE, W0 / H0, 0.3, 4200);

  // environnement de réflexion (studio simple) pour les carrosseries
  await step(12, 'Polissage des carrosseries…');
  {
    // studio d'environnement : ciel dégradé + longues bandes lumineuses
    // (donne aux carrosseries les reflets étirés d'un HDRI automobile)
    const pmrem = new THREE.PMREMGenerator(renderer);
    const env = new THREE.Scene();
    env.background = new THREE.Color(0x2e3944);
    const dome = new THREE.Mesh(new THREE.SphereGeometry(40, 16, 10),
      new THREE.MeshBasicMaterial({ color: 0x9fb6cc, side: THREE.BackSide }));
    env.add(dome);
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(80, 80).rotateX(-Math.PI / 2),
      new THREE.MeshBasicMaterial({ color: 0x22282e }));
    ground.position.y = -1;
    env.add(ground);
    for (const [y, z, c2, w] of [[10, -16, 0xffffff, 34], [7, 16, 0xdfe8f2, 30], [13, 0, 0xfff1d8, 20]]) {
      const strip = new THREE.Mesh(new THREE.PlaneGeometry(w, 2.2), new THREE.MeshBasicMaterial({ color: c2 }));
      strip.position.set(0, y, z);
      strip.lookAt(0, 0, 0);
      env.add(strip);
    }
    scene.environment = pmrem.fromScene(env, 0.05).texture;
    pmrem.dispose();
  }

  const LYON = prog.ville === 'lyon';
  await step(22, 'Tracé du périphérique…');
  const track = LYON ? new LyonTrack() : new Track();

  await step(30, 'Immatriculations préfecture…');
  if (LYON) plaquesLyon();
  const plates = new PlatePool(THREE, rng(777));
  if (LYON) ajouterModeles(CATALOGUE86);
  const factory = new VehicleFactory(THREE, plates);
  ui.on('plaque', (p) => factory.setPlaque(p.ar, p.av, p.texte, p.mo)); ui.poserPlaque();   // v57

  await step(36, 'Chargement des voitures…');
  // flotte au design original (Blender) : voiture du joueur en haute définition + modèles du trafic
  {
    const { GLTFLoader } = await import('../vendor/GLTFLoader.js');
    // v45 : modèles neufs (tools/cars) ; les autres restent dans assets/fleet
    const V55 = new Set(['azur', 'garance', 'onyx', 'tornade', 'foudre', 'basalte', 'lumiere', 'vauban', 'eclipse', 'kyoto', 'montana', 'mirage', 'zephyr', 'alize', ...PARC]);   // v55 : tools/cars/moderne.py
    const V45 = new Set(['lutece', 'mistral', 'aurore', 'concorde', 'riviera', 'atlas', 'odyssee', 'furia', 'taxi', 'auto_ecole', 'tramontane', 'meridien', 'police_pn', 'smur_vl', 'crs_van', 'samu_umh', 'patrol_van',
      'taxi_b', 'vtc', 'bus', 'bus_noct', 'semi', 'semi_frigo', 'semi_cit', 'semi_pv', 'convoi', 'depanneuse', 'municipal', 'pompiers', 'laveuse', 'm_maxi', 'm_scoot', 'm_road', 'm_trail', 'm_livreur', 'm_police']);
    const V57 = new Set(['lutece', 'mistral', 'aurore', 'concorde', 'riviera', 'atlas', 'odyssee', 'furia', 'tramontane', 'meridien', 'taxi', 'taxi_b', 'vtc', 'auto_ecole', 'police_pn', 'smur_vl']);   // v57 : trafic refait (tools/cars/moderne.py)
    const V58 = new Set(['semi_frigo']);   // v58 : camion à livrée
    const V91 = new Set([...UTIL, 'semi_basse']);   // v91 : utilitaires et semi d'après photos (tools/cars/fourgons.py)
    const dirOf = (f) => IDS86.includes(f.replace(/_(far|ufar)$/, '')) ? 'assets/cars86/' : V91.has(f.replace(/_(hi|far|ufar)$/, '')) ? 'assets/cars91/' : V58.has(f.replace(/_(hi|far|ufar)$/, '')) ? 'assets/cars58/' : V57.has(f.replace(/_(hi|far|ufar)$/, '')) ? 'assets/cars57/' : (V55.has(f.replace(/_(hi|far|ufar)$/, '')) ? 'assets/cars56/' : V45.has(f.replace(/_(hi|far|ufar)$/, '')) ? 'assets/cars45/' : 'assets/fleet/');
    // v65 : parc français, un tirage par partie (8 modèles sur téléphone, 14 sur ordinateur) ; les autres n'ont que leur silhouette, en attendant la version détaillée au garage
    const parcVu = tirageParc(matchMedia('(pointer: coarse)').matches ? 8 : 14);
    const utils = tirageUtil(matchMedia('(pointer: coarse)').matches ? 7 : UTIL.length);
    const FLEET = [...UTIL.map((id) => utils.includes(id) ? [id] : [id, id + '_ufar']), ...PARC.map((id) => parcVu.includes(id) ? [id] : [id, id + '_ufar']), ['lutece', 'lutece_hi'], ['lutece_t', 'lutece'], ['mistral'], ['aurore'], ['concorde'], ['taxi'], ['riviera'], ['atlas'], ['odyssee'], ['furia'], ['tramontane'], ['meridien'], 
      ['azur', 'azur_far'], ['garance', 'garance_far'], ['onyx', 'onyx_far'], ['tornade', 'tornade_far'], ['foudre', 'foudre_far'], ['basalte', 'basalte_far'], ['lumiere', 'lumiere_far'], ['vauban', 'vauban_far'], ['eclipse', 'eclipse_far'], ['kyoto', 'kyoto_far'], ['montana', 'montana_far'], ['mirage', 'mirage_far'], ['zephyr', 'zephyr_far'], ['alize', 'alize_far'],   // v54 : version légère en attendant _hi
      ['m_maxi'], ['m_scoot'], ['m_road'], ['m_trail'], ['m_livreur'], ['police_pn'], ['crs_van'], ['w_heavy'], ['m_police'], ['patrol_van'],
      ['smur_vl'], ['samu_umh'], ['auto_ecole'], 
      ['taxi_b'], ['vtc'], ['bus'], ['bus_noct'], ['semi_basse'], ['semi_frigo'], ['semi_cit'], ['semi_pv'], ['convoi'], ['depanneuse'], ['municipal'], ['pompiers'], ['laveuse'], ...(LYON ? IDS86.map((id) => [id]) : [])];
    factory.livrees = new Livrees(THREE);
    const feux = fetch('assets/cars58/feux.json').then((r) => r.json()).then((j) => { factory.feux = j; }, (e) => console.warn('optiques', e));
    await Promise.all(FLEET.map(async ([id, file]) => {
      try { await factory.loadGLB(id, `${dirOf(file || id)}${file || id}.glb`, GLTFLoader); }
      catch (e) { console.warn('GLB ' + id + ' indisponible — repli procédural', e); }
    }));
    parcEnCirculation(parcVu.filter((id) => factory.glb?.has(id))); if (LYON) parcLyon();
    await feux; await factory.livrees.pret;
    // LOD lointains (≈ 1/3 des triangles) pour le trafic dense
    const FAR = [...utils, 'lutece', 'mistral', 'aurore', 'concorde', 'taxi', 'riviera', 'atlas', 'odyssee', 'furia', 'tramontane', 'meridien', 'm_maxi', 'm_scoot', 'm_road', 'm_trail', 'm_livreur', 'police_pn', 'crs_van', 'm_police', 'patrol_van',
      'smur_vl', 'samu_umh', 'auto_ecole', ...parcVu,
      'taxi_b', 'vtc', 'bus', 'bus_noct', 'semi_basse', 'semi_frigo', 'semi_cit', 'semi_pv', 'convoi', 'depanneuse', 'municipal', 'pompiers', 'laveuse', ...(LYON ? IDS86 : [])];
    // la variante « lutece_t » du trafic partage les LOD de la Lutèce
    for (const [id, file] of [['lutece_t_far', 'lutece_far'], ['lutece_t_ufar', 'lutece_ufar']]) {
      try { await factory.loadGLB(id, `${dirOf(file)}${file}.glb`, GLTFLoader); } catch (e) { console.warn('LOD ' + id, e); }
    }
    await Promise.all(FAR.map(async (id) => {
      try { await factory.loadGLB(id + '_far', `${dirOf(id)}${id}_far.glb`, GLTFLoader); }
      catch (e) { console.warn('LOD lointain ' + id + ' indisponible', e); }
      try { await factory.loadGLB(id + '_ufar', `${dirOf(id)}${id}_ufar.glb`, GLTFLoader); }
      catch (e) { console.warn('LOD très lointain ' + id + ' indisponible', e); }
    }));
  }

  await step(40, 'Assemblage des véhicules…');
  // pré-chauffe des géométries des modèles courants (évite les à-coups en jeu)
  const warm = Object.keys(CATALOG);
  for (let i = 0; i < warm.length; i++) {
    factory.geometry(warm[i]);
    factory.farGeometry(warm[i]); factory.farGeometry(warm[i], '_ufar');
    if (i % 8 === 7) await step(40 + (i / warm.length) * 20, 'Assemblage des véhicules…');
  }

  await step(62, 'Béton, bitume et panneaux…');
  await loadSignFont();
  let realTex = null;
  // v41 : jamais de décor appauvri en silence — l'état des textures s'affiche (utile sur une capture d'écran)
  const texNote = (m) => { let e = document.getElementById('tex-note'); if (!m) { if (e) e.remove(); return; } if (!e) { e = document.createElement('div'); e.id = 'tex-note'; e.style.cssText = 'position:fixed;left:50%;bottom:4px;transform:translateX(-50%);z-index:99;font:11px sans-serif;color:#fff;background:rgba(150,30,20,.85);padding:4px 8px;border-radius:6px;pointer-events:none;max-width:90vw'; document.body.appendChild(e); } e.textContent = m + ' · v' + window.PERIPH_V; };
  try { realTex = LYON ? await texLyon(THREE) : await loadReal(THREE, renderer, light); } catch (e) { console.warn('Textures réalistes indisponibles', e); texNote('Textures non chargées : ' + (e && e.message || e)); }
  const world = LYON ? new LyonWorld(THREE, scene, track, realTex, await outilsLyon(THREE0, renderer)) : new World(THREE, scene, track, realTex);
  const ambience = new Ambience(THREE, scene, camera);
  world.amb = ambience;
  ambience.register(world.ambienceHooks());
  ambience.register({ renderer, realTex, realMat: world.real && world.real.mat, ...(cine ? { cineEnv } : {}) });
  if (realTex) {   // v41 : le téléphone peut reprendre la mémoire graphique (veille, autre application) → tout renvoyer
    let losses = 0;
    const after = (p) => p.then((ok) => { texNote(ok ? '' : 'Textures absentes : ' + realTex.st.err); });
    canvas.addEventListener('webglcontextrestored', () => { if (++losses > 1) realTex.st.light = true; setTimeout(() => { ambience.refreshEnv(true); after(realTex.ensure()); }, 0); });
    document.addEventListener('visibilitychange', () => { if (!document.hidden) setTimeout(() => after(realTex.verify()), 400); });
  }

  const fleet = new Fleet(THREE, scene, factory, plates);
  const traffic = new Traffic(THREE, scene, track, factory, fleet);
  const quai = LYON ? new Quai(track, fleet, traffic) : null;
  const events = new Events(THREE, scene, track, factory, world);
  const player = new Player(THREE, scene, track, factory);
  player.input = ui.input;
  const score = new Score();
  const game = new Game({ THREE, scene, track, world, traffic, events, player, ambience, score, ui, audio });

  // v42 : chaîne « cinéma »
  const pipe = cine ? new CinePipeline(THREE0, renderer) : null;
  let studioEnv = null, bakeStudio0 = null;
  if (cine) {
    world.mats.road.cineKind = 'road';
    if (world.real) { world.real.mat.cineKind = 'surf'; world.real.mat.cineWin = !LYON; if (world.mats.sol) world.mats.sol.cineKind = 'surf'; world.real.leafMat.cineLite = true; }
    for (const k of ['canopy', 'trunk']) if (world.mats[k]) world.mats[k].cineLite = true;
    // sources lumineuses : au-delà du blanc, pour que l'exposition et le halo réagissent comme une caméra
    const L = fleet.L, hot = (m, k) => { if (m?.color && !m._hot) { m._hot = 1; m.color.multiplyScalar(k); } };
    for (const [k, v] of [['brake', 5], ['blink', 6], ['blue', 7], ['orange', 6], ['flashF', 6], ['taxiG', 3], ['taxiR', 3], ['streakR', 1.6], ['streakF', 1.6]]) hot(L[k]?.mesh.material, v);
    hot(events.arrowOn, 4); hot(events.blueMat, 6);
    const bakeStudio = () => { const pm = new THREE0.PMREMGenerator(renderer), back = cineEnv.studio(); studioEnv = pm.fromScene(cineEnv.scene, 0, .5, 120).texture; back(); pm.dispose(); };
    bakeStudio0 = bakeStudio;
  }
  const cover = cine ? new CoverMap(THREE0, renderer) : null, coverMats = new Set(cine ? [world.mats.struct, world.mats.concrete, world.mats.road, LYON ? null : world.real?.mat, world.mats.mur].filter(Boolean) : []), dirV = new THREE0.Vector3();
  const boxes = [], pbox = { m: null, key: {} };
  function present(sc, cam, extra = {}) {
    if (!pipe) { renderer.render(sc, cam); return; }
    boxes.length = 0;
    const c = ambience.cur;
    if (sc === scene) {
      cam.getWorldDirection(dirV); { const l = Math.hypot(dirV.x, dirV.z) || 1; cover.update(scene, world.chunks, coverMats, cam.position.x, cam.position.z, dirV.x / l, dirV.z / l); }
      const g = player.bundle.group, u = player.bundle.ud; g.updateWorldMatrix(true, false); if (g.visible && u) { pbox.m = g.matrixWorld; pbox.L = u.L; pbox.W = u.W; pbox.H = u.H; boxes.push(pbox); }
      for (const h of fleet.handles) if (h.visible && h.group.position.distanceToSquared(cam.position) < 19600) { const b = h._bx || (h._bx = { m: h.group.matrix, key: {}, L: h.ud.L, W: h.ud.W, H: h.ud.H }); b.d = h.group.position.distanceToSquared(cam.position); boxes.push(b); }
      if (boxes.length > 40) { boxes.sort((a, b) => (a.d || 0) - (b.d || 0)); }
    }
    const night = c.windows || 0, el = ambience.elevation ?? 1, dusk = (1 - Math.max(0, Math.min(1, (el - .08) / .42))) * (1 - night);
    if (sc !== scene) CU.uCovP.value.x = 1e9, cover.at = null;
    pipe.render(sc, cam, sc === scene ? { key: 'route', amb: ambience, fog: sc.fog, boxes, near: game.cockpit?.active ? 1.9 : 0, dt: extra.dt, exposure: c.expo * .92, night, key2: .24 - night * .10 - dusk * .11, eMin: .62, eMax: 2.1 - dusk * .7, bloom: .045 + night * .045 + (c.rain || 0) * .02 }
      : { key: 'garage', dt: extra.dt, exposure: 1.05, eMin: .9, eMax: 1.3, bloom: .06 });
  }

  // v46 : voiture détaillée à la demande (≈ 2 Mo)
  const loadHi = async (id) => { const { GLTFLoader } = await import('../vendor/GLTFLoader.js'); return factory.loadHi(id, GLTFLoader); };
  await Promise.race([loadHi(prog.data.selected).catch(() => false), new Promise((r) => setTimeout(r, 8000))]);

  await step(78, LYON ? 'Direction la Confluence…' : 'Ouverture de la Porte Maillot…');
  ui.setTrack(track);
  {
    const set = prog.data.settings;
    const s0 = track.startFor(set.startPorte);
    traffic.level = set.traffic ?? 1;
    world.trafficLevel = traffic.level;
    player.reset(prog.data.selected, s0, prog.selectedColor(prog.data.selected));
    world.prebuild(s0);
    traffic.reset(s0);
  }
  if (LYON) { await step(84, 'Façades de Lyon…'); await Promise.race([world.attendre(track.startFor(prog.data.settings.startPorte)), new Promise((ok) => setTimeout(ok, 25000))]); boucleLyon(world, track, player, traffic, (t) => game.ui.popup(t, '')); game.peage = new Peage(THREE, scene, track, traffic, quai); }
  ambience.startDay(game.startHour(prog.data.settings), prog.data.settings.weather || 'auto');
  ambience.update(0.016, player.bundle.group.position, false);

  // ---------- garage (showroom séparé) ----------
  const garageScene = new THREE.Scene();
  garageScene.background = new THREE.Color(0x1d242f);
  garageScene.fog = new THREE.Fog(0x1d242f, 18, 42);
  {
    const hemi = new THREE.HemisphereLight(0xcdd8e6, 0x20242c, 1.0);
    const key = new THREE.DirectionalLight(0xfff2dd, 2.2);
    key.position.set(4, 7, 6);
    const rim = new THREE.DirectionalLight(0x88b4ff, 1.4);
    rim.position.set(-6, 4, -7);
    if (cine) { hemi.intensity = .75; key.intensity = 3.2; rim.intensity = 2.6; }
    // v54 : appoint doux côté calandre et côté porte, pour lire les volumes des teintes sombres
    const fill = new THREE.DirectionalLight(0xe8f0ff, cine ? 1.9 : .9); fill.position.set(7, 2.6, 1.5);
    const nose = new THREE.DirectionalLight(0xffffff, cine ? 1.3 : .6); nose.position.set(-3, 1.8, 8);
    garageScene.add(hemi, key, rim, fill, nose);
    const floor = new THREE.Mesh(
      new THREE.CircleGeometry(9, 40).rotateX(-Math.PI / 2),
      new THREE.MeshStandardMaterial({ color: 0x1b2029, roughness: 0.62, metalness: 0.15 }),
    );
    garageScene.add(floor);
    const ring = new THREE.Mesh(
      new THREE.RingGeometry(8.6, 9, 48).rotateX(-Math.PI / 2),
      new THREE.MeshBasicMaterial({ color: 0xffd12b }),
    );
    ring.position.y = 0.01;
    garageScene.add(ring);
  }
  if (cine) {
    bakeStudio0(); garageScene.environment = studioEnv;
    canvas.addEventListener('webglcontextrestored', () => setTimeout(() => { bakeStudio0(); garageScene.environment = studioEnv; cover.at = null; pipe.reset = true; }, 60));
  }
  const garageCam = new THREE.PerspectiveCamera(38, W0 / H0, 0.2, 100);
  let garageBundle = null;
  let garageEnv = null;
  function showGarageCar(id, colorIdx) {
    if (garageBundle) {
      garageScene.remove(garageBundle.group);
      garageBundle.mesh.geometry.dispose();
    }
    const color = teinte(id, colorIdx);
    garageBundle = factory.build(id, { color, forPlayer: true, joueur: true });
    garageBundle.group.position.set(0, 0, 0);
    garageScene.add(garageBundle.group);
    garageScene.environment = studioEnv || scene.environment;
    // v46 : la version détaillée arrive en tâche de fond, puis remplace la première
    const req = (showGarageCar.n = (showGarageCar.n || 0) + 1);
    if (!factory.glb?.has(id + '_hi')) loadHi(id).then((ok) => { if (ok && req === showGarageCar.n && state === 'garage') showGarageCar(id, colorIdx); });
  }

  // ---------- machine à états ----------
  let state = 'menu';
  ui.show('menu');

  ui.on('play', () => {
    audio.unlock();
    state = 'running';
    game.start(prog.data.selected, prog.selectedColor(prog.data.selected));
  });
  // v95 : contre-la-montre, et défi reçu par lien (#defi=…)
  ui.chrono = game.chrono;
  const jouerChrono = () => { audio.unlock(); state = 'running'; game.start(prog.data.selected, prog.selectedColor(prog.data.selected), null, true); };
  ui.on('chrono', jouerChrono);
  const defiRecu = () => { const d = lireDefi(location.hash); if (!d) return; history.replaceState(null, '', location.pathname + location.search); if (state === 'menu') ui.recevoirDefi(d); };
  setTimeout(defiRecu, 0); window.addEventListener('hashchange', defiRecu);
  // v94 : missions ; le véhicule est chargé au besoin avant le départ
  const jouerMission = async (id) => {
    audio.unlock(); let v; try { v = await game.missions.charger(id); } catch (e) { console.warn('mission', e); ui.popup?.('VÉHICULE INDISPONIBLE, RÉESSAIE', 'fine'); return; }
    state = 'running'; game.start(v, undefined, id);
  };
  const rendreVoiture = () => { game.missions.quitter(); game.chrono.quitter(); if (player.carId !== prog.data.selected) player.setCar(prog.data.selected, prog.selectedColor(prog.data.selected)); };
  ui.on('mission', jouerMission);
  ui.on('gyro', () => game.missions.basculer());
  ui.on('garage', () => {
    rendreVoiture();
    state = 'garage';
    ui.garageIndex = Math.max(0, PLAYER_IDS.indexOf(prog.data.selected));
    ui.garageColor = prog.data.colors[prog.data.selected] ?? 0;
    showGarageCar(prog.data.selected, ui.garageColor);
    ui.show('garage');
  });
  ui.on('garageBack', () => { state = 'menu'; ui.show('menu'); });
  ui.on('preview', () => {
    if (state !== 'menu') return;
    game.preview(prog.data.settings.startPorte, prog.data.settings.traffic ?? 1);
  });
  ui.on('garageCar', (id, colorIdx) => showGarageCar(id, colorIdx));
  ui.on('garageColor', (id, colorIdx) => showGarageCar(id, colorIdx));
  ui.on('pause', () => {
    if (state !== 'running' || game.state !== 'running') return;
    state = 'paused';
    audio.stopEngine(); audio.siren(0); audio.stopRadio();
    ui.show('pause');
  });
  ui.on('resume', () => { state = 'running'; ui.showHUD(); });
  // v24 : mode photo — caméra libre en orbite autour de la voiture, capture partageable
  const photo = { yaw: 0.6, pitch: 0.25, dist: 9, drag: null, pinch: null };
  ui.on('photo', () => {
    if (state !== 'paused') return;
    state = 'photo';
    ui.show('photo');
    game.cockpit?.setActive(false);
    player.bundle.group.visible = true;
    photo.yaw = 0.6; photo.pitch = 0.25; photo.dist = 8 + (player.len || 4) * 0.4;
  });
  ui.on('photoExit', () => { state = 'paused'; game.applyCamera(); ui.show('pause'); });
  ui.on('render', () => { store.set(CINE_OFF, null); store.set(BOOT, null); setTimeout(() => location.reload(), 150); });
  ui.on('photoShot', () => {
    present(scene, camera);
    renderer.domElement.toBlob(async (blob) => {
      if (!blob) return;
      const file = new File([blob], `periph-rush-${Date.now()}.jpg`, { type: 'image/jpeg' });
      try {
        if (navigator.canShare && navigator.canShare({ files: [file] })) { await navigator.share({ files: [file], title: "Périph' Rush" }); return; }
      } catch (e) { /* partage annulé */ }
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob); a.download = file.name; a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 4000);
    }, 'image/jpeg', 0.92);
    ui.popup?.('📸 PHOTO ENREGISTRÉE', 'combo');
  });
  {
    const el = document.getElementById('photo');
    const pts = new Map();
    el.addEventListener('pointerdown', (e) => { if (e.target.closest('button')) return; pts.set(e.pointerId, { x: e.clientX, y: e.clientY }); el.setPointerCapture(e.pointerId); });
    el.addEventListener('pointermove', (e) => {
      const q = pts.get(e.pointerId);
      if (!q) return;
      if (pts.size === 1) { photo.yaw -= (e.clientX - q.x) * 0.008; photo.pitch = Math.max(-0.05, Math.min(1.35, photo.pitch + (e.clientY - q.y) * 0.006)); }
      else if (pts.size === 2) {
        const [a, b] = [...pts.values()];
        const d0 = Math.hypot(a.x - b.x, a.y - b.y);
        q.x = e.clientX; q.y = e.clientY;
        const [a2, b2] = [...pts.values()];
        const d1 = Math.hypot(a2.x - b2.x, a2.y - b2.y);
        photo.dist = Math.max(3, Math.min(40, photo.dist * (d0 / Math.max(1, d1))));
        return;
      }
      q.x = e.clientX; q.y = e.clientY;
    });
    const up = (e) => pts.delete(e.pointerId);
    el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up);
    el.addEventListener('wheel', (e) => { photo.dist = Math.max(3, Math.min(40, photo.dist * (1 + Math.sign(e.deltaY) * 0.1))); e.preventDefault(); }, { passive: false });
  }
  ui.on('restart', () => {
    if (game.missions.m) { jouerMission(game.missions.m.id); return; }
    if (game.chrono.a) { jouerChrono(); return; }
    state = 'running';
    game.start(prog.data.selected, prog.selectedColor(prog.data.selected));
  });
  ui.on('quitToMenu', () => {
    state = 'menu';
    audio.stopEngine(); audio.siren(0); audio.stopRadio();
    rendreVoiture();
    ui.show('menu');
    game.preview(prog.data.settings.startPorte, prog.data.settings.traffic ?? 1);
  });
  ui.on('camera', () => game.applyCamera());
  ui.on('horn', (on) => game.playerHorn(on));
  ui.on('flash', () => game.playerFlash());
  ui.on('blink', (d) => game.playerBlink(d));
  ui.on('radio', () => game.radioChanged?.());
  ui.on('settings', () => {
    player.autoThrottle = prog.data.settings.autoThrottle;
    player.sens = prog.data.settings.sensitivity ?? 1;
    applyQuality(prog.data.settings.quality);
  });

  // déblocage audio iOS au premier geste
  addEventListener('pointerdown', () => audio.unlock(), { once: true });
  audio.setEnabled(prog.data.settings.audio);

  // pause auto quand l'app passe en arrière-plan
  document.addEventListener('visibilitychange', () => {
    if (document.hidden && state === 'running' && game.state === 'running') {
      state = 'paused';
      audio.stopEngine(); audio.siren(0); audio.stopRadio();
      ui.show('pause');
    }
  });

  // ---------- qualité adaptative ----------
  let fpsEMA = 60, qualityTier = 'high', autoQuality = prog.data.settings.quality === 'auto';
  // v20 : résolution dynamique — on ajuste la densité de pixels par petits pas pour
  // rester fluide (≈ 60 i/s) avec la meilleure netteté possible ; on ne change de
  // palier (ombres, LOD, densité de trafic) que si la résolution minimale ne suffit pas.
  let dynDpr = null;
  // v42 (cinéma) : l'affichage reste net (densité 2) ; c'est l'image de travail du TAA qui s'adapte
  const setRes = (v) => { if (!pipe) { renderer.setPixelRatio(v); return; } const full = Math.min(devicePixelRatio, 2); if (Math.abs(renderer.getPixelRatio() - full) > .001) renderer.setPixelRatio(full); pipe.scale = Math.min(1, v / full); };
  function tierCap(tier) { if (pipe) return Math.min(devicePixelRatio, tier === 'high' ? 2 : tier === 'med' ? 1.5 : 1.25); return Math.min(devicePixelRatio, tier === 'high' ? 2 : tier === 'med' ? 1.6 : 1.2); }
  function applyQuality(q) {
    autoQuality = q === 'auto';
    const tier = autoQuality ? qualityTier : q;
    qualityTier = tier;
    dynDpr = pipe ? Math.min(tierCap(tier), 1.8) : tierCap(tier);   // v89 : départ à 1,8 ; la finesse monte à 2 seulement si le téléphone tient les 60 images/s
    setRes(dynDpr);
    if (pipe) pipe.setTier(tier);
    traffic.quality = tier === 'high' ? 1 : tier === 'med' ? 0.8 : 0.6;
    ambience.setShadowQuality(tier);
    fleet.lodScale = tier === 'high' ? 1 : tier === 'med' ? 0.8 : 0.6;
    fleet.wheelShadows = tier === 'high';
    fleet.nearCap = tier === 'high' ? 14 : tier === 'med' ? 10 : 7;
  }
  applyQuality(prog.data.settings.quality);
  let qualityTimer = 0, lowT = 0, highT = 0;
  function autoTuneQuality(dt) {
    if (!autoQuality) return;
    qualityTimer += dt;
    if (qualityTimer < 1.2) return;
    qualityTimer = 0;
    const cap = tierCap(qualityTier), floor = Math.min(cap, pipe ? (qualityTier === 'high' ? 1.45 : qualityTier === 'med' ? 1.25 : 1.05) : 0.9);   // v44 : on allège les effets avant de perdre en netteté
    if (fpsEMA < 52) {
      lowT++; highT = 0;
      if (dynDpr > floor + 0.01) { dynDpr = Math.max(floor, dynDpr - 0.12); setRes(dynDpr); }
      else if (lowT > 2 && qualityTier !== 'low') { qualityTier = qualityTier === 'high' ? 'med' : 'low'; applyQuality('auto'); dynDpr = Math.max(floor, tierCap(qualityTier) * 0.85); setRes(dynDpr); lowT = 0; }
    } else if (fpsEMA > 58.5) {
      highT++; lowT = 0;
      if (dynDpr < cap - 0.01) { dynDpr = Math.min(cap, dynDpr + 0.08); setRes(dynDpr); }
      else if (highT > 6 && qualityTier !== 'high') { qualityTier = qualityTier === 'low' ? 'med' : 'high'; applyQuality('auto'); dynDpr = tierCap(qualityTier) * 0.8; setRes(dynDpr); highT = 0; }
    } else { lowT = 0; highT = 0; }
  }

  // ---------- redimensionnement ----------
  function resize() {
    const w = innerWidth, h = innerHeight;
    if (!w || !h) return; // fenêtre repliée/cachée : on garde la taille courante
    renderer.setSize(w, h);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    garageCam.aspect = camera.aspect;
    garageCam.updateProjectionMatrix();
  }
  addEventListener('resize', resize);
  if (window.visualViewport) visualViewport.addEventListener('resize', resize);
  // iOS : la taille réelle peut changer sans événement (barres Safari, rotation, retour d'arrière-plan)
  setInterval(() => {
    const c = renderer.domElement;
    if (innerWidth && innerHeight && (Math.abs(c.clientWidth - innerWidth) > 1 || Math.abs(c.clientHeight - innerHeight) > 1 || Math.abs(camera.aspect - innerWidth / innerHeight) > 0.01)) resize();
  }, 700);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) setTimeout(resize, 120); });
  addEventListener('orientationchange', () => setTimeout(resize, 250));

  await step(96, 'Dernier coup de clé à molette…');
  await step(100, 'Bonne route !');

  const mirror = new Mirror(THREE, renderer);

  // ---------- boucle principale ----------
  let last = performance.now();
  let attractT = 0;
  player.updateCamera(camera, 1, true);

  const tick = (now) => {
    const rawDt = Math.min((now - last) / 1000, 0.1);
    if (rawDt <= 0) return;
    last = now;
    fpsEMA = fpsEMA * 0.95 + (1 / Math.max(rawDt, 0.001)) * 0.05;
    const drawScene = () => {
      fleet.wet = ambience.wet;
      fleet.night = ambience.headlightsOn;
      if (quai) quai.update(state === 'paused' ? 0 : rawDt, player.s);
      fleet.update(rawDt, camera);
      game.beforeRender(rawDt, camera, renderer);
      present(scene, camera, { dt: rawDt });
      if (state === 'running') mirror.render(!!prog.data.settings.mirror && game.state === 'running' && !game.cockpit?.active, scene, player, track);
      else mirror.el.classList.add('hidden');
    };

    if (state === 'running') {
      game.update(rawDt, camera);
      autoTuneQuality(rawDt);
      if (game.state === 'over') state = 'over';
      drawScene();
    } else if (state === 'garage') {
      attractT += rawDt;
      // v46 : voiture dégagée du panneau (panneau à droite en paysage, en bas en portrait)
      const land = garageCam.aspect > 1.15, L = garageBundle?.ud.L ?? 4;
      const r = (land ? 7.4 : 9.6 * Math.max(1, .7 / garageCam.aspect)) + Math.max(0, L - 4) * 1.3, a = .62 + attractT * 0.3;
      garageCam.position.set(Math.sin(a) * r, 1.75, Math.cos(a) * r);
      garageCam.lookAt(0, 0.62, 0);
      { const w = 1000 * garageCam.aspect, h = 1000; garageCam.setViewOffset(w, h, land ? w * .155 : 0, land ? 0 : h * .17, w, h); }
      // v54 : signatures lumineuses allumées au garage
      const lf = factory.lensFMat, lr = factory.lensRMat, kf = lf.emissiveIntensity, kr = lr.emissiveIntensity; lf.emissiveIntensity = 1.8; lr.emissiveIntensity = .9;
      present(garageScene, garageCam, { dt: rawDt });
      lf.emissiveIntensity = kf; lr.emissiveIntensity = kr;
    } else if (state === 'photo') {
      const c = player.bundle.group.position, yawCar = player.bundle.group.rotation.y;
      const a = yawCar + photo.yaw, cp = Math.cos(photo.pitch);
      camera.position.set(c.x + Math.sin(a) * cp * photo.dist, c.y + 0.8 + Math.sin(photo.pitch) * photo.dist, c.z + Math.cos(a) * cp * photo.dist);
      camera.lookAt(c.x, c.y + 0.8, c.z);
      camera.fov = 50; camera.updateProjectionMatrix();
      drawScene();
    } else if (state === 'menu' || state === 'over' || state === 'paused') {
      if (state === 'menu') {
        attractT += rawDt;
        game.attractUpdate(rawDt, camera, attractT);
      }
      drawScene();
    }
  };
  renderer.setAnimationLoop(tick);
  setTimeout(() => store.set(BOOT, null), 4000);

  // hook de debug/tests (console)
  window.__periph = {
    realTex, pipe, cine, present,
    THREE_: THREE, renderer, scene, camera, track, world, traffic, events, player, game, ambience, prog, fleet, quai,
    fps: () => fpsEMA, state: () => state, tier: () => qualityTier,
    // mini-capture : rend une frame et renvoie un JPEG data-URL (test hors écran)
    snap: (w = 420, q = 0.6) => {
      if (!renderer.domElement.width) renderer.setSize(390, 844);
      if (!Number.isFinite(camera.aspect)) {
        camera.aspect = 390 / 844;
        camera.updateProjectionMatrix();
      }
      if (state === 'garage') present(garageScene, garageCam);
      else present(scene, camera);
      const src = renderer.domElement;
      const h = Math.round((w * src.height) / src.width);
      const cv = document.createElement('canvas');
      cv.width = w; cv.height = h;
      cv.getContext('2d').drawImage(src, 0, 0, w, h);
      return cv.toDataURL('image/jpeg', q);
    },
  };
  // mode test (?test) : continue de simuler même onglet caché (rAF suspendu)
  // + avance déterministe de n frames pour les tests automatisés
  if (new URLSearchParams(location.search).has('test')) {
    setInterval(() => { if (document.hidden) tick(performance.now()); }, 33);
    window.__periph.step = (n = 1, dtMs = 16.7) => {
      for (let i = 0; i < n; i++) tick(last + dtMs);
    };
  }

  // ---------- service worker (pas en local) ----------
  if ('serviceWorker' in navigator && location.hostname !== 'localhost' && location.hostname !== '127.0.0.1') {
    // v37 : enregistré une fois le jeu lancé ; le reste des fichiers est mis en cache ensuite, un par un
    navigator.serviceWorker.register('sw.js').then((r) => { r.update().catch(() => {}); return navigator.serviceWorker.ready; })
      .then((r) => setTimeout(() => r.active?.postMessage('precache'), 8000)).catch(() => {});
  }
}

boot().catch((e) => {
  setTimeout(() => { throw e; });   // affiché par le filet de sécurité d'index.html
  console.error(e);
});

// ============================================================
// Périph' Rush — génération streamée du monde (refonte « réaliste »)
// Le périphérique réel (axe, voies, tranchées, couvertures, viaducs,
// bretelles, abords) est construit par segments de 100 m autour du
// joueur. Profil en travers par rangée de 5 m :
//   séparateur béton (DBA) + candélabres doubles — 2×(2 à 4) voies —
//   bretelles d'entrée/sortie réelles (voies d'accélération, musoirs,
//   zébras) — puis selon l'altitude : murs de tranchée tagués,
//   couvertures avec plafonds éclairés, viaducs à parapets et piles,
//   talus enherbés, écrans antibruit — et la ville réelle (OSM).
// Chaque segment fusionne son décor par matériau (≈ 20 draw calls).
// ============================================================

import { lisible } from './lisible.js';
import { CFG } from './config.js';
import { rng, wrap, clamp, lerp, smoothstep } from './utils.js';
import { Batch, TileView, rgb, shade, P, band, boxAt, boxWorld, cylinder } from './geo.js';
import { Survey } from './survey.js';
import { inSector } from './releve28.js';
import { FEATURES as F28, RADARS } from './signal52.js';
import { makeAtlas, makeAtlasLike, atlasify } from './atlas.js';
import * as TX from './textures.js';
import {
  directionPanel, gantryPanel, signBackTexture, speedLimitTexture, radarTexture, hovTexture, sosTexture, svcTexture, radarFaceTexture, hovInfoTexture, prPlateTexture, goreTexture, VMSPanel, bpStack, exitLines,
  noStoppingTexture, touristTexture, nicheSignTexture, dangerTexture, sosDistTexture, textPanelTexture, tunnelSignTexture,
} from './signs.js';
import { Scenery, buildLandmarks, geoToLocal } from './scenery.js';
import { buildDetailedLandmarks } from './landmarks.js';
import { buildSkyline, buildRooftopSigns } from './skyline.js';
import { seasonNow } from './wildlife.js';
import { buildParcDesPrinces } from './stadium.js';
import { Ramps } from './ramps.js';
import { ARROWS, RAMP_ARROWS, JOINTS, TAPIS } from './bretelles53.js';
import { RealWorld } from './real.js';
import { REAL_ZONE } from './real-data.js';
import { profileR } from './real-profile.js';
const inReal = (s) => s >= REAL_ZONE[0] && s < REAL_ZONE[1];

const ROW = 5;            // pas des rangées de construction (m)
const MED = 0.31;         // demi-largeur de la DBA centrale
const CEIL = 5.3;         // hauteur libre sous couverture
const LW = CFG.LANE_WIDTH;

// couronne d'arbre : 5 lobes déformés à normales radiales (aspect doux, 100 triangles)
function makeTreeGeometry(T) {
  const pos = [], nor = [], idx = [], uvs = [];
  const rand = rng(99);
  const lobes = [[0, 4.7, 0, 1.9], [0.95, 4.0, 0.45, 1.45], [-0.85, 4.1, -0.55, 1.4], [0.25, 5.6, -0.3, 1.25], [-0.3, 3.7, 0.9, 1.2], [1.3, 5.0, -0.8, 1.0]];
  for (const [cx, cy, cz, r] of lobes) {
    const g = new T.IcosahedronGeometry(1, 1);
    const p = g.getAttribute('position');
    const base = pos.length / 3;
    const map = new Map();
    for (let i = 0; i < p.count; i++) {
      const key = `${p.getX(i).toFixed(3)},${p.getY(i).toFixed(3)},${p.getZ(i).toFixed(3)}`;
      if (!map.has(key)) {
        const nx = p.getX(i), ny = p.getY(i), nz = p.getZ(i);
        const k = r * (0.78 + rand() * 0.42);
        pos.push(cx + nx * k, cy + ny * k * 0.9, cz + nz * k);
        const l = Math.hypot(nx, ny + 0.35, nz);
        nor.push(nx / l, (ny + 0.35) / l, nz / l);
        uvs.push((Math.atan2(nz, nx) / Math.PI + 1) * 1.5, (ny + 1) * 1.2 + cy * 0.3);
        map.set(key, base + map.size);
      }
      idx.push(map.get(key));
    }
    g.dispose();
  }
  const geo = new T.BufferGeometry();
  geo.setAttribute('position', new T.Float32BufferAttribute(pos, 3));
  geo.setAttribute('normal', new T.Float32BufferAttribute(nor, 3));
  geo.setAttribute('uv', new T.Float32BufferAttribute(uvs, 2));
  geo.setIndex(idx);
  return geo;
}

// ============================================================
const RIVE_T = new Set(['presign', 'board', 'danger', 'textPanel', 'tunnelSign', 'sosDist', 'limit', 'noStop', 'tourist', 'radarSign', 'svc', 'sos', 'cctv']);
// v52 : répartit les panneaux d'un portique sans aucun chevauchement (écrans compris) : on garde la position relevée,
// on écarte ce qui se touche, et on ne réduit l'ensemble que si la portée du portique ne suffit pas
function spread(P, x0, x1, gap = 0.22) {
  if (!P.length) return;
  P.sort((a, b) => a.lat - b.lat);
  const need = P.reduce((a, p) => a + p.w, 0) + gap * (P.length - 1), k = Math.min(1, (x1 - x0) / need);
  if (k < 1) for (const p of P) { p.w *= k; p.h *= k; }
  gap *= k;
  let x = x1;
  for (let i = P.length - 1; i >= 0; i--) { const p = P[i]; p.lat = Math.min(p.lat, x - p.w / 2); x = p.lat - p.w / 2 - gap; }
  x = x0;
  for (const p of P) { p.lat = Math.max(p.lat, x + p.w / 2); x = p.lat + p.w / 2 + gap; }
}

export class World {
  constructor(THREE, scene, track, realTex = null) {
    this.T = THREE;
    this.realTex = realTex;
    this.scene = scene;
    this.track = track;
    this.chunks = new Map();
    this.mats = this.makeMaterials();
    // v23 : flaques (miroir sombre) — visibles quand la chaussée est mouillée
    this.mats.puddle = new THREE.MeshStandardMaterial({ color: 0x0c1016, roughness: 0.03, metalness: 0.9, transparent: true, opacity: 0,
      depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, envMapIntensity: 1.4 });
    this.ramps = new Ramps(track);
    track.ramps = this.ramps;
    this.survey = new Survey(track);
    track.survey = this.survey;
    this.scenery = new Scenery(THREE, track, CFG.CHUNK_LEN, this.ramps);
    this.features = this.planFeatures();
    const hasVms = (f) => f.vmsAt != null;
    this.vms = this.features.filter(hasVms).map((f) => ({ s: f.s, f, panel: new VMSPanel(THREE, { slim: f.type === 'ceilVms', big: !!f.big, duo: !!f.duo }), override: 0 }));
    this.features.filter(hasVms).forEach((f, i) => { f.vms = this.vms[i]; });
    this.landmarks = buildLandmarks(THREE, scene);
    this.detailed = buildDetailedLandmarks(THREE, scene, track, { parc: false });   // v17 : tour TF1, pavillon Habib-Bourguiba
    this.stadium = buildParcDesPrinces(THREE, scene, geoToLocal, track);             // v18 : Parc des Princes
    this.skyline = buildSkyline(THREE, scene);                                          // v26 : tours et grands repères reconnaissables
    this.roofSigns = buildRooftopSigns(THREE, scene, this.scenery, track);              // v26 : enseignes lumineuses sur les toits
    this._p = {};
    this.real = realTex ? new RealWorld(THREE, this, realTex) : null;                    // v30 : tronçon Porte d'Orléans → Porte Dauphine
  }

  // ---------- matériaux ----------
  makeMaterials() {
    const T = this.T;
    const asphalt = TX.asphaltTextures(T);
    const facades = TX.facadeTextures(T);
    const concrete = TX.concreteTextures(T);
    const noise = TX.noiseWallTextures(T);
    const DS = T.DoubleSide;
    // atlas « ouvrages » : murs, DBA, écrans, talus, lierre, sol → 1 draw call
    const S = makeAtlas(T, [
      { name: 'wall0', image: concrete[0].image }, { name: 'wall1', image: concrete[1].image }, { name: 'wall2', image: concrete[2].image },
      { name: 'gba', image: TX.gbaTexture(T).image },
      { name: 'noise0', image: noise[0].image }, { name: 'noise1', image: noise[1].image }, { name: 'noise2', image: noise[2].image },
      { name: 'grass', image: TX.grassTexture(T).image }, { name: 'ivy', image: TX.ivyTexture(T).image }, { name: 'ground', image: TX.groundTexture(T).image },
      { name: 'tiles', image: TX.tilesTexture(T).image }, { name: 'noise3', image: TX.brickWallTexture(T).image },
      { name: 'stone', image: TX.stoneWallTexture(T).image }, { name: 'noise4', image: TX.beigeNoiseTexture(T).image }, { name: 'noise5', image: TX.ribbedMetalTexture(T).image },
      // v12 : parements relevés sur Street View
      { name: 'meuliere', image: TX.meuliereTexture(T).image }, { name: 'pierre', image: TX.ashlarTexture(T).image },
      { name: 'dalles', image: TX.slabsTexture(T).image }, { name: 'caissons', image: TX.caissonsTexture(T).image },
      { name: 'blanc', image: TX.whitePanelTexture(T).image }, { name: 'lames', image: TX.slatsTexture(T).image },
      { name: 'vert', image: TX.greenPanelTexture(T).image }, { name: 'medaillons', image: TX.medallionTexture(T).image },
      { name: 'fresque', image: TX.frescoTexture(T).image }, { name: 'beigeP', image: TX.beigePanelWallTexture(T).image },
      { name: 'ceil', image: TX.ceilingTexture(T).image }, { name: 'bardage', image: TX.claddingTexture(T).image },
      // v17 : écrans relevés sur le tour complet
      { name: 'cadreRouge', image: TX.redFrameTexture(T).image }, { name: 'persiennes', image: TX.louvresTexture(T).image },
      { name: 'toleBrune', image: TX.rustSheetTexture(T).image }, { name: 'jambes', image: TX.strutScreenTexture(T).image },
      { name: 'ondule', image: TX.diagCorrugatedTexture(T, false).image }, { name: 'onduleVert', image: TX.diagCorrugatedTexture(T, true).image },
      { name: 'hublots', image: TX.portholeTexture(T).image }, { name: 'redents', image: TX.finsTexture(T).image },
      { name: 'vitre', image: TX.glassScreenTexture(T).image },
    ], 512, 6);
    // atlas « bâti » : 6 façades + toitures (jour) et fenêtres allumées (nuit)
    const roof = TX.roofTexture(T);
    const bEntries = facades.map((f, i) => ({ name: 'f' + i, image: f.day.image })).concat([{ name: 'roof', image: roof.image }]);
    const Bt = makeAtlas(T, bEntries, 512, 6);   // v28 : 34 tuiles (6 × 6)
    const glow = makeAtlasLike(T, Bt, facades.map((f) => ({ image: f.glow.image })).concat([{ image: null }]), 512, 6);
    const m = {
      road: this.realTex ? this.makeRoadMat() : new T.MeshPhongMaterial({ map: asphalt.map, bumpMap: asphalt.bump, bumpScale: 0.6, vertexColors: true, shininess: 6, specular: 0x111111 }),
      paint: new T.MeshPhongMaterial({ map: TX.paintTexture(T), vertexColors: true, side: DS, shininess: 18, specular: 0x222222, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 }),
      struct: atlasify(new T.MeshLambertMaterial({ map: S.tex, vertexColors: true, side: DS })),
      concrete: new T.MeshLambertMaterial({ vertexColors: true, side: DS }), // compat. events.js
      metal: new T.MeshPhongMaterial({ vertexColors: true, shininess: 50, specular: 0x444444, side: DS }),
      lamp: new T.MeshBasicMaterial({ color: 0x3a3f45 }),
      lampGlow: new T.PointsMaterial({ map: TX.glowTexture(T, '255,226,190'), size: 5.5, transparent: true, opacity: 0, blending: T.AdditiveBlending, depthWrite: false, sizeAttenuation: true }),
      tunnelLight: new T.MeshBasicMaterial({ color: 0xffdfa0 }),
      pool: new T.MeshBasicMaterial({ map: TX.glowTexture(T, '255,214,160'), transparent: true, opacity: 0, blending: T.AdditiveBlending, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -8 }),
      tpool: new T.MeshBasicMaterial({ map: TX.glowTexture(T, '255,178,92'), transparent: true, opacity: 0.38, side: DS, blending: T.AdditiveBlending, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -8 }),
      water: new T.MeshPhongMaterial({ color: 0x35505e, shininess: 90, specular: 0x7799aa, side: DS }),
      bld: this.windowFlicker(atlasify(new T.MeshLambertMaterial({ map: Bt.tex, emissiveMap: glow, emissive: 0xffffff, emissiveIntensity: 0, vertexColors: true, side: DS }))),
      graf: new T.MeshLambertMaterial({ map: TX.graffitiAtlas(T), alphaTest: 0.35, side: DS, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }),
      trunk: new T.MeshLambertMaterial({ color: 0x5b4a3a }),
      canopy: new T.MeshLambertMaterial({ color: 0xffffff, map: seasonNow() === 'ete' ? TX.leavesTexture(T) : greyLeaves(T, TX.leavesTexture(T)) }),
      dark: new T.MeshBasicMaterial({ color: 0x0c0e11 }),
      // v12 : garde-corps ajourés (barreaudage, balustrade, grillage, haie) et affichage publicitaire
      rail: atlasify(new T.MeshLambertMaterial({ map: TX.railAtlas(T), vertexColors: true, alphaTest: 0.45, side: DS })),
      ads: new T.MeshLambertMaterial({ map: TX.billboardAtlas(T), emissive: 0xffffff, emissiveIntensity: 0.18, side: T.FrontSide }),
      led: new T.MeshBasicMaterial({ map: null, color: 0xffffff }),
    };
    m.led.map = m.ads.map;
    m.tiles = S.tiles;
    m.btiles = Bt.tiles;
    m.buildings = [m.bld];
    m.signCache = new Map();
    return m;
  }
  // v30 : enrobé granuleux (granulats, normales), variations à grande échelle pour casser la répétition
  makeRoadMat() {
    const T = this.T, X = this.realTex, m = new T.MeshStandardMaterial({ color: 0xcfccc7, map: X.road, normalMap: X.roadN, normalScale: new T.Vector2(0.45, 0.45), vertexColors: true, roughness: 0.94, metalness: 0, envMapIntensity: 0.9 });
    m.onBeforeCompile = (sh) => {
      sh.uniforms.uNo = { value: X.noise }; sh.uniforms.uLamp = this.lampU = this.lampU || { value: 0 };
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW = position;');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vW; uniform sampler2D uNo; uniform float uLamp;')
        .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance += diffuseColor.rgb * vec3(1.0, .84, .62) * uLamp * .13;')
        .replace('#include <map_fragment>', `vec4 sampledDiffuseColor = texture2D(map, vMapUv * 1.6); diffuseColor *= sampledDiffuseColor;
float n1 = texture2D(uNo, vW.xz * .011).r, n2 = texture2D(uNo, vW.xz * .047).g; diffuseColor.rgb *= .70 + n1 * .42 + n2 * .22;`);
    };
    m.customProgramCacheKey = () => 'road30';
    return m;
  }
  signMat(tex) {
    if (!this.mats.signCache.has(tex)) {
      this.mats.signCache.set(tex, lisible(new this.T.MeshLambertMaterial({ map: tex, emissiveMap: tex, emissive: 0xffffff, emissiveIntensity: tex.led ? 1.15 : 0.32, transparent: false, alphaTest: 0.5, side: this.T.FrontSide }), { led: !!tex.led }));
    }
    return this.mats.signCache.get(tex);
  }
  // v26 : la nuit, les fenêtres s'allument et s'éteignent au fil du temps (chaque fenêtre a son rythme)
  windowFlicker(mat) {
    const prev = mat.onBeforeCompile;
    this.winT = { value: 0 };
    mat.onBeforeCompile = (sh, r) => {
      prev(sh, r);
      sh.uniforms.uWinT = this.winT;
      sh.fragmentShader = sh.fragmentShader
        .replace('varying vec4 vTile;', 'varying vec4 vTile;\nuniform float uWinT;\nfloat winHash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }')
        .replace('totalEmissiveRadiance *= atlasSample(emissiveMap, vEmissiveMapUv).rgb;',
          `vec2 wc = floor(vEmissiveMapUv * vec2(6.0, 4.0));
  float ph = winHash(wc + vTile.xy * 97.0);
  float slot = floor(uWinT / 45.0 + ph);
  float wOn = step(0.28, winHash(wc * 1.37 + slot * 7.13 + vTile.xy * 31.0));
  totalEmissiveRadiance *= atlasSample(emissiveMap, vEmissiveMapUv).rgb * wOn;`);
    };
    mat.customProgramCacheKey = () => 'atlas-win';
    return mat;
  }
  ambienceHooks() {
    return {
      roadMat: this.mats.road, buildingMats: this.mats.buildings,
      lampMat: this.mats.lamp, tunnelLightMat: this.mats.tunnelLight, lampGlowMat: this.mats.lampGlow,
      paintMat: (this.mats.paint.transparent = true, this.mats.paint),
    };
  }

  // ---------- plan des équipements le long de l'anneau ----------
  planFeatures() {
    const t = this.track, L = t.length, F = [];
    const exits = t.exits.slice().sort((a, b) => a.s - b.s);
    const isFree = (s, r = 40) => !t.coverAt(s - r) && !t.coverAt(s) && !t.coverAt(s + r);
    const inCover = (s) => t.coverAt(s);
    const roundD = (d) => (d < 260 ? Math.round(d / 50) * 50 : Math.round(d / 100) * 100);
    const porteOf = (x) => (x.dests.find((d) => /^Porte/.test(d[0])) || x.dests.find((d) => d[1] === 'white') || x.dests[0]);
    const N = exits.length;
    const hasBlue = (e) => e.dests.some((d) => d[1] === 'blue');
    // v17 : « suite du périphérique » comme sur les portiques réels — sortie suivante (au centre) et,
    // plus à gauche, la première autoroute des sorties d'après (ex. « A13 ROUEN » dès la porte de Saint-Cloud)
    const thruCols = (i, fromS) => {
      const cols = [], n1 = exits[(i + 1) % N];
      if (!hasBlue(n1)) {
        for (let k = 2; k <= 3; k++) {
          const e = exits[(i + k) % N];
          if (wrap(e.s - fromS, L) > 3600) break;
          if (hasBlue(e)) {
            const all = exitLines(e.dests.filter((d) => d[1] !== 'white'), null);
            const ls = [all.find((l) => l.kind === 'vers'), all.find((l) => l.kind === 'blue') || all.find((l) => l.kind === 'green')].filter(Boolean);
            if (ls.length) cols.push({ lines: ls, far: true });
            break;
          }
        }
      }
      const c1 = exitLines(n1.dests, null).filter((l) => l.kind !== 'ref').slice(0, 3);
      if (c1.length) cols.push({ lines: c1, left: true });
      return cols;
    };
    exits.forEach((x, i) => {
      const prev = exits[(i - 1 + N) % N];
      const gapPrev = wrap(x.s - prev.s, L);
      // 1. présignalisation (« 600 m » en général), sur la tête du pont de la porte précédente si possible
      const dPre = Math.min(600, Math.floor((gapPrev * 0.8) / 100) * 100);
      if (dPre >= 200) {
        const cov = t.covers.find((c) => { const d = wrap(x.s - c.s0, L); return d > 180 && d < dPre + 160 && d > dPre - 280; });
        if (cov) F.push({ type: 'bridgeSign', pre: true, s: wrap(cov.s0 - 0.55, L), cols: [...thruCols(i, cov.s0), { lines: exitLines(x.dests, roundD(wrap(x.s - cov.s0, L)) + ' m'), right: true }] });
        else {
          let sp = x.s - dPre;
          for (let k = 0; k < 10 && (inCover(sp) || inCover(sp - 15) || inCover(sp + 15)); k++) sp -= 25;
          F.push({ type: 'gantry', pre: true, s: wrap(sp, L), cols: [...thruCols(i, sp), { lines: exitLines(x.dests, roundD(wrap(x.s - sp, L)) + ' m'), right: true }] });
        }
      }
      // 2. portique ~100 m avant (ou tête de couverture toute proche) : suite du périphérique + cette sortie
      let sg = x.s - 105;
      const cv = inCover(sg) || inCover(sg - 12) || inCover(sg + 12) || t.covers.find((c) => { const d = wrap(x.s - c.s0, L); return d >= 0 && d < 60; });
      if (cv && wrap(x.s - cv.s0, L) >= 0 && wrap(x.s - cv.s0, L) < 320) {
        const dd = Math.max(100, roundD(wrap(x.s - cv.s0, L) + 60));
        F.push({ type: 'bridgeSign', s: wrap(cv.s0 - 0.55, L), cols: [...thruCols(i, cv.s0), { lines: exitLines(x.dests, dd + ' m'), right: true }] });
      } else {
        for (let k = 0; k < 8 && (inCover(sg) || inCover(sg - 12) || inCover(sg + 12)); k++) sg += 12;
        if (!inCover(sg) && wrap(x.s - sg, L) > 25 && wrap(x.s - sg, L) < 300) {
          F.push({ type: 'gantry', s: wrap(sg, L), cols: [...thruCols(i, sg), { lines: exitLines(x.dests, roundD(wrap(x.s - sg, L)) + ' m'), right: true }] });
        }
      }
      // 3. musoir : rappel du nom de la porte
      F.push({ type: 'gore', s: wrap(x.s + 62, L), lines: [{ kind: 'porte', name: porteOf(x)[0] }] });
    });
    // v17 : une présignalisation qui tomberait sur le même ouvrage (ou à < 60 m) qu'un portique de sortie est supprimée
    for (let k = F.length - 1; k >= 0; k--) {
      const f = F[k];
      if (!f.pre) continue;
      if (F.some((g) => g !== f && !g.pre && (g.type === 'gantry' || g.type === 'bridgeSign') && Math.abs(wrap(g.s - f.s + L / 2, L) - L / 2) < 60)) F.splice(k, 1);
    }
    // v17 : équipements de rive pour le trafic du périphérique : jamais au-delà d'une bretelle qui s'écarte
    const diverging = (q) => this.ramps.at(q, t.elevationAt(q)).some((o) => !o.parallel);
    const clearRive = (q, step = 15) => { for (let k = 0; k < 40 && (diverging(q) || diverging(q - 10) || diverging(q + 10)); k++) q += step; return wrap(q, L); };
    // après chaque entrée : rappel 50 (droite + séparateur)
    for (const e of t.entries) F.push({ type: 'limit', s: clearRive(e.s + 140) });
    for (let s = 500; s < L; s += 1000) if (isFree(s, 5)) F.push({ type: 'limit', s, median: true });
    // v17 : « arrêt et stationnement interdits — RAPPEL » (B6d) en rive droite et sur le TPC, ~ tous les 2,3 km
    for (let s = 1250; s < L; s += 2300) if (isFree(s, 20)) F.push({ type: 'noStop', s: clearRive(s, 20) });
    // v17 : panneaux d'animation touristique (fond marron) relevés sur Street View
    const TOURIST = [
      { off: 1420, title: 'PARC ASTÉRIX 38', sub: 'Direction LILLE', picto: 'coaster' },
      { off: 17200, title: 'MARNE-LA-VALLÉE', sub: 'Parcs de loisirs', picto: 'wheel', bottom: { ref: 'A4', text: 'METZ-NANCY 34 km' } },
    ];
    for (const tp of TOURIST) {
      let q = t.startS + tp.off;
      for (let k = 0; k < 60 && (inCover(q - 30) || inCover(q) || inCover(q + 10)); k++) q += 20;
      F.push({ type: 'tourist', ...tp, s: clearRive(q, 15) });
    }
    // v17 : station-service de la porte de la Villette — présignalisation à 500 m et à 150 m
    const fuel = this.survey.spots.find((sp) => sp.kind === 'fuel');
    if (fuel) {
      F.push({ type: 'fuelSign', big: true, s: clearRive(fuel.s - 560, -15), dist: '500 m' });
      F.push({ type: 'fuelSign', s: clearRive(fuel.s - 190, -10), dist: '150 m' });
    }
    // PMV tous les ~2,9 km hors couvertures/bretelles
    for (let s = 2400; s < L - 500; s += 2900) {
      let sp = s;
      for (let k = 0; k < 12 && (!isFree(sp, 30) || this.ramps.at(sp, 0).length); k++) sp += 40;
      F.push({ type: 'pmv', s: sp });
    }
    // voie réservée covoiturage : potences à losange tous les 1 600 m
    for (let s = 960; s < L; s += 1600) if (isFree(s, 10)) F.push({ type: 'hov', s });
    // v52 : les 8 cabines fixes du sens intérieur, sur le terre-plein, à leur emplacement réel
    this.radars = RADARS.map(([s, name]) => ({ s, kind: 'speed', name }));
    for (const r of this.radars) F.push({ type: 'radar', s: r.s });
    // bornes d'appel d'urgence tous les 500 m, plaques PR tous les 200 m
    for (let s = 250; s < L; s += 500) F.push({ type: 'sos', s: clearRive(s, 20) });
    // mâts de caméras de vidéosurveillance (PC Rivoli) environ tous les 850 m
    for (let s = 130; s < L; s += 850) { const q = wrap(s + ((s * 7) % 90), L); if (isFree(q, 12)) F.push({ type: 'cctv', s: q, left: ((s / 850) | 0) % 2 === 1 }); }
    for (let s = 0; s < L; s += 500) F.push({ type: 'pr', s: wrap(t.prOrigin + s, L), km: (s / 1000).toFixed(1).replace('.', ',') });
    // v28 : tronçon reconstruit d'après Look Around — la signalisation automatique y est remplacée
    // par les équipements relevés (les panneaux de musoir, radars et plaques PR sont conservés)
    const AUTO = new Set(['gantry', 'bridgeSign', 'limit', 'noStop', 'pmv', 'hov', 'sos', 'cctv', 'tourist', 'radarSign']);
    for (let k = F.length - 1; k >= 0; k--) if (AUTO.has(F[k].type) && inSector(F[k].s)) F.splice(k, 1);
    for (const f of F28) F.push({ ...f });
    F.sort((a, b) => a.s - b.s);
    return F;
  }

  // ---------- streaming ----------
  chunkIndex(s) { return Math.floor(wrap(s, this.track.length) / CFG.CHUNK_LEN); }
  chunkCount() { return Math.ceil(this.track.length / CFG.CHUNK_LEN); }

  update(playerS) {
    this.tick();
    const n = this.chunkCount();
    const cur = this.chunkIndex(playerS);
    if (this.real) this.real.update(cur);
    const want = new Set();
    for (let i = -CFG.CHUNKS_BEHIND; i <= CFG.CHUNKS_AHEAD; i++) want.add(((cur + i) % n + n) % n);
    for (const [idx, chunk] of this.chunks) {
      if (!want.has(idx)) {
        this.scene.remove(chunk.group);
        chunk.group.traverse((o) => { if (o.isInstancedMesh) o.dispose(); });
        for (const g of chunk.geoms) g.dispose();
        this.chunks.delete(idx);
      }
    }
    // construire d'abord les segments les plus proches, au plus 1 par frame
    for (let i = 0; i <= CFG.CHUNKS_AHEAD; i++) {
      const idx = ((cur + i) % n + n) % n;
      if (!this.chunks.has(idx)) { this.buildChunk(idx); return; }
    }
    for (let i = 1; i <= CFG.CHUNKS_BEHIND; i++) {
      const idx = ((cur - i) % n + n) % n;
      if (!this.chunks.has(idx)) { this.buildChunk(idx); return; }
    }
    this.updateVMS(playerS);
  }

  // halos au sol : suivent l'allumage des candélabres (piloté par l'ambiance)
  tick() {
    // chaussée mouillée : les halos des candélabres se reflètent (plus intenses)
    this.mats.pool.opacity = Math.min(1, this.mats.lampGlow.opacity * 0.85 * (1 + (this.wetLevel || 0) * 0.9));
    // v23 : les flaques apparaissent quand la chaussée est bien mouillée, s'effacent en séchant
    const pw = Math.min(0.88, Math.max(0, ((this.wetLevel || 0) - 0.25) * 1.5));
    this.mats.puddle.opacity = pw;
    this.mats.puddle.visible = pw > 0.01;
    // la tour Eiffel s'illumine (doré) la nuit
    if (this.landmarks && this.landmarks.eiffelMat) this.landmarks.eiffelMat.emissiveIntensity = this.mats.lampGlow.opacity * 4.5;
    // v26 : fenêtres des tours éclairées la nuit, feux d'obstacle
    if (this.skyline) this.skyline.tick(1 / 60, Math.min(1, this.mats.lampGlow.opacity / 0.85));
    if (this.winT) this.winT.value += 1 / 60;
    if (this.real) { this.real.winT.value += 1 / 60; this.real.lamps.value = Math.min(1, this.mats.bld.emissiveIntensity); if (this.lampU) this.lampU.value = this.real.lamps.value; }
    if (this.roofSigns) this.roofSigns.tick(1 / 60, Math.min(1, this.mats.lampGlow.opacity / 0.85));
  }

  prebuild(playerS) {
    const n = this.chunkCount();
    const cur = this.chunkIndex(playerS);
    if (this.real) this.real.update(cur);
    for (let i = -CFG.CHUNKS_BEHIND; i <= CFG.CHUNKS_AHEAD; i++) {
      const idx = ((cur + i) % n + n) % n;
      if (!this.chunks.has(idx)) this.buildChunk(idx);
    }
    this.updateVMS(playerS, true);
  }

  // ---------- rangées d'échantillonnage du segment ----------
  makeRows(s0, len) {
    const t = this.track, rows = [];
    const nr = Math.round(len / ROW);
    for (let i = 0; i <= nr; i++) {
      const s = s0 + (i * len) / nr;
      const p = {};
      t.pointAt(s, p);
      const r = { s, x: p.x, z: p.z, rx: p.rx, rz: p.rz, tx: p.tx, tz: p.tz, h: p.y };
      r.Em = t.mainEdgeAt(s);
      r.cover = !!t.coverAt(s);
      r.viaduct = !!t.onViaduct(s) && r.h > 2;
      r.seine = !!t.onBridge(s); r.ob = inReal(s) && s > 17000 && this._ob(s, -3);
      r.ramps = this.ramps.at(s, r.h);
      r.tapis = 1; for (const [a, b, k] of TAPIS) if (s >= a && s < b) r.tapis = k;
      let outer = r.Em, outerH = r.h;
      for (const o of r.ramps) { if (r.Em + o.gap + o.w >= outer) { outer = r.Em + o.gap + o.w; outerH = o.hr; } }
      r.R = outer; r.RH = outerH;          // bord extérieur droit (sens intérieur)
      r.Lft = r.Em; r.LH = r.h;            // sens extérieur (miroir, sans bretelles)
      rows.push(r);
    }
    return rows;
  }

  // ============================================================
  buildChunk(idx) {
    const T = this.T, track = this.track, M = this.mats;
    const s0 = idx * CFG.CHUNK_LEN;
    const len = Math.min(CFG.CHUNK_LEN, track.length - s0);
    const rand = rng(idx * 7919 + 13);
    const group = new T.Group();
    const geoms = [];
    const rows = this.makeRows(s0, len);
    const S = new Batch(true), tl = this.mats.tiles;
    const wallTile = tl['wall' + ((idx * 2654435761 >>> 0) % 3)]; // béton brut (les parements en pierre viennent du relevé)
    const RB = new Batch(true);
    const rq = (i) => [i * 0.25 + 0.002, 0, 0.246, 1];
    const B = {
      road: new Batch(), paint: new Batch(), metal: new Batch(), lamp: new Batch(), tlight: new Batch(), water: new Batch(),
      pool: new Batch(), tpool: new Batch(), ads: new Batch(), led: new Batch(), puddle: new Batch(),
      S, wall: new TileView(S, wallTile), gba: new TileView(S, tl.gba), noise: new TileView(S, tl['noise' + [4, 4, 4, 0, 1, 2, 3, 5, 5][((((idx / 3) | 0) * 2654435761) >>> 0) % 9]]),
      grass: new TileView(S, tl.grass), ivy: new TileView(S, tl.ivy), ground: new TileView(S, tl.ground),
      tiles: new TileView(S, tl.tiles), ceil: new TileView(S, tl.ceil),
      rail: RB, bars: new TileView(RB, rq(0)), balus: new TileView(RB, rq(1)), chain: new TileView(RB, rq(2)), hedge: new TileView(RB, rq(3)),
    };
    // parements et écrans relevés (v12) : une vue d'atlas par matériau
    B.mat = {};
    const MATS = { beton: wallTile, beige: tl.beigeP, meuliere: tl.meuliere, pierre: tl.pierre, moellons: tl.stone, dalles: tl.dalles, caissons: tl.caissons,
      fresque: tl.fresque, blanc: tl.blanc, brique: tl.noise3, tole: tl.noise5, lames: tl.lames, vert: tl.vert, medaillons: tl.medaillons, ecranBeige: tl.noise4, bardage: tl.bardage,
      cadreRouge: tl.cadreRouge, persiennes: tl.persiennes, toleBrune: tl.toleBrune, jambes: tl.jambes, ondule: tl.ondule, onduleVert: tl.onduleVert,
      hublots: tl.hublots, redents: tl.redents, vitre: tl.vitre };
    for (const k in MATS) B.mat[k] = new TileView(S, MATS[k]);
    const Bb = new Batch(true), bt = this.mats.btiles;
    B.bld = Bb;
    B.fac = TX.FACADES.map((f, i) => new TileView(Bb, bt['f' + i]));
    B.roof = new TileView(Bb, bt.roof);
    const glow = [];
    const ctx = { s0, len, rows, B, glow, rand, group, geoms, idx, graf: new Batch(), rand2: rng(idx * 6151 + 77) };
    const RL = this.real && this.real.has(idx) ? this.real : null;
    if (RL) RL.remap(B, idx);

    this.buildRoad(ctx);
    this.buildPaint(ctx);
    if (RL) { RL.props(ctx); RL.median(ctx); RL.side(ctx, 1); RL.side(ctx, -1); RL.between(ctx); }
    else { this.buildMedian(ctx); for (const side of [1, -1]) this.buildSide(ctx, side); }
    this.buildShoulder(ctx);
    this.buildRampStructures(ctx);
    this.buildCovers(ctx);
    this.buildViaductUnderside(ctx);
    this.buildLighting(ctx);
    this.buildFeatures(ctx);
    this.buildWater(ctx);
    if (RL) RL.vegetation(ctx); else this.buildTrees(ctx);
    this.buildSpots(ctx);

    // bâtiments réels
    this.scenery.buildChunk(idx, RL ? 150 : 21, B.fac, B.roof, !!RL);
    if (RL) { RL.buildings(ctx); this.addMesh(ctx, B.R, RL.mat, true, true); }
    // silhouette lointaine (au-delà des données)
    this.buildFarSkyline(ctx);

    this.addMesh(ctx, B.road, M.road, false, true);
    this.addMesh(ctx, B.paint, M.paint, false, false);
    this.addMesh(ctx, B.S, M.struct, true, true);
    this.addMesh(ctx, B.bld, M.bld, true, true);
    this.addMesh(ctx, B.metal, M.metal, true, false);
    this.addMesh(ctx, B.rail, M.rail, true, false);
    this.addMesh(ctx, B.ads, M.ads, false, false);
    this.addMesh(ctx, B.led, M.led, false, false);
    this.addMesh(ctx, B.lamp, M.lamp, false, false);
    this.flushSigns(ctx);
    { const g = ctx.graf.build(T); if (g) { group.add(new T.Mesh(g, M.graf)); geoms.push(g); } }
    this.addMesh(ctx, B.tlight, M.tunnelLight, false, false);
    this.addMesh(ctx, B.water, M.water, false, true);
    { const pm = this.addMesh(ctx, B.puddle, M.puddle, false, false); if (pm) pm.renderOrder = 1; }
    for (const [b, m] of [[B.pool, M.pool], [B.tpool, M.tpool]]) { const pm = this.addMesh(ctx, b, m, false, false); if (pm) pm.renderOrder = 2; }
    if (glow.length) {
      const gg = new T.BufferGeometry();
      gg.setAttribute('position', new T.Float32BufferAttribute(glow, 3));
      const pts = new T.Points(gg, M.lampGlow);
      pts.frustumCulled = false;
      group.add(pts);
      geoms.push(gg);
    }
    this.scene.add(group);
    this.chunks.set(idx, { group, geoms });
  }

  addMesh(ctx, batch, mat, cast, receive = true) {
    const g = batch.build(this.T);
    if (!g) return null;
    const mesh = new this.T.Mesh(g, mat);
    mesh.castShadow = !!cast;
    mesh.receiveShadow = !!receive;
    ctx.group.add(mesh);
    ctx.geoms.push(g);
    return mesh;
  }

  // ---------- chaussée (2 sens + bretelles) avec traces de roulement ----------
  buildRoad(ctx) {
    const { rows, B } = ctx;
    const base = rgb(0xffffff);
    // colonnes latérales (relatives au bord) avec assombrissement des bandes de roulement
    const colsFor = (E) => {
      const c = [[-MED - 0.05, 0.92]];
      const n = Math.max(2, Math.round((E - CFG.INNER_EDGE) / LW));
      c.push([CFG.INNER_EDGE - 0.2, 0.95]);
      for (let l = 0; l < n; l++) {
        const x0 = CFG.INNER_EDGE + l * LW;
        c.push([x0 + 0.55, 0.9], [x0 + 0.95, 0.8], [x0 + 1.75, 0.93], [x0 + 2.55, 0.8], [x0 + 2.95, 0.9]);
      }
      return c;
    };
    const cols = colsFor(4 * LW + CFG.INNER_EDGE);
    for (const side of [1, -1]) {
      // grille régulière : colonnes fixes rabattues sur le bord réel de la rangée
      let prev = null;
      for (const r of rows) {
        const E = side > 0 ? r.Em : r.Lft;
        const ids = [];
        const pts = cols.map(([x, k]) => (x < E - 0.25 ? [x, k] : [E, 0.97]));
        // v22 : bande dérasée / BAU : enrobé plus mat, salissures et gravillons accumulés au pied du dispositif
        const q0 = side > 0 ? r.ramps[0] : null, plein = q0 && (q0.parallel || q0.pave);   // v53 : voie accolée ou musoir → enrobé continu, pas d'accotement sale
        if (plein) pts.push([E, 0.95], [E + 0.05, 0.94], [E + 0.1, 0.93], [E + 0.15, 0.92]);
        else pts.push([E, 0.97], [E + 0.3, 0.9], [E + 0.5, 0.74], [E + (r.viaduct ? 1.0 : 1.3), 0.7]);
        for (const [x, k] of pts) {
          const lat = side * x;
          const p = P(r, lat, r.h);
          ids.push(B.road.v(p[0], p[1], p[2], lat / 8, r.s / 8, r.cover ? [k * .62, k * .53, k * .42] : r.ob ? [k * .9, k * .74, k * .58] : shade(base, k * r.tapis)));   // v30 : sous couverture, lumière sodium et non ciel ouvert
        }
        if (prev) for (let k = 0; k < ids.length - 1; k++) {
          if (side > 0) B.road.quad(prev[k], prev[k + 1], ids[k + 1], ids[k]);
          else B.road.quad(prev[k + 1], prev[k], ids[k], ids[k + 1]);
        }
        prev = ids;
      }
    }
    // bretelles (côté droit)
    for (const slot of [0, 1]) {
      band(B.road, rows,
        (r) => { const o = r.ramps[slot]; return o ? [r.Em + (o.pave && !o.parallel ? Math.max(0, o.ref - 0.2) : o.hach ? Math.min(o.gap - 0.6, o.mid + 0.1) : o.gap - (o.parallel ? 0.3 : 0.6)), o.pave && !o.parallel ? Math.min(o.hr, r.h) : o.hr, shade(base, 0.92 * r.tapis)] : null; },
        (r) => { const o = r.ramps[slot]; return o ? [r.Em + o.gap + o.w + 0.6, o.hr, shade(base, 0.86 * r.tapis)] : null; },
        base, 8, 8);
    }
    // patch de raccord sous les zones parallèles (évite les jours entre chaussée et voie)
  }

  // ---------- marquage au sol ----------
  paintLine(B, s0, s1, lat0, lat1, yOff = 0.015, hFn = null, col = null) {
    const t = this.track, p = this._p;
    const n = Math.max(1, Math.ceil((s1 - s0) / 2.5));
    let prev = null;
    const white = col || [1, 1, 1];
    for (let i = 0; i <= n; i++) {
      const s = s0 + ((s1 - s0) * i) / n;
      t.pointAt(s, p);
      const la = typeof lat0 === 'function' ? lat0(s) : lat0;
      const lb = typeof lat1 === 'function' ? lat1(s) : lat1;
      const y = (hFn ? hFn(s) : p.y) + yOff;
      const a = B.v(p.x + p.rx * la, y, p.z + p.rz * la, 0, s / 3, white);
      const b = B.v(p.x + p.rx * lb, y, p.z + p.rz * lb, 1, s / 3, white);
      if (prev) B.quad(prev[0], prev[1], b, a);
      prev = [a, b];
    }
  }

  // fine bande sombre en travers de la chaussée (joint de dilatation)
  jointAt(B, d, lat0, lat1, skew = 0, col = [0.05, 0.05, 0.06], wd = 0.1) {
    const t = this.track, p = this._p, n = skew ? 4 : 1; let prev = null;
    for (let i = 0; i <= n; i++) {
      const u = i / n, la = lat0 + (lat1 - lat0) * u, q = [];
      for (const ds of [0, wd]) { t.pointAt(d + ds + skew * (1 - u), p); q.push(B.v(p.x + p.rx * la, p.y + 0.0145, p.z + p.rz * la, u, ds ? 1 : 0, col)); }
      if (prev) B.quad(prev[0], q[0], q[1], prev[1]);
      prev = q;
    }
  }
  // joints d'ouvrage : [abscisse au bord droit, décalage au bord gauche] — partagé avec les sensations de conduite
  joints(s0, s1) {
    const t = this.track, out = JOINTS.filter(([d]) => d >= s0 && d < s1);
    for (let d = Math.ceil(s0 / 78) * 78; d < s1; d += 78) if ((t.onViaduct(d) || t.onBridge(d)) && !JOINTS.some(([q]) => Math.abs(q - d) < 70)) out.push([d, 0]);
    return out;
  }

  buildPaint(ctx) {
    const { s0, len, rows, B } = ctx;
    const t = this.track, P2 = B.paint, s1 = s0 + len, near = (a, b) => a < s1 && b > s0;
    const line = (a, b, f, w, yF = null) => { a = Math.max(a, s0); b = Math.min(b, s1); if (b - a > 0.05) this.paintLine(P2, a, b, (s) => f(s) - w / 2, (s) => f(s) + w / 2, 0.016, yF); };
    const dash = (a, b, on, per, f, w, yF) => { for (let d = a; d < b - 0.5; d += per) line(d, Math.min(d + on, b), f, w, yF); };
    const RL = this.ramps.list.filter((r) => r.d);
    // --- lignes entre files (relevé v53) : T1 3 m / 10 m décalées d'une ligne à l'autre ; tirets serrés puis ligne
    // continue entre les deux files de droite au droit de chaque bretelle ; aucune ligne de rive en section courante
    const tight = [];
    for (const r of RL) {
      const d = r.d, a = d.d ? d.d[0] : d.c ? d.c[0] : null; if (a == null) continue;
      const e = d.c ? d.c[1] : d.d[1]; if (!near(a, e)) continue;
      const k = d.k ?? t.lanesAt((a + e) / 2) - 1, f = () => CFG.INNER_EDGE + LW * k;
      tight.push([a, e, k]);
      if (d.d) dash(d.d[0], d.d[1], 3, 4.33, f, 0.19);
      if (d.c) line(d.c[0], d.c[1], f, 0.19);
    }
    for (const sg of [1, -1]) for (let k = 1; k < 4; k++) {
      const lat = CFG.INNER_EDGE + LW * k, ph = (k * 4.6 + (sg < 0 ? 2.1 : 0)) % 13;
      for (let d = Math.ceil((s0 - 3 - ph) / 13) * 13 + ph; d < s1; d += 13) {
        const m = d + 1.5;
        if (t.lanesAt(m) <= k || (sg > 0 && tight.some(([a, b, kk]) => kk === k && m > a - 2 && m < b + 2))) continue;
        line(d, d + 3, () => sg * lat, 0.16);
      }
    }
    // losanges de la voie réservée (voie de gauche, sens intérieur et extérieur)
    for (const sg of [1, -1]) for (let d = Math.ceil(s0 / 150) * 150; d < s1 - 5; d += 150) {
      const c = CFG.INNER_EDGE + LW / 2;
      const half = (s) => 0.55 * (1 - Math.abs((s - d - 2.5) / 2.5));
      this.paintLine(P2, d, d + 5, (s) => sg * (c - half(s) - 0.08), (s) => sg * (c - half(s) + 0.08));
      this.paintLine(P2, d, d + 5, (s) => sg * (c + half(s) - 0.08), (s) => sg * (c + half(s) + 0.08));
    }
    // flèches de sélection relevées
    const arrow = (d, c, yF) => {
      if (d < s0 || d + 5 > s1) return;
      const half = (s) => 0.5 * Math.max(0, 1 - (s - d - 3.2) / 1.8);
      this.paintLine(P2, d, d + 3.2, (s) => c(s) - 0.09, (s) => c(s) + 0.09, 0.017, yF);
      this.paintLine(P2, d + 3.2, d + 5, (s) => c(s) - half(s), (s) => c(s) + half(s), 0.017, yF);
    };
    for (const d of ARROWS) for (let k = 0; k < 3; k++) arrow(d, () => CFG.INNER_EDGE + LW * (k + 0.5));
    // --- bretelles, une par une : musoir (triangle plein, chevrons, hachures), rives, tirets larges, axe des bretelles à deux files
    for (const r of RL) {
      if (!near(Math.min(r.s0, r.d.t ? r.d.t[0] : r.s0), Math.max(r.s1, r.d.t ? r.d.t[1] : r.s1))) continue;
      const d = r.d, X = r.kind === 'X', dir = X ? 1 : -1, memo = new Map();
      const G = (s) => { const k = Math.round(s * 20); let o = memo.get(k); if (o === undefined) { const h = t.elevationAt(s); o = this.ramps.one(r, s, h); if (o) o.Em = t.mainEdgeAt(s); memo.set(k, o); } return o; };
      const at = (vv) => r.n + dir * vv, seg = (v0, v1, f, w, yF) => { const a = at(v0), b = at(v1); line(Math.min(a, b), Math.max(a, b), f, w, yF); };
      const hrF = (s) => { const o = G(s); return o ? o.hr : t.elevationAt(s); };
      const inL = (s) => { const o = G(s); return o ? o.Em + o.gap : t.mainEdgeAt(s); };
      const quad = (pts) => { const q = pts.map(([s, l]) => { const pp = this._p; t.pointAt(s, pp); return P2.v(pp.x + pp.rx * l, hrF(s) + 0.017, pp.z + pp.rz * l, 0.5, s / 3, [1, 1, 1]); }); P2.quad(q[0], q[1], q[2], q[3]); };
      const inside = (s) => s >= s0 && s < s1;
      // tirets larges entre la chaussée et la bretelle accolée, puis ligne pleine jusqu'à la pointe
      if (d.t) dash(d.t[0], d.t[1], 3, 6.5, (s) => t.mainEdgeAt(s), 0.3);
      if (d.lead) line(d.lead[0], d.lead[1], (s) => t.mainEdgeAt(s), 0.22);
      const B1 = Math.min(r.B, 400);
      // rive de la chaussée le long du musoir, puis sur une quarantaine de mètres le long du muret
      seg(-1.5, B1 + (X ? 42 : 55), (s) => t.mainEdgeAt(s) - 0.05, 0.24);
      // rive gauche de la bretelle
      seg(0, Math.min(r.div, B1 + (d.h || 0) + (X ? 60 : 30)), (s) => inL(s) + 0.05, 0.24, hrF);
      // remplissage du musoir
      const Z = d.z, fill = Z === 'tri' ? Math.min(B1 - 1, 24) : Z === 'diag' ? 6 : Z === '' ? 5 : null;
      const vFill = fill ?? (() => { let v = 1; while (v < B1 - 2) { const o = G(at(v)); if (!o || o.gap > 0.95) break; v += 0.5; } return Math.min(v, 14); })();
      { const a = at(0), b = at(vFill), lo = Math.min(a, b), hi = Math.max(a, b); if (near(lo, hi)) this.paintLine(P2, Math.max(lo, s0), Math.min(hi, s1), (s) => t.mainEdgeAt(s), (s) => inL(s), 0.016); }
      const TH = 0.62, SL = 1.9;
      const stripe = (s, l0, l1, sgn = 1) => { const dl = l1 - l0; if (dl < 0.25) return; const e = Math.abs(dl) * SL; quad(sgn > 0 ? [[s, l0], [s + TH, l0], [s + TH + e, l1], [s + e, l1]] : [[s + e, l0], [s + e + TH, l0], [s + TH, l1], [s, l1]]); };
      if (Z === 'chev' || Z === 'hach') {
        for (let v = vFill + 1.4; v < B1 - 2.5; v += 4.3) {
          const s = at(v); if (!inside(s)) continue; const o = G(s); if (!o) continue;
          const m = o.Em + o.gap / 2, h = o.gap / 2 - 0.12; if (h < 0.3) continue;
          const o2 = G(s + h * SL) || o, l1 = Math.min(m + h, o2.Em + o2.gap - 0.05);   // pointe vers l'amont, branches vers l'aval
          quad([[s, m], [s + TH, m], [s + TH + (l1 - m) * SL, l1], [s + (l1 - m) * SL, l1]]);
          quad([[s + h * SL, m - h], [s + h * SL + TH, m - h], [s + TH, m], [s, m]]);
        }
      } else if (Z === 'diag') for (let v = vFill + 1.5; v < B1 - 3; v += 4) { const s = at(v); if (!inside(s)) continue; const o = G(s); if (o) stripe(s, o.Em + 0.1, o.Em + o.gap - 0.1, -1); }
      // bande hachurée le long du muret (entrées) : obliques entre le muret et la rive de la bretelle, terminée en biseau plein
      if (d.h) {
        for (let v = B1 + 1; v < B1 + d.h - 12; v += 4.3) {
          const s = at(v) - 2; if (!inside(s)) continue; const o = G(s); if (!o || o.parallel) continue;
          const l0 = o.Em + (o.phys ? o.mid + 0.42 : 0.15), o2 = G(s + (o.gap - (l0 - o.Em)) * SL) || o; stripe(s, l0, Math.min(o.Em + o.gap, o2.Em + o2.gap) - 0.04);
        }
        const a = at(B1 + d.h), b = at(B1 + d.h - 13); if (near(a, b)) this.paintLine(P2, Math.max(a, s0), Math.min(b, s1), (s) => { const o = G(s); return inL(s) - Math.min(o ? (o.gap - o.mid) * 0.7 : 0, 1.1) * Math.max(0, (s - a) / 13); }, inL, 0.017, hrF);
      }
      // axe des bretelles à deux files
      const V0 = X ? Math.max(6, B1 * 0.5) : B1 + 20;
      for (let s = Math.ceil((s0 - 3) / 13) * 13; s < s1; s += 13) { const o = G(s + 1.5), vv = dir * (s - r.n); if (!o || o.w < 5.6 || (vv > 0 ? vv < V0 : r.W < 6)) continue; line(s, s + 3, (q) => { const g = G(q) || o; return g.Em + g.gap + g.w / 2; }, 0.15, hrF); }
      for (const q of RAMP_ARROWS[r.K] || []) arrow(q, (s) => { const o = G(s); return o ? o.Em + o.gap + (o.w > 5.6 ? o.w * 0.74 : o.w / 2) : 0; }, hrF);
    }
    // grilles d'avaloir le long du caniveau central et de la rive droite, tampons de regard dans les voies
    {
      const dk = [0.07, 0.07, 0.08], mh = [0.1, 0.1, 0.11];
      for (let d = Math.ceil(s0 / 23) * 23; d < s1; d += 23) {
        if (t.coverAt(d) || t.onBridge(d)) continue;
        for (const sg of [1, -1]) {
          const cell = ((Math.floor(d / 23) * 5 + (sg > 0 ? 2 : 0)) % 4);
          if (cell === 0) this.paintLine(P2, d, d + 0.55, sg * (CFG.INNER_EDGE - 0.75), sg * (CFG.INNER_EDGE - 0.15), 0.016, null, dk);
          else if (cell === 1) this.paintLine(P2, d, d + 0.55, (s) => sg * (t.mainEdgeAt(s) - 0.65), (s) => sg * (t.mainEdgeAt(s) - 0.05), 0.016, null, dk);
        }
      }
      for (let d = Math.ceil(s0 / 140) * 140; d < s1; d += 140) {
        if (t.coverAt(d) || t.onBridge(d)) continue;
        const k = (Math.floor(d / 140) * 7) % 4, sg = (Math.floor(d / 140) % 2) ? 1 : -1;
        const lat = CFG.INNER_EDGE + LW * (0.5 + (k % Math.max(1, t.lanesAt(d) - 0)));
        this.paintLine(P2, d, d + 0.62, sg * (lat - 0.31), sg * (lat + 0.31), 0.017, null, mh);
      }
    }
    // v53 : reprises d'enrobé (tranchées et rustines plus sombres), quelques-unes par kilomètre
    for (let k = Math.floor(s0 / 110); k * 110 < s1; k++) {
      const h = Math.imul(k + 31, 2654435761) >>> 0; if (h % 100 > 55) continue;
      const d = k * 110 + (h >>> 9) % 90, ln = 2.5 + ((h >>> 16) % 90) / 10, sg = (h >>> 5) & 1 ? 1 : -1;
      if (d < s0 || d + ln > s1 || t.coverAt(d) || t.onBridge(d) || t.onViaduct(d)) continue;
      const l = CFG.INNER_EDGE + LW * ((h >>> 12) % t.lanesAt(d)) + 0.3 + ((h >>> 20) % 10) / 10, w = 0.9 + ((h >>> 24) % 12) / 10, c = 0.13 + ((h >>> 28) % 4) * 0.012;
      this.paintLine(P2, d, d + ln, sg * l, sg * (l + w), 0.0125, null, [c, c, c * 1.03]);
    }
    // joints de dilatation des ouvrages : béton clair, souvent en biais (positions relevées, complétées hors relevé)
    for (const [d, e] of this.joints(s0, s1)) for (const sg of [1, -1]) this.jointAt(P2, d, sg * CFG.INNER_EDGE, sg * t.mainEdgeAt(d), sg > 0 ? e : -e, [0.42, 0.42, 0.4], 0.32);
    // v23 : raccords d'enrobé (reprises de chaussée) sur les sections courantes
    for (const d of this.seams(s0, s1)) for (const sg of [1, -1]) this.jointAt(P2, d, sg * CFG.INNER_EDGE, sg * t.mainEdgeAt(d));
    // v23 : flaques dans les ornières et le long des rives (miroir visible sous la pluie)
    for (const q of this.puddles(s0, s1)) {
      for (const sg of [1, -1]) {
        const n = 12, c = [1, 1, 1];
        const ids = [];
        for (let i = 0; i < n; i++) {
          const a = (i / n) * Math.PI * 2;
          const rr = 1 + 0.18 * Math.sin(a * 3 + q.s) + 0.1 * Math.cos(a * 5 + q.lat);
          const ds = Math.cos(a) * q.len / 2 * rr, dl = Math.sin(a) * q.wid / 2 * rr;
          const pp = this._p; t.pointAt(q.s + ds, pp);
          const lat = sg * (q.lat + dl);
          ids.push(B.puddle.v(pp.x + pp.rx * lat, pp.y + 0.012, pp.z + pp.rz * lat, 0, 0, c));
        }
        const pp = this._p; t.pointAt(q.s, pp);
        const ctr = B.puddle.v(pp.x + pp.rx * sg * q.lat, pp.y + 0.012, pp.z + pp.rz * sg * q.lat, 0, 0, c);
        for (let i = 0; i < n; i++) { if (sg > 0) B.puddle.tri(ctr, ids[(i + 1) % n], ids[i]); else B.puddle.tri(ctr, ids[i], ids[(i + 1) % n]); }
      }
    }
  }

  // ---------- séparateur central : DBA simple ou double avec bande plantée (relevé v12) ----------
  // v23 : reprises d'enrobé (joints transversaux) hors ouvrages — partagé avec les sensations de conduite
  seams(s0, s1) {
    const t = this.track, out = [];
    for (let k = Math.floor(s0 / 90); k * 90 < s1; k++) {
      const h = Math.imul(k, 2654435761) >>> 0;
      if (h % 3) continue;
      const d = k * 90 + (h >>> 8) % 50;
      if (d < s0 || d >= s1 || t.coverAt(d) || t.onViaduct(d) || t.onBridge(d)) continue;
      out.push(d);
    }
    return out;
  }
  // v23 : flaques déterministes (ornières, rives) : {s, lat, len, wid} — côté joueur lat > 0
  puddles(s0, s1) {
    const t = this.track, out = [];
    for (let k = Math.floor(s0 / 47); k * 47 < s1; k++) {
      const h = Math.imul(k + 7, 2246822519) >>> 0;
      if (h % 100 > 42) continue;
      const s = k * 47 + (h >>> 7) % 40;
      if (s < s0 || s >= s1 || t.coverAt(s) || t.coverAt(s + 4)) continue;
      const kind = (h >>> 12) % 3, lanes = t.lanesAt(s);
      let lat;
      if (kind === 0) lat = t.mainEdgeAt(s) - 0.7;
      else if (kind === 1) lat = CFG.INNER_EDGE + LW * (((h >>> 14) % lanes) + 0.5) + (((h >>> 18) & 1) ? 0.78 : -0.78);
      else lat = CFG.INNER_EDGE + 0.35;
      out.push({ s, lat, len: 1.6 + ((h >>> 20) % 32) / 10, wid: 0.55 + ((h >>> 25) % 7) / 10 });
    }
    return out;
  }
  medianHalf(r) {
    if (r._mc !== undefined) return r._mc;
    let k = 0;
    for (const ds of [-36, -24, -12, 0, 12, 24, 36]) k += this.survey.wideMedian(r.s + ds) ? 1 : 0;
    return (r._mc = 0.8 * smoothstep(0, 1, k / 7));
  }
  buildMedian(ctx) {
    const { rows, B } = ctx;
    const c = rgb(0xd8d6cf), cd = rgb(0xb8b6ae);
    const prof = [[-MED, 0, cd], [-0.26, 0.08, c], [-0.1, 0.27, c], [-0.085, 0.82, c], [0.085, 0.82, c], [0.1, 0.27, c], [0.26, 0.08, c], [MED, 0, cd]];
    for (const sg of [1, -1]) {
      for (let k = 0; k < prof.length - 1; k++) {
        const a = prof[k], b = prof[k + 1];
        band(B.gba, rows, (r) => [a[0] + sg * this.medianHalf(r), r.h + a[1], a[2]], (r) => [b[0] + sg * this.medianHalf(r), r.h + b[1], b[2]], c, 4, 1);
      }
    }
    // bande plantée (herbes folles, arbustes) entre les deux DBA
    band(B.grass, rows, (r) => (this.medianHalf(r) > 0.42 ? [-(this.medianHalf(r) - 0.26), r.h + 0.1] : null),
      (r) => (this.medianHalf(r) > 0.42 ? [this.medianHalf(r) - 0.26, r.h + 0.1] : null), rgb(0xd8e0c0), 3, 3);
  }

  // bande segmentée : chaque intervalle entre deux rangées prend la vue d'atlas de la rangée amont
  // (permet de changer de matériau le long du tracé sans trou)
  segBand(rows, viewFn, fA, fB, color, su = 4, sv = 4) {
    for (let i = 0; i < rows.length - 1; i++) {
      const r0 = rows[i], r1 = rows[i + 1];
      const V = viewFn(r0);
      if (!V) continue;
      const a0 = fA(r0), b0 = fB(r0), a1 = fA(r1), b1 = fB(r1);
      if (!a0 || !b0 || !a1 || !b1) continue;
      const pa0 = P(r0, a0[0], a0[1]), pb0 = P(r0, b0[0], b0[1]), pa1 = P(r1, a1[0], a1[1]), pb1 = P(r1, b1[0], b1[1]);
      const d0 = Math.hypot(b0[0] - a0[0], b0[1] - a0[1]), d1 = Math.hypot(b1[0] - a1[0], b1[1] - a1[1]);
      const i0 = V.v(pa0[0], pa0[1], pa0[2], r0.s / su, 0, color), i1 = V.v(pb0[0], pb0[1], pb0[2], r0.s / su, d0 / sv, color);
      const i2 = V.v(pb1[0], pb1[1], pb1[2], r1.s / su, d1 / sv, color), i3 = V.v(pa1[0], pa1[1], pa1[2], r1.s / su, 0, color);
      V.quad(i0, i3, i2, i1);
    }
  }
  // garde-corps ajouré (barreaudage, balustrade, grillage, haie) : bande verticale de hauteur h
  railBand(view, rows, on, lat, y0, h, col, tileW = 2) {
    band(view, rows, (r) => (on(r) ? [lat(r), y0(r), col] : null), (r) => (on(r) ? [lat(r), y0(r) + h, col] : null), col, tileW, h * 1.006);
  }

  // décalques de graffitis le long d'une paroi : prob(r) en %, lat(r), base(r)/top(r) = bas/haut de paroi
  decals(ctx, rows, side, prob, lat, base, top) {
    const t = this.track, G = ctx.graf;
    for (const r of rows) {
      const pr = prob(r);
      if (!pr) continue;
      const blk = Math.floor(r.s / 6.5);
      const key = side > 0 ? '_gbR' : '_gbL';
      if (blk === r[key]) continue;
      const hsh = ((blk * 2654435761 + (side > 0 ? 977 : 31)) >>> 0);
      if (hsh % 100 >= pr || Math.abs(r.s - blk * 6.5) > 3.5) continue;
      r[key] = blk;
      const b0 = base(r), b1 = top(r), room = b1 - b0;
      if (room < 1.2) continue;
      const piece = (hsh >>> 8) % 16, w = Math.min(4.5 + ((hsh >>> 4) % 40) / 10, room * 2.2), hgt = w * 0.5;
      const yc = b0 + Math.min(Math.max(0.35 + hgt / 2, room * (0.3 + ((hsh >>> 12) % 10) / 40)), b1 - hgt / 2 - 0.15);
      const pa = {}, pb = {};
      t.pointAt(r.s, pa); t.pointAt(r.s + w, pb);
      const la = lat(r), u0 = (piece % 4) / 4, v0 = 1 - (((piece / 4) | 0) + 1) / 4, col = [1, 1, 1];
      const ia = G.v(pa.x + pa.rx * la, yc - hgt / 2, pa.z + pa.rz * la, u0, v0, col);
      const ib = G.v(pb.x + pb.rx * la, yc - hgt / 2, pb.z + pb.rz * la, u0 + 0.25, v0, col);
      const ic = G.v(pb.x + pb.rx * la, yc + hgt / 2, pb.z + pb.rz * la, u0 + 0.25, v0 + 0.25, col);
      const id = G.v(pa.x + pa.rx * la, yc + hgt / 2, pa.z + pa.rz * la, u0, v0 + 0.25, col);
      G.quad(ia, ib, ic, id);
    }
  }

  // garde-corps ajouré vertical entre deux points (x,z) du monde : base y0, hauteur h
  railQuad(view, a, b, y0, h, col, tileW = 2) {
    const l = Math.hypot(b[0] - a[0], b[1] - a[1]) / tileW;
    const i0 = view.v(a[0], y0, a[1], 0, 0, col), i1 = view.v(b[0], y0, b[1], l, 0, col);
    const i2 = view.v(b[0], y0 + h, b[1], l, 0.995, col), i3 = view.v(a[0], y0 + h, a[1], 0, 0.995, col);
    view.quad(i0, i1, i2, i3);
  }

  // ---------- un côté (sens intérieur à droite : side=+1) — profil relevé sur Street View ----------
  buildSide(ctx, side) {
    const { rows, B } = ctx;
    const t = this.track;
    const E = (r) => (side > 0 ? r.R : r.Lft);
    const H = (r) => (side > 0 ? r.RH : r.LH);
    const L = (v) => side * v;
    const SV = (r) => (side > 0 ? (r.svR || (r.svR = this.survey.side(r.s, 1))) : (r.svG || (r.svG = this.survey.side(r.s, -1))));
    const trench = (r) => H(r) < -0.35 || r.cover;
    const via = (r) => r.viaduct && H(r) > 2;
    const emb = (r) => !trench(r) && !via(r) && H(r) > 0.35;
    const flat = (r) => !trench(r) && !via(r) && !emb(r);
    const slope = (r) => trench(r) && !r.cover && SV(r).wall === 'talus';
    const deep = (r) => slope(r) && H(r) < -1.2;
    const NOISE = { beige: ['ecranBeige', 4.0], blanc: ['blanc', 3.4], brique: ['brique', 3.6], tole: ['tole', 3.6], lames: ['lames', 4.2], vert: ['vert', 4.6], medaillons: ['medaillons', 4.2],
      // v17
      cadreRouge: ['cadreRouge', 3.4], persiennes: ['persiennes', 4.8], toleBrune: ['toleBrune', 3.4], jambes: ['jambes', 3.6], ondule: ['ondule', 5.2],
      onduleVert: ['onduleVert', 5.2], hublots: ['hublots', 3.4], redents: ['redents', 4.4], vitre: ['vitre', 3.2] };
    const RAILC = { grilleVerte: rgb(0x5d8a72), grilleNoire: rgb(0x23272a), grilleGrise: rgb(0x8d959b), grilleBlanche: rgb(0xe6e8e6) };
    const screen = (r) => { const v = SV(r); return v.screen || (v.wall === 'talus' ? 'talus' : 'grilleVerte'); };
    const gbaC = rgb(0xd2d0c8);

    // 1. dispositif de retenue : DBA/muret béton, glissière en W là où elle a été relevée
    const gbaProf = [[0.0, 0.0], [0.05, 0.08], [0.2, 0.25], [0.21, 0.82], [0.4, 0.82], [0.4, 0]];
    const wbeam = (r) => !trench(r) && !via(r) && screen(r) === 'glissiere';
    const muret = (r) => trench(r) || (!via(r) && !wbeam(r));
    for (let k = 0; k < gbaProf.length - 1; k++) {
      const a = gbaProf[k], b = gbaProf[k + 1];
      band(B.gba, rows, (r) => (muret(r) ? [L(E(r) + 0.55 + a[0]), H(r) + a[1], gbaC] : null),
        (r) => (muret(r) ? [L(E(r) + 0.55 + b[0]), H(r) + b[1], gbaC] : null), gbaC, 4, 1);
    }
    const steel = rgb(0xaeb3b8), steelD = rgb(0x7d8288);
    band(B.metal, rows, (r) => (wbeam(r) ? [L(E(r) + 0.75), H(r) + 0.48, steelD] : null), (r) => (wbeam(r) ? [L(E(r) + 0.7), H(r) + 0.6, steel] : null), steel, 4, 1);
    band(B.metal, rows, (r) => (wbeam(r) ? [L(E(r) + 0.7), H(r) + 0.6, steel] : null), (r) => (wbeam(r) ? [L(E(r) + 0.75), H(r) + 0.76, steelD] : null), steel, 4, 1);
    for (const r of rows) if (wbeam(r)) boxAt(B.metal, r, L(E(r) + 0.85), H(r), 0.12, 0.72, 0.12, steelD);

    // 2. tranchée : mur vertical au parement relevé, ou muret + talus (bois de Boulogne, Asnières, Bagnolet)
    const wallX = (r) => E(r) + 1.25;
    const topY = (r) => Math.max(H(r) + 0.95, 1.0 * smoothstep(0, -1.6, H(r)));
    const slopeTop = (r) => wallX(r) + 0.3 + (-H(r) - 1.1) * 1.55;
    const wallC = rgb(0xffffff);
    const wallView = (r) => (trench(r) && !slope(r) ? (B.mat[SV(r).wall] || (r.cover ? B.mat.beige : B.mat.beton)) : null);
    this.segBand(rows, wallView, (r) => [L(wallX(r)), H(r)], (r) => [L(wallX(r)), r.cover ? r.h + CEIL : topY(r)], wallC, 6, 6);
    // muret + talus enherbé (ou lierre) jusqu'au niveau de la ville
    band(B.gba, rows, (r) => (slope(r) ? [L(wallX(r)), H(r)] : null), (r) => (slope(r) ? [L(wallX(r)), H(r) + 1.1] : null), gbaC, 4, 1);
    band(B.gba, rows, (r) => (slope(r) ? [L(wallX(r)), H(r) + 1.1] : null), (r) => (slope(r) ? [L(wallX(r) + 0.3), H(r) + 1.1] : null), gbaC, 4, 1);
    this.segBand(rows, (r) => (deep(r) ? (SV(r).veg === 'lierre' ? B.ivy : B.grass) : null),
      (r) => [L(wallX(r) + 0.3), H(r) + 1.1], (r) => [L(slopeTop(r)), 0.02], rgb(0xffffff), 6, 6);
    // couronnement béton clair (murs verticaux)
    const crownOn = (r) => trench(r) && !r.cover && !slope(r);
    band(B.gba, rows, (r) => (crownOn(r) ? [L(wallX(r)), topY(r)] : null), (r) => (crownOn(r) ? [L(wallX(r) + 0.45), topY(r)] : null), gbaC, 4, 1);
    band(B.gba, rows, (r) => (crownOn(r) ? [L(wallX(r) + 0.45), topY(r)] : null), (r) => (crownOn(r) ? [L(wallX(r) + 0.45), Math.min(0, topY(r))] : null), gbaC, 4, 1);
    // garde-corps de tête : balustrade (Italie, Châtillon, Dorée), barreaudage, ou grillage par défaut
    const crown = (r) => (crownOn(r) && H(r) < -2 ? (SV(r).crown || 'grillage') : null);
    band(B.gba, rows, (r) => (crown(r) === 'balustrade' ? [L(wallX(r) + 0.02), topY(r)] : null), (r) => (crown(r) === 'balustrade' ? [L(wallX(r) + 0.02), topY(r) + 0.18] : null), gbaC, 4, 1);
    this.railBand(B.balus, rows, (r) => crown(r) === 'balustrade', (r) => L(wallX(r) + 0.22), (r) => topY(r) + 0.18, 0.95, rgb(0xd7cfbf), 2);
    this.railBand(B.bars, rows, (r) => crown(r) === 'grille', (r) => L(wallX(r) + 0.22), (r) => topY(r), 1.1, RAILC.grilleVerte, 2);
    this.railBand(B.chain, rows, (r) => crown(r) === 'grillage', (r) => L(wallX(r) + 0.6), () => 0, 2.0, rgb(0x46564b), 2.5);
    // graffitis en décalques (positions et pièces variées) : béton des tranchées et des couvertures
    const TAGW = { beton: 30, beige: 36, dalles: 40, caissons: 32, fresque: 14 };   // v26 : un peu plus de tags
    this.decals(ctx, rows, side, (r) => (trench(r) && !slope(r) ? TAGW[SV(r).wall || 'beton'] || 0 : 0), (r) => L(wallX(r) - 0.04),
      (r) => Math.max(r.h, H(r)), (r) => (r.cover ? r.h + CEIL - 0.6 : topY(r)));
    // lierre retombant : partout où il a été relevé, ponctuellement ailleurs
    const ivyOn = (r) => crownOn(r) && H(r) < -3 && (SV(r).veg === 'lierre' || ((Math.floor(r.s / 60) * 7 + (side > 0 ? 3 : 0)) % 5 < 2));
    band(B.ivy, rows, (r) => (ivyOn(r) ? [L(wallX(r) - 0.06), topY(r) - 0.1] : null),
      (r) => (ivyOn(r) ? [L(wallX(r) - 0.08), topY(r) - (SV(r).veg === 'lierre' ? 2.6 : 1.6) - ((r.s * 13.7) % 1.3)] : null), rgb(0xffffff), 3, 3);

    // 3. viaduc : parapet béton + garde-corps à barreaudage (vert le plus souvent) ou écran
    const parX = (r) => E(r) + 0.6;
    band(B.gba, rows, (r) => (via(r) ? [L(parX(r)), H(r)] : null), (r) => (via(r) ? [L(parX(r)), H(r) + 0.95] : null), gbaC, 4, 1);
    band(B.gba, rows, (r) => (via(r) ? [L(parX(r)), H(r) + 0.95] : null), (r) => (via(r) ? [L(parX(r) + 0.45), H(r) + 0.95] : null), gbaC, 4, 1);
    band(B.gba, rows, (r) => (via(r) ? [L(parX(r) + 0.45), H(r) + 0.95] : null), (r) => (via(r) ? [L(parX(r) + 0.45), H(r) - 1.7] : null), rgb(0xc6c3ba), 4, 2);
    const railC = (r) => RAILC[screen(r)] || RAILC.grilleVerte;
    const railOnVia = (r) => via(r) && !NOISE[screen(r)];
    for (const key in RAILC) {
      this.railBand(B.bars, rows, (r) => railOnVia(r) && (railC(r) === RAILC[key]), (r) => L(parX(r) + 0.25), (r) => H(r) + 0.95, 1.05, RAILC[key], 2);
    }

    // 4. talus enherbé (remblai)
    band(B.grass, rows, (r) => (emb(r) ? [L(E(r) + 1.0), H(r)] : null), (r) => (emb(r) ? [L(E(r) + 1.0 + H(r) * 1.7), 0.02] : null), rgb(0xffffff), 6, 6);

    // 5. hors tranchée : écrans antibruit relevés, garde-corps sur muret, grillage, haies
    const nKey = (r) => (!trench(r) ? NOISE[screen(r)] : null);
    const nwX = (r) => (via(r) ? parX(r) + 0.2 : E(r) + 1.5);
    const nwY0 = (r) => (via(r) ? H(r) + 0.95 : H(r));
    const nwH = (r) => { const k = nKey(r); const h = k ? k[1] : 3.6; return via(r) ? Math.min(3.0, h) : h; };
    this.segBand(rows, (r) => (nKey(r) ? B.mat[nKey(r)[0]] : null), (r) => [L(nwX(r)), nwY0(r)],
      (r) => [L(nwX(r) + (screen(r) === 'lames' ? 0.9 : 0)), nwY0(r) + nwH(r)], rgb(0xffffff), 4, 4);
    // tags sur les écrans (panneaux blancs très tagués, béton beige, briques, tôle)
    const TAGN = { blanc: 55, ecranBeige: 18, brique: 22, tole: 14, medaillons: 8, lames: 10, hublots: 30, cadreRouge: 10, jambes: 14 };
    this.decals(ctx, rows, side, (r) => (nKey(r) && !(via(r) && screen(r) === 'lames') && screen(r) !== 'lames' ? TAGN[nKey(r)[0]] || 0 : 0), (r) => L(nwX(r) - 0.05),
      (r) => nwY0(r), (r) => nwY0(r) + nwH(r));
    // chaperon sombre en tête d'écran
    band(B.metal, rows, (r) => (nKey(r) ? [L(nwX(r) + (screen(r) === 'lames' ? 0.9 : 0) - 0.1), nwY0(r) + nwH(r)] : null),
      (r) => (nKey(r) ? [L(nwX(r) + (screen(r) === 'lames' ? 0.9 : 0) + 0.1), nwY0(r) + nwH(r)] : null), rgb(0x6c6e70), 4, 1);
    const groundRail = (r) => !trench(r) && !via(r) && RAILC[screen(r)];
    for (const key in RAILC) {
      this.railBand(B.bars, rows, (r) => groundRail(r) === RAILC[key], (r) => L(E(r) + 0.85), (r) => H(r) + 0.82, 1.05, RAILC[key], 2);
    }
    this.railBand(B.chain, rows, (r) => !trench(r) && !via(r) && screen(r) === 'grillage', (r) => L(E(r) + 1.6), (r) => H(r), 2.0, rgb(0x4b6a52), 2.5);
    const hedge = (r) => !trench(r) && !via(r) && !nKey(r) && ['haieRouge', 'lierre', 'arbustes'].includes(SV(r).veg);
    for (const [k, c] of [['haieRouge', rgb(0xb0533c)], ['lierre', rgb(0x5d7d48)], ['arbustes', rgb(0x7f9a5c)]]) {
      this.railBand(B.hedge, rows, (r) => hedge(r) && SV(r).veg === k, (r) => L(E(r) + 1.7), (r) => (emb(r) ? H(r) - 0.6 : H(r)), 1.9, c, 3);
    }

    // 5 bis. paroi de fond (terre) derrière les ouvrages en contrebas : aucun jour possible
    band(B.wall, rows, (r) => (r.h < -0.8 && !slope(r) ? [L(E(r) + 1.75), Math.min(r.h, H(r)) - 0.3] : null), (r) => (r.h < -0.8 && !slope(r) ? [L(E(r) + 1.75), -0.04] : null), rgb(0x8a857c), 11, 7);

    // 6. sol de la ville : grille colorée par l'occupation du sol réelle
    const offs = [0, 3, 8, 16, 28, 45, 70, 105, 150, 210, 290];
    const lu = this.scenery.landuse;
    const LUC = {
      wood: 0x4b6a3a, park: 0x6f9a4f, pitch: 0x7fae4a, cemetery: 0x8d9a7e, rail: 0x7d6e5f,
      urban: 0x8f8c86, water: 0x2f4552, null: 0x9a978f,
    };
    let prev = null;
    for (const r of rows) {
      let x0, y0;
      if (slope(r)) { x0 = deep(r) ? slopeTop(r) : wallX(r) + 0.3; y0 = deep(r) ? 0.02 : H(r) + 1.1; }
      else if (trench(r)) { x0 = wallX(r) + 0.45; y0 = Math.min(0, topY(r)); }
      else if (via(r)) { x0 = 0; y0 = 0; }
      else if (emb(r)) { x0 = E(r) + 1.0 + H(r) * 1.7; y0 = 0.02; }
      else { x0 = E(r) + 1.05; y0 = Math.min(H(r), 0.02); }
      const ids = [];
      for (let k = 0; k < offs.length; k++) {
        const lat = L(x0 + offs[k]);
        const p = P(r, lat, y0);
        let kind = k === 0 ? null : lu.at(p[0], p[2]);
        let y = k === 0 ? y0 : 0;
        if (kind === 'water') y = -3.6;
        if (k > 0 && k < 4 && (SV(r).veg === 'bois' || t.woodAt(r.s)) && kind !== 'water') kind = 'wood';
        const col = rgb(LUC[kind] ?? LUC.null);
        const jitter = 0.9 + ((Math.sin(p[0] * 0.13) + Math.cos(p[2] * 0.11)) * 0.05);
        ids.push(B.ground.v(p[0], y, p[2], p[0] / 12, p[2] / 12, shade(col, jitter)));
      }
      if (prev) for (let k = 0; k < ids.length - 1; k++) B.ground.quad(prev[k], prev[k + 1], ids[k + 1], ids[k]);
      prev = ids;
    }
  }

  // ---------- v22 : bande d'arrêt d'urgence / bande dérasée de droite ----------
  // Ce qu'on y voit vraiment : débris de pneus éclatés, enjoliveurs, bouteilles et cartons,
  // morceaux de pare-chocs, gravillons ; catadioptres sur la DBA ; tous les ~ 2 km un refuge
  // marqué par une bordure jaune. Purement visuel (rien qui bloque la roue).
  buildShoulder(ctx) {
    const { rows, B } = ctx;
    const rand = rng(ctx.idx * 7727 + 911);   // tirage propre : ne décale pas le reste du décor
    const tire = rgb(0x18191b), plast = [rgb(0x2a2c30), rgb(0x6c7076), rgb(0xb8bcc2), rgb(0x8a1f1a), rgb(0x2d4f8a)];
    const card = rgb(0x9a7b52), bottle = [rgb(0x2f6b3a), rgb(0xd8e4ea), rgb(0x6b3a1e)];
    const refl = rgb(0xf0f0ea), reflA = rgb(0xe8a01a);
    for (const side of [1, -1]) {
      for (const r of rows) {
        const E = side > 0 ? r.R : r.Lft, H = side > 0 ? r.RH : r.LH;
        const via = r.viaduct && H > 2;
        const L = (v) => side * v;
        // catadioptres sur la DBA / le parapet tous les 10 m (blancs, orange en sortie)
        if (Math.round(r.s) % 10 === 0) {
          const off = via ? 0.6 : 0.55 + 0.21;
          boxAt(B.metal, r, L(E + off - 0.02), H + 0.62, 0.03, 0.06, 0.12, r.ramps.some((o) => !o.parallel) ? reflA : refl);
        }
        const u = rand();
        if (u > 0.38) continue;
        const lat = E + 0.08 + rand() * 0.4, yaw = rand() * Math.PI;
        if (u < 0.12) {          // lambeau de bande de roulement (pneu de poids lourd éclaté)
          const l = 0.35 + rand() * 0.9;
          boxAt(B.metal, r, L(lat), H + 0.005, 0.12 + rand() * 0.1, 0.025, l, tire, 1, yaw);
          if (rand() < 0.5) boxAt(B.metal, r, L(lat + 0.1), H + 0.005, 0.08, 0.02, l * 0.5, tire, 1, yaw + 0.6);
        } else if (u < 0.2) {    // éclat de pare-chocs / enjoliveur
          if (rand() < 0.5) { const q = P(r, L(lat), H + 0.01); cylinder(B.metal, q[0], q[1], q[2], 0.18, 0.18, 0.02, 10, plast[2]); }
          else boxAt(B.metal, r, L(lat), H + 0.005, 0.25 + rand() * 0.3, 0.03, 0.12 + rand() * 0.2, plast[(rand() * plast.length) | 0], 1, yaw);
        } else if (u < 0.3) {    // bouteilles, canettes
          const n = 1 + ((rand() * 3) | 0);
          for (let k = 0; k < n; k++) boxAt(B.metal, r, L(lat + (rand() - 0.5) * 0.3), H + 0.005, 0.07, 0.07, 0.24, bottle[(rand() * bottle.length) | 0], 1, rand() * Math.PI);
        } else {                 // carton aplati, sac plastique
          boxAt(B.metal, r, L(lat), H + 0.005, 0.3 + rand() * 0.3, 0.012, 0.3 + rand() * 0.4, rand() < 0.6 ? card : plast[2], 1, yaw);
        }
      }
    }
  }

  // ---------- bretelles : séparations et murs entre chaussée et bretelle ----------
  buildRampStructures(ctx) {
    const { rows, B } = ctx;
    const gbaC = rgb(0xd2d0c8), herbeV = (r) => (inReal(r.s) && r.viaduct ? B.gba : B.grass);
    for (let slot = 0; slot < 2; slot++) {
      const o = (r) => r.ramps[slot];
      const sep = (r) => { const q = o(r); return this.ramps.hasSep(q) ? q : null; };
      // relevé v12 : entre chaussée et bretelle, talus enherbé là où la rive est en talus (bois de Boulogne…),
      // sinon mur de soutènement au parement de la rive
      const svR = (r) => (r.svR || (r.svR = this.survey.side(r.s, 1)));
      const talus = (r) => { const q = sep(r); return q && this.ramps.talusSep(q, r.s, r.h, r.ramps) ? q : null; };
      // v17 : séparation épaisse (DBA de 0,5 m, ou mur couronné) — plus de paroi « papier » dans laquelle on entre
      const SW = this.ramps.SEPW;
      const clau = (r) => { const q = sep(r); return !!(this.real && q && !talus(r) && q.hr - r.h > 1.2 && ((r.s > 3256 && r.s < 3440) || (r.s > 33420 && r.s < 33475) || (r.s > 33700 && r.s < 33800) || (r.s > 34800 && r.s < 34945))); };   // v39 : balustrade à claustra au lieu du parapet plein
      if (this.real) for (const r of rows) if (clau(r) && r !== rows[rows.length - 1]) this.real.balus(r, this.rowAt(r.s + 2.5), (q) => q.Em + sep(r).mid, sep(r).hr + 0.08);
      const sepTop = (r) => { const q = sep(r); return Math.max(q.refH, q.hr) + (clau(r) ? 0.1 : 0.85); };
      band(B.gba, rows,
        (r) => { const q = sep(r); return q && !talus(r) ? [r.Em + q.mid - SW, q.refH] : null; },
        (r) => { const q = sep(r); return q && !talus(r) ? [r.Em + q.mid - SW, sepTop(r)] : null; },
        gbaC, 4, 2);
      band(B.gba, rows,
        (r) => { const q = sep(r); return q && !talus(r) ? [r.Em + q.mid + SW, q.hr] : null; },
        (r) => { const q = sep(r); return q && !talus(r) ? [r.Em + q.mid + SW, sepTop(r)] : null; },
        gbaC, 4, 2);
      band(B.gba, rows,
        (r) => { const q = sep(r); return q && !talus(r) ? [r.Em + q.mid - SW, sepTop(r)] : null; },
        (r) => { const q = sep(r); return q && !talus(r) ? [r.Em + q.mid + SW, sepTop(r)] : null; },
        shade(gbaC, 1.05), 4, 1);
      band(B.gba, rows, (r) => (talus(r) ? [r.Em + talus(r).ref + 0.55, r.h] : null), (r) => (talus(r) ? [r.Em + talus(r).ref + 0.6, r.h + 0.85] : null), gbaC, 4, 1);
      band(B.gba, rows, (r) => (talus(r) ? [r.Em + talus(r).ref + 0.6, r.h + 0.85] : null), (r) => (talus(r) ? [r.Em + talus(r).ref + 0.95, r.h + 0.85] : null), gbaC, 4, 1);
      const herbe = (r) => (inReal(r.s) && r.viaduct ? B.gba : B.grass);   // v31 : sur le viaduc, séparations en béton
      this.segBand(rows, herbe, (r) => { const q = talus(r); return q ? [r.Em + q.ref + 0.95, r.h + 0.85] : null; },
        (r) => { const q = talus(r); return q ? [r.Em + q.gap - 0.4, q.hr] : null; }, rgb(0xffffff), 6, 6);
      // fond de l'interstice côté bas (accotement jusqu'au mur)
      band(B.road, rows,
        (r) => { const q = sep(r); if (!q || talus(r)) return null; return q.hr >= q.refH ? [r.Em + q.ref + 0.5, q.refH] : [r.Em + q.mid, q.hr]; },
        (r) => { const q = sep(r); if (!q) return null; return q.hr >= q.refH ? [r.Em + q.mid, q.refH] : [r.Em + q.gap - 0.5, q.hr]; },
        rgb(0xb8b8b8), 8, 8);
      // v53 : large interstice — herbe entre le muret et la bretelle (de plain-pied ou en contrebas)
      this.segBand(rows, (r) => { const q = sep(r); return q && !talus(r) && !q.hach && q.room > 3.2 && q.hr <= q.refH + 0.6 ? herbe(r) : null; },
        (r) => { const q = sep(r); return q && !talus(r) ? [r.Em + q.mid + SW - 0.02, q.hr + 0.04] : null; },
        (r) => { const q = sep(r); return q && !talus(r) ? [r.Em + Math.max(q.mid + SW, q.gap - 0.5), q.hr + 0.02] : null; }, rgb(0xffffff), 6, 6);
      // remblai/dalle couvrant l'interstice du côté le plus haut
      this.segBand(rows, herbe,
        (r) => { const q = sep(r); return q && !talus(r) && !(q.hach && q.hr > q.refH) && Math.abs(q.hr - q.refH) > 0.6 ? [q.hr > q.refH ? r.Em + q.mid : r.Em + Math.min(q.mid - 0.3, q.ref + (q.ref > 0.1 ? 0.5 : r.viaduct ? 0.95 : 1.25)), Math.max(q.hr, q.refH) + 0.015] : null; },
        (r) => { const q = sep(r); return q && Math.abs(q.hr - q.refH) > 0.6 ? [q.hr > q.refH ? r.Em + q.gap - 0.4 : r.Em + q.mid, Math.max(q.hr, q.refH)] : null; },
        rgb(0xffffff), 6, 6);
      // mur entre chaussée et bretelle haute : parement de la rive relevée (meulière, pierre…) ou béton
      this.segBand(rows, (r) => { const q = sep(r); return q && !talus(r) && q.hr - q.refH > 0.6 ? (B.mat[svR(r).wall] || B.wall) : null; },
        (r) => { const q = sep(r); return q ? [r.Em + q.mid - SW - 0.02, q.refH] : null; },
        (r) => { const q = sep(r); return q ? [r.Em + q.mid - SW - 0.02, Math.max(q.hr, q.refH + 0.6)] : null; },
        rgb(0xffffff), 6, 6);
    }
    // v31 : là où la même bretelle change de rang ou de type de séparation (mur ↔ talus) d'une rangée à l'autre,
    // raccord plein — sinon 5 m de jour sous le terrain
    if (inReal(rows[0].s)) for (let i = 0; i < rows.length - 1; i++) {
      const a = rows[i], b = rows[i + 1], ok = (q) => this.ramps.hasSep(q), tal = (r, q) => !!this.ramps.talusSep(q, r.s, r.h, r.ramps);
      a.ramps.forEach((qa, ia) => {
        const ib = b.ramps.findIndex((x) => x.r === qa.r), qb = b.ramps[ib]; if (!ok(qa) || !ok(qb) || (ia === ib && tal(a, qa) === tal(b, qb))) return;
        const x0 = (r, q) => r.Em + (tal(r, q) ? q.ref + 0.55 : q.mid), f = (r, q, k) => (k ? P(r, r.Em + q.gap - 0.4, q.hr) : P(r, x0(r, q), r.h + 0.02)), m = (r, q) => P(r, x0(r, q) + 0.35, r.h + 0.85), V = herbeV(a), c = rgb(0xffffff), d = Math.max(1, qa.gap - qa.ref) / 6;
        for (const [G2, p0, p1, p2, p3, w, col] of [[B.gba, f(a, qa, 0), f(b, qb, 0), m(b, qb), m(a, qa), 0.4, gbaC], [V, m(a, qa), m(b, qb), f(b, qb, 1), f(a, qa, 1), d, c]]) G2.quad(G2.v(...p0, 0, 0, col), G2.v(...p1, 0.8, 0, col), G2.v(...p2, 0.8, w, col), G2.v(...p3, 0, w, col));
      });
    }
    // musoir : nez du muret relevé — massif arrondi et balise verte (J14a) côté sortie, about droit côté entrée
    for (const r of this.ramps.list) {
      if (!r.d || r.b < ctx.s0 || r.b >= ctx.s0 + ctx.len) continue;
      const X = r.kind === 'X', q0 = this.rowAt(r.b + (X ? 1.6 : -1.6)), o = this.ramps.one(r, q0.s, q0.h); if (!o || o.parallel) continue;
      const lat = this.track.mainEdgeAt(q0.s) + o.mid, y = Math.min(q0.h, o.hr), w = Math.min(o.room * 0.26, 0.9);
      boxAt(B.gba, this.rowAt(r.b + (X ? 2.6 : -2.0)), lat, y, Math.max(0.56, Math.min(w * 2, 2 * (o.mid - o.ref) - 0.3)), 0.2, X ? 5 : 3.6, rgb(0xb9b6ad));
      boxAt(B.gba, this.rowAt(r.b + (X ? 3.4 : -1.2)), lat, y, 0.56, 0.86, X ? 3.2 : 2.6, gbaC);
      if (X) {
        const qn = this.rowAt(r.b - 0.4); boxAt(B.metal, qn, lat, y + 0.22, 0.72, 0.95, 0.5, rgb(0x0f7a4a));
        const qf = this.rowAt(r.b - 0.7); for (const k of [0, 1]) boxAt(B.metal, qf, lat, y + 0.38 + k * 0.36, 0.6, 0.13, 0.05, rgb(0xf4f6f4));
      }
    }
  }

  // ---------- couvertures (porte, bois) : plafond à poutres, appuis, sodium, têtes (relevé v12) ----------
  buildCovers(ctx) {
    const { rows, B, s0, len } = ctx;
    const t = this.track;
    const cov = (r) => r.cover;
    const sv = (s) => this.survey.cover(s);
    // plafond en béton brut (suie, coffrage)
    band(B.ceil, rows, (r) => (cov(r) ? [-(r.Lft + 1.25), r.h + CEIL] : null), (r) => (cov(r) ? [r.R + 1.25, r.h + CEIL] : null), rgb(0xffffff), 6, 6);
    // dalle supérieure (place / boulevard de la porte, niveau ville)
    band(B.ground, rows, (r) => (cov(r) ? [-(r.Lft + 1.8), 0.08] : null), (r) => (cov(r) ? [r.R + 1.8, 0.08] : null), rgb(0x8a877f), 10, 10);
    const p = this._p;
    const beamC = rgb(0x7e7a72), pierC = rgb(0xb9b4a9), sod = rgb(0xffffff);
    for (let d = Math.ceil(s0 / 6) * 6; d < s0 + len; d += 6) {
      if (!t.coverAt(d)) continue;
      t.pointAt(d, p);
      const r = { x: p.x, z: p.z, rx: p.rx, rz: p.rz, tx: p.tx, tz: p.tz, h: p.y, s: d };
      const st = sv(d), E = t.mainEdgeAt(d), Rw = this.ramps.outerEdge(d, p.y);
      const k = Math.round(d / 6);
      // poutres transversales du tablier
      if (!st.rail) boxAt(B.gba, r, (Rw - E) / 2, p.y + CEIL - 0.55, Rw + E + 2.5, 0.55, 0.7, beamC, 3);
      // éclairage sodium : réglettes en haut des parois, halos orangés au sol
      if (!st.rail) {
        for (const lat of [-(E + 0.98), Rw + 0.98]) boxAt(B.tlight, r, lat, p.y + CEIL - 1.1, 0.3, 0.32, 1.6, sod);
        if (k % 2 === 0) for (const lat of [-(E - 2.2), Rw - 2.2]) this.groundQuad(B.tpool, r, lat, p.y + 0.04, 9, 11);
        // halos sodium sur les parois et le plafond (les couvertures restent éclairées jour et nuit)
        for (const [lat, sg] of [[-(E + 1.18), -1], [Rw + 1.18, 1]]) {
          const c = [1, 1, 1], ax = r.rx * lat, az = r.rz * lat, tx = r.tx * 3.6, tz = r.tz * 3.6, y0 = p.y + 0.9, y1 = p.y + CEIL - 0.15;
          const a = B.tpool.v(p.x + ax - tx, y0, p.z + az - tz, 0, 0, c), b = B.tpool.v(p.x + ax + tx, y0, p.z + az + tz, 1, 0, c);
          const d2 = B.tpool.v(p.x + ax + tx, y1, p.z + az + tz, 1, 1, c), e = B.tpool.v(p.x + ax - tx, y1, p.z + az - tz, 0, 1, c);
          B.tpool.quad(a, b, d2, e);
          this.groundQuad(B.tpool, r, lat - sg * 2.6, p.y + CEIL - 0.6, 5, 7.5);
        }
        // puits de lumière à caillebotis (couverture Dauphine)
        if (st.sky && k % 3 === 0) for (const lat of [-6, -2.5, 2.5, 6]) boxAt(B.metal, r, lat, p.y + CEIL - 0.06, 2.2, 0.06, 2.6, rgb(0xeef3f6));
      }
      // appuis centraux relevés : voiles percés, colonnes rondes, piles carrées, arcades
      const mh = this.medianHalf(r);
      if (st.piers === 'col') { if (k % 2 === 0) cylinder(B.gba, p.x, p.y + 0.82, p.z, 0.42, 0.42, CEIL - 0.82, 10, pierC); }
      else if (st.piers === 'square') {
        if (k % 2 === 0) boxAt(B.gba, r, 0, p.y, 0.95, CEIL, 0.95, pierC);
        // échangeur de Bercy : caissons publicitaires lumineux sur les piles du TPC
        if (st.ads && k % 8 === 0) this.adQuad(B.led, this.rowAt(d - 0.5), 0, p.y + 1.9, 1.25, 1.75, (k / 8) % 6 | 0);
      }
      else if (st.piers === 'arcade') { if (k % 3 !== 2) boxAt(B.gba, r, 0, p.y, 0.6 + mh, CEIL, 6.02, pierC, 3); else boxAt(B.gba, r, 0, p.y + CEIL - 1.3, 0.6 + mh, 1.3, 6.02, pierC, 3); }
      else if (!st.rail) { if (k % 4 !== 3) boxAt(B.gba, r, 0, p.y, 0.55 + mh, CEIL, 6.02, pierC, 3); }
      // v24 : luminaires continus au plafond, au-dessus de chaque sens (le défilement se voit au pare-brise)
      if (!st.rail) for (const lat of [-(E * 0.55 + 0.6), Rw * 0.55 + 0.6]) boxAt(B.tlight, r, lat, p.y + CEIL - 0.62, 0.32, 0.07, 3.2, sod);
      // issues de secours (portes vertes, pictogramme), niches incendie
      if (Math.round(d) % 84 < 6 && !this.ramps.at(d, p.y).some((o) => !o.parallel)) {
        for (const sg of [1, -1]) {
          const w = (sg > 0 ? Rw : E) + 1.15;
          boxAt(B.metal, r, sg * w, p.y, 0.12, 2.2, 1.1, rgb(0x2f8f55));              // porte coupe-feu verte
          boxAt(B.metal, r, sg * (w - 0.03), p.y + 0.9, 0.08, 0.5, 0.5, rgb(0xf2f2f2));  // pictogramme
          boxAt(B.metal, r, sg * (w - 0.02), p.y + 2.4, 0.08, 0.3, 0.8, rgb(0x1f8a4c)); // bloc « sortie »
          boxAt(B.tlight, r, sg * (w - 0.05), p.y + 2.75, 0.06, 0.12, 1.2, sod);        // v24 : bandeau lumineux de l'issue
        }
      }
      if (Math.round(d) % 126 < 6 && Math.round(d) % 84 >= 6 && !this.ramps.at(d, p.y).some((o) => !o.parallel)) {
        for (const sg of [1, -1]) {
          const w = (sg > 0 ? Rw : E) + 1.15;
          boxAt(B.metal, r, sg * (w - 0.1), p.y + 0.6, 0.24, 1.2, 0.9, rgb(0xd9531e)); // niche incendie orange
          // v17 : panneau bleu « extincteur + téléphone » au-dessus de la niche (relevé couverture des Fougères)
          this.addSign(ctx, d, sg * (w - 0.24), p.y + 2.45, nicheSignTexture(this.T), 0.42, 0.79, sg < 0);
        }
      }
    }
    // têtes de couverture : façade béton + corniche (pont de la porte), ou pont-rail
    for (const c of t.covers) {
      for (const end of [c.s0, c.s1]) {
        const d = wrap(end - s0, t.length);
        if (d >= len) continue;
        t.pointAt(end, p);
        const r = { x: p.x, z: p.z, rx: p.rx, rz: p.rz, tx: p.tx, tz: p.tz, h: p.y, s: end };
        const st = sv((c.s0 + c.s1) / 2);
        const E = t.edgeAt(end) + 2.5, W2 = E * 2 + 2;
        const deckTop = Math.max(p.y + CEIL + 1.3, 0.25);
        boxAt(B.gba, r, 0, p.y + CEIL, W2, deckTop - p.y - CEIL, 0.9, rgb(0xc9c5bc), 3);
        // v17 : poutre de rive du pont de la porte de Châtillon peinte en bleu-blanc-rouge (relevé)
        // v30 : c'est le pont de la Porte de MONTROUGE (relevé sept. 2026) — grands aplats bleus, liserés blancs, rouge au centre
        if (end === c.s0 && end > 7300 && end < 7345) {
          for (const [x0, x1, col] of [[-.5, -.13, 0x5d78b8], [-.13, -.06, 0xd9d9d6], [-.06, .1, 0xc23a36], [.1, .17, 0xd9d9d6], [.17, .5, 0x5b77ba]]) boxAt(B.metal, this.rowAt(end - 0.5), (x0 + x1) / 2 * W2, p.y + CEIL, W2 * (x1 - x0), Math.min(1.6, deckTop - p.y - CEIL), 0.08, rgb(col), 1);
        }
        boxAt(B.gba, r, 0, p.y + CEIL - 0.25, W2, 0.25, 1.0, rgb(0x9d998f), 3);   // larmier
        boxAt(B.gba, r, 0, deckTop, W2, 0.3, 0.45, rgb(0xb9b5ac), 3);              // bordure
        const yb = deckTop + 0.3;
        if (st.rail) {
          // pont-rail : parapet plein + poteaux caténaires
          boxAt(B.gba, r, 0, yb, W2, 1.1, 0.35, rgb(0xb5b0a5), 3);
          for (let x = -W2 / 2 + 3; x < W2 / 2; x += 18) {
            boxAt(B.metal, r, x, yb, 0.3, 7.5, 0.3, rgb(0x6f757a));
            boxAt(B.metal, r, x, yb + 7.0, 0.14, 0.14, 4.2, rgb(0x6f757a));
          }
        } else {
          // garde-corps à barreaudage du pont de la porte (relevé : gris ou vert)
          if (inReal(end) && end > 29800 && end < 33400) { boxAt(B.gba, this.rowAt(end + (end === c.s0 ? -.6 : .6)), 0, p.y + CEIL - .2, W2, 1.5, .3, rgb(0x5f5a53), 3); for (let x = -W2 / 2 + 1; x < W2 / 2; x += 2.9) boxAt(B.gba, this.rowAt(end + (end === c.s0 ? -.8 : .8)), x, p.y + CEIL - .2, .16, 1.5, .2, rgb(0xb5b0a4)); for (const y of [.25, .6, .95]) boxAt(B.metal, r, 0, yb + y, W2, .09, .09, rgb(0xdedfda)); for (let x = -W2 / 2 + .5; x < W2 / 2; x += 2) boxAt(B.metal, r, x, yb, .09, 1, .09, rgb(0xdedfda)); } else if ((inReal(end) && end > 25400) || end < 1000) { boxAt(B.gba, r, 0, yb, W2, 0.22, 0.42, rgb(0xb5ab98), 3); for (let x = -W2 / 2 + 0.4; x < W2 / 2; x += 0.62) boxAt(B.gba, r, x, yb + 0.22, Math.round((x + W2 / 2 - 0.4) / 0.62) % 9 ? 0.26 : 0.6, 0.66, 0.26, rgb(0xa89e8b)); boxAt(B.gba, r, 0, yb + 0.88, W2, 0.2, 0.46, rgb(0xb9af9c), 3); continue; }   // v32 : balustrade de la Porte d'Aubervilliers
          const rail = this.offOf(end) > 2800 && this.offOf(end) < 11000 ? rgb(0x5d8a72) : rgb(0x8d959b);
          const a0 = P(r, -W2 / 2, 0), a1 = P(r, W2 / 2, 0);
          this.railQuad(B.bars, [a0[0], a0[2]], [a1[0], a1[2]], yb, 1.1, rail, 2);
        }
      }
    }
  }

  // couverture correspondant au pont d'une porte (la tête amont est à moins de 250 m avant la sortie)
  isPorteBridge(c, name) {
    const t = this.track, x = t.exits.find((e) => e.dests.some((d) => d[0] === name));
    if (!x) return false;
    const d = wrap(x.s - c.s0, t.length);
    return d < 250 || d > t.length - 250;
  }

  // ---------- dessous des viaducs : tablier + piles ----------
  buildViaductUnderside(ctx) {
    const { rows, B } = ctx;
    const via = (r) => r.viaduct;
    // v53 : le tablier s'arrête au muret quand la bretelle est déjà descendue (sinon il la recouvrait)
    const Rd = (r) => { let e = r.Em + 1.05; for (const o of r.ramps) { if (o.hr < r.h - 0.9) { if (!o.parallel) e = Math.min(Math.max(e, r.Em + o.mid + 0.2), r.Em + o.gap - 0.7); break; } e = r.Em + o.gap + o.w + 1.05; } return e; };
    band(B.gba, rows, (r) => (via(r) ? [-(r.Lft + 1.05), r.h - 1.7] : null), (r) => (via(r) ? [Rd(r), r.h - 1.7] : null), rgb(0x8f8c85), 4, 4);
    for (const r of rows) {
      if (!via(r) || Math.round(r.s) % 30 >= ROW) continue;
      if (r.h - 1.7 < 1.2) continue;
      const e = Rd(r) - 1.05;
      for (const lat of [-(r.Lft * 0.55), e * 0.55]) boxAt(B.gba, r, lat, 0, 1.4, r.h - 1.7, 3.2, rgb(0xbdb9b0), 2);
      boxAt(B.gba, r, (e - r.Lft) / 2, r.h - 2.6, r.Lft + e, 0.9, 2.4, rgb(0xaeaaa1), 2); // chevêtre
    }
  }

  // prisme à section carrée entre deux points du monde (crosses de candélabres, haubans…)
  tube(Bt, a, b, w, col) {
    const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2];
    const l = Math.hypot(dx, dy, dz) || 1;
    const fx = dx / l, fy = dy / l, fz = dz / l;
    // u : horizontal perpendiculaire ; v = f × u
    let ux = -fz, uz = fx; const ul = Math.hypot(ux, uz);
    if (ul < 1e-4) { ux = 1; uz = 0; } else { ux /= ul; uz /= ul; }
    const vx = fy * uz, vy = fz * ux - fx * uz, vz = -fy * ux;
    const h = w / 2, C = [[-h, -h], [h, -h], [h, h], [-h, h]];
    const ring = (p) => C.map(([i, j]) => Bt.v(p[0] + ux * i + vx * j, p[1] + vy * j, p[2] + uz * i + vz * j, 0, 0, col));
    const A = ring(a), Bq = ring(b);
    for (let k = 0; k < 4; k++) Bt.quad(A[k], A[(k + 1) % 4], Bq[(k + 1) % 4], Bq[k]);
  }

  // candélabre à crosse : mât effilé + bras courbe vers la chaussée (dir = sens latéral du bras)
  lampPost(ctx, r, lat, y0, dirs, h = 11, foot = 0.42) {
    const { B, glow } = ctx;
    const mastC = rgb(0xa9b596);   // v30 : mâts peints vert d'eau (relevé)
    const base = P(r, lat, y0);
    cylinder(B.metal, base[0], y0, base[2], 0.16, 0.08, h, 6, mastC);
    boxAt(B.metal, r, lat, y0, foot, 0.5, foot, shade(mastC, 0.85)); // embase
    const R = 1.6;
    for (const dir of dirs) {
      let prev = P(r, lat, y0 + h);
      for (let i = 1; i <= 5; i++) {
        const th = (i / 5) * (Math.PI / 2);
        const q = P(r, lat + dir * (R - R * Math.cos(th)) * 1.0, y0 + h + R * Math.sin(th) * 0.7);
        this.tube(B.metal, prev, q, 0.11, mastC);
        prev = q;
      }
      const tipLat = lat + dir * (R + 0.9);
      const tip = P(r, tipLat, y0 + h + R * 0.7);
      this.tube(B.metal, prev, tip, 0.1, mastC);
      // luminaire plat (carter gris, vasque éclairante)
      boxAt(B.metal, r, tipLat + dir * 0.25, y0 + h + R * 0.7 - 0.12, 0.85, 0.16, 0.36, rgb(0x3b3f42));
      boxAt(B.lamp, r, tipLat + dir * 0.25, y0 + h + R * 0.7 - 0.15, 0.7, 0.04, 0.3, [1, 1, 1]);
      const g = P(r, tipLat + dir * 0.25, y0 + h + R * 0.7 - 0.3);
      glow.push(g[0], g[1], g[2]);
      this.roadPool(B.pool, r, tipLat + dir * 2.5, 13, 22);
    }
  }

  _ob(s, m = 0) { return F28.some((f) => f.type === 'obridge' && Math.abs(f.s - s) < (f.len || 20) / 2 + m); }
  // ---------- éclairage relevé : candélabres en rive (crosse simple ou en Y), en Y sur le TPC au sud ----------
  buildLighting(ctx) {
    const { s0, len } = ctx;
    const t = this.track, p = this._p;
    const SP = 37;
    for (const [side, phase] of [[1, 7], [-1, 25]]) {
      for (let d = Math.ceil((s0 - phase) / SP) * SP + phase; d < s0 + len; d += SP) {
        if (d < s0 || t.coverAt(d) || t.coverAt(d + 6) || t.coverAt(d - 6)) continue;
        t.pointAt(d, p);
        const r = { x: p.x, z: p.z, rx: p.rx, rz: p.rz, tx: p.tx, tz: p.tz, h: p.y, s: d };
        if (inReal(d) && this._ob(d, 4)) continue;   // v31 : pas de candélabre à travers un pont
        const style = this.survey.lampStyle(d);
        if (side > 0 && inReal(d) && profileR(d).casq) continue;   // trottoir en encorbellement
        if (style === 'medY') {
          if (side < 0) continue;
          this.lampPost(ctx, r, 0, p.y + 0.82, [1, -1], 11.5);
          continue;
        }
        // v17 : derrière la DBA du bord RÉEL (bretelles comprises), jamais dans l'interstice d'un musoir
        const rv = this.rive(d, side);
        const lat = side * rv.post;
        const y0 = rv.postY;
        const dirs = style === 'edgeY' ? [-side, side] : [-side];
        this.lampPost(ctx, r, lat, y0, dirs, rv.via ? 10.2 : 11, rv.trench ? 0.3 : 0.42);
      }
    }
  }

  // quad horizontal (halo lumineux au sol) centré sur (lat), w = largeur, l = longueur
  // v43 : tache de lumière en 6 bandes qui épousent la pente et la courbe (à plat, elle s'enfonçait dans la chaussée)
  roadPool(B, r, lat, w, l) {
    const t = this.track, c = [1, 1, 1], n = 6, dy = r.h - t.pointAt(((r.s % t.length) + t.length) % t.length, {}).y; let q = null;
    for (let i = 0; i <= n; i++) {
      const p = t.pointAt((((r.s + l * (i / n - .5)) % t.length) + t.length) % t.length, {}), y = p.y + dy + 0.045, L = lat - w / 2, R = lat + w / 2;
      const k = [B.v(p.x + p.rx * L, y, p.z + p.rz * L, 0, i / n, c), B.v(p.x + p.rx * R, y, p.z + p.rz * R, 1, i / n, c)];
      if (q) B.quad(q[0], q[1], k[1], k[0]); q = k;
    }
  }
  groundQuad(B, r, lat, y, w, l) {
    const c = [1, 1, 1], cx = r.x + r.rx * lat, cz = r.z + r.rz * lat;
    const ax = r.rx * w / 2, az = r.rz * w / 2, tx = r.tx * l / 2, tz = r.tz * l / 2;
    const a = B.v(cx - ax - tx, y, cz - az - tz, 0, 0, c), b = B.v(cx + ax - tx, y, cz + az - tz, 1, 0, c);
    const d = B.v(cx + ax + tx, y, cz + az + tz, 1, 1, c), e = B.v(cx - ax + tx, y, cz - az + tz, 0, 1, c);
    B.quad(a, b, d, e);
  }

  waterCrossesTrench(ax, az, bx, bz, w) {
    const key = `${ax},${az},${bx},${bz}`;
    this._wx = this._wx || new Map();
    if (this._wx.has(key)) return this._wx.get(key);
    const t = this.track, p = {};
    let bad = false;
    const n = Math.max(2, Math.ceil(Math.hypot(bx - ax, bz - az) / 8));
    for (let i = 0; i <= n && !bad; i++) {
      const x = ax + ((bx - ax) * i) / n, z = az + ((bz - az) * i) / n;
      const pr = this.scenery.index.project(x, z, 120);
      if (!pr) continue;
      t.pointAt(pr.s, p);
      if (Math.abs(pr.lat) < t.mainEdgeAt(pr.s) + w + 12 && p.y < -1.0 && !t.onBridge(pr.s)) bad = true;
    }
    this._wx.set(key, bad);
    return bad;
  }

  // ---------- eau (Seine, canaux) ----------
  buildWater(ctx) {
    const { rows, B } = ctx;
    const mid = rows[(rows.length / 2) | 0];
    for (const l of this.scenery.landuse.lines) {
      for (let i = 0; i < l.pts.length - 1; i++) {
        const [ax, az] = l.pts[i], [bx, bz] = l.pts[i + 1];
        const dx = bx - ax, dz = bz - az, L2 = dx * dx + dz * dz || 1;
        const tt = clamp(((mid.x - ax) * dx + (mid.z - az) * dz) / L2, 0, 1);
        if (Math.hypot(ax + dx * tt - mid.x, az + dz * tt - mid.z) > 260) continue;
        const Ls = Math.sqrt(L2), nx = -dz / Ls, nz = dx / Ls, w = l.w / 2 + 6;
        // v27 : cours d'eau busé / souterrain croisant le périphérique en tranchée ou en couverture :
        // on ne dessine pas sa surface (elle masquait la chaussée près de la porte de Bagnolet)
        if (this.waterCrossesTrench(ax, az, bx, bz, w)) continue;
        const c = [1, 1, 1];
        const q = [B.water.v(ax + nx * w, -3.0, az + nz * w, 0, 0, c), B.water.v(bx + nx * w, -3.0, bz + nz * w, 1, 0, c), B.water.v(bx - nx * w, -3.0, bz - nz * w, 1, 1, c), B.water.v(ax - nx * w, -3.0, az - nz * w, 0, 1, c)];
        B.water.quad(q[0], q[1], q[2], q[3]);
        // quais
        for (const sgn of [1, -1]) {
          const ww = l.w / 2;
          const a0 = [ax + nx * ww * sgn, az + nz * ww * sgn], b0 = [bx + nx * ww * sgn, bz + nz * ww * sgn];
          const qc = rgb(0xb8ad98);
          B.gba.quad(B.gba.v(a0[0], -3.2, a0[1], 0, 0, qc), B.gba.v(b0[0], -3.2, b0[1], Ls / 4, 0, qc), B.gba.v(b0[0], 0.05, b0[1], Ls / 4, 1, qc), B.gba.v(a0[0], 0.05, a0[1], 0, 1, qc));
        }
      }
    }
  }

  // ---------- arbres (instanciés) : essences et alignements relevés (platanes, peupliers, pins, bois) ----------
  buildTrees(ctx) {
    const { rows, rand, group } = ctx;
    const T = this.T, t = this.track, lu = this.scenery.landuse;
    if (!this._treeGeo) this._treeGeo = makeTreeGeometry(T);
    if (!this._treeTrunk) this._treeTrunk = new T.CylinderGeometry(0.14, 0.22, 3.4, 5).translate(0, 1.7, 0);
    if (!this._pineGeo) {
      // conifère : 3 cônes empilés (pins, cèdres)
      const parts = [[2.6, 3.2, 3.0], [2.0, 2.8, 5.0], [1.3, 2.4, 6.8]].map(([r, h, y]) => new T.ConeGeometry(r, h, 7).translate(0, y, 0));
      const pos = [], idx = [];
      let base = 0;
      for (const g of parts) {
        const pa = g.getAttribute('position');
        for (let i = 0; i < pa.count; i++) pos.push(pa.getX(i), pa.getY(i), pa.getZ(i));
        for (let i = 0; i < g.index.count; i++) idx.push(g.index.array[i] + base);
        base += pa.count; g.dispose();
      }
      const g = new T.BufferGeometry();
      g.setAttribute('position', new T.Float32BufferAttribute(pos, 3));
      g.setIndex(idx); g.computeVertexNormals();
      this._pineGeo = g;
    }
    const spots = [], pines = [];
    const pushSpot = (x, y, z, sc, kind = 0) => { if (spots.length < 700) spots.push([x, y, z, sc, kind]); };
    // kind : 0 feuillu courant, 1 arbuste, 2 peuplier, 3 platane/marronnier, 4 roussi
    for (const r of rows) {
      for (const side of [1, -1]) {
        const E = side > 0 ? r.R : r.Lft, H = side > 0 ? r.RH : r.LH;
        const sv = side > 0 ? (r.svR || (r.svR = this.survey.side(r.s, 1))) : (r.svG || (r.svG = this.survey.side(r.s, -1)));
        const veg = sv.veg || 'arbres';
        if (r.cover) continue;
        const trench = H < -0.35, slopeT = trench && sv.wall === 'talus' && H < -1.2;
        const via = r.viaduct && H > 2;
        // point d'ancrage de l'alignement de rive
        const anchor = (extra = 0) => {
          if (slopeT) { const x0 = E + 1.85, x1 = E + 1.55 + (-H - 1.1) * 1.55; const f = clamp(0.35 + extra * 0.12, 0.15, 0.95); return [x0 + (x1 - x0) * f, (H + 1.1) * (1 - f)]; }
          if (trench) return [E + 2.6 + extra, 0];
          if (H > 0.35 && !via) { const bx = E + 1.6 + H * (0.4 + Math.min(extra, 2) * 0.4); return [bx, Math.max(0, H - (bx - E - 1) / 1.7)]; }
          return [E + 3.2 + extra, 0];
        };
        if (veg === 'fourre') {
          // v28 : talus couvert d'un fourré dense (arbustes + arbres), comme relevé — plus de pente d'herbe nue
          const x0 = E + 2.0, x1 = slopeT ? E + 1.55 + (-H - 1.1) * 1.55 : E + 7, n = slopeT ? 6 : 4;
          for (let k = 0; k < n; k++) {
            const f = (k + rand()) / n, bx = x0 + (x1 - x0) * f, y = slopeT ? (H + 1.1) * (1 - f) : Math.max(0, H);
            const p = P(r, side * bx, y);
            if (k % 3 !== 2) pushSpot(p[0], y - 0.3, p[2], 0.7 + rand() * 0.5, 1);
            else pushSpot(p[0], y - 0.5, p[2], 0.75 + rand() * 0.5, rand() < 0.1 ? 4 : 0);
          }
          const pt = P(r, side * (E + 1.9 + (slopeT ? (-H) * 1.55 : 3) + rand() * 5), 0);
          pushSpot(pt[0], 0, pt[2], 1.0 + rand() * 0.7, 0);
          // talus de séparation entre la section courante et une bretelle qui s'écarte : même fourré (plus d'herbe nue)
          if (side > 0) {
            const Em = t.mainEdgeAt(r.s);
            for (const q of this.ramps.at(r.s, r.h)) {
              if (q.parallel || !(q.g > 5)) continue;
              const nq = Math.min(7, Math.floor(q.g / 2.6));
              for (let k = 0; k < nq; k++) {
                const f = (k + 0.2 + rand() * 0.6) / nq, lat = Em + 1.6 + f * (q.g - 3.2), y = r.h + (q.hr - r.h) * f;
                const pq = P(r, lat, y);
                pushSpot(pq[0], y - 0.3, pq[2], 0.7 + rand() * 0.55, k % 3 === 2 ? 0 : 1);
              }
            }
          }
          continue;
        }
        const regular = { platanes: 9, marronniers: 10, peupliers: 6, pins: 11 }[veg];
        if (regular) {
          const k0 = Math.floor(r.s / regular);
          if (Math.floor((r.s - ROW) / regular) !== k0) {
            const [bx, y] = anchor(0.6);
            const p = P(r, side * bx, y);
            if (veg === 'pins') { if (pines.length < 40) pines.push([p[0], y, p[2], 0.8 + rand() * 0.5]); }
            else pushSpot(p[0], y, p[2], veg === 'peupliers' ? 1.0 + rand() * 0.3 : 1.25 + rand() * 0.35, veg === 'peupliers' ? 2 : 3);
          }
        } else {
          const dens = veg === 'bois' ? 0.62 : veg === 'arbres' ? 0.42 : 0.18;
          if (rand() < dens) {
            const [bx, y] = anchor(rand() * 3);
            const p = P(r, side * bx, y);
            pushSpot(p[0], y, p[2], 0.85 + rand() * 0.65, rand() < 0.12 ? 4 : 0);
          }
          if (veg === 'bois' && rand() < 0.45) { // seconde rangée, plus haut sur le talus ou en lisière
            const [bx, y] = anchor(2 + rand() * 4);
            const p = P(r, side * (bx + 3 + rand() * 4), Math.max(0, y));
            pushSpot(p[0], Math.max(0, y), p[2], 1.0 + rand() * 0.7, 0);
          }
        }
        // broussailles et arbustes au pied des murs / sur les talus
        if (!via && (H > -0.35 || slopeT) && rand() < (veg === 'bois' || veg === 'lierre' || veg === 'arbustes' ? 0.8 : 0.45)) {
          const [bx, y] = anchor(rand() * 2);
          const p2 = P(r, side * (bx - 0.4), y);
          pushSpot(p2[0], y, p2[2], 0.3 + rand() * 0.35, 1);
        }
        // bois et parcs réels plus loin
        for (const off of [18, 34, 55, 80]) {
          if (rand() > 0.5) continue;
          const lat = side * (E + off + rand() * 12);
          const p = P(r, lat, 0);
          const k = lu.at(p[0], p[2]);
          const wood = t.woodAt(r.s) || veg === 'bois';
          if (k === 'wood' || (wood && off < 60 && rand() < 0.8) || (k === 'park' && rand() < 0.6) || (k === 'cemetery' && rand() < 0.4)) pushSpot(p[0], 0, p[2], 0.9 + rand() * 0.8, rand() < 0.15 ? 4 : 0);
        }
      }
      // TPC planté : touffes d'arbustes et herbes hautes
      const mh = this.medianHalf(r);
      // v17 : alignement de platanes PLANTÉS DANS LE TPC élargi (entre la Chapelle et Aubervilliers, relevé)
      { const o = this.offOf(r.s); if (mh > 0.6 && o > 6950 && o < 7450 && Math.floor(r.s / 9) !== Math.floor((r.s - ROW) / 9)) { const p = P(r, 0, r.h + 0.1); pushSpot(p[0], r.h + 0.1, p[2], 1.15 + rand() * 0.2, 3); } }
      if (mh > 0.5 && rand() < 0.7) {
        const p = P(r, (rand() - 0.5) * 2 * (mh - 0.45), r.h + 0.1);
        pushSpot(p[0], r.h + 0.1, p[2], 0.16 + rand() * 0.14, 1);
      }
    }
    if (spots.length) {
      const trunks = new T.InstancedMesh(this._treeTrunk, this.mats.trunk, spots.length);
      const crowns = new T.InstancedMesh(this._treeGeo, this.mats.canopy, spots.length);
      const m4 = new T.Matrix4(), q = new T.Quaternion(), v = new T.Vector3(), sc = new T.Vector3(), col = new T.Color(), up = new T.Vector3(0, 1, 0);
      spots.forEach(([x, y, z, s, kind], i) => {
        q.setFromAxisAngle(up, rand() * 6.28);
        if (kind === 1) sc.set(s * 1.3, s * 0.75, s * 1.3);
        else if (kind === 2) sc.set(s * 0.55, s * (1.8 + rand() * 0.4), s * 0.55);
        else if (kind === 3) sc.set(s * 1.15, s * (1.0 + rand() * 0.15), s * 1.15);
        else sc.set(s, s * (0.9 + rand() * 0.3), s);
        m4.compose(v.set(x, y, z), q, sc);
        trunks.setMatrixAt(i, m4);
        crowns.setMatrixAt(i, m4);
        // v27 : saison réelle (date du jour) — automne roux, hiver nu, printemps vert tendre
        const season = this.season || (this.season = seasonNow());
        if (season === 'hiver' && kind !== 1) { sc.multiplyScalar(0.72); m4.compose(v.set(x, y, z), q, sc); crowns.setMatrixAt(i, m4); }
        if (kind === 1) col.setHSL(0.2 + rand() * 0.08, 0.3 + rand() * 0.2, 0.42 + rand() * 0.15);
        else if (kind === 4) col.setHSL(0.07 + rand() * 0.06, 0.55 + rand() * 0.2, 0.55 + rand() * 0.12);
        else if (kind === 2) col.setHSL(0.21 + rand() * 0.05, 0.3 + rand() * 0.15, 0.55 + rand() * 0.15);
        else if (kind === 3) col.setHSL(0.2 + rand() * 0.06, 0.32 + rand() * 0.15, 0.66 + rand() * 0.15);
        else col.setHSL(0.19 + rand() * 0.1, 0.25 + rand() * 0.25, 0.62 + rand() * 0.25);
        // carte de feuillage désaturée hors été : la teinte vient entièrement de la couleur d'instance
        if (season === 'automne') { const u = rand(); col.setHSL(u < 0.7 ? 0.04 + rand() * 0.1 : 0.2 + rand() * 0.06, u < 0.7 ? 0.75 + rand() * 0.2 : 0.45, u < 0.7 ? 0.42 + rand() * 0.16 : 0.34); }
        else if (season === 'hiver') col.setHSL(0.07 + rand() * 0.03, 0.14 + rand() * 0.1, kind === 1 ? 0.3 : 0.36 + rand() * 0.1);
        else if (season === 'printemps') { col.setHSL(0.24 + rand() * 0.05, 0.55 + rand() * 0.2, 0.42 + rand() * 0.1); if (kind !== 1 && rand() < 0.07) col.setHSL(0.93 + rand() * 0.05, 0.45, 0.8); }
        crowns.setColorAt(i, col);
      });
      crowns.castShadow = true;
      group.add(trunks, crowns);
    }
    if (pines.length) {
      if (!this._pineMat) this._pineMat = new T.MeshLambertMaterial({ color: 0x2f4a33 });
      const pm = new T.InstancedMesh(this._pineGeo, this._pineMat, pines.length);
      const tr = new T.InstancedMesh(this._treeTrunk, this.mats.trunk, pines.length);
      const m4 = new T.Matrix4(), q = new T.Quaternion(), v = new T.Vector3(), sc = new T.Vector3();
      pines.forEach(([x, y, z, s], i) => { m4.compose(v.set(x, y, z), q, sc.set(s, s * 1.15, s)); pm.setMatrixAt(i, m4); tr.setMatrixAt(i, m4); });
      pm.castShadow = true;
      group.add(pm, tr);
    }
  }

  // ---------- repères ponctuels relevés sur Street View (ponts, passerelles, publicité, station…) ----------
  offOf(s) { return wrap(s - this.track.startS, this.track.length); }
  // quad vertical texturé (sous-rectangle uv de l'atlas publicitaire), face au trafic du sens intérieur
  adQuad(Bq, r, lat, y, w, h, ad) {
    const u0 = (ad % 2) * 0.5, v0 = 1 - (Math.floor(ad / 2) + 1) / 3, c = [1, 1, 1];
    const a = P(r, lat - w / 2, y), b = P(r, lat + w / 2, y), d = P(r, lat + w / 2, y + h), e = P(r, lat - w / 2, y + h);
    const ia = Bq.v(a[0], a[1], a[2], u0 + 0.004, v0 + 0.004, c), ib = Bq.v(b[0], b[1], b[2], u0 + 0.496, v0 + 0.004, c);
    const id = Bq.v(d[0], d[1], d[2], u0 + 0.496, v0 + 0.329, c), ie = Bq.v(e[0], e[1], e[2], u0 + 0.004, v0 + 0.329, c);
    Bq.quad(ia, ib, id, ie);
  }
  buildSpots(ctx) {
    const { s0, len, B } = ctx;
    const t = this.track, L = t.length;
    for (const sp of this.survey.spots) {
      const d = wrap(sp.s - s0, L);
      if (d >= len) continue;
      const r = this.rowAt(sp.s);
      const Em = t.mainEdgeAt(sp.s), Rw = this.ramps.outerEdge(sp.s, r.h);
      const trench = r.h < -0.35, via = t.onViaduct(sp.s) && r.h > 2;
      const ground = trench ? 0 : via ? 0 : r.h;
      const concrete = rgb(0xbdb8ad), concreteD = rgb(0x8f8b83), steel = rgb(0x7d858c);
      switch (sp.kind) {
        case 'train': {
          // rame de banlieue (deux voitures) sur le pont-rail, perpendiculaire au périphérique
          const cv = t.coverAt(sp.s);
          const yb = Math.max(r.h + CEIL + 1.3, 0.25) + 0.3;
          const rr = cv ? this.rowAt((cv.s0 + cv.s1) / 2 - 12) : r;
          const white = rgb(0xe9ecee), dark = rgb(0x1c2228), blue = rgb(0x2a5fa8), grey = rgb(0x8e959b);
          boxAt(B.metal, rr, 0, yb + 0.25, 54, 0.75, 2.4, rgb(0x2b2d30));             // bogies / châssis
          boxAt(B.metal, rr, 0, yb + 1.0, 53.6, 3.0, 2.95, white);                   // caisse
          boxAt(B.metal, rr, 0, yb + 2.2, 53.0, 0.95, 3.0, dark);                    // bandeau vitré
          boxAt(B.metal, rr, 0, yb + 4.0, 53.6, 0.25, 2.7, grey);                    // toiture
          for (let x = -24; x <= 24; x += 8) boxAt(B.metal, rr, x, yb + 1.0, 1.3, 2.4, 3.02, blue); // portes
          boxAt(B.metal, rr, 0, yb + 1.1, 0.4, 2.9, 3.0, rgb(0x55595d));            // intercirculation
          break;
        }
        case 'led':
        case 'billboard': {
          const sd = sp.side || 1, E = sd > 0 ? Rw : Em;
          const lat = sd * (E + (trench ? 3.5 : via ? 4.5 : 4.0));
          const yb = Math.max(ground + 3.2, r.h + 3.0), w = sp.kind === 'led' ? 6.2 : 4.0, h = sp.kind === 'led' ? 3.4 : 3.0;
          const g = P(r, lat, ground);
          cylinder(B.metal, g[0], ground, g[2], 0.22, 0.22, yb - ground + 0.2, 8, steel);
          boxAt(B.metal, this.rowAt(sp.s + 0.12), lat, yb - 0.15, w + 0.3, h + 0.3, 0.2, rgb(0x3a3d40));
          if (sp.kind === 'led') { for (const k of [0, 1]) this.adQuad(B.led, this.rowAt(sp.s + (k ? 0 : 0)), lat, yb, w, h, (Math.floor(sp.off / 10) + 4) % 6); }
          else this.adQuad(B.ads, r, lat, yb, w, h, sp.ad || 0);
          break;
        }
        case 'footbridge': {
          // passerelle piétonne métallique au-dessus des deux sens
          const yd = Math.max(r.h + 5.8, 0.35);
          const span = Rw + Em + 9, cx = (Rw - Em) / 2;
          boxAt(B.metal, r, cx, yd, span, 0.75, 3.2, rgb(0x9aa6ad));             // tablier caisson acier
          boxAt(B.gba, r, cx, yd + 0.75, span, 0.08, 3.0, rgb(0x9d998f));         // platelage
          for (const e of [-1.55, 1.55]) {
            const rr = this.rowAt(sp.s + e);
            const a0 = P(rr, cx - span / 2, 0), a1 = P(rr, cx + span / 2, 0);
            this.railQuad(B.bars, [a0[0], a0[2]], [a1[0], a1[2]], yd + 0.83, 1.15, rgb(0x5d8a72), 2);
            boxAt(B.metal, rr, cx, yd + 1.95, span, 0.07, 0.1, rgb(0x5d8a72));    // main courante
          }
          for (const lat of [-(Em + 2.6), 0, Rw + 2.6]) {
            const y0 = lat === 0 ? r.h + 0.82 : trench || via ? 0 : r.h;
            if (yd - y0 > 0.5) boxAt(B.metal, r, lat, y0, 0.7, yd - y0, 0.7, steel);
          }
          break;
        }
        case 'flyover': {
          // pont-dalle d'échangeur franchissant le BP en biais (Bagnolet, Maillot)
          const yd = r.h + sp.h, sk = sp.skew || 0;
          const ax = r.rx * Math.cos(sk) + r.tx * Math.sin(sk), az = r.rz * Math.cos(sk) + r.tz * Math.sin(sk);
          const span = (Rw + Em + 30) / Math.cos(sk), cx = (Rw - Em) / 2;
          boxAt(B.gba, r, cx, yd, span, 1.4, 11, concrete, 4, sk);
          boxAt(B.gba, r, cx, yd - 0.25, span, 0.25, 9.5, concreteD, 4, sk);
          // parapets de rive du pont (le long de l'axe biais)
          const fx = r.tx * Math.cos(sk) - r.rx * Math.sin(sk), fz = r.tz * Math.cos(sk) - r.rz * Math.sin(sk);
          const cc = P(r, cx, 0);
          for (const e of [-5.3, 5.3]) boxWorld(B.gba, cc[0] + fx * e, yd + 1.4, cc[2] + fz * e, span, 1.0, 0.35, ax, az, rgb(0xc9c4b8), 4);
          // v17 : appuis alignés sur le périphérique (voile dans le TPC, culées derrière les DBA de rive)
          const c0 = P(r, cx, 0);
          for (const u of [-(Em + cx + 3.5) / Math.cos(sk), -cx / Math.cos(sk), (Rw - cx + 3.5) / Math.cos(sk)]) {
            const x = c0[0] + ax * u, z = c0[2] + az * u;
            const ds = (x - r.x) * r.tx + (z - r.z) * r.tz, rp = this.rowAt(sp.s + ds);
            const lat = (x - rp.x) * rp.rx + (z - rp.z) * rp.rz;
            const mid = Math.abs(lat) < 2;
            const mh = this.medianHalf(rp);
            const y0 = mid ? rp.h + (mh > 0.42 ? 0.1 : 0.82) : rp.h;
            const latC = mid ? 0 : lat;
            if (yd - y0 > 1) boxAt(B.gba, rp, latC, y0, mid ? Math.max(0.45, 2 * mh - 0.15) : 1.4, yd - y0, 9, concrete, 3);
          }
          break;
        }
        case 'eqGantry': {
          this.gantry(ctx, sp.s, Rw, []);
          for (const lat of [3.5, 7.0, 10.5]) boxAt(B.metal, this.rowAt(sp.s - 0.5), lat, r.h + 5.3, 0.3, 0.3, 0.6, rgb(0x2c2f33));
          break;
        }
        case 'fuel': {
          // station-service accessible depuis le BP (porte de la Villette)
          const Hr = r.h < -0.35 ? r.h : 0;
          const lat = Rw + (Hr < -1.2 ? 1.55 + (-Hr - 1.1) * 1.55 + 13 : 16), y = Hr < -1.2 ? 0 : r.h;
          boxAt(B.gba, r, lat, y - 0.05, 22, 0.1, 40, rgb(0x8a8883), 4);                 // aire
          for (const dx of [-8, 8]) for (const dz of [-6, 6]) boxAt(B.metal, this.rowAt(sp.s + dz), lat + dx, y, 0.35, 5.0, 0.35, rgb(0xd9dcde));
          boxAt(B.metal, r, lat, y + 5.0, 21, 0.9, 16, rgb(0xc8102e));                   // auvent
          boxAt(B.metal, r, lat, y + 4.98, 20.6, 0.04, 15.6, rgb(0xf4f4f2));             // sous-face
          for (const dx of [-4, 4]) for (const dz of [-3, 3]) {
            boxAt(B.metal, this.rowAt(sp.s + dz), lat + dx, y, 0.6, 1.7, 1.0, rgb(0xeeeeee)); // pompes
            boxAt(B.metal, this.rowAt(sp.s + dz), lat + dx, y + 1.1, 0.62, 0.35, 1.02, rgb(0xc8102e));
          }
          boxAt(B.metal, this.rowAt(sp.s + 18), lat + 2, y, 14, 3.8, 9, rgb(0xe7e3da));      // boutique
          boxAt(B.metal, this.rowAt(sp.s + 13.4), lat + 2, y + 0.4, 12, 2.6, 0.1, rgb(0x34404a)); // vitrine
          boxAt(B.metal, this.rowAt(sp.s - 24), Rw + 2.2, r.h, 0.2, 6.5, 0.2, steel);      // totem (prix)
          boxAt(B.metal, this.rowAt(sp.s - 24), Rw + 2.2, r.h + 4.0, 1.4, 2.5, 0.3, rgb(0xc8102e));
          boxAt(B.metal, this.rowAt(sp.s - 24.2), Rw + 2.2, r.h + 4.3, 1.1, 1.6, 0.05, rgb(0xf4f4f2));
          break;
        }
        case 'mast': {
          // mât d'éclairage de grande hauteur à couronne (échangeur de la porte Maillot)
          const sd = sp.side || 1, E = sd > 0 ? Rw : Em;
          const lat = sd * (E + 9), g = P(r, lat, ground);
          cylinder(B.metal, g[0], ground, g[2], 0.55, 0.25, 32, 10, steel);
          for (let k = 0; k < 6; k++) {
            const a = (k / 6) * Math.PI * 2, x = g[0] + Math.cos(a) * 1.2, z = g[2] + Math.sin(a) * 1.2;
            boxWorld(B.lamp, x, ground + 31.6, z, 0.6, 0.35, 0.6, 1, 0, [1, 1, 1]);
            ctx.glow.push(x, ground + 31.5, z);
          }
          boxWorld(B.metal, g[0], ground + 32, g[2], 3.0, 0.3, 3.0, 1, 0, steel);
          break;
        }
      }
    }
  }

  // ---------- silhouette lointaine procédurale (au-delà des données OSM) ----------
  // Au-delà des bâtiments OSM (> 270 m) : îlots continus façon Paris intra-muros
  // (immeubles de 6-8 niveaux, toits en zinc) côté Paris, tissu de banlieue en face.
  buildFarSkyline(ctx) {
    const { s0, len, rand } = ctx;
    const t = this.track, lu = this.scenery.landuse, p = {};
    const blocked = new Set(['wood', 'park', 'water', 'rail', 'pitch', 'cemetery']);
    for (const side of [1, -1]) {
      for (const d0 of [275, 335, 405, 490]) {
        let s = s0 + rand() * 6;
        while (s < s0 + len) {
          const w = 11 + rand() * 15;
          if (rand() < 0.12) { s += 14 + rand() * 6; continue; } // rue transversale
          const sm = s + w / 2;
          t.pointAt(sm, p);
          const dist = d0 + (rand() - 0.5) * 10, depth = 12 + rand() * 6;
          const cx = p.x + p.rx * side * (dist + depth / 2), cz = p.z + p.rz * side * (dist + depth / 2);
          s += w + (rand() < 0.15 ? 4 : 0.2);
          if (t.woodAt(sm)) continue;
          const k = lu.at(cx, cz);
          if (k && blocked.has(k)) continue;
          const r = rand();
          let fac, h;
          if (side > 0) {
            fac = r < 0.6 ? 1 : r < 0.8 ? 0 : r < 0.92 ? 4 : 2;
            h = fac === 2 ? 28 + rand() * 25 : 17 + rand() * 7;
          } else {
            fac = r < 0.3 ? 1 : r < 0.6 ? 4 : r < 0.82 ? 2 : 3;
            h = fac === 2 ? 22 + rand() * 30 : fac === 3 ? 25 + rand() * 40 : 12 + rand() * 12;
          }
          this.scenery.drawBuilding({ kind: 'box', cx, cz, w, d: depth, ang: Math.atan2(p.tz, p.tx), h, fac, seed: rand() }, ctx.B.fac, ctx.B.roof);
        }
      }
    }
  }

  // ============================================================
  // Signalisation et équipements
  // ============================================================
  addSign(ctx, s, lat, y, tex, w, h, reverse = false, yaw = 0) {
    const p = this._p;
    if (tex && tex.tex) tex = tex.tex;
    this.track.pointAt(s, p);
    // quad orienté vers les usagers qui arrivent (sens intérieur) ; reverse = sens extérieur
    const fx = reverse ? p.tx : -p.tx, fz = reverse ? p.tz : -p.tz; // normale
    const c = Math.cos(yaw), sn = Math.sin(yaw);
    const nx = fx * c + fz * sn, nz = fz * c - fx * sn;
    const ax = nz, az = -nx; // axe « droite » du panneau vu de face
    const cx = p.x + p.rx * lat, cz = p.z + p.rz * lat;
    if (!ctx.signs) ctx.signs = new Map();
    if (!ctx.signs.has(tex)) ctx.signs.set(tex, new Batch());
    const B = ctx.signs.get(tex), col = [1, 1, 1];
    const hw = w / 2, hh = h / 2;
    const a = B.v(cx - ax * hw, y - hh, cz - az * hw, 0, 0, col);
    const b = B.v(cx + ax * hw, y - hh, cz + az * hw, 1, 0, col);
    const d = B.v(cx + ax * hw, y + hh, cz + az * hw, 1, 1, col);
    const e = B.v(cx - ax * hw, y + hh, cz - az * hw, 0, 1, col);
    B.quad(a, b, d, e);
    if (this.signLog) this.signLog.push({ s, lat, w, h, y, rev: reverse, c: [cx, cz], ax: [ax, az], n: [nx, nz], uuid: tex.uuid });   // contrôle automatique (tools/signcheck.py)
  }
  flushSigns(ctx) {
    if (!ctx.signs) return;
    for (const [tex, B] of ctx.signs) {
      const g = B.build(this.T);
      if (!g) continue;
      const mesh = new this.T.Mesh(g, this.signMat(tex));
      ctx.group.add(mesh);
      ctx.geoms.push(g);
    }
  }
  rowAt(s) {
    const p = {};
    this.track.pointAt(s, p);
    return { x: p.x, z: p.z, rx: p.rx, rz: p.rz, tx: p.tx, tz: p.tz, h: p.y, s };
  }
  // ============================================================
  // v17 : RIVE — emplacement sûr des équipements de bord (relevé du tour complet)
  // Reprend exactement le profil de buildSide (DBA E+0,55→0,95, mur de tranchée E+1,25,
  // parapet de viaduc E+0,6→1,05 + garde-corps E+0,85, écrans E+1,5, grillage E+1,6, haie E+1,7,
  // talus) et le bord extérieur RÉEL (bretelles divergentes comprises) : un mât n'est jamais
  // sur une chaussée, un panneau jamais dans un mur, un écran ou un talus.
  // ============================================================
  rive(s, side = 1) {
    const t = this.track, r = this.makeRows(s, 5)[0];
    const E = side > 0 ? r.R : r.Lft, H = side > 0 ? r.RH : r.LH;
    const sv = this.survey.side(s, side);
    const trench = H < -0.35 || r.cover;
    const via = r.viaduct && H > 2;
    const NOISE = { beige: 4.0, blanc: 3.4, brique: 3.6, tole: 3.6, lames: 4.2, vert: 4.6, medaillons: 4.2,
      cadreRouge: 3.4, persiennes: 4.8, toleBrune: 3.4, jambes: 3.6, ondule: 5.2, onduleVert: 5.2, hublots: 3.4, redents: 4.4, vitre: 3.2 };
    const screen = sv.screen || (sv.wall === 'talus' ? 'talus' : 'grilleVerte');
    const slope = trench && !r.cover && sv.wall === 'talus';
    const o = { s, r, E, H, side, trench, via, slope, cover: r.cover, screen };
    if (trench) {
      o.post = E + 1.08; o.postY = H;
      // face libre maximale selon la hauteur du bas du panneau (au-dessus de H)
      o.face = (b) => (slope ? (b < 1.15 ? E + 1.2 : E + 1.55 + (b - 1.1) * 1.55 - 0.1) : E + 1.19);
    } else if (via) {
      o.post = E + 0.78; o.postY = H + 0.95;
      const scr = NOISE[screen];
      o.face = (b) => (!scr && b > 2.1 ? E + 2.2 : E + 0.78);
    } else {
      o.post = E + 1.18; o.postY = H;
      const scr = NOISE[screen];
      const railed = screen === 'grilleVerte' || screen === 'grilleNoire' || screen === 'grilleGrise' || screen === 'grilleBlanche';
      o.face = (b) => {
        let f = scr ? E + 1.44 : screen === 'grillage' ? (b > 2.1 ? E + 3.5 : E + 1.54) : E + 3.5;
        if (railed && b < 1.95) f = Math.min(f, E + 0.8);
        if (['haieRouge', 'lierre', 'arbustes'].includes(sv.veg) && !scr && b < 2.0) f = Math.min(f, E + 1.64);
        return f;
      };
    }
    // bord intérieur autorisé : jamais au-dessus d'une voie ; au-dessus de l'accotement seulement en hauteur
    o.inner = (b) => E + (b >= 1.9 ? -0.2 : 0.35);   // v52 : à plus de 1,9 m, le panneau peut dépasser au-dessus du muret (relevé)
    return o;
  }
  // v53
  // panneau de rive : renvoie {lat, bottom, w, h} ajusté (rehaussé ou réduit si la place manque)
  // v52 : emplacement d'un panneau de rive destiné au périphérique. Quand une bretelle se détache, le panneau se plante
  // dans le musoir (entre la chaussée et la bretelle), jamais de l'autre côté de la bretelle ; si la place manque, on
  // cherche le point le plus proche où il tient.
  riveFor(s0, exact = false) {
    const R = this.ramps, t = this.track, memo = (this._riveMemo ||= new Map());
    // v53 : plan établi une fois pour toutes, dans l'ordre du parcours (deux panneaux déplacés n'occupent jamais la même place)
    if (!this._rivePlan) { this._rivePlan = []; for (const f of this.features.filter((f) => RIVE_T.has(f.type) && !f.median).sort((a, b) => a.s - b.s)) this.riveFor(f.s); }
    if (!exact && memo.has(s0)) return memo.get(s0);
    const taken = (s) => this._rivePlan.some((q) => Math.abs(q - s) < 7);
    const test = (s) => {
      if (!exact && taken(s)) return null;
      const h = t.elevationAt(s), A = R.at(s, h), L = A.filter((o) => !o.parallel); if (!L.length) return A.length && s !== s0 ? null : this.rive(s, 1);
      const o = L[0], sep = R.sepOff(o, s, h, L); if (sep == null || o.g < 1.7) return null;
      const Em = t.mainEdgeAt(s), dz = o.hr - h, W = R.SEPW || 0.3;
      if (dz > 1.1) { const face = Em + sep - W - 0.08; return face - Em < 0.95 ? null : { s, r: this.makeRows(s, 5)[0], E: Em, H: h, side: 1, trench: true, post: face - 0.16, postY: h, face: () => face, inner: () => Em - 0.2, gore: true }; }
      const face = Em + Math.min(o.gap - 0.2, sep + 1.4);
      return { s, r: this.makeRows(s, 5)[0], E: Em, H: h, side: 1, trench: false, post: Em + sep, postY: Math.min(h, o.hr) + 0.6, face: () => face, inner: () => Em - 0.1, gore: true };
    };
    if (exact) return test(s0) || this.rive(s0, 1);
    let rv = null;
    // v53 : au droit d'une voie accolée (sortie ou entrée), l'équipement se plante dans le musoir tout proche, jamais au-delà de la bretelle
    for (const o of R.at(s0, t.elevationAt(s0))) if (!o.phys && o.r.d && !rv) { const X = o.r.kind === 'X', e = X ? o.r.b - s0 : s0 - o.r.b; if (e < 95) for (let k = 2; k < 40 && !rv; k += 3) { const q = test(o.r.b + (X ? k : -k)); if (q && q.gore) rv = q; } }
    for (let k = 0; k <= 30 && !rv; k++) for (const g of k ? [-4 * k, 4 * k] : [0]) { rv = test(s0 + g); if (rv) break; }
    if (!rv) { rv = this.rive(s0, 1); rv.far = true; } this._rivePlan.push(rv.s); memo.set(s0, rv); return rv;
  }
  // v52 : axes de vue vers les panneaux — aucun arbre ne pousse devant (comme en vrai, où ils sont élagués)
  signViews() {
    if (this._views) return this._views;
    const V = (this._views = []), t = this.track;
    for (const f of this.features) {
      if (f.type === 'rg' || f.type === 'bridgeSign') { const nL = t.lanesAt(f.s); V.push([f.s, CFG.INNER_EDGE - 0.5, Math.max(CFG.INNER_EDGE + LW * nL + 1, Math.min(this.ramps.outerEdge(f.s, t.elevationAt(f.s)), CFG.INNER_EDGE + LW * nL + 7))]); }
      else if (RIVE_T.has(f.type) && !f.median) { const rv = this.riveFor(f.s), w = f.type === 'tourist' || f.type === 'presign' || f.type === 'board' ? 1.6 : 0.6; V.push([rv.s, rv.post - w - 0.4, rv.post + w]); }
      else if (f.type === 'hov' || f.type === 'hovInfo' || f.type === 'radar' || f.median || f.both) V.push([f.s, -0.6, 0.6]);
    }
    return V;
  }
  nearSign(s, lat) { return this.signViews().some(([a, l0, l1]) => a - s > -5 && a - s < 15 && lat > l0 - 1 && lat < l1 + 1 && l1 - l0 < 4); }
  masksSign(s, lat, rad) {
    for (const [a, l0, l1] of this.signViews()) {
      let d = a - s; if (d > 17000) d -= this.track.length; if (d < -3.5 || d > 62) continue;
      const rd = d < 14 && l1 - l0 < 5 ? rad * 1.5 : rad;   // houppier au ras du panneau
      const k = Math.max(0, d) / 60, x0 = l0 + (5 - l0) * k, x1 = l1 + (8 - l1) * k;
      if (lat > Math.min(x0, x1) - rd && lat < Math.max(x0, x1) + rd) return true;
    }
    return false;
  }
  rivePanel(rv, w, h, bottom, prefer = null) {
    let b = bottom;
    let k = 1;
    for (let it = 0; it < 3; it++) {
      const room = rv.face(b) - rv.inner(b);
      if (room >= w * k) break;
      if (b < 2.0) { b = 2.0; continue; }
      k = 0; // ne tient pas : traité ci-dessous
      break;
    }
    if (k === 0) {
      // v21 : jamais dans le mur. À ciel ouvert, le panneau passe en potence au-dessus de
      // l'accotement / de la voie de droite (gabarit 5 m), entièrement devant le mur ;
      // sous couverture (hauteur limitée), il est réduit pour tenir entre la DBA et la paroi.
      if (!rv.cover && w > 1.3 && !rv.gore) {
        b = Math.max(b, 5.0);
        const face = rv.face(b);
        return { lat: face - w / 2 - 0.08, bottom: b, w, h, cantilever: true };
      }
      const room = rv.face(b) - rv.inner(b) - 0.06;
      k = clamp(room / w, 0.3, 1);
    }
    const W = w * k, Hh = h * k;
    const want = prefer == null ? rv.post : prefer;
    const lat = clamp(want, rv.inner(b) + W / 2, Math.min(Math.max(rv.inner(b) + W / 2, rv.face(b) - W / 2), rv.face(b) - W / 2 - 0.04));
    return { lat, bottom: b, w: W, h: Hh };
  }
  // panneau de rive complet : mât (hors chaussée), console si le panneau est déporté, dos métallique
  riveSign(ctx, s, rv, tex, w, h, bottom, opts = {}) {
    if (rv.s != null && Math.abs(rv.s - s) > 0.5) s = rv.s + (s - Math.round(s));
    const B = ctx.B, sd = rv.side, rev = sd < 0;
    const pl = this.rivePanel(rv, w, h, bottom, opts.prefer);
    const y0 = rv.H + pl.bottom;
    this.addSign(ctx, s, sd * pl.lat, y0 + pl.h / 2, tex, pl.w, pl.h, rev);
    const off = rev ? -0.07 : 0.07;
    this.signBack(ctx, s, off, sd * pl.lat, y0, tex, pl.w, pl.h, rev);
    const pr = this.rowAt(s + off * 2), col = rgb(0x868b91);
    const top = y0 + pl.h * 0.85;
    boxAt(B.metal, pr, sd * rv.post, rv.postY - 0.05, 0.1, top - rv.postY + 0.05, 0.1, col);
    if (Math.abs(pl.lat - rv.post) > 0.12) {
      // console horizontale (panneau déporté au-dessus de l'accotement)
      for (const yy of [y0 + pl.h * 0.25, y0 + pl.h * 0.75]) {
        const a = Math.min(pl.lat, rv.post), b2 = Math.max(pl.lat, rv.post);
        boxAt(B.metal, pr, sd * (a + b2) / 2, yy, b2 - a + 0.1, 0.07, 0.07, col);
      }
    }
    return pl;
  }

  // v52 : panneau sur mât unique planté dans le terre-plein, jamais au droit d'un candélabre
  medSign(ctx, s, tex, w, h, bottom, depth = 0.05) {
    if (this.survey.lampStyle(s) === 'medY') { const ph = wrap(s - 7, 37); if (ph < 4) s += 4 - ph; else if (ph > 33) s -= ph - 33; }
    const rm = this.rowAt(s), mh = this.medianHalf(rm), y0 = rm.h + (mh > 0.42 ? 0.1 : 0.82), B = ctx.B;
    this.addSign(ctx, s - depth / 2 - 0.02, 0, rm.h + bottom + h / 2, tex, w, h);
    if (depth > 0.1) boxAt(B.metal, rm, 0, rm.h + bottom, w, h, depth, rgb(0x2a2d30)); else this.signBack(ctx, s, 0.04, 0, rm.h + bottom, tex, w, h, false);
    boxAt(B.metal, this.rowAt(s + depth / 2 + 0.08), 0, y0, 0.12, rm.h + bottom + h * 0.6 - y0, 0.12, rgb(0x3c4043));
  }

  // dos du panneau : tôle de même silhouette pour les panneaux découpés (ronds…),
  // caisson rectangulaire sinon
  signBack(ctx, s, off, lat, yBottom, tex, w, h, rev) {
    if (tex && (tex.round || tex.shaped)) {
      this.addSign(ctx, s + off * 0.25, lat, yBottom + h / 2, signBackTexture(this.T, tex), w, h, !rev);
    } else boxAt(ctx.B.metal, this.rowAt(s + off), lat, yBottom, w, h, 0.05, rgb(0x6d7177), 1);
  }

  // panneau avec dos métallique + supports
  postedPanel(ctx, s, lat, yBottom, panel, posts = 2, reverse = false) {
    const r = this.rowAt(s);
    const { w, h } = panel;
    this.addSign(ctx, s, lat, yBottom + h / 2, panel.tex, w, h, reverse);
    const off = reverse ? -0.07 : 0.07;
    boxAt(ctx.B.metal, this.rowAt(s + off), lat, yBottom, w, h, 0.05, rgb(0x6d7177), 1);
    const pr = this.rowAt(s + off * 2);
    const xs = posts === 1 ? [0] : [-w * 0.32, w * 0.32];
    for (const dx of xs) boxAt(ctx.B.metal, pr, lat + dx, r.h - 0.1, 0.11, yBottom - r.h + h * 0.8, 0.11, rgb(0x868b91));
  }

  buildFeatures(ctx) {
    const { s0, len, B } = ctx;
    const t = this.track, T = this.T, L = t.length;
    const F = this.features;
    // recherche dichotomique du premier équipement ≥ s0
    let lo = 0, hi = F.length;
    while (lo < hi) { const m = (lo + hi) >> 1; if (F[m].s < s0) lo = m + 1; else hi = m; }
    for (let i = lo; i < F.length && F[i].s < s0 + len; i++) {
      const f = F[i];
      const r = this.rowAt(f.s);
      const Em = t.mainEdgeAt(f.s);
      const rampW = this.ramps.parallelWidth(f.s, r.h);
      const Eo = this.ramps.outerEdge(f.s, r.h);   // v17 : bord réel (bretelles divergentes comprises)
      let rv = RIVE_T.has(f.type) && !f.median ? this.riveFor(f.s) : this.rive(f.s, 1);
      if ((rv.far || rv.gore) && f.type === 'sos') continue;   // borne qui se retrouverait de l'autre côté d'une bretelle
      if (f.dx) { const o = rv; rv = { ...o, post: o.post + f.dx, face: (b) => o.face(b) + f.dx, inner: (b) => o.inner(b) + f.dx }; }
      const trench = r.h < -0.35 || t.coverAt(f.s);
      const viad = !!t.onViaduct(f.s) && r.h > 2;
      // position latérale d'un panneau de bord : jamais dans le mur ni derrière le parapet
      const side = (w) => (trench ? Eo + 1.12 - w / 2 : viad ? Eo + 0.82 : Math.max(Eo + 1.3, Eo + 0.8 + w / 2));
      switch (f.type) {
        case 'gantry': {
          this.gantry(ctx, f.s, Eo, this.layoutCols(f.cols, t.lanesAt(f.s), rampW));
          break;
        }
        case 'rg': {
          // v28/v52 : portique ou potence relevé — piles de plaques placées voie par voie, écran éventuel, signaux éteints
          const nL = t.lanesAt(f.s), xR = CFG.INNER_EDGE + LW * nL + rampW, apart = rampW < 0.5 && Eo - xR > 3.2 && !this.ramps.at(f.s, r.h).some((o) => !o.parallel && Math.abs(o.hr - r.h) > 1.5);   // bretelle déjà détachée : 'R' = au-dessus d'elle
          const latOf = (at) => (at === 'R' ? apart ? Math.min(Eo - 2.4, xR + 3.4) : CFG.INNER_EDGE + LW * (nL - 0.5) + rampW / 2 + (rampW > 0 ? LW / 2 : 0) : CFG.INNER_EDGE + LW * at);
          const panels = [];
          for (const p of f.panels) {
            if (p.svc != null) { const st = svcTexture(T, p.svc); panels.push({ tex: st.tex, w: st.w * 0.6, h: st.h * 0.6, lat: latOf(p.at) }); continue; }
            const st = bpStack(T, p.lines), k = 0.86;
            panels.push({ tex: st.tex, w: st.w * k, h: st.h * k, lat: latOf(p.at), right: p.at === 'R' });
          }
          if (f.vms) { const c = f.vms.panel.cv, w = f.big ? 7.0 : 6.2; panels.push({ tex: f.vms.panel.tex, w, h: w * c.height / c.width, lat: latOf(f.vmsAt), vms: true, big: f.big }); }
          spread(panels, CFG.INNER_EDGE - 0.5, Math.max(xR + 0.9, Eo + 0.35));
          (this.gantryLog ||= new Map()).set(f.s, panels);
          this.gantry(ctx, f.s, Eo, panels, false, { style: f.style || 'grey', cant: f.cant, cantR: f.cantR, light: f.light, sigs: f.sigs?.map(latOf), sigTop: f.sigTop });
          break;
        }
        case 'ceilVms': { // écran-bandeau sous l'entrée de la couverture
          const c = f.vms.panel.cv, w = 6.2, h = w * c.height / c.width, y = r.h + CEIL - 0.1 - h, lat = CFG.INNER_EDGE + LW * f.vmsAt;
          this.addSign(ctx, f.s - 0.2, lat, y + h / 2, f.vms.panel.tex, w, h); boxAt(B.metal, r, lat, y - 0.05, w + 0.1, h + 0.15, 0.34, rgb(0x2a2d30));
          break;
        }
        case 'svc': {
          const st = svcTexture(T, f.dist); this.riveSign(ctx, f.s, rv, st.tex, 0.62, 0.62 * st.h / st.w, 2.2);
          break;
        }
        case 'hovInfo': {
          const st = hovInfoTexture(T); this.medSign(ctx, f.s, st.tex, 1.05, 1.05 * st.h / st.w, 2.2);
          break;
        }
        case 'presign': {
          // v28 : présignalisation de rive
          const st = bpStack(T, f.lines, 0), k = Math.min(1, 2.9 / st.w);
          this.riveSign(ctx, f.s, rv, st.tex, st.w * k, st.h * k, 2.3);
          break;
        }
        case 'board': {   // v31 : panneau de rive sur mâts, sans caisson
          const st = bpStack(T, f.lines, 0), k = Math.min(0.8, 3 / st.w);
          this.riveSign(ctx, f.s, rv, st.tex, st.w * k, st.h * k, 1.9);
          break;
        }
        case 'danger': {
          this.riveSign(ctx, f.s, rv, dangerTexture(T, 'x'), 1.0, 1.0, 2.0);
          break;
        }
        case 'textPanel': {
          const st = textPanelTexture(T, f.lines), w = 2.3;
          this.riveSign(ctx, f.s, rv, st.tex, w, w * st.h / st.w, 1.6);
          break;
        }
        case 'tunnelSign': {
          const st = tunnelSignTexture(T, f.name, f.dist);
          this.riveSign(ctx, f.s, rv, st, 1.0, 1.74, 1.8);
          if (f.both) this.medSign(ctx, f.s, st.tex || st, 0.9, 1.57, 1.9);
          break;
        }
        case 'eqGantry': {
          // v28 : portique de contrôle (passerelle technique hérissée de caméras et de capteurs)
          this.gantry(ctx, f.s, Eo, []);
          const nL = t.lanesAt(f.s), yy = r.h + 5.0;
          const rc = this.rowAt(f.s - 0.5);
          for (let l = 0; l < nL; l++) for (const dx of [-0.9, 0, 0.9]) {
            const lat = CFG.INNER_EDGE + LW * (l + 0.5) + dx;
            boxAt(B.metal, rc, lat, yy + (dx ? 1.25 : -0.45), 0.22, 0.3, 0.5, rgb(dx ? 0xd8dadc : 0x2a2c2e));
            if (dx) boxAt(B.metal, rc, lat, yy + 0.9, 0.06, 0.4, 0.06, rgb(0x8f979c));
          }
          boxAt(B.metal, this.rowAt(f.s + 0.5), CFG.INNER_EDGE + LW * nL / 2, yy + 1.2, LW * nL + 2, 1.0, 0.05, rgb(0x7d858c));
          break;
        }
        case 'sosDist': {
          const st = sosDistTexture(T, f.dist);
          this.riveSign(ctx, f.s, rv, st.tex, 0.62, 0.27, 2.6);
          break;
        }
        case 'obridge': {
          // v28 : pont de porte franchissant les deux sens (tablier béton, garde-corps, culées, pile sur le TPC)
          const Lw = t.mainEdgeAt(f.s), Rw = inReal(f.s) ? Math.max(Eo, ...[-0.5, -0.25, 0.25, 0.5].map((k) => { const q = f.s + k * (f.len || 20); return this.ramps.outerEdge(q, t.elevationAt(q)); })) : Eo;   // v31 : culée hors gabarit sur toute la longueur
          const yd = Math.max(r.h + 5.7, 0.35), len = f.len || 20;
          const xL = f.extL || 13, xR = f.extR || 13, span = Rw + Lw + xL + xR, cx = (Rw + xR - Lw - xL) / 2;   // v35 : rampes en estacade prolongées
          for (let x = 24; x < xL - 4; x += 24) boxAt(B.gba, r, -(Lw + x), 0, 2.6, yd, .9, rgb(0x9a968d), 3);
          const TH = f.slim ? 0.6 : 1.15;
          const conc = rgb(f.dark ? 0x6a6761 : 0xbdb8ad), concD = rgb(f.dark ? 0x45433f : 0x8f8b83), stone = rgb(0xa58f6f);
          boxAt(B.gba, r, cx, yd, span, TH, len, conc, 4);                        // tablier
          boxAt(B.gba, r, cx, yd - 0.22, span, 0.22, len - 1.2, concD, 4);          // sous-face
          for (const e of [-len / 2 + 0.18, len / 2 - 0.18]) {                      // garde-corps des deux rives du pont
            const rr = this.rowAt(f.s + e);
            if (f.parapet === 'cage') {   // passerelle : cage grillagée verte en arceaux
              const a0 = P(rr, cx - span / 2, 0), a1 = P(rr, cx + span / 2, 0);
              this.railQuad(B.bars, [a0[0], a0[2]], [a1[0], a1[2]], yd + TH, 2.6, rgb(0x4f8a66), 2);
              boxAt(B.metal, rr, cx, yd + 3.75, span, 0.1, 0.1, rgb(0x4f8a66));
            } else if (f.parapet === 'balustrade') {
              boxAt(B.gba, rr, cx, yd + TH, span, 0.25, 0.36, rgb(0xcfc9bc), 4);
              for (let x = -span / 2 + 0.6; x < span / 2; x += 1.2) boxAt(B.gba, rr, cx + x, yd + TH + 0.25, 0.34, 0.62, 0.3, rgb(0xcfc9bc));
              boxAt(B.gba, rr, cx, yd + TH + 0.87, span, 0.2, 0.4, rgb(0xd6d0c3), 4);
            } else {
              const a0 = P(rr, cx - span / 2, 0), a1 = P(rr, cx + span / 2, 0);
              boxAt(B.gba, rr, cx, yd + TH, span, 0.28, 0.3, rgb(0xcfc9bc), 4);
              this.railQuad(B.bars, [a0[0], a0[2]], [a1[0], a1[2]], yd + TH + 0.28, 0.95, rgb(0x8d979c), 2);
            }
          }
          // culées en meulière derrière les DBA de rive, pile(s) dans l'axe du TPC
          for (const lat of [-(Lw + 2.4), Rw + 2.4]) if (yd - r.h > 1) boxAt(B.gba, r, lat, r.h, 2.2, yd - r.h, len, stone, 3);
          const mh = this.medianHalf(r), y0 = r.h + (mh > 0.42 ? 0.1 : 0.82);
          if (f.piers === 'round') { for (let e = -len / 2 + 2; e <= len / 2 - 2; e += 4) boxAt(B.gba, this.rowAt(f.s + e), 0, y0, 0.5, yd - y0, 0.5, conc); }
          else if (len > 22 && inReal(f.s)) { for (let e = -len / 2 + 3; e <= len / 2 - 3; e += 7.5) boxAt(B.mat.beton, this.rowAt(f.s + e), 0, y0, Math.max(0.5, 2 * mh - 0.35), yd - y0, 4.2, conc, 6); }   // v31 : voiles percés (relevé)
          else boxAt(B.gba, r, 0, y0, Math.max(0.45, 2 * mh - 0.15), yd - y0, len - 4, conc, 3);
          break;
        }
        case 'bridgeSign': {
          // panneaux fixés sur la tête du pont de la porte (cf. « A13 ROUEN | Pte d'AUTEUIL | D910 100 m BOULOGNE »)
          const yb = f.top ? Math.max(r.h + 5.7, 0.35) + 0.1 : r.h + CEIL - 0.55;   // top : plaques posées sur le tablier d'un pont de porte
          const panels = this.layoutCols(f.cols, t.lanesAt(f.s), rampW);
          if (f.svc) { const st = svcTexture(T, f.svc), R = panels.reduce((m, q) => Math.max(m, q.lat + q.w / 2), 0); panels.push({ tex: st.tex, w: 0.8, h: 0.8 * st.h / st.w, lat: R + 0.7 }); }
          if (f.dx) for (const q of panels) q.lat += f.dx;
          const maxH = panels.reduce((m, q) => Math.max(m, q.h), 0);
          for (const q of panels) {
            const y = yb + (maxH - q.h);
            this.addSign(ctx, f.s, q.lat, y + q.h / 2, q.tex, q.w, q.h);
            this.signBack(ctx, f.s, 0.06, q.lat, y, q.tex, q.w, q.h, false);
          }
          break;
        }
        case 'gore': break;   // v53 : la balise est posée au nez du muret relevé (buildRampStructures)
        case 'limit': {
          if (f.radar) { const st = radarTexture(T, 50); this.riveSign(ctx, f.s, rv, st.tex, 0.95, 0.95 * st.h / st.w, 1.7); break; }
          const tex = speedLimitTexture(T, 50);
          if (f.median) {
            // v17 : jamais au droit d'un candélabre ou d'une potence plantés sur le TPC
            let sm = f.s;
            if (this.survey.lampStyle(sm) === 'medY') { const ph = wrap(sm - 7, 37); if (ph < 5 || ph > 32) sm += 18.5 - ph; }
            const rm = this.rowAt(sm), mh = this.medianHalf(rm);
            const y0 = rm.h + (mh > 0.42 ? 0.1 : 0.82);
            this.addSign(ctx, sm, 0.47, rm.h + 2.3, tex, 0.9, 0.9);
            this.addSign(ctx, sm, -0.47, rm.h + 2.3, tex, 0.9, 0.9, true);
            boxAt(B.metal, rm, 0, y0, 0.08, rm.h + 1.95 - y0, 0.08, rgb(0x868b91));
          } else {
            this.riveSign(ctx, f.s, rv, tex, 0.9, 0.9, f.rappel ? 2.3 : 1.95);
            if (f.rappel) this.riveSign(ctx, f.s - 0.03, rv, textPanelTexture(T, ['RAPPEL']).tex, 0.8, 0.24, 2.0);
          }
          break;
        }
        case 'noStop': {
          const tex = noStoppingTexture(T, true);
          this.riveSign(ctx, f.s, rv, tex, 0.75, 1.0, 1.9);
          if (f.noMed) break;
          let sm = f.s + 4;
          if (this.survey.lampStyle(sm) === 'medY') { const ph = wrap(sm - 7, 37); if (ph < 5 || ph > 32) sm += 18.5 - ph; }
          const rm = this.rowAt(sm), mh = this.medianHalf(rm);
          const y0 = rm.h + (mh > 0.42 ? 0.1 : 0.82);
          this.addSign(ctx, sm, 0.42, rm.h + 2.45, tex, 0.7, 0.93);
          this.signBack(ctx, sm, 0.06, 0.42, rm.h + 1.985, tex, 0.7, 0.93, false);
          boxAt(B.metal, this.rowAt(sm + 0.12), 0.06, y0, 0.08, rm.h + 2.8 - y0, 0.08, rgb(0x868b91));
          break;
        }
        case 'tourist': {
          const st = touristTexture(T, f.title, f.sub, f.picto, f.bottom || null);
          this.riveSign(ctx, f.s, rv, st.tex, 3.2, 3.2 * st.h / st.w, 1.4);
          break;
        }
        case 'hov': { // v52 : écran portrait sur mât de terre-plein (jamais de potence au-dessus de la voie)
          const st = hovTexture(T, f.msg?.[0], f.msg?.[1], !!f.limit); this.medSign(ctx, f.s, st.tex, 1.0, 1.0 * st.h / st.w, 2.3, 0.26);
          break;
        }
        case 'radar': { // v52 : cabine grise posée sur le terre-plein, face à bandes jaunes et noires tournée vers le trafic
          const mh = this.medianHalf(r), y0 = r.h + (mh > 0.42 ? 0.1 : 0.8), top = r.h + 2.55, g = rgb(0xa4a9aa);
          boxAt(B.metal, r, 0, y0, 0.5, top - 1.5 - y0 > 0.05 ? top - 1.5 - y0 : 0.05, 0.5, rgb(0x8f9495));
          boxAt(B.metal, r, 0, top - 1.75, 0.54, 1.75, 0.66, g); boxAt(B.metal, r, 0, top, 0.6, 0.05, 0.72, rgb(0x83888a));
          this.addSign(ctx, f.s - 0.345, 0, top - 0.875, radarFaceTexture(T).tex, 0.54, 1.72);
          break;
        }
        case 'radarSign': {
          const st = radarTexture(T, 50); this.riveSign(ctx, f.s, rv, st.tex, 0.95, 0.95 * st.h / st.w, 1.7);
          break;
        }
        case 'sos': {
          // borne d'appel d'urgence : en niche contre le mur en tranchée/couverture, derrière la DBA ailleurs
          const lat = rv.trench ? rv.face(1) - 0.18 : rv.post + (rv.via ? 0 : 0.1);
          const yb = rv.trench ? rv.H + 0.86 : rv.postY;
          const d = rv.trench ? 0.32 : 0.4;
          const q = this.rowAt(rv.s);
          boxAt(B.metal, q, lat, yb, d, 1.35, 0.55, rgb(0xe8701a));
          boxAt(B.metal, q, lat, yb + 1.35, d + 0.05, 0.08, 0.6, rgb(0xd0d0d0));
          this.addSign(ctx, rv.s, Math.min(lat - d / 2 + 0.12, rv.face(yb - rv.H + 1.9) - 0.26), yb + 1.95, sosTexture(T), 0.45, 0.6);
          break;
        }
        case 'cctv': {
          if (t.coverAt(f.s) || (!rv.gore && this.ramps.at(f.s, r.h).length)) break;
          const cv = f.left ? this.rive(f.s, -1) : rv;
          const sd = cv.side, lat = sd * cv.post;
          const g = rgb(0x8d9298), gd = rgb(0x5d6268);
          boxAt(B.metal, r, lat, cv.postY, 0.2, 7.2, 0.2, g);                 // mât
          boxAt(B.metal, r, sd * (cv.post - 0.3), cv.postY + 7.0, 0.7, 0.12, 0.12, g); // potence
          boxAt(B.metal, r, sd * (cv.post - 0.6), cv.postY + 6.75, 0.38, 0.28, 0.5, gd); // caméra dôme
          if (!cv.trench && !cv.via) boxAt(B.metal, r, sd * (cv.post + 0.05), cv.postY, 0.35, 1.25, 0.8, gd); // armoire technique
          break;
        }
        case 'pr': {
          if (t.coverAt(f.s)) break;
          this.addSign(ctx, f.s, 0.12, r.h + 1.05, prPlateTexture(T, f.km), 0.3, 0.38);
          break;
        }
      }
    }
  }

  // v17 : disposition de 1 à 3 colonnes de panneaux (suite lointaine | sortie suivante | cette sortie)
  // au-dessus des voies, de droite à gauche, réduites si elles ne tiennent pas entre le TPC et la rive
  layoutCols(cols, nL, rampW) {
    const T = this.T, out = [];
    const right = cols.find((c) => c.right);
    let xr = CFG.INNER_EDGE + LW * nL + rampW;              // bord droit disponible
    if (right && right.lines.length) {
      const st = bpStack(T, right.lines);
      const lat = CFG.INNER_EDGE + LW * (nL - 0.5) + rampW / 2;
      out.push({ tex: st.tex, w: st.w, h: st.h, lat });
      xr = lat - st.w / 2 - 0.3;
    }
    const others = cols.filter((c) => !c.right && c.lines.length).map((c) => { const st = bpStack(T, c.lines, 0); return { tex: st.tex, w: st.w, h: st.h }; });
    if (others.length) {
      const avail = xr - (CFG.INNER_EDGE - 0.2);
      const tot = others.reduce((a, q) => a + q.w, 0) + 0.3 * (others.length - 1);
      const k = Math.min(1, Math.max(0.55, avail / tot));
      // la colonne « sortie suivante » reste au-dessus de la voie de gauche si la place le permet
      for (let i = others.length - 1; i >= 0; i--) {
        const q = others[i];
        q.w *= k; q.h *= k;
        q.lat = xr - q.w / 2;
        xr -= q.w + 0.3 * k;
        out.push(q);
      }
      if (!right && others.length === 1) out[out.length - 1].lat = Math.min(out[out.length - 1].lat, CFG.INNER_EDGE + (LW * (nL - 1)) / 2);
    }
    return out;
  }

  // potence (panneau en encorbellement au-dessus de la voie de droite)
  cantilever(ctx, s, Eo, panel, r) {
    const B = ctx.B;
    const col = rgb(0x868b91);
    const postLat = Eo + 0.95;
    boxAt(B.metal, r, postLat, r.h, 0.3, 6.9, 0.3, col);
    const armLen = panel.w + 1.2;
    boxAt(B.metal, r, postLat - armLen / 2, r.h + 6.5, armLen, 0.25, 0.25, col);
    const lat = postLat - 0.6 - panel.w / 2;
    this.addSign(ctx, s, lat, r.h + 6.35 - panel.h / 2, panel.tex, panel.w, panel.h);
    boxAt(B.metal, this.rowAt(s + 0.08), lat, r.h + 6.35 - panel.h, panel.w, panel.h, 0.05, rgb(0x6d7177));
  }

  // portique treillis au-dessus du sens intérieur (+ PMV éventuel)
  // portique : 2 poteaux + poutre caisson (gris ou rouge minium), panneaux accrochés devant
  gantry(ctx, s, Eo, panels, isVMS = false, opts = {}) {
    const B = ctx.B, r = this.rowAt(s);
    // relevé v12 : portiques en BÉTON (piles carrées + poutre) au nord (Saint-Ouen – Ourcq), cadres métalliques ailleurs
    const off = this.offOf(s);
    const beton = !opts.style && off > 2800 && off < 8700;
    const red = !opts.style && !beton && ((Math.floor(s / 997) * 7) % 3) === 0 && !isVMS;
    const beige = opts.style === 'beige';
    const col = beige ? rgb(0xc9b9a6) : beton ? rgb(0xc4bfb3) : red ? rgb(0x9b5a52) : rgb(0x8f979c), colD = beige ? rgb(0xa5968a) : beton ? rgb(0xa29d92) : red ? rgb(0x7d4640) : rgb(0x6f777c);
    const maxH = panels.reduce((m, p) => Math.max(m, p.h), 0);
    // v52 : la poutre passe derrière les plaques — une plaque seule est centrée dessus, une pile s'appuie sur son bas
    const bh = opts.light ? 0.3 : beton ? 1.0 : 0.75, yb = r.h + 5.45, top = yb + bh;
    // v17 : pied gauche dans l'axe du TPC (entre les deux DBA), pied droit derrière la DBA de rive
    const mh = this.medianHalf(r);
    const rv = this.rive(s, 1);
    const PB = beton ? B.gba : B.metal, pw = beton ? (mh > 0.42 ? Math.min(0.9, 2 * mh - 0.1) : 0.62) : 0.4;
    const xs = [mh > 0.42 ? 0 : 0.0, Math.max(Eo + 0.75 + pw / 2, rv.post + (rv.trench ? -0.05 : 0.1))], pm = Math.max(...panels.map((p) => p.lat + p.w / 2), 0);
    if (xs[1] - pm > (opts.cantR ? 6 : 1.5)) { const rg = this.riveFor(s, true); if (rg.gore && (opts.cantR || rg.post > pm + 0.2)) xs[1] = Math.max(rg.post, pm + 0.2); }   // v53 : pied droit dans le musoir
    // v28 : potence (montant unique sur le TPC, traverse en porte-à-faux jusqu'au dernier panneau)
    if (opts.cant) xs[1] = panels.reduce((m, p) => Math.max(m, p.lat + p.w / 2), 2) + 0.2;
    if (opts.cantR) xs[0] = panels.reduce((m, p) => Math.min(m, p.lat - p.w / 2), 99);   // v33 : montant unique en rive
    for (const x of opts.cant ? [xs[0]] : opts.cantR ? [xs[1]] : xs) {
      const y0 = x < 2 ? r.h + (mh > 0.42 ? 0.1 : 0.82) : Math.min(rv.postY, r.h + 0.8);
      boxAt(PB, r, x, y0, pw, top - y0 + 0.1, pw, col);
      boxAt(PB, r, x, y0, pw + 0.3, 0.18, pw + 0.3, colD);
    }
    const span = xs[1] - xs[0] + pw, cx = (xs[0] + xs[1]) / 2;
    boxAt(PB, r, cx, top - bh, span, bh, opts.light ? 0.3 : beton ? 0.9 : 0.55, col);          // poutre
    if (!beton && !opts.light) boxAt(B.metal, this.rowAt(s - 0.3), cx, top - 0.05, span, 0.08, 0.1, colD); // lisse haute
    for (const p of panels) {
      const y0 = Math.max(r.h + 5.05, p.vms ? yb + bh / 2 - p.h / 2 : p.h < bh + 0.7 ? yb + bh / 2 - p.h / 2 : yb - 0.25);
      this.addSign(ctx, s - (p.vms ? 0.62 : 0.4), p.lat, y0 + p.h / 2, p.tex, p.w, p.h);
      if (p.vms) boxAt(B.metal, this.rowAt(s - 0.4), p.lat, y0 - 0.06, p.w + 0.12, p.h + 0.12, 0.4, rgb(0x2a2d30));
      else this.signBack(ctx, s - 0.4, 0.05, p.lat, y0, p.tex, p.w, p.h, false);
      if (p.big) for (const x of xs) { const q = this.rowAt(s - 0.35), xx = x < 2 ? x : x - 0.1; boxAt(B.metal, q, xx, r.h + 3.4, 0.95, 0.95, 0.24, rgb(0x1b1d1f)); boxAt(B.metal, this.rowAt(s - 0.48), xx, r.h + 3.5, 0.75, 0.75, 0.03, rgb(0x0b0c0d)); }
    }
    // signaux d'affectation de voies : caissons noirs éteints, aux deux seules entrées de tunnel où ils existent
    for (const x of opts.sigs || []) {
      const y0 = opts.sigTop ? top + 0.05 : yb - 0.95;
      boxAt(B.metal, r, x, Math.max(r.h + 4.6, y0), 0.86, 0.86, 0.3, rgb(0x1b1d1f)); boxAt(B.metal, this.rowAt(s - 0.17), x, Math.max(r.h + 4.6, y0) + 0.09, 0.68, 0.68, 0.03, rgb(0x08090a));
      if (opts.sigTop) boxAt(B.metal, this.rowAt(s + 0.16), x, top - 0.1, 0.12, 0.7, 0.1, colD);
    }
  }
  updateVMS(playerS, force = false) {
    const t = this.track, L = t.length;
    this._vmsT = (this._vmsT || 0) + 1;
    if (!force && this._vmsT % 20) return;
    const now = performance.now(), lvl = this.trafficLevel ?? 1, kmh = [48, 29, 13, 24][lvl] ?? 29;
    this.vms.forEach((v, k) => {
      if (wrap(v.s - playerS, L) > 1400 || v.override > now) return;
      const { msg = [], big } = v.f;
      // temps de parcours réels d'affichage : « P.BERCY:      6MN », « A4->A86 :    6MN »
      const slow = 0.85 + 0.3 * (0.5 + 0.5 * Math.sin(v.s * 0.0013 + now * 0.00002));
      let lines = msg.filter(Boolean).map((m) => {
        if (Array.isArray(m)) return `${m[0]}->${m[1]}`.padEnd(9) + ':' + `${Math.max(1, Math.round(m[2] * 29 / (kmh * slow)))}MN`.padStart(6);
        const p = t.portes.find((q) => q.name.endsWith(m)), d = p ? wrap(p.s - v.s, L) : 5000;
        return `P.${m.toUpperCase()}:`.padEnd(11) + `${Math.max(1, Math.round(d / 1000 / (kmh * slow) * 60))}MN`.padStart(5);
      });
      if (big) lines = [];                                   // les écrans à pictogramme sont éteints hors incident (relevé)
      else if (lvl === 2 && k % 3 === 1 && lines.length) lines = ['BOUCHON A 400M', lines[0]];
      const ev = this.eventsRef?.active?.map((e) => ({ e, d: wrap(e.s0 - v.s, L) })).filter((o) => o.d > 100 && o.d < 6000).sort((x, y) => x.d - y.d)[0];
      if (ev) {
        const what = { accident: 'ACCIDENT', travaux: 'TRAVAUX', panne: 'PANNE', controle: 'POLICE' }[ev.e.type] || 'INCIDENT';
        lines = [`${what} A ${Math.round(ev.d / 100) * 100}M`, lines[0] || (ev.e.lanes?.includes(0) ? 'VOIE GAUCHE FERMEE' : 'VOIE DROITE FERMEE')];
      }
      v.panel.setText(lines, !!ev);
    });
  }
}

// v27 : feuillage en niveaux de gris (la saison est donnée par la couleur d'instance)
function greyLeaves(T, tex) {
  const img = tex.image, cv = document.createElement('canvas');
  cv.width = img.width; cv.height = img.height;
  const c = cv.getContext('2d');
  c.drawImage(img, 0, 0);
  const d = c.getImageData(0, 0, cv.width, cv.height), a = d.data;
  for (let i = 0; i < a.length; i += 4) { const l = Math.min(255, (a[i] * 0.3 + a[i + 1] * 0.59 + a[i + 2] * 0.11) * 1.7); a[i] = a[i + 1] = a[i + 2] = l; }
  c.putImageData(d, 0, 0);
  const t = new T.CanvasTexture(cv);
  t.colorSpace = tex.colorSpace; t.wrapS = tex.wrapS; t.wrapT = tex.wrapT; t.repeat.copy(tex.repeat); t.anisotropy = tex.anisotropy;
  return t;
}

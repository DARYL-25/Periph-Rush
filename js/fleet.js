// ============================================================
// Périph' Rush — rendu groupé (instancié) du trafic
// Tous les véhicules d'un même modèle sont dessinés en une seule
// passe (InstancedMesh) : couleur de carrosserie par instance, LOD
// proche / lointain choisi à chaque image, et « calques » instanciés
// pour les plaques (atlas), feux stop, clignotants / warnings,
// gyrophares, reflets sur chaussée mouillée et gerbes d'eau.
// Le trafic manipule des « poignées » compatibles avec l'ancien
// bundle (group / brake / glows), sans objet dans la scène.
// ============================================================

import { isLocal, haloPos, optique, defile, STOP_ON, CLIGNO_ON } from './vehicles.js';
import { LIRE, NUIT } from './lisible.js';

const LOD_DIST = 34, LOD_DIST2 = 95;

// retire la multiplication par instanceColor (vitrages, détails, optiques)
function noInstanceColor(THREE, mat) {
  const chunk = THREE.ShaderChunk.color_vertex.replace('vColor.xyz *= instanceColor.xyz;', '');
  mat.onBeforeCompile = (sh) => { sh.vertexShader = sh.vertexShader.replace('#include <color_vertex>', chunk); };
  mat.customProgramCacheKey = () => 'noInstColor';
  return mat;
}

// tache douce (gerbes d'eau)
function streakTexture(T) {
  const cv = document.createElement('canvas');
  cv.width = 32; cv.height = 128;
  const c = cv.getContext('2d');
  for (let y = 0; y < 128; y++) {
    const v = y / 127; // 1 = côté véhicule (haut de la texture)
    const a = Math.pow(v, 1.6) * 0.9;
    const gx = c.createLinearGradient(0, 0, 32, 0);
    gx.addColorStop(0, 'rgba(255,255,255,0)'); gx.addColorStop(0.5, `rgba(255,255,255,${a})`); gx.addColorStop(1, 'rgba(255,255,255,0)');
    c.fillStyle = gx; c.fillRect(0, 127 - y, 32, 1);
  }
  return new T.CanvasTexture(cv);
}
function softTexture(T, rond = 0) {
  const cv = document.createElement('canvas');
  cv.width = 64; cv.height = 64;
  const c = cv.getContext('2d');
  const g = rond ? c.createRadialGradient(32, 32, 1, 32, 32, 31) : c.createRadialGradient(32, 40, 2, 32, 36, 30);
  g.addColorStop(0, 'rgba(255,255,255,0.9)'); g.addColorStop(0.5, 'rgba(255,255,255,0.35)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  c.fillStyle = g; c.fillRect(0, 0, 64, 64);
  return new T.CanvasTexture(cv);
}

// v20 : LOD lointains en 4 appels de dessin au lieu de 6 — tout ce qui n'est pas
// la carrosserie (vitres, détails, chromes, optiques) passe dans le matériau mat
// à couleurs de sommets, teinte de chaque matériau « cuite » dans les sommets.
function collapseGroups(T, src) {
  const g = src.clone();
  const col = g.getAttribute('color');
  if (!col || !g.index || !g.groups.length) return src;
  const tint = { 1: new T.Color(0x0d1218), 3: new T.Color(0xb9bec4) }; // optiques (4, 5) gardées : elles s'allument la nuit
  const idx = g.index;
  for (const gr of g.groups) {
    const c = tint[gr.materialIndex];
    if (!c) continue; // 0 carrosserie, 2 détails (déjà en couleurs de sommets)
    for (let i = gr.start; i < gr.start + gr.count; i++) { const v = idx.getX(i); col.setXYZ(v, c.r, c.g, c.b); }
  }
  col.needsUpdate = true;
  const old = g.groups.map((q) => ({ ...q }));
  const mid = old.filter((q) => q.materialIndex >= 1 && q.materialIndex <= 3);
  g.clearGroups();
  const span = (list, mi) => { if (!list.length) return; const a = Math.min(...list.map((q) => q.start)); const b = Math.max(...list.map((q) => q.start + q.count)); g.addGroup(a, b - a, mi); };
  // ordre d'assemblage : carrosserie, vitres, détails, chromes, feux AV, feux AR → 4 plages
  for (const q of old) if (q.materialIndex === 0) g.addGroup(q.start, q.count, 0);
  span(mid, 2);
  for (const q of old) if (q.materialIndex >= 4) g.addGroup(q.start, q.count, q.materialIndex);
  return g;
}

class Layer {
  constructor(T, scene, geom, mat, cap, { shadow = false, color = false, uv = false, order = 0, liv = null } = {}) {
    this.mesh = new T.InstancedMesh(geom, mat, cap);
    this.mesh.frustumCulled = false;
    this.mesh.count = 0;
    this.mesh.castShadow = shadow;
    this.mesh.renderOrder = order;
    if (color) this.mesh.setColorAt(0, new T.Color(1, 1, 1));
    if (uv) {
      this.uv = new T.InstancedBufferAttribute(new Float32Array(cap * 4), 4);
      geom.setAttribute('plateUV', this.uv);
    }
    if (liv) { this.livrees = liv; this.la = ['aLc', 'aLa', 'aLb'].map((n) => { const a = new T.InstancedBufferAttribute(new Float32Array(cap * 4), 4); geom.setAttribute(n, a); return a; }); }   // v58 : livrée par instance
    this.cap = cap;
    this.n = 0;
    scene.add(this.mesh);
  }
  begin() { this.n = 0; }
  push(m, color, uv, liv = -1) {
    if (this.n >= this.cap) return -1;
    const i = this.n++;
    this.mesh.setMatrixAt(i, m);
    if (color) this.mesh.setColorAt(i, color);
    if (uv) this.uv.setXYZW(i, uv[0], uv[1], uv[2], uv[3]);
    if (this.la) {
      const [a, b, c] = this.la, q = liv >= 0 ? this.livrees.cases[liv] : null, k = q && this.livrees.cab[liv];
      if (q) { a.setXYZW(i, ...q.cote); b.setXYZW(i, ...q.ar); } else a.setXYZW(i, 0, 0, 0, 0);
      if (k) c.setXYZW(i, k.r, k.g, k.b, 1); else c.setXYZW(i, 0, 0, 0, 0);
    }
    return i;
  }
  end() {
    this.mesh.count = this.n;
    this.mesh.visible = this.n > 0;
    if (this.n) {
      this.mesh.instanceMatrix.needsUpdate = true;
      if (this.mesh.instanceColor) this.mesh.instanceColor.needsUpdate = true;
      if (this.uv) this.uv.needsUpdate = true;
      if (this.la) for (const a of this.la) a.needsUpdate = true;
    }
  }
}

export class Fleet {
  constructor(THREE, scene, factory, plates) {
    this.T = THREE;
    this.scene = scene;
    this.factory = factory;
    this.plates = plates;
    this.handles = new Set();
    this.buckets = new Map();
    this.time = 0;
    this.wet = 0;
    this.night = false;
    const T = THREE;
    // matériaux instanciés (partagés par tous les modèles)
    const f = factory;
    this.paintMat = new T.MeshPhysicalMaterial({
      color: 0xffffff, metalness: 0.55, roughness: 0.34, clearcoat: 1, clearcoatRoughness: 0.1, envMapIntensity: 1.05,
    });
    // v91 : habillage des utilitaires (couleurs de sommets) ; teinte d'instance > 2 = caisse unie de cette teinte
    this.decoMat = new T.MeshPhysicalMaterial({ color: 0xdddddd, vertexColors: true, metalness: 0.06, roughness: 0.50, clearcoat: 0.45, clearcoatRoughness: 0.34, envMapIntensity: 1.05 });
    { const avant = 'vColor.xyz *= instanceColor.xyz;', chunk = T.ShaderChunk.color_vertex.replace(avant, 'if (instanceColor.r > 1.5) vColor.xyz = instanceColor.xyz - 2.0;'); this.decoMat.onBeforeCompile = (sh) => { sh.vertexShader = sh.vertexShader.replace('#include <color_vertex>', chunk); }; this.decoMat.customProgramCacheKey = () => 'deco91'; }
    this.mats = [this.paintMat, ...[f.glassMat, f.matteMat, f.brightMat, f.lensFMat, f.lensRMat].map((m) => noInstanceColor(T, m.clone()))];
    f.instMats = this.mats; // setNight() met aussi à jour ces clones
    this.tireMat = new T.MeshStandardMaterial({ color: 0x141619, roughness: 0.92 });
    // calques
    const quad = (w, h) => new T.PlaneGeometry(w, h);
    const streak = streakTexture(T);
    const glowMat = (c, add = false, op = 1, map = null) => new T.MeshBasicMaterial({
      color: c, transparent: add || op < 1, opacity: op, depthWrite: !add, blending: add ? T.AdditiveBlending : T.NormalBlending, toneMapped: false, map,
    });
    this.L = {
      brake: new Layer(T, scene, quad(0.3, 0.09), f.glowBrake, 512),
      blink: new Layer(T, scene, quad(0.12, 0.08), glowMat(0xffa21a), 512),
      // v58 : halos des feux stop et des clignotants
      haloR: new Layer(T, scene, quad(0.36, 0.24), glowMat(0xff1408, true, 0.38, softTexture(T, 1)), 512, { order: 2 }),
      haloO: new Layer(T, scene, quad(0.36, 0.24), glowMat(0xff8c0a, true, 0.42, softTexture(T, 1)), 512, { order: 2 }),
      blue: new Layer(T, scene, new T.BoxGeometry(0.34, 0.12, 0.22), glowMat(0x2a6cff), 64),
      orange: new Layer(T, scene, new T.BoxGeometry(0.18, 0.1, 0.18), f.glowOrange, 64),
      streakR: new Layer(T, scene, quad(0.45, 3.4).rotateX(-Math.PI / 2).rotateY(Math.PI), glowMat(0xff2a18, true, 0.5, streak), 512, { order: 2 }),
      streakF: new Layer(T, scene, quad(0.7, 5).rotateX(-Math.PI / 2), glowMat(0xfff0d0, true, 0.35, streak), 512, { order: 2 }),
      // v23 : lumineux de taxi parisien (vert : libre, rouge : occupé)
      // v24 : appel de phares (éclat blanc sur les optiques avant)
      flashF: new Layer(T, scene, quad(0.5, 0.28), glowMat(0xfff6e0, true, 0.95), 64, { order: 2 }),
      taxiG: new Layer(T, scene, new T.BoxGeometry(0.47, 0.042, 0.13), glowMat(0x2dff6a), 64),
      taxiR: new Layer(T, scene, new T.BoxGeometry(0.47, 0.042, 0.13), glowMat(0xff2a2a), 64),
      spray: new Layer(T, scene, quad(1.6, 1.0), new T.MeshBasicMaterial({ color: 0xc8d2da, map: softTexture(T), transparent: true, opacity: 0.32, depthWrite: false }), 256, { order: 3 }),
    };
    // plaques : atlas + décalage d'UV par instance
    const pg = new T.PlaneGeometry(0.52, 0.11);
    const pm = new T.MeshBasicMaterial({ map: plates.atlasTexture(T) });
    pm.onBeforeCompile = (sh) => {
      sh.uniforms.lisNuit = NUIT;
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\n' + LIRE).replace('#include <map_fragment>', '#ifdef USE_MAP\n\tdiffuseColor *= lisTex(map, vMapUv);\n#endif');
      sh.vertexShader = 'attribute vec4 plateUV;\n' + sh.vertexShader.replace('#include <uv_vertex>', '#include <uv_vertex>\n#ifdef USE_MAP\nvMapUv = vMapUv * plateUV.zw + plateUV.xy;\n#endif');
    };
    pm.customProgramCacheKey = () => 'plateAtlas';
    this.L.plate = new Layer(T, scene, pg, pm, 512, { uv: true });
    this._m = new T.Matrix4();
    this._l = new T.Matrix4();
    this._q = new T.Quaternion();
    this._v = new T.Vector3();
    this._s = new T.Vector3(1, 1, 1);
    this._c = new T.Color();
    this.camPos = new T.Vector3();
  }

  // gabarit d'un modèle : géométries proche/lointaine + positions locales des feux
  bucket(id) {
    if (this.buckets.has(id)) return this.buckets.get(id);
    const T = this.T, f = this.factory;
    const g = f.geometry(id), gf = f.farGeometry(id), gu = f.farGeometry(id, '_ufar');
    const gb = f.bodyGeometry ? f.bodyGeometry(id) : null; // caisse sans roues (roues animées à part)
    const m = f.specOf(id), ud = g.userData;
    const rot = new T.Matrix4().makeRotationY(-Math.PI / 2);
    // v24 : véhicule sans phares (la nuit) — lentilles avant jamais émissives
    let mats = this.mats;
    if (m.noLights) {
      if (!this.matsDark) { const lf = this.mats[4].clone(); lf.emissiveIntensity = 0; lf.onBeforeCompile = this.mats[4].onBeforeCompile; lf.customProgramCacheKey = this.mats[4].customProgramCacheKey; this.matsDark = this.mats.slice(); this.matsDark[4] = lf; }
      mats = this.matsDark;
    }
    const LV = m.livZone && f.livrees ? f.livrees : null;
    if (LV) { mats = mats.slice(); mats[0] = LV.materiau(m.livZone); }
    if (m.deco) { mats = mats.slice(); mats[0] = this.decoMat; }
    const mk = (geom, shadow) => {
      if (LV && !geom.userData._liv) { geom = geom.clone(); geom.userData = { ...geom.userData, _liv: 1 }; }   // attributs par instance : géométrie propre à la flotte
      const layer = new Layer(T, this.scene, geom, mats, 160, { shadow, color: true, liv: LV });
      layer.mesh.matrixAutoUpdate = false;
      return layer;
    };
    // la géométrie est en repère « modèle » (x = avant) : rotation -90° intégrée par instance
    const near = mk(gb || g, true), far = gf ? mk(collapseGroups(T, gf), false) : gb ? mk(collapseGroups(T, g), false) : null, ufar = gu ? mk(collapseGroups(T, gu), false) : null;
    // roues instanciées : un gabarit par côté (géométrie centrée sur le moyeu, groupes pneu / jante)
    let wheels = null;
    if (gb && g.userData.wheels?.length) {
      const W = g.userData.wheels;
      // v50 : un gabarit par côté ET par taille (les essieux jumelés des camions sont plus larges) ; seul l'essieu avant braque
      const xMax = Math.max(...W.map((w) => w.center.x));
      const wide = (w) => { if (!w.geom.boundingBox) w.geom.computeBoundingBox(); return w.geom.boundingBox.max.z - w.geom.boundingBox.min.z; };
      const like = (w) => W.find((q) => Math.sign(q.center.z) === Math.sign(w.center.z) && Math.abs(q.radius - w.radius) < 0.02 && Math.abs(wide(q) - wide(w)) < 0.02) || w;
      const layers = new Map();
      const mkW = (tpl) => {
        if (!layers.has(tpl)) {
          const l = new Layer(T, this.scene, tpl.geom, [this.tireMat, this.mats[3]], 640, { shadow: true });
          l.isWheel = true;
          layers.set(tpl, l);
        }
        return layers.get(tpl);
      };
      wheels = {
        layers: null,
        list: W.map((w) => ({ c: w.center, layer: Math.abs(w.center.z) > 0.05 ? mkW(like(w)) : mkW(w), front: w.center.x > xMax - 0.3, r: w.radius || 0.3 })),
      };
      wheels.layers = [...new Set(wheels.list.map((w) => w.layer))];
    }
    const moto = !!ud.moto || m.kind === 'moto';
    const L = ud.L, W = ud.W, H = ud.H;
    const by = m.brakeY ?? H * (m.prof ? m.prof.tailH - 0.09 : 0.35);
    const lm = (x, y, z, ry = 0, sc = 1) => new T.Matrix4().compose(new T.Vector3(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(0, ry, 0)), new T.Vector3(sc, sc, sc));
    // v45 : lentilles réelles pour les feux stop, clignotants posés sur les optiques
    const li = f.lampInfo ? f.lampInfo(id) : null;
    let brakeGeo = null;
    if (li) {
      if (!this.brakeMat45) { this.brakeMat45 = optique(f.glowBrake.clone(), ...STOP_ON); Object.assign(this.brakeMat45, { toneMapped: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }); }
      brakeGeo = new Layer(T, this.scene, li.stop.clone(), this.brakeMat45, 96);
      if (!this.blinkMat58) this.blinkMat58 = optique(new T.MeshBasicMaterial({ color: 0xff9a10, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }), ...CLIGNO_ON);
      if (li.seq && !this.blinkMat93) this.blinkMat93 = defile(optique(this.blinkMat58.clone(), ...CLIGNO_ON), this.uSeq ||= { value: 1 });
      const bm = li.seq ? this.blinkMat93 : this.blinkMat58;
      li.lay = { L: new Layer(T, this.scene, li.blinkL.clone(), bm, 64), R: new Layer(T, this.scene, li.blinkR.clone(), bm, 64) };
    }
    const lf = li?.f || null;
    const hm = (g) => haloPos(li, g).map(([x, y, z, av]) => lm(-z, y, x, av ? 0 : Math.PI));
    const b = {
      brakeGeo, blinkGeo: li?.lay || null, halo: li ? { stop: hm('stop'), L: hm('L'), R: hm('R') } : null,
      id, m, ud, near, far, ufar, rot, moto, wheels,
      plates: moto ? [lm(0, m.plateR ?? ud.wr + 0.35, m.plateX ?? -L / 2 - 0.02, Math.PI, 1)].map((q) => q.scale(new T.Vector3(.21 / .52, .13 / .11, 1)))   // v90 : plaque de moto, 210 × 130 mm
       
        : [lm(0, m.plateR ?? (m.plateHigh ? H * 0.37 : ud.yBot + 0.26), m.plateXR ? -m.plateXR : -L / 2 - 0.02, Math.PI), lm(0, m.plateF ?? ud.yBot + 0.22, m.plateXF ?? L / 2 + 0.02)],
      brakes: moto ? [lm(0, ud.wr + 0.55, -L / 2 - 0.03, Math.PI, 0.5)] : [-1, 1].map((sd) => lm(sd * (W / 2 - 0.42), by, -L / 2 - 0.03, Math.PI)),
      // clignotants : [gauche…], [droite…] (la droite du véhicule = -X local)
      blinkL: moto ? [lm(0.16, ud.wr + 0.5, -L / 2, Math.PI), lm(0.16, 0.95, L / 2 - 0.2)] : [lm(W / 2 - 0.16, by, -L / 2 - 0.035, Math.PI), lm(W / 2 - 0.2, ud.yBot + 0.42, L / 2 + 0.02)],
      blinkR: moto ? [lm(-0.16, ud.wr + 0.5, -L / 2, Math.PI), lm(-0.16, 0.95, L / 2 - 0.2)] : [lm(-(W / 2 - 0.16), by, -L / 2 - 0.035, Math.PI), lm(-(W / 2 - 0.2), ud.yBot + 0.42, L / 2 + 0.02)],
      beacon: m.beacon ? [lm(m.beacon.z, m.beacon.y, m.beacon.x), lm(-m.beacon.z, m.beacon.y, m.beacon.x)]
        : m.emergency ? [lm(0.32, H + 0.07, L * 0.12), lm(-0.32, H + 0.07, L * 0.12)]
        : (m.kind === 'tow' || m.municipal) ? [lm(0, H + 0.08, L * 0.17)] : [],
      streakR: moto ? [lm(0, 0.03, -L / 2 - 1.7)] : [-1, 1].map((sd) => lm(sd * (W / 2 - 0.42), 0.03, -L / 2 - 1.7)),
      streakF: moto ? [lm(0, 0.03, L / 2 + 2.4)] : [-1, 1].map((sd) => lm(sd * (W / 2 - 0.35), 0.03, L / 2 + 2.4)),
      taxi: m.taxi ? (m.sign ? lm(0, m.sign[1], m.sign[0]) : lm(0, H + 0.06, 0.15)) : null,
      headF: moto ? [lm(0, Math.max(0.9, H * 0.62), L / 2 + 0.05)] : [-1, 1].map((sd) => lm(sd * (W / 2 - 0.32), m.plateF != null ? m.plateF + 0.22 : ud.yBot + 0.45, L / 2 + 0.05)),
      spray: moto ? [lm(0, 0.45, -L / 2 - 0.5, 0)] : [lm(0, 0.5, -L / 2 - 0.6, 0, 1 + W * 0.25)],
    };
    if (lf) { b.headF = [lm(lf.z - 0.06, lf.y, lf.x + 0.04), lm(-lf.z + 0.06, lf.y, lf.x + 0.04)]; }
    this.buckets.set(id, b);
    return b;
  }

  // nouvelle poignée (même interface que factory.build pour le trafic)
  add(id, { color, liv = -1 }) {
    const T = this.T;
    const b = this.bucket(id);
    // v26 : semi-remorques souvent immatriculées à l'étranger (transit)
    const plate = b.moto ? this.plates.getMoto() : this.plates.get(/^semi/.test(id), isLocal(id, b.m));
    const group = new T.Object3D();
    const h = {
      id, spec: b.m, ud: b.ud, group, fleet: true,
      brake: { visible: false }, glows: { visible: false }, beacon: b.beacon.length ? {} : null,
      color: new T.Color(color ?? b.m.cols[0]), liv,
      plateUV: this.plates.uvOf(plate.index), plateText: plate.text, plateCountry: plate.country,
      blink: 0,         // -1 gauche, 1 droite, 2 warnings
      taxiFree: Math.random() < 0.45,
      blinkPhase: Math.random(),
      seq: !!this.factory.lampInfo?.(id)?.seq,
      visible: true,
    };
    if (b.m.deco) { if (liv >= 0 || b.m.livP === 1) h.color.setRGB(1, 1, 1); else { h.color.r += 2; h.color.g += 2; h.color.b += 2; } }
    this.handles.add(h);
    return h;
  }
  remove(h) { this.handles.delete(h); }

  // composition : matrice du véhicule × matrice locale
  pushLocal(layer, base, local, uv) {
    this._m.multiplyMatrices(base, local);
    layer.push(this._m, null, uv);
  }

  update(dt, camera) {
    this.time += dt;
    const camPos = camera.getWorldPosition(this.camPos);
    let nb = 0; for (const h of this.handles) if (!h.decor) nb++;   // v67 : les voitures du quai de Lyon ne comptent pas
    const k = (this.lodScale ?? 1) * (nb > 90 ? 0.75 : 1);
    let D1 = (LOD_DIST * k) ** 2;
    const D2 = (LOD_DIST2 * k) ** 2;
    // v20 : au plus nearCap véhicules en haute définition (bouchons : des dizaines de
    // voitures à moins de 34 m) — on garde les plus proches, les autres passent en LOD
    const cap = this.nearCap ?? 14;
    if (nb > cap) {
      const ds = this._ds || (this._ds = []);
      ds.length = 0;
      for (const h of this.handles) if (h.visible && !h.decor) { const q = h.group.position.distanceToSquared(camPos); if (q < D1) ds.push(q); }
      if (ds.length > cap) { ds.sort((a, b) => a - b); D1 = ds[cap - 1] + 0.01; }
    }
    for (const b of this.buckets.values()) { b.near.begin(); b.brakeGeo?.begin(); b.blinkGeo?.L.begin(); b.blinkGeo?.R.begin(); b.far?.begin(); b.ufar?.begin(); if (b.wheels) for (const l of b.wheels.layers) l.begin(); }
    for (const k in this.L) this.L[k].begin();
    const blinkOn = (h) => ((this.time + (h.seq ? 0 : h.blinkPhase)) % 0.8) < 0.42; if (this.uSeq) this.uSeq.value = Math.min(1, .12 + (this.time % 0.8) / 0.26);   // v93 : défilement en un quart de seconde, puis tenu
    const flash = Math.floor(this.time * 6) % 2;
    const wetLights = this.wet > 0.25;
    const night = this.night;
    for (const h of this.handles) {
      if (!h.visible) continue;
      const b = this.buckets.get(h.id);
      const g = h.group;
      g.updateMatrix();
      const base = g.matrix;
      const d2 = g.position.distanceToSquared(camPos);
      const lod = b.ufar && d2 > D2 ? b.ufar : b.far && d2 > (h.decor ? 196 : D1) ? b.far : b.near;
      this._m.multiplyMatrices(base, b.rot);
      lod.push(this._m, h.color, null, h.liv);
      // roues proches : rotation selon la vitesse, braquage des roues avant
      if (lod === b.near && b.wheels) {
        h.spin = (h.spin || 0) - ((h.speed || 0) * dt) / (b.wheels.list[0].r || 0.3);
        const model = this._mm || (this._mm = new this.T.Matrix4());
        model.copy(this._m);
        for (const w of b.wheels.list) {
          this._e = this._e || new this.T.Euler(0, 0, 0, 'YZX');
          this._e.set(0, w.front ? (h.steer || 0) : 0, h.spin);
          this._q.setFromEuler(this._e);
          this._s.set(1, 1, 1);
          this._wm = this._wm || new this.T.Matrix4();
          this._wm.compose(w.c, this._q, this._s);
          this._w2 = this._w2 || new this.T.Matrix4();
          this._w2.multiplyMatrices(model, this._wm);
          w.layer.push(this._w2);
        }
      }
      if (d2 > (h.decor ? 14400 : 67600)) continue; // détails invisibles au loin
      for (const pl of b.plates) this.pushLocal(this.L.plate, base, pl, h.plateUV);
      if (h.brake.visible && b.brakeGeo) { this._m.multiplyMatrices(base, b.rot); b.brakeGeo.push(this._m); for (const q of b.halo.stop) this.pushLocal(this.L.haloR, base, q); } else if (h.brake.visible) for (const q of b.brakes) this.pushLocal(this.L.brake, base, q);
      if (h.blink && blinkOn(h)) {
        if (b.blinkGeo) for (const c of h.blink === 2 ? ['L', 'R'] : h.blink < 0 ? ['L'] : ['R']) { this._m.multiplyMatrices(base, b.rot); b.blinkGeo[c].push(this._m); for (const q of b.halo[c]) this.pushLocal(this.L.haloO, base, q); }
        else { if (h.blink === -1 || h.blink === 2) for (const q of b.blinkL) this.pushLocal(this.L.blink, base, q);
        if (h.blink === 1 || h.blink === 2) for (const q of b.blinkR) this.pushLocal(this.L.blink, base, q); }
      }
      if (h.flash) for (const q of b.headF) this.pushLocal(this.L.flashF, base, q);
      if (h.flash === 2) for (const q of b.streakF || []) this.pushLocal(this.L.streakF, base, q);   // le faisceau éclaire la chaussée devant
      if (b.taxi) this.pushLocal(h.taxiFree ? this.L.taxiG : this.L.taxiR, base, b.taxi);
      if (h.beacon && b.beacon.length) {
        if (b.m.emergency) { if (h.sirenOn !== false) this.pushLocal(this.L.blue, base, b.beacon[flash]); }
        else if (h.sirenOn !== false && Math.floor((this.time + h.blinkPhase) * 2.5) % 2) { this.pushLocal(this.L.orange, base, b.beacon[0]); if (b.beacon[1]) this.pushLocal(this.L.orange, base, b.beacon[1]); }
      }
      // v27 : laveuse de la Ville — jets d'eau projetés devant / sur les côtés
      if (b.m.washer && d2 < 120 * 120) {
        for (const q of b.spray) {
          this._m.multiplyMatrices(base, q);
          this._v.setFromMatrixPosition(this._m);
          this._v.addScaledVector(this._fwd || (this._fwd = new this.T.Vector3()), 0);
          this._q.copy(camera.quaternion);
          const sc = 1.3 + 0.25 * Math.sin(this.time * 9 + h.blinkPhase * 6);
          this._s.set(sc * 1.8, sc * 0.8, sc);
          this._m.compose(this._v, this._q, this._s);
          this.L.spray.push(this._m);
        }
      }
      if (wetLights && d2 < 180 * 180) {
        if (night || h.brake.visible) for (const q of b.streakR) this.pushLocal(this.L.streakR, base, q);
        if (night && !b.m.noLights) for (const q of b.streakF) this.pushLocal(this.L.streakF, base, q);
        if (h.speed > 8 && d2 < 90 * 90) {
          // gerbe d'eau : plan face caméra derrière le véhicule
          this._v.setFromMatrixPosition(base);
          for (const q of b.spray) {
            this._m.multiplyMatrices(base, q);
            this._v.setFromMatrixPosition(this._m);
            const sc = Math.min(1.6, (h.speed - 6) / 10) * this.wet * (b.ud.L > 7 ? 2.2 : 1);   // v23 : gerbes des poids lourds
            this._q.copy(camera.quaternion);
            this._s.set(sc * (1 + b.ud.W * 0.3), sc, sc);
            this._m.compose(this._v, this._q, this._s);
            this.L.spray.push(this._m);
          }
        }
      }
    }
    for (const b of this.buckets.values()) { b.near.end(); b.brakeGeo?.end(); b.blinkGeo?.L.end(); b.blinkGeo?.R.end(); b.far?.end(); b.ufar?.end(); if (b.wheels) for (const l of b.wheels.layers) { l.end(); l.mesh.castShadow = this.wheelShadows !== false; } }
    for (const k in this.L) this.L[k].end();
  }

  get count() { return this.handles.size; }
}

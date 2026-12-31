// ============================================================
// Périph' Rush — vue cockpit (v16)
// Caméra à la place du conducteur (à gauche), planche de bord,
// volant qui tourne, compteur, montants de pare-brise, essuie-glaces
// et gouttes sous la pluie, rétroviseurs fonctionnels (rendu arrière
// dans une texture partagée par le rétro intérieur et les rétros
// extérieurs).
// ============================================================

import { clamp, damp } from './utils.js';

export class Cockpit {
  constructor(THREE, scene, camera, player, track) {
    Object.assign(this, { T: THREE, scene, camera, player, track });
    this.active = false;
    const T = THREE;
    this.group = new T.Group();
    this.group.visible = false;
    camera.add(this.group);
    if (!camera.parent) scene.add(camera);
    const M = (c, o = {}) => new T.MeshBasicMaterial({ color: c, fog: false, ...o });
    const S = (c, r = 0.85) => new T.MeshStandardMaterial({ color: c, roughness: r, metalness: 0.05, fog: false, envMapIntensity: 0.3 });
    const dark = S(0x0e0f11), dark2 = S(0x16181b), trim = S(0x2a2d32, 0.5);
    const add = (geo, mat, x, y, z, rx = 0, ry = 0, rz = 0) => {
      const m = new T.Mesh(geo, mat);
      m.position.set(x, y, z); m.rotation.set(rx, ry, rz);
      m.renderOrder = 10;
      this.group.add(m);
      return m;
    };
    // planche de bord (masque bas de l'écran)
    add(new T.BoxGeometry(2.6, 0.5, 0.9), dark, 0, -0.62, -0.95, -0.12);
    add(new T.BoxGeometry(2.6, 0.04, 0.5), trim, 0, -0.37, -1.1, -0.12);
    // capot bombé (peinture de la voiture) visible au-delà de la planche
    const hg = new T.BoxGeometry(2.0, 0.1, 1.5, 8, 1, 4);
    {
      const pos = hg.getAttribute('position');
      for (let i = 0; i < pos.count; i++) {
        const x = pos.getX(i), z = pos.getZ(i), y = pos.getY(i);
        const k = 1 - (z + 0.75) / 1.5;               // 0 près du pare-brise → 1 à l'avant
        pos.setX(i, x * (1 - 0.18 * k));               // le capot se resserre vers l'avant
        pos.setY(i, y + 0.12 * (1 - Math.pow(x / 1.0, 2)) - 0.18 * k * k);
      }
      hg.computeVertexNormals();
    }
    this.hoodMat = new T.MeshPhysicalMaterial({ color: 0x8a1a16, metalness: 0.55, roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.08, fog: false });
    this.hood = add(hg, this.hoodMat, 0, -0.62, -1.9, 0.1);
    // montants de pare-brise + pavillon
    add(new T.BoxGeometry(0.16, 1.4, 0.12), dark2, -0.86, 0.12, -0.9, 0, 0, 0.42);
    add(new T.BoxGeometry(0.16, 1.4, 0.12), dark2, 1.18, 0.12, -1.0, 0, 0, -0.38);
    add(new T.BoxGeometry(3, 0.28, 0.9), dark2, 0, 0.62, -0.7, 0.2);
    // volant
    this.wheel = new T.Group();
    this.wheel.position.set(0, -0.33, -0.52);
    this.wheel.rotation.x = -0.42;
    this.group.add(this.wheel);
    const rim = new T.Mesh(new T.TorusGeometry(0.17, 0.021, 10, 40), S(0x101113, 0.6));
    const hub = new T.Mesh(new T.CylinderGeometry(0.05, 0.06, 0.04, 18).rotateX(Math.PI / 2), S(0x1d1f23, 0.5));
    const spoke = new T.Mesh(new T.BoxGeometry(0.32, 0.03, 0.02), S(0x1d1f23, 0.5));
    const spoke2 = new T.Mesh(new T.BoxGeometry(0.03, 0.16, 0.02), S(0x1d1f23, 0.5));
    spoke2.position.y = -0.08;
    for (const m of [rim, hub, spoke, spoke2]) { m.renderOrder = 11; this.wheel.add(m); }
    // v23 : mains gantées à 9 h 15 (tournent avec le volant) et avant-bras
    const skin = S(0x1b1d22, 0.7), sleeve = S(0x2a3242, 0.8);
    for (const sd of [-1, 1]) {
      const hand = new T.Mesh(new T.BoxGeometry(0.07, 0.09, 0.06), skin);
      hand.position.set(sd * 0.168, 0.0, 0.015);
      hand.rotation.z = sd * 0.3;
      const arm = new T.Mesh(new T.CylinderGeometry(0.035, 0.045, 0.34, 8), sleeve);
      arm.rotation.x = Math.PI / 2 - 0.35;
      arm.position.set(sd * 0.2, -0.06, 0.17);
      for (const m of [hand, arm]) { m.renderOrder = 12; this.wheel.add(m); }
    }
    // v23 : écran central (GPS : prochaine sortie, distance, heure) et aérateurs
    this.scv = document.createElement('canvas');
    this.scv.width = 256; this.scv.height = 128;
    this.stex = new T.CanvasTexture(this.scv);
    this.stex.colorSpace = T.SRGBColorSpace;
    add(new T.BoxGeometry(0.3, 0.17, 0.02), S(0x0b0c0e, 0.4), 0.42, -0.25, -0.74, -0.25);
    add(new T.PlaneGeometry(0.27, 0.14), M(0xffffff, { map: this.stex }), 0.42, -0.25, -0.728, -0.25);
    for (const x of [-0.55, 0.25, 0.62]) add(new T.BoxGeometry(0.12, 0.05, 0.03), S(0x23262b, 0.5), x, -0.32, -0.8, -0.2);
    // combiné d'instruments (texture dynamique)
    this.gcv = document.createElement('canvas');
    this.gcv.width = 256; this.gcv.height = 96;
    this.gtex = new T.CanvasTexture(this.gcv);
    this.gtex.colorSpace = T.SRGBColorSpace;
    add(new T.PlaneGeometry(0.34, 0.13), M(0xffffff, { map: this.gtex }), 0, -0.24, -0.66, -0.2);
    // rétroviseurs : rendu arrière partagé
    this.rt = new T.WebGLRenderTarget(384, 128, { samples: 0 });
    this.rt.texture.colorSpace = T.SRGBColorSpace;
    this.rearCam = new T.PerspectiveCamera(42, 3, 0.5, 600);
    const mirrorMat = (u0, u1) => {
      const g = new T.PlaneGeometry(1, 1);
      const uv = g.getAttribute('uv');
      // image miroir : inversion horizontale + recadrage
      for (let i = 0; i < uv.count; i++) uv.setX(i, uv.getX(i) > 0.5 ? u0 : u1);
      return g;
    };
    const mm = M(0xffffff, { map: this.rt.texture });
    const frame = M(0x101113);
    // intérieur (au centre, côté passager)
    add(new T.PlaneGeometry(0.31, 0.105), frame, 0.24, 0.3, -0.58);
    this.mirM = mm; this.mirF = frame; this.mirMat = mirrorMat;
    const mi = add(mirrorMat(0.18, 0.82), mm, 0.24, 0.3, -0.575);
    mi.scale.set(0.28, 0.085, 1);
    // extérieur gauche (conducteur) et droit
    add(new T.PlaneGeometry(0.2, 0.13), frame, -0.82, -0.12, -0.78, 0, 0.35);
    const ml = add(mirrorMat(0.0, 0.42), mm, -0.818, -0.12, -0.775, 0, 0.35);
    ml.scale.set(0.17, 0.105, 1);
    add(new T.PlaneGeometry(0.2, 0.13), frame, 1.38, -0.16, -1.12, 0, -0.3);
    const mr = add(mirrorMat(0.58, 1.0), mm, 1.378, -0.16, -1.115, 0, -0.3);
    mr.scale.set(0.17, 0.105, 1);
    // essuie-glaces
    this.wipers = [];
    for (const x of [-0.55, 0.25]) {
      const piv = new T.Group();
      piv.position.set(x, -0.33, -1.15);
      const arm = new T.Mesh(new T.BoxGeometry(0.85, 0.018, 0.012), M(0x0d0e10));
      arm.position.x = 0.42;
      arm.renderOrder = 12;
      piv.add(arm);
      piv.rotation.z = 0.05;
      this.group.add(piv);
      this.wipers.push(piv);
    }
    this.wipeT = 0;
    // gouttes sur le pare-brise
    const dcv = document.createElement('canvas');
    dcv.width = dcv.height = 512;
    const dc = dcv.getContext('2d');
    for (let i = 0; i < 260; i++) {
      const x = Math.random() * 512, y = Math.random() * 512, r = 1.5 + Math.random() * 5;
      const g = dc.createRadialGradient(x - r * 0.3, y - r * 0.3, 0, x, y, r);
      g.addColorStop(0, 'rgba(255,255,255,0.75)'); g.addColorStop(0.6, 'rgba(200,215,230,0.25)'); g.addColorStop(1, 'rgba(120,140,160,0)');
      dc.fillStyle = g; dc.beginPath(); dc.arc(x, y, r, 0, Math.PI * 2); dc.fill();
    }
    const dtex = new T.CanvasTexture(dcv);
    this.dropMat = M(0xffffff, { map: dtex, transparent: true, opacity: 0, depthWrite: false });
    this.drops = add(new T.PlaneGeometry(2.2, 1.0), this.dropMat, 0.15, 0.05, -1.05, -0.35);
    this.drops.renderOrder = 9;
    // v26 : pare-brise vivant — filets d'eau poussés par le vent sur les côtés, buée des matins froids,
    // moustiques écrasés des soirs d'été (nettoyés par les essuie-glaces)
    {
      const rc = document.createElement('canvas'); rc.width = 256; rc.height = 512;
      const r2 = rc.getContext('2d');
      for (let i = 0; i < 70; i++) {
        const side = Math.random() < 0.5, x = side ? Math.random() * 46 : 256 - Math.random() * 46, y = Math.random() * 512, l = 20 + Math.random() * 70;
        const g = r2.createLinearGradient(x, y, x + (side ? -6 : 6), y - l);
        g.addColorStop(0, 'rgba(235,242,250,0.8)'); g.addColorStop(1, 'rgba(200,215,230,0)');
        r2.strokeStyle = g; r2.lineWidth = 2 + Math.random() * 2.5; r2.lineCap = 'round';
        r2.beginPath(); r2.moveTo(x, y); r2.quadraticCurveTo(x + (side ? -3 : 3), y - l / 2, x + (side ? -6 : 6), y - l); r2.stroke();
        r2.fillStyle = 'rgba(240,246,252,0.85)'; r2.beginPath(); r2.arc(x, y, 2.6, 0, Math.PI * 2); r2.fill();
      }
      this.rivTex = new T.CanvasTexture(rc);
      this.rivTex.wrapT = T.RepeatWrapping;
      this.rivMat = M(0xffffff, { map: this.rivTex, transparent: true, opacity: 0, depthWrite: false });
      this.riv = add(new T.PlaneGeometry(2.2, 1.0), this.rivMat, 0.15, 0.05, -1.04, -0.35);
      this.riv.renderOrder = 9;
      const fc = document.createElement('canvas'); fc.width = fc.height = 256;
      const f2 = fc.getContext('2d');
      const fg = f2.createRadialGradient(128, 90, 30, 128, 128, 190);
      fg.addColorStop(0, 'rgba(225,230,235,0)'); fg.addColorStop(0.55, 'rgba(225,230,235,0.55)'); fg.addColorStop(1, 'rgba(232,236,240,0.95)');
      f2.fillStyle = fg; f2.fillRect(0, 0, 256, 256);
      this.fogMat = M(0xffffff, { map: new T.CanvasTexture(fc), transparent: true, opacity: 0, depthWrite: false });
      this.fogPane = add(new T.PlaneGeometry(2.2, 1.0), this.fogMat, 0.15, 0.05, -1.03, -0.35);
      this.fogPane.renderOrder = 10;
      this.bugCv = document.createElement('canvas'); this.bugCv.width = this.bugCv.height = 256;
      this.bugTex = new T.CanvasTexture(this.bugCv);
      this.bugMat = M(0xffffff, { map: this.bugTex, transparent: true, opacity: 1, depthWrite: false });
      this.bugPane = add(new T.PlaneGeometry(2.2, 1.0), this.bugMat, 0.15, 0.05, -1.035, -0.35);
      this.bugPane.renderOrder = 9;
      this.bugs = 0; this.fog = 0; this.rivY = 0;
      const now = new Date(), mo = now.getMonth();
      this.summer = mo >= 5 && mo <= 8;
      this.cold = mo >= 10 || mo <= 2;
    }
    this.frame = 0;
    this._p = {}; this._q = {};
    this.commun = this.group.children.filter((o) => ![this.drops, this.riv, this.fogPane, this.bugPane, ...this.wipers].includes(o));   // v64 : décor simple, masqué quand la voiture a son propre habitacle
    this.wPos = this.wipers.map((w) => w.position.clone());
  }

  // v26 : buée au démarrage d'un matin froid (désembuage en ~40 s) ; insectes les soirs d'été
  resetScreen(hour) {
    this.fog = this.cold && hour != null && hour < 10.5 && hour > 5 ? 0.85 : 0;
    this.bugs = 0;
    this.bugCv.getContext('2d').clearRect(0, 0, 256, 256);
    this.bugTex.needsUpdate = true;
  }
  updateScreen(pl, dt, rain, hour) {
    // filets d'eau : remontent sur les côtés avec la vitesse
    this.rivMat.opacity = clamp(rain * 1.1, 0, 0.8) * clamp(pl.kmh / 40, 0.2, 1);
    this.rivY += dt * (0.05 + pl.kmh / 260);
    this.rivTex.offset.y = -this.rivY;
    // buée
    this.fog = Math.max(0, this.fog - dt / 45);
    this.fogMat.opacity = this.fog * (0.7 + 0.3 * Math.sin(this.frame * 0.01));
    // insectes (été, soir, à vive allure)
    const h = hour ?? 14;
    if (this.summer && h > 18.5 && h < 23.5 && pl.kmh > 55 && !this.tunnel && Math.random() < dt * 0.35 && this.bugs < 40) {
      const c = this.bugCv.getContext('2d'), x = 30 + Math.random() * 196, y = 20 + Math.random() * 170;
      c.fillStyle = 'rgba(40,34,20,0.85)'; c.beginPath(); c.arc(x, y, 1.4 + Math.random() * 1.6, 0, Math.PI * 2); c.fill();
      c.strokeStyle = `rgba(${150 + Math.random() * 60},${130 + Math.random() * 50},40,0.55)`; c.lineWidth = 1.4;
      c.beginPath(); c.moveTo(x, y); c.lineTo(x + (Math.random() - 0.5) * 8, y - 3 - Math.random() * 6); c.stroke();
      this.bugs++; this.bugTex.needsUpdate = true;
    }
    // les essuie-glaces (pluie) effacent les insectes
    if (rain > 0.2 && this.bugs > 0) { this.bugs = 0; this.bugCv.getContext('2d').clearRect(0, 0, 256, 256); this.bugTex.needsUpdate = true; }
  }

  // v64 : habitacle propre au modèle (assets/…/<id>_int.glb), placé pour que l'œil du conducteur soit à l'origine de la caméra
  poserHabitacle(paintHex) {
    const T = this.T, id = this.player.carId, F = this.player.factory, H = this.player.bundle?.spec?.hab;
    if (this.hab && this.habId !== id) { this.group.remove(this.hab); this.hab = null; }
    if (!this.hab && H) {
      const h = F.habitacle(id, this.hoodMat);
      if (h) {
        const [ex, ey, ez] = H.oeil, p = new T.Group(); h.rotation.y = Math.PI / 2; h.position.set(-ez, -ey, ex); p.add(h); this.hab = p; this.habId = id; this.habVolant = h.userData.volant; this.oeil = H.oeil;
        h.userData.ecrans.combine.material = new T.MeshBasicMaterial({ map: this.gtex, fog: false }); h.userData.ecrans.central.material = new T.MeshBasicMaterial({ map: this.stex, fog: false });
        // rétroviseurs : mêmes images que le décor simple, à leur vraie place
        const r = (u0, u1, x, y, z, l, k, ry, rx = 0) => { const f = new T.Mesh(new T.PlaneGeometry(1, 1), this.mirF), g = new T.Mesh(this.mirMat(u0, u1), this.mirM), q = new T.Group(); f.scale.set(l + 0.016, k + 0.016, 1); g.scale.set(l, k, 1); g.position.z = 0.002; q.add(f, g); q.position.set(x, y, z); q.rotation.set(rx, ry, 0); p.add(q); };
        r(0.18, 0.82, ...(H.retro.c || [0.28, 0.235, -0.60]), 0.235, 0.062, -0.14); for (const [u0, u1, k, ry] of [[0, 0.42, 'g', 0.24], [0.58, 1, 'd', -0.24]]) { const [x, y, z] = H.retro[k]; r(u0, u1, x, y, z, 0.176, 0.078, ry); }
        p.traverse((o) => { if (o.isMesh) { o.renderOrder = 10; o.frustumCulled = false; } }); this.group.add(p);
      }
    }
    for (const o of this.commun) o.visible = !this.hab; this.wipers.forEach((w, i) => { w.position.copy(this.wPos[i]); if (this.hab) w.position.set(i ? 0.42 : -0.38, H.essuie[0], H.essuie[1]); });
  }

  setActive(on, paintHex) {
    if (on) this.poserHabitacle(paintHex);
    this.active = on;
    this.group.visible = on;
    this.player.bundle.group.visible = !on;
    if (paintHex != null) this.hoodMat.color.setHex(paintHex);
    this.camera.near = on ? 0.08 : 0.3;
    this.camera.updateProjectionMatrix();
  }

  // caméra à la place du conducteur
  updateCamera(camera, dt) {
    const pl = this.player, p = this._p;
    this.track.pointAt(pl.s - 0.2, p);
    const oe = this.hab ? this.oeil : null, lat = pl.lat + (oe ? oe[2] : -0.36);                 // conducteur à gauche
    const y = (pl.y ?? p.y) + (oe ? oe[1] : 1.13) - pl.pitch * 0.6;
    camera.position.set(p.x + p.rx * lat, y, p.z + p.rz * lat);
    const q = this._q;
    this.track.pointAt(pl.s + 30, q);
    const yaw = Math.atan2(p.tx, p.tz) + pl.yaw * 0.8 + (this.track.pente ? pl.glA || 0 : 0);
    const look = { x: camera.position.x + Math.sin(yaw) * 30, z: camera.position.z + Math.cos(yaw) * 30 };
    camera.lookAt(look.x, (q.y - p.y) + y - 0.35, look.z);
    camera.rotateZ(-pl.roll * 0.6);
    if (pl.camShake > 0.001) {
      camera.position.x += (Math.random() - 0.5) * pl.camShake * 0.5;
      camera.position.y += (Math.random() - 0.5) * pl.camShake * 0.3;
    }
    camera.fov = damp(camera.fov, 72, 4, dt);
    camera.updateProjectionMatrix();
    // volant, instruments, essuie-glaces, gouttes
    this.wheel.rotation.z = -pl.steerCmd * 1.7; if (this.hab) this.habVolant.rotation.x = pl.steerCmd * 1.7;
    this.drawGauges(pl);
    const rain = Math.min(1, (this.rain || 0) + (this.extraRain || 0));
    if ((this.frame & 15) === 1) this.drawScreen(pl);
    this.dropMat.opacity = clamp(rain * 0.9, 0, 0.75) * (0.6 + 0.4 * Math.abs(Math.sin(this.wipeT * 0.5)));
    this.updateScreen(pl, dt, rain, this.hour);
    if (rain > 0.08) {
      this.wipeT += dt * (rain > 0.5 ? 3.6 : 2.2);
      const a = 0.05 + 1.25 * (0.5 - 0.5 * Math.cos(this.wipeT));
      this.wipers[0].rotation.z = a; this.wipers[1].rotation.z = a;
    }
  }

  drawGauges(pl) {
    if ((this.frame++ & 3) !== 0) return;
    const c = this.gcv.getContext('2d');
    c.fillStyle = '#07080a'; c.fillRect(0, 0, 256, 96);
    const kmh = Math.round(pl.kmh);
    if (pl.spec?.ev) { this.combineElec(c, pl, kmh); this.gtex.needsUpdate = true; return; }
    // compte-tours simulé (rapport selon la vitesse)
    const rpm = pl.tr?.rpm || 900;
    const dial = (cx, val, max, col) => {
      c.strokeStyle = '#2a2e35'; c.lineWidth = 6;
      c.beginPath(); c.arc(cx, 52, 36, Math.PI * 0.8, Math.PI * 2.2); c.stroke();
      c.strokeStyle = col;
      c.beginPath(); c.arc(cx, 52, 36, Math.PI * 0.8, Math.PI * 0.8 + Math.PI * 1.4 * clamp(val / max, 0, 1)); c.stroke();
    };
    dial(48, rpm, 7000, rpm > 5800 ? '#ff4b3e' : '#ffd12b');
    dial(208, kmh, 200, kmh > 55 ? '#ff4b3e' : '#7fd0ff');
    c.fillStyle = '#e8eef5'; c.textAlign = 'center';
    c.font = 'bold 26px sans-serif'; c.fillText(String(kmh), 208, 60);
    c.font = 'bold 11px sans-serif'; c.fillText('km/h', 208, 78);
    c.font = 'bold 22px sans-serif'; c.fillText(String(pl.gear ?? 1), 48, 60);
    c.font = 'bold 10px sans-serif'; c.fillText('x1000', 48, 78);
    c.fillStyle = pl.health < 60 ? '#ffb020' : '#3ddc84';
    c.fillRect(104, 70, 48 * Math.max(0, pl.health) / 100, 5);
    this.gtex.needsUpdate = true;
  }

  // v64 : combiné d'une électrique — vitesse au centre, puissance, autonomie et état de la voiture
  combineElec(c, pl, kmh) {
    const p = pl.tr?.load ?? 0; c.fillStyle = '#0b1016'; c.fillRect(0, 0, 256, 96); c.textAlign = 'center';
    c.fillStyle = kmh > 55 ? '#ff6a5a' : '#f1f5f9'; c.font = '400 40px sans-serif'; c.fillText(String(kmh), 128, 40); c.fillStyle = '#8b9aab'; c.font = '500 11px sans-serif'; c.fillText('km/h', 128, 56);
    c.fillStyle = '#1c2733'; c.fillRect(18, 82, 220, 4); c.fillStyle = '#6fb4e8'; c.fillRect(128, 82, 110 * p, 4); if (pl.braking) { c.fillStyle = '#4fc08d'; c.fillRect(88, 82, 40, 4); }
    c.textAlign = 'left'; c.fillStyle = '#f1f5f9'; c.font = '600 17px sans-serif'; c.fillText('D', 20, 32); c.fillStyle = pl.health < 60 ? '#ffb020' : '#4fc08d'; c.fillRect(20, 46, 40 * Math.max(0, pl.health) / 100, 4);
    c.textAlign = 'right'; c.fillStyle = '#f1f5f9'; c.font = '500 14px sans-serif'; c.fillText((pl.spec.hab?.km || 412) + ' km', 238, 32); c.fillStyle = '#4fc08d'; c.fillRect(198, 44, 32, 6);
  }

  drawScreen(pl) {
    const c = this.scv.getContext('2d');
    c.fillStyle = '#0d1b2a'; c.fillRect(0, 0, 256, 128);
    // carte stylisée : route qui file vers le haut
    c.fillStyle = '#1c3348'; c.fillRect(0, 0, 256, 128);
    c.strokeStyle = '#e8eef5'; c.lineWidth = 10;
    c.beginPath(); c.moveTo(70, 128); c.quadraticCurveTo(80, 60, 120, 0); c.stroke();
    c.strokeStyle = '#3aa0ff'; c.lineWidth = 4;
    c.beginPath(); c.moveTo(70, 128); c.quadraticCurveTo(80, 60, 120, 0); c.stroke();
    c.fillStyle = '#ffd12b'; c.beginPath(); c.moveTo(72, 104); c.lineTo(64, 120); c.lineTo(80, 120); c.fill();
    const g = this.gps?.[0];
    c.fillStyle = 'rgba(8,14,22,0.85)'; c.fillRect(128, 0, 128, 128);
    c.fillStyle = '#7fd0ff'; c.font = 'bold 13px sans-serif'; c.textAlign = 'left';
    c.fillText('PROCHAINE SORTIE', 136, 22);
    if (g) {
      c.fillStyle = '#ffffff'; c.font = 'bold 16px sans-serif';
      const name = g.name.replace(/^Porte /, 'Pte ');
      c.fillText(name.length > 14 ? name.slice(0, 14) + '…' : name, 136, 48);
      c.font = 'bold 26px sans-serif';
      c.fillText(g.d < 1000 ? `${Math.max(0, Math.round(g.d / 50) * 50)} m` : `${(g.d / 1000).toFixed(1).replace('.', ',')} km`, 136, 84);
      if (g.other) { c.fillStyle = '#9fb3c8'; c.font = '12px sans-serif'; c.fillText(g.other.slice(0, 18), 136, 106); }
    }
    c.fillStyle = '#9fb3c8'; c.font = 'bold 12px sans-serif'; c.fillText(this.clock || '', 136, 122);
    this.stex.needsUpdate = true;
  }

  // rendu des rétroviseurs (une image sur deux)
  beforeRender(dt, camera, renderer) {
    if (!this.active) return;
    if ((this.frame & 1) === 0) {
      const pl = this.player, p = this._p;
      this.track.pointAt(pl.s, p);
      const y = (pl.y ?? p.y) + 1.25;
      this.rearCam.position.set(p.x + p.rx * pl.lat, y, p.z + p.rz * pl.lat);
      this.rearCam.lookAt(p.x + p.rx * pl.lat - p.tx * 40, y - 0.8, p.z + p.rz * pl.lat - p.tz * 40);
      this.group.visible = false;
      const old = renderer.getRenderTarget();
      const sh = renderer.shadowMap.autoUpdate;
      renderer.shadowMap.autoUpdate = false;
      renderer.setRenderTarget(this.rt);
      renderer.render(this.scene, this.rearCam);
      renderer.setRenderTarget(old);
      renderer.shadowMap.autoUpdate = sh;
      this.group.visible = true;
    }
  }
}

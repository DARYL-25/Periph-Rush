// ============================================================
// Périph' Rush — Lyon : la route à droite de la M7 (quai Perrache, puis chemin parallèle de La Mulatière)
//  • sols nets à toute distance : bordures, trottoirs, piste cyclable, bacs et marquages tracés d'après le levé
//    au centimètre de la Métropole de Lyon (Licence Ouverte), détail de matière calculé dans le nuanceur
//  • voitures garées et circulation dans les deux sens, indépendantes du trafic de la M7
// ============================================================
import { rng, clamp, lerp } from './utils.js';
import { CATALOG, utilVus } from './vehicles.js';
import { LY_PARC } from './lyon-quai-data.js';
import { LY_CHEMINS } from './lyon-files-data.js';

// détail de matière : R enrobé (granulats), G pavés, B dalles, A terre et feuilles — carreau de 3,2 m
export function detailQuai(T, n = 512) {
  const r = rng(4242), d = new Uint8Array(n * n * 4), m = n - 1, w = new Float32Array(n * n), S = 3.2;
  const bruit = (pas) => { const g = n / pas | 0, a = new Float32Array(g * g); for (let i = 0; i < a.length; i++) a[i] = r(); return (x, y) => { const u = x / pas, v = y / pas, i = u | 0, j = v | 0, f = u - i, h = v - j, k = (p, q) => a[(q % g) * g + (p % g)], s = f * f * (3 - 2 * f), t = h * h * (3 - 2 * h); return lerp(lerp(k(i, j), k(i + 1, j), s), lerp(k(i, j + 1), k(i + 1, j + 1), s), t); }; };
  const b2 = bruit(2), b4 = bruit(4), b16 = bruit(16), b64 = bruit(64); for (let i = 0; i < w.length; i++) w[i] = r();
  const teinte = Array.from({ length: 4096 }, () => r());
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const i = y * n + x, a = w[i], X = x / n * S, Y = y / n * S;
    const e = .5 + (b2(x, y) - .5) * .55 + (a - .5) * .34 + (b16(x, y) - .5) * .16 + (b64(x, y) - .5) * .14;
    const ly = Y / .16, jy = ly | 0, lx = (X + (jy % 2) * .08) / .16, jx = (lx | 0) % 20, fx = Math.abs(lx % 1 - .5), fy = Math.abs(ly % 1 - .5), jt = Math.max(fx, fy) + (b4(x, y) - .5) * .06;
    const pv = jt > .43 ? .22 : .5 + (teinte[jy * 32 + jx] - .5) * .34 + (b4(x, y) - .5) * .2 - Math.max(0, jt - .34) * 1.2;
    const gx = Math.abs((X / .8) % 1 - .5), gy = Math.abs((Y / .8) % 1 - .5), dl = Math.max(gx, gy) > .494 ? .3 : .5 + (teinte[((Y / .8) | 0) * 7 + ((X / .8) | 0) + 900] - .5) * .1 + (a - .5) * .1 + (b16(x, y) - .5) * .1;
    const te = .5 + (b4(x, y) - .5) * .7 + (b16(x, y) - .5) * .4 + (a - .5) * .25;
    d[i * 4] = clamp(e, 0, 1) * 255; d[i * 4 + 1] = clamp(pv, 0, 1) * 255; d[i * 4 + 2] = clamp(dl, 0, 1) * 255; d[i * 4 + 3] = clamp(te, 0, 1) * 255;
  }
  const t = new T.DataTexture(d, n, n); t.wrapS = t.wrapT = T.RepeatWrapping; t.magFilter = T.LinearFilter; t.minFilter = T.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return t;
}
export function matQuai(T, noise, lamp) {
  const m = new T.MeshStandardMaterial({ roughness: .93, metalness: 0, vertexColors: false, side: T.FrontSide, envMapIntensity: .9 }), det = detailQuai(T);
  m.onBeforeCompile = (sh) => { sh.uniforms.uDetQ = { value: det }; sh.uniforms.uNo = { value: noise }; sh.uniforms.uLamp = lamp;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 mat4c; varying vec3 vW; varying vec4 vM;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW = (modelMatrix * vec4(position, 1.0)).xyz; vM = mat4c;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vW; varying vec4 vM; uniform sampler2D uDetQ; uniform sampler2D uNo; uniform float uLamp;')
      .replace('#include <map_fragment>', `{ float f = floor(vM.a * 6.375 + .5); vec3 c = vM.rgb * vM.rgb * (vM.rgb * .3 + .7); vec2 q = vW.xz; vec4 e = texture2D(uDetQ, q / 3.2);
float n1 = texture2D(uNo, q * .031).r, n2 = texture2D(uNo, q * .0071 + .37).g; float d = e.r;
float v = f < .5 ? .62 + .76 * d : f < 1.5 ? .78 + .44 * texture2D(uDetQ, q / 2.1 + .3).r : f < 2.5 ? .45 + 1.1 * e.g : f < 3.5 ? .55 + .9 * e.b : f < 4.5 ? .35 + 1.3 * e.a : .82 + .3 * d;
// salissures, reprises, usure de la peinture
v *= f > 4.5 ? 1.0 : .80 + .40 * n1; v *= .88 + .24 * n2;
if (f < .5) { float r1 = texture2D(uNo, q * .11).b; v *= 1.0 - .16 * smoothstep(.62, .75, r1); }
if (f > 4.5) { float us = texture2D(uNo, q * .35).r * .6 + d * .55; c = mix(vec3(.075), c, smoothstep(.30, .52, us)); }
diffuseColor.rgb = c * v; }`)
      .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance += diffuseColor.rgb * vec3(1.0, .84, .62) * uLamp * .16;'); };
  m.customProgramCacheKey = () => 'lyquai'; return m;
}
// arbuste de haie : feuillage dense, cartes croisées et dessus
export function buisson(T) {
  const p = [], n = [], u = [], c = [], ix = []; const q = (A, N, U, S) => { const b = p.length / 3; A.forEach((a, i) => { p.push(...a); n.push(...N[i]); u.push(...U[i]); c.push(S[i], S[i], S[i]); }); ix.push(b, b + 1, b + 2, b, b + 2, b + 3); };
  const uv = (k) => { const a = .275 + (k % 3) * .035, b = .10 + (k * 7 % 5) * .03; return [[a, b], [a + .115, b], [a + .115, b + .23], [a, b + .23]]; };
  for (let k = 0; k < 5; k++) { const a = k / 5 * Math.PI, x = Math.cos(a) * .72, z = Math.sin(a) * .72, o = (k % 2 - .5) * .22, ox = -Math.sin(a) * o, oz = Math.cos(a) * o; q([[-x + ox, 0, -z + oz], [x + ox, 0, z + oz], [x * .86 + ox, 1, z * .86 + oz], [-x * .86 + ox, 1, -z * .86 + oz]], [[-x, .3, -z], [x, .3, z], [x * .6, .9, z * .6], [-x * .6, .9, -z * .6]], uv(k), [.42, .42, 1, 1]); }
  for (let k = 0; k < 2; k++) { const h = .72 + k * .2, e = .66 - k * .14, t = .12 * (k ? -1 : 1); q([[-e, h - t, -e], [e, h - t, -e], [e, h + t, e], [-e, h + t, e]], [[0, 1, 0], [0, 1, 0], [0, 1, 0], [0, 1, 0]], uv(k + 3), [.92, .92, .92, .92]); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(n, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(u, 2)); g.setAttribute('color', new T.Float32BufferAttribute(c, 3)); g.setIndex(ix); return g;
}

// ---------- circulation à côté du périphérique : quai, routes voisines et chaussée d'en face ----------
// Chaque voie est une vraie trajectoire (x, y, z) posée sur la route construite. Une voiture n'entre qu'au loin ou derrière le joueur,
// et ne quitte sa voie qu'au loin : jamais d'apparition sous les yeux.
const LOIN = 640, LOIN0 = 430, DOS = -150, V0 = 12.5, G2 = 2.4;
const FLUX = [{ v: 21, e: 135 }, { v: 19.5, e: 100 }, { v: 9, e: 62 }, { v: 16, e: 80 }];   // chaussée d'en face, par niveau de trafic
export class Quai {
  constructor(track, fleet, traffic, niveau = 1) {
    this.track = track; this.fleet = fleet; this.traffic = traffic; this.p = {}; this.r = rng(9173); this.gares = new Map(); void niveau;
    this.voies = Object.keys(LY_CHEMINS).map((k) => {
      const a = LY_CHEMINS[k], P = []; let x = 0, y = 0, z = 0, d = 0;
      for (let i = 0; i < a.length; i += 3) { const px = x, pz = z; x += a[i]; y += a[i + 1]; z += a[i + 2]; if (i) d += Math.hypot(x - px, z - pz) / 100; P.push({ x: x / 100, y: y / 100, z: z / 100, d }); }
      const v = { k, P, L: d, flux: /^[FG]/.test(k), cars: [], I: [], g: .8, V: [] }, n = Math.ceil(d / 6) + 1, o = {}, q = {};
      // allure tenable tous les 6 m : courbure, puis freinage anticipé
      for (let i = 0; i < n; i++) { this.en(v, clamp(i * 6 - 7, 0, d), o); this.en(v, clamp(i * 6 + 7, 0, d), q); let t = Math.abs(o.c - q.c); if (t > Math.PI) t = 2 * Math.PI - t; v.V.push(clamp(Math.sqrt(G2 / Math.max(t / 14, .0005)), 4.5, 40)); }
      for (let i = n - 2; i >= 0; i--) v.V[i] = Math.min(v.V[i], Math.sqrt(v.V[i + 1] ** 2 + 2 * 1.4 * 6));
      return v;
    });
  }
  id(court) { for (let k = 0; k < 12; k++) { const i = this.traffic.pickId(false), m = CATALOG[i]; if (m.gros || /^semi|bus|pol|patrou|munic|depan/.test(i) || m.kind === 'moto' || m.emergency) continue; if (court && m.util) continue; return i; } return 'lutece'; }
  en(v, d, o) { const P = v.P; let a = 0, b = P.length - 1; while (b - a > 1) { const m = (a + b) >> 1; if (P[m].d <= d) a = m; else b = m; } const p = P[a], q = P[b], f = (d - p.d) / (q.d - p.d || 1); o.x = lerp(p.x, q.x, f); o.y = lerp(p.y, q.y, f); o.z = lerp(p.z, q.z, f); o.c = Math.atan2(q.x - p.x, q.z - p.z); return o; }
  // tronçons de la voie proches du joueur : devant jusqu'à LOIN, derrière jusqu'à DOS
  troncons(v, p) {
    const I = []; let a = null, n = Math.ceil(v.L / 10), o = this._t || (this._t = {});
    for (let i = 0; i <= n; i++) { const d = Math.min(v.L, i * 10); this.en(v, d, o); const x = o.x - p.x, z = o.z - p.z, f = x * p.tx + z * p.tz, dedans = f > DOS && x * x + z * z < LOIN * LOIN; if (dedans && a === null) a = d; if (a !== null && (!dedans || i === n)) { if (d - a > 40) I.push([a, d]); a = null; } }
    return I;
  }
  cache(v, d, p) { const o = this._t; this.en(v, d, o); const x = o.x - p.x, z = o.z - p.z; return Math.hypot(x, z) > LOIN0 || x * p.tx + z * p.tz < -60; }
  regle(v) { const f = FLUX[this.traffic.level] || FLUX[1]; v.e = v.flux ? f.e / Math.max(.6, this.traffic.quality || 1) : 58; v.v = v.flux ? f.v : V0; }
  ajoute(v, d) { const i = this.id(false), b = this.traffic.acquire(i), t = this.r(), w = v.v * (v.flux ? (t < .025 ? 1.5 + this.r() * .3 : t < .16 ? 1.14 + this.r() * .2 : .9 + this.r() * .18) : .88 + this.r() * .24); b.decor = true; v.cars.push({ d, v: Math.min(w, v.V[Math.min(v.V.length - 1, d / 6 | 0)]), v0: w, L: b.ud.L, b, cap: null }); v.cars.sort((a, c) => a.d - c.d); v.g = .55 + this.r() * .95; }
  ote(v, k) { this.traffic.release(v.cars[k].b); v.cars.splice(k, 1); }
  vide() { for (const v of this.voies) { while (v.cars.length) this.ote(v, 0); v.I = []; } for (const b of this.gares.values()) this.traffic.release(b); this.gares.clear(); this.dernier = null; }
  update(dt, s) {
    dt = Math.min(dt, .05); const saut = this.dernier == null || Math.abs(s - this.dernier) > 60 || this.niv !== this.traffic.level; if (saut) this.vide(); this.dernier = s; this.niv = this.traffic.level;
    const o = this.p, p = this._j || (this._j = {}), av = this._a || (this._a = {}), ar = this._b || (this._b = {}); this.track.pointAt(s, p); this.tour = (this.tour || 0) + 1;
    this.voies.forEach((v, iv) => {
      if (saut || (this.tour + iv) % 12 === 0) {
        this.regle(v); v.I = this.troncons(v, p);
        if (saut) for (const [a, b] of v.I) for (let d = a + v.e * this.r(); d < b - 5; d += v.e * (.5 + this.r())) this.ajoute(v, d);
        for (let k = v.cars.length - 1; k >= 0; k--) { const c = v.cars[k]; if (!v.I.some(([a, b]) => c.d > a - 30 && c.d < b + 30)) this.ote(v, k); }
        // entrées : à chaque bout de tronçon, au loin ou dans le dos ; au vrai début de la voie, si le joueur n'est pas à côté
        for (const [a, b] of v.I) {
          const libre = (d) => v.cars.every((c) => Math.abs(c.d - d) > v.e * v.g);
          if (libre(a) && (this.cache(v, a, p) || a === 0 && Math.hypot(this._t.x - p.x, this._t.z - p.z) > (v.flux ? 300 : 210))) this.ajoute(v, a);
          this.en(v, b, o); if (b < v.L - 20 && libre(b) && (o.x - p.x) * p.tx + (o.z - p.z) * p.tz > 0 && this.cache(v, b, p)) this.ajoute(v, b);
        }
      }
      const C = v.cars;
      this.en(v, v.L, o); const fx = o.x - p.x, fz = o.z - p.z, bout = Math.hypot(fx, fz) < 300 && fx * p.tx + fz * p.tz > 0;   // fin de voie en vue : on y attend
      for (let k = C.length - 1; k >= 0; k--) if (!bout && C[k].d > v.L - C[k].L / 2 - 7) this.ote(v, k);
      for (let k = 0; k < C.length; k++) {
        const c = C[k], n = C[k + 1], vm = Math.min(c.v0, v.V[Math.min(v.V.length - 1, c.d / 6 | 0)]);
        let acc = 1.6 * (1 - (c.v / vm) ** 4); if (bout && !n && v.L - c.d < 90) { const g = Math.max(.3, v.L - 1 - c.d - c.L / 2); acc -= 1.6 * (Math.max(0, 1.5 + c.v * 1.1 + c.v * c.v / 4.5) / g) ** 2; } if (n) { const g = Math.max(.5, n.d - c.d - (n.L + c.L) / 2), g0 = 2.2 + c.v * 1.3 + c.v * (c.v - n.v) / 4; acc -= 1.6 * (Math.max(0, g0) / g) ** 2; } acc = clamp(acc, -6, 1.8); c.v = Math.max(0, c.v + acc * dt); c.d = Math.min(v.L, c.d + c.v * dt);
        // la voiture est posée sur ses deux essieux : elle suit exactement la voie, en plan comme en pente
        const e = c.L * .3; this.en(v, Math.min(v.L, c.d + e), av); this.en(v, Math.max(0, c.d - e), ar); this.en(v, Math.min(v.L, c.d + e + 4), o);
        const dx = av.x - ar.x, dz = av.z - ar.z, cap = Math.atan2(dx, dz); let br = o.c - cap; br -= Math.round(br / (2 * Math.PI)) * 2 * Math.PI;
        const G = c.b.group; G.position.set((av.x + ar.x) / 2, (av.y + ar.y) / 2, (av.z + ar.z) / 2); G.rotation.order = 'YXZ'; G.rotation.set(-Math.atan2(av.y - ar.y, Math.hypot(dx, dz) || 1), cap, 0); G.visible = true;
        c.b.steer = clamp(br * 1.2, -.5, .5); c.b.speed = c.v; c.b.brake.visible = acc < -.9; c.b.blink = 0;
      }
    });
    // stationnement : seules les places proches portent une voiture
    if (saut || (this.n = (this.n || 0) + 1) % 12 === 0) { const pres = (e) => Math.abs(e[0] - s - 40) + Math.abs(e[1]) * .7, D = LY_PARC.filter((e) => e[0] > s - 40 && e[0] < s + 380).map(pres).sort((a, b) => a - b), lim = D.length > 100 ? D[99] : 1e9; LY_PARC.forEach(([q, l, y, uti, ang], k) => {
      const vu = q > s - 40 && q < s + 380 && Math.abs(q - s - 40) + Math.abs(l) * .7 <= lim, b0 = this.gares.get(k); if (vu && !b0) { const b1 = this.traffic.acquire(uti ? utilVus[k % utilVus.length] : this.id(true)), G = b1.group; b1.decor = true; this.track.pointAt(q, o); G.position.set(o.x + o.rx * l, y, o.z + o.rz * l); G.rotation.set(0, Math.atan2(o.tx, o.tz) + (l < 0 ? Math.PI : 0) + (ang || 0), 0); b1.speed = 0; b1.gare = true; this.gares.set(k, b1); } else if (!vu && b0) { this.traffic.release(b0); this.gares.delete(k); }
    }); }
  }
}

// ============================================================
// Périph' Rush — v30 : moteur de décor RÉALISTE du tronçon Porte d'Orléans → Porte de Montreuil
//  • matériau PBR unique à tableau de textures (96 couches : façades, parements, sols) avec normales,
//    rugosité et vitrages qui reflètent le ciel ; fenêtres allumées la nuit
//  • ~1 000 bâtiments réels (emprises + hauteurs IGN) : façade attribuée une par une au premier rang
//  • ~11 800 arbres (positions/essences Ville de Paris + alignements relevés), feuillage photographique
//  • profils en travers relevés sur place, tronçon par tronçon (murs, couronnements, talus, murets)
// Données : js/real-data.js · profils : js/real-profile.js · textures : tools/real/*.py
// ============================================================
import { LID } from './real-layers.js';
const NFAC = LID.pierre - 0.5;   // couches < NFAC : façades (4 travées × 4 niveaux)
import { REAL_ZONE, REAL_STYLES, REAL_BLD, REAL_TREES, REAL_ROADS } from './real-data.js';
import { profileR, profileL, REAL_PROPS } from './real-profile.js';
import { rgb, shade, P, band, boxAt, cylinder } from './geo.js';
import { CFG } from './config.js';
import { rng, clamp, smoothstep } from './utils.js';
import { treeGeo51, tuftGeo, vineGeo } from './vegetation.js';
import { enseigneTexture, deviationTexture, interFilesTexture } from './signs.js';

const img = (src) => new Promise((ok, ko) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ko(new Error(src)); i.src = src; });
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
// image décodée : `bitmap` (plus léger) ou balise <img> ; trois essais avant d'abandonner
const decode = async (src, viaImg) => {
  for (let k = 0; ; k++) {
    try {
      if (!viaImg && typeof createImageBitmap === 'function' && k < 2) { const r = await fetch(src); if (!r.ok) throw new Error(src + ' ' + r.status); return await createImageBitmap(await r.blob()); }
      return await img(src);
    } catch (e) { if (k >= 3) throw e; await wait(300 * (k + 1)); }
  }
};

// v41 : matières réalistes (façades, murs, murets) dans deux tableaux de textures.
// Le contenu n'existe QUE sur la puce graphique : il est donc contrôlé après l'envoi, renvoyé autrement s'il manque,
// et entièrement renvoyé quand le téléphone a repris la mémoire graphique (webglcontextrestored).
export async function loadReal(T, renderer, light = false, base = 'assets/real51/') {
  const n = Object.keys(LID).length, gl = renderer.getContext(), st = { light, method: 0, ok: false, fills: 0, bad: 0, err: '' };
  const make = (srgb) => { const t = new T.DataArrayTexture(null, 4, 4, n); t.format = T.RGBAFormat; t.type = T.UnsignedByteType; if (srgb) t.colorSpace = T.SRGBColorSpace; t.wrapS = t.wrapT = T.RepeatWrapping; t.magFilter = T.LinearFilter; t.minFilter = T.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; return t; };
  const A = make(true), N = make(false);
  const id = (t) => renderer.properties.get(t).__webglTexture;
  const bind = (t) => { renderer.state.activeTexture(gl.TEXTURE0); renderer.state.bindTexture(gl.TEXTURE_2D_ARRAY, id(t)); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); };
  const alloc = (t, s, data) => { t.dispose(); t.image.data = data; t.image.width = t.image.height = s; t.source.dataReady = !!data; t.needsUpdate = true; renderer.initTexture(t); };
  // points témoins : deux pixels par couche (valeur attendue côté processeur) relus sur la puce graphique
  const spots = (s) => [[(s * .37) | 0, (s * .61) | 0], [(s * .83) | 0, (s * .22) | 0]];
  const probe = (d, s) => spots(s).map(([x, y]) => { const o = (y * s + x) * 4; return [d[o], d[o + 1], d[o + 2], d[o + 3]]; });
  const check = (t, s, exp, step = 1) => {
    const fb = gl.createFramebuffer(), old = gl.getParameter(gl.FRAMEBUFFER_BINDING), px = new Uint8Array(4); let bad = 0;
    gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
    for (let i = 0; i < n; i += step) {
      gl.framebufferTextureLayer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, id(t), 0, i);
      if (i === 0 && gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) { bad = -1; break; }   // relecture impossible sur cet appareil
      if (spots(s).some(([x, y], k) => { gl.readPixels(x, y, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); return [0, 1, 2, 3].some((c) => Math.abs(px[c] - exp[i][k][c]) > 6); })) bad++;
    }
    if (bad >= 0) { const m = Math.log2(s); let dark = 0; for (let i = 0; i < n; i += 5) { gl.framebufferTextureLayer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, id(t), m, i); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); if (px[0] + px[1] + px[2] < 12) dark++; } if (dark > 3) bad += dark; }   // niveaux réduits
    gl.bindFramebuffer(gl.FRAMEBUFFER, old); gl.deleteFramebuffer(fb); return bad;
  };
  let expA = [], expN = [], S = 512, Q = 256;
  const LOST = 'contexte graphique perdu', alive = () => { if (gl.isContextLost()) throw new Error(LOST); };
  // méthode 0 : couche par couche ; 1 : idem, décodage par <img> ; 2 : tableau entier en un envoi (v30-v35) ; 3 : taille réduite
  async function fill(method) {
    const viaImg = method > 0, whole = method === 2; S = st.light || method === 3 ? 256 : 512; Q = S >> 1; expA = []; expN = [];
    const cv = document.createElement('canvas'), g = cv.getContext('2d', { willReadFrequently: !viaImg });
    const size = (s) => { cv.width = cv.height = s; g.setTransform(1, 0, 0, -1, 0, s); };   // couches stockées bas → haut (v = 0 en pied de façade)
    const cell = (im, cx, cy, c, s) => { g.clearRect(0, 0, s, s); g.drawImage(im, cx, cy, c, c, 0, 0, s, s); const d = g.getImageData(0, 0, s, s).data; let sum = 0; for (let k = 0; k < d.length; k += 388) sum += d[k] + d[k + 1] + d[k + 2]; return [d, sum]; };
    const put = (s, i, d) => gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, i, s, s, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(d.buffer, d.byteOffset, d.byteLength));
    const H = S >> 1, glass = new Uint8Array(n * H * H);                                     // masque de vitrage → alpha de l'albédo
    { const im = await decode(base + 'g0.webp', viaImg); size(H); for (let i = 0; i < n; i++) { const [d] = cell(im, (i % 8) * 256, (i >> 3) * 256, 256, H); for (let k = 0; k < H * H; k++) glass[i * H * H + k] = d[k * 4]; } im.close?.(); }
    await wait(0); alive();
    const all = whole ? new Uint8Array(n * S * S * 4) : null; if (!whole) alloc(A, S, null);
    for (let k = 0; k < Math.ceil(n / 16); k++) {
      const im = await decode(base + 'a' + k + '.webp', viaImg); alive(); size(S); if (!whole) bind(A); let empty = 0;
      for (let i = k * 16; i < Math.min(n, k * 16 + 16); i++) {
        const [d, sum] = cell(im, (i % 4) * 512, ((i % 16) >> 2) * 512, 512, S); if (!sum) empty++;
        for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) d[(y * S + x) * 4 + 3] = glass[i * H * H + (y >> 1) * H + (x >> 1)];
        expA[i] = probe(d, S); if (whole) all.set(d, i * S * S * 4); else put(S, i, d);
      }
      im.close?.(); if (empty) throw new Error('planche a' + k + ' vide (' + empty + ')'); await wait(0); alive();
    }
    if (whole) { alloc(A, S, all); A.image.data = null; A.source.dataReady = false; } else { bind(A); gl.generateMipmap(gl.TEXTURE_2D_ARRAY); }
    { const im = await decode(base + 'n0.webp', viaImg), an = whole ? new Uint8Array(n * Q * Q * 4) : null; alive(); size(Q); if (!whole) { alloc(N, Q, null); bind(N); }
      for (let i = 0; i < n; i++) { const [d] = cell(im, (i % 8) * 256, (i >> 3) * 256, 256, Q); expN[i] = probe(d, Q); if (whole) an.set(d, i * Q * Q * 4); else put(Q, i, d); }
      if (whole) { alloc(N, Q, an); N.image.data = null; N.source.dataReady = false; } else gl.generateMipmap(gl.TEXTURE_2D_ARRAY); im.close?.(); }
    renderer.state.unbindTexture(); cv.width = cv.height = 1;
    alive(); const a = check(A, S, expA), b = check(N, Q, expN); st.bad = a > 0 || b > 0 ? Math.max(a, b) : 0;
    alive(); if (st.bad) throw new Error('textures absentes : ' + a + '/' + b + ' sur ' + n);
  }
  let run = null;
  const ensure = () => run || (run = (async () => {
    st.ok = false; let m = st.method;
    for (let k = 0; k < 8 && !st.ok; k++) {
      for (let w = 0; gl.isContextLost() && w < 100; w++) await wait(100);
      try { st.fills++; await fill(m); st.ok = true; st.method = m; }
      catch (e) { st.err = 'M' + m + ' ' + (e && e.message || e); console.warn('Textures réalistes :', st.err); if (!gl.isContextLost() && !st.err.includes(LOST)) { if (m === 3) break; m++; } }
    }
    return st.ok;
  })().finally(() => { run = null; }));
  // contrôle rapide (retour dans l'appli, début de partie) : une couche sur huit
  const verify = async () => { if (run) return run; if (gl.isContextLost()) return false; let bad = 1; try { bad = st.ok ? check(A, S, expA, 8) + check(N, Q, expN, 16) : 1; } catch (e) { st.err = String(e); } return bad > 0 ? ensure() : true; };
  if (!await ensure()) throw new Error(st.err);
  const [leaves, noise, road, roadN] = await Promise.all(['leaves', 'noise', 'road', 'roadn'].map(async (f) => { for (let k = 0; ; k++) try { return await img(base + f + '.webp'); } catch (e) { if (k >= 3) throw e; await wait(300 * (k + 1)); } }));
  const tex = (im, srgb, rep) => { const t = new T.Texture(im); if (srgb) t.colorSpace = T.SRGBColorSpace; if (rep) t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 8; t.needsUpdate = true; return t; };
  return { A, N, st, ensure, verify, leaves: tex(leaves, true), noise: tex(noise, false, true), road: tex(road, true, true), roadN: tex(roadN, false, true) };
}

// ---------- accumulateur de sommets : position / uv / couleur / couche ----------
class RBatch {
  constructor() { this.pos = []; this.uv = []; this.col = []; this.lay = []; this.idx = []; this.n = 0; }
  put(x, y, z, u, v, c, l) { this.pos.push(x, y, z); this.uv.push(u, v); this.col.push(c[0], c[1], c[2]); this.lay.push(l); return this.n++; }
  build(T) {
    if (!this.idx.length) return null;
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(this.pos, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(this.uv, 2)); g.setAttribute('color', new T.Float32BufferAttribute(this.col, 3)); g.setAttribute('layer', new T.Float32BufferAttribute(this.lay, 1));
    g.setIndex(this.n > 65535 ? new T.Uint32BufferAttribute(this.idx, 1) : new T.Uint16BufferAttribute(this.idx, 1)); g.computeVertexNormals(); g.computeBoundingSphere(); return g;
  }
}
// vue sur une couche : même interface que Batch (geo.js) ; ku/kv remettent les uv historiques à l'échelle,
// grey : les teintes d'origine (prévues pour les anciennes textures claires) ne gardent que leur valeur
class RView {
  constructor(b, name, ku = 1, kv = 1, grey = false) { this.b = b; this.l = LID[name] ?? LID.dba; this.ku = ku; this.kv = kv; this.grey = grey; }
  get count() { return this.b.n; }
  v(x, y, z, u, w, c) { if (this.grey) { const k = clamp((c[0] + c[1] + c[2]) / 3 / 0.55, 0.55, 1.2); c = [k, k, k]; } return this.b.put(x, y, z, u * this.ku, w * this.kv, c, this.l); }
  tri(a, b, c) { this.b.idx.push(a, b, c); }
  quad(a, b, c, d) { this.b.idx.push(a, b, c, a, c, d); }
  addGeometry(geo, c, uvScale = 1) { const p = geo.getAttribute('position'), uv = geo.getAttribute('uv'), base = this.b.n; for (let i = 0; i < p.count; i++) this.v(p.getX(i), p.getY(i), p.getZ(i), uv ? uv.getX(i) * uvScale : 0, uv ? uv.getY(i) * uvScale : 0, c); if (geo.index) for (let i = 0; i < geo.index.count; i++) this.b.idx.push(geo.index.array[i] + base); else for (let i = 0; i < p.count; i++) this.b.idx.push(base + i); geo.dispose(); }
}

const W1 = [1, 1, 1], COV = [1, 1, 1];
export class RealWorld {
  constructor(T, world, tex) {
    this.T = T; this.w = world; this.tex = tex; this.lamps = { value: 0 }; this.winT = { value: 0 };
    const L = CFG.CHUNK_LEN; this.c0 = Math.round(REAL_ZONE[0] / L); this.c1 = Math.round(REAL_ZONE[1] / L) - 1;
    const by = (k) => { const m = new Map(); m.at = (i) => m.get(i) || m.set(i, []).get(i); return m; };
    this.bld = by(); for (const b of REAL_BLD) this.bld.at(Math.floor(b[0] / L)).push(b);
    this.trees = by(); for (let i = 0; i < REAL_TREES.length; i += 5) this.trees.at(Math.floor(REAL_TREES[i] / L)).push(i);
    this.roads = by(); for (const [w, f] of REAL_ROADS) for (let i = 0; i + 5 < f.length; i += 3) this.roads.at(Math.floor(f[i + 2] / L)).push([w, f[i] / 10, f[i + 1] / 10, f[i + 3] / 10, f[i + 4] / 10]);
    this.mat = this.makeMat(); this.leafMat = this.makeLeafMat();
    this.geo = [0, 1, 2].map((v) => [0, 1, 2, 3, 4, 5].map((k) => ({ near: treeGeo51(T, k, 0, v), mid: treeGeo51(T, k, 1, v), far: treeGeo51(T, k, 2, v) })));   // v51 : trois silhouettes par essence, une par segment
    const tf = tuftGeo(T); for (const g of this.geo) g.push({ near: tf, mid: tf, far: tuftGeo(T, 6, 1) });
    this.vineGeo = vineGeo(T);
    this.lod = [];
  }
  has(idx) { return idx >= this.c0 && idx <= this.c1; }
  makeMat() {
    const T = this.T, m = new T.MeshStandardMaterial({ vertexColors: true, side: T.DoubleSide, roughness: 1, metalness: 0, envMapIntensity: 1 });
    m.onBeforeCompile = (sh) => {
      Object.assign(sh.uniforms, { uA: { value: this.tex.A }, uN: { value: this.tex.N }, uNo: { value: this.tex.noise }, uLamp: this.lamps, uWt: this.winT, uSunK: this.sunK || (this.sunK = { value: 1 }) });
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute float layer;\nvarying float vL;\nvarying vec2 vU;\nvarying vec3 vW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvL = layer; vU = uv; vW = position;')
        .replace('#include <shadowmap_vertex>', 'if (dot(transformedNormal, mvPosition.xyz) > 0.0) transformedNormal = -transformedNormal;\n#include <shadowmap_vertex>');   // faces retournées : biais d\'ombre du bon côté
      sh.fragmentShader = sh.fragmentShader
        .replace('#include <common>', `#include <common>
precision highp sampler2DArray;
uniform sampler2DArray uA; uniform sampler2DArray uN; uniform sampler2D uNo; uniform float uLamp; uniform float uWt; uniform float uSunK;
varying float vL; varying vec2 vU; varying vec3 vW;
float rHash(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
vec4 rA; vec4 rN; float rGlass; float rFac;`)
        .replace('#include <map_fragment>', `float lay = floor(vL + .5);
rA = texture(uA, vec3(vU, lay)); rN = texture(uN, vec3(vU, lay)); rFac = step(lay, ${NFAC.toFixed(1)}); rGlass = rA.a * rFac;
vec2 cel = floor(vU * 4.0); float hc = rHash(cel + lay * 7.0);
vec3 alb = rA.rgb; alb *= mix(1.0, .62 + .76 * hc, rGlass);                                  // chaque baie a sa propre valeur (rideaux, pièces)
vec2 mw = vec2(vW.x + vW.z, vW.y * 1.7 + vW.x * .3) * .021; float mac = texture2D(uNo, mw).r * .65 + texture2D(uNo, mw * 4.7).g * .35;
alb *= mix(1.0, .74 + mac * .52, 1.0 - rGlass);
diffuseColor.rgb *= alb;`)
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix(rN.b, .05 + hc * .05, rGlass * .85);')
        .replace('#include <metalnessmap_fragment>', 'float metalnessFactor = rGlass * .62;')
        .replace('#include <normal_fragment_maps>', `{ vec3 q0 = dFdx(-vViewPosition), q1 = dFdy(-vViewPosition); vec2 s0 = dFdx(vU), s1 = dFdy(vU); vec3 Nn = normal; vec3 q1p = cross(q1, Nn), q0p = cross(Nn, q0); vec3 Tt = q1p * s0.x + q0p * s1.x, Bb = q1p * s0.y + q0p * s1.y; float dt = max(dot(Tt, Tt), dot(Bb, Bb)); float sc = dt == 0.0 ? 0.0 : inversesqrt(dt);
vec2 nm = (rN.xy * 2.0 - 1.0) * mix(.55, .35, rGlass); nm += (vec2(hc, rHash(cel.yx + 3.7)) - .5) * .035 * rGlass; normal = normalize(Tt * sc * nm.x + Bb * sc * nm.y + Nn * sqrt(max(.05, 1.0 - dot(nm, nm)))); }`)
        .replace('#include <emissivemap_fragment>', `totalEmissiveRadiance += diffuseColor.rgb * vec3(1.0, .84, .62) * uLamp * .11 * (1.0 - rGlass) * exp(-max(0.0, vW.y - 3.0) * .09) + diffuseColor.rgb * (1.0 - uLamp) * uSunK * .16 * (1.0 - rFac) * vec3(1.0, .97, .92);   // éclairage public diffus ; de jour, lumière renvoyée par la chaussée
if (uLamp > .01) { float on = step(.68, rHash(cel * 1.37 + floor(uWt / 45.0 + hc) * 7.1 + lay)); vec3 wc = mix(vec3(1.0, .72, .42), vec3(.85, .93, 1.0), step(.7, rHash(cel + 9.1))); totalEmissiveRadiance += rGlass * on * wc * (.35 + rA.rgb * 1.2) * uLamp * .85; }`);
    };
    m.customProgramCacheKey = () => 'real51'; return m;
  }
  makeLeafMat() {
    const T = this.T, m = new T.MeshLambertMaterial({ map: this.tex.leaves, alphaTest: .45, side: T.DoubleSide, vertexColors: true });
    m.onBeforeCompile = (sh) => {
      sh.fragmentShader = sh.fragmentShader.replace('#include <map_fragment>', `vec4 lfC = texture2D(map, vMapUv, -1.1);
{ vec2 dx = dFdx(vMapUv) * vec2(2048.0, 1024.0), dy = dFdy(vMapUv) * vec2(2048.0, 1024.0); float lv = max(0.0, .5 * log2(max(dot(dx, dx), dot(dy, dy))) - 1.1); lfC.a *= .94 + lv * .055; }
lfC.rgb = pow(lfC.rgb * 1.16, vec3(1.26));   // contraste des feuilles
diffuseColor *= lfC;`)
        .replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.directSpecular *= 0.0;   // à contre-jour, le reflet rasant blanchissait les feuilles')
        .replace('#include <color_fragment>', 'vec3 vcT = vColor.rgb; if (vMapUv.x > .75 && vMapUv.y < .5) vcT = vec3(dot(vcT, vec3(.34)));   // le bois ne prend pas la teinte des feuilles\ndiffuseColor.rgb *= vcT;')
        .replace('#include <normal_fragment_begin>', `float faceDirection = 1.0; vec3 normal = normalize(vNormal);
#if NUM_DIR_LIGHTS > 0
normal = normalize(normal + directionalLights[0].direction * .62);   // feuillage translucide : la lumière traverse
#endif
vec3 nonPerturbedNormal = normal;`);
    };
    m.customProgramCacheKey = () => 'leaf51'; m.specularIntensity = 0; m.roughness = 1; return m;
  }
  // remplace les vues d'atlas historiques par les couches réalistes (ponts, couvertures, piles, bretelles…)
  remap(B, idx) {
    const R = this.R = new RBatch(); this.b = R; const V = (n, u, v, g) => new RView(R, n, u, v, g); B.R = R;
    B.gba = V('dba', .8, .45, true); { const f = profileR(idx * CFG.CHUNK_LEN + 50), k = f.wall && LID[f.wall] !== undefined ? f.wall : f.footW || 'lisse'; B.wall = V(k, 1.5, 1.05, true); } B.ceil = V('plafond', 1, 1, true); B.ground = V('trottoir', 2, 2, true); B.grass = V('herbe', 1.4, 1.4, true); B.ivy = V('lierre', 1.2, 1.2, true);
    const M = { beton: 'lisse', beige: 'dalles', meuliere: 'meuliere', pierre: 'pierre', moellons: 'pierre', dalles: 'dalles', caissons: 'lave', talus: 'lisse' };
    const p0 = profileR(idx * CFG.CHUNK_LEN + 50), pw = p0.wall || p0.footW; for (const k in B.mat) B.mat[k] = V(pw && LID[pw] !== undefined && k !== 'caissons' && k !== 'talus' ? pw : M[k] || 'lisse', 1, 1, true);
    this.V = V; this.view = {}; for (const k in LID) this.view[k] = new RView(R, k);
  }

  // ---------- terre-plein central : deux murets bas et bande de terre envahie d'herbes ----------
  median(ctx) {
    const { rows } = ctx, w = this.w, V = this.view, mh = (r) => w.medianHalf(r), c = shade(W1, .95), cd = shade(W1, .7);
    for (const sg of [1, -1]) {
      const prof = [[.31, 0, cd], [.24, .1, c], [.13, .3, c], [.1, .74, shade(W1, 1.12)], [-.1, .74, shade(W1, 1.12)], [-.12, .1, cd]];
      for (let k = 0; k < prof.length - 1; k++) { const a = prof[k], b = prof[k + 1]; band(V.dba, rows, (r) => [sg * (mh(r) + a[0]), r.h + a[1], a[2]], (r) => [sg * (mh(r) + b[0]), r.h + b[1], b[2]], c, 5, 2.4); }
    }
    band(V.terre, rows, (r) => (mh(r) > .3 ? [-(mh(r) - .1), r.h + .52] : null), (r) => (mh(r) > .3 ? [mh(r) - .1, r.h + .52] : null), W1, 3, 3);
    // séparateurs modulaires ébréchés (Porte de Gentilly) et TPC planté d'arbustes (Gentilly)
    for (const r of rows) if (r.s >= 6500 && r.s < 6850 && !r.cover) for (const o of [.6, 3.1]) for (const sg of [1, -1]) { const q = w.rowAt(r.s + o); boxAt(V.blanc, q, sg * (mh(r) + .16), r.h + .02, .34, .74, .1, [.06, .055, .05]); boxAt(V.blanc, w.rowAt(r.s + o + 1.2), sg * (mh(r) + .27), r.h + .03, .1, .15, .5, [.04, .04, .04]); }
    if (!ctx.weeds) ctx.weeds = []; for (const r of rows) if (r.s >= 5900 && r.s < 6190) for (let k = 0; k < 2; k++) { const q = P(r, (ctx.rand2() - .5) * .5, r.h + .4); ctx.weeds.push([q[0] + r.tx * k * 2.5, q[1], q[2] + r.tz * k * 2.5, .7 + ctx.rand2() * .7, 1]); }
    // herbes folles
    if (!ctx.weeds) ctx.weeds = [];
    const rd = ctx.rand2; for (const r of rows) if (mh(r) > .4 && !r.cover) for (let k = 0; k < 5; k++) if (rd() < .62) { const q = P(r, (rd() - .5) * Math.min(2.2, mh(r) * 1.6), r.h + .46); ctx.weeds.push([q[0], q[1], q[2], .34 + rd() * rd() * .8]); }
  }

  // comble l'interstice chaussée / bretelle quand les deux sont au même niveau
  between(ctx) {
    const V = this.view, w = this.w;
    for (const slot of [0, 1]) band(V.rue, ctx.rows, (r) => { const q = r.ramps[slot]; return q && !q.parallel && q.g > .35 && Math.abs(q.hr - r.h) <= .62 ? [r.Em + q.ref + .3, r.h - .012] : null; }, (r) => { const q = r.ramps[slot]; return q && !q.parallel && q.g > .35 && Math.abs(q.hr - r.h) <= .62 ? [r.Em + q.gap - .3, q.hr - .012] : null; }, shade(W1, 1.1), 5, 5);
    void w;
  }

  // ---------- une rive complète, d'après le profil relevé ----------
  side(ctx, sd) {
    const { rows, B } = ctx, w = this.w, V = this.view, t = w.track, prof = sd > 0 ? profileR : profileL;
    const E = (r) => (sd > 0 ? r.R : r.Lft), H = (r) => (sd > 0 ? r.RH : r.LH), X = (v) => sd * v, key = sd > 0 ? '_pR' : '_pL';
    const pf = (r) => r[key] || (r[key] = prof(r.s));
    const trench = (r) => H(r) < -.35 || r.cover, via = (r) => r.viaduct && H(r) > 2, slope = (r) => trench(r) && !r.cover && !!pf(r).slope;
    // segments [r0, r1] homogènes (profil de la rangée amont) → pas de trou aux changements de parement
    const seg = (on, view, fa, fb, su, sv, ca = W1, cb = ca) => { for (let i = 0; i < rows.length - 1; i++) { const a = rows[i], b = rows[i + 1]; if (!on(a)) continue; const vw = typeof view === 'function' ? view(a) : view; if (!vw) continue; const b2 = b[key] === a[key] ? b : Object.assign(Object.create(b), { [key]: pf(a), cover: a.cover, viaduct: a.viaduct }); const q = [fa(a), fa(b2), fb(b2), fb(a)]; if (q.some((e) => !e)) continue; const p = q.map((e, k) => P(k === 0 || k === 3 ? a : b, X(e[0]), e[1])); const k0 = ca === COV ? (a.cover ? [.78, .66, .5] : W1) : ca, k1 = ca === COV ? k0 : cb; const d0 = Math.hypot(q[3][0] - q[0][0], q[3][1] - q[0][1]), d1 = Math.hypot(q[2][0] - q[1][0], q[2][1] - q[1][1]); const S = typeof su === 'function' ? su(a) : su, Sv = typeof sv === 'function' ? sv(a) : sv; vw.quad(vw.v(...p[0], a.s / S, 0, k0), vw.v(...p[1], b.s / S, 0, k0), vw.v(...p[2], b.s / S, d1 / Sv, k1), vw.v(...p[3], a.s / S, d0 / Sv, k1)); } };
    const c = W1, cd = shade(W1, .72), cl = shade(W1, 1.15);
    // rangée intermédiaire : profil de la rangée amont, position interpolée
    const lerpRow = (s) => { const i = clamp(Math.floor((s - rows[0].s) / 5), 0, rows.length - 2), a = rows[i], b = rows[i + 1], u = clamp((s - a.s) / ((b.s - a.s) || 5), 0, 1), o = Object.create(a); pf(a); for (const k of ['x', 'z', 'rx', 'rz', 'tx', 'tz', 'h', 'R', 'Lft', 'RH', 'LH']) o[k] = a[k] + (b[k] - a[k]) * u; o.s = s; return o; };
    // bordure + muret de rive (le talon reste à R + 0,55 : butée de conduite inchangée)
    const trot = (r) => pf(r).trot && !r.cover, mur = (r) => !via(r) && !trot(r), MH = (r) => pf(r).dba ?? .82;
    const blocs = (r) => pf(r).blocs;
    seg(trot, V.dba, (r) => [E(r) + .28, H(r) + .005], (r) => [E(r) + .31, H(r) + .17], 5, 2, cd, c); seg(trot, V.trottoir, (r) => [E(r) + .31, H(r) + .17], (r) => [E(r) + .56, H(r) + .18], 4, 4, cl); seg(trot, V.trottoir, (r) => [E(r) + .56, H(r) + .18], (r) => [E(r) + 1.0, H(r) + .16], 4, 4, W1);
    // ouïes d'évacuation des vieux murets : une fente sombre tous les 6 m
    if (rows.some((r) => pf(r).ouie)) for (let s = Math.ceil(ctx.s0 / 6) * 6; s < ctx.s0 + ctx.len; s += 6) { const r = lerpRow(s); if (mur(r) && pf(r).ouie && !r.cover) { boxAt(V.blanc, r, X(E(r) + .66), H(r) + .10, .17, .15, .95, [.025, .022, .02]); boxAt(V.dba, r, X(E(r) + .45), H(r) + .11, .3, .03, .9, shade(W1, .5)); } }
    seg((r) => mur(r), V.dba, (r) => [E(r) + .28, H(r) + .005], (r) => [E(r) + .3, H(r) + .11], 5, 2, cd, c);
    seg((r) => mur(r), V.trottoir, (r) => [E(r) + .3, H(r) + .11], (r) => [E(r) + .6, H(r) + .13], 4, 4, cd);
    seg((r) => mur(r), V.dba, (r) => [E(r) + .55, H(r) + .1], (r) => [E(r) + .62, H(r) + .3], 5, 2.2, cd, c);
    seg((r) => mur(r), V.dba, (r) => [E(r) + .62, H(r) + .3], (r) => [E(r) + .72, H(r) + MH(r)], 5, 2.2, c, c);
    seg((r) => mur(r), V.dba, (r) => [E(r) + .72, H(r) + MH(r)], (r) => [E(r) + .96, H(r) + MH(r)], 5, 2.2, cl);
    seg((r) => mur(r), V.dba, (r) => [E(r) + .96, H(r) + MH(r)], (r) => [E(r) + .98, H(r)], 5, 2.2, cd);
    // blocs béton modulaires (joints et ouïes) : Porte de Gentilly
    for (const r of rows) if (mur(r) && blocs(r) && !r.cover) for (const o of [0, 2.5]) { const q = w.rowAt(r.s + o); boxAt(V.blanc, q, X(E(r) + .8), H(r), .56, MH(r) + .03, .09, [.08, .075, .07]); boxAt(V.blanc, w.rowAt(r.s + o + 1.2), X(E(r) + .62), H(r) + .02, .1, .16, .55, [.05, .05, .05]); }
    // --- murs de tranchée ---
    const wx = (r) => E(r) + 1.25 + (r.cover ? 0 : pf(r).gap || 0), base = (r) => H(r) + .12;
    const vert = (r) => trench(r) && !slope(r), topY = (r) => (r.cover ? r.h + 5.32 : pf(r).wh ? H(r) + pf(r).wh : Math.max(H(r) + 1.0, (pf(r).over || 0) + Math.min(0, H(r) + 1.6 > 0 ? 0 : 0)));
    seg((r) => vert(r) && !r.cover, (r) => V[pf(r).bed || 'trottoir'], (r) => [E(r) + .97, base(r) + ((pf(r).gap || 0) > .6 ? .35 : 0)], (r) => [wx(r), base(r) + ((pf(r).gap || 0) > .6 ? .45 : 0)], 4, 4);
    seg(vert, (r) => (r.cover ? V[pf(r).tun || 'lisse'] : V[pf(r).wall || 'lisse']), (r) => [wx(r), H(r)], (r) => [wx(r), topY(r)], (r) => pf(r).su || 6, (r) => pf(r).sv || 6, COV, COV);
    const open = (r) => vert(r) && !r.cover, back = (r) => Math.min(0, topY(r) - .02);
    // couronnement béton : débord + dessus
    const cr = (r) => pf(r).crown || 'dalle';
    seg((r) => open(r), V.dba, (r) => [wx(r) - .12, topY(r) - .3], (r) => [wx(r) - .12, topY(r) + .02], 5, 2.4, shade(W1, 1.05));
    seg((r) => open(r), V.dba, (r) => [wx(r) - .12, topY(r) - .3], (r) => [wx(r), topY(r) - .3], 5, 2.4, shade(W1, .4));
    seg((r) => open(r), V.dba, (r) => [wx(r) - .12, topY(r) + .02], (r) => [wx(r) + .42, topY(r) + .02], 5, 2.4, cl);
    seg((r) => open(r), V.dba, (r) => [wx(r) + .42, topY(r) + .02], (r) => [wx(r) + .42, Math.min(-.05, topY(r) - .1)], 5, 2.4, cd);
    seg((r) => open(r) && cr(r) === 'carres', V.carres, (r) => [wx(r) - .1, topY(r)], (r) => [wx(r) - .1, topY(r) + 1.45], 5.6, 1.45);
    seg((r) => open(r) && cr(r) === 'carres', V.dba, (r) => [wx(r) - .1, topY(r) + 1.45], (r) => [wx(r) + .3, topY(r) + 1.45], 5, 2.4, cl);
    seg((r) => open(r) && cr(r) === 'carres', V.dba, (r) => [wx(r) + .3, topY(r) + 1.45], (r) => [wx(r) + .3, topY(r)], 5, 2.4, cd);
    seg((r) => open(r) && cr(r) === 'solide', (r) => V[pf(r).wall], (r) => [wx(r) + .02, topY(r)], (r) => [wx(r) + .02, topY(r) + .95], 6, 6);
    seg((r) => open(r) && cr(r) === 'solide', V.dba, (r) => [wx(r) - .06, topY(r) + .95], (r) => [wx(r) + .42, topY(r) + 1.0], 5, 2.4, cl);
    seg((r) => open(r) && cr(r) === 'solide', V.dba, (r) => [wx(r) + .42, topY(r) + 1.0], (r) => [wx(r) + .42, topY(r)], 5, 2.4, cd);
    // écran ou clôture posés au-dessus du mur (panneaux béton, bardage ocre)
    seg((r) => open(r) && pf(r).tier, (r) => V[pf(r).tier[0]], (r) => [wx(r) + (pf(r).tier[2] || .3), topY(r)], (r) => [wx(r) + (pf(r).tier[2] || .3), topY(r) + pf(r).tier[1]], (r) => pf(r).tier[3] || 6, (r) => pf(r).tier[1], shade(W1, .95));
    seg((r) => open(r) && pf(r).tier, V.dba, (r) => [wx(r) + (pf(r).tier[2] || .3) - .08, topY(r) + pf(r).tier[1]], (r) => [wx(r) + (pf(r).tier[2] || .3) + .2, topY(r) + pf(r).tier[1]], 5, 2.4, cl);
    // conduite incendie rouge fixée au mur (Passy)
    for (let i = 0; i < rows.length - 1; i++) { const r = rows[i], n = rows[i + 1]; if (!open(r) || !pf(r).pipe) continue; for (const [y, d, k] of [[1.95, .17, 0xa8302a], [1.55, .06, 0x9a9c98], [1.42, .06, 0x8b8d89]]) w.tube(B.metal, P(r, X(wx(r) - .2), H(r) + y), P(n, X(wx(n) - .2), H(n) + y), d, rgb(k)); boxAt(B.metal, r, X(wx(r) - .12), H(r) + 1.3, .2, .78, .08, rgb(0x7d807c)); if (Math.round(r.s) % 15 === 0) for (const x of [-.09, .09]) boxAt(B.metal, w.rowAt(r.s + 1 + x), X(wx(r) - .07), H(r) + 1.9, .05, topY(r) - H(r) - 2.3, .05, rgb(0x9a9c98)); }
    const ivy = (r) => pf(r).ivy && (((Math.floor(r.s / 15) * 2654435761) >>> 0) % 10) > 3;
    // lierre retombant
    seg((r) => open(r) && ivy(r), V.lierre, (r) => [wx(r) - .2, topY(r) - pf(r).ivy * (.25 + 1.1 * Math.sin(r.s * .37) ** 2 * Math.abs(Math.sin(r.s * .11)))], (r) => [wx(r) - .24, topY(r) + (pf(r).tier ? pf(r).tier[1] * (.45 + .4 * Math.sin(r.s * .53) ** 2) : .25)], 2.6, 2.6, [.86, .78, .7]);
    seg((r) => open(r) && ivy(r) && pf(r).tier, V.lierre, (r) => [wx(r) - .24, topY(r) + pf(r).tier[1] * (.45 + .4 * Math.sin(r.s * .53) ** 2)], (r) => [wx(r) + .5, topY(r) + pf(r).tier[1] * (.55 + .6 * Math.sin(r.s * .53) ** 2)], 2.6, 2.6, [.86, .78, .7]);
    // --- talus ---
    const foot = (r) => pf(r).foot || 0, fo = (r) => pf(r).fo || 1.45, sx = (r) => E(r) + (foot(r) ? fo(r) + .05 : 1.0), sy = (r) => H(r) + (foot(r) || MH(r) - .1), run = (r) => Math.max(2.2, (-sy(r)) * (pf(r).slope.k || 1.7)), sTop = (r) => sx(r) + run(r);
    seg((r) => slope(r) && foot(r), (r) => V[pf(r).footW || 'lisse'], (r) => [E(r) + fo(r), H(r)], (r) => [E(r) + fo(r), H(r) + foot(r)], 6, 6);
    seg((r) => slope(r) && pf(r).fo, (r) => V[pf(r).sol || 'herbe'], (r) => [E(r) + .97, H(r) + MH(r) - .3], (r) => [E(r) + fo(r), H(r) + .35], 5, 5);
    seg((r) => slope(r) && foot(r), V.dba, (r) => [E(r) + fo(r) - .07, H(r) + foot(r)], (r) => [E(r) + fo(r) + .35, H(r) + foot(r) + .03], 5, 2.4, cl);
    seg(slope, (r) => V[pf(r).slope.s || 'herbe'], (r) => [sx(r), sy(r)], (r) => [sx(r) + run(r) * .5, sy(r) * .42], 7, 7, W1);
    seg(slope, (r) => V[pf(r).slope.s || 'herbe'], (r) => [sx(r) + run(r) * .5, sy(r) * .42], (r) => [sTop(r), .02], 7, 7, W1);
    seg((r) => slope(r) && pf(r).back, (r) => V[pf(r).back[0]], (r) => [sTop(r) - .4, -.9], (r) => [sTop(r) - .4, pf(r).back[1]], 6, 6);
    seg((r) => slope(r) && pf(r).back, V.dba, (r) => [sTop(r) - .46, pf(r).back[1]], (r) => [sTop(r), pf(r).back[1]], 5, 2.4, cl);
    // v39 : balustrade basse à claustra devant une contre-allée ou un talus (Vincennes, Porte Dorée)
    seg((r) => trench(r) && !r.cover && pf(r).fb, (r) => V[pf(r).fb[2]], (r) => [E(r) + pf(r).fb[0], H(r)], (r) => [E(r) + pf(r).fb[0], H(r) + pf(r).fb[1]], 6, 6, shade(W1, .85));
    for (const r of rows) if (trench(r) && !r.cover && pf(r).fb && r !== rows[rows.length - 1]) this.balus(r, w.rowAt(r.s + 2.5), (q) => X(E(q) + pf(r).fb[0] + .2), H(r) + pf(r).fb[1]);
    // extrémités d'un talus (contre un mur ou une couverture) : tympan maçonné, jamais de jour sous le terrain
    for (let i = 0; i < rows.length - 1; i++) {
      const a = rows[i], b = rows[i + 1], sa = slope(a), sb = slope(b);
      if (sa === sb) { // décrochement d'un mur de tranchée (retrait différent) : retour d'équerre
        if (sa || a.s < 17000 || !open(a) || !open(b)) continue; const k = Object.assign(Object.create(b), { [key]: pf(a) }), x0 = wx(k), x1 = wx(b); if (Math.abs(x0 - x1) < .6) continue;
        const q = [[x0, H(b)], [x1, H(b)], [x1, topY(b)], [x0, topY(b)]].map(([x, y]) => P(b, X(x), y)), vw = V[pf(a).wall || 'lisse'] || V.lisse, L = Math.abs(x1 - x0) / 6, T2 = (topY(b) - H(b)) / 6; vw.quad(vw.v(...q[0], 0, 0, W1), vw.v(...q[1], L, 0, W1), vw.v(...q[2], L, T2, W1), vw.v(...q[3], 0, T2, W1)); continue;
      }
      const k = sa ? Object.assign(Object.create(b), { [key]: pf(a), cover: false }) : b, H0 = H(k) - .3, q = [[E(k) + .9, H0], [sTop(k) + .6, H0], [sTop(k) + .6, .02], [E(k) + .9, .02]].map(([x, y]) => P(b, X(x), y)), vw = V[pf(sa ? b : a).wall || 'lisse'] || V.lisse, L = (sTop(k) - E(k)) / 6;
      vw.quad(vw.v(...q[0], 0, 0, W1), vw.v(...q[1], L, 0, W1), vw.v(...q[2], L, -H0 / 6, W1), vw.v(...q[3], 0, -H0 / 6, W1));
    }
    // --- hors tranchée : muret / contre-allée ---
    const flat = (r) => !trench(r) && !via(r), ext = (r) => pf(r).ext;
    seg((r) => flat(r) && ext(r), V.rue, (r) => [E(r) + .98, H(r) + .02], (r) => [E(r) + ext(r)[0], H(r) + .02], 5, 5, shade(W1, 1.25));
    seg((r) => flat(r) && ext(r), V.blanc, (r) => [E(r) + ext(r)[0] - .55, H(r) + .035], (r) => [E(r) + ext(r)[0] - .4, H(r) + .035], 5, 5, [.75, .75, .72]);
    seg((r) => flat(r) && ext(r), (r) => V[ext(r)[1]], (r) => [E(r) + ext(r)[0], H(r)], (r) => [E(r) + ext(r)[0], H(r) + ext(r)[2]], 6, 6);
    seg((r) => flat(r) && ext(r), V.dba, (r) => [E(r) + ext(r)[0] - .04, H(r) + ext(r)[2]], (r) => [E(r) + ext(r)[0] + .4, H(r) + ext(r)[2]], 5, 2.4, cl);
    seg((r) => flat(r) && pf(r).muret, (r) => V[pf(r).muret[0]], (r) => [E(r) + pf(r).muret[2], H(r)], (r) => [E(r) + pf(r).muret[2], H(r) + pf(r).muret[1]], (r) => pf(r).muret[3] || 6, (r) => pf(r).muret[4] || 6);
    seg((r) => flat(r) && pf(r).muret, V.dba, (r) => [E(r) + pf(r).muret[2] - .05, H(r) + pf(r).muret[1]], (r) => [E(r) + pf(r).muret[2] + .4, H(r) + pf(r).muret[1]], 5, 2.4, cl);
    seg((r) => flat(r) && pf(r).muret2, (r) => V[pf(r).muret2[0]], (r) => [E(r) + pf(r).muret2[2], H(r)], (r) => [E(r) + pf(r).muret2[2], H(r) + pf(r).muret2[1]], (r) => pf(r).muret2[3] || 6, (r) => pf(r).muret2[4] || 6);
    seg((r) => flat(r) && pf(r).muret2, V.dba, (r) => [E(r) + pf(r).muret2[2] - .05, H(r) + pf(r).muret2[1]], (r) => [E(r) + pf(r).muret2[2] + .4, H(r) + pf(r).muret2[1]], 5, 2.4, cl);
    // --- viaducs : longrine béton brune + lisses métalliques vert pâle ou garde-corps à barreaux ---
    const px = (r) => E(r) + .6;
    seg(via, V.dba, (r) => [E(r) + .25, H(r) + .005], (r) => [E(r) + .3, H(r) + .13], 5, 2, cd, c);
    seg(via, V.dba, (r) => [E(r) + .3, H(r) + .13], (r) => [px(r), H(r) + .15], 5, 2, c);
    seg(via, V.dba, (r) => [px(r), H(r) + .15], (r) => [px(r) + .04, H(r) + .72], 5, 2.4, c); seg(via, V.dba, (r) => [px(r) + .04, H(r) + .72], (r) => [px(r) + .45, H(r) + .74], 5, 2.4, cl);
    seg(via, V.lisse, (r) => [px(r) + .45, H(r) + .74], (r) => [px(r) + .45, H(r) - 1.7], 6, 6);
    // écran antibruit posé sur la longrine (Saint-Ouen)
    const scr = (r) => via(r) && pf(r).scr, sx1 = (r) => px(r) + .22;
    seg(scr, (r) => V[pf(r).scr[0]], (r) => [sx1(r), H(r) + .74], (r) => [sx1(r) + .12, H(r) + .74 + pf(r).scr[1]], (r) => (({ acoustique: 12, mosaique: 13, cadres: 12, fresque: 15, ecranVerre: 12, pannTag: 12, tole: 14 })[pf(r).scr[0]] || 8), (r) => pf(r).scr[1]);
    seg(scr, V.dba, (r) => [sx1(r), H(r) + .74 + pf(r).scr[1]], (r) => [sx1(r) + .3, H(r) + .74 + pf(r).scr[1]], 5, 2.4, cl);
    seg(scr, V.lisse, (r) => [sx1(r) + .3, H(r) + .74 + pf(r).scr[1]], (r) => [sx1(r) + .3, H(r) + .7], 6, 6, cd);
    for (const r of rows) if (scr(r) && pf(r).scr[0] === 'mosaique') for (const o of [0, 2.5]) { const q = w.rowAt(r.s + o), g = P(q, X(sx1(r) + .1), 0); cylinder(B.metal, g[0], H(r) + .74, g[2], .21, .21, pf(r).scr[1] + .28, 7, rgb(0x9b8f7c)); }   // pilastres ronds
    // trottoir de la ville en encorbellement au-dessus de la voie de droite (Champerret)
    const cq = (r) => open(r) && pf(r).casq, ci = (r) => wx(r) - pf(r).casq;
    seg(cq, V.plafond, (r) => [wx(r) + .1, -1.15], (r) => [ci(r), -.85], 8, 8, shade(W1, 1.9)); seg(cq, V.dba, (r) => [ci(r), -.85], (r) => [ci(r), .5], 5, 2.4, shade(W1, 1.05)); seg(cq, V.dba, (r) => [ci(r), .5], (r) => [ci(r) + .4, .5], 5, 2.4, cl); seg(cq, V.trottoir, (r) => [ci(r) + .4, .06], (r) => [wx(r) + .5, .06], 6, 6, cd); seg(cq, V.dba, (r) => [ci(r) + .4, .5], (r) => [ci(r) + .4, .05], 5, 2.4, cd);
    // garde-corps : lisses (tubes) ou barreaudage
    const railG = rgb(0x9fae8c), railB = rgb(0xb5b294), railF = rgb(rows[0].s >= 5700 && rows[0].s < 6200 ? 0x17191a : 0x3f6b52);
    const lisses = (r, a, y, n, col) => { const i = rows.indexOf(r), q = rows[i + 1]; if (!q) return; for (let k = 0; k < n; k++) w.tube(B.metal, P(r, X(a(r) + (k === n - 1 ? 0 : -.06)), y(r) + .22 + k * .3), P(q, X(a(q) + (k === n - 1 ? 0 : -.06)), y(q) + .22 + k * .3), k === n - 1 ? .11 : .085, col); boxAt(B.metal, r, X(a(r) + .06), y(r), .07, .28 + (n - 1) * .3, .1, col); };
    for (const r of rows) {
      if (flat(r) && pf(r).rail === 'lisses') lisses(r, (q) => E(q) + .85, (q) => H(q) + MH(q), 3, railG);
      if (via(r) && !pf(r).scr && (pf(r).rail || 'lisses') === 'lisses') lisses(r, (q) => px(q) + .25, (q) => H(q) + .74, 3, pf(r).col ? rgb(pf(r).col) : railG);
      if (open(r) && cr(r) === 'lisses') lisses(r, (q) => wx(q) + .15, topY, 3, railB);
      if (open(r) && cr(r) === 'balus') this.balus(r, w.rowAt(r.s + 2.5), (q) => X(wx(r) + .12), topY(r));
      if (flat(r) && pf(r).balus) this.balus(r, w.rowAt(r.s + 2.5), () => X(E(r) + pf(r).balus), H(r) + .1);
      if (open(r) && cr(r) === 'solide' && Math.round(r.s) % 10 === 0) boxAt(V.dba, r, X(wx(r) + .16), topY(r) - .1, .62, 1.3, .9, cl, 4);
    }
    const bars = (on, x, y, col, h = 1.05) => w.railBand(B.bars, rows, on, (r) => X(x(r)), y, h, col, 2);
    for (const [on, c] of [[(r) => r.s < 1700, 0x8fbdb4], [(r) => r.s >= 1700 && r.s < 2000, 0x74b083], [(r) => r.s >= 2000 && r.s < 24190, 0x86a88f], [(r) => r.s >= 24190, 0xc2dcb4]]) bars((r) => via(r) && pf(r).rail === 'bars' && on(r), (r) => px(r) + .25, (r) => H(r) + .74, rgb(c)); for (const bc of new Set(rows.map((r) => pf(r).bc || 0x86a88f))) bars((r) => open(r) && cr(r) === 'bars' && !pf(r).casq && (pf(r).bc || 0x86a88f) === bc, (r) => wx(r) + .15, topY, rgb(bc));
    bars(cq, (r) => ci(r) + .2, () => .5, rgb(0x86a88f)); bars((r) => mur(r) && !r.cover && pf(r).rbar, (r) => E(r) + .84, (r) => H(r) + MH(r), rgb(0xa8a08c), .95);
    bars((r) => flat(r) && ext(r) && ext(r)[3], (r) => E(r) + ext(r)[0] + .8, (r) => H(r) + .3, rgb(0x15181a), 2.0); bars((r) => slope(r) && pf(r).back === undefined && pf(r).topRail, (r) => sTop(r) - .2, () => 0, rgb(0x7fa38b), 1.1);
    for (const [on, x, y, h] of [[(r) => slope(r) && pf(r).fence, (r) => E(r) + fo(r) + .17, (r) => H(r) + foot(r), 1.05], [(r) => open(r) && pf(r).topF, (r) => wx(r) + .2, topY, 1.15], [(r) => flat(r) && pf(r).fence, (r) => E(r) + 1.6, (r) => H(r) + .1, 1.8], [(r) => via(r) && pf(r).fence, (r) => px(r) + .5, (r) => H(r) + .74, 1.7]]) { w.railBand(B.chain, rows, on, (r) => X(x(r)), y, h, railF, 2.2); for (const r of rows) if (on(r) && Math.round(r.s) % 5 === 0) boxAt(B.metal, r, X(x(r)), y(r), .06, h + .06, .06, railF); }
    // paroi de fond sous le terrain
    seg((r) => r.h < -.8 && !slope(r), V.lisse, (r) => [wx(r) + .5, Math.min(r.h, H(r)) - .3], (r) => [wx(r) + .5, -.04], 6, 6, cd);
    // naissance / fin d'une bretelle : le bord extérieur saute de plusieurs mètres → tympan maçonné + sol, jamais de jour
    for (let i = 0; i < rows.length - 1; i++) {
      const a = rows[i], b = rows[i + 1]; if (Math.abs(E(a) - E(b)) < 2.5 || a.cover || b.cover) continue;
      if (sd > 0) { const la = a.ramps[a.ramps.length - 1], lb = b.ramps[b.ramps.length - 1]; if (la && lb && la.r === lb.r) continue; }   // v53 : même bretelle, simple courbe serrée → rien à fermer
      const e0 = Math.min(E(a), E(b)) + .3, e1 = Math.max(E(a), E(b)) + 1.6, lo = Math.min(H(a), H(b), a.h, b.h) - .35, hi = Math.max(H(a), H(b)) + .02, vw = V[pf(a).wall || 'lisse'] || V.lisse, q = (r, x, y) => P(r, X(x), y);
      for (const r of [a, b]) if (hi - lo > .5) { const p = [q(r, e0, lo), q(r, e1, lo), q(r, e1, hi), q(r, e0, hi)]; vw.quad(vw.v(...p[0], 0, 0, W1), vw.v(...p[1], (e1 - e0) / 6, 0, W1), vw.v(...p[2], (e1 - e0) / 6, (hi - lo) / 6, W1), vw.v(...p[3], 0, (hi - lo) / 6, W1)); }
      const w2 = V.rue; for (const y of hi - lo > .5 ? [lo + .3, hi] : [lo + .3]) w2.quad(w2.v(...q(a, e0, y), 0, 0, W1), w2.v(...q(a, e1, y), (e1 - e0) / 5, 0, W1), w2.v(...q(b, e1, y), (e1 - e0) / 5, 1, W1), w2.v(...q(b, e0, y), 0, 1, W1));
    }
    if (!ctx.weeds) ctx.weeds = []; if (!ctx.vine) ctx.vine = [];
    { const rd = ctx.rand3 || (ctx.rand3 = rng(5100 + ctx.idx)), W = ctx.weeds, at = (r, la, y, h, g) => { const p = P(r, X(la), y); W.push([p[0], p[1], p[2], h, g]); };
      for (const r0 of rows) { if (r0 === rows[rows.length - 1] || r0.cover) continue; const f = pf(r0), n0 = rows[rows.indexOf(r0) + 1], r = lerpRow(r0.s + rd() * 4.9); if (n0.cover || Math.abs(E(n0) - E(r0)) > 1.5) continue;
        if (via(r0)) continue;
        if (open(r0)) { const g = f.gap || 0; if (rd() < .62) at(r, E(r0) + (trot(r0) ? .75 : 1.0) + rd() * Math.max(.2, g), H(r) + (g > .6 ? .4 : .14), .22 + rd() * rd() * .75); if (g > 1.8 || (g > .9 && rd() < .4)) for (let k = 0; k < (g > 1.8 ? 2 : 1); k++) if (rd() < (f.bed === 'sousbois' ? .8 : .42)) at(r, E(r0) + 1.3 + rd() * (g - .5), H(r) + .35, .7 + rd() * 1.5, 1); }
        else if (slope(r0)) { const n = f.bush ?? (f.slope.s === 'sousbois' ? 2.2 : f.slope.s === 'terre' ? .9 : 1.1), R2 = run(r0); for (let k = 0; k < n; k++) if (k + 1 <= n || rd() < n - k) { const u = .06 + rd() * .9, y = u < .5 ? sy(r) + (sy(r) * .42 - sy(r)) * u * 2 : sy(r) * .42 * (1 - (u - .5) * 2); at(r, sx(r0) + R2 * u, y - .1, .7 + rd() * rd() * 2.4, 1); } for (let k = 0; k < (f.slope.s === 'herbe' ? 9 : 4); k++) { const u = rd() ** 1.3 * .95, y = u < .5 ? sy(r) + (sy(r) * .42 - sy(r)) * u * 2 : sy(r) * .42 * (1 - (u - .5) * 2); at(r, sx(r0) + .1 + R2 * u, y - .03, .3 + rd() * .6); } if (f.fo) for (let k = 0; k < 6; k++) at(r, E(r0) + 1.1 + rd() * (f.fo - 1.3), H(r) + .4, .25 + rd() * .45); }
        else if (flat(r0) && !ext(r0)) { const lim = f.muret ? f.muret[2] - .4 : 5, gy = Math.min(H(r), .02) > -.1 ? 0 : 0; if (lim > .9) for (let k = 0; k < 2; k++) at(r, E(r0) + 1.05 + rd() * Math.min(1.2, lim - .9), H(r) + gy, .25 + rd() * .6); if (lim > 1.5 && (f.sol === 'sousbois' || f.sol === 'herbe') && rd() < (f.sol === 'sousbois' ? .85 : .35)) at(r, E(r0) + 1.6 + rd() * (lim - 1.4), H(r) * .9, .8 + rd() * 1.8, 1); }
        if (open(r0) && (f.wall === 'lierre' || ivy(r0))) { const full = f.wall === 'lierre', T0 = topY(r) + (f.tier && !full ? f.tier[1] : 0), hh = full ? T0 - H(r) : 1.6 + rd() * 1.6; for (let k = 0; k < (full ? 5 : 2); k++) { const q = lerpRow(r0.s + (k + rd()) * (full ? .98 : 2.4)), p = P(q, X(wx(r0) - .16 - rd() * .22), T0 + .15 + (full ? rd() * .9 : rd() * .25)); ctx.vine.push([p[0], p[1], p[2], Math.atan2(-q.rx * sd, -q.rz * sd) + (rd() - .5) * .7, 2.1 + rd() * 1.4, hh * (.8 + rd() * .35)]); if (full) { const p2 = P(q, X(wx(r0) - .3 - rd() * .25), H(r) + 1.4 + rd() * 1.3); ctx.vine.push([p2[0], p2[1], p2[2], Math.atan2(-q.rx * sd, -q.rz * sd) + (rd() - .5) * .8, 2.0 + rd(), 1.6 + rd() * 1.2]); } } } } }
    // --- sol de la ville ---
    const lu = w.scenery.landuse, offs = [0, 2.2, 5, 9, 16, 28, 45, 70, 105, 150, 210, 290]; let prev = null, pk = null;
    const KL = { wood: 'sousbois', park: 'herbe', pitch: 'herbe', cemetery: 'gravier', rail: 'gravier', water: 'rue' };
    for (const r of rows) {
      let x0, y0; const f = pf(r);
      if (slope(r)) { x0 = sTop(r) - .1; y0 = .02; } else if (trench(r)) { x0 = wx(r) + .42; y0 = Math.min(0, topY(r)); } else if (via(r)) { x0 = 0; y0 = 0; } else { x0 = E(r) + (ext(r) ? ext(r)[0] + .3 : .98); y0 = H(r) > .1 ? H(r) : Math.min(H(r), .02); }
      const pt = offs.map((o, k) => { const la = X(x0 + o), y = k === 0 ? y0 : f.plat && H(r) > .1 && !via(r) ? H(r) * clamp(1 - (o - f.plat) / 16, 0, 1) : k === 1 && H(r) > .1 && !via(r) ? H(r) * .7 : k < 4 && H(r) > .1 && !via(r) ? H(r) * (1 - (o / 12)) : 0; const q = P(r, la, Math.max(0, y)); if (k === 0) q[1] = y0; const kind = lu.at(q[0], q[2]); let ln = KL[kind] || (f.sol && k < 5 ? f.sol : f.sol2 && k > 1 ? f.sol2 : k > 3 ? 'trottoir' : 'trottoir'); if (f.bois && k < 9) ln = k < 2 ? 'herbe' : 'sousbois'; if (kind === 'water') q[1] = -3.6; return [q, ln]; });
      if (prev) for (let k = 0; k < offs.length - 1; k++) { const vw = V[pt[k][1]], sc = vw === V.trottoir ? 7 : 8, u = (q) => vw.v(q[0], q[1], q[2], q[0] / sc, q[2] / sc, shade(W1, vw === V.trottoir ? .8 : 1)); vw.quad(u(prev[k][0]), u(prev[k + 1][0]), u(pt[k + 1][0]), u(pt[k][0])); }
      prev = pt;
    }
  }
  // balustrade à claustra béton (dés + potelets) sur 5 m
  balus(r, mid, lat, y) {
    const V = this.view.dba, la = lat(r), c1 = shade(W1, 1.08), cl = shade(W1, 1.22);
    boxAt(V, mid, la, y, .5, .26, 5.04, c1, 5); boxAt(V, mid, la, y + .80, .46, .24, 5.04, cl, 5);
    for (const o of [0, 2.5]) boxAt(V, this.w.rowAt(r.s + o), la, y + .1, .56, 1.0, .66, c1, 5);
    for (let k = 1; k < 13; k++) { const o = k * .385; if (Math.abs(o - 2.5) > .38) boxAt(V, this.w.rowAt(r.s + o), la, y + .26, .2, .55, .17, c1, 5); }
  }

  // v39 : potences béton sans panneau, séparateurs blanc et jaune, stock de séparateurs, escalier en hélice, portiques vus de dos
  props39(o, ctx) {
    const V = this.view, B = ctx.B, w = this.w, t = w.track, r = w.rowAt(o.s), cb = shade(W1, 1.15);
    if (o.k === 'potence') { const E = (o.sd > 0 ? w.ramps.outerEdge(o.s, r.h) : t.mainEdgeAt(o.s)) + o.d, sd = o.sd; boxAt(V.pignon, r, sd * E, r.h, .85, 3.4, .62, cb, 6); boxAt(V.pignon, r, sd * (E - .06), r.h + 3.4, .7, 3.5, .6, cb, 6); boxAt(V.pignon, r, sd * (E - 2.6), r.h + 6.3, 5.6, .55, .55, cb, 6); for (const x of [3.6, 4.9]) boxAt(B.metal, r, sd * (E - x), r.h + 6.1, .16, 1.15, .16, rgb(0x8d8a80)); return; }
    if (o.k === 'blocs') { for (let i = 0; i < o.n; i++) { const q = w.rowAt(o.s + i * 2.15), a = w.ramps.outerEdge(q.s, q.h) + 1.7; boxAt(V.blanc, q, a, q.h + .1, .55, .3, 2.0, [.92, .68, .12], 8); boxAt(V.blanc, q, a, q.h + .4, .42, .55, 2.0, [.92, .92, .9], 8); } return; }
    if (o.k === 'dos') { const E = t.mainEdgeAt(o.s) + 1.25, y = r.h + 6.35; boxAt(V.pignon, r, -E, r.h, .55, 7.0, .5, cb, 6); boxAt(V.pignon, r, 0, r.h, .5, 7.0, .5, cb, 6); boxAt(V.pignon, r, -E / 2, y, E + .5, .5, .5, cb, 6); for (const [x, wd, h] of o.p) { boxAt(V.blanc, w.rowAt(o.s - .45), x, y - .35, wd, h, .08, [.5, .52, .52], 8); for (let k = 0; k <= 4; k++) boxAt(B.metal, w.rowAt(o.s - .55), x - wd / 2 + wd * k / 4, y - .35, .09, h, .1, rgb(0x6d7274)); } return; }
    if (o.k === 'hauban') { // pylône d'acier vert pâle dans l'axe, deux nappes de haubans de chaque côté (viaduc de Masséna)
      const c = rgb(0xb9cfc3), c2 = rgb(0x8fb3a2), y = r.h; for (let k = 0; k < 11; k++) boxAt(B.metal, r, 0, y + k * 3, 1.5 - k * .055, 3.02, 2.0 - k * .07, k % 2 ? c : shade(c, .965)); boxAt(B.metal, r, 0, y + 33, 1.05, .3, 1.35, c2);
      for (const [h, d] of [[30.5, 76], [20, 44]]) for (const e of [-1, 1]) { const m = w.rowAt(o.s + e * .9), q = w.rowAt(o.s + e * d); w.tube(B.metal, P(m, 0, y + h), P(q, 0, q.h + .7), .46, c2); boxAt(B.metal, m, 0, y + h - .6, 1.7, 1.2, .5, c); boxAt(B.metal, q, 0, q.h, .8, 1.3, 1.6, c); }
      return; }
    if (o.k === 'percee') { // tour de béton percée de trous irréguliers, entre les deux silos
      const g = P(r, o.la, 0), v = V.pignon, D = V.blanc, n = 8, R2 = 4.6, k1 = [.95, .94, .92], dk = [.07, .07, .08], A = (i, y, q = R2) => [g[0] + Math.cos(i / n * 6.2832) * q, y, g[2] + Math.sin(i / n * 6.2832) * q];
      for (let i = 0; i < n; i++) { v.quad(v.v(...A(i, 0), i * .6, 0, k1), v.v(...A(i + 1, 0), i * .6 + .6, 0, k1), v.v(...A(i + 1, o.h), i * .6 + .6, 7, k1), v.v(...A(i, o.h), i * .6, 7, k1)); for (let j = 0; j < 7; j++) { const f = Math.sin(i * 7.3 + j * 3.1) * .5 + .5; if (f < .3) continue; const y = 12 + j * 4.4 + f * 1.6, h = .9 + f * 1.5, a = .18 + f * .12, b = .84 - f * .16, F = (z, yy) => { const p = A(i, yy, R2 * 1.02), q = A(i + 1, yy, R2 * 1.02); return [p[0] + (q[0] - p[0]) * z, yy, p[2] + (q[2] - p[2]) * z]; }; D.quad(D.v(...F(a, y), 0, 0, dk), D.v(...F((a + b) / 2, y - h * .5), .5, 0, dk), D.v(...F(b, y + h * .4), 1, 1, dk), D.v(...F((a + b) / 2, y + h), 0, 1, dk)); } }
      return; }
    if (o.k === 'chem') { const [x, z] = o.p, c = [.8, .8, .78]; cylinderAt(V.blanc, [x, 0, z], 0, 2.9, 2.2, o.h, c); cylinderAt(V.blanc, [x, 0, z], o.h - 9, 2.32, 2.28, 3.2, [.7, .16, .13]); boxWorldAt(B.metal, x, o.h, z, 1.2, 1.4, 1.2, rgb(0x55595c)); return; }
    if (o.k === 'clocher') { // clocher de béton du Sacré-Cœur de Gentilly
      const q = { ...r, x: r.x + r.rx * o.la, z: r.z + r.rz * o.la }, v = V.beigeBrut, c = [1.02, .98, .9], n = 6; for (let k = 0; k < n; k++) boxAt(v, q, 0, k * 7, 8.4 - k * .28, 7.02, 8.4 - k * .28, shade(c, k % 2 ? 1 : .97), 8);
      for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const m = w.rowAt(o.s + b * 3.1), z = { ...m, x: m.x + m.rx * o.la, z: m.z + m.rz * o.la }; boxAt(v, z, a * 3.1, 42, 1.3, 9, 1.3, c, 8); boxAt(B.metal, z, a * 3.5, 48.5, 1.1, 4.6, 1.1, rgb(0x5d8a72)); }
      boxAt(v, q, 0, 42, 4.6, 9, 4.6, shade(c, .55), 8); for (let k = 0; k < 6; k++) boxAt(v, q, 0, 51 + k * 2.3, 6.2 - k * .95, 2.32, 6.2 - k * .95, c, 8); boxAt(B.metal, q, 0, 64.6, .35, 3.2, .35, rgb(0x6d7274)); return; }
    if (o.k === 'tete') { // tête du pont de l'avenue Daumesnil (la couverture commence au premier mètre de la boucle)
      const a = -(t.mainEdgeAt(o.s) + 2.4), b = w.ramps.outerEdge(o.s, r.h) + 2.5, m = (a + b) / 2, W = b - a, x0 = t.mainEdgeAt(o.s) + 1.1, q = (x, y) => P(r, x, y), v = V.pierre;
      boxAt(V.lisse, r, m, -1.45, W, 1.3, .5, shade(W1, 1.35), 6); boxAt(V.dba, r, m, -.15, W, .28, .8, shade(W1, 1.35), 5);
      for (let x = a + .3; x < b; x += .56) boxAt(V.dba, r, x, .13, Math.round((x - a) / .56) % 9 ? .24 : .56, .66, .26, shade(W1, 1.3), 5); boxAt(V.dba, r, m, .79, W, .2, .46, shade(W1, 1.4), 5);
      v.quad(v.v(...q(x0, r.h), 0, 0, W1), v.v(...q(b, r.h), (b - x0) / 7, 0, W1), v.v(...q(b, -1.4), (b - x0) / 7, (-1.4 - r.h) / 7, W1), v.v(...q(x0, -1.4), 0, (-1.4 - r.h) / 7, W1)); return; }
    if (o.k === 'helice') { const L = -(t.mainEdgeAt(o.s) + o.d), g = P(r, L, 0), c = rgb(0x5f6668), n = 34, H0 = r.h, dy = (6.7) / n; boxWorldAt(B.metal, g[0], H0, g[2], .22, 7.8, .22, c); let pv = null; for (let k = 0; k <= n; k++) { const a = k / 13 * 6.2832, y = H0 + k * dy, q = [g[0] + Math.cos(a) * 1.25, y, g[2] + Math.sin(a) * 1.25], h = [q[0], y + 1.05, q[2]]; w.tube(B.metal, [g[0], y, g[2]], q, .26, c); if (k % 2 === 0) w.tube(B.metal, q, h, .05, c); if (pv) { w.tube(B.metal, pv, h, .07, c); w.tube(B.metal, [pv[0], pv[1] - .5, pv[2]], [h[0], h[1] - .5, h[2]], .04, c); } pv = h; } return; }
  }
  // ---------- objets isolés relevés ----------
  props(ctx) {
    const V = this.view, B = ctx.B, w = this.w, t = w.track, gris = rgb(0x8d9291), rou = rgb(0xb5302a), blc = rgb(0xe4e4e0), s1 = ctx.s0 + ctx.len, inn = (o) => o.s >= ctx.s0 && o.s < s1;
    for (const o of REAL_PROPS) {
      if (o.k === 'voile') { // mur séparatif dans l'axe
        for (const r of ctx.rows) if (r.s >= o.s0 && r.s < o.s1 && r.s < s1 - 1) { if (!o.v) { boxAt(V.lisse, w.rowAt(r.s + 2.5), 0, r.h, .5, o.h, 5.02, shade(W1, 1.25), 6); continue; }
          // v34 : voile cannelé entre deux tubes, tête en pente, surmonté d'un écran de tôle beige aux abords des couvertures
          const b = w.rowAt(r.s + 5), hh = (s) => (o.h0 === undefined ? o.h : o.h0 + (o.h - o.h0) * (s - o.s0) / (o.s1 - o.s0)), ha = hh(r.s), hb = hh(r.s + 5), k = o.top ? 3.9 : 99, a1 = Math.min(ha, k), b1 = Math.min(hb, k), x = o.w / 2, t0 = r.s / 7, t1 = (r.s + 5) / 7;
          const Q = (v, la, y0a, y1a, y0b, y1b, u0, u1, f, c) => { const p = P(r, la, 0), q = P(b, la, 0); v.quad(v.v(p[0], r.h + y0a, p[2], u0, y0a / f, c), v.v(q[0], b.h + y0b, q[2], u1, y0b / f, c), v.v(q[0], b.h + y1b, q[2], u1, y1b / f, c), v.v(p[0], r.h + y1a, p[2], u0, y1a / f, c)); };
          const D = (v, x0, x1, ya, yb, c) => { const p = P(r, x0, 0), q = P(b, x0, 0), q2 = P(b, x1, 0), p2 = P(r, x1, 0); v.quad(v.v(p[0], r.h + ya, p[2], r.s / 5, 0, c), v.v(q[0], b.h + yb, q[2], r.s / 5 + 1, 0, c), v.v(q2[0], b.h + yb, q2[2], r.s / 5 + 1, .3, c), v.v(p2[0], r.h + ya, p2[2], r.s / 5, .3, c)); };
          for (const sg of [-1, 1]) { Q(V[o.v], sg * x, 0, a1, 0, b1, t0, t1, 6, shade(W1, 1.1)); if (o.top && (ha > k || hb > k)) Q(V.tole, sg * .16, a1, ha, b1, hb, r.s / 14, (r.s + 5) / 14, 5, [1.02, .88, .68]); if (!o.top && Math.round(r.s) % 15 === 0) boxAt(B.tlight, w.rowAt(r.s + 2.5), sg * (x + .12), r.h + 4.15, .2, .2, 1.5, W1); }
          D(V.dba, -x - .06, x + .06, a1, b1, shade(W1, 1.1)); if (o.top) D(V.dba, -.2, .2, ha, hb, shade(W1, .9)); }
        continue;
      }
      if (o.k === 'rampe') { // rampe de l'échangeur, à hauteur de la ville, qui rejoint le pont
        const at = (s) => { const u = clamp((s - o.s0) / (o.s1 - o.s0), 0, 1), r = w.rowAt(s), E = o.sd > 0 ? w.ramps.outerEdge(s, r.h) : t.mainEdgeAt(s); return [r, E + 1.4 + o.d0 + (o.d1 - o.d0) * smoothstep(0, 1, u)]; };
        for (let s = Math.max(o.s0, ctx.s0); s < Math.min(o.s1, s1); s += 5) { const [r, d] = at(s), [q, e] = at(Math.min(s + 5, o.s1)), sd = o.sd, W = 7.5, y0 = -1.0, y1 = .12, A = (x, y) => P(r, sd * (d + x), y), C = (x, y) => P(q, sd * (e + x), y), qd = (v, a, b, c, f, k) => v.quad(v.v(...a, s / 5, 0, k), v.v(...b, s / 5 + 1, 0, k), v.v(...c, s / 5 + 1, 1, k), v.v(...f, s / 5, 1, k));
          qd(V.plafond, A(0, y0), C(0, y0), C(W, y0), A(W, y0), shade(W1, 1.7)); qd(V.dba, A(0, y0), C(0, y0), C(0, .55), A(0, .55), W1); qd(V.dba, A(W, y0), C(W, y0), C(W, .55), A(W, .55), W1); qd(V.rue, A(0, y1), C(0, y1), C(W, y1), A(W, y1), W1); qd(V.dba, A(0, .55), C(0, .55), C(.35, .55), A(.35, .55), shade(W1, 1.15));
          for (const x of [.15, W - .15]) { const a = A(x, 0), b = C(x, 0); w.railQuad(B.bars, [a[0], a[2]], [b[0], b[2]], .55, .95, rgb(0xa8a08c), 2); }
          if (Math.round(s - o.s0) % 25 === 10) boxAt(V.lisse, r, sd * (d + W / 2), r.h - .5, 3.6, y0 - r.h + .5, .9, shade(W1, 1.1), 6); }
        continue;
      }
      if (o.k === 'cage') { // structure métallique d'escalier accolée à une façade
        if (!(o.s0 >= ctx.s0 && o.s0 < s1)) continue; const col = rgb(0x8e9092), n = Math.round(o.h / 3.4), m = 5;
        for (const s of [o.s0, o.s1]) { const r = w.rowAt(s); for (let i = 0; i <= m; i++) boxAt(B.metal, r, o.la0 + (o.la1 - o.la0) * i / m, 0, .22, o.h, .22, col); for (let k = 1; k <= n; k++) boxAt(B.metal, r, (o.la0 + o.la1) / 2, k * o.h / n, o.la1 - o.la0, .2, .2, col); }
        for (let i = 0; i <= m; i++) for (let k = 1; k <= n; k++) { const la = o.la0 + (o.la1 - o.la0) * i / m; w.tube(B.metal, P(w.rowAt(o.s0), la, k * o.h / n), P(w.rowAt(o.s1), la, k * o.h / n), .18, col); }
        continue;
      }
      if (o.k === 'voies') { // faisceau ferré du Nord, à la verticale sous le viaduc
        for (let s = Math.max(o.s0, Math.ceil(ctx.s0 / 6) * 6); s < Math.min(o.s1, s1); s += 6) { const r = w.rowAt(s), W = 330; boxAt(V.gravier, r, 0, .02, W, .12, 3.4, shade(W1, .62), 6); for (const e of [-.72, .72]) boxAt(B.metal, w.rowAt(s + e), 0, .14, W, .14, .08, rgb(0x6b5a4c)); }
        continue;
      }
      if (o.k === 'ecran') { // écran métallique entre la chaussée et la bretelle d'entrée
        for (let s = Math.max(o.s0, ctx.s0); s < Math.min(o.s1, s1); s += 5) { const r = w.rowAt(s), q = w.rowAt(Math.min(o.s1, s + 5)), lt = (c) => t.mainEdgeAt(c.s ?? s) + .68, a = lt(r), b = lt(q), y = r.h + .8, z = q.h + .8, v = V.lamesAcier;
          for (const e of [0, .22]) v.quad(v.v(...P(r, a + e, y), s / 14, 0, W1), v.v(...P(q, b + e, z), (s + 5) / 14, 0, W1), v.v(...P(q, b + e, z + o.h), (s + 5) / 14, 1, W1), v.v(...P(r, a + e, y + o.h), s / 14, 1, W1));
          boxAt(B.metal, r, a + .14, y, .26, o.h + .06, .24, rgb(0x6d7672)); }
        continue;
      }
      if (o.k === 'panneaux') { // v39 : écran de panneaux (béton, tôle, polycarbonate) entre poteaux métalliques, lierre retombant
        const v = V[o.v], y0 = o.y0 || 0, c = o.t || W1, Lt = (s) => { const q = w.rowAt(s); return [q, o.sd * ((o.sd > 0 ? w.ramps.outerEdge(s, q.h) : t.mainEdgeAt(s)) + o.d)]; };
        for (let s = Math.max(o.s0, ctx.s0); s < Math.min(o.s1, s1) - .5; s += 5) { const e = Math.min(s + 5, o.s1), [r, a] = Lt(s), [q, b] = Lt(e), Y = (z, u) => z.h + y0 + u, bk = o.sd * .16, u0 = s / o.su, u1 = e / o.su;
          const Q = (g, x0, x1, ya0, ya1, yb0, yb1, uu, k, col) => g.quad(g.v(...P(r, a + x0, Y(r, ya0)), uu[0], 0, col), g.v(...P(q, b + x0, Y(q, yb0)), uu[1], 0, col), g.v(...P(q, b + x1, Y(q, yb1)), uu[1], k, col), g.v(...P(r, a + x1, Y(r, ya1)), uu[0], k, col));
          Q(v, 0, 0, -.1, o.h, -.1, o.h, [u0, u1], o.v === 'coffre' ? o.h / 5 : 1, c); Q(v, bk, bk, -.1, o.h, -.1, o.h, [u0, u1], 1, shade(c, .7)); Q(V.dba, 0, bk, o.h, o.h, o.h, o.h, [0, 1], .1, shade(W1, 1.15));
          if (!o.np) for (const z of [s, s + 2.5]) if (z < o.s1) { const [m, n] = Lt(z); boxAt(B.metal, m, n - o.sd * .05, m.h + y0 - .1, .16, o.h + .25, .14, rgb(0xaeb3b3)); }
          if (o.tr) { // v40 : poutre treillis légère au-dessus des tôles (Gentilly)
            const c2 = rgb(0x7ea08e), M = (z, x, k) => P(z, x, z.h + y0 + k), am = (a + b) / 2, m = w.rowAt((s + e) / 2); for (const [x, k] of [[.15, o.h + .35], [.9, o.h + .35], [.5, o.h + .95]]) w.tube(B.metal, M(r, a + o.sd * x, k), M(q, b + o.sd * x, k), .1, c2); w.tube(B.metal, M(r, a + o.sd * .15, o.h + .35), M(m, am + o.sd * .5, o.h + .95), .07, c2); w.tube(B.metal, M(m, am + o.sd * .5, o.h + .95), M(q, b + o.sd * .15, o.h + .35), .07, c2);
            if (Math.round(s) % 20 === 0) boxAt(B.metal, r, a + o.sd * .35, r.h + y0 - .2, .42, o.h + 2.6, .42, rgb(0x8fa7b0)); }
          if (o.iv) { const f = (x) => Math.min(o.h, o.iv * (.35 + .9 * Math.abs(Math.sin(x * .23) * Math.sin(x * .071 + 1)))); Q(V.lierre, -o.sd * .07, -o.sd * .05, o.h - f(s), o.h + .22, o.h - f(e), o.h + .22, [s / 2.6, e / 2.6], o.iv / 2.6, [.92, .84, .72]); } }
        continue;
      }
      if (o.k === 'galerie') { // v40 : bretelle en encorbellement sur piles au-dessus de la contre-allée (Porte d'Italie)
        for (let s = Math.max(o.s0, ctx.s0); s < Math.min(o.s1, s1) - .5; s += 5) { const r = w.rowAt(s), q = w.rowAt(Math.min(s + 5, o.s1)), E = (z) => o.sd * (t.mainEdgeAt(z.s ?? s) + 1.5), a = E(r), b = E(q), dk = shade(W1, .45), cq = shade(W1, 1.1), Q = (g, x0, y0, x1, y1, c, k) => g.quad(g.v(...P(r, a + o.sd * x0, y0), s / 6, 0, c), g.v(...P(q, b + o.sd * x0, y0), (s + 5) / 6, 0, c), g.v(...P(q, b + o.sd * x1, y1), (s + 5) / 6, k, c), g.v(...P(r, a + o.sd * x1, y1), s / 6, k, c));
          Q(V.dba, 0, -1.5, 0, .75, cq, 1); Q(V.dba, 0, .75, .35, .75, shade(W1, 1.3), .15); Q(V.dba, .35, .75, .35, .1, cq, .3); Q(V.plafond, 0, -1.5, 6.2, -1.5, dk, 1); Q(V.rue, .35, .1, 6.2, .1, W1, 1.2);
          if (Math.round(s - o.s0) % 10 === 0) { boxAt(V.lisse, r, a + o.sd * .55, r.h, .9, -1.5 - r.h, .75, cq, 6); boxAt(V.dba, r, a + o.sd * 3.1, -2.05, 6, .55, .5, shade(W1, .7), 5); } }
        continue;
      }
      if (o.k === 'stock') { // séparateurs béton et glissières entreposés sur la contre-allée
        for (let s = Math.max(o.s0, ctx.s0); s < Math.min(o.s1, s1); s += 6) { const q = w.rowAt(s), k = Math.round(s) % 4, a = -(t.mainEdgeAt(s) + 6.6), y = q.h + .45, n = [3, 1, 4, 2][k]; for (let i = 0; i < n; i++) boxAt(V.blanc, q, a - (i % 2) * .2, y + i * .52, 1.1, .5, 3.6, k === 1 ? [.3, .45, .7] : [.62 + (i % 3) * .09, .62 + (i % 3) * .09, .6 + (i % 3) * .08], 8); }
        continue;
      }
      if (!inn(o)) continue;
      if (o.k === 'potence' || o.k === 'blocs' || o.k === 'helice' || o.k === 'dos' || o.k === 'tete' || o.k === 'hauban' || o.k === 'percee' || o.k === 'chem' || o.k === 'clocher') { this.props39(o, ctx, s1); continue; }
      const r = w.rowAt(o.s), la = o.la, g = o.la == null ? null : P(r, la, 0);
      if (o.k === 'passe') { // passerelle technique métallique au-dessus de la chaussée extérieure
        const E = t.mainEdgeAt(o.s), c = rgb(0xb9bdbb), y = r.h + 5.3; for (const x of [-.4, -(E + 1.5)]) boxAt(B.metal, r, x, r.h, .4, 5.4, .4, c);
        for (const e of [-.7, .7]) { const q = w.rowAt(o.s + e); for (const yy of [0, 1.15]) boxAt(B.metal, q, -(E + 2) / 2, y + yy, E + 2.4, .12, .12, c); for (let x = .4; x < E + 1; x += 1.5) boxAt(B.metal, q, -x, y, .08, 1.15, .08, c); } boxAt(B.metal, r, -(E + 2) / 2, y, E + 2.4, .08, 1.4, rgb(0x8f9493)); for (let x = 2; x < E; x += 2.4) boxAt(B.metal, r, -x, y + 1.3, .5, .4, .4, rgb(0x33373a));
        continue;
      }
      if (o.k === 'station') { // station-service de la chaussée extérieure : auvent blanc à liseré rouge, boutique, îlots
        const y = r.h, C = (o.la0 + o.la1) / 2, W = Math.abs(o.la1 - o.la0), rg = rgb(0xc8232c), bl = rgb(0xf0efea), L = o.s1 - o.s0;
        boxAt(V.rue, r, C - 2, Math.min(-.02, y), W + 16, .06, L + 24, W1, 5);
        boxAt(V.blanc, r, C, y + 4.7, W, .75, L * .72, [.93, .92, .88], 8); boxAt(V.blanc, r, C, y + 4.95, W + .16, .36, L * .72 + .16, [.72, .08, .09], 8); boxAt(V.blanc, r, C, y + 4.66, W - .6, .05, L * .72 - .6, [.8, .8, .78], 8);
        for (let e = -L * .3; e <= L * .3; e += 11) { const q = w.rowAt(o.s + e); for (const x of [o.la0 - 3.4, o.la1 + 3.4]) boxAt(B.metal, q, x, y, .36, 4.8, .36, rg); boxAt(V.blanc, q, C, y, 1.1, .16, 6.4, [.6, .6, .58], 5); for (const z of [-1.7, 1.7]) { const g2 = w.rowAt(o.s + e + z); boxAt(B.metal, g2, C, y + .16, .62, 1.75, 1.05, bl); boxAt(B.metal, g2, C, y + 1.5, .66, .42, 1.09, rg); boxAt(V.blanc, g2, C, y + .95, .66, .36, .7, [.05, .06, .07]); } }
        const k = w.rowAt(o.s + L * .5); boxAt(V.blanc, k, C, y, W * .72, 4.1, 15, [.78, .72, .62], 8); boxAt(V.blanc, k, C, y + 4.1, W * .76, .5, 15.6, [.72, .08, .09], 8); boxAt(V.vitreSombre, k, C + W * .36 + .05, y + .4, .1, 2.6, 9, W1, 7);
        const m = w.rowAt(o.s + L * .5 + 17); boxAt(V.blanc, m, o.la0 + 3.5, y, .35, 6.6, 1.9, [.1, .28, .55], 8); boxAt(V.blanc, m, o.la0 + 3.5, y + 5.2, .4, 1.1, 1.95, [.85, .85, .83], 8);
        continue;
      }
      if (o.k === 'passeV') { // passerelle du Millénaire : tablier légèrement arqué, habillage de lames d'acier patiné
        const a = -56, b = 34, yb = r.h + 5.75, Y = (x) => yb + 1.7 * (1 - ((x + 12) / 45) ** 2), c = [.2, .165, .14], d = [.3, .25, .21];
        for (let x = a; x < b; x += 2.5) { const x1 = Math.min(b, x + 2.5), ya = Y(x), y1 = Y(x1); for (const [e0, e1, h0, h1, k] of [[-1.9, 1.9, 0, 0, .55], [-1.9, 1.9, .5, .5, 1], [-1.9, -2.5, 0, .55, .9], [1.9, 2.5, 0, .55, .9]]) { const A = (u, e, h) => P(w.rowAt(o.s + e), u, h), v = V.lisse, q = [A(x, e0, ya + h0), A(x1, e0, y1 + h0), A(x1, e1, y1 + h1), A(x, e1, ya + h1)]; v.quad(...q.map((g2, i) => v.v(...g2, i % 3 ? .4 : 0, i > 1 ? .4 : 0, d.map((n) => n * k)))); }
          for (const e of [-2.5, 2.5]) { w.tube(B.metal, P(w.rowAt(o.s + e), x, ya + .55), P(w.rowAt(o.s + e), x1, y1 + .55), .16, c); w.tube(B.metal, P(w.rowAt(o.s + e * 1.1), x, ya + 2.15), P(w.rowAt(o.s + e * 1.1), x1, y1 + 2.15), .11, c); } }
        for (let x = a; x < b; x += .62) for (const e of [-2.52, 2.52]) { const y = Y(x); w.tube(B.metal, P(w.rowAt(o.s + e * .97), x, y - .1), P(w.rowAt(o.s + e * 1.11), x + .24, y + 2.25), .1, d); }
        for (const x of [a + 1.5, b - 1.5]) boxAt(V.lisse, r, x, -.5, 3, Y(x) + .5, 4.4, shade(W1, .8), 6);
        continue;
      }
      if (o.k === 'sheds') { // toits à deux pentes répétés, pignons de brique tournés vers la route
        for (const [a, b] of o.at) { const A = w.rowAt(a), C = w.rowAt(b), M = w.rowAt((a + b) / 2), y = o.y, h = o.y + o.h, Z = V.zinc, Q = V.briqueBureau, k = [.62, .4, .34];
          for (const [e, la] of [[1, o.la0 + .3], [-1, o.la1]]) { const i = Q.v(...P(A, la, y - .4), 0, .02, W1), j = Q.v(...P(C, la, y - .4), .9, .02, W1), n = Q.v(...P(M, la, h), .45, .5, W1); void e; Q.tri(i, j, n); }
          for (const S of [A, C]) Z.quad(Z.v(...P(S, o.la0 + .5, y - .4), 0, 0, k), Z.v(...P(S, o.la1, y - .4), 10, 0, k), Z.v(...P(M, o.la1, h + .1), 10, 1.2, k), Z.v(...P(M, o.la0 + .5, h + .1), 0, 1.2, k));
          for (const S of [A, C]) w.tube(B.metal, P(S, o.la0 + .45, y - .3), P(M, o.la0 + .45, h + .1), .34, rgb(0xe2ddd2)); }
        continue;
      }
      if (o.k === 'devi') { // panneau de déviation « E » fixé aux mâts des portiques
        if (!inn(o)) continue; const r = w.rowAt(o.s), la = o.m ? .1 : Math.min(w.ramps.outerEdge(o.s, r.h) + 1.15, w.riveFor(o.s).gore ? w.riveFor(o.s).post - .5 : 99); if (o.v === 'if') { boxAt(B.metal, r, la + .5, r.h, .12, 3.6, .12, rgb(0x8f9a90)); w.addSign(ctx, o.s - .2, la + .5, r.h + 3.3, interFilesTexture(this.T), 1.5, 2); } else w.addSign(ctx, o.s - .45, la, r.h + 3.1, deviationTexture(this.T), .95, 1.9); continue;
      }
      if (o.k === 'lapi') { // portique de contrôle : poutre treillis claire, caissons et caméras au-dessus de chaque file
        if (!inn(o)) continue; const r = w.rowAt(o.s), sd = o.sd, E = sd > 0 ? w.ramps.outerEdge(o.s, r.h) : t.mainEdgeAt(o.s), a = -.2, b = E + 1.5, W = b - a, c = rgb(0xcfd3d4), m = (a + b) / 2, y = r.h + 5.6;
        for (const x of [a, b]) boxAt(B.metal, r, sd * x, r.h, .42, 6.9, .42, c);
        for (const e of [-.55, .55]) { const q = w.rowAt(o.s + e); for (const yy of [0, 1.2]) boxAt(B.metal, q, sd * m, y + yy, W, .13, .13, c); for (let x = a; x <= b; x += 1.6) boxAt(B.metal, q, sd * x, y, .09, 1.2, .09, c); boxAt(B.metal, q, sd * m, y + 2.0, W, .06, .06, c); }
        for (let x = a + .9; x < b - .6; x += 1.6) boxAt(V.blanc, r, sd * x, y + .16, 1.3, .95, .5, (Math.round(x * 7) % 3) ? rgb(0xc3cacd) : rgb(0x7d868b));
        for (let x = a + 1.2; x < b; x += 1.9) { boxAt(B.metal, r, sd * x, y + 1.3, .07, .75, .07, c); boxAt(B.metal, r, sd * x, y + 2.05, .34, .26, .6, rgb(0x2c3033)); } continue;
      }
      if (o.k === 'affiche') { // panneaux d'affichage sous le tablier de l'avenue Ibsen (visuel neutre)
        if (!inn(o)) continue; const r = w.rowAt(o.s), la = -(t.mainEdgeAt(o.s) + 1.5); boxAt(B.metal, r, la - .1, r.h + .9, .2, 3.6, 7.2, rgb(0x3d4144)); boxAt(V.blanc, r, la + .04, r.h + 1.15, .1, 3.1, 6.7, rgb(0xd9b545)); boxAt(V.blanc, r, la + .1, r.h + 1.7, .06, 1.1, 4.2, rgb(0xefe6cf)); continue;
      }
      if (o.k === 'contrefort') { // contrefort béton incliné entre deux pans d'écran
        if (!inn(o)) continue; const r = w.rowAt(o.s), e = w.ramps.outerEdge(o.s, r.h); for (const [y0, y1, d] of [[0, 2.2, 0], [2.2, 4.4, .22], [4.4, 6.3, .44]]) boxAt(V.lave, r, e + 1.9 + d, r.h + y0, 1.0, y1 - y0, 1.1, shade(W1, .8), 5); boxAt(B.metal, w.rowAt(o.s + .75), e + 1.55, r.h + .3, .22, 5.6, .22, rgb(0x5a4334)); continue;
      }
      if (o.k === 'enseigne') { // lettrage sur une façade (coordonnées monde)
        if (!inn(o)) continue; const [x0, z0, x1, z1] = o.p, l = Math.hypot(x1 - x0, z1 - z0), nx = -(z1 - z0) / l * o.sg, nz = (x1 - x0) / l * o.sg, q = {}; t.pointAt(o.s, q); const mx = (x0 + x1) / 2 + nx * .12 - q.x, mz = (z0 + z1) / 2 + nz * .12 - q.z, fx = -q.tx, fz = -q.tz;
        const la = mx * q.rx + mz * q.rz, ds = mx * q.tx + mz * q.tz; t.pointAt(o.s + ds, q); w.addSign(ctx, o.s + ds, la, o.y, enseigneTexture(this.T, o.l, o.dark), o.wd, o.dark ? o.wd / 8 : o.wd / 2, false, Math.atan2(nx * fz - nz * fx, nx * fx + nz * fz)); continue;
      }
      if (o.k === 'plaque') { // élément de façade rapporté (coordonnées monde), légèrement en saillie
        const [x0, z0, x1, z1] = o.p, l = Math.hypot(x1 - x0, z1 - z0), nx = -(z1 - z0) / l * o.e, nz = (x1 - x0) / l * o.e, v = V[o.v], c = o.t || W1, q = (x, y, z, u, n) => v.v(x + nx, y, z + nz, u, n, c), f = rgb(0x9f4630);
        v.quad(q(x0, o.y0, z0, 0, 0), q(x1, o.y0, z1, l / o.su, 0), q(x1, o.y1, z1, l / o.su, (o.y1 - o.y0) / o.sv), q(x0, o.y1, z0, 0, (o.y1 - o.y0) / o.sv));
        if (!o.t) { const g2 = (x, y, z) => [x + nx, y, z + nz], T4 = [g2(x0, o.y0, z0), g2(x1, o.y0, z1), g2(x1, o.y1, z1), g2(x0, o.y1, z0)]; T4.forEach((e, i) => w.tube(B.metal, e, T4[(i + 1) % 4], .5, f)); }
        continue;
      }
      if (o.k === 'bande') { // tour de la Villette : bande vitrée bleue ondulant sur toute la hauteur, couronnement technique
        const [x0, z0, x1, z1] = o.p, l = Math.hypot(x1 - x0, z1 - z0), ux = (x1 - x0) / l, uz = (z1 - z0) / l, v = V.vitreMiroir, c = [1.7, 1.12, .82], n = 34, U = (y) => l * (.5 + .085 * Math.sin(y / o.h * 6.6 + .5)), hw = l * .13, pt = (u, y) => [x0 + ux * u - uz * .9, y, z0 + uz * u + ux * .9];
        for (let k = 0; k < n; k++) { const a = 5 + (o.h - 9) * k / n, b = 5 + (o.h - 9) * (k + 1) / n, ua = U(a), ub = U(b); v.quad(v.v(...pt(ua - hw, a), 0, a / 13, c), v.v(...pt(ua + hw, a), 1, a / 13, c), v.v(...pt(ub + hw, b), 1, b / 13, c), v.v(...pt(ub - hw, b), 0, b / 13, c)); }
        const mx = (x0 + x1) / 2 + uz * 12, mz = (z0 + z1) / 2 - ux * 12; boxWorldAt(V.blanc, mx, o.h, mz, 22, 4.5, 12, [.45, .4, .36]); w.tube(B.metal, [mx, o.h + 4, mz], [mx, o.h + 19, mz], .3, blc);
        continue;
      }
      if (o.k === 'train') { // rame à quai sur le faisceau, perpendiculaire au viaduc
        const tg = o.c === 'tgv', n = Math.max(1, Math.round(Math.abs(o.la1 - o.la0) / 22)), d = (o.la1 - o.la0) / n; for (let k = 0; k < n; k++) { const x = o.la0 + d * (k + .5), L = Math.abs(d) - .7; boxAt(V.blanc, r, x, .55, L, 3.2, 2.85, tg ? [.8, .83, .86] : [.84, .85, .85], 8); boxAt(V.blanc, r, x, 2.15, L - 1.2, .95, 2.91, [.06, .08, .1], 8); boxAt(V.blanc, r, x, .75, L, .75, 2.9, tg ? [.05, .13, .42] : [.03, .32, .62], 8); boxAt(V.blanc, r, x, 3.75, L - .5, .4, 2.2, [.42, .45, .47], 8); boxAt(V.blanc, r, x, .1, L - 2, .5, 2.2, [.08, .08, .08], 8); }
        continue;
      }
      if (o.k === 'chapiteau') { // grand chapiteau bleu, au ras du viaduc
        const N2 = 28, R2 = [[17.6, 6.2], [17.2, 8.6], [13.4, 11.2], [9.4, 13.6], [8.6, 14.2], [8.2, 15.8], [4.6, 17.4], [.2, 18.2]], v = V.blanc; const pt = (a, k) => [g[0] + Math.cos(a) * R2[k][0], R2[k][1], g[2] + Math.sin(a) * R2[k][0]];
        for (let i = 0; i < N2; i++) { const a = i / N2 * 6.2832, b = (i + 1) / N2 * 6.2832; for (let k = 0; k < R2.length - 1; k++) { const c = (k === 0 || k === 4) ? [.1, .2, .5] : i % 2 ? [.16, .36, .82] : [.2, .43, .9]; v.quad(v.v(...pt(a, k), 0, 0, c), v.v(...pt(b, k), .2, 0, c), v.v(...pt(b, k + 1), .2, .2, c), v.v(...pt(a, k + 1), 0, .2, c)); }
          if (i % 2 === 0) w.tube(B.metal, [g[0] + Math.cos(a) * 17.2, 0, g[2] + Math.sin(a) * 17.2], pt(a, 0), .2, rgb(0x6a7076)); }
        cylinderAt(V.blanc, g, 0, 15.8, 15.8, 6.4, [.1, .13, .24]); boxAt(V.blanc, w.rowAt(o.s + 34), la - 3, 5.6, 14, .5, 18, [.62, .1, .09], 8);
        continue;
      }
      if (o.k === 'pyr') { // pavillons à toit d'ardoise des Grands Moulins
        for (const [x, z, a, y0, y, h] of o.p) { const q = { x, z, rx: .98, rz: .2, tx: -.2, tz: .98 }, Z = V.zinc, k = [.42, .4, .42], C4 = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([i, j]) => [x + (q.rx * i + q.tx * j) * (a / 2 + .7), z + (q.rz * i + q.tz * j) * (a / 2 + .7)]);
          if (!y0) boxAt(V.briqueOrange, q, 0, 30, a, y - 30, a, W1, 14); for (let i = 0; i < 4; i++) { const m = C4[i], n = C4[(i + 1) % 4], T1 = (c, u) => [x + (c[0] - x) * u, z + (c[1] - z) * u], m1 = T1(m, .62), n1 = T1(n, .62), m2 = T1(m, .1), n2 = T1(n, .1); Z.quad(Z.v(m[0], y, m[1], 0, 0, k), Z.v(n[0], y, n[1], 2, 0, k), Z.v(n1[0], y + h * .42, n1[1], 2, 1, k), Z.v(m1[0], y + h * .42, m1[1], 0, 1, k)); Z.quad(Z.v(m1[0], y + h * .42, m1[1], 0, 0, k), Z.v(n1[0], y + h * .42, n1[1], 2, 0, k), Z.v(n2[0], y + h, n2[1], 2, 1, k), Z.v(m2[0], y + h, m2[1], 0, 1, k)); }
          boxWorldAt(B.metal, x, y + h, z, .3, 3.2, .3, rgb(0x50555a)); }
        continue;
      }
      if (o.k === 'quai') { // quais maçonnés et tagués du canal de l'Ourcq, de part et d'autre du viaduc
        for (const sd of [1, -1]) { const E = t.mainEdgeAt(o.s) + 1.6, x0 = sd * E, x1 = sd * (E + 62), top = o.sg > 0 ? r.h - .1 : 1.3, v = V.tague, q = (x, y) => P(r, x, y); v.quad(v.v(...q(x0, -3.6), 0, 0, W1), v.v(...q(x1, -3.6), 9, 0, W1), v.v(...q(x1, top), 9, (top + 3.6) / 7, W1), v.v(...q(x0, top), 0, (top + 3.6) / 7, W1)); boxAt(V.dba, r, (x0 + x1) / 2, top - .1, 62, .35, .8, shade(W1, 1.1), 5); if (o.sg > 0) w.railQuad(B.bars, [q(x0, 0)[0], q(x0, 0)[2]], [q(x1, 0)[0], q(x1, 0)[2]], top + .25, 1.1, rgb(0x2f5a3c), 2); }
        continue;
      }
      if (o.k === 'rayures') { // pignon rayé jaune, orange et noir
        const n = 26, C3 = [rgb(0xe0b72c), rgb(0x1f2123), rgb(0xd9732a), rgb(0x1f2123)]; for (let k = 0; k < n; k++) boxAt(B.metal, r, (o.la0 + o.la1) / 2, k * o.h / n, o.la1 - o.la0, o.h / n, .5, C3[k % 4]);
        continue;
      }
      if (o.k === 'catv') { // portique caténaire du faisceau, parallèle au viaduc
        const c = rgb(0x7f8786); for (const e of [-13, 0, 13]) boxAt(B.metal, w.rowAt(o.s + e), la, 0, .35, 8.6, .35, c); for (const yy of [7.2, 8.2]) w.tube(B.metal, P(w.rowAt(o.s - 13), la, yy), P(w.rowAt(o.s + 13), la, yy), .14, c); for (let e = -10; e <= 10; e += 5) { w.tube(B.metal, P(w.rowAt(o.s + e), la, 7.2), P(w.rowAt(o.s + e), la, 5.9), .08, c); w.tube(B.metal, P(w.rowAt(o.s + e), o.s < 6200 && la > 0 ? Math.max(la - 60, 27) : la - 60, 5.9), P(w.rowAt(o.s + e), o.s < 6200 && la < 0 ? Math.min(la + 60, -27) : la + 60, 5.9), .04, rgb(0x2b2c2e)); }
        continue;
      }
      if (o.k === 'hmast') { // mât d'éclairage de grande hauteur à couronne mobile
        const y0 = Math.min(0, r.h), h = o.h || 30; cylinderAt(B.metal, g, y0, .34, .14, h - y0, gris);
        for (let k = 0; k < 10; k++) { const a = k / 10 * 6.283, x = Math.cos(a) * 1.7, z = Math.sin(a) * 1.7; w.tube(B.metal, [g[0], h - .2, g[2]], [g[0] + x, h - .2, g[2] + z], .09, gris); boxWorldAt(B.metal, g[0] + x, h - .75, g[2] + z, .75, .45, .75, rgb(0x5f6364)); boxWorldAt(B.lamp, g[0] + x, h - .8, g[2] + z, .5, .06, .5, [1, 1, 1]); if (k % 3 === 0) ctx.glow.push(g[0] + x, h - .9, g[2] + z); }
      } else if (o.k === 'stade') { // mât de projecteurs
        const h = 33; cylinderAt(B.metal, g, 0, .5, .22, h, rgb(0x6f7678)); for (let j = 0; j < 4; j++) for (const x of [-1, 0, 1]) boxAt(B.metal, r, la + x * 1.1, h - 4 + j * 1.1, .8, .8, .35, rgb(0x3c4245));
      } else if (o.k === 'cat') { // poteau caténaire et ses consoles sur le pont-rail
        const y = 6, br = rgb(0x6e5c4c); boxAt(B.metal, r, la, y, .34, 8.4, .34, br); for (const yy of [13.2, 12.2]) boxAt(B.metal, r, la, yy, 3.4, .16, .16, br); boxAt(B.metal, r, la + 2.4, 11.4, 4.6, .12, .12, br); boxAt(B.metal, r, la + 4.4, 10.6, .12, .9, .12, br);
        for (const yy of [13.3, 12.3, 11.3]) w.tube(B.metal, P(r, -44, yy), P(r, 56, yy), .045, rgb(0x2b2c2e));
      } else if (o.k === 'corten') { // pavillon en acier Corten de l'espace Champerret
        const c = rgb(0x8a4529), d = rgb(0x5f2e1c); boxAt(B.metal, r, la - 5, r.h, 9, -r.h + 3.4, 20, c); boxAt(B.metal, r, la + .6, r.h + 5, 2.6, 5.4, 13, c); boxAt(B.metal, w.rowAt(o.s - 6.55), la + .6, r.h + 5.8, 1.9, 3.8, .1, d); for (let k = 0; k < 5; k++) boxAt(B.metal, w.rowAt(o.s + 18 + k * 7), la - 2, r.h + 1.2, .3, 3.4, 5.6, c);
      } else if (o.k === 'grue') { // grue à tour
        const h = o.h, a = o.a, ux = Math.cos(a), uz = Math.sin(a), pt = (d, y, e = 0) => [g[0] + ux * d - uz * e, y, g[2] + uz * d + ux * e], T2 = (p, q, k, c) => w.tube(B.metal, p, q, k, c);
        for (const [x, z] of [[-.8, -.8], [.8, -.8], [.8, .8], [-.8, .8]]) T2([g[0] + x, 0, g[2] + z], [g[0] + x, h, g[2] + z], .18, rou);
        for (let y = 0; y < h - 2; y += 3) { T2([g[0] - .8, y, g[2] - .8], [g[0] + .8, y + 3, g[2] - .8], .1, rou); T2([g[0] - .8, y + 3, g[2] + .8], [g[0] + .8, y, g[2] + .8], .1, rou); T2([g[0] - .8, y, g[2] + .8], [g[0] - .8, y + 3, g[2] - .8], .1, rou); T2([g[0] + .8, y, g[2] - .8], [g[0] + .8, y + 3, g[2] + .8], .1, rou); }
        const J = 44; for (const e of [-.7, .7]) T2(pt(-13, h, e), pt(J, h, e), .16, rou); T2(pt(0, h + 1.6), pt(J, h + 1.2), .16, rou); for (let d = 0; d < J; d += 2.4) { const c = Math.floor(d / 7) % 2 ? blc : rou; T2(pt(d, h, -.7), pt(d + 1.2, h + 1.5), .09, c); T2(pt(d + 1.2, h + 1.5), pt(d + 2.4, h, .7), .09, c); }
        T2(pt(0, h), pt(0, h + 7), .3, rou); T2(pt(0, h + 7), pt(J * .66, h + 1.6), .07, gris); T2(pt(0, h + 7), pt(-12, h + .3), .07, gris); const cp = pt(-11, 0); boxWorldAt(B.metal, cp[0], h - 2.2, cp[2], 2.4, 2.4, 2.4, rgb(0x9c9a93)); const cb = pt(1.6, 0); boxWorldAt(B.metal, cb[0], h - 1.9, cb[2], 1.5, 1.9, 1.5, blc); const hk = pt(26, 0); T2([hk[0], h, hk[2]], [hk[0], h - 14, hk[2]], .05, gris); boxWorldAt(B.metal, hk[0], h - 14.8, hk[2], .5, .8, .5, rou);
      }
    }
  }

  // ---------- bâtiments réels ----------
  buildings(ctx) {
    const V = this.view, T = this.T, rd = ctx.rand2;
    for (const b of this.bld.at(ctx.idx)) {
      const [, m, h10, si, f] = b, H = h10 / 10, [fac, fh, bw, o = {}] = REAL_STYLES[si], pts = []; let x = 0, z = 0; for (let i = 0; i < f.length; i += 2) { x += f[i] / 10; z += f[i + 1] / 10; pts.push([x, z]); }
      const vw = V[fac] || V.enduit, near = Math.abs(m) < 75, tint = (o.t || W1).map((v) => v * (.92 + (h10 * 7 % 13) / 80)), n = pts.length, Hm = o.m || o.r ? Math.max(H - (o.m ? 3.4 : 2.6), H * .7) : H;
      const floors = Math.max(1, Math.round(Hm / fh)), vk = floors / 4 / Hm; let per = 0; const L = pts.map((p, i) => Math.hypot(pts[(i + 1) % n][0] - p[0], pts[(i + 1) % n][1] - p[1])); const nor = [];
      for (let i = 0; i < n; i++) {
        const a = pts[i], c = pts[(i + 1) % n], l = L[i]; nor.push([-(c[1] - a[1]) / (l || 1), (c[0] - a[0]) / (l || 1)]); if (l < .15) continue;
        let u0 = 0, u1; if (o.smooth) { u0 = per / (bw * 4); u1 = (per + l) / (bw * 4); } else { const bays = Math.round(l / bw); u1 = Math.max(bays, l < 1.6 ? .18 : 1) / 4; u0 = ((i * 5) % 4) / 4; u1 += u0; if (l < 1.6) { u0 = .01; u1 = .05; } } per += l;
        const g0 = o.g ? Math.min(4, Hm * .4) : 0;
        if (g0) { const q = V.rdc; q.quad(q.v(a[0], -.6, a[1], 0, 0, W1), q.v(c[0], -.6, c[1], l / 17, 0, W1), q.v(c[0], g0, c[1], l / 17, .25, W1), q.v(a[0], g0, a[1], 0, .25, W1)); }
        const lo = g0 || -1; vw.quad(vw.v(a[0], lo, a[1], u0, lo * vk, tint), vw.v(c[0], lo, c[1], u1, lo * vk, tint), vw.v(c[0], Hm, c[1], u1, floors / 4, tint), vw.v(a[0], Hm, a[1], u0, floors / 4, tint));
      }
      const miter = (i, d) => { const a = nor[(i - 1 + n) % n], b2 = nor[i]; let mx = a[0] + b2[0], mz = a[1] + b2[1]; const q = mx * mx + mz * mz; if (q < .15) return [pts[i][0] + b2[0] * d, pts[i][1] + b2[1] * d]; const k = Math.min(2 * d / q, d * 2.2 / Math.sqrt(q)) * (d < 0 ? 1 : 1); return [pts[i][0] + mx * (d < 0 ? Math.max(2 * d / q, d * 2.2 / Math.sqrt(q)) : k), pts[i][1] + mz * (d < 0 ? Math.max(2 * d / q, d * 2.2 / Math.sqrt(q)) : k)]; };
      const slab = (v2, y, d, th, col) => { const O = pts.map((_, i) => miter(i, d)); for (let i = 0; i < n; i++) { if (L[i] < .3) continue; const j = (i + 1) % n, a = pts[i], c = pts[j], p = O[i], q = O[j], l = L[i] / 5; v2.quad(v2.v(p[0], y, p[1], 0, 0, col), v2.v(q[0], y, q[1], l, 0, col), v2.v(q[0], y + th, q[1], l, th / 5, col), v2.v(p[0], y + th, p[1], 0, th / 5, col)); v2.quad(v2.v(a[0], y + th, a[1], 0, 0, col), v2.v(c[0], y + th, c[1], l, 0, col), v2.v(q[0], y + th, q[1], l, d / 5, col), v2.v(p[0], y + th, p[1], 0, d / 5, col)); const dk = shade(col, .55); v2.quad(v2.v(a[0], y, a[1], 0, 0, dk), v2.v(c[0], y, c[1], l, 0, dk), v2.v(q[0], y, q[1], l, d / 5, dk), v2.v(p[0], y, p[1], 0, d / 5, dk)); } };
      if (o.b && near) for (let k = 1; k <= floors; k++) slab(V.blanc, k * Hm / floors - .16, o.b, .3, [.66, .64, .6]);
      if (o.c) slab(V.blanc, Hm - .1, o.c > 1 ? .5 + o.c * .6 : .55, .35, o.c > 1 ? [.42, .44, .46] : [.55, .5, .43]);
      if (o.k) slab(V.blanc, Hm - 3.2, .3, 3.6, o.k);   // couronnement coloré
      // toiture
      const roof = (R2, y, view, col = W1, s = 7) => { let tri = []; try { tri = T.ShapeUtils.triangulateShape(R2.map((q) => new T.Vector2(q[0], q[1])), []); } catch (e) { return; } const id = R2.map((q) => view.v(q[0], y, q[1], q[0] / s, q[1] / s, col)); for (const [a, b2, c] of tri) view.tri(id[a], id[b2], id[c]); };
      if (o.arch) { // couverture cintrée (institut, halls)
        let cx = 0, cz = 0; for (const p of pts) { cx += p[0] / n; cz += p[1] / n; } let R0 = pts, y0 = Hm; for (const [k, dy] of [[.93, .16], [.78, .34], [.55, .5], [.28, .6]]) { const R1 = pts.map((p) => [cx + (p[0] - cx) * k, cz + (p[1] - cz) * k]), y1 = Hm + dy * Math.min(9, H * .5); for (let i = 0; i < n; i++) { const j = (i + 1) % n; V.zinc.quad(V.zinc.v(R0[i][0], y0, R0[i][1], 0, 0, shade(W1, .7)), V.zinc.v(R0[j][0], y0, R0[j][1], L[i] / 7, 0, shade(W1, .7)), V.zinc.v(R1[j][0], y1, R1[j][1], L[i] / 7, .6, shade(W1, .8)), V.zinc.v(R1[i][0], y1, R1[i][1], 0, .6, shade(W1, .8))); } R0 = R1; y0 = y1; } roof(R0, y0, V.zinc, shade(W1, .8)); continue;
      }
      if (o.m || o.r) { // comble mansardé en zinc ou toit de tuiles
        const inset = o.m ? 1.5 : 2.6, ry = H + (o.m ? .2 : .6), v2 = o.m ? V.zinc : V.tuile, O = pts.map((_, i) => miter(i, -inset)), ov = pts.map((_, i) => miter(i, .28));
        for (let i = 0; i < n; i++) { if (L[i] < .3) continue; const j = (i + 1) % n, l = L[i] / 6; v2.quad(v2.v(ov[i][0], Hm, ov[i][1], 0, 0, W1), v2.v(ov[j][0], Hm, ov[j][1], l, 0, W1), v2.v(O[j][0], ry, O[j][1], l, .7, W1), v2.v(O[i][0], ry, O[i][1], 0, .7, W1));
          if (o.m && near && L[i] > 5) { const nb = Math.floor(L[i] / bw), nx = nor[i][0], nz = nor[i][1], a = pts[i], c = pts[j]; for (let k = 0; k < nb; k++) { const f2 = (k + .5) / nb, cx = a[0] + (c[0] - a[0]) * f2, cz = a[1] + (c[1] - a[1]) * f2, ux = (c[0] - a[0]) / L[i], uz = (c[1] - a[1]) / L[i], y = Hm + .5, hw = .62, q = [[-hw, .12], [hw, .12]].map(([e, d]) => [cx + ux * e + nx * d, cz + uz * e + nz * d]), q2 = [[-hw, -1.2], [hw, -1.2]].map(([e, d]) => [cx + ux * e + nx * d, cz + uz * e + nz * d]), G = V.haussmann; G.quad(G.v(q[0][0], y, q[0][1], .082, .06, W1), G.v(q[1][0], y, q[1][1], .168, .06, W1), G.v(q[1][0], y + 1.7, q[1][1], .168, .205, W1), G.v(q[0][0], y + 1.7, q[0][1], .082, .205, W1)); const Z = V.zinc; Z.quad(Z.v(q[0][0], y + 1.7, q[0][1], 0, 0, W1), Z.v(q[1][0], y + 1.7, q[1][1], .2, 0, W1), Z.v(q2[1][0], y + 1.95, q2[1][1], .2, .2, W1), Z.v(q2[0][0], y + 1.95, q2[0][1], 0, .2, W1)); for (const e of [0, 1]) Z.tri(Z.v(q[e][0], y, q[e][1], 0, 0, W1), Z.v(q[e][0], y + 1.7, q[e][1], 0, .3, W1), Z.v(q2[e][0], y + 1.9, q2[e][1], .2, .3, W1)); } } }
        roof(O, ry, v2, shade(W1, .9));
        if (near) for (let k = 0; k < Math.min(3, n / 3); k++) { const p = O[(k * 3) % n], r = { x: p[0], z: p[1], rx: 1, rz: 0, tx: 0, tz: 1 }; boxAt(V.hbmBrique, r, 0, ry - .3, .7, 1.7, 1.8, [.8, .75, .7], 30); }
        continue;
      }
      roof(pts, H, V.gravier, shade(W1, .85));
      // acrotère (débord de façade au-dessus du toit) et édicules techniques
      if (!o.c) { const I = pts.map((_, i) => miter(i, -.35)); for (let i = 0; i < n; i++) { if (L[i] < .3) continue; const j = (i + 1) % n, v2 = V.blanc, col = [.5, .48, .45]; v2.quad(v2.v(pts[i][0], H, pts[i][1], 0, 0, col), v2.v(pts[j][0], H, pts[j][1], 1, 0, col), v2.v(pts[j][0], H + .7, pts[j][1], 1, 1, col), v2.v(pts[i][0], H + .7, pts[i][1], 0, 1, col)); v2.quad(v2.v(pts[i][0], H + .7, pts[i][1], 0, 0, col), v2.v(pts[j][0], H + .7, pts[j][1], 1, 0, col), v2.v(I[j][0], H + .7, I[j][1], 1, 1, col), v2.v(I[i][0], H + .7, I[i][1], 0, 1, col)); } }
      if (H > 12) { let cx = 0, cz = 0; for (const p of pts) { cx += p[0] / n; cz += p[1] / n; } const e = pts.reduce((a, p, i) => (L[i] > L[a] ? i : a), 0), ux = -nor[e][1], uz = nor[e][0], sz = Math.min(7, L[e] * .22), r = { x: cx, z: cz, rx: ux, rz: uz, tx: -uz, tz: ux };
        if (sz > 1.5) { boxAt(V.pignon, r, 0, H, sz * 1.4, 2.6, sz * .7, shade(W1, .75), 8); if (H > 24) { boxAt(V.blanc, r, sz * .3, H + 2.6, .12, 5 + H * .06, .12, [.3, .3, .3]); boxAt(V.blanc, r, sz * .3, H + 5, .5, 1.3, .16, [.7, .7, .7]); } } }
      if (o.dome) { let cx = 0, cz = 0; for (const p of pts) { cx += p[0] / n; cz += p[1] / n; } const g = new T.SphereGeometry(6.2, 14, 8, 0, 6.3, 0, 1.5).translate(cx, H + .4, cz); V.vitreClaire.addGeometry(g, W1, 2); }
    }
    // rues riveraines
    for (const [w0, x0, z0, x1, z1] of this.roads.at(ctx.idx)) { const l = Math.hypot(x1 - x0, z1 - z0); if (l < .5 || l > 40) continue; const nx = -(z1 - z0) / l * w0 / 2, nz = (x1 - x0) / l * w0 / 2, v = V.rue, ex = (x1 - x0) / l * .6, ez = (z1 - z0) / l * .6, q = (x, z) => v.v(x, .06, z, x / 5, z / 5, W1); v.quad(q(x0 - ex + nx, z0 - ez + nz), q(x1 + ex + nx, z1 + ez + nz), q(x1 + ex - nx, z1 + ez - nz), q(x0 - ex - nx, z0 - ez - nz)); }
  }

  // ---------- végétation : 3 niveaux de détail par segment ----------
  vegetation(ctx) {
    const T = this.T, list = this.trees.at(ctx.idx), by = [[], [], [], [], [], [], []], by2 = [[], [], [], [], [], []], m = new T.Matrix4(), q = new T.Quaternion(), eu = new T.Euler(), v = new T.Vector3(), s3 = new T.Vector3(), col = new T.Color(), rd = ctx.rand2, geo = this.geo[ctx.idx % 3];
    // teinte par essence (la planche est déjà à sa couleur) ; quelques sujets jaunis ou roussis, comme fin septembre
    const LT = [[1.36, 1.24, 1.0], [1.36, 1.32, 1.02], [1.15, 1.18, 1.1], [1.32, 1.27, 1.08], [1.3, 1.26, .98], [1.22, 1.22, 1.0], [1.75, .98, .52]];
    for (const i of list) {
      const x = REAL_TREES[i + 1] / 10, z = REAL_TREES[i + 2] / 10; let k = REAL_TREES[i + 3]; const h = REAL_TREES[i + 4] / 10, y = this.groundAt(REAL_TREES[i], x, z, ctx.rows[clamp(Math.round((REAL_TREES[i] - ctx.s0) / 5), 0, ctx.rows.length - 1)]);
      const c = LT[k] || LT[0], j = .84 + rd() * .32, warm = 1 + (rd() - .5) * .22, ro = rd() * 6.28, wd = .88 + rd() * .3, au = k !== 2 && k < 6 && rd() < .06 ? 1.3 : 1; if (k === 6) k = 0;
      const rw = ctx.rows[clamp(Math.round((REAL_TREES[i] - ctx.s0) / 5), 0, ctx.rows.length - 1)], la = (x - rw.x) * rw.rx + (z - rw.z) * rw.rz, loin = (la > 0 ? la - rw.R : -la - rw.Lft) > 20; if (la > 0 && la < rw.R + 1 && (rw.ramps.some((o) => la > rw.Em + o.gap - 1.1 && la < rw.Em + o.gap + o.w + 1.1 || !o.parallel && o.room < 3.6 && la < rw.Em + o.gap + 1) || la < rw.Em + 1)) continue;   // v53 : jamais d'arbre sur une bretelle ni dans un musoir étroit
      if (h > 2.4 && la > -5 && la < 42 && this.w.masksSign(REAL_TREES[i], la, h * .3 + .6)) continue;   // au-delà de 20 m du bord, jamais le modèle le plus fin
      (loin ? by2 : by)[k].push([x, y - .12, z, ro, h * wd, h, [c[0] * j * warm * au, c[1] * j * (au > 1 ? .92 : 1), c[2] * j / warm / au], rd() * .07]);
    }
    for (const [x, y, z, h, g] of ctx.weeds || []) { const rw = ctx.rows.reduce((a, r) => ((r.x - x) ** 2 + (r.z - z) ** 2 < (a.x - x) ** 2 + (a.z - z) ** 2 ? r : a)); if (this.w.nearSign(rw.s, (x - rw.x) * rw.rx + (z - rw.z) * rw.rz)) continue; (g ? by[3] : by[6]).push([x, y, z, rd() * 6.28, h * (g ? 1.2 : 1.5), h, [1.05 * (.8 + rd() * .5), 1.0, .85], 0]); }
    const sets = { near: [], mid: [], far: [] };
    for (const [B, LODS] of [[by, ['near', 'mid', 'far']], [by2, ['mid', 'far']]]) B.forEach((L, k) => { if (!L.length) return; let first = null; for (const lod of LODS) { const me = new T.InstancedMesh(geo[k][lod], this.leafMat, L.length); if (!first) { L.forEach((e, i) => { q.setFromEuler(eu.set(e[7], e[3], e[7] * .6)); m.compose(v.set(e[0], e[1], e[2]), q, s3.set(e[4], e[5], e[4])); me.setMatrixAt(i, m); me.setColorAt(i, col.setRGB(e[6][0], e[6][1], e[6][2])); }); first = me; } else { me.instanceMatrix = first.instanceMatrix; me.instanceColor = first.instanceColor; } me.castShadow = lod === 'near' && k < 6; me.receiveShadow = false; me.computeBoundingSphere(); ctx.group.add(me); if (B === by) sets[lod].push(me); else if (lod === 'mid') sets.near.push(me); else { sets.mid.push(me); sets.far.push(me); } } });
    if (ctx.vine?.length) ctx.vine = ctx.vine.filter((e) => { const rw = ctx.rows.reduce((a, r) => ((r.x - e[0]) ** 2 + (r.z - e[2]) ** 2 < (a.x - e[0]) ** 2 + (a.z - e[2]) ** 2 ? r : a)); return !this.w.nearSign(rw.s, (e[0] - rw.x) * rw.rx + (e[2] - rw.z) * rw.rz); });
    if (ctx.vine?.length) { const me = new T.InstancedMesh(this.vineGeo, this.leafMat, ctx.vine.length); ctx.vine.forEach((e, i) => { q.setFromEuler(eu.set(0, e[3], 0)); m.compose(v.set(e[0], e[1], e[2]), q, s3.set(e[4], e[5], 1)); me.setMatrixAt(i, m); const j = .8 + rd() * .35; me.setColorAt(i, col.setRGB(j * 1.05, j, j * .85)); }); me.computeBoundingSphere(); ctx.group.add(me); }
    ctx.group.userData.lod = sets; ctx.group.userData.idx = ctx.idx; this.applyLod(ctx.group);
  }
  groundAt(s, x, z, r) { // altitude du terrain sous un arbre : talus éventuel
    const t = this.w.track, p = this._p || (this._p = {}); t.pointAt(s, p); const la = (x - p.x) * p.rx + (z - p.z) * p.rz; if (Math.abs(la) < 1) return p.y + .5;
    const sd = la > 0 ? 1 : -1, E = sd > 0 ? r.R : r.Lft, H = sd > 0 ? r.RH : r.LH, f = (sd > 0 ? profileR : profileL)(s), d = Math.abs(la) - E;
    if (sd > 0 && d < 0) for (const q of r.ramps) if (!q.parallel && q.phys && la > r.Em + q.ref && la < r.Em + q.gap) return r.h + .85 + (q.hr - r.h - .85) * clamp((la - r.Em - q.ref - .95) / Math.max(.5, q.gap - q.ref - 1.35), 0, 1) - .1;   // talus entre chaussée et bretelle
    if (r.cover) return 0; if (H > .1) return r.viaduct ? 0 : f.plat ? H * clamp(1 - (d - f.plat) / 16, 0, 1) : Math.max(0, H * (1 - d / 12)); if (H > -.35) return Math.min(0, H);
    if (f.slope) { const sx = f.foot ? (f.fo || 1.45) + .05 : 1.0, sy = H + (f.foot || (f.dba ?? .82) - .1), run = Math.max(2.2, -sy * (f.slope.k || 1.7)), u = clamp((d - sx) / run, 0, 1); return u < .5 ? sy + (sy * .42 - sy) * u * 2 : sy * .42 * (1 - (u - .5) * 2); }
    return d < 1.25 + (f.gap || 0) ? H + .5 : 0;
  }
  applyLod(g) { const cur = this.cur ?? g.userData.idx, d = Math.abs(g.userData.idx - cur), L = g.userData.lod, hi = this.quality !== 'low', n = g.userData.idx - cur, a = n === 0 || (hi && n === 1), b = !a && n >= -1 && n <= (hi ? 3 : 2);   // v51 : on roule toujours vers l'avant — le détail va devant
    void d; for (const m of L.near) m.visible = a; for (const m of L.mid) m.visible = b; for (const m of L.far) if (!b || !L.mid.includes(m)) m.visible = !a && !b; }
  update(cur) { if (cur === this.cur) return; this.cur = cur; for (const [, c] of this.w.chunks) if (c.group.userData.lod) this.applyLod(c.group); }
}

const boxWorldAt = (B, x, y, z, w, h, l, c) => boxAt(B, { x, z, rx: 1, rz: 0, tx: 0, tz: 1 }, 0, y, w, h, l, c), cylinderAt = (B, g, y0, r0, r1, h, c) => cylinder(B, g[0], y0, g[2], r0, r1, h, 8, c);

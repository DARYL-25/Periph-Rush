// ============================================================
// Périph' Rush — rendu « Cinéma » (v42)
// Option des réglages : sans elle, le rendu « Classique » (v41) est strictement inchangé.
//  1. cineThree()  : remplace les matériaux par des équivalents physiques (GGX), avec micro-relief,
//                    rugosité et mouillage communs à toute la scène ; le brouillard passe en post-traitement.
//  2. CineEnv      : éclairage par HDRI réels (Poly Haven, CC0), mélangés selon l'heure et la météo.
//  3. CinePipeline : HDR 16 bits → occlusion + ombres de contact → réflexions écran (chaussée mouillée)
//                    → perspective atmosphérique → TAA → flou de mouvement par vélocité → halo → exposition
//                    automatique → étalonnage ACES → netteté et grain.
// Canal alpha de l'image HDR : 0..1 = 1 − part de réflexion écran ; 2 = brume déjà appliquée (repères lointains).
// ============================================================

const uni = (v) => ({ value: v });
export const CU = { uWet: uni(0), uDet: uni(null), uEmi: uni(1), uRefl: uni(0), uCov: uni(null), uCovP: uni(null), uSod: uni(0), uFrm: uni(0) };

// ---------------------------------------------------------------- carte de micro-relief (normale xy, rugosité, cavité)
function detailTexture(T) {
  const N = 256, h = new Float32Array(N * N); let seed = 7;
  const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
  for (const [g, a] of [[8, .22], [16, .2], [32, .22], [64, .2], [128, .16]]) {   // bruit de valeur périodique, 5 octaves
    const v = Array.from({ length: g * g }, rnd), k = g / N;
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const fx = x * k, fy = y * k, i = fx | 0, j = fy | 0, u = fx - i, w = fy - j, s = u * u * (3 - 2 * u), t = w * w * (3 - 2 * w), i1 = (i + 1) % g, j1 = (j + 1) % g;
      h[y * N + x] += a * ((v[j * g + i] * (1 - s) + v[j * g + i1] * s) * (1 - t) + (v[j1 * g + i] * (1 - s) + v[j1 * g + i1] * s) * t);
    }
  }
  const d = new Uint8Array(N * N * 4), at = (x, y) => h[((y + N) % N) * N + ((x + N) % N)], c8 = (v) => Math.max(0, Math.min(255, Math.round(v * 255)));
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const o = (y * N + x) * 4; d[o] = c8(.5 + (at(x - 1, y) - at(x + 1, y)) * 2.2); d[o + 1] = c8(.5 + (at(x, y - 1) - at(x, y + 1)) * 2.2); d[o + 2] = c8((at(x, y) - .5) * 1.6 + .5); d[o + 3] = c8(at(x, y) * 1.1);
  }
  const t = new T.DataTexture(d, N, N); t.wrapS = t.wrapT = T.RepeatWrapping; t.magFilter = T.LinearFilter; t.minFilter = T.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t;
}

// ---------------------------------------------------------------- matériaux
const SURF = (kind) => `
{ vec3 cVp = -vViewPosition; vec3 cW = cameraPosition + (vec4(cVp, 0.0) * viewMatrix).xyz; vec3 cN = (vec4(normal, 0.0) * viewMatrix).xyz; float cD = length(cVp);
${kind === 'road' ? `  // chaussée : film d'eau, flaques dans les creux, ornières plus lisses
  float cL = texture2D(uDet, cW.xz * .021).a * .6 + texture2D(uDet, cW.xz * .083 + .3).a * .4;
  float cPud = smoothstep(.60 - uWet * .05, .78 - uWet * .05, cL) * smoothstep(.35, .8, uWet) * cSky;
  roughnessFactor = mix(roughnessFactor * (.93 + cL * .12), .045, cPud); diffuseColor.rgb *= mix(1.0, .72, cPud);
  normal = normalize(mix(normal, (viewMatrix * vec4(0.0, 1.0, 0.0, 0.0)).xyz, cPud * .92));
  roughnessFactor = mix(max(roughnessFactor, .78), roughnessFactor, cSky); cRefl = uRefl * cSky * mix(.42, 1.0, cPud);
` : kind === 'surf' ? `  // béton, pierre, métal peint, végétation : micro-relief et rugosité variables, ruissellement sous la pluie
  float cK = 1.0 - smoothstep(9.0, 46.0, cD);
  vec2 cU = abs(cN.y) > .62 ? cW.xz : vec2(dot(cW.xz, normalize(vec2(-cN.z, cN.x) + 1e-5)), cW.y);
  vec4 cT = texture2D(uDet, cU * .55), cM = texture2D(uDet, cU * .071 + .17);
  if (cK > .01) { vec2 g = (cT.xy - .5) * .85 * cK; vec3 tx = abs(cN.y) > .62 ? vec3(1.0, 0.0, 0.0) : normalize(vec3(-cN.z, 0.0, cN.x) + 1e-5), ty = cross(cN, tx); normal = normalize(normal + (viewMatrix * vec4(tx * g.x + ty * g.y * (abs(cN.y) > .62 ? -1.0 : 1.0), 0.0)).xyz * faceDirection); }
  roughnessFactor = clamp(roughnessFactor + (cT.z - .5) * .22 + (cM.z - .5) * .16, .05, 1.0);
  diffuseColor.rgb *= .93 + cM.a * .14;
  float cWt = uWet * cSky * mix(.45, 1.0, smoothstep(.2, .85, cN.y)); diffuseColor.rgb *= 1.0 - cWt * .34; roughnessFactor = mix(roughnessFactor, .24 + cT.a * .2, cWt * .7);
` : ''}}
`;
const IBL_LITE = `#if defined( RE_IndirectDiffuse ) && defined( USE_ENVMAP ) && defined( STANDARD ) && defined( ENVMAP_TYPE_CUBE_UV )
  iblIrradiance += getIBLIrradiance( geometryNormal );
#endif`;

function patchShader(sh, m) {
  const k = m.cineKind || (m.isMeshStandardMaterial ? 'pbr' : 'flat'), own = !sh.fragmentShader.includes('#include <fog_fragment>');   // `haze` : brume propre au matériau
  if (sh._cine) return; sh._cine = true;
  Object.assign(sh.uniforms, CU);
  // visibilité du ciel : 4 lectures de la carte de couverture vue de dessus (ponts, tunnels)
  const COVER = `
{ vec3 cVq = -vViewPosition; vec3 cW0 = cameraPosition + (vec4(cVq, 0.0) * viewMatrix).xyz, cN0 = (vec4(normal, 0.0) * viewMatrix).xyz; vec2 cQ = (cW0.xz - uCovP.xy) * uCovP.zw + .5; float cEd = max(abs(cQ.x - .5), abs(cQ.y - .5));
  if (cEd < .49) { float cY = cW0.y - max(0.0, -cN0.y) * 1.6, cA = fract(52.9829189 * fract(dot(gl_FragCoord.xy + uFrm * 5.588238, vec2(.06711056, .00583715)))) * 6.2831853, cS = 0.0;
    for (int i = 0; i < 4; i++) { float r = .6 + float(i) * 1.9, a = cA + float(i) * 2.4; vec2 dr = vec2(cos(a), sin(a)); float s = dot(dr, cN0.xz); if (s < 0.0) dr -= 2.0 * s * cN0.xz / max(1e-3, dot(cN0.xz, cN0.xz)); float hh = texture2D(uCov, (cW0.xz + cN0.xz * .8 + dr * r - uCovP.xy) * uCovP.zw + .5).r; cS += smoothstep(1.7, .7, hh - cY); }
    cSky = mix(cS * .25, 1.0, smoothstep(.40, .49, cEd)); } }
`;
  let f = sh.fragmentShader;
  if (f.includes('#include <opaque_fragment>')) {
    f = f.replace('#include <common>', '#include <common>\nuniform float uWet; uniform float uRefl; uniform float uEmi; uniform sampler2D uDet; uniform highp sampler2D uCov; uniform vec4 uCovP; uniform float uSod; uniform float uFrm; float cRefl = 0.0; float cSky = 1.0;')
      .replace('#include <opaque_fragment>', `#include <opaque_fragment>${m.transparent ? '' : `\ngl_FragColor.a = ${own ? '2.0' : '1.0 - cRefl'};`}`);
    if (m.isMeshStandardMaterial) {
      f = f.replace('#include <lights_physical_fragment>', COVER + '#include <lights_physical_fragment>');
      const occ = `\n#if defined( USE_ENVMAP ) && defined( ENVMAP_TYPE_CUBE_UV )\niblIrradiance = iblIrradiance * (cSky * .93 + .07) + (1.0 - cSky) * mix(vec3(.30, .31, .32) * (1.0 - uSod), vec3(1.0, .80, .57), max(uSod, .35)) * (.42 + uSod * 1.05);\n${m.cineLite ? '' : 'radiance *= cSky * .9 + .1;\n#ifdef USE_CLEARCOAT\nclearcoatRadiance *= cSky * .9 + .1;\n#endif'}\n#endif\nirradiance *= cSky * .8 + .2;\n`;
      f = f.replace('#include <lights_fragment_maps>', '#include <lights_fragment_maps>' + occ);
      if (k === 'surf' || k === 'road') f = f.replace('#include <lights_physical_fragment>', SURF(k) + '#include <lights_physical_fragment>');
      if (m.cineWin) f = f.replace('totalEmissiveRadiance += rGlass * on * wc * (.35 + rA.rgb * 1.2) * uLamp * .85;', 'totalEmissiveRadiance += rGlass * on * wc * (.12 + .5 * rHash(cel * 2.3 + 5.0)) * (.5 + rA.rgb) * uLamp * .55;');
      if (m.cineLite) f = f.replace('#include <lights_fragment_maps>', IBL_LITE);
      if (m.cineEmi) f = f.replace('#include <lights_physical_fragment>', 'totalEmissiveRadiance *= uEmi;\n#include <lights_physical_fragment>');
    }
  }
  sh.fragmentShader = f.replace('#include <fog_fragment>', '');
}

// Même interface que `three`, avec des constructeurs de matériaux physiques. Les correctifs de nuanceurs
// du jeu (onBeforeCompile) restent appliqués en premier, puis viennent ceux du rendu cinéma.
export function cineThree(THREE) {
  CU.uDet.value = detailTexture(THREE);
  const wrap = (Base, tag, prep) => class extends Base {
    constructor(p = {}) { super(prep ? prep(p) : p); this._cineInit(p); }
    _cineInit(p) {
      this.cineTag = tag; this._user = null; this._key = null;
      // les correctifs peuvent s'enchaîner (prev = mat.onBeforeCompile) : le nôtre n'est appliqué qu'une fois, en dernier
      let depth = 0; const comp = (user) => (sh, r) => { depth++; try { if (user) user.call(this, sh, r); } finally { depth--; } if (!depth) patchShader(sh, this); };
      this._compile = comp(null); this._setUser = (f) => { this._user = f; this._compile = comp(f); };
      Object.defineProperty(this, 'onBeforeCompile', { configurable: true, get: () => this._compile, set: (f) => this._setUser(f) });
      Object.defineProperty(this, 'customProgramCacheKey', { configurable: true, get: () => () => ['cine', tag, this.cineKind, +!!this.cineLite, +!!this.cineEmi, +this.transparent, this._key ? this._key() : this._user ? this._user.toString() : ''].join('|'), set: (f) => { this._key = f; } });
      if (tag === 'L' || tag === 'P') { this.cineKind = 'surf'; this.cineEmi = !!p.emissive; if (tag === 'P') this.specular = new THREE.Color(p.specular ?? 0x111111); }
      if (this.blending === THREE.AdditiveBlending) this._add();
    }
    _add() { this.blending = THREE.CustomBlending; this.blendSrc = THREE.SrcAlphaFactor; this.blendDst = THREE.OneFactor; this.blendSrcAlpha = THREE.ZeroFactor; this.blendDstAlpha = THREE.OneFactor; }   // halos : ne touchent pas à l'alpha
    copy(s) { super.copy(s); this.cineKind = s.cineKind; this.cineLite = s.cineLite; this.cineEmi = s.cineEmi; if (s._user) this._setUser(s._user); this._key = s._key ?? null; return this; }
    get isCine() { return true; }
  };
  const toStd = (r) => (p) => { const q = { roughness: r, metalness: 0, ...p }; delete q.shininess; delete q.specular; return q; };
  const phong = (p) => { const n = p.shininess ?? 30, q = toStd(0)(p), sp = new THREE.Color(p.specular ?? 0x111111); q.roughness = Math.max(.1, Math.pow(2 / (n + 2), .32)); q.metalness = Math.min(.45, sp.g * 1.6) * (n > 60 ? 1 : .35); return q; };
  return {
    ...THREE,
    MeshLambertMaterial: wrap(THREE.MeshStandardMaterial, 'L', toStd(.88)),
    MeshPhongMaterial: wrap(THREE.MeshStandardMaterial, 'P', phong),
    MeshStandardMaterial: wrap(THREE.MeshStandardMaterial, 'S'),
    MeshPhysicalMaterial: wrap(THREE.MeshPhysicalMaterial, 'H'),
    MeshBasicMaterial: wrap(THREE.MeshBasicMaterial, 'B'),
    SpriteMaterial: wrap(THREE.SpriteMaterial, 'Q'),
    PointsMaterial: wrap(THREE.PointsMaterial, 'T'),
  };
}

// ---------------------------------------------------------------- carte de couverture (vue de dessus, refaite tous les 24 m)
export class CoverMap {
  constructor(T, renderer) {
    this.T = T; this.r = renderer; this.span = 330; const N = this.N = 512;
    this.rt = new T.WebGLRenderTarget(N, N, { type: T.HalfFloatType, format: T.RGBAFormat, minFilter: T.NearestFilter, magFilter: T.NearestFilter, generateMipmaps: false, depthBuffer: true });
    this.cam = new T.OrthographicCamera(-this.span / 2, this.span / 2, this.span / 2, -this.span / 2, 1, 400); this.cam.layers.set(5);
    this.mat = new T.ShaderMaterial({ side: T.DoubleSide, vertexShader: 'varying float vY; void main() { vec4 w = modelMatrix * vec4(position, 1.0); vY = w.y; gl_Position = projectionMatrix * viewMatrix * w; }', fragmentShader: 'varying float vY; void main() { gl_FragColor = vec4(vY, 0.0, 0.0, 1.0); }' });
    CU.uCov.value = this.rt.texture; CU.uCovP.value = new T.Vector4(1e9, 0, 1 / this.span, -1 / this.span); this.at = null; this.n = -1;
  }
  update(scene, chunks, mats, x, z, dx, dz) {
    const cx = x + dx * 105, cz = z + dz * 105, a = this.at; if (a && this.n === chunks.size && Math.hypot(a[0] - cx, a[1] - cz) < 24) return; this.at = [cx, cz]; this.n = chunks.size;
    const T = this.T, r = this.r, c = this.cam; for (const [, k] of chunks) if (!k._cov) { k._cov = 1; k.group.traverse((o) => { if (o.isMesh && !o.isInstancedMesh && mats.has(o.material)) o.layers.enable(5); }); }
    c.position.set(cx, 200, cz); c.up.set(0, 0, -1); c.lookAt(cx, 0, cz); c.updateMatrixWorld();
    const cc = r.getClearColor(this._c || (this._c = new T.Color())).clone(), ca = r.getClearAlpha(), sh = r.shadowMap.autoUpdate, ac = r.autoClear, ov = scene.overrideMaterial, bg = scene.background; scene.overrideMaterial = this.mat; scene.background = null; r.shadowMap.autoUpdate = false; r.autoClear = false; r.setRenderTarget(this.rt); r.clear(true, true, false); { const gl = r.getContext(); gl.clearBufferfv(gl.COLOR, 0, [-1000, 0, 0, 1]); }
    r.render(scene, c); r.setRenderTarget(null); r.setClearColor(cc, ca); scene.overrideMaterial = ov; scene.background = bg; r.shadowMap.autoUpdate = sh; r.autoClear = ac; CU.uCovP.value.set(cx, cz, 1 / this.span, -1 / this.span);
  }
}

// ---------------------------------------------------------------- éclairage par HDRI
export class CineEnv {
  constructor(T) {
    this.T = T; this.names = ['day', 'overcast', 'evening', 'night', 'studio']; this.tex = {};
    this.scene = new T.Scene();
    this.mat = new T.ShaderMaterial({
      side: T.BackSide, depthWrite: false, fog: false,
      uniforms: { a: uni(null), b: uni(null), c: uni(null), d: uni(null), w: uni(new T.Vector4(1, 0, 0, 0)), tint: uni(new T.Color(1, 1, 1)), gnd: uni(new T.Color(.1, .1, .1)), az: uni(0), k: uni(1) },
      vertexShader: 'varying vec3 vP; void main(){ vP = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: `varying vec3 vP; uniform sampler2D a, b, c, d; uniform vec4 w; uniform vec3 tint, gnd; uniform float az, k;
vec3 dec(vec3 v) { return v * v * v * 8.0; }
void main() { vec3 n = normalize(vP); vec2 uv = vec2(fract((atan(n.z, n.x) - az) * .15915494 + .5), acos(clamp(-n.y, -1.0, 1.0)) * .31830989);
  vec3 q = dec(textureLod(a, uv, 0.0).rgb) * w.x + dec(textureLod(b, uv, 0.0).rgb) * w.y + dec(textureLod(c, uv, 0.0).rgb) * w.z + dec(textureLod(d, uv, 0.0).rgb) * w.w;
  q = mix(vec3(dot(q, vec3(.2126, .7152, .0722))), q, 1.0 - .78 * min(1.0, w.x * 1.8)); q *= mix(vec3(1.0), tint, smoothstep(-.02, .12, n.y)); q = mix(q, gnd, smoothstep(.02, -.25, n.y) * .75);
  gl_FragColor = vec4(q * k, 1.0); }`,
    });
    const m = new T.Mesh(new T.SphereGeometry(50, 32, 20), this.mat); m.frustumCulled = false; this.scene.add(m);
  }
  async load() {
    const T = this.T;
    await Promise.all(this.names.map((n) => new Promise((ok, ko) => { const i = new Image(); i.onload = () => { const t = new T.Texture(i); t.wrapS = T.RepeatWrapping; t.minFilter = t.magFilter = T.LinearFilter; t.generateMipmaps = false; t.needsUpdate = true; this.tex[n] = t; ok(); }; i.onerror = () => ko(new Error('HDRI ' + n)); i.src = 'assets/hdri/' + n + '.webp'; })));
    const u = this.mat.uniforms; u.a.value = this.tex.day; u.b.value = this.tex.overcast; u.c.value = this.tex.evening; u.d.value = this.tex.night;
  }
  // amb : Ambience — poids des HDRI selon la hauteur du soleil, la pluie et le brouillard
  update(amb) {
    const u = this.mat.uniforms, c = amb.cur, e = amb.elevation ?? 1, sm = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
    const day = sm(.08, .34, e), night = sm(.02, -.14, e), eve = Math.max(0, 1 - day - night), gray = Math.min(1, Math.max(c.rain || 0, (c.snow || 0) * .85, amb.fogAmt || 0, amb.seineFog || 0));
    u.w.value.set(day * (1 - gray) * .56, (day * .60 + eve * .26) * gray, eve * (1 - gray) * .34, night * .05);
    const s = amb.skyMat.uniforms, hor = s.hor.value, top = s.top.value, mx = Math.max(.02, (hor.r + hor.g + hor.b + top.r + top.g + top.b) / 6);
    u.tint.value.setRGB((hor.r + top.r) / 2 / mx, (hor.g + top.g) / 2 / mx, (hor.b + top.b) / 2 / mx).lerp(this._w || (this._w = new this.T.Color(1, 1, 1)), .55);
    const sun = amb.sun, l = Math.min(1, (c.sunInt || 0) / 4.3) * Math.max(0, e);
    u.gnd.value.setRGB(.105, .102, .097).multiplyScalar(day * (.55 + 1.1 * l) + eve * .55 + .05); u.gnd.value.r += night * .02 * (c.lamps || 0); u.gnd.value.g += night * .013 * (c.lamps || 0);
    const d = s.sunDir.value; u.az.value = Math.atan2(d.z, d.x); u.k.value = 1; void sun;
    return this.scene;
  }
  studio() { const u = this.mat.uniforms, keep = [u.a.value, u.w.value.clone(), u.tint.value.clone(), u.gnd.value.clone()]; u.a.value = this.tex.studio; u.w.value.set(1.25, 0, 0, 0); u.tint.value.setRGB(1, 1, 1); u.gnd.value.setRGB(.05, .052, .06); return () => { u.a.value = keep[0]; u.w.value.copy(keep[1]); u.tint.value.copy(keep[2]); u.gnd.value.copy(keep[3]); }; }
}

// ---------------------------------------------------------------- chaîne de post-traitement
const VS = `out vec2 vUv; void main() { vec2 p = vec2(float((gl_VertexID << 1) & 2), float(gl_VertexID & 2)); vUv = p; gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0); }`;
const HEAD = `precision highp float; precision highp int; precision highp sampler2D; in vec2 vUv; out vec4 o;
float lum(vec3 c) { return dot(c, vec3(.2126, .7152, .0722)); }
float ign(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }
`;
const DEPTH = `uniform sampler2D tDepth; uniform vec2 uNF; uniform vec2 uTan;
float lin(float d) { return uNF.x * uNF.y / (uNF.y - d * (uNF.y - uNF.x)); }
float zAt(vec2 uv) { return lin(textureLod(tDepth, uv, 0.0).r); }
vec3 vpos(vec2 uv, float z) { return vec3((uv * 2.0 - 1.0) * uTan * z, -z); }
vec2 toUv(vec3 p) { return p.xy / (-p.z * uTan) * .5 + .5; }
vec3 nrm(vec2 uv, vec3 P, vec2 px) { vec3 l = P - vpos(uv - vec2(px.x, 0.0), zAt(uv - vec2(px.x, 0.0))), r = vpos(uv + vec2(px.x, 0.0), zAt(uv + vec2(px.x, 0.0))) - P, d = P - vpos(uv - vec2(0.0, px.y), zAt(uv - vec2(0.0, px.y))), u = vpos(uv + vec2(0.0, px.y), zAt(uv + vec2(0.0, px.y))) - P;
  return normalize(cross(abs(l.z) < abs(r.z) ? l : r, abs(d.z) < abs(u.z) ? d : u)); }
`;
const FS = {
  // occlusion ambiante à deux échelles + ombres de contact (marche vers le soleil dans la profondeur)
  ao: DEPTH + `uniform vec2 uPx; uniform vec3 uSun; uniform float uSunK, uFr, uContact;
void main() { float z = zAt(vUv); if (z > 240.0) { o = vec4(1.0, 1.0, 1.0, 1.0); return; }
  vec3 P = vpos(vUv, z), N = nrm(vUv, P, uPx); float n0 = ign(gl_FragCoord.xy + uFr * 5.588238), a0 = n0 * 6.2831853, s = 0.0, wT = 0.0;
  for (int i = 0; i < AO_N; i++) { float f = (float(i) + .5) / float(AO_N); float R = (i & 1) == 0 ? .55 : 2.6; float rs = min(R / z / uTan.y * .5, .22) * sqrt(f) + uPx.y * 1.5; float a = a0 + float(i) * 2.3999632;
    vec2 u2 = vUv + vec2(cos(a) * rs * uTan.y / uTan.x, sin(a) * rs); vec3 v = vpos(u2, zAt(u2)) - P; float vv = dot(v, v); s += max(0.0, dot(v, N) - .015 - z * .0018) / (sqrt(vv) + .02) * max(0.0, 1.0 - vv / (R * R)); wT += 1.0; }
  float ao = clamp(1.0 - s / wT * 2.1, 0.0, 1.0); ao = mix(ao, 1.0, smoothstep(90.0, 240.0, z));
  float ct = 1.0; float nl = dot(N, uSun);
  if (uContact > 0.0 && uSunK > .02 && z < 70.0 && nl > .05) { float L = .35 + z * .022; vec3 st = uSun * L / float(CT_N); vec3 q = P + N * (.012 + z * .0012) + st * ign(gl_FragCoord.yx + uFr * 3.13);
    for (int i = 0; i < CT_N; i++) { vec2 uq = toUv(q); float dz = -q.z - zAt(uq); if (dz > .02 + z * .0012 && dz < .45 + z * .012) { ct = float(i) / float(CT_N) * .5; break; } q += st; }
    ct = mix(ct, 1.0, smoothstep(35.0, 70.0, z)); }
  o = vec4(ao, ct, fract(z / 256.0 * 255.0), floor(z / 256.0 * 255.0) / 255.0); }`,
  blur: `uniform sampler2D tA; uniform vec2 uPx; float dz(vec4 v) { return v.a * 256.0 + v.b / 255.0 * 256.0; }
void main() { vec4 c = texture(tA, vUv); float z = dz(c), w = 1.0; vec2 s = c.xy; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { if (x == 0 && y == 0) continue; vec4 q = texture(tA, vUv + vec2(x, y) * uPx * 1.5); float k = exp(-abs(dz(q) - z) / (.05 + z * .02)); s += q.xy * k; w += k; } o = vec4(s / w, c.ba); }`,
  // réflexions écran : uniquement les pixels marqués (chaussée et flaques mouillées)
  ssr: DEPTH + `uniform sampler2D tC; uniform vec2 uPx; uniform vec3 uUp; uniform float uFr;
void main() { float k = 1.0 - texture(tC, vUv).a; if (k < .02) { o = vec4(0.0); return; }
  float z = zAt(vUv); vec3 P = vpos(vUv, z), V = normalize(P); float n0 = ign(gl_FragCoord.xy + uFr * 5.588238), n1 = ign(gl_FragCoord.yx + uFr * 7.13);
  vec3 N = normalize(uUp + (vec3(n0, n1, fract(n0 + n1)) - .5) * mix(.055, .006, k) * min(1.0, 14.0 / z)); vec3 R = reflect(V, N); if (R.z > .2) { o = vec4(0.0); return; }
  float t = .12 + z * .01, tp = 0.0, hit = 0.0; vec2 u2 = vUv; t *= .7 + n1 * .6;
  for (int i = 0; i < SSR_N; i++) { vec3 q = P + R * t; u2 = toUv(q); if (u2.x < 0.0 || u2.x > 1.0 || u2.y > 1.0 || u2.y < 0.0) break; float zs = zAt(u2), d = -q.z - zs; if (d > 0.0 && d < (t - tp) * 1.6 + .35) { hit = 1.0; break; } tp = t; t = t * 1.27 + .06; }
  if (hit < .5) { o = vec4(0.0); return; }
  float a = tp, b = t; for (int i = 0; i < 4; i++) { float m = (a + b) * .5; vec3 q = P + R * m; if (-q.z - zAt(toUv(q)) > 0.0) b = m; else a = m; } u2 = toUv(P + R * b);
  vec2 e = smoothstep(vec2(0.0), vec2(.09), u2) * smoothstep(vec2(0.0), vec2(.09), 1.0 - u2); float F = .02 + .98 * pow(1.0 - max(0.0, dot(-V, uUp)), 5.0);
  vec3 c = min(textureLod(tC, u2, 0.0).rgb, vec3(12.0)); o = vec4(c, clamp(k * F * e.x * e.y * 1.15, 0.0, 1.0)); }`,
  // recomposition : occlusion, contact, réflexions, perspective atmosphérique
  comp: DEPTH + `uniform sampler2D tC, tA, tR; uniform vec2 uHalf; uniform vec3 uSun, uSunC, uFogC, uHorC; uniform vec4 uFog; uniform float uSunK, uSsr, uAo, uSkyK; uniform mat3 uRot;
void main() { vec4 c = texture(tC, vUv); float d = textureLod(tDepth, vUv, 0.0).r, z = lin(d); vec3 col = c.rgb;
  if (uSsr > .5 && c.a < .98) { vec4 r = texture(tR, vUv); col = mix(col, r.rgb, r.a); }
  if (uAo > .5 && z < 240.0) { vec2 g = vUv / uHalf - .5, f = fract(g); vec2 b = (floor(g) + .5) * uHalf; vec2 s = vec2(0.0); float w = 1e-4;
    for (int i = 0; i < 4; i++) { vec2 q = vec2(i & 1, i >> 1); vec4 t = textureLod(tA, b + q * uHalf, 0.0); float zz = t.a * 256.0 + t.b / 255.0 * 256.0; vec2 l = mix(1.0 - f, f, q); float k = (l.x * l.y + .02) * exp(-abs(zz - z) / (.04 + z * .02)); s += t.xy * k; w += k; } s /= w; if (w < .003) s = vec2(1.0);
    float br = smoothstep(1.2, 5.0, lum(col)); vec3 aoc = pow(vec3(s.x), vec3(1.0) - clamp(col, 0.0, .7) * .35); col *= mix(aoc, vec3(1.0), br); col *= mix(1.0, mix(.42, 1.0, s.y), uSunK * (1.0 - br)); }
  if (d < 1.0 && c.a < 1.5) { vec3 V = vpos(vUv, z); float D = length(V); vec3 wd = uRot * (V / D); float dy = wd.y * D;
    float tau = pow(max(0.0, D - uFog.x) * 1.22 / uFog.y, 2.0); float hh = abs(dy) < 1.0 ? 1.0 : (1.0 - exp(-dy / 95.0)) / (dy / 95.0); tau *= clamp(hh, .25, 1.6);
    vec3 Tr = exp(-tau * vec3(.90, 1.0, 1.13)); float mu = max(0.0, dot(normalize(V), uSun)); float hg = .51 / pow(1.49 - 1.4 * mu, 1.5) * .045;
    vec3 ins = mix(uFogC, uHorC, .25) + uSunC * uFog.z * (hg + .05); col = col * Tr + ins * (1.0 - Tr); }
  else if (d >= 1.0) { col = max(vec3(0.0), mix(vec3(lum(col)), col, 1.32)) * uSkyK; }
  o = vec4(min(max(col, 0.0), vec3(60.0)), 1.0); }`,
  // vélocité : caméra (reprojection) ; la profondeur linéaire accompagne le vecteur
  vel: DEPTH + `uniform mat4 uRe; uniform float uNear;
void main() { float d = textureLod(tDepth, vUv, 0.0).r, z = lin(d); vec4 q = uRe * vec4(vUv * 2.0 - 1.0, d * 2.0 - 1.0, 1.0); vec2 p = q.xy / q.w * .5 + .5; vec2 v = vUv - p; if (z < uNear) v = vec2(0.0); o = vec4(clamp(v, -.5, .5), z, 0.0); }`,
  taa: `uniform sampler2D tC, tH, tV; uniform vec2 uPx, uVpx; uniform float uReset;
vec3 tm(vec3 c) { return c / (1.0 + lum(c)); } vec3 it(vec3 c) { return c / max(1e-4, 1.0 - lum(c)); }
vec3 yc(vec3 c) { return vec3(dot(c, vec3(.25, .5, .25)), dot(c, vec3(.5, 0.0, -.5)), dot(c, vec3(-.25, .5, -.25))); } vec3 cy(vec3 c) { float t = c.x - c.z; return vec3(t + c.y, c.x + c.z, t - c.y); }
vec3 hist(vec2 uv) { vec2 s = 1.0 / uPx, p = uv * s, t = floor(p - .5) + .5, f = p - t; vec2 w0 = f * (-.5 + f * (1.0 - .5 * f)), w1 = 1.0 + f * f * (-2.5 + 1.5 * f), w2 = f * (.5 + f * (2.0 - 1.5 * f)), w3 = f * f * (-.5 + .5 * f), w12 = w1 + w2; vec2 a = (t - 1.0) * uPx, b = (t + w2 / w12) * uPx, c = (t + 2.0) * uPx;
  vec4 r = vec4(texture(tH, vec2(b.x, a.y)).rgb, 1.0) * (w12.x * w0.y) + vec4(texture(tH, vec2(a.x, b.y)).rgb, 1.0) * (w0.x * w12.y) + vec4(texture(tH, b).rgb, 1.0) * (w12.x * w12.y) + vec4(texture(tH, vec2(c.x, b.y)).rgb, 1.0) * (w3.x * w12.y) + vec4(texture(tH, vec2(b.x, c.y)).rgb, 1.0) * (w12.x * w3.y); return max(r.rgb / r.a, 0.0); }
void main() { vec3 c = texture(tC, vUv).rgb; if (uReset > .5) { o = vec4(c, 1.0); return; }
  vec3 v = texture(tV, vUv).xyz; for (int i = 0; i < 4; i++) { vec3 q = texture(tV, vUv + vec2((i & 1) * 2 - 1, (i >> 1) * 2 - 1) * uVpx).xyz; if (q.z < v.z) v = q; }
  vec2 h = vUv - v.xy; vec3 y = yc(tm(c)), m = y, m2 = y * y;
  for (int i = 0; i < 8; i++) { vec2 q = i < 4 ? vec2((i & 1) * 2 - 1, (i >> 1) * 2 - 1) : i == 4 ? vec2(1, 0) : i == 5 ? vec2(-1, 0) : i == 6 ? vec2(0, 1) : vec2(0, -1); vec3 s = yc(tm(texture(tC, vUv + q * uPx).rgb)); m += s; m2 += s * s; }
  m /= 9.0; vec3 sg = sqrt(max(vec3(0.0), m2 / 9.0 - m * m)); float sp = length(v.xy / uPx);
  if (h.x < 0.0 || h.y < 0.0 || h.x > 1.0 || h.y > 1.0) { o = vec4(it(cy(mix(y, m, .5))), 1.0); return; }
  vec3 H = yc(tm(hist(h))), e = sg * mix(1.35, .75, clamp(sp / 12.0, 0.0, 1.0)) + 1e-4, r = H - m, ma = abs(r / e); float mx = max(ma.x, max(ma.y, ma.z)); if (mx > 1.0) H = m + r / mx;
  float a = mix(.075, .42, clamp((sp - 1.0) / 9.0, 0.0, 1.0)); a = mix(a, .3, clamp((mx - 2.0) * .12, 0.0, 1.0)); o = vec4(max(it(cy(mix(H, y, a))), 0.0), 1.0); }`,
  down: `uniform sampler2D tC; uniform vec2 uPx; uniform float uFirst;
vec3 s(vec2 q) { vec3 c = texture(tC, vUv + q * uPx).rgb; return uFirst > .5 ? c / (1.0 + lum(c) * .12) : c; }
void main() { vec3 a = s(vec2(0.0)) * .25 + (s(vec2(-1, -1)) + s(vec2(1, -1)) + s(vec2(-1, 1)) + s(vec2(1, 1))) * .125 + (s(vec2(-2, 0)) + s(vec2(2, 0)) + s(vec2(0, -2)) + s(vec2(0, 2))) * .0625; o = vec4(a, 1.0); }`,
  up: `uniform sampler2D tC, tB; uniform vec2 uPx; uniform float uK;
void main() { vec3 a = texture(tC, vUv).rgb * .25; for (int i = 0; i < 4; i++) { vec2 q = vec2((i & 1) * 2 - 1, (i >> 1) * 2 - 1); a += texture(tC, vUv + q * uPx).rgb * .0625 + texture(tC, vUv + (i < 2 ? vec2(q.x, 0.0) : vec2(0.0, q.x)) * uPx).rgb * .125; } o = vec4(mix(texture(tB, vUv).rgb, a, uK), 1.0); }`,
  // rayons de soleil : ciel visible étiré depuis la position du soleil à l'écran
  rays: `uniform sampler2D tC, tV; uniform vec2 uSp; uniform float uFr;
void main() { vec2 st = (uSp - vUv) / 22.0; vec2 p = vUv + st * ign(gl_FragCoord.xy + uFr * 5.588238); float s = 0.0, w = 1.0; for (int i = 0; i < 22; i++) { float sk = step(3000.0, texture(tV, p).z); vec2 e = (p - uSp) * vec2(1.6, 1.0); s += sk * w * exp(-dot(e, e) * 9.0); w *= .955; p += st; } o = vec4(vec3(s / 14.0), 1.0); }`,
  lum: `uniform sampler2D tC, tP; uniform float uA, uReset; void main() { float s = 0.0, w = 0.0; for (int y = 0; y < 5; y++) for (int x = 0; x < 7; x++) { vec2 q = (vec2(x, y) + .5) / vec2(7.0, 5.0); float k = 1.0 - .6 * length(q - vec2(.5, .42)); s += log(clamp(lum(texture(tC, q).rgb), 1e-4, 1.2)) * k; w += k; } s /= w; float p = texture(tP, vec2(.5)).r; o = vec4(uReset > .5 ? s : mix(p, s, uA), 0.0, 0.0, 1.0); }`,
  // sortie : flou de mouvement, halo, exposition, ACES, étalonnage, netteté, grain
  fin: `uniform sampler2D tC, tV, tB, tL, tR; uniform vec2 uPx; uniform vec3 uRay; uniform float uMb, uExp, uFr, uBloom, uSharp, uVig, uNight;
vec3 aces(vec3 c) { c *= uExp / .6; const mat3 A = mat3(.59719, .07600, .02840, .35458, .90834, .13383, .04823, .01566, .83777), B = mat3(1.60475, -.10208, -.00327, -.53108, 1.10813, -.07276, -.07367, -.00605, 1.07602); c = A * c; vec3 a = c * (c + .0245786) - .000090537, b = c * (.983729 * c + .4329510) + .238081; return clamp(B * (a / b), 0.0, 1.0); }
vec3 tm(vec3 c) { return c / (1.0 + lum(c)); }
void main() { vec3 c = texture(tC, vUv).rgb, vz = texture(tV, vUv).xyz; vec2 v = vz.xy * uMb; float L = length(v / uPx), n = ign(gl_FragCoord.xy + uFr * 5.588238);
  float mxl = 34.0; if (L > mxl) v *= mxl / L;
  if (L > 1.2) { vec3 s = c; float w = 1.0; for (int i = 0; i < MB_N; i++) { float t = (float(i) + n) / float(MB_N) - .5; vec2 p = vUv + v * t; vec3 q = texture(tV, p).xyz; float k = max(step(vz.z - .6, q.z), smoothstep(.25, .8, length(q.xy) * uMb / max(1e-6, length(v)))); if (q.z < vz.z - .6 && length(q.xy) * uMb < length(v) * .3) k = 0.0; s += texture(tC, p).rgb * k; w += k; } c = s / w; }
  else { vec3 a = tm(texture(tC, vUv + vec2(uPx.x, 0.0)).rgb), b = tm(texture(tC, vUv - vec2(uPx.x, 0.0)).rgb), d = tm(texture(tC, vUv + vec2(0.0, uPx.y)).rgb), e = tm(texture(tC, vUv - vec2(0.0, uPx.y)).rgb), m = tm(c); vec3 lo = min(m, min(min(a, b), min(d, e))), hi = max(m, max(max(a, b), max(d, e))); vec3 r = clamp(m + (m * 4.0 - a - b - d - e) * uSharp, lo - (hi - lo) * .08, hi + (hi - lo) * .08); r = max(r, 0.0); c = r / max(.02, 1.0 - lum(r)); }
  c = mix(c, texture(tB, vUv).rgb, uBloom); c += uRay * texture(tR, vUv).r;
  c = aces(c * exp(texture(tL, vec2(.5)).g)); vec2 q = vUv - .5; c *= 1.0 - uVig * smoothstep(.25, .95, dot(q, q) * 2.0);
  float l = lum(c); c = mix(vec3(l), c, 1.06); { float l1 = mix(l, l * l * (3.0 - 2.0 * l), .34); vec3 k1 = c * (l1 / max(l, 1e-3)), k2 = mix(c, c * c * (3.0 - 2.0 * c), .34); c = min(mix(k1, k2, .4), 1.0); } c += (vec3(-.006, 0.0, .010) * (1.0 - l) + vec3(.012, .004, -.010) * l) * smoothstep(.0, .12, l);
  c = clamp(c, 0.0, 1.0); c = mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - .055, step(.0031308, c)); c += (n - .5) * mix(.016, .028, uNight) * (1.0 - l * .6); o = vec4(c, 1.0); }`,
  expo: `uniform sampler2D tC; uniform float uKey, uMin, uMax, uPw; void main() { float a = texture(tC, vec2(.5)).r; float e = (log(uKey) - a) * uPw; o = vec4(a, clamp(e, log(uMin), log(uMax)), 0.0, 1.0); }`,
  copy: `uniform sampler2D tC; void main() { o = texture(tC, vUv); }`,
};
// boîtes de vélocité des véhicules : chaque pixel situé dans la boîte reprend le mouvement rigide du véhicule
const BOX_VS = `precision highp float; in vec3 position; in mat4 aInv; in mat4 aCur; in mat4 aPrev; flat out mat4 vInv; flat out mat4 vPrev; uniform float uGrow; void main() { vInv = aInv; vPrev = aPrev; gl_Position = aCur * vec4(position * vec3(uGrow, 1.02 + (uGrow - 1.02) * .4, 1.02 + (uGrow - 1.02) * .5), 1.0); }`;
const BOX_FS = `precision highp float; precision highp sampler2D; flat in mat4 vInv; flat in mat4 vPrev; out vec4 o; uniform vec2 uRes;
${DEPTH}void main() { vec2 uv = gl_FragCoord.xy / uRes; float z = zAt(uv); vec3 p = (vInv * vec4(vpos(uv, z), 1.0)).xyz; if (any(greaterThan(abs(p), vec3(1.0)))) discard; vec4 q = vPrev * vec4(p, 1.0); o = vec4(clamp(uv - (q.xy / q.w * .5 + .5), -.5, .5), z, 1.0); }`;

// ombre de dessous de caisse : occlusion analytique sous chaque véhicule, multipliée dans l'occlusion ambiante
const UND_FS = `precision highp float; precision highp sampler2D; flat in mat4 vInv; flat in mat4 vPrev; out vec4 o; uniform vec2 uRes;
${DEPTH}void main() { vec2 uv = gl_FragCoord.xy / uRes; vec3 p = (vInv * vec4(vpos(uv, zAt(uv)), 1.0)).xyz; float g = smoothstep(.62, .9, -p.y) * smoothstep(1.55, 1.2, -p.y); float k = smoothstep(1.42, .78, abs(p.x)) * smoothstep(1.2, .9, abs(p.z)) * g; o = vec4(1.0 - .9 * k, 1.0, 1.0, 1.0); }`;

const TIERS = {
  high: { ao: 1, contact: 1, ssr: 1, mb: 8, AO_N: 10, CT_N: 10, SSR_N: 22 },
  med: { ao: 1, contact: 1, ssr: 1, mb: 6, AO_N: 7, CT_N: 7, SSR_N: 16 },
  low: { ao: 0, contact: 0, ssr: 0, mb: 4, AO_N: 6, CT_N: 6, SSR_N: 12 },
};
const HALTON = Array.from({ length: 8 }, (_, i) => { const h = (n, b) => { let f = 1, r = 0; while (n > 0) { f /= b; r += f * (n % b); n = Math.floor(n / b); } return r; }; return [h(i + 1, 2) - .5, h(i + 1, 3) - .5]; });

export class CinePipeline {
  static supported(gl) {
    if (!gl.getExtension('EXT_color_buffer_float') && !gl.getExtension('EXT_color_buffer_half_float')) return false;
    const t = gl.createTexture(), f = gl.createFramebuffer(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA16F, 4, 4); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0);
    const ok = gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE; gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.bindTexture(gl.TEXTURE_2D, null); gl.deleteFramebuffer(f); gl.deleteTexture(t); return ok;
  }
  constructor(T, renderer) {
    this.T = T; this.r = renderer; this.scale = 1; this.tier = TIERS.high; this.fr = 0; this.reset = true; this.opts = { taa: 1, mb: 0,   // v44 : flou de mouvement retiré (demande de Daryl)
      bloom: 1, ao: 1, ssr: 1 };
    this.cam = new T.Camera(); this.fs = new T.Scene(); const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(9), 3)); this.tri = new T.Mesh(g); this.tri.frustumCulled = false; this.fs.add(this.tri);
    this.pv = new T.Matrix4(); this.boxes = []; this.mat = {};
    const mk = (n, u, defs = {}) => (this.mat[n] = new T.RawShaderMaterial({ glslVersion: T.GLSL3, vertexShader: 'precision highp float;\n' + VS, fragmentShader: HEAD + FS[n], uniforms: u, defines: defs, depthTest: false, depthWrite: false, blending: T.NoBlending }));
    const v2 = () => uni(new T.Vector2()), v3 = () => uni(new T.Vector3()), D = this.D = { tDepth: uni(null), uNF: v2(), uTan: v2() }, S = this.S = { uSun: v3(), uSunK: uni(0), uFr: uni(0) };
    mk('ao', { ...D, ...S, uPx: v2(), uContact: uni(1) }, { AO_N: 10, CT_N: 10 }); mk('blur', { tA: uni(null), uPx: v2() });
    mk('ssr', { ...D, uFr: S.uFr, tC: uni(null), uPx: v2(), uUp: v3() }, { SSR_N: 22 });
    mk('comp', { ...D, ...S, tC: uni(null), tA: uni(null), tR: uni(null), uHalf: v2(), uSunC: uni(new T.Color()), uFogC: uni(new T.Color()), uHorC: uni(new T.Color()), uFog: uni(new T.Vector4()), uSsr: uni(0), uAo: uni(1), uSkyK: uni(1), uRot: uni(new T.Matrix3()) });
    mk('vel', { ...D, uRe: uni(new T.Matrix4()), uNear: uni(0) }); mk('taa', { tC: uni(null), tH: uni(null), tV: uni(null), uPx: v2(), uVpx: v2(), uReset: uni(1) });
    mk('down', { tC: uni(null), uPx: v2(), uFirst: uni(0) }); mk('up', { tC: uni(null), tB: uni(null), uPx: v2(), uK: uni(.6) });
    mk('rays', { tC: uni(null), tV: uni(null), uSp: v2(), uFr: S.uFr }); mk('lum', { tC: uni(null), tP: uni(null), uA: uni(.05), uReset: uni(1) }); mk('expo', { tC: uni(null), uKey: uni(.2), uMin: uni(.6), uMax: uni(2), uPw: uni(.5) });
    mk('fin', { tC: uni(null), tV: uni(null), tB: uni(null), tL: uni(null), tR: uni(null), uPx: v2(), uRay: uni(new T.Color()), uMb: uni(0), uExp: uni(1), uFr: S.uFr, uBloom: uni(.05), uSharp: uni(.16), uVig: uni(.22), uNight: uni(0) }, { MB_N: 8 });
    // vélocité des véhicules
    const CAP = this.CAP = 40, bg = new T.InstancedBufferGeometry(), src = new T.BoxGeometry(2, 2, 2); bg.index = src.index; bg.setAttribute('position', src.attributes.position); this.bA = {};
    // matrices en colonnes : un attribut mat4 = 4 emplacements, déclarés via InstancedBufferAttribute de taille 16
    for (const n of ['aInv', 'aCur', 'aPrev']) { const a = new T.InstancedBufferAttribute(new Float32Array(CAP * 16), 16); a.setUsage(T.DynamicDrawUsage); this.bA[n] = a; bg.setAttribute(n, a); }
    this.boxMesh = new T.Mesh(bg, new T.RawShaderMaterial({ glslVersion: T.GLSL3, vertexShader: BOX_VS, fragmentShader: BOX_FS, uniforms: { ...D, uRes: v2(), uGrow: uni(1.02) }, side: T.BackSide, depthTest: false, depthWrite: false, blending: T.NoBlending })); this.velMat = this.boxMesh.material;
    this.undMat = new T.RawShaderMaterial({ glslVersion: T.GLSL3, vertexShader: BOX_VS, fragmentShader: UND_FS, uniforms: { ...D, uRes: v2(), uGrow: uni(1.45) }, side: T.BackSide, depthTest: false, depthWrite: false, transparent: true, blending: T.CustomBlending, blendSrc: T.ZeroFactor, blendDst: T.SrcColorFactor, blendSrcAlpha: T.ZeroFactor, blendDstAlpha: T.OneFactor }); this.boxMesh.frustumCulled = false; this.bs = new T.Scene(); this.bs.add(this.boxMesh);
    this._a = new T.Matrix4(); this._b = new T.Matrix4(); this._c = new T.Matrix4(); this._d = new T.Matrix4(); this._v = new T.Vector3(); this._s = new T.Vector2(); this.prevCam = new T.Vector3(1e9, 0, 0);
    this.black = new T.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); this.black.needsUpdate = true;
  }
  setTier(n) { const t = TIERS[n] || TIERS.high; if (t === this.tier) return; this.tier = t; const d = (m, o) => { Object.assign(this.mat[m].defines, o); this.mat[m].needsUpdate = true; }; d('ao', { AO_N: t.AO_N, CT_N: t.CT_N }); d('ssr', { SSR_N: t.SSR_N }); d('fin', { MB_N: t.mb }); }
  rt(w, h, o = {}) { const T = this.T; return new T.WebGLRenderTarget(Math.max(1, w), Math.max(1, h), { type: T.HalfFloatType, format: T.RGBAFormat, minFilter: T.LinearFilter, magFilter: T.LinearFilter, depthBuffer: false, stencilBuffer: false, generateMipmaps: false, ...o }); }
  size() {
    const T = this.T, c = this.r.getDrawingBufferSize(this._s), W = Math.max(16, Math.round(c.x * this.scale / 2) * 2), H = Math.max(16, Math.round(c.y * this.scale / 2) * 2);
    if (this.W === W && this.H === H) return; this.dispose(); this.W = W; this.H = H; this.reset = true; const w2 = W >> 1, h2 = H >> 1;
    this.scn = this.rt(W, H, { depthBuffer: true, minFilter: T.NearestFilter, magFilter: T.NearestFilter }); this.scn.depthTexture = new T.DepthTexture(W, H, T.UnsignedIntType); this.scn.depthTexture.minFilter = this.scn.depthTexture.magFilter = T.NearestFilter;
    this.hdr = this.rt(W, H); this.hA = this.rt(W, H); this.hB = this.rt(W, H); this.aoA = this.rt(w2, h2, { type: T.UnsignedByteType, minFilter: T.NearestFilter, magFilter: T.NearestFilter }); this.aoB = this.rt(w2, h2, { type: T.UnsignedByteType, minFilter: T.NearestFilter, magFilter: T.NearestFilter });
    this.ssr = this.rt(w2, h2); this.v = this.rt(w2, h2, { minFilter: T.NearestFilter, magFilter: T.NearestFilter }); this.ray = this.rt(W >> 3, H >> 3, { type: T.UnsignedByteType });
    this.dn = []; this.upr = []; let w = w2, h = h2; for (let i = 0; i < 6 && w > 6 && h > 4; i++) { this.dn.push(this.rt(w, h)); if (i) this.upr.push(null); w >>= 1; h >>= 1; } this.upr = this.dn.slice(0, -1).map((d) => this.rt(d.width, d.height));
    if (!this.lA) { const o = { minFilter: T.NearestFilter, magFilter: T.NearestFilter }; this.lA = this.rt(1, 1, o); this.lB = this.rt(1, 1, o); this.lE = this.rt(1, 1, o); }
  }
  dispose() { for (const t of [this.scn, this.hdr, this.hA, this.hB, this.aoA, this.aoB, this.ssr, this.v, this.ray, ...(this.dn || []), ...(this.upr || [])]) if (t) { t.depthTexture?.dispose(); t.dispose(); } this.W = 0; }
  pass(n, target, set) { const m = this.mat[n], u = m.uniforms; for (const k in set) { const v = set[k]; if (Array.isArray(v)) u[k].value.set(...v); else u[k].value = v; } this.tri.material = m; this.r.setRenderTarget(target); this.r.render(this.fs, this.cam); }

  // véhicules : { m : Matrix4 (monde), L, W, H, key } — la matrice précédente est gardée d'une image à l'autre
  writeBoxes(list, V, P) {
    const { _a: a, _c: c, _d: d } = this, B = this.bA; let n = 0;
    for (const q of list) {
      const e = q.m.elements, prev = q.key._pm || (q.key._pm = q.m.clone()), pe = prev.elements, jump = Math.abs(pe[12] - e[12]) + Math.abs(pe[14] - e[14]) > 12 || q.key._pf !== this.fr - 1;
      if (n < this.CAP) {
        const box = d.set(q.W / 2 + .06, 0, 0, 0, 0, (q.H + .1 - .07) / 2, 0, (q.H + .1 + .07) / 2, 0, 0, q.L / 2 + .06, 0, 0, 0, 0, 1);
        a.multiplyMatrices(q.m, box); c.multiplyMatrices(V, a);
        const inv = this._e || (this._e = new this.T.Matrix4()); inv.copy(c).invert().toArray(B.aInv.array, n * 16); inv.multiplyMatrices(P, c).toArray(B.aCur.array, n * 16);
        a.multiplyMatrices(jump ? q.m : prev, box); inv.multiplyMatrices(this.pvPrev, a).toArray(B.aPrev.array, n * 16); n++;
      }
      prev.copy(q.m); q.key._pf = this.fr;
    }
    this.boxMesh.geometry.instanceCount = n; if (n) for (const k in B) B[k].needsUpdate = true; return n;
  }

  // env : { fog, amb (Ambience) | null, dt, boxes, near (m, cockpit), studio }
  render(scene, camera, env = {}) {
    const T = this.T, r = this.r, amb = env.amb, tier = this.tier, O = this.opts, M = this.mat; this.size(); const { W, H } = this, w2 = W >> 1, h2 = H >> 1; this.fr++;
    const auto = r.autoClear, tone = r.toneMapping; r.autoClear = false;
    camera.updateMatrixWorld(); const P = camera.projectionMatrix, P0 = this._P || (this._P = new T.Matrix4()); P0.copy(P); const V = camera.matrixWorldInverse;
    const cp = this._v.setFromMatrixPosition(camera.matrixWorld); if (cp.distanceToSquared(this.prevCam) > 900 || env.key !== this.key) this.reset = true; this.prevCam.copy(cp); this.key = env.key;
    const pvNow = this._pv2 || (this._pv2 = new T.Matrix4()); pvNow.multiplyMatrices(P0, V); if (this.reset) this.pv.copy(pvNow); this.pvPrev = this.pv;
    this.D.uNF.value.set(camera.near, camera.far); this.D.uTan.value.set(1 / P0.elements[0], 1 / P0.elements[5]);
    if (O.taa) { const j = HALTON[this.fr & 7]; P.elements[8] += j[0] * 2 / W; P.elements[9] += j[1] * 2 / H; camera.projectionMatrixInverse.copy(P).invert(); }
    CU.uFrm.value = this.fr % 64; r.setRenderTarget(this.scn); r.clear(true, true, false); r.render(scene, camera); this.info = { calls: r.info.render.calls, tris: r.info.render.triangles };
    P.copy(P0); camera.projectionMatrixInverse.copy(P0).invert();
    this.D.tDepth.value = this.scn.depthTexture; this.S.uFr.value = this.fr % 64;
    // soleil en repère caméra
    const sun = this.S.uSun.value; let sunK = 0; if (amb) { sun.copy(amb.sun.position).sub(amb.sunTarget.position).normalize().transformDirection(V); sunK = Math.min(1, amb.sun.intensity / 2.6) * (1 - (amb.tunnelBlend || 0)); } else sun.set(.3, .8, .4).normalize(); this.S.uSunK.value = sunK;
    const ao = tier.ao && O.ao; if (ao) { this.pass('ao', this.aoA, { uPx: [1 / w2, 1 / h2], uContact: tier.contact }); this.pass('blur', this.aoB, { tA: this.aoA.texture, uPx: [1 / w2, 1 / h2] }); }
    const nBox = env.boxes?.length ? this.writeBoxes(env.boxes, V, P0) : 0; const box = (m, t) => { m.uniforms.uRes.value.set(w2, h2); this.boxMesh.material = m; r.setRenderTarget(t); r.render(this.bs, this.cam); };
    if (ao && nBox) box(this.undMat, this.aoB);
    const ssr = tier.ssr && O.ssr && CU.uRefl.value > .03 && amb; if (ssr) this.pass('ssr', this.ssr, { tC: this.scn.texture, uPx: [1 / w2, 1 / h2], uUp: (this._u || (this._u = new T.Vector3())).set(0, 1, 0).transformDirection(V) });
    // recomposition et atmosphère
    const cu = M.comp.uniforms, fog = env.fog; if (fog) { cu.uFogC.value.copy(fog.color); cu.uFog.value.set(Math.min(30, fog.near * .4), fog.far, amb ? Math.min(1, amb.sun.intensity / 4.3) * .42 * (1 - (amb.tunnelBlend || 0)) : 0, 0); } else cu.uFog.value.set(0, 1e9, 0, 0);
    if (amb) { cu.uHorC.value.copy(amb.skyMat.uniforms.hor.value).lerp(cu.uFogC.value, amb.tunnelBlend || 0); cu.uSunC.value.copy(amb.sun.color); } else cu.uHorC.value.copy(cu.uFogC.value);
    cu.uRot.value.setFromMatrix4(camera.matrixWorld);
    this.pass('comp', this.hdr, { tC: this.scn.texture, tA: this.aoB.texture, tR: ssr ? this.ssr.texture : this.black, uHalf: [1 / w2, 1 / h2], uSsr: ssr ? 1 : 0, uAo: ao ? 1 : 0, uSkyK: amb ? 1.12 : 1 });
    // vélocité
    const re = this._re || (this._re = new T.Matrix4()); re.copy(pvNow).invert().premultiply(this.pv); this.pass('vel', this.v, { uRe: re, uNear: env.near || 0 });
    if (nBox) box(this.velMat, this.v);
    // anticrénelage temporel
    let img = this.hdr; if (O.taa) { this.pass('taa', this.hA, { tC: this.hdr.texture, tH: this.hB.texture, tV: this.v.texture, uPx: [1 / W, 1 / H], uVpx: [1 / w2, 1 / h2], uReset: this.reset ? 1 : 0 }); img = this.hA; [this.hA, this.hB] = [this.hB, this.hA]; }
    // halo
    let src = img; this.dn.forEach((d, i) => { this.pass('down', d, { tC: src.texture, uPx: [1 / src.width, 1 / src.height], uFirst: i ? 0 : 1 }); src = d; });
    let u = this.dn[this.dn.length - 1]; for (let i = this.upr.length - 1; i >= 0; i--) { this.pass('up', this.upr[i], { tC: u.texture, tB: this.dn[i].texture, uPx: [1 / u.width, 1 / u.height], uK: .62 }); u = this.upr[i]; }
    // exposition automatique
    const small = this.dn[Math.min(4, this.dn.length - 1)], dt = env.dt || .016; this.pass('lum', this.lA, { tC: small.texture, tP: this.lB.texture, uA: 1 - Math.exp(-dt * 1.9), uReset: this.reset && !env.keepExp ? 1 : 0 }); [this.lA, this.lB] = [this.lB, this.lA];
    this.pass('expo', this.lE, { tC: this.lB.texture, uKey: env.key2 ?? .22, uMin: env.eMin ?? .72, uMax: env.eMax ?? 1.9, uPw: .55 });
    // rayons de soleil
    let ray = 0; if (amb && sunK > .15 && sun.z < -.05 && tier !== TIERS.low) { const x = sun.x / (-sun.z * this.D.uTan.value.x) * .5 + .5, y = sun.y / (-sun.z * this.D.uTan.value.y) * .5 + .5; if (x > -.35 && x < 1.35 && y > -.3 && y < 1.5) { ray = sunK * .16 * Math.min(1, (x + .35) * 4, (1.35 - x) * 4, (1.5 - y) * 3); this.pass('rays', this.ray, { tC: img.texture, tV: this.v.texture, uSp: [x, y] }); } }
    const fu = M.fin.uniforms; if (amb) fu.uRay.value.copy(amb.sun.color).multiplyScalar(ray);
    this.pass('fin', null, { tC: img.texture, tV: this.v.texture, tB: (u || img).texture, tL: this.lE.texture, tR: ray ? this.ray.texture : this.black, uPx: [1 / W, 1 / H], uMb: O.mb && !this.reset ? Math.min(1.1, (1 / 170) / Math.max(dt, .004)) : 0, uExp: env.exposure ?? 1, uBloom: O.bloom ? env.bloom ?? .055 : 0, uSharp: O.taa ? .24 : 0, uNight: env.night || 0 });
    this.pv.copy(pvNow); this.reset = false; r.autoClear = auto; void tone;
  }
}

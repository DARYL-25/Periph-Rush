// ============================================================
// Périph' Rush — Lyon : décor de la M7, tronçon Perrache → Confluence → La Mulatière
//  • bâtiments, collines, musée : photomaillage 3D 2023 de la Métropole de Lyon (Licence Ouverte), trié, allégé et recuit
//    par tronçon de 100 m (tools/lyon) ; seules les faces visibles depuis la route sont gardées
//  • chaussée : image réelle à 5 cm (sans véhicules), avec ses fissures colmatées, ses joints et ses marquages
//  • sols : relief LiDAR + orthophoto ; arbres : positions, hauteurs et essences réelles
//  • murets, candélabres, portiques, ponts : modélisés d'après photos (Panoramax, Licence Ouverte) et mesures
// ============================================================
import { CFG } from './config.js';
import { rng, clamp, lerp } from './utils.js';
import { Batch, rgb, shade, P, band, boxAt } from './geo.js';
import { LyonRamps, LY_FIN, LY_LONG, LY_PONTS, lyTab, lyEp, faceA } from './lyon-track.js';
import { LY_ARBRES, LY_RT } from './lyon-data.js';
import { RealWorld } from './real.js';
import { treeGeo51, tuftGeo } from './vegetation.js';
import { matImmeubles } from './lyon-immeubles.js';
import { disque, ligneLyon, ecranEteint, ecranLosange, triangleVirage, mention, cartouche } from './lyon-panneaux.js';
import * as TX from './textures.js';
import { matQuai, buisson } from './lyon-quai.js';
import { LY_HAIES, LY_LAMPES, LY_SORTIES } from './lyon-quai-data.js';
import { LS_HAIES, LS_EAU } from './lyon-sud-data.js';
import { LE_HAIES } from './lyon-est-data.js';
import { LP_HAIES } from './lyon-par-data.js';
import { percer, sansVoitures } from './lyon-trouees.js';
import { tabliers } from './lyon-tabliers.js';
import { LB_HAIES } from './lyon-bron-data.js';
import { NORD0, bordsNord, portiquesNord, lampesNord } from './lyon-nord.js';
import { CAL0, eclairage, bordsCal, portiquesCal, lampesCal } from './lyon-caluire.js';
import { LK_RT, LK_HAIES } from './lyon-caluire-data.js';
import { SAO0, bordsSao, portiquesSao, lampesSao, tranchee } from './lyon-saone.js';
import { VAL0, bordsVal, portiquesVal, lampesVal } from './lyon-valvert.js';
import { LV_RT } from './lyon-valvert-data.js';
import { LN_HAIES } from './lyon-nord-data.js';
import { SOIE0, bordsSoie, portiquesSoie, lampesSoie } from './lyon-soie.js';
import { LC_HAIES } from './lyon-soie-data.js';
import { BRON0, bordsBron, portiquesBron, lampesBron, milieu } from './lyon-bron.js';
import { PAR0, bordsPar, portiquesPar, lampesPar } from './lyon-par.js';
import { EST0, bordsEst, portiquesEst, lampesEst } from './lyon-est.js';
import { lisible, groupes } from './lisible.js';
import { LY_RADARS, radarsLyon } from './lyon-radars.js';
import { SUD0, tpGli, bordsSud, pontsSud, portiquesSud, LAMPES_SUD } from './lyon-sud.js';

const W1 = [1, 1, 1], EAU = -2.65, NC = Math.ceil(LY_FIN / 100), ecart = (k, c) => { const d = k - c; return d > NC / 2 ? d - NC : d < -NC / 2 ? d + NC : d; };
// béton des murets lyonnais : gris-brun, tête plus claire
const BET = [.92, .86, .78], BET2 = [1.12, 1.07, 1.0], ACIER = rgb(0x8e9496), GRIS = rgb(0xb9bfc2), TREIL = [.80, .81, .79], ROUILLE = rgb(0x7a4a35);

export class LyonWorld {
  constructor(THREE, scene, track, tex, outils) {
    this.T = THREE; this.scene = scene; this.track = track; this.tex = tex; this.o = outils; this.chunks = new Map(); this.trafficLevel = 1;
    this.ramps = track.ramps = new LyonRamps(track); this.survey = track.survey = { side: () => null, wideMedian: () => false, spots: [] };
    this.skyline = null; this.radars = LY_RADARS.map(({ s, name }) => ({ s, name, kind: 'speed' })); this.vms = []; this.features = [];
    this.lampU = { value: 0 }; this.sunU = { value: 1 };
    this.mats = this.materiaux();
    // arbres : même feuillage que Paris
    const R = Object.create(RealWorld.prototype); R.T = THREE; R.tex = tex; this.leafMat = R.makeLeafMat();
    this.real = { mat: this.mats.photo, leafMat: this.leafMat, lamps: this.lampU, winT: { value: 0 }, update() {} };
    this.arb = [0, 1].map((v) => [0, 1, 2, 3, 4, 5].map((k) => ({ near: treeGeo51(THREE, k, 0, v), mid: treeGeo51(THREE, k, 1, v), far: treeGeo51(THREE, k, 2, v) }))); this.herbe = tuftGeo(THREE); this.buis = buisson(THREE);
    this.arbres = new Map(); for (let i = 0; i < LY_ARBRES.length; i += 7) { const c = Math.floor(LY_ARBRES[i] / 100); if (!this.arbres.has(c)) this.arbres.set(c, []); this.arbres.get(c).push(LY_ARBRES.slice(i, i + 7)); }
    this.haies = new Map(); for (const HA of [LY_HAIES, LS_HAIES, LE_HAIES, LP_HAIES, LB_HAIES, LC_HAIES, LN_HAIES, LK_HAIES]) for (let i = 0; i < HA.length; i += 4) { const c = Math.floor(HA[i] / 100); if (!this.haies.has(c)) this.haies.set(c, []); this.haies.get(c).push(HA.slice(i, i + 4)); }
    this.fixe();
  }

  // ---------- matériaux ----------
  materiaux() {
    const T = this.T, DS = T.DoubleSide, lamp = this.lampU, sun = this.sunU, no = this.tex.noise;
    // photo réelle : l'éclairage d'été est déjà dans l'image → lumière du ciel surtout, soleil adouci
    const photo = new T.MeshStandardMaterial({ roughness: .93, metalness: 0, side: DS, envMapIntensity: 1 });
    const patch = (m, extra = '', key = 'lyphoto') => { m.onBeforeCompile = (sh) => { sh.fragmentShader = '#define LUM ' + (key === 'lymusee' ? '0.0' : '1.0') + '\n' + sh.fragmentShader; sh.uniforms.uLamp = lamp; sh.uniforms.uSunK = sun; sh.uniforms.uNo = { value: no }; sh.uniforms.uAs = { value: this.tex.road };
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW = (modelMatrix * vec4(position, 1.0)).xyz;');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vW; uniform float uLamp; uniform float uSunK; uniform sampler2D uNo; uniform sampler2D uAs;')
        .replace('#include <map_fragment>', '#include <map_fragment>\n' + extra)
        .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>' + (key === 'lyphoto' || key === 'lymusee' || key === 'lysol2' ? '\n{ vec3 up = (viewMatrix * vec4(0.0, 1.0, 0.0, 0.0)).xyz; normal = normalize(mix(dot(vNormal, vNormal) > 1e-6 ? normal : up, up, ' + (key === 'lysol2' ? '.62' : '.85') + ')); }' : ''))
        .replace('#include <emissivemap_fragment>', key !== 'lyroute' && !key.startsWith('lysol') ? `{ float lu = dot(diffuseColor.rgb, vec3(.3, .59, .11)); float vert = step(abs(normalize(cross(dFdx(vW), dFdy(vW))).y), .5);
totalEmissiveRadiance += diffuseColor.rgb * vec3(1.0, .95, .88) * (1.0 - uLamp) * uSunK * .36;
totalEmissiveRadiance += diffuseColor.rgb * vec3(1.0, .82, .58) * uLamp * .10 * exp(-max(0.0, vW.y - 2.0) * .06);
if (uLamp > .01 && diffuseColor.g < diffuseColor.r * 1.12 + .004) { vec2 fp = vec2(dot(vW.xz, vec2(.7071)) / 1.9, vW.y / 2.9), fc = floor(fp), ff = abs(fract(fp) - .5); float h = fract(sin(dot(fc, vec2(127.1, 311.7))) * 43758.5453), w = smoothstep(.31, .24, ff.x) * smoothstep(.33, .26, ff.y);
totalEmissiveRadiance += vert * w * smoothstep(.06, .025, lu) * step(.70, h) * mix(vec3(1.0, .66, .34), vec3(.78, .88, 1.0), step(.93, h)) * (.10 + .30 * fract(h * 17.0)) * uLamp * LUM; } }` : `{ float kt = totalEmissiveRadiance.r;\n#ifdef USE_COLOR\nkt *= clamp((1.0 - vColor.b) * 1.3, 0.0, 1.0);\n#endif\ntotalEmissiveRadiance = diffuseColor.rgb * (vec3(1.0, .84, .62) * uLamp * .13 + kt); }`); };
      m.customProgramCacheKey = () => key; return m; };
    patch(photo, '{ float l0 = dot(diffuseColor.rgb, vec3(.3, .59, .11)); diffuseColor.rgb = pow(max(mix(vec3(l0), diffuseColor.rgb, 1.5), 0.0), vec3(1.05)) * vec3(.53, .50, .455); }');
    // chaussée : image réelle, marquages ravivés, grain d'enrobé de près
    const ROAD = `{ vec3 a = diffuseColor.rgb; float lu = dot(a, vec3(.3, .59, .11)), sat = max(a.r, max(a.g, a.b)) - min(a.r, min(a.g, a.b));
float d = length(vViewPosition), k = 1.0 - smoothstep(14.0, 60.0, d); vec3 g = texture2D(uAs, vW.xz * .42).rgb; float gl = dot(g, vec3(.333)); float n1 = texture2D(uNo, vW.xz * .37).r;
float bl = smoothstep(.30, .47, lu + (n1 - .5) * .05) * smoothstep(.22, .10, sat);
a = mix(vec3(lu), a, .55); a = pow(max(a, 0.0), vec3(1.12)) * vec3(1.0, .985, .955); a *= mix(1.0, clamp(gl / .16, .45, 1.75), k * .75 * (1.0 - bl * .6));
diffuseColor.rgb = mix(a * .60, vec3(.60, .595, .57) * (.86 + n1 * .24), bl * .9); }`;
    const route = new T.MeshStandardMaterial({ roughness: .93, metalness: 0, envMapIntensity: .9 }); patch(route, ROAD, 'lyroute');
    const sol = new T.MeshStandardMaterial({ roughness: .95, metalness: 0, side: DS }); patch(sol, `{ float d = length(vViewPosition), k = 1.0 - smoothstep(10.0, 45.0, d); float gl = dot(texture2D(uAs, vW.xz * .42).rgb, vec3(.333)); diffuseColor.rgb *= mix(1.0, clamp(gl / .16, .5, 1.6), k * .55) * .36; }`, 'lysol');
    const paroi = new T.MeshStandardMaterial({ roughness: .95, metalness: 0, side: DS }); patch(paroi, `{ float d = length(vViewPosition), k = 1.0 - smoothstep(10.0, 45.0, d); float gl = dot(texture2D(uAs, vW.xz * .42).rgb, vec3(.333)); diffuseColor.rgb *= mix(1.0, clamp(gl / .16, .5, 1.6), k * .55) * .36; }`, 'lysol2');   // tranchées : grandes parois photographiées, lumière du ciel surtout
    const tx = (n) => { const t = new T.TextureLoader().load(this.o.dir + n); t.colorSpace = T.SRGBColorSpace; t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 8; return t; };
    const m = {
      photo, road: route, sol, paroi, musee: patch(new T.MeshStandardMaterial({ roughness: .42, metalness: .30, side: DS }), 'diffuseColor.rgb = pow(diffuseColor.rgb, vec3(1.04)) * vec3(.56, .56, .555);', 'lymusee'),
      muret: new T.MeshLambertMaterial({ map: tx('muret.webp'), vertexColors: true, side: DS }), mur: new T.MeshLambertMaterial({ map: tx('mur.webp'), vertexColors: true, side: DS }), tag: new T.MeshLambertMaterial({ map: tx('tag.webp'), vertexColors: true, side: DS }), mural: new T.MeshLambertMaterial({ map: tx('mural.webp'), vertexColors: true, side: DS }),
      struct: null, concrete: new T.MeshLambertMaterial({ vertexColors: true, side: DS }), metal: new T.MeshPhongMaterial({ vertexColors: true, shininess: 40, specular: 0x333333, side: DS }),
      lumi: new T.MeshBasicMaterial({ vertexColors: true, side: DS, fog: false }), lamp: new T.MeshBasicMaterial({ color: 0x3a3f45 }), tunnelLight: new T.MeshBasicMaterial({ color: 0xffdfa0 }),
      lampGlow: new T.PointsMaterial({ map: TX.glowTexture(T, '255,226,190'), size: 5.5, transparent: true, opacity: 0, blending: T.AdditiveBlending, depthWrite: false, sizeAttenuation: true }),
      bld: new T.MeshLambertMaterial({ color: 0x888888, emissive: 0xffffff, emissiveIntensity: 0 }), paint: new T.MeshLambertMaterial({ color: 0xffffff }), signCache: new Map(),
      eau: new T.MeshStandardMaterial({ color: 0x3a4d43, roughness: .13, metalness: .2, envMapIntensity: 1.5 }),
    };
    m.muret.cineKind = m.mur.cineKind = m.tag.cineKind = m.mural.cineKind = m.metal.cineKind = m.concrete.cineKind = 'pbr'; m.struct = m.muret; m.buildings = [m.bld]; this.eauU = { value: 0 };
    m.eau.onBeforeCompile = (sh) => { sh.uniforms.uT = this.eauU; sh.uniforms.uSunK = sun; sh.uniforms.uNo = { value: no };
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW = (modelMatrix * vec4(position, 1.0)).xyz;');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vW; uniform float uT; uniform float uSunK; uniform sampler2D uNo;\nfloat ond(vec2 p) { return texture2D(uNo, p * .021 + vec2(uT * .0035, uT * .006)).r + .6 * texture2D(uNo, p * .067 - vec2(uT * .009, -uT * .012)).g + .35 * texture2D(uNo, p * .21 + vec2(uT * .02, uT * .03)).r; }')
        .replace('#include <normal_fragment_maps>', `{ vec2 p = vW.xz; float d = length(vViewPosition), e = .5 + d * .006, h0 = ond(p); vec3 w = normalize(vec3((h0 - ond(p + vec2(e, 0.0))) / e, 1.0 / (.045 + .55 / (1.0 + d * .03)), (h0 - ond(p + vec2(0.0, e))) / e)); normal = normalize((viewMatrix * vec4(w, 0.0)).xyz); }`)
        .replace('#include <emissivemap_fragment>', '{ float fr = pow(1.0 - clamp(dot(normal, normalize(vViewPosition)), 0.0, 1.0), 3.0); totalEmissiveRadiance += vec3(.20, .30, .36) * fr * uSunK * .75; }')
        .replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb *= .8 + .5 * texture2D(uNo, vW.xz * .0042).r;'); };
    m.eau.customProgramCacheKey = () => 'lyeau'; m.quai = matQuai(T, no, lamp); m.imm = matImmeubles(T, no, lamp, sun); m.imm.cineKind = 'pbr'; m.mus = matImmeubles(T, no, lamp, sun, true); m.mus.cineKind = 'pbr'; m.mus.side = DS; m.quai.cineKind = 'surf';
    return m;
  }
  ambienceHooks() { return { roadMat: this.mats.road, buildingMats: this.mats.buildings, lampMat: this.mats.lamp, tunnelLightMat: this.mats.tunnelLight, lampGlowMat: this.mats.lampGlow, paintMat: this.mats.paint }; }
  signMat(t) { const c = this.mats.signCache; if (!c.has(t)) c.set(t, lisible(new this.T.MeshLambertMaterial({ map: t, emissiveMap: t, emissive: 0xffffff, emissiveIntensity: t.led ? 1.1 : .3, alphaTest: .5, side: this.T.FrontSide }), { pivot: true, led: !!t.led })); return c.get(t); }

  // ---------- maillages réels compressés ----------
  async mo(f) {
    const { MeshoptDecoder: D } = this.o; await D.ready; const T = this.T, b = await fetch(this.o.dir + f + '.mo').then((r) => { if (!r.ok) throw new Error(f + ' ' + r.status); return r.arrayBuffer(); });
    const u = new Uint32Array(b, 0, 4), q = new Float32Array(b, 16, 6), nv = u[0], ni = u[1], v = new Uint8Array(nv * 16), s4 = nv > 65535, ix = new Uint8Array(ni * (s4 ? 4 : 2));
    D.decodeVertexBuffer(v, nv, 16, new Uint8Array(b, 40, u[2])); D.decodeIndexBuffer(ix, ni, s4 ? 4 : 2, new Uint8Array(b, 40 + u[2], u[3]));
    const g = new T.BufferGeometry(), a = new T.InterleavedBuffer(new Uint16Array(v.buffer), 8), n = new T.InterleavedBuffer(new Int8Array(v.buffer), 16);
    g.setAttribute('position', new T.InterleavedBufferAttribute(a, 3, 0, true)); g.setAttribute('normal', new T.InterleavedBufferAttribute(n, 3, 8, true)); g.setAttribute('uv', new T.InterleavedBufferAttribute(a, 2, 6, true));
    g.setIndex(new T.BufferAttribute(s4 ? new Uint32Array(ix.buffer) : new Uint16Array(ix.buffer), 1)); g.boundingSphere = new T.Sphere(new T.Vector3(.5, .5, .5), .87); g.boundingBox = new T.Box3(new T.Vector3(0, 0, 0), new T.Vector3(1, 1, 1));
    return { g, lo: [q[0], q[1], q[2]], ex: [q[3], q[4], q[5]] };
  }
  async tuile(f, mat, t2) {
    const T = this.T, [d, t] = await Promise.all([this.mo(f), new Promise((ok, ko) => this.o.ktx.load(this.o.dir + (t2 || f) + '.ktx2', ok, undefined, ko))]);
    t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; const m = new T.Mesh(d.g, this.avec(mat, t)); m.position.set(...d.lo); m.scale.set(...d.ex); m.updateMatrix(); m.matrixAutoUpdate = false; m.receiveShadow = true; m.userData.t = t; return m;
  }
  // sol du quai : même paquet que les autres maillages, mais couleur et matière à la place des coordonnées de texture
  async quai(k) {
    const T = this.T, d = await this.mo('q' + k), a = d.g.getAttribute('uv').data; d.g.deleteAttribute('uv'); d.g.setAttribute('mat4c', new T.InterleavedBufferAttribute(new T.InterleavedBuffer(new Uint8Array(a.array.buffer), 16), 4, 12, true));
    const m = new T.Mesh(d.g, this.mats.quai); m.position.set(...d.lo); m.scale.set(...d.ex); m.updateMatrix(); m.matrixAutoUpdate = false; m.receiveShadow = true; m.userData.q = 1; return m;
  }
  // immeubles du quai : géométrie complète, couleur et matière par sommet
  async immeubles(k, mat = this.mats.imm) {
    const T = this.T, d = await this.mo('i' + k), a = d.g.getAttribute('uv').data; d.g.deleteAttribute('uv'); d.g.setAttribute('mat4c', new T.InterleavedBufferAttribute(new T.InterleavedBuffer(new Uint8Array(a.array.buffer), 16), 4, 12, true)); d.g.setAttribute('graine', new T.InterleavedBufferAttribute(d.g.getAttribute('normal').data, 1, 11, true));
    const m = new T.Mesh(d.g, mat); m.position.set(...d.lo); m.scale.set(...d.ex); m.updateMatrix(); m.matrixAutoUpdate = false; m.receiveShadow = true; return m;
  }
  avec(mat, map) { const m = mat.clone(); m.map = map; m.cineKind = mat.cineKind; m.cineWin = mat.cineWin; m.cineLite = mat.cineLite; m.userData = {}; return m; }
  essai(f, n = 0) { return f().catch((e) => { if (n > 5) { console.warn('Lyon', e); return null; } return new Promise((r) => setTimeout(r, 400 * (n + 1))).then(() => this.essai(f, n + 1)); }); }

  // ---------- décor permanent : fleuve, quartiers à plus de 130 m, collines, horizon ----------
  fixe() {
    const T = this.T, G = this.loin = new T.Group(); this.scene.add(G);
    // nappe percée au-dessus de la trémie de Perrache, qui passe sous la cote du fleuve
    const pl = new T.Shape([[-2000, -2100], [3200, -2100], [3200, 1700], [1480, 1700], [1480, 3800], [-2000, 3800]]/* v88 : s'arrête avant la D383, qui passe sous la cote du fleuve à Saint-Fons (s 8600 → 8780) */.map(([x, z]) => new T.Vector2(x, z))), tr = new T.Path(), bord = (q, l) => { const r = this.rangee(q < 0 ? q + LY_FIN : q); return new T.Vector2(r.x + r.rx * l, r.z + r.rz * l); }, B1 = [-330, -290, -250, -200, -150, -100, -50, 0, 30, 60, 90]; tr.setFromPoints([...B1.map((q) => bord(q, q < -250 ? 30 : q < 0 ? 42 : 17)), ...[...B1].reverse().map((q) => bord(q, q > 60 ? -24 : q < -20 ? -62 : -45))]); pl.holes.push(tr);
    const eg = new T.ShapeGeometry(pl); { const a = eg.getAttribute('position'), n = eg.getAttribute('normal'); for (let i = 0; i < a.count; i++) { a.setXYZ(i, a.getX(i), 0, a.getY(i)); n.setXYZ(i, 0, 1, 0); } const ix = eg.index.array; for (let i = 0; i < ix.length; i += 3) { const t = ix[i]; ix[i] = ix[i + 1]; ix[i + 1] = t; } }
    const e = new T.Mesh(eg, this.mats.eau); e.position.set(0, EAU, 0); e.receiveShadow = false; G.add(e); this.eaux = [e];
    // au sud de l'Yzeron, le sol passe sous la cote du fleuve : l'eau suit les vraies rives
    { const g = new T.BufferGeometry(), p = []; for (let i = 0; i < LS_EAU[0].length; i += 2) p.push(LS_EAU[0][i], EAU, LS_EAU[0][i + 1]); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(p.map((_, i) => (i % 3 === 1 ? 1 : 0)), 3)); g.setAttribute('uv', new T.Float32BufferAttribute(new Float32Array(p.length / 3 * 2), 2)); g.setIndex(LS_EAU[1]); const m = new T.Mesh(g, this.mats.eau); G.add(m); this.eaux.push(m); }
    this.pretLoin = Promise.all([this.essai(async () => { const m = await this.immeubles('musee', this.mats.mus); m.receiveShadow = false; G.add(m); return m; }), this.fond('loin')]);
  }

  // deux fonds lointains (nord : Perrache → La Mulatière ; sud : Oullins → Pierre-Bénite), jamais plus d'un en mémoire hors de la zone d'échange
  fond(n) {
    this.fonds ||= {}; if (this.fonds[n]) return this.fonds[n].pret; const F = this.fonds[n] = { g: new this.T.Group(), mort: false }; F.g.visible = n === (this.fondVu || 'loin'); this.loin.add(F.g);
    return F.pret = Promise.all((this.o.liste[n] || []).map((f) => this.essai(async () => { const m = await this.tuile(f, this.mats.photo); m.receiveShadow = false; if (F.mort) { m.userData.t.dispose(); m.geometry.dispose(); m.material.dispose(); } else F.g.add(m); return m; })));
  }
  fondsMaj(s) {
    // [nom, affiché de, à, chargé de, à] ; « loin » sert aussi à préparer le retour au départ
    const Z = [['loin', -1e9, 3090, -1e9, 3400], ['sud', 3090, 6990, 2300, 7300], ['est', 6990, 10900, 6150, 11200], ['par', 10900, 14250, 10050, 14600], ['bron', 14250, 18060, 13350, 18400], ['soie', 18060, 21150, 17150, 21350], ['nord', 21150, 26000, 20350, 26200], ['caluire', 26000, 30900, 27000, 30600], ['valvert', 30900, 32195, 29700, 32300], ['viaduc', 32195, 34300, 31500, 33400], ['saone', 34300, 35645, 33500, 35700], ['loin', 35645, 1e9, 34900, 1e9]];
    for (const e of this.eaux) e.visible = s < 24700 || s > 34300;   /* le Rhône passe au-dessus du tunnel de Caluire */
    for (const [n, a, b, c, d] of Z) { if (s > a && s <= b) this.fondVu = n; if (s > c && s < d ) this.fond(n); }
    for (const [n, , , c, d] of Z) { const F = this.fonds[n]; if (!F) continue; F.g.visible = n === this.fondVu; if (n !== this.fondVu && Z.every(([m, , , c, d]) => m !== n || (s < c - 250 && s > 60 || s > d + 150))) { F.mort = true; this.loin.remove(F.g); F.g.traverse((o) => { if (o.userData.t) { o.userData.t.dispose(); o.geometry.dispose(); o.material.dispose(); } }); delete this.fonds[n]; } }
  }

  chunkIndex(s) { return Math.floor(this.track._c(s) / 100); }
  chunkCount() { return NC; }
  update(s) {
    this.tick(); this.mouille(); if (this.fin) this.fin(s); this.fondsMaj(s);
    const cur = this.chunkIndex(s), tour = (k) => (k + NC) % NC, dos = s > 7255 && s < 7740 ? 70 - cur : s > 31240 && s < 31930 ? 310 - cur : -2;   // tronçons gardés derrière soi ; le tour est une vraie boucle
    for (const [k, c] of this.chunks) { const d = ecart(k, cur); if (d < dos || d > 11 || s > 31775 && s < 31930 && d < -2 && (k < 312 || k > 313)) { this.oter(c); this.chunks.delete(k); } }
    for (let d = 0; d <= 11; d++) if (!this.chunks.has(tour(cur + d))) { this.construire(tour(cur + d)); break; }
    if (!this.chunks.has(tour(cur - 1))) this.construire(tour(cur - 1));
    if (s > 7255 && s < 7720) for (let k = 71; k < cur; k++) if (!this.chunks.has(k)) { this.construire(k); break; }   // boucle de l'échangeur : le pont reste au-dessus de nous
    for (const [k, c] of this.chunks) { const d = ecart(k, cur); if (c.bat) c.bat.castShadow = d <= 1; if (c.imm) c.imm.castShadow = d <= 1; for (const q of c.lod) { const near = d === 0 || d === 1, mid = d <= 2; q[0].visible = near; q[1].visible = !near && mid; q[2].visible = !mid; } }
  }
  prebuild(s) { const cur = this.chunkIndex(s); for (let d = -1; d <= 11; d++) { const k = (cur + d + NC) % NC; if (!this.chunks.has(k)) this.construire(k); } this.update(s); }
  async attendre(s, n = 5) { const cur = this.chunkIndex(s); await Promise.all([this.pretLoin, ...Object.values(this.fonds).map((F) => F.pret), ...[...this.chunks].filter(([k]) => { const d = ecart(k, cur); return d >= -1 && d <= n; }).map(([, c]) => c.pret)]); }
  oter(c) { c.mort = true; this.scene.remove(c.group); c.group.traverse((o) => { if (o.isInstancedMesh) o.dispose(); if (o.userData.t) { o.userData.t.dispose(); o.material.dispose(); o.geometry.dispose(); } }); for (const g of c.geoms) g.dispose(); }
  tick() { const t = this.eauU; t.value += 1 / 60; this.lampU.value = Math.min(1, this.mats.bld.emissiveIntensity); this.real.winT.value += 1 / 60; const A = this.amb; if (A) { const e = A.elevation ?? 1, g = Math.min(1, Math.max(A.cur?.rain || 0, A.fogAmt || 0)); this.sunU.value = clamp((e + .02) / .38, 0, 1) * (1 - g * .45); } }
  // pluie : l'ambiance règle le matériau modèle, chaque tronçon a sa copie
  mouille() { const a = this.mats.road; for (const [, c] of this.chunks) if (c.route) { c.route.roughness = a.roughness; c.route.metalness = a.metalness; c.route.color.copy(a.color); c.route.envMapIntensity = a.envMapIntensity; if (c.route.tun) c.route.emissiveIntensity = this.lampU.value * .75; } }
  updateVMS() {}
  joints(a, b) { return [1903, 2083, 2246, 2318, 2354, 2427, 6717, 6966, 7043, 7238, 10480, 10547, 10664, 10744, 10839, 10983, 12522, 12598, 13188, 13250, 14532, 14604, 14735, 14810, 14840, 15546, 15613, 17303, 17403, 17942, 22652, 23144].filter((s) => s >= a && s < b); }
  seams(a, b) { const o = []; for (let k = Math.ceil(a / 37); k * 37 < b; k++) if (k % 3) o.push(k * 37); return o; }
  puddles() { return []; }
  medianHalf() { return 0; }

  rangee(s) { const p = {}; this.track.pointAt(s, p); return { s, x: p.x, z: p.z, rx: p.rx, rz: p.rz, tx: p.tx, tz: p.tz, h: p.y, hN: lyTab('hN', s), NI: lyTab('NI', s), NO: lyTab('NO', s), SR: lyTab('SR', s), gR: lyTab('gR', s), gL: lyTab('gL', s) }; }
  rowAt(s) { return this.rangee(s); }

  // ---------- un tronçon de 100 m ----------
  construire(k) {
    const T = this.T, g = new T.Group(), c = { group: g, geoms: [], lod: [], pret: null }; this.chunks.set(k, c); this.scene.add(g);
    const s0 = k * 100, rows = []; for (let i = 0; i <= 20; i++) { const q = Math.min(LY_FIN, s0 + i * 5); if (!i || q > rows[rows.length - 1].s) rows.push(this.rangee(q)); }
    const B = {}; for (const n of ['muret', 'mur', 'tag', 'mural', 'metal', 'concrete', 'lumi']) B[n] = new Batch();
    const ctx = { c, B, rows, s0, s1: Math.min(LY_FIN, s0 + 100), k, rd: rng(7700 + k), g };
    this.bords(ctx); this.candelabres(ctx); this.ponts(ctx); this.portiques(ctx); this.treillis(ctx); radarsLyon(this, ctx); this.vegetation(ctx);
    if (ctx.pan) groupes(T, ctx.pan);   // v89 : panneaux un peu plus grands au loin
    for (const n in B) { const geo = B[n].build(T); if (!geo) continue; c.geoms.push(geo); const m = new T.Mesh(geo, this.mats[n]); m.castShadow = m.receiveShadow = true; m.matrixAutoUpdate = false; g.add(m); }
    const L = this.o.liste, pose = (m) => { if (!m) return; if (c.mort) { m.userData.t.dispose(); m.geometry.dispose(); return; } g.add(m); };
    c.pret = Promise.all([this.essai(() => this.chaussee(ctx)).then(pose), L.s.includes(k) && this.essai(() => this.tuile('s' + k, k >= 282 ? this.mats.paroi : this.mats.sol)).then(pose), k === 0 && L.s.includes(NC) && this.essai(() => this.tuile('s' + NC, this.mats.paroi)).then(pose), L.q?.includes(k) && this.essai(() => this.quai(k)).then((m) => { if (!m) return; if (c.mort) { m.geometry.dispose(); return; } c.geoms.push(m.geometry); g.add(m); }), L.i?.includes(k) && this.essai(() => this.immeubles(k)).then((m) => { if (!m) return; if (c.mort) { m.geometry.dispose(); return; } if (k === 105) sansVoitures(T, m); c.imm = m; c.geoms.push(m.geometry); g.add(m); }), L.b.includes(k) && this.essai(() => this.tuile('b' + k, this.mats.photo)).then((m) => { if (m) c.bat = m; pose(m); })]).then(() => { if (!c.mort) this.essai(async () => percer(T, g, rows[0].x, rows[0].z, new Set([this.mats.sol, this.mats.paroi, this.mats.photo]))); });
    return c;
  }
  // chaussée : bande texturée par l'image réelle redressée le long de l'axe
  async chaussee(ctx) {
    const T = this.T, { k, s0, rows } = ctx, a = LY_RT[0][k], H = LY_RT[1][k] * .06, t = await new Promise((ok, ko) => this.o.ktx.load(this.o.dir + 'r' + (LV_RT[k] || (k < 309 ? LK_RT[k] : 0) || k) + '.ktx2', ok, undefined, ko)); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 16;
    const p = [], u = [], n = [], ix = [], cols = 12; let v = 0; const large = s0 >= 2100 && s0 < 2500;
    const est = s0 >= EST0, face = rows.map((r) => !est || faceA(r.s) > 0);
    for (const r of rows) {
      if (est) { const L0 = r.s > 31704 && r.s < 31739 ? this.track.ligne(r.s, 0) - .5 : Math.max(-22, lyTab('BL', r.s) - .55), R1 = r.s >= 30014 && r.s <= 30070 ? 14 : r.s > 33206 && r.s < 33236 ? 9.4 : r.s >= 7604 && r.s <= 7618 || r.s >= 8430 && r.s <= 8485 || r.s >= 9420 && r.s <= 9467 || r.s >= 10756 && r.s <= 10792 || r.s >= 12080 && r.s <= 12171 || r.s >= 14138 && r.s <= 14172 ? r.SR + .4 : lyTab('BR', r.s) + (r.s > 15400 && r.s < 15434 ? 1.9 : r.s > 15699 && r.s < 15709 ? 1.2 : .45), n0 = Math.min(r.NO - 1.75, L0 - .3), n1 = Math.min(L0 - .05, r.NI + .55); for (let i = 0; i <= cols * 2 + 1; i++) { const N = i <= cols, f = (N ? i : i - cols - 1) / cols, l = N ? lerp(n0, n1, f) : lerp(L0, R1, f), q = P(r, l, N ? r.hN : r.h); p.push(q[0], q[1], q[2]); u.push((r.s - s0) / 100, (l - a) / H); n.push(0, 1, 0); } continue; }
      const nord = [], sud = [], gN = large && r.s > 2230 && r.s < 2432 ? 4.4 : 1.25, gS = large && r.s > 2205 && r.s < 2415 ? 4.6 : (r.s >= 4160 && r.s <= 4212) || (r.s >= 5250 && r.s <= 5287) || (r.s >= 6255 && r.s <= 6348) ? .3 : 1.35 + lyEp(r.s) * .8;
      for (let i = 0; i <= cols; i++) { const f = i / cols; nord.push([lerp(r.NO - gN, r.NI + .55, f), r.hN]); sud.push([lerp(.05, r.SR + gS, f), r.h]); }
      for (const [l, y] of [...nord, ...sud]) { const q = P(r, l, y); p.push(q[0], q[1], q[2]); u.push((r.s - s0) / 100, (l - a) / H); n.push(0, 1, 0); }
    }
    const m = (cols + 1) * 2; for (let j = 0; j < rows.length - 1; j++) for (let i = 0; i < m - 1; i++) { if (i === cols || i < cols && !(face[j] && face[j + 1])) continue; v = j * m + i; ix.push(v, v + 1, v + m + 1, v, v + m + 1, v + m); }
    // chaussée du milieu, à une autre hauteur que ses voisines (échangeur de Parilly → Bron)
    if (est) { let b0 = -1; for (const r of rows) { const M = milieu(r.s); if (!M) { b0 = -1; continue; } const b = p.length / 3; for (let i = 0; i <= 4; i++) { const l = lerp(M.l0 + .1, M.l1 - .1, i / 4), q = P(r, l, M.y); p.push(q[0], q[1], q[2]); u.push((r.s - s0) / 100, (l - a) / H); n.push(0, 1, 0); } if (b0 >= 0) for (let i = 0; i < 4; i++) ix.push(b0 + i, b0 + i + 1, b + i + 1, b0 + i, b + i + 1, b + i); b0 = b; } }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(u, 2)); g.setAttribute('normal', new T.Float32BufferAttribute(n, 3)); g.setIndex(ix); g.computeBoundingSphere();
    const mt = this.avec(this.mats.road, t); mt.side = T.DoubleSide; if (s0 >= 24500) { const c = []; for (const r of rows) { const e = eclairage(r.s); for (let i = 0; i < m; i++) c.push(...e); } while (c.length < p.length) c.push(1, 1, 1); g.setAttribute('color', new T.Float32BufferAttribute(c, 3)); mt.vertexColors = true; mt.emissive.setRGB(1, 1, 1); mt.emissiveIntensity = 0; mt.tun = true; }   /* éclairage orangé du tunnel */ const M = new T.Mesh(g, mt); M.userData.route = true; M.receiveShadow = true; M.userData.t = t; ctx.c.route = mt; return M;
  }

  // muret béton (profil DBA) : x0 = pied côté route, sg = +1 si la route est à gauche du muret
  dba(ctx, rows, x, y, sg, h = .84, col = BET) {
    const V = ctx.B.muret, pr = [[0, 0], [.02, .09], [.17, .30], [.25, h - .04], [.27, h], [.47, h], [.5, 0]];
    for (let i = 0; i < pr.length - 1; i++) { const a = pr[i], b = pr[i + 1], c = i < 2 ? shade(col, .66) : i === 4 ? BET2 : i === 5 ? shade(col, .7) : col; band(V, rows, (r) => (x(r) === null ? null : [x(r) + sg * a[0], y(r) + a[1]]), (r) => (x(r) === null ? null : [x(r) + sg * b[0], y(r) + b[1]]), c, 5, 1.7); }
  }
  ouies(ctx, x, y, sg) { for (let s = Math.ceil(ctx.s0 / 12.5) * 12.5; s < ctx.s1; s += 12.5) { const r = this.rangee(s); if (x(r) === null) continue; boxAt(ctx.B.concrete, r, x(r) + sg * .13, y(r) + .12, .2, .13, .5, [.03, .026, .022]); } }
  garde(ctx, on, x, y, col, h = 1.05, pas = .145, l = .05) { // garde-corps à barreaux verticaux
    const M = ctx.B.metal, rr = ctx.rows.filter(on); if (rr.length < 2) return; const s0 = rr[0].s, s1 = Math.min(rr[rr.length - 1].s, ctx.s1);
    for (let i = 0; i < rr.length - 1; i++) { const a = rr[i], b = rr[i + 1]; if (b.s - a.s > 6) continue; for (const [yy, e] of [[h, .11], [.12, .06]]) this.barre(M, P(a, x(a), y(a) + yy), P(b, x(b), y(b) + yy), e, col); }
    const pas2 = ctx.loin ? pas * 3 : pas; for (let s = s0; s < s1; s += pas2) { const i = clamp(Math.floor((s - rr[0].s) / 5), 0, rr.length - 2), a = rr[i], b = rr[i + 1]; if (!b) break; const f = clamp((s - a.s) / (b.s - a.s || 1), 0, 1), q = P(a, x(a), y(a)), w = P(b, x(b), y(b)), X = lerp(q[0], w[0], f), Y = lerp(q[1], w[1], f), Z = lerp(q[2], w[2], f), e = l / 2, tx = a.tx * e, tz = a.tz * e; const A = M.v(X - tx, Y + .12, Z - tz, 0, 0, col), D = M.v(X + tx, Y + .12, Z + tz, 0, 0, col), C2 = M.v(X + tx, Y + h, Z + tz, 0, 0, col), E = M.v(X - tx, Y + h, Z - tz, 0, 0, col); M.quad(A, D, C2, E); }
    for (let s = Math.ceil(s0 / 2) * 2; s < s1; s += 2) { const r = this.rangee(s); boxAt(M, r, x(r), y(r), .09, h, .09, shade(col, .9)); }
  }
  barre(B, a, b, w, c, h = w) { // profilé rectangulaire entre deux points
    const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l = Math.hypot(...d) || 1, t = d.map((v) => v / l), k = Math.abs(t[1]) > .95 ? [1, 0, 0] : [0, 1, 0]; let r = [t[1] * k[2] - t[2] * k[1], t[2] * k[0] - t[0] * k[2], t[0] * k[1] - t[1] * k[0]]; const m = Math.hypot(...r); r = r.map((v) => v / m); const u = [r[1] * t[2] - r[2] * t[1], r[2] * t[0] - r[0] * t[2], r[0] * t[1] - r[1] * t[0]], e = w / 2, f = h / 2;
    const C = [[-e, -f], [e, -f], [e, f], [-e, f]], pt = (o, [p, q]) => [o[0] + r[0] * p + u[0] * q, o[1] + r[1] * p + u[1] * q, o[2] + r[2] * p + u[2] * q];
    for (let i = 0; i < 4; i++) { const p = C[i], q = C[(i + 1) % 4], a1 = pt(a, p), a2 = pt(a, q), b2 = pt(b, q), b1 = pt(b, p); B.quad(B.v(...a1, 0, 0, c), B.v(...a2, w, 0, c), B.v(...b2, w, l, c), B.v(...b1, 0, l, c)); }
  }

  // ---------- rives : murets, murs de soutènement, garde-corps ----------
  bords(ctx) {
    if (ctx.s0 >= SAO0) { bordsSao(this, ctx); if (ctx.s1 >= LY_FIN) tranchee(this, ctx, false); return; } if (ctx.s0 === 0) tranchee(this, ctx, true); if (ctx.s0 >= VAL0) { bordsVal(this, ctx); return; } if (ctx.s0 >= CAL0) { bordsCal(this, ctx); return; } if (ctx.s0 >= NORD0) { bordsNord(this, ctx); return; } if (ctx.s0 >= SOIE0) { bordsSoie(this, ctx); return; } if (ctx.s0 >= BRON0) { bordsBron(this, ctx); return; }
    if (ctx.s0 >= PAR0) { bordsPar(this, ctx); return; }
    if (ctx.s0 >= EST0) { bordsEst(this, ctx); return; }
    const inS = (q) => q >= ctx.s0 && q < ctx.s1; const { rows, B } = ctx, dans = (s, ...L) => L.some(([a, b]) => s >= a && s <= b), hh = (r) => r.h, hN = (r) => r.hN;
    // terre-plein : deux murets ; accolés quand les chaussées se touchent
    this.dba(ctx, rows, (r) => (tpGli(r.s) || r.s < 35 ? null : .62), hh, -1, .84); this.dba(ctx, rows, (r) => (tpGli(r.s) || r.s < 35 ? null : r.NI < -.62 ? r.NI + .62 : -.62), hN, 1, .84);
    band(B.muret, rows, (r) => [r.NI < -2.2 || r.s < 35 ? null : 0, 0][0] === null ? null : [Math.min(-.1, r.NI + 1.0), r.hN + .8], (r) => (r.NI < -2.2 ? null : [.2, r.h + .8]), shade(BET, .8), 5, 1.7);
    this.ouies(ctx, (r) => (tpGli(r.s) ? null : .62), hh, -1);
    if (ctx.s0 >= SUD0) bordsSud(this, ctx);
    // rive droite
    const xR = (r) => r.SR + .98, mur = (r) => dans(r.s, [35, 172], [332, 521], [566, 1601], [1766, 2161], [2430, 3299]);
    const X = (r) => (mur(r) ? (dans(r.s, [2822, 2884]) ? r.SR + 3.1 : xR(r)) : null); this.dba(ctx, rows, X, hh, 1); this.ouies(ctx, X, hh, 1);
    // bretelle d'entrée de Perrache et contre-allée
    this.dba(ctx, rows, (r) => (dans(r.s, [430, 566]) ? lerp(r.s < 505 ? 18.4 : 16.4, r.SR + 1.2, clamp((r.s - (r.s < 505 ? 430 : 505)) / (r.s < 505 ? 75 : 60), 0, 1) * (r.s < 505 ? .28 : 1)) : null), hh, 1);
    // viaduc de Perrache : glissière et garde-corps de tôle rouillée
    const via = (r) => dans(r.s, [172, 294]); band(B.metal, rows, (r) => (via(r) ? [r.SR + .8, r.h + .42] : null), (r) => (via(r) ? [r.SR + .72, r.h + .76] : null), ACIER, 4, 1);
    { const dk = rgb(0x5b5651), xg = (r) => r.SR + 1.5, yg = (r) => r.h - .1; this.garde(ctx, via, xg, yg, dk, 1.08, .17, .05); for (let i = 0; i < rows.length - 1; i++) if (via(rows[i]) && via(rows[i + 1])) this.barre(B.metal, P(rows[i], xg(rows[i]), yg(rows[i]) + 1.1), P(rows[i + 1], xg(rows[i + 1]), yg(rows[i + 1]) + 1.1), .17, ROUILLE, .1); }
    for (const r of rows) if (via(r)) boxAt(B.metal, r, r.SR + .86, r.h - .1, .1, .86, .12, shade(ACIER, .8));
    band(B.mur, rows, (r) => (via(r) ? [r.SR + 1.7, r.h - 1.7] : null), (r) => (via(r) ? [r.SR + 1.7, r.h + .05] : null), W1, 6, 6);
    // murs de soutènement : hauteur donnée par le terrain réel
    const mt = (r) => dans(r.s, [36, 170], [2428, 2524], [2569, 2790]), haut = (r) => clamp(r.gR - r.h, .9, 6.2), xw = (r) => r.SR + 1.62;
    for (const [on, V, su] of [[(r) => mt(r) && r.s < 2445, B.mur, 7], [(r) => mt(r) && r.s >= 2440 && r.s < 2700, B.tag, 13], [(r) => mt(r) && r.s >= 2695, B.mur, 7]]) band(V, rows, (r) => (on(r) ? [xw(r), r.h - .1] : null), (r) => (on(r) ? [xw(r) + .1, r.h + haut(r)] : null), W1, su, V === B.tag ? 5.2 : 6);
    band(B.muret, rows, (r) => (mt(r) ? [xw(r) - .1, r.h + haut(r)] : null), (r) => (mt(r) ? [xw(r) + .55, r.h + haut(r) + .02] : null), BET2, 5, 1.7); band(B.muret, rows, (r) => (mt(r) ? [xw(r) - .1, r.h + haut(r) - .28] : null), (r) => (mt(r) ? [xw(r) - .1, r.h + haut(r)] : null), BET, 5, 1.7);
    this.garde(ctx, (r) => mt(r) && r.s > 2400 && haut(r) > 1.2, (r) => xw(r) + .2, (r) => r.h + haut(r), rgb(0x6f655c), 1.0, .17);
    // écran anti-bruit de La Mulatière : lames sombres et vitrage vert en tête
    const ec = (r) => dans(r.s, [2905, 3055]); band(B.metal, rows, (r) => (ec(r) ? [r.SR + 2.2, r.h + .1] : null), (r) => (ec(r) ? [r.SR + 2.25, r.h + 3.1] : null), [.022, .022, .024], 4, 1); band(B.metal, rows, (r) => (ec(r) ? [r.SR + 2.25, r.h + 3.1] : null), (r) => (ec(r) ? [r.SR + 2.35, r.h + 4.3] : null), [.07, .30, .22], 4, 1);
    for (let s = Math.max(2905, ctx.s0); s < Math.min(3055, ctx.s1); s += .5) { const r = this.rangee(s); boxAt(B.metal, r, r.SR + 2.18, r.h + .1, .09, 3.0, .07, [.03, .03, .033]); } for (let s = Math.max(2905, ctx.s0); s < Math.min(3055, ctx.s1); s += 4) { const r = this.rangee(s); boxAt(B.metal, r, r.SR + 2.2, r.h, .16, 4.4, .16, [.045, .05, .05]); }
    // palissades peintes des terrains en chantier, au fond du trottoir
    { const pa = (r) => dans(r.s, [1175, 1265], [1450, 1550]); band(B.mural, rows, (r) => (pa(r) ? [34.3, r.gR - .3] : null), (r) => (pa(r) ? [34.3, r.gR + 2.25] : null), W1, 26, 2.55); band(B.metal, rows, (r) => (pa(r) ? [34.25, r.gR + 2.25] : null), (r) => (pa(r) ? [34.36, r.gR + 2.25] : null), [.3, .3, .3], 4, 1); }
    // clôture légère le long du quai Perrache
    // sol sous le viaduc ferroviaire, et raccord de terre entre le muret et le quai
    { const sv = (r) => dans(r.s, [280, 335]), yv = (r) => lerp(1.12, 1.04, clamp((r.s - 285) / 45, 0, 1)); band(B.concrete, rows, (r) => (sv(r) ? [r.SR + 1.0, Math.min(yv(r), r.h - .05)] : null), (r) => (sv(r) ? [28.4, yv(r) + .04] : null), [.085, .084, .083], 6, 6); const tr = (r) => dans(r.s, [325, 505]); band(B.concrete, rows, (r) => (tr(r) ? [r.SR + 1.2, Math.min(1.12, r.h - .04)] : null), (r) => (tr(r) ? [12.9, 1.06] : null), [.105, .095, .06], 4, 4); }
    { const gl = (r) => dans(r.s, [335, 500]), xg = (r) => r.SR + 2.35, yg = (r) => Math.max(r.gR, r.h - .5); band(B.metal, rows, (r) => (gl(r) ? [xg(r), yg(r) + .5] : null), (r) => (gl(r) ? [xg(r) - .07, yg(r) + .66] : null), ACIER, 4, 1); band(B.metal, rows, (r) => (gl(r) ? [xg(r) - .07, yg(r) + .66] : null), (r) => (gl(r) ? [xg(r), yg(r) + .82] : null), shade(ACIER, 1.1), 4, 1); for (let q = Math.ceil(ctx.s0 / 2) * 2; q < ctx.s1; q += 2) if (q > 335 && q < 500) { const r = this.rangee(q); boxAt(B.metal, r, xg(r) + .08, yg(r) - .1, .08, .9, .12, shade(ACIER, .75)); } }
    this.garde(ctx, (r) => dans(r.s, [2060, 2160]), (r) => r.SR + 1.95, (r) => Math.max(r.gR, r.h - .4), [.05, .055, .055], 1.35, .45, .04);
    this.garde(ctx, (r) => dans(r.s, [555, 1580]), () => 16.08, (r) => r.h - .45, [.045, .05, .05], 1.15, .4, .035);
    // pont Pasteur / La Mulatière : bordure, garde-corps bleu-gris
    const pt = (r) => dans(r.s, [2210, 2414]); band(B.muret, rows, (r) => (pt(r) ? [r.SR + .32, r.h] : null), (r) => (pt(r) ? [r.SR + .34, r.h + .15] : null), BET2, 5, 1.7); band(B.muret, rows, (r) => (pt(r) ? [r.SR + .34, r.h + .15] : null), (r) => (pt(r) ? [r.SR + .62, r.h + .15] : null), BET2, 5, 1.7);
    const po = (r) => dans(r.s, [2240, 2414]); this.garde(ctx, po, (r) => r.SR + 4.55, hh, [.56, .61, .635], 1.12, .16, .085); band(B.mur, rows, (r) => (po(r) ? [r.SR + 4.75, r.h - 1.9] : null), (r) => (po(r) ? [r.SR + 4.75, r.h + .1] : null), [.6, .64, .66], 6, 6);
    // rive gauche (sens Marseille → Lyon) : parapet sur le Rhône
    const rg = (r) => r.s < 4955 && !dans(r.s, [1690, 1782], [2188, 2236]); this.dba(ctx, rows, (r) => (dans(r.s, [2236, 2432]) ? r.NO - .5 : rg(r) ? r.NO - 1.0 : null), hN, -1, .88);
    const quai = (r) => r.gL < r.hN - .9 && !dans(r.s, [1500, 1800], [2432, 3300]) || dans(r.s, [452, 1500], [2700, 4965]); band(B.mur, rows, (r) => (quai(r) ? [r.NO - 1.5, r.hN + .05] : null), (r) => (quai(r) ? [r.NO - 1.75, EAU - .2] : null), shade(W1, .9), 6, 6);
    this.garde(ctx, (r) => dans(r.s, [2240, 2425]), (r) => r.NO - 4.3, hN, [.56, .61, .635], 1.12, .32, .085); band(B.mur, rows, (r) => (dans(r.s, [2240, 2425]) ? [r.NO - 4.5, r.hN - 1.9] : null), (r) => (dans(r.s, [2240, 2425]) ? [r.NO - 4.5, r.hN + .1] : null), [.6, .64, .66], 6, 6);
    // sortie 1.3 : murets de chantier peints en jaune au pied, entre la bretelle et le quai
    { const P0 = LY_SORTIES[0].P, at = (s, k) => { let i = 0; while (i < P0.length - 2 && P0[i + 1][0] < s) i++; const a = P0[i], b = P0[i + 1], f = clamp((s - a[0]) / (b[0] - a[0]), 0, 1); return a[k] === null || b[k] === null ? null : lerp(a[k], b[k], f); }, on = (r) => dans(r.s, [1635, 1850]), X = (r) => (on(r) ? at(r.s, 2) + .5 : null), Y = (r) => at(r.s, 3) ?? r.h;
      this.dba(ctx, rows, X, Y, 1, .8, [.98, .95, .90]); band(B.metal, rows, (r) => (on(r) ? [X(r) - .012, Y(r) + .01] : null), (r) => (on(r) ? [X(r) + .012, Y(r) + .16] : null), rgb(0xc9962e), 4, 1); }
    // rampe et viaduc de la Confluence : mur peint, puis poutre de rive et piles rondes au-dessus de la rue
    { const P0 = LY_SORTIES[0].P, sol = (q) => { let i = 0; while (i < P0.length - 2 && P0[i + 1][0] < q) i++; const a = P0[i], b = P0[i + 1], f = clamp((q - a[0]) / (b[0] - a[0]), 0, 1); return a[3] === null || b[3] === null ? null : lerp(a[3], b[3], f); }, X = (r) => r.SR + 1.46, bas = (r) => sol(r.s) ?? r.h - .1;
      const wa = (r) => dans(r.s, [1764, 1890]), wb = (r) => dans(r.s, [1760, 1800], [2085, 2200]); band(B.mural, rows, (r) => (wa(r) && r.s >= 1800 ? [X(r), bas(r) - .2] : null), (r) => (wa(r) && r.s >= 1800 ? [X(r), r.h - .25] : null), [.95, .95, .95], 26, 6.8);
      band(B.mur, rows, (r) => (wb(r) ? [X(r), Math.min(bas(r), r.gR) - .3] : null), (r) => (wb(r) ? [X(r), r.h + .05] : null), W1, 6, 6); band(B.muret, rows, (r) => (wa(r) ? [X(r) + .06, r.h - .3] : null), (r) => (wa(r) ? [X(r) + .06, r.h + .05] : null), BET2, 5, 1.7);
      const vi = (r) => dans(r.s, [1888, 2088]), c = [.42, .41, .39]; band(B.mur, rows, (r) => (vi(r) ? [X(r) + .05, r.h - 1.25] : null), (r) => (vi(r) ? [X(r) + .05, r.h + .05] : null), [.8, .79, .76], 6, 6); band(B.concrete, rows, (r) => (vi(r) ? [X(r) + .05, r.h - 1.25] : null), (r) => (vi(r) ? [r.NO - 1.6, r.hN - 1.25] : null), [.16, .155, .15], 6, 6);
      for (let q = Math.ceil((ctx.s0 - 1896) / 14) * 14 + 1896; q < ctx.s1; q += 14) if (q >= 1896 && q < 2084) { const r = this.rangee(q), y = bas(r) - .3; for (const l of [X(r) - 1.5, r.SR * .42, -3.6, r.NO + 1.4]) { const h = (l > -1 ? r.h : r.hN) - 1.7 - y; for (const e of [0, .785]) boxRot(B.concrete, r, l, y, .95, h, e, c); boxAt(B.concrete, r, l, y + h, 1.7, .5, 1.5, shade(c, .85)); } }
      if (inS(1889)) { const r = this.rangee(1889); boxAt(B.mur, r, (X(r) + r.NO - 1.6) / 2, bas(r) - .3, X(r) - r.NO + 1.5, r.h - bas(r) - .9, .5, [.7, .69, .66], 6); } if (inS(2087)) { const r = this.rangee(2087); boxAt(B.mur, r, (X(r) + r.NO - 1.6) / 2, bas(r) - .3, X(r) - r.NO + 1.5, r.h - bas(r) - .9, .5, [.7, .69, .66], 6); } }
    // musoirs : amortisseurs verts
    for (const s of [1763, 2163, 2427]) if (s >= ctx.s0 && s < ctx.s1) { const e = s === 2163 ? -1 : 1, r = this.rangee(s - e * 1.2); boxAt(B.concrete, r, r.SR + 1.25, r.h, .62, .82, 1.0, [.01, .16, .10]); boxAt(B.concrete, this.rangee(s - e * 1.72), r.SR + 1.25, r.h + .3, .36, .34, .03, [.7, .72, .7]); }
  }

  // ---------- candélabres : mâts du terre-plein ----------
  candelabres(ctx) {
    const { B } = ctx, pts = []; const L = []; for (let s = 558; s < 2240; s += 40) if (Math.abs(s - 1787) > 6) L.push([s, 0, 12.5, 2]); L.push([356, -2.2, 12, 2], [398, -1.6, 12, 2], [478, 0, 12, 2], [518, 0, 12, 2]); for (let s = 2262; s < 2430; s += 38) L.push([s, 1, 12.5, 1], [s + 14, -1, 12.5, 1]); for (let s = 2450; s < 3300; s += 74) if (Math.abs(s - 2546) > 28) L.push([s, 0, 14, 2]); L.push([85, 0, 14, 0], ...LAMPES_SUD);
    for (const [s, w, h, n] of L) { if (s < ctx.s0 || s >= ctx.s1) continue; const r = this.rangee(s), la = w === 1 ? r.SR + 1.5 + lyEp(s) * 1.7 + (s > 4090 && s < 4200 ? (s - 4070) * .055 : 0) : w === -1 ? r.NO - 1.4 : w < 0 ? w : Math.min(0, Math.max(-1.9, r.NI / 2 + .05)), y = w === -1 ? r.hN : r.h, c = rgb(0x9a9890);
      for (let k = 0; k < 3; k++) boxAt(B.metal, r, la, y + (k ? h * k / 3 : 0), .17 - k * .035, h / 3 + .02, .17 - k * .035, c);
      const D = n === 2 ? [-1, 1] : n === 1 ? [w === 1 ? -1 : 1] : []; for (const d of D) { this.barre(B.metal, P(r, la, y + h - .1), P(r, la + d * 1.5, y + h + .28), .08, c); boxAt(B.metal, r, la + d * 1.75, y + h + .22, .75, .12, .3, rgb(0x777a7a)); const q = P(r, la + d * 1.75, y + h + .15); pts.push(...q); } }
    // quai : mâts fins à double crosse, un feu sur la rue, un feu plus bas sur le trottoir
    for (const [s, l, y] of LY_LAMPES) { if (s < ctx.s0 || s >= ctx.s1) continue; const r = this.rangee(s), c = rgb(0x4c5254), e = s > 2500 ? 7.5 : 8.6; boxAt(B.metal, r, l, y, .24, .9, .24, c); boxAt(B.metal, r, l, y + .9, .13, e - .9, .13, c);
      this.barre(B.metal, P(r, l, y + e - .1), P(r, l - 1.7, y + e + .22), .07, c); boxAt(B.metal, r, l - 1.95, y + e + .16, .72, .09, .26, c); pts.push(...P(r, l - 1.95, y + e + .1)); if (s < 2500) { this.barre(B.metal, P(r, l, y + 5.2), P(r, l + .9, y + 5.35), .06, c); boxAt(B.metal, r, l + 1.1, y + 5.3, .5, .08, .22, c); pts.push(...P(r, l + 1.1, y + 5.24)); } }
    if (ctx.s0 >= SAO0) lampesSao(this, ctx, pts); else if (ctx.s0 >= VAL0) lampesVal(this, ctx, pts); else if (ctx.s0 >= CAL0) lampesCal(this, ctx, pts); else if (ctx.s0 >= NORD0) lampesNord(this, ctx, pts); else if (ctx.s0 >= SOIE0) lampesSoie(this, ctx, pts); else if (ctx.s0 >= BRON0) lampesBron(this, ctx, pts); else if (ctx.s0 >= PAR0) lampesPar(this, ctx, pts); else if (ctx.s0 >= EST0) lampesEst(this, ctx, pts);
    if (pts.length) { const T = this.T, g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pts, 3)); ctx.c.geoms.push(g); ctx.g.add(new T.Points(g, this.mats.lampGlow)); }
  }

  // ---------- ponts qui enjambent la M7 ----------
  dalle(V, r0, r1, a, b, y0, y1, c, cd) { // tablier entre deux abscisses, latéral a..b
    const q = (r, l, y) => P(r, l, y), F = (v, p, k, u = 6) => { const e = Math.hypot(p[1][0] - p[0][0], p[1][2] - p[0][2]), f = Math.hypot(p[2][0] - p[1][0], p[2][1] - p[1][1], p[2][2] - p[1][2]); v.quad(v.v(...p[0], 0, 0, k), v.v(...p[1], e / u, 0, k), v.v(...p[2], e / u, f / u, k), v.v(...p[3], 0, f / u, k)); };
    F(V, [q(r0, a, y0), q(r0, b, y0), q(r0, b, y1), q(r0, a, y1)], c); F(V, [q(r1, a, y0), q(r1, b, y0), q(r1, b, y1), q(r1, a, y1)], c); F(V, [q(r0, a, y0), q(r0, b, y0), q(r1, b, y0), q(r1, a, y0)], cd); F(V, [q(r0, a, y1), q(r0, b, y1), q(r1, b, y1), q(r1, a, y1)], c);
  }
  ponts(ctx) {
    if (ctx.s0 >= EST0) tabliers(this, ctx);
    if (ctx.s0 >= EST0) return;
    const { B } = ctx, inn = (s) => s >= ctx.s0 && s < ctx.s1;
    if (ctx.s0 >= SUD0) { pontsSud(this, ctx); return; }
    if (inn(300)) { // viaduc ferroviaire de Perrache : poutres d'acier rivetées sur culées de pierre
      const a = this.rangee(295), b = this.rangee(322), m = this.rangee(308), y0 = a.h + 4.75, y1 = y0 + 1.55, vert = [.47, .495, .505], pierre = [.95, .84, .68], av = { ...m, s: 0 };
      const E = (r, l) => l * .045; void E;
      for (const [r, d] of [[a, -1], [b, 1]]) { const c = { ...r }; boxAt(B.metal, c, -28, y0, 210, y1 - y0, .5, vert); boxAt(B.metal, c, -28, y1, 210, .14, .9, shade(vert, 1.25)); boxAt(B.metal, c, -28, y0 - .06, 210, .12, .8, shade(vert, 1.25)); for (let l = -132; l < 76; l += 1.9) boxAt(B.metal, this.rangee(r.s + d * .3), l, y0, .12, y1 - y0, .14, shade(vert, 1.15)); for (let l = -132; l < 76; l += 2.2) boxAt(B.metal, c, l, y1, .06, 1.15, .06, shade(vert, .9)); for (const y of [.55, 1.12]) boxAt(B.metal, c, -28, y1 + y, 210, .05, .05, shade(vert, .9)); }
      this.dalle(B.metal, a, b, -133, 77, y0 + .5, y1 - .1, shade(vert, .6), shade(vert, .32)); for (let s = 298; s < 321; s += 3.2) boxAt(B.metal, this.rangee(s), -28, y0 + .05, 210, .5, .28, shade(vert, .45));
      for (const [l, w] of [[-3.6, 1.6], [-24.6, 2], [28.6, 1.6]]) { boxAt(B.mur, m, l, Math.min(m.h, lyTab('hN', 308)) - 3, w, y0 - m.h + 3.6, 27.5, pierre, 6); }
      // côté quai : rangées de colonnes en fonte, chapiteau et console, panneaux moulurés et médaillons sur la poutre de rive
      for (let j = 0; j < 7; j++) for (const l of [11.5, 17.6, 23.4]) { const q = this.rangee(295.6 + j * 4.35), c = shade(vert, j % 6 ? .55 : .92), y = Math.min(q.h, q.gR) - .6; for (const [e, f] of [[.34, .2], [.2, .34]]) boxAt(B.metal, q, l, y, e, y0 - y - .5, f, c); boxAt(B.metal, q, l, y, .62, 1.35, .62, c); boxAt(B.metal, q, l, y0 - .95, .5, .16, .5, shade(c, 1.15)); boxAt(B.metal, q, l, y0 - .62, .72, .66, .72, shade(c, 1.15)); }
      for (let l = -14; l < 28; l += 4.4) { const q = this.rangee(294.68), z = this.rangee(294.62), cl = shade(vert, 1.32); boxAt(B.metal, this.rangee(294.35), l - 2.2, y0 + .1, .2, y1 - y0 + .2, .8, shade(vert, 1.18)); for (const [x, w] of [[-1.25, 1.2], [1.25, 1.2]]) { boxAt(B.metal, q, l + x, y0 + .36, w, .82, .06, cl); boxAt(B.metal, z, l + x, y0 + .44, w - .16, .66, .06, shade(vert, .92)); } boxAt(B.metal, q, l, y0 + .52, .62, .5, .06, cl); boxAt(B.metal, z, l, y0 + .6, .42, .34, .06, shade(vert, .8)); }
      boxAt(B.mur, this.rangee(325), -4.6, m.h - .5, 4.2, 9.2, 5.6, pierre, 6); boxAt(B.mur, this.rangee(325), -4.6, m.h + 8.7, 4.8, .5, 6.2, shade(pierre, 1.15), 6);
      const mt = rgb(0x5a5f60); for (const s of [299, 318]) { const r = this.rangee(s); for (let l = -120; l < 76; l += 32) { boxAt(B.metal, r, l, y1, .32, 8.6, .32, mt); for (const y of [6.4, 7.4]) boxAt(B.metal, r, l + 16, y1 + y, 32, .12, .12, mt); for (let j = 0; j < 8; j++) this.barre(B.metal, P(r, l + j * 4, y1 + 6.4), P(r, l + j * 4 + 4, y1 + 7.4), .07, mt); } }
      for (let j = 0; j < 7; j++) for (const y of [5.3, 6.3]) this.barre(B.metal, P(this.rangee(296 + j * 4), -132, y1 + y), P(this.rangee(296 + j * 4), 76, y1 + y), .035, [.02, .02, .02]); void av;
    }
    if (inn(2546)) { // place de La Mulatière : dalle sur la M7
      const a = this.rangee(2524), b = this.rangee(2569), y0 = a.h + 4.55, l0 = a.NO - 1.7, l1 = a.SR + 1.8, y1 = Math.max(y0 + 1.1, a.gR + .1); this.dalle(B.mur, a, b, l0, l1, y0, y1, [.62, .60, .57], [.13, .13, .13]);
      for (let l = l0 + 1; l < l1; l += 1.5) boxAt(B.concrete, this.rangee(2546.5), l, y0 - .45, .35, .5, 45, [.09, .088, .085]);
      const m = this.rangee(2546.5); for (const [l, w] of [[0, .7], [a.SR + 1.9, .5], [a.NO - 1.9, .5]]) boxAt(B.mur, m, l, m.h - .2, w, y0 - m.h + .4, 45, [.5, .48, .46], 6);
      const g = { ...ctx }; for (const [r, e] of [[a, -.2], [b, .2]]) { const n = Math.round((l1 - l0) / .17), c = rgb(0x8c8f8e); for (let i = 0; i <= n; i++) boxAt(B.metal, this.rangee(r.s + e), lerp(l0, l1, i / n), y1, .03, i % 12 ? 1.0 : 1.1, .05, c); boxAt(B.metal, this.rangee(r.s + e), (l0 + l1) / 2, y1 + 1.0, l1 - l0, .08, .1, c); } void g;
    }
    if (inn(2901)) { // passerelle piétonne rouge-brun
      const c = [.24, .085, .06], r = this.rangee(2901), y = r.h + 5.15; boxAt(B.metal, r, 4, y, 42, .75, 2.9, c); for (const e of [-1.45, 1.45]) { const q = this.rangee(2901 + e); boxAt(B.metal, q, 4, y + 1.85, 42, .09, .09, shade(c, 1.2)); for (let l = -17; l <= 25; l += .5) boxAt(B.metal, q, l, y + .7, .035, 1.2, .035, shade(c, 1.1)); } for (const l of [-16, 0, 15.2]) boxAt(B.mur, r, l, r.h - 1, .8, 6.3, .8, [.7, .68, .64], 6); }
  }

  // ---------- pont ferroviaire en treillis de La Mulatière (1 : 1, membrures relevées sur le photomaillage) ----------
  treillis(ctx) {
    if (!(2241 >= ctx.s0 && 2241 < ctx.s1)) return; const M = ctx.B.metal, c = TREIL, cs = shade(c, .82);
    const H = [9.3, 9.35, 9.7, 10.2, 10.8, 11.4, 12.1, 13.3, 14.9, 16.6, 18.2, 20.2, 22.7, 22.7, 20.2, 18.2, 16.3, 14.5, 13.3, 12.0, 11.1, 10.6, 10.3, 9.9, 9.8, 9.9, 10.5, 11.0, 11.9, 12.9, 14.4, 16.1, 17.8, 19.6, 21.9, 23.0, 20.7, 18.8, 17.0, 15.3, 13.6, 12.2, 11.4, 10.8, 10, 9.8, 9.4, 9.3], bas = 4.9;
    const hat = (d) => { const f = clamp(d / 4, 0, H.length - 1.01), i = Math.floor(f); return lerp(H[i], H[i + 1], f - i); };
    const Q = [[[-470.19, 549.61], [-562.22, 714.12], 188.5], [[-478.24, 545.17], [-568.9, 710.3], 188.5]], pt = (q, d, y) => [lerp(q[0][0], q[1][0], d / q[2]), y, lerp(q[0][1], q[1][1], d / q[2])];
    const N = []; for (let i = 0; i <= 24; i++) N.push(i < 7 ? i * 50 / 6.5 : 0); const no = [0, 8.3, 16.6, 24.9, 33.2, 41.6, 50, 58.7, 67.4, 76.1, 84.8, 93.5, 102.2, 110.9, 119.6, 128.8, 138, 146.4, 154.8, 163.2, 171.6, 180, 188.5]; void N;
    for (const q of Q) for (let i = 0; i < no.length - 1; i++) {
      const a = no[i], b = no[i + 1], ta = pt(q, a, hat(a)), tb = pt(q, b, hat(b)), ba = pt(q, a, bas), bb = pt(q, b, bas); this.barre(M, ta, tb, .62, c, .5); this.barre(M, ba, bb, .55, c, .75); this.barre(M, ba, ta, .34, c); if (hat(a) - bas > 5.4) { const mm = pt(q, (a + b) / 2, (hat(a) + hat(b)) / 4 + bas / 2); void mm; }
      const up = hat(b) > hat(a), h = Math.max(hat(a), hat(b)) - bas; if (h < 6.2) { this.barre(M, up ? ta : ba, up ? bb : tb, .26, cs); } else { const ya = lerp(bas, hat(a), .5), yb = lerp(bas, hat(b), .5), ma = pt(q, a, ya), mb = pt(q, b, yb); this.barre(M, ma, mb, .24, cs); this.barre(M, up ? ta : ma, up ? mb : tb, .24, cs); this.barre(M, up ? ma : ba, up ? bb : mb, .24, cs); }
      if (i === no.length - 2) this.barre(M, bb, tb, .34, c); }
    for (const d of no) { const a = pt(Q[0], d, 0), b = pt(Q[1], d, 0), y = hat(d); this.barre(M, [a[0], bas, a[2]], [b[0], bas, b[2]], .3, cs, .55); if (y - bas > 6.4) { this.barre(M, [a[0], y, a[2]], [b[0], y, b[2]], .34, c); if (y > 18) for (let k = 0; k < 3; k++) { const y0 = lerp(bas + 5.6, y, k / 3), y1 = lerp(bas + 5.6, y, (k + 1) / 3); this.barre(M, [a[0], y0, a[2]], [b[0], y1, b[2]], .16, cs); this.barre(M, [b[0], y0, b[2]], [a[0], y1, a[2]], .16, cs); this.barre(M, [a[0], y0, a[2]], [b[0], y0, b[2]], .2, cs); } } }
    for (const [e0, e1] of [[.18, .3], [.7, .82]]) for (const e of [e0, e1]) { const l = (d) => { const a = pt(Q[0], d, 0), b = pt(Q[1], d, 0); return [lerp(a[0], b[0], e), bas + .5, lerp(a[2], b[2], e)]; }; for (let i = 0; i < no.length - 1; i++) this.barre(M, l(no[i]), l(no[i + 1]), .12, [.2, .14, .11]); }
    { const a = pt(Q[0], 0, 0), b = pt(Q[1], 0, 0), e = pt(Q[1], 188.5, 0), f = pt(Q[0], 188.5, 0), V = ctx.B.concrete, k = [.16, .125, .1], y = bas + .33; V.quad(V.v(a[0], y, a[2], 0, 0, k), V.v(b[0], y, b[2], 1, 0, k), V.v(e[0], y, e[2], 1, 1, k), V.v(f[0], y, f[2], 0, 1, k)); }
    const pil = (d) => { for (const q of Q) { const p = pt(q, d, 0); boxMonde(ctx.B.mur, p[0], EAU - 1, p[2], 4.2, bas - EAU + .7, 4.2, [.8, .76, .7]); } }; pil(50); pil(138);
  }

  // ---------- portiques et panneaux ----------
  plaque(ctx, r, lat, y, tex, w, h, dos = false, ep = .08) {
    const T = this.T, g = new T.PlaneGeometry(w, h), m = new T.Mesh(g, this.signMat(tex)), d = dos ? 1 : -1, q = P(r, lat, y); m.position.set(q[0] + r.tx * d * (ep / 2 + .02), y, q[2] + r.tz * d * (ep / 2 + .02)); m.rotation.y = Math.atan2(r.tx * d, r.tz * d); (ctx.pan ||= []).push({ s: r.s, l: lat, y, w, h, dos: !!dos, geo: g, loc: (x, yy) => [dos ? -x : x, yy, 0] }); ctx.c.geoms.push(g); ctx.g.add(m); if (ep) boxAt(ctx.B.metal, r, lat, y - h / 2, w, h, ep, rgb(0x8b9092));
  }
  portique(ctx, s, l0, l1, o = {}) {
    const { B } = ctx, r = this.rangee(s), y = (l0 + l1 < 0 ? r.hN : r.h), h = o.h || 6.1, c = o.c || rgb(0xc9c7bf), hb = 1.35;
    for (const l of [l0, l1]) { boxAt(B.metal, r, l, y - .2, .5, h + hb + .2, .62, c); }
    if (o.tube) { for (const e of [0]) boxAt(B.metal, this.rangee(s + e), (l0 + l1) / 2, y + h + .25, l1 - l0, .5, .5, c); }
    else { for (const e of [-.45, .45]) { const q = this.rangee(s + e); for (const yy of [0, hb - .12]) boxAt(B.metal, q, (l0 + l1) / 2, y + h + yy, l1 - l0, .14, .1, c); for (let l = l0; l < l1; l += 1.45) { boxAt(B.metal, q, l, y + h, .08, hb, .06, shade(c, .9)); } boxAt(B.metal, this.rangee(s + e * (o.plein ? 1.02 : .96)), (l0 + l1) / 2, y + h + .12, l1 - l0 - .1, hb - .24, .03, shade(c, o.plein ? .86 : .62)); }
      if (o.cotes) for (const l of [l0 - .1, l1 + .1]) for (const k of [2.9, 4.2]) { boxAt(B.metal, this.rangee(s - .5), l, y + k, 1.0, 1.05, .25, rgb(0x2b2f33)); boxAt(B.metal, this.rangee(s - .64), l, y + k + .08, .86, .88, .02, rgb(0x14171a)); } boxAt(B.metal, r, (l0 + l1) / 2, y + h - .02, l1 - l0, .05, .9, shade(c, .5)); }
    for (const l of o.feux || []) { const q = this.rangee(s - .62); boxAt(B.metal, q, l, y + h + .22, .98, .98, .22, rgb(0xb9bdbd)); boxAt(B.metal, this.rangee(s - .74), l, y + h + .25, .92, .92, .03, rgb(0x15171a)); boxAt(B.metal, this.rangee(s - .77), l, y + h + .42, .58, .58, .03, rgb(0x2c2f2c)); }
    for (const p of o.pan || []) this.plaque(ctx, this.rangee(s - (o.tube ? .35 : .55)), p.x, y + (p.y || h + hb + .1) + p.t.h * (p.k || 1) / 2, p.t.tex, p.t.w * (p.k || 1), p.t.h * (p.k || 1));
    for (const [x, w, hh, yy] of o.dos || []) { const q = this.rangee(s + .6); boxAt(B.metal, q, x, y + (yy || h + .4), w, hh, .07, rgb(0x9ba1a4)); for (let i = 0; i <= Math.round(hh / .5); i++) boxAt(B.metal, this.rangee(s + .52), x, y + (yy || h + .4) + i * .5, w, .05, .06, rgb(0x767c80)); }
    if (o.ech) for (const e of [-.3, .3]) { const q = this.rangee(s + e); boxAt(B.metal, q, o.ech, y + 2, .04, h, .04, c); }
  }
  portiques(ctx) {
    const { B } = ctx, T = this.T, inn = (s) => s >= ctx.s0 && s < ctx.s1, SR = (s) => lyTab('SR', s) + 1.75, G = (s) => -.05; if (ctx.s0 >= SAO0) { portiquesSao(this, ctx); return; } if (ctx.s0 >= VAL0) { portiquesVal(this, ctx); return; } if (ctx.s0 >= CAL0) { portiquesCal(this, ctx); return; } if (ctx.s0 >= NORD0) { portiquesNord(this, ctx); return; } if (ctx.s0 >= SOIE0) { portiquesSoie(this, ctx); return; } if (ctx.s0 >= BRON0) { portiquesBron(this, ctx); return; } if (ctx.s0 >= PAR0) { portiquesPar(this, ctx); return; } if (ctx.s0 >= EST0) { portiquesEst(this, ctx); return; } if (ctx.s0 >= SUD0) { portiquesSud(this, ctx); return; }
// v68 : relevé 2026 (Street View, mai et juin). pile() empile des plaques séparées, de bas en haut
    const pile = (q, x, y, L, w) => { for (const o of L) { const t = ligneLyon(T, { w, ...o }); this.plaque(ctx, this.rangee(q), x, y + t.h / 2, t.tex, t.w, t.h, false, .05); y += t.h + .05; } return y; };
    const CONF = (tete) => [{ musee: ['musée des', 'confluences'], h: .8 }, { t: ['LA CONFLUENCE'], g: 1, h: .52 }, { t: ['GERLAND'], g: 1, h: .52 }, { num: '1.3', h: .78, ...tete }], OUL = (d) => [{ t: ['OULLINS-CENTRE', 'LA MULATIÈRE'], g: 1, h: .84 }, { num: '2', dist: d, h: .74 }];
    if (inn(742)) { this.portique(ctx, 742, G(), SR(742), { plein: 1, feux: [1.8, 3.3, 6.3, 9.7, 11.15], cotes: 1 }); const r = this.rangee(742); pile(741.15, 9.65, r.h + 7.15, CONF({ dist: '1000 m' }), 2.7); }
    if (inn(795)) { this.portique(ctx, 795, G(), SR(795), { plein: 1, c: rgb(0xb9b9b3) }); const r = this.rangee(795); for (const l of [2.6, 6.1, 9.4]) { boxAt(B.metal, this.rangee(794.4), l, r.h + 6.25, 1.3, .62, .1, rgb(0x5a5d5e)); boxAt(B.metal, this.rangee(794.33), l, r.h + 6.33, .5, .4, .12, rgb(0x2a2c2d)); } }
    if (inn(1302)) { const e = ecranEteint(T, 5.6, 2.45, 1); this.portique(ctx, 1302, G(), SR(1302), { feux: [3.15, 9.95], ech: -.35 }); const r = this.rangee(1302); boxAt(B.metal, this.rangee(1301.75), 6.55, r.h + 5.72, 5.7, 2.55, .9, rgb(0x10151d)); this.plaque(ctx, this.rangee(1301.2), 6.55, r.h + 7.0, e.tex, e.w, e.h); for (const l of [1.25, 2.1]) boxAt(B.metal, this.rangee(1301.5), l, r.h + 6.35, .72, .95, .3, rgb(0xa9a69b)); }
    if (inn(1464)) this.portique(ctx, 1464, G(), SR(1464), { plein: 1, feux: [1.65, 3.2, 6.3, 9.35, 10.85], ech: SR(1464) - .5 });
    if (inn(1614)) { const D = SR(1614) + 3.6; this.portique(ctx, 1614, G(), D, { plein: 1, h: 5.5, feux: [1.2, 3.2, 7.0, 10.6, 13.4, 14.4], ech: D - .5 }); const r = this.rangee(1614), c = rgb(0xc9c7bf); for (const l of [G(), D]) boxAt(B.metal, r, l, r.h + 6.8, .5, 2.9, .62, c); boxAt(B.metal, r, D / 2, r.h + 9.35, D, .35, .45, c); let y = pile(1613.1, D - 2.2, r.h + 7.0, CONF({ fl: 1 }), 3.3); const e = ecranEteint(T, 3.3, 1.35); this.plaque(ctx, this.rangee(1613.1), D - 2.2, y + .72, e.tex, e.w, e.h, false, .3); pile(1613.1, D - 5.75, r.h + 7.0, OUL('750 m'), 3.3); }
    if (inn(2160)) { this.portique(ctx, 2160, G(), 20.6, { tube: true, h: 6.4, c: rgb(0xb4b9bb) }); const r = this.rangee(2160), q = 2159.65; let y = pile(q, 6.3, r.h + 5.55, [{ t: ['OULLINS-LA SAULAIE'], fl3: 1, h: 1.3 }, { fond: 'vert', t: ['MARSEILLE', 'ST ÉTIENNE'], cart: ['A7', 'A47'], h: 1.35 }].reverse().reverse(), 7.6); for (const l of [4.2, 8.4]) { const t = triangleVirage(T); this.plaque(ctx, this.rangee(q), l, y + .72, t.tex, t.w, t.h, false, .001); } { const t = cartouche(T, 'M7'); this.plaque(ctx, this.rangee(q), 6.3, y + .28, t.tex, t.w, t.h); } pile(q, 11.9, r.h + 5.6, OUL('250 m'), 2.8); }
    // sens opposé : vus de dos
    if (inn(265)) this.portique(ctx, 265, lyTab('NO', 265) - 1.4, lyTab('NI', 265) + 1.6, { dos: [[-15, 5, 2.6], [-10.5, 3, 2.2]] });
    if (inn(443)) this.portique(ctx, 443, lyTab('NO', 443) - 1.4, lyTab('NI', 443) + 1.1, { dos: [[-11.5, 4.4, 2.4, 6.9], [-6.2, 3.4, 2.4, 6.9]] });
    if (inn(1282)) this.portique(ctx, 1282, lyTab('NO', 1282) - 1.5, -.75, { dos: [[-9.4, 4.8, 2.6, 6.8], [-4.6, 3.8, 2.6, 6.8]], ech: lyTab('NO', 1282) - 1.1 });
    if (inn(2190)) this.portique(ctx, 2190, -17.4, -.8, { dos: [[-12, 5.4, 2.4], [-5.2, 5.6, 2.4]] });
    if (inn(2938)) this.portique(ctx, 2938, lyTab('NO', 2938) - 1.4, -.75, { dos: [[-8.8, 3.4, 2.2, 6.6], [-4.6, 3.6, 2.2, 6.6]] });
    if (inn(1787)) { const r = this.rangee(1787), c = rgb(0xa9a79f), e = ecranLosange(T); boxAt(B.metal, r, -1.1, r.h, .62, 6.4, .62, c); for (const y of [5.3, 6.5]) boxAt(B.metal, r, -1.1, r.h + y, 6.4, .12, .8, c); boxAt(B.metal, r, -1.1, r.h + 5.4, 6.2, 1.1, .5, shade(c, .8)); this.plaque(ctx, this.rangee(1786.5), 2.35, r.h + 6.3, e.tex, e.w, e.h, false, .3); }
    // panneaux sur poteau
    const pot = (s, lat, l) => { if (!inn(s)) return; const r = this.rangee(s); let y = r.h + 2.1; for (const t of l) { const k = t.k || 1; this.plaque(ctx, this.rangee(s - .1), lat, y + t.h * k / 2, t.tex, t.w * k, t.h * k, false, .04); y += t.h * k + .08; } boxAt(ctx.B.metal, r, lat, r.h, .09, y - r.h, .09, rgb(0x8f9598)); };
    const m35 = mention(T, '3,5 t'), rap = mention(T, 'RAPPEL', 1.1), g70 = { ...disque(T, '70'), k: 1.25 }, g50 = { ...disque(T, '50'), k: 1.25 }, dep = { ...disque(T, 'dep'), k: 1.1 };
    pot(392, -1.5, [g70]); pot(396, SR(396) + .5, [disque(T, '70')]); pot(610, 0, [dep]); pot(1010, SR(1010) + .2, [disque(T, '70')]); pot(1470, 0, [disque(T, '70')]); if (inn(1612)) pot(1612, SR(1612) + 3.0, [disque(T, '50')]);
    // entrée de la zone à 50 : potences à barrière relevée, de chaque côté
    for (const l of [-.55, SR(1766) + .7]) if (inn(1766)) { const r = this.rangee(1766); for (let k = 0; k < 9; k++) boxAt(B.metal, r, l + .32 + k * .012, r.h + .9 + k * .58, .11, .58, .11, k % 2 ? rgb(0xb3201c) : rgb(0xe9e8e2)); boxAt(B.metal, r, l + .3, r.h, .34, 1.0, .34, rgb(0x2f6aa0)); boxAt(B.metal, this.rangee(1765.8), l, r.h + 2.0, .62, .56, .2, rgb(0x15171a)); pot(1765.6, l, [g50, m35, dep]); }
    pot(1862, -1.4, [disque(T, '50'), rap]); if (inn(2158)) pot(2158, 20.4, [disque(T, '50')]); pot(2214, 0, [disque(T, '50')]); pot(2232, SR(2232) + 3.2, [disque(T, 'cedez')]); pot(2300, SR(2300) + 2.2, [disque(T, '50'), dep]); pot(2470, 0, [disque(T, '50')]); pot(2656, SR(2656) + .6, [disque(T, '70'), m35, dep]);
    if (inn(2408)) { const r = this.rangee(2408), l = SR(2408) + 7.2; pile(2407.8, l, r.h + 2.6, OUL('').map((o) => (o.num ? { num: '2', fl: 1, h: .74 } : o)), 2.3); for (const e of [-.8, .8]) boxAt(B.metal, r, l + e, r.h - .3, .1, 3.4, .1, rgb(0x8f9598)); }
    // balise de divergence, au nez de la bretelle de Perrache
    if (inn(372)) { const r = this.rangee(372), l = 15.4, v = rgb(0x0f7a4c), w = rgb(0xf2f3ee), y = r.gR; for (let k = 0; k < 12; k++) { const a = k / 12 * 6.283, x = Math.cos(a) * .52, z = Math.sin(a) * .52; boxAt(B.metal, this.rangee(372 + z), l + x, y, .3, 1.15, .3, v); } boxAt(B.metal, this.rangee(371.3), l - .22, y + .45, .24, .34, .06, w); boxAt(B.metal, this.rangee(371.3), l + .22, y + .45, .24, .34, .06, w); }
  }

  // ---------- arbres réels et végétation basse ----------
  vegetation(ctx) {
    const T = this.T, L = this.arbres.get(ctx.k) || [], par = {}, d = new T.Object3D(), col = new T.Color(), W = [.36, .31, .30, .56, .12, .40, .3]; for (const a of L) (par[a[6]] ||= []).push(a);
    const G = [new T.Group(), new T.Group(), new T.Group()]; for (const g of G) ctx.g.add(g);
    for (const kd in par) { const A = par[kd], v = ctx.k % 2, g = this.arb[v][+kd === 6 ? 2 : kd]; ['near', 'mid', 'far'].forEach((n, i) => { const m = new T.InstancedMesh(g[n], this.leafMat, A.length); A.forEach((a, j) => { const [, x, y, z, h, r] = a, e = +kd === 6 ? .36 : clamp(r * (+kd === 0 ? 1.18 : 1) / (W[kd] * h), .75, 1.8); d.position.set(x, y - .1, z); d.rotation.set(0, (x * 7.3 + z * 3.1) % 6.28, 0); d.scale.set(h * e, h, h * e); d.updateMatrix(); m.setMatrixAt(j, d.matrix); const t = ((x * 13.7 + z * 5.3) % 1 + 1) % 1; col.setRGB(.86 + t * .2, .92 + t * .16, .78 + t * .14); m.setColorAt(j, col); }); m.castShadow = i < 2; m.receiveShadow = true; m.computeBoundingSphere(); G[i].add(m); }); }
    ctx.c.lod.push(G);
    // haies et herbes au pied des murets, îlots
    const pts = [], av = [], rd = ctx.rd; for (const r0 of ctx.rows.slice(0, -1)) for (let k = 0; k < 9; k++) { const r = this.rangee(r0.s + rd() * 5), s = r.s; let l = null, h = .3 + rd() * .5, y = 0; if (s > 335 && s < 520 && k < 6) { l = lerp(r.NI + 1.4, -1, rd()); y = lerp(r.hN, r.h, .5) - .1; } else if (s > 2070 && s < 2200 && k < 5) { l = lerp(r.NI + 1.1, -.8, rd()); y = lerp(r.hN, r.h, .5); } if (l !== null) pts.push([...P(r, l, y), h]); }
    for (const r0 of ctx.rows.slice(0, -1)) for (let k = 0; k < 16; k++) { const r = this.rangee(r0.s + rd() * 5), q = r.s; if (q > 334 && q < 505) pts.push([...P(r, r.SR + 1.6 + rd() * (q < 372 ? 1.4 : 3.2), Math.max(r.gR, r.h - .5) - .08), .2 + rd() * .45]); else if (q > 236 && q < 291 && k < 9) av.push([q, r.SR + 2.3 + rd() * 3.0, r.h - .9, 1.0 + rd() * 1.5 * clamp((q - 236) / 40, .3, 1)]); }
    const H = [...(this.haies.get(ctx.k) || []), ...av]; if (H.length) { const m = new T.InstancedMesh(this.buis, this.leafMat, H.length); H.forEach(([q, l, y, h], j) => { const r = this.rangee(q), p = P(r, l, y); d.position.set(p[0], p[1] - .06, p[2]); d.rotation.set(0, j * 2.4, 0); const e = (.72 + .35 * Math.sin(q * .31 + l) * Math.sin(q * .083) + rd() * .3) * (q < 560 && l < 19 ? .38 : 1), hh = h * clamp(e, .3, 1); d.scale.set(.66 + h * .30, hh, .66 + h * .30); d.updateMatrix(); m.setMatrixAt(j, d.matrix); const t = rd(); col.setRGB(.92 + t * .42, .70 + t * .26, .56 + t * .16); m.setColorAt(j, col); }); m.castShadow = false; m.receiveShadow = true; m.computeBoundingSphere(); ctx.g.add(m); }
    if (pts.length) { const m = new T.InstancedMesh(this.herbe, this.leafMat, pts.length); pts.forEach((p, j) => { d.position.set(p[0], p[1], p[2]); d.rotation.set(0, j * 1.7, 0); d.scale.set(p[3] * 1.5, p[3], p[3] * 1.5); d.updateMatrix(); m.setMatrixAt(j, d.matrix); col.setRGB(.8 + rd() * .25, .85 + rd() * .15, .62); m.setColorAt(j, col); }); m.receiveShadow = true; m.computeBoundingSphere(); ctx.g.add(m); }
  }
}
// pile : prisme carré tourné ; deux prismes croisés donnent une section octogonale
function boxRot(B, r, l, y, w, h, a, c) { const q = P(r, l, y), k = Math.cos(a), n = Math.sin(a); boxAt(B, { x: q[0], z: q[2], rx: k * r.rx + n * r.tx, rz: k * r.rz + n * r.tz, tx: -n * r.rx + k * r.tx, tz: -n * r.rz + k * r.tz }, 0, y, w, h, w, c, 6); }
function boxMonde(B, x, y, z, w, h, l, c) { boxAt(B, { x, z, rx: 1, rz: 0, tx: 0, tz: 1 }, 0, y, w, h, l, c, 6); }

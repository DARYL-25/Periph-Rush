// ============================================================
// Périph' Rush — v89 : écritures lisibles (panneaux, plaques)
//  • texture lue plus finement que le filtrage d'origine, puis accentuée : l'écart entre la version nette et la version
//    floue de l'écriture est renforcé, seulement quand le panneau est réduit à l'écran (de près, rien ne change) ;
//  • au loin, panneaux et plaques sont légèrement agrandis et reprennent leur taille réelle à l'approche
//    (un écran de téléphone montre la scène bien plus petite que l'œil ne la voit).
// ============================================================
import { clamp } from './utils.js';
export const NUIT = { value: 0 };   // 0 le jour, 1 la nuit (réglé par l'ambiance) : les fonds blancs n'éblouissent plus, l'écriture noire reste lisible
const LIRE = (force, biais) => `
uniform float lisNuit;
vec4 lisTex(sampler2D t, vec2 uv) {
  vec2 sz = vec2(textureSize(t, 0)), dx = dFdx(uv) * sz, dy = dFdy(uv) * sz; float l = .5 * log2(max(1e-6, min(dot(dx, dx), dot(dy, dy)) * .5 + max(dot(dx, dx), dot(dy, dy)) * .5)), k = smoothstep(-.3, 1.2, l);
  vec4 a = texture2D(t, uv, ${biais.toFixed(2)} * k), b = texture2D(t, uv, 1.9);
  vec3 c = a.rgb + (dot(a.rgb - b.rgb, vec3(.25, .6, .15)) * .6 + (a.rgb - b.rgb) * .4) * ${force.toFixed(2)} * k;
  c = clamp(max(c, a.rgb * (1.0 - .45 * k)), 0.0, 1.0);   // la teinte du fond est gardée
  float clair = smoothstep(.28, .6, dot(b.rgb, vec3(.25, .6, .15))); c = pow(c, vec3(1.0 + .85 * k * clair));   // écriture sombre sur fond clair : traits épaissis
  return vec4(c * (1.0 - lisNuit * (.12 + .38 * clair)), a.a);
}
`;
const grossir = (d0, d1, max) => `1.0 + (${max} - 1.0) * smoothstep(${d0.toFixed(1)}, ${d1.toFixed(1)}, lisD)`;
// matériau de panneau : l'attribut `pivot` (centre bas du groupe en repère monde, agrandissement permis) est facultatif
export function lisible(m, { force = .9, biais = -.8, pivot = false, led = false } = {}) {
  m.userData.sansNuit = led;
  const prev = m.onBeforeCompile, neuf = m.isCine ? m._user : null;
  m.onBeforeCompile = (sh, r) => {
    if (neuf) neuf.call(m, sh, r); else if (!m.isCine) prev?.call(m, sh, r);
    sh.uniforms.lisNuit = m.userData.sansNuit ? { value: 0 } : NUIT;
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\n' + LIRE(force, biais))
      .replace('#include <map_fragment>', '#ifdef USE_MAP\n\tvec4 sampledDiffuseColor = lisTex(map, vMapUv);\n\tdiffuseColor *= sampledDiffuseColor;\n#endif')
      .replace('#include <emissivemap_fragment>', '#ifdef USE_EMISSIVEMAP\n\ttotalEmissiveRadiance *= sampledDiffuseColor.rgb;\n#endif');
    if (pivot) sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 pivot;')
      .replace('#include <begin_vertex>', `#include <begin_vertex>\nif (pivot.w > 1.0) { float lisD = distance((modelMatrix * vec4(pivot.xyz, 1.0)).xyz, cameraPosition), e = 1.0 + (pivot.w - 1.0) * smoothstep(16.0, 60.0, lisD); transformed = pivot.xyz + (transformed - pivot.xyz) * e; }`);
  };
  m.customProgramCacheKey = () => 'lisible' + force + biais + pivot;
  return m;
}
// plaques d'immatriculation (instances) : agrandies autour de leur centre
export const PLAQUE_SOMMETS = `{ float lisD = distance((modelMatrix * instanceMatrix * vec4(0.0, 0.0, 0.0, 1.0)).xyz, cameraPosition); transformed.xy *= ${grossir(4, 10, 1.35)}; }`;
export const PLAQUE_LIRE = LIRE(1.1, -.9);

// agrandissement permis à chaque panneau d'un tronçon : ceux qui se touchent grandissent ensemble, sans jamais recouvrir le voisin.
// L : [{ s, l, y, w, h, geo, loc }] ; loc(x, y) → point local de la géométrie pour un décalage (travers, hauteur) depuis le centre du panneau
export function groupes(T, L, max = 1.5) {
  const n = L.length, g = L.map((_, i) => i), tete = (i) => (g[i] === i ? i : (g[i] = tete(g[i]))), ecart = (a, b) => [Math.max(a.l0 - b.l1, b.l0 - a.l1), Math.max(a.y0 - b.y1, b.y0 - a.y1)];
  for (const p of L) { p.l0 = p.l - p.w / 2; p.l1 = p.l + p.w / 2; p.y0 = p.y - p.h / 2; p.y1 = p.y + p.h / 2; }
  for (let i = 0; i < n; i++) for (let j = 0; j < i; j++) { const a = L[i], b = L[j]; if (Math.abs(a.s - b.s) > 1.5 || a.dos !== b.dos) continue; const [x, y] = ecart(a, b); if (x < .22 && y < .22) g[tete(i)] = tete(j); }
  const G = new Map(); L.forEach((p, i) => { const k = tete(i); let q = G.get(k); if (!q) G.set(k, q = { s: p.s, l0: 1e9, l1: -1e9, y0: 1e9, y1: -1e9, P: [], k: max, dos: p.dos }); q.l0 = Math.min(q.l0, p.l0); q.l1 = Math.max(q.l1, p.l1); q.y0 = Math.min(q.y0, p.y0); q.y1 = Math.max(q.y1, p.y1); q.P.push(p); });
  const Q = [...G.values()];
  for (const a of Q) {   // place libre de chaque côté : le panneau grandit vers l'extérieur plutôt que sur son voisin
    let g = 1e9, d = 1e9; for (const b of Q) { if (a === b || Math.abs(a.s - b.s) > 1.5 || a.dos !== b.dos || Math.max(a.y0 - b.y1, b.y0 - a.y1) > 1.2) continue; if (b.l0 > a.l0) d = Math.min(d, b.l0 - a.l1); else g = Math.min(g, a.l0 - b.l1); }
    const w = a.l1 - a.l0, pg = Math.max(0, g / 2 - .05), pd = Math.max(0, d / 2 - .05); a.k = Math.min(max, 1 + (pg + pd) / w); const e = Math.max(.001, a.k - 1); a.cl = clamp((a.l0 + a.l1) / 2, a.l1 - pd / e, a.l0 + pg / e);
  }
  for (const q of Q) { const cl = q.cl; for (const p of q.P) { const [x, y, z] = p.loc(cl - p.l, q.y0 - p.y), N = p.geo.getAttribute('position').count, a = new Float32Array(N * 4); for (let i = 0; i < N; i++) a.set([x, y, z, q.k], i * 4); p.geo.setAttribute('pivot', new T.BufferAttribute(a, 4)); } }
}

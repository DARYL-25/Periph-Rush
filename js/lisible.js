// ============================================================
// Périph' Rush — v90 : écritures un peu plus nettes (panneaux, plaques), aux dimensions réelles
// La texture est lue un cran plus finement que le filtrage d'origine et son contraste est légèrement relevé quand elle est
// réduite à l'écran ; de près, rien ne change. Ni agrandissement, ni déformation des lettres (essai v89 abandonné).
// ============================================================
export const NUIT = { value: 0 };   // 0 le jour, 1 la nuit (réglé par l'ambiance) : les fonds blancs éblouissent un peu moins
export const LIRE = `
uniform float lisNuit;
vec4 lisTex(sampler2D t, vec2 uv) {
  vec2 sz = vec2(textureSize(t, 0)), dx = dFdx(uv) * sz, dy = dFdy(uv) * sz; float l = .5 * log2(max(1e-6, max(dot(dx, dx), dot(dy, dy)))), k = smoothstep(0.0, 1.5, l);
  vec4 a = texture2D(t, uv, -.6 * k), b = texture2D(t, uv, 1.5); const vec3 P = vec3(.25, .6, .15);
  float d = dot(a.rgb - b.rgb, P), clair = smoothstep(.28, .6, dot(b.rgb, P));
  vec3 c = clamp(max(a.rgb + d * .34 * k, a.rgb * (1.0 - .25 * k)), 0.0, 1.0); c = pow(c, vec3(1.0 + .38 * k * clair));
  return vec4(c * (1.0 - lisNuit * .26 * clair), a.a);
}
`;
export function lisible(m, { led = false } = {}) {
  m.userData.sansNuit = led; const neuf = m.isCine ? m._user : null, prev = m.onBeforeCompile;
  m.onBeforeCompile = (sh, r) => {
    if (neuf) neuf.call(m, sh, r); else if (!m.isCine) prev?.call(m, sh, r);
    sh.uniforms.lisNuit = m.userData.sansNuit ? { value: 0 } : NUIT;
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\n' + LIRE)
      .replace('#include <map_fragment>', '#ifdef USE_MAP\n\tvec4 sampledDiffuseColor = lisTex(map, vMapUv);\n\tdiffuseColor *= sampledDiffuseColor;\n#endif')
      .replace('#include <emissivemap_fragment>', '#ifdef USE_EMISSIVEMAP\n\ttotalEmissiveRadiance *= sampledDiffuseColor.rgb;\n#endif');
  };
  m.customProgramCacheKey = () => 'lisible90';
  return m;
}

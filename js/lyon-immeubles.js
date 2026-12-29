// ============================================================
// Périph' Rush — Lyon : immeubles du quai Perrache en vraie géométrie (tools/lyon/imm.py et imm_plan.py)
//  • baies en creux, menuiseries, lambrequins, balcons et corniches : cotes relevées sur photos Panoramax (Licence Ouverte)
//  • aucune image plaquée : couleur et famille de matière par sommet, détail calculé ici, donc net à toute distance
// ============================================================
export function matImmeubles(T, noise, lamp, sun, musee = false) {
  const m = new T.MeshStandardMaterial({ roughness: .9, metalness: 0, side: T.FrontSide, envMapIntensity: 1 });
  m.onBeforeCompile = (sh) => { sh.uniforms.uNo = { value: noise }; sh.uniforms.uLamp = lamp; sh.uniforms.uSunK = sun;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 mat4c; attribute float graine; varying vec3 vW; varying vec4 vM; varying float vG; varying vec3 vNw;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvW = (modelMatrix * vec4(position, 1.0)).xyz; vM = mat4c; vG = graine; vNw = normalize(inverseTransformDirection(normalize(normalMatrix * normal), viewMatrix));');
    sh.fragmentShader = (musee ? '#define MUSEE\n' : '') + sh.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vW; varying vec4 vM; varying float vG; varying vec3 vNw; uniform sampler2D uNo; float gG; uniform float uLamp; uniform float uSunK; float gR, gLit; vec3 gCol;
float ond(vec2 p) { return .5 + .22 * sin(p.x * 1.7 + 1.3 * sin(p.y * 1.1)) + .16 * sin(p.y * 2.9 + p.x * .8) + .12 * sin(p.x * 5.1 - p.y * 3.7); }
float hh(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
// trait périodique qui s'efface quand il devient plus fin qu'un pixel
float trait(float x, float larg, float w) { float f = abs(fract(x) - .5); float a = smoothstep(.5 - larg - w, .5 - larg + w, f); return mix(a, larg * 2.0, smoothstep(.25, .7, w)); }`)
      .replace('#include <map_fragment>', `{ gG = floor(vG * 127.0 + .5) / 127.0; float f = floor(vM.a * 15.9375); vec3 c = pow(vM.rgb, vec3(2.2)); vec2 tg = normalize(vec2(-vNw.z, vNw.x) + 1e-5); vec2 q = vec2(dot(vW.xz, tg), vW.y); vec2 fw = fwidth(q) + 1e-4; float v = 1.0, n1 = texture2D(uNo, q * .083).r, n2 = texture2D(uNo, q * .61).g, n3 = texture2D(uNo, vec2(q.x * .9, q.y * .05)).b; gR = .92; gLit = 0.0;
if (f < .5) { v = .86 + .20 * n1 + .10 * n2; v *= 1.0 - .06 * smoothstep(.55, .85, n3); v *= .97 + .06 * texture2D(uNo, q * 3.1).r; }
else if (f < 1.5) { v = .82 + .22 * n2 + .14 * n1; v *= 1.0 - .10 * smoothstep(.5, .8, n3); }
else if (f < 2.5) { float r = floor(q.y / .17), of = hh(vec2(r, 3.0)), w = .30 + .22 * hh(vec2(r, 7.0)), k = q.x / w + of, id = hh(vec2(floor(k), r)); float j = max(trait(k, .035, fw.x / w), trait(q.y / .17, .07, fw.y / .17)); v = .72 + .5 * id; c = mix(c, c * mix(vec3(1.12, .92, .74), vec3(1.05, 1.08, 1.12), step(.62, id)), .8); c = mix(c * v * (.85 + .3 * n2), vec3(.44, .38, .30), j * .75); v = 1.0; }
else if (f < 3.5 || f > 12.5 && f < 13.5) { bool vt = f > 4.0; float a = hh(vec2(gG * 91.0, 1.7)), b = hh(vec2(gG * 57.0, 9.1)), pl = .5 + .5 * sin(q.x * 62.0 + 3.0 * sin(q.x * 9.0)); gR = .07; vec3 inn = c * .6;
  if (!vt && a < .42) { float vo = mix(pl, .5, smoothstep(.02, .07, fw.x)); inn = vec3(.30, .29, .27) * (.62 + .38 * vo); }
  if (vt) inn = mix(vec3(.030, .029, .028), vec3(.085, .078, .068), .5 + .5 * sin(q.x * .9 + 2.0 * a)) * (.7 + .5 * smoothstep(3.6, .4, q.y - 1.0));
  #ifdef MUSEE
  // cristal : verre bleu nuit, montants d'acier, charpente devinée derrière
  vec3 T3 = normalize(vec3(-vNw.z, 0.0, vNw.x) + 1e-5), B3 = cross(vNw, T3); vec2 u = vec2(dot(vW, T3), dot(vW, B3)), uw = fwidth(u) + 1e-4; float g1 = max(trait(u.x / 1.35, .028, uw.x / 1.35), trait(u.y / 2.7, .016, uw.y / 2.7)); vec2 d2 = vec2(u.x + u.y * .8, u.x - u.y * .8) / 7.5, dw = fwidth(d2); float g2 = max(trait(d2.x, .022, dw.x), trait(d2.y, .022, dw.y));
  inn = mix(c * (.45 + .5 * n1), vec3(.30, .32, .33), g2 * .55); inn = mix(inn, vec3(.42, .44, .45), g1 * .85); a = 1.0; b = .7; if (g1 > .5) gR = .4;
#endif
  float on = vt ? step(.35, b) : step(.63, b); gLit = on * (vt ? .55 : (a < .42 ? .55 : .34) * (.55 + .8 * a)); gCol = mix(vec3(1.0, .64, .30), vec3(.80, .88, 1.0), step(.90, a)); c = inn; }
else if (f < 4.5) { gR = .55; v = .92 + .12 * n2; }
else if (f < 5.5) { gR = .5; }
else if (f < 6.5) { v = .84 + .20 * n1 + .10 * n2; v *= 1.0 - .16 * smoothstep(.5, .85, n3); }
else if (f < 7.5) { float e = trait(q.y / .06, .11, fw.y / .06); v = (1.02 - .36 * e) * (.94 + .1 * n1); gR = .6; }
else if (f < 8.5) { float w = fw.y / .075, s = mix(fract(q.y / .075), .5, smoothstep(.3, .8, w)); v = .58 + .55 * s; gR = .65; }
else if (f < 9.5) { float w = fw.x / .21, s = mix(abs(fract(q.x / .21) - .5) * 2.0, .5, smoothstep(.3, .8, w)); float r = floor(vW.y / .13); v = (.62 + .5 * s) * (.78 + .4 * hh(vec2(floor(q.x / .21), r))); }
else if (f < 10.5) { float r = floor(q.y / .095), e = trait(q.y / .095, .10, fw.y / .095); v = (.80 + .34 * mix(hh(vec2(r, floor(q.x / 2.4))), .5, smoothstep(.3, .9, fw.y / .095))) * (1.0 - .55 * e) * (.9 + .2 * n2); gR = .75; }
else if (f < 11.5) { float s = mix(.5 + .5 * sin(q.x * 52.0), .5, smoothstep(.02, .07, fw.x)); v = .74 + .36 * s; gR = .6; }
else if (f < 12.5) {
#ifdef MUSEE
  // peau d'inox : panneaux posés en quinconce, chacun avec sa teinte et son léger défaut de pose
  vec3 T3 = normalize(vec3(-vNw.z, 0.0, vNw.x) + 1e-5), B3 = cross(vNw, T3); vec2 u = vec2(dot(vW, T3) / 3.0, dot(vW, B3) / 1.5); u.x += .5 * mod(floor(u.y), 2.0); vec2 uw = fwidth(u) + 1e-4; gG = hh(floor(u)); float j = max(trait(u.x, .006, uw.x), trait(u.y, .011, uw.y)), fl = smoothstep(.9, .3, max(uw.x, uw.y));
  gR = .38; v = (1.0 + (gG - .5) * .11 * fl) * (1.0 - .42 * j) * (.92 + .14 * n1);
#else
  gR = .16; v = .95;
#endif
}
else if (f < 14.5) { float r = floor(q.y / .44), k = q.x / .92 + .5 * mod(r, 2.0); float j = max(trait(k, .011, fw.x / .92), trait(q.y / .44, .022, fw.y / .44)); v = (.86 + .16 * hh(vec2(floor(k), r))) * (.86 + .18 * n2 + .1 * n1) * (1.0 - .42 * j); }
else { v = .6; }
if (gR > .5) v *= .84 + .16 * smoothstep(-.2, 3.2, vW.y);
c *= v; float lu = dot(c, vec3(.3, .59, .11)); diffuseColor.rgb = mix(vec3(lu), c, .86); }`)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = gR;')
      .replace('#include <emissivemap_fragment>', `// façades à l'ombre : lumière renvoyée par le fleuve et la chaussée ; vitres : ciel, nuages et rive d'en face
totalEmissiveRadiance += diffuseColor.rgb * vec3(1.0, .96, .90) * (1.0 - uLamp) * uSunK * .34;
float fam_ = floor(vM.a * 15.9375); if (gR < .3 || (fam_ > 11.5 && fam_ < 12.5)) { vec3 V = normalize(cameraPosition - vW), N = normalize(vNw); N = normalize(N + (vec3(hh(vec2(gG * 17.0, 2.0)), hh(vec2(gG * 31.0, 5.0)), hh(vec2(gG * 43.0, 8.0))) - .5) * .05); vec3 R = reflect(-V, N); float fr = (gR > .3 ? .34 : .10) + .90 * pow(1.0 - clamp(dot(V, N), 0.0, 1.0), 3.2);
  float nu = ond(R.xz / (abs(R.y) + .35) * 1.6); vec3 ciel = mix(vec3(.62, .72, .84), vec3(.20, .38, .66), smoothstep(.0, .55, R.y)); ciel = mix(ciel, vec3(.86, .88, .90), smoothstep(.52, .72, nu) * .7); vec3 bas = mix(vec3(.10, .13, .08), vec3(.26, .27, .27), smoothstep(-.02, -.25, R.y));
  float ho = .045 + .05 * ond(vec2(atan(R.z, R.x) * 9.0, 2.0)); totalEmissiveRadiance += mix(bas, ciel, smoothstep(ho - .012, ho + .012, R.y)) * fr * uSunK * (1.0 - uLamp) * (gR > .3 ? .34 : .62); }
totalEmissiveRadiance += diffuseColor.rgb * vec3(1.0, .80, .56) * uLamp * .16 * exp(-max(0.0, vW.y - 3.0) * .09); totalEmissiveRadiance += gCol * gLit * uLamp * .42 * (.72 + .28 * sin(vW.y * 1.9 + gG * 40.0));`); };
  m.customProgramCacheKey = () => musee ? 'lymus' : 'lyimm'; return m;
}

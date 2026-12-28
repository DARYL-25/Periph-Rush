// ============================================================
// Périph' Rush — livrées des utilitaires et des camions (v60)
// Couleurs seules, sans texte ni logo, dessinées au canvas : un seul modèle 3D
// par gabarit, l'habillage est projeté sur la tôle par le matériau.
// Dessins en mètres (y vers le bas). `cote(c, w, h)` : flanc derrière la
// cabine ; `ar(c, w, h)` : portes arrière ; `cab` : 1 = la cabine prolonge
// le flanc, 0 = peinture du véhicule.
// ============================================================

// ---------- outils ----------
const fond = (c, w, h, col) => { c.fillStyle = col; c.fillRect(-0.1, -0.1, w + 0.2, h + 0.2); };
const poly = (c, P, col) => { c.fillStyle = col; c.beginPath(); P.forEach((p, i) => c[i ? 'lineTo' : 'moveTo'](p[0], p[1])); c.closePath(); c.fill(); };

// Flottes (v60) : couleurs seules, ni texte ni logo. Repère d'un flanc : x = 0 à l'arrière, x = w au dos de la cabine, des deux côtés
// (le shader retourne le flanc gauche). Le bord x = w se prolonge sur la cabine, y = 0 sur le pavillon, x = 0 sur les portes arrière.
const bande = (c, w, y0, y1, col) => { c.fillStyle = col; c.fillRect(-0.1, y0, w + 0.2, y1 - y0); };
// biais : bloc plein jusqu'à l'arrière, coupé en oblique (xh en haut, xb en bas)
const biais = (c, h, x0h, x0b, xh, xb, col) => poly(c, [[x0h, -0.02], [xh, -0.02], [xb, h + 0.02], [x0b, h + 0.02]], col);
// voile : bloc arrière à bord courbe
const voile = (c, h, xh, xm, xb, col) => { c.fillStyle = col; c.beginPath(); c.moveTo(-0.1, -0.02); c.lineTo(xh, -0.02); c.quadraticCurveTo(xm, h * 0.62, xb, h + 0.02); c.lineTo(-0.1, h + 0.02); c.fill(); };
const B = '#f7f8f9';

const L = (nom, cote, ar, cab = 1) => ({ nom, cab, cote, ar });
const cielC = '#0c9bd7', rougeC = '#d8062f', bleuC = '#0b86cf', vertC = '#12953a', roiC = '#1a56a5', violetC = '#6547ad', brunC = '#4a3018', orC = '#f2ac1f', nuitC = '#1f2c3a', cyanC = '#1aa3dd', marineC = '#1b2f80';

const ciel = L('Bleu ciel', (c, w, h) => { fond(c, w, h, cielC); biais(c, h, w * 0.30, w * 0.13, w * 0.36, w * 0.19, '#ffffff'); biais(c, h, w * 0.385, w * 0.215, w * 0.405, w * 0.235, '#ffffff'); }, (c, w, h) => fond(c, w, h, cielC));
const rouge = L('Blanc et rouge', (c, w, h) => { fond(c, w, h, B); biais(c, h, -0.1, -0.1, w * 0.46, w * 0.22, rougeC); biais(c, h, w * 0.49, w * 0.25, w * 0.52, w * 0.28, '#3b3f46'); }, (c, w, h) => fond(c, w, h, rougeC));
const bleu = L('Blanc et bleu', (c, w, h) => { fond(c, w, h, B); voile(c, h, w * 0.30, w * 0.30, w * 0.66, '#8fd0f2'); voile(c, h, w * 0.25, w * 0.25, w * 0.56, bleuC); }, (c, w, h) => fond(c, w, h, bleuC));
const vert = L('Blanc et vert', (c, w, h) => { fond(c, w, h, B); voile(c, h, w * 0.60, w * 0.30, w * 0.22, '#9bd36a'); voile(c, h, w * 0.52, w * 0.25, w * 0.16, vertC); }, (c, w, h) => fond(c, w, h, vertC));
const roi = L('Blanc, bleu roi et rouge', (c, w, h) => { fond(c, w, h, B); biais(c, h, -0.1, -0.1, w * 0.36, w * 0.36 - h * 0.55, roiC); bande(c, w, h - 0.50, h - 0.43, rougeC); }, (c, w, h) => { fond(c, w, h, roiC); bande(c, w, h - 0.50, h - 0.43, rougeC); });
const violet = L('Blanc et violet', (c, w, h) => { fond(c, w, h, B); biais(c, h, w * 0.50, w * 0.50 - h * 0.55, w * 0.56, w * 0.56 - h * 0.55, '#b9a6e3'); biais(c, h, -0.1, -0.1, w * 0.48, w * 0.48 - h * 0.55, violetC); }, (c, w, h) => fond(c, w, h, violetC));
const brun = L('Brun et or', (c, w, h) => { fond(c, w, h, brunC); bande(c, w, h - 0.60, h - 0.555, orC); }, (c, w, h) => { fond(c, w, h, brunC); bande(c, w, h - 0.60, h - 0.555, orC); });
const vague = (c, w, y0, y1, a, e, col) => { c.strokeStyle = col; c.lineWidth = e; c.beginPath(); c.moveTo(-0.1, y0); c.bezierCurveTo(w * 0.35, y0 + a, w * 0.55, y1 - a, w + 0.1, y1); c.stroke(); };
const onde = L('Blanc, bleu clair et rouge', (c, w, h) => { fond(c, w, h, B); vague(c, w, h * 0.16, h - 0.36, h * 0.62, 0.20, '#35a9dc'); vague(c, w, h * 0.16 + 0.17, h - 0.21, h * 0.62, 0.055, rougeC); }, (c, w, h) => { fond(c, w, h, B); bande(c, w, h * 0.16 - 0.10, h * 0.16 + 0.10, '#35a9dc'); bande(c, w, h * 0.16 + 0.1425, h * 0.16 + 0.1975, rougeC); });
const nuit = L('Bleu nuit', (c, w, h) => { fond(c, w, h, nuitC); biais(c, h, -0.1, -0.1, w * 0.27, w * 0.27 - h * 0.45, cyanC); }, (c, w, h) => { fond(c, w, h, cyanC); });
// semi-remorques (la cabine garde sa peinture)
const semiM = L('Semi marine et vert', (c, w, h) => { fond(c, w, h, '#f7f8f9'); biais(c, h, w * 0.80, w * 0.80 - h * 0.6, w + 0.1, w + 0.1, marineC); biais(c, h, w * 0.755, w * 0.755 - h * 0.6, w * 0.785, w * 0.785 - h * 0.6, vertC); bande(c, w, h * 0.93, h + 0.1, marineC); }, (c, w, h) => fond(c, w, h, vertC), 0);
const semiF = L('Semi frigorifique', (c, w, h) => { fond(c, w, h, '#f7f8f9'); vague(c, w, h * 1.02, h * 0.10, -h * 0.15, 0.95, '#bfe3f5'); vague(c, w, h * 1.18, h * 0.32, -h * 0.15, 0.70, '#3aa6dc'); vague(c, w, h * 1.36, h * 0.60, -h * 0.15, 0.95, roiC); }, (c, w, h) => { fond(c, w, h, '#f7f8f9'); bande(c, w, h * 0.84, h + 0.1, roiC); }, 0);

// ordre = numéro de la livrée ; utilitaires d'abord (aussi au garage), puis semi-remorques
export const LIVREES = [ciel, rouge, bleu, vert, roi, violet, brun, onde, nuit, semiM, semiF];
export const LIV_VANS = [0, 1, 2, 3, 4, 5, 6, 7, 8];
export const PASTILLE = [[cielC, '#ffffff'], [B, rougeC], [B, bleuC], [B, vertC], [roiC, rougeC], [B, violetC], [brunC, orC], ['#35a9dc', rougeC], [nuitC, cyanC]];

// ---------- atlas ----------
const N = 2048, RG = 292, IN = 2;
// cases en pixels : [flanc x, y, l, arrière x, y, l]
const CASES = LIVREES.map((_, i) => (i < 9 ? [(i % 2) * 1024, (i >> 1) * RG, 748, (i % 2) * 1024 + 748, (i >> 1) * RG, 276] : [0, (i - 4) * RG, 1772, 1772, (i - 4) * RG, 276]));
const DIM = (i) => (i < 9 ? [3.9, 1.98, 1.95] : [13.6, 2.8, 2.5]);   // largeur du flanc, hauteur, largeur arrière (m)
function dessiner(c, i, X, Y, W, X2, W2, H, dim) {
  const [w, h, wa] = dim || DIM(i), L = LIVREES[i];
  c.save(); c.beginPath(); c.rect(X, Y, W, H); c.clip(); c.translate(X, Y); c.scale(W / w, H / h); L.cote(c, w, h); c.restore();
  c.save(); c.beginPath(); c.rect(X2, Y, W2, H); c.clip(); c.translate(X2, Y); c.scale(W2 / wa, H / h); L.ar(c, wa, h); c.restore();
}
const texture = (T, cv, an) => { const t = new T.CanvasTexture(cv); t.colorSpace = T.SRGBColorSpace; t.anisotropy = an; t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.flipY = false; return t; };
const toile = (w, h) => { const cv = document.createElement('canvas'); cv.width = w; cv.height = h; return cv; };

export class Livrees {
  constructor(T) {
    this.T = T; const cv = toile(N, N); this.atlas = texture(T, cv, 4);
    // par livrée : flanc et arrière en coordonnées de texture (x, y, l, h), teinte de cabine
    this.cases = CASES.map((q) => ({ cote: [(q[0] + IN) / N, (q[1] + IN) / N, (q[2] - 2 * IN) / N, (RG - 2 * IN) / N], ar: [(q[3] + IN) / N, (q[4] + IN) / N, (q[5] - 2 * IN) / N, (RG - 2 * IN) / N] }));
    this.cab = LIVREES.map((l) => (l.cab ? new T.Color(1, 1, 1) : null));   // 1 : la cabine prolonge le flanc
    this.joueur = null; this.jIdx = -1;
    const tout = () => { const c = cv.getContext('2d'); CASES.forEach((q, i) => dessiner(c, i, q[0], q[1], q[2], q[3], q[5], RG)); this.atlas.needsUpdate = true; if (this.jIdx >= 0) this._joueur(); };
    tout(); this.pret = Promise.resolve();
  }
  _joueur() { const c = this.jcv.getContext('2d'); dessiner(c, this.jIdx, 0, 0, 1500, 1500, 548, 768, this.jDim); this.joueur.needsUpdate = true; }
  // livrée du joueur : dessinée à part, trois fois plus fine
  pourJoueur(i, z) {
    if (!this.joueur) { this.jcv = toile(2048, 768); this.joueur = texture(this.T, this.jcv, 8); }
    const d = [z[1] - z[0], z[3] - z[2], z[4] * 2];   // proportions exactes du gabarit conduit
    if (i !== this.jIdx || d.join() !== this.jDim.join()) { this.jIdx = i; this.jDim = d; this._joueur(); }
    return { map: this.joueur, cote: [IN / 2048, IN / 768, (1500 - 2 * IN) / 2048, 1 - (2 * IN) / 768], ar: [(1500 + IN) / 2048, IN / 768, (548 - 2 * IN) / 2048, 1 - (2 * IN) / 768] };
  }

  // véhicule construit à l'unité (joueur, garage, scène d'accident) : peinture mise en cache par teinte ou livrée
  peinture(zone, liv, couleur) { const k = `${zone}:${liv}:${couleur}`; this._p = this._p || new Map(); if (liv >= 0) this.pourJoueur(liv, zone); if (!this._p.has(k)) this._p.set(k, this.materiau(zone, { joueur: liv, unique: true, couleur: liv >= 0 && LIV_VANS.includes(liv) ? 0xffffff : couleur })); return this._p.get(k); }

  // peinture qui reçoit une livrée ; zone = [x arrière, x cabine, y bas, y haut, demi-largeur] dans le repère du modèle.
  // Trafic : attributs par instance (numéro de case) ; joueur : uniformes.
  materiau(zone, { joueur = -1, couleur = 0xffffff, unique = false } = {}) {
    const T = this.T, inst = !unique;
    const m = new T.MeshPhysicalMaterial({ color: couleur, metalness: 0.05, roughness: 0.42, clearcoat: 0.7, clearcoatRoughness: 0.12, envMapIntensity: 1.0 });
    const J = inst ? null : joueur >= 0 ? this.pourJoueur(joueur, zone) : { map: this.atlas, cote: [0, 0, 0, 0], ar: [0, 0, 0, 0] }, cab = inst || joueur < 0 ? null : this.cab[joueur];
    m.onBeforeCompile = (sh) => {
      Object.assign(sh.uniforms, { uLiv: { value: inst ? this.atlas : J.map }, uLz: { value: new T.Vector4(...zone) }, uLw: { value: zone[4] } });
      if (!inst) Object.assign(sh.uniforms, { uLc: { value: new T.Vector4(...J.cote) }, uLa: { value: new T.Vector4(...J.ar) }, uLb: { value: cab ? new T.Vector4(cab.r, cab.g, cab.b, 1) : new T.Vector4(0, 0, 0, 0) } });
      sh.vertexShader = (inst ? 'attribute vec4 aLc; attribute vec4 aLa; attribute vec4 aLb; varying vec4 vLc; varying vec4 vLa; varying vec4 vLb;\n' : '') + 'varying vec3 vLp; varying vec3 vLn;\n'
        + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvLp = position; vLn = normal;' + (inst ? ' vLc = aLc; vLa = aLa; vLb = aLb;' : ''));
      sh.fragmentShader = 'uniform sampler2D uLiv; uniform vec4 uLz; uniform float uLw; varying vec3 vLp; varying vec3 vLn;\n' + (inst ? 'varying vec4 vLc; varying vec4 vLa; varying vec4 vLb;\n' : 'uniform vec4 uLc; uniform vec4 uLa; uniform vec4 uLb;\n#define vLc uLc\n#define vLa uLa\n#define vLb uLb\n')
        + sh.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
        if (vLc.z > 0.0) {
          vec3 ln = normalize(vLn); float lv = (uLz.w - vLp.y) / (uLz.w - uLz.z); vec3 dX = dFdx(vLp), dY = dFdy(vLp); float ih = 1.0 / (uLz.w - uLz.z);
          if (vLp.x > uLz.y) {
            // cabine : prolonge la colonne de bord du flanc (bandes horizontales continues) ; capot et toit prennent la teinte du haut
            if (vLb.a > 0.5) { float vv = clamp(ln.y > 0.5 ? 0.02 : lv, 0.004, 0.996); diffuseColor.rgb = textureLod(uLiv, vLc.xy + vec2(0.997, vv) * vLc.zw, 0.0).rgb; }
          }
          else if (ln.x < -0.72) {
            vec2 k = vec2(0.5 / uLw, -ih); vec2 q = clamp(vec2(0.5 + vLp.z * k.x, lv), 0.0, 1.0);
            diffuseColor.rgb = textureGrad(uLiv, vLa.xy + q * vLa.zw, dX.zy * k * vLa.zw, dY.zy * k * vLa.zw).rgb;
          } else {
            float il = 1.0 / (uLz.y - uLz.x); vec2 k = vec2(il, -ih); float u = (vLp.x - uLz.x) * il; vec2 q = clamp(vec2(u, lv), 0.0, 1.0);
            if (abs(ln.z) < 0.35 && ln.y > 0.5) q.y = 0.003;   // le motif passe par-dessus le pavillon
            diffuseColor.rgb = textureGrad(uLiv, vLc.xy + q * vLc.zw, dX.xy * k * vLc.zw, dY.xy * k * vLc.zw).rgb;
          }
        }`);
    };
    m.customProgramCacheKey = () => (inst ? 'livI' : 'livJ');
    return m;
  }
}

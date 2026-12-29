// ============================================================
// Périph' Rush — matières partagées des véhicules (v64)
// Relief (normales) + variation (teinte, rugosité) pour le cuir, le tissu, le plastique grainé, la moquette et le pneu :
// dix petites textures de 256 px pour tout le parc, chargées avec la première voiture qui s'en sert (tools/cars/textures.py).
// ============================================================
const REGL = { // taille d'un carreau (m), force du relief, rugosité, reflets
  cuir: [0.085, 0.55, 0.62, 0.75], tissu: [0.055, 0.8, 0.95, 0.5], grain: [0.10, 0.5, 0.72, 0.6], moquette: [0.09, 0.9, 1.0, 0.35],
};
export class Matieres {
  constructor(T) { this.T = T; this.m = new Map(); }
  charger(base = 'assets/matieres/') {
    if (this.pret) return this.pret;
    const T = this.T, L = new T.TextureLoader(), lire = (n, srgb) => new Promise((ok) => L.load(base + n + '.webp', (t) => { t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 4; t.flipY = false; t.needsUpdate = true; if (srgb) t.colorSpace = T.NoColorSpace; ok(t); }, undefined, () => ok(null)));
    return this.pret = Promise.all(['cuir', 'tissu', 'grain', 'moquette', 'pneu'].map(async (k) => {
      const [n, v] = await Promise.all([lire(k + '_n'), lire(k + '_v', true)]), c = REGL[k];
      const p = c ? { roughness: c[2], metalness: 0, envMapIntensity: c[3], vertexColors: true, color: 0xffffff } : { color: 0x23262a, roughness: 0.95, metalness: 0 };
      if (n) { if (c) for (const t of [n, v]) t?.repeat.set(1 / c[0], 1 / c[0]); Object.assign(p, { normalMap: n, map: v, roughnessMap: v, normalScale: new T.Vector2(c ? c[1] : 0.9, c ? c[1] : 0.9) }); }
      this.m.set(k, new T.MeshStandardMaterial(p));
    })).then(() => {
      this.m.set('laque', new T.MeshPhysicalMaterial({ vertexColors: true, roughness: 0.3, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.05, envMapIntensity: 0.7 }));
      this.m.set('alu', new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.34, metalness: 0.85, envMapIntensity: 0.9 }));
      this.m.set('lueur', new T.MeshBasicMaterial({ vertexColors: true }));
      return this;
    });
  }
  get(k) { return this.m.get(k); }
  // écrans au repos (vue extérieure, garage) ; en vue intérieure le jeu y met ses propres images
  ecran(k) {
    if (this.m.has('ecran_' + k)) return this.m.get('ecran_' + k);
    const T = this.T, cv = document.createElement('canvas'), c = cv.getContext('2d'); cv.width = 256; cv.height = k === 'combine' ? 96 : 128;
    const g = c.createLinearGradient(0, 0, 0, cv.height); g.addColorStop(0, '#0c1118'); g.addColorStop(1, '#141c26'); c.fillStyle = g; c.fillRect(0, 0, 256, 128); c.textAlign = 'center';
    if (k === 'combine') { c.fillStyle = '#eef3f8'; c.font = '300 44px sans-serif'; c.fillText('0', 128, 42); c.font = '500 11px sans-serif'; c.fillStyle = '#8b9aab'; c.fillText('km/h', 128, 58); c.fillStyle = '#4fc08d'; c.fillRect(20, 80, 52, 4); c.fillStyle = '#eef3f8'; c.textAlign = 'left'; c.fillText('P', 20, 28); }
    else { c.strokeStyle = '#2b3a4a'; c.lineWidth = 5; c.beginPath(); c.arc(92, 70, 46, 0, 7); c.stroke(); c.strokeStyle = '#6fb4e8'; c.lineWidth = 3; c.beginPath(); c.arc(92, 70, 46, 2.2, 4.4); c.stroke(); c.fillStyle = '#1d2834'; for (const y of [16, 50, 84]) c.fillRect(170, y, 72, 28); c.fillStyle = '#eef3f8'; c.font = '500 13px sans-serif'; c.fillText('20°', 206, 35); }
    const t = new T.CanvasTexture(cv); t.colorSpace = T.SRGBColorSpace; const m = new T.MeshBasicMaterial({ map: t }); this.m.set('ecran_' + k, m); return m;
  }
}

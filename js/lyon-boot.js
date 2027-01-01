// Lyon : outils chargés seulement quand cette ville est choisie (textures KTX2, maillages compressés), bouclage du tronçon
import { CFG } from './config.js';
// textures compressées : la conversion se fait dans deux travailleurs ; ETC2 (iPhone, Android), ASTC, ou S3TC (ordinateur)
class Ktx {
  constructor(T, renderer) {
    this.T = T; const e = renderer.extensions; [this.fmt, this.fmt3] = e.has('WEBGL_compressed_texture_etc') ? [0, 37492] : e.has('WEBGL_compressed_texture_astc') ? [10, 37808] : e.has('WEBGL_compressed_texture_s3tc') && e.has('WEBGL_compressed_texture_s3tc_srgb') ? [2, 33776] : [13, 0];
    this.w = [0, 1].map(() => { const w = new Worker('vendor/basis/ktx-worker.js'); w.n = 0; w.onmessage = (m) => { w.n--; this.recu(m.data); }; return w; }); this.att = new Map(); this.id = 0;
  }
  load(url, ok, _, ko) { const id = ++this.id, w = this.w[0].n <= this.w[1].n ? this.w[0] : this.w[1]; w.n++; this.att.set(id, [ok, ko]); w.postMessage({ id, url: new URL(url, document.baseURI).href, fmt: this.fmt }); }
  recu({ id, mips, err }) {
    const [ok, ko] = this.att.get(id); this.att.delete(id); if (err) { ko(new Error(err)); return; } const T = this.T; let t;
    if (this.fmt3) { t = new T.CompressedTexture(mips, mips[0].width, mips[0].height, this.fmt3, T.UnsignedByteType); t.minFilter = mips.length > 1 ? T.LinearMipmapLinearFilter : T.LinearFilter; }
    else { t = new T.DataTexture(mips[0].data, mips[0].width, mips[0].height); t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; }
    t.magFilter = T.LinearFilter; t.colorSpace = T.SRGBColorSpace; t.flipY = false; t.needsUpdate = true; ok(t);
  }
}
export async function outilsLyon(T, renderer) {
  // v85 : la carte de Lyon est dans un deuxième dépôt (Periph-Rush-Lyon), servi à côté du jeu sur la même adresse (trois essais)
  const carte = async () => {
    for (const d of ['../Periph-Rush-Lyon/assets/lyon/', '../Periph-Rush-Lyon/assets/lyon/', '../Periph-Rush-Lyon/assets/lyon/']) {
      const dir = new URL(d, document.baseURI).href;
      try { const r = await fetch(dir + 'liste.json'); if (r.ok) return { dir, liste: await r.json() }; } catch (e) { console.warn('carte de Lyon', d, e.message); }
      await new Promise((r) => setTimeout(r, 500));
    }
    throw new Error('carte de Lyon introuvable');
  };
  const [{ MeshoptDecoder }, { dir, liste }] = await Promise.all([import('../vendor/meshopt_decoder.mjs'), carte()]);
  return { ktx: new Ktx(T, renderer), MeshoptDecoder, liste, dir };
}
export async function texLyon(T) {
  const B = 'assets/real51/', img = (f) => new Promise((ok, ko) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ko(new Error(f)); i.src = B + f + '.webp'; }), wait = (m) => new Promise((r) => setTimeout(r, m));
  const [leaves, noise, road, roadN] = await Promise.all(['leaves', 'noise', 'road', 'roadn'].map(async (f) => { for (let k = 0; ; k++) try { return await img(f); } catch (e) { if (k >= 3) throw e; await wait(300 * (k + 1)); } }));
  const tex = (im, srgb, rep) => { const t = new T.Texture(im); if (srgb) t.colorSpace = T.SRGBColorSpace; if (rep) t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 8; t.needsUpdate = true; return t; };
  return { st: { err: '', light: false }, ensure: async () => true, verify: async () => true, leaves: tex(leaves, true), noise: tex(noise, false, true), road: tex(road, true, true), roadN: tex(roadN, false, true) };
}
// la boucle se referme d'elle-même : rappels avant les bifurcations, zones de vitesse
export function boucleLyon(world, track, player, traffic, quai, dire) {
  CFG.SPEED_LIMIT_KMH = 70; const li = document.querySelector('#hud-limit span'); if (li) li.textContent = '70';
  // deux bifurcations à ne pas manquer : rappel à l'écran avant les panneaux
  const RAPPEL = [[6620, '↘ PÉRIPHÉRIQUE : FILES DE DROITE'], [7040, '↘ PÉRIPHÉRIQUE : SERREZ À DROITE'], [9560, '↘ PÉRIPHÉRIQUE : FILES DE DROITE'], [9745, '↘ PÉRIPHÉRIQUE : SERREZ À DROITE']]; let av = 0;
  let lim = 70; world.fin = (s) => {
    if (s > av && s - av < 40) for (const [q, t] of RAPPEL) if (av < q && s >= q && player.lat < 8) dire?.(t); av = s;
    const l = track.limite(s); if (l !== lim) { lim = CFG.SPEED_LIMIT_KMH = l; if (li) li.textContent = l; }   // zones à 50 : du musée au tunnel, boucle de l'échangeur
  };
}

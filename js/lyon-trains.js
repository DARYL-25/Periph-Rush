// ============================================================
// Périph' Rush — v88 : trains qui passent de temps en temps sur les voies ferrées proches du périphérique lyonnais.
//  • lignes : viaduc de Perrache, pont en treillis de La Mulatière, ligne PLM et ligne de Grenoble sous la D383,
//    lignes de l'Ain et de Genève à Saint-Clair (tracés BD TOPO, js/lyon-rails-data.js) ;
//  • matériels : AGC et Z 2N aux couleurs des TER Auvergne-Rhône-Alpes, TGV Duplex blanc à portes carmin, TGV Duplex turquoise à portes magenta.
// Dimensions réelles ; caisses construites ici (sections raccordées + livrée peinte), une rame = 2 à 3 appels de dessin.
// ============================================================
import { clamp, lerp, loopDelta, mergeGeoms } from './utils.js';
import { LY_RAILS } from './lyon-rails-data.js';

const W = 2048, H = 640, HF = 256;                    // flanc gauche, flanc droit, bande de service
const NOIR = [1500, 560], GRIS = [1700, 560], FACE = [64, 576];   // teintes unies et face avant dans la bande du bas
const BT = '#17191c';

// demi-section normalisée : [écartement, hauteur], du bas de caisse au faîte
const P_DUPLEX = [[.90, 0], [1, .08], [1, .30], [1, .58], [.985, .72], [.94, .83], [.83, .915], [.62, .965], [.32, .992], [0, 1]];
const P_AGC = [[.90, 0], [1, .08], [1, .30], [1, .58], [.975, .72], [.92, .82], [.80, .905], [.60, .962], [.30, .992], [0, 1]];

class Peintre {
  constructor(L, prof, hw, y0, y1) {
    this.L = L; this.c = Object.assign(document.createElement('canvas'), { width: W, height: H }); this.g = this.c.getContext('2d'); this.e = Object.assign(document.createElement('canvas'), { width: W / 2, height: H / 2 }); this.n = this.e.getContext('2d');
    this.n.fillStyle = '#000'; this.n.fillRect(0, 0, W, H); this.n.scale(.5, .5); this.prof = prof; this.hw = hw; this.y0 = y0; this.y1 = y1;
    const t = [0]; for (let i = 1; i < prof.length; i++) t.push(t[i - 1] + Math.hypot((prof[i][0] - prof[i - 1][0]) * hw, (prof[i][1] - prof[i - 1][1]) * (y1 - y0))); this.t = t.map((v) => v / t[t.length - 1]);
    const g = this.g; g.fillStyle = BT; g.fillRect(0, HF * 2, W, H - HF * 2); g.fillStyle = '#7d8184'; g.fillRect(1600, HF * 2, 200, H - HF * 2);
  }
  // hauteur réelle (m) → abscisse de section, écartement du faîte (m) → abscisse de section
  v(y) { const f = clamp((y - this.y0) / (this.y1 - this.y0), 0, 1), p = this.prof; for (let i = 1; i < p.length; i++) if (f <= p[i][1]) return lerp(this.t[i - 1], this.t[i], (f - p[i - 1][1]) / (p[i][1] - p[i - 1][1] || 1)); return 1; }
  z(d) { const f = clamp(d / this.hw, 0, 1), p = this.prof; for (let i = p.length - 1; i > 1; i--) if (f <= p[i - 1][0]) return lerp(this.t[i], this.t[i - 1], (f - p[i][0]) / (p[i - 1][0] - p[i][0] || 1)); return this.t[1]; }
  X(x, c) { const u = x / this.L * W; return c ? W - u : u; }
  Y(t, c) { return (c ? HF : 0) + (1 - t) * (HF - 2) + 1; }
  poly(P, col, nuit) { for (const c of [0, 1]) for (const [g, k] of nuit ? [[this.g, col], [this.n, nuit]] : [[this.g, col]]) { g.fillStyle = k; g.beginPath(); P.forEach(([x, t], i) => g[i ? 'lineTo' : 'moveTo'](this.X(x, c), this.Y(t, c))); g.closePath(); g.fill(); } }
  // rectangle en mètres, coins arrondis ; `r` en mètres
  rect(x0, x1, y0, y1, col, r = 0, nuit) { const a = this.v(y0), b = this.v(y1); for (const c of [0, 1]) for (const [g, k] of nuit ? [[this.g, col], [this.n, nuit]] : [[this.g, col]]) { const p = this.X(x0, c), q = this.X(x1, c), u = this.Y(b, c), h = this.Y(a, c) - u; g.fillStyle = k; g.beginPath(); g.roundRect(Math.min(p, q), u, Math.abs(q - p), h, r * 80); g.fill(); } }
  ell(x, y, rx, ry, col) { const t = this.v(y), e = Math.abs(this.v(y + ry) - this.v(y - ry)) / 2 * HF; for (const c of [0, 1]) { const g = this.g; g.fillStyle = col; g.save(); g.beginPath(); g.rect(0, c ? HF : 0, W, HF); g.clip(); g.beginPath(); g.ellipse(this.X(x, c), this.Y(t, c), rx / this.L * W, e, 0, 0, 7); g.fill(); g.restore(); } }
  texte(s, x, y, h, col, poids = 600) { for (const c of [0, 1]) { const g = this.g; g.fillStyle = col; g.font = `${poids} 100px "Helvetica Neue", Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.save(); g.translate(this.X(x, c), this.Y(this.v(y), c)); const k = h * 49 / 72; g.scale(k * (W / this.L) / 49, k); g.fillText(s, 0, 0); g.restore(); } }
  baie(x0, x1, y0, y1, cadre = '#15181b', verre = '#27333c') { this.rect(x0 - .05, x1 + .05, y0 - .05, y1 + .05, cadre, .16); this.rect(x0, x1, y0, y1, verre, .12, '#ffdca6'); for (const c of [0, 1]) { const g = this.g, a = Math.min(this.X(x0, c), this.X(x1, c)), w = (x1 - x0) / this.L * W, u = this.Y(this.v(y1), c), h = this.Y(this.v(y0), c) - u, q = g.createLinearGradient(0, u, 0, u + h); q.addColorStop(0, 'rgba(165,190,205,.42)'); q.addColorStop(.55, 'rgba(90,110,122,.10)'); q.addColorStop(1, 'rgba(10,12,14,.25)'); g.fillStyle = q; g.fillRect(a + 2, u + 1, w - 4, h - 2); } }
  trait(x0, x1, y, col, e = 2) { for (const c of [0, 1]) { const g = this.g; g.fillStyle = col; const a = this.X(x0, c), b = this.X(x1, c); g.fillRect(Math.min(a, b), this.Y(this.v(y), c), Math.abs(b - a), e); } }
  joint(x, y0, y1, col = 'rgba(20,24,28,.55)', e = 2) { for (const c of [0, 1]) { const g = this.g; g.fillStyle = col; const u = this.Y(this.v(y1), c); g.fillRect(this.X(x, c), u, e, this.Y(this.v(y0), c) - u); } }
  face(f) { const g = this.g; g.save(); g.beginPath(); g.rect(0, HF * 2, 128, 128); g.clip(); g.translate(64, 640); g.scale(128 / 3, -128 / 3); f(g); g.restore(); }   // repère de la face : mètres, axe au milieu, y depuis le bas de caisse
}

// caisse : stations [x, demi-largeur, haut, bas] depuis l'avant, demi-section normalisée ; face avant fermée à plat
function caisse(T, p, S, avant) {
  const pos = [], uv = [], ix = [], n = p.prof.length, L = p.L;
  for (const c of [0, 1]) { const b = pos.length / 3, s = c ? -1 : 1;
    for (const [x, w, h, d] of S) for (let i = 0; i < n; i++) { pos.push(s * p.prof[i][0] * w, d + p.prof[i][1] * (h - d), -x); const u = p.X(x, c) / W; uv.push(u, 1 - p.Y(p.t[i], c) / H); }
    for (let j = 0; j + 1 < S.length; j++) for (let i = 0; i + 1 < n; i++) { const a = b + j * n + i, q = [a, a + 1, a + n + 1, a, a + n + 1, a + n]; ix.push(...(c ? q : [q[0], q[2], q[1], q[3], q[5], q[4]])); } }
  for (const [S0, sens] of [[S[0], 1], [S[S.length - 1], -1]]) { const b = pos.length / 3, [x, w, h, d] = S0, R = []; for (let i = 0; i < n; i++) R.push([p.prof[i][0] * w, d + p.prof[i][1] * (h - d)]); for (let i = n - 2; i >= 0; i--) R.push([-p.prof[i][0] * w, d + p.prof[i][1] * (h - d)]);
    const plein = sens > 0 && avant; R.unshift([0, (h + d) / 2]); for (const [z, y] of R) { pos.push(z, y, -x); uv.push((plein ? 64 + z * 128 / 3 : NOIR[0]) / W, 1 - (plein ? 640 - (y - d) * 128 / 3 : NOIR[1]) / H); }
    for (let i = 1; i < R.length; i++) { const k = i + 1 < R.length ? i + 1 : 1; ix.push(b, b + (sens > 0 ? i : k), b + (sens > 0 ? k : i)); } }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setIndex(ix); g.computeVertexNormals();
  // même normale de part et d'autre du faîte
  const N = g.getAttribute('normal'); for (let j = 0; j < S.length; j++) { const a = j * n + n - 1, b = a + S.length * n, x = 0, y = N.getY(a) + N.getY(b), z = N.getZ(a) + N.getZ(b), l = Math.hypot(y, z) || 1; for (const k of [a, b]) N.setXYZ(k, x, y / l, z / l); }
  void L; return g;
}
const teinte = (g, [x, y]) => { const u = g.getAttribute('uv'); for (let i = 0; i < u.count; i++) u.setXY(i, x / W, 1 - y / H); return g; };
function boite(T, x, y, z, lx, ly, lz, c = NOIR) { const g = new T.BoxGeometry(lx, ly, lz); g.translate(z, y, -x); return teinte(g, c); }   // x : depuis l'avant ; z : travers ; lz : longueur
function bogie(T, x, e = 1.5, r = .46) {
  const P = [boite(T, x, .62, 0, 2.3, .34, e * 2 + .5)];
  for (const d of [-e, e]) for (const s of [-1, 1]) { const g = new T.CylinderGeometry(r, r, .13, 14); g.rotateZ(Math.PI / 2); g.translate(s * .76, r, -(x + d)); P.push(teinte(g, GRIS)); P.push(boite(T, x + d, .55, s * 1.08, .22, .42, .5)); }
  return P;
}
function panto(T, x, y, haut) { const P = []; const barre = (a, b, e = .05) => { const g = new T.BoxGeometry(e, e, Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2])); const o = new T.Object3D(); o.position.set((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2); o.lookAt(b[0], b[1], b[2]); o.updateMatrix(); g.applyMatrix4(o.matrix); P.push(teinte(g, NOIR)); };
  P.push(boite(T, x, y + .08, 0, 1.3, .12, 1.7)); const g = y + (haut - y) * .5; for (const s of [-.35, .35]) { barre([s, y + .1, -x + .5], [s * .6, g, -x - .9], .07); barre([s * .6, g, -x - .9], [s * .9, haut, -x + .1], .05); } barre([-.85, haut, -x + .1], [.85, haut, -x + .1], .07); barre([-.85, haut, -x - .2], [.85, haut, -x - .2], .07); return P; }
function assembler(T, p, geos, k) {
  const G = mergeGeoms(T, geos.map((g) => (g.index ? g.toNonIndexed() : g))); for (const g of geos) g.dispose(); G.computeBoundingSphere();
  const t = new T.CanvasTexture(p.c), e = new T.CanvasTexture(p.e); t.colorSpace = e.colorSpace = T.SRGBColorSpace; t.anisotropy = 8;
  const m = new T.MeshStandardMaterial({ map: t, emissiveMap: e, emissive: 0xffffff, emissiveIntensity: 0, roughness: k.rug ?? .34, metalness: .12, envMapIntensity: 1 }); m.cineKind = 'pbr';
  return { G, m, t, e, L: p.L, a: k.a, b: k.b, feux: k.feux };
}
const droites = (x0, x1, w, h, d, pas = 5) => { const o = []; const n = Math.max(1, Math.round((x1 - x0) / pas)); for (let i = 0; i <= n; i++) o.push([lerp(x0, x1, i / n), w, h, d]); return o; };

// ---------- TGV Duplex ----------
const INOUI = { fond: '#eceeef', clair: '#c9ccd0', fonce: '#8f959b', jupe: '#4f555b', toit: '#8b9095', porte: '#9e1638' };
const OUIGO = { fond: '#19b7d2', clair: '#7fe0ea', jupe: '#33424a', toit: '#2b3238', porte: '#d8135f' };
function motriceTGV(T, o) {
  const L = 22.15, p = new Peintre(L, P_DUPLEX, 1.45, .32, 4.10), M = OUIGO, C = o ? OUIGO : INOUI; p.rect(0, L, .3, 4.2, C.fond);
  const z = (d) => p.z(d);
  if (o) { p.rect(0, L, 3.86, 4.2, C.toit); p.ell(7.3, 2.1, 1.35, 2.3, C.clair); p.ell(11.6, 2.1, 1.35, 1.5, C.clair); p.rect(8.1, 10.3, 1.45, 2.65, '#0f7f99'); p.rect(12.9, 21.2, 1.45, 2.65, '#0f7f99'); p.ell(5.2, 2.05, 1.5, 1.72, M.porte); }
  else { p.poly([[12.5, 0], [16.2, p.v(3.9)], [22.2, p.v(3.9)], [22.2, 0]], C.clair); p.poly([[16.4, 0], [19.4, p.v(3.9)], [22.2, p.v(3.9)], [22.2, 0]], C.fonce); p.rect(0, L, 3.9, 4.2, C.toit); p.texte('TGV', 9.6, 2.35, .62, INOUI.porte, 300); }
  // masque du pare-brise, capot, grilles de toiture
  const mas = o ? '#1d2328' : '#14171b'; p.poly([[.0, .70], [1.1, .72], [2.6, z(1.02)], [4.6, z(.98)], [5.9, z(.55)], [6.5, 1], [0, 1]], mas); if (o) p.poly([[5.5, z(.9)], [7.6, z(.75)], [7.6, 1], [5.5, 1]], mas);
  p.poly([[2.75, z(.74)], [4.35, z(.72)], [4.5, 1], [2.75, 1]], '#3d4f5c'); p.poly([[2.75, z(.74)], [3.1, z(.74)], [3.1, 1], [2.75, 1]], '#1b2228'); p.poly([[.42, z(.98)], [.92, z(1.08)], [1.0, z(.62)], [.50, z(.55)]], '#dfe5e9', '#000');
  for (let i = 0; i < 11; i++) p.rect(8.3 + i * .78, 8.98 + i * .78, 3.32, 3.78, o ? '#202a30' : '#a4a9ad'); p.trait(0, L, 1.05, 'rgba(20,24,28,.35)'); for (const x of [6.1, 6.95, 12.4, 16.8, 21.3]) p.joint(x, .9, 3.4, 'rgba(20,24,28,.38)');
  p.poly([[4.75, p.v(2.55)], [5.45, p.v(2.45)], [5.35, p.v(3.05)], [4.9, p.v(3.0)]], '#1b2228'); p.rect(0, L, .3, .86, C.jupe); p.rect(0, 1.3, .3, 1.5, o ? C.fond : C.clair);
  p.face((g) => { g.fillStyle = o ? '#138fa8' : '#d9dcde'; g.fillRect(-2, 0, 4, 3); });
  const N = [[0, .30, 1.06, .62], [.03, .52, 1.20, .54], [.10, .74, 1.36, .46], [.22, .92, 1.54, .41], [.45, 1.09, 1.80, .37], [.85, 1.22, 2.05, .34], [1.5, 1.33, 2.38, .32], [2.3, 1.39, 2.80, .32], [3.1, 1.42, 3.22, .32], [3.9, 1.44, 3.55, .32], [4.8, 1.45, 3.82, .32], [5.8, 1.45, 3.99, .32]];
  const G = [caisse(T, p, [...N, ...droites(7, L, 1.45, 4.10, .32)], true), ...bogie(T, 4.6), ...bogie(T, 18.0), boite(T, 11.3, .55, 0, 2.5, .5, 8.5), ...panto(T, 19.3, 4.08, 5.5), boite(T, 14.5, 4.14, 0, 1.3, .14, 5), boite(T, L + .18, 2.1, 0, 2.5, 3.0, .4)];
  return assembler(T, p, G, { a: 4.6, b: 18.0, feux: [[.42, 1.66, .82], [.42, 1.66, -.82]] });
}
function remorqueTGV(T, o) {
  const L = 18.35, p = new Peintre(L, P_DUPLEX, 1.45, .32, 4.32), C = o ? OUIGO : INOUI; p.rect(0, L, .3, 4.4, C.fond); p.rect(0, L, 3.98, 4.4, C.toit);
  if (o) { p.ell(16.6, 2.1, 1.25, 1.5, C.clair); p.ell(14.8, 1.8, 1.05, 1.62, C.porte); } else { p.poly([[4.6, 0], [8.6, p.v(3.98)], [14.2, p.v(3.98)], [10.2, 0]], C.clair); p.poly([[10.2, 0], [14.2, p.v(3.98)], [16.6, p.v(3.98)], [13.0, 0]], C.fonce); }
  p.rect(0, L, .3, .88, C.jupe);
  for (let i = 0; i < 8; i++) { const x = 2.1 + i * 1.5; p.baie(x, x + 1.18, 2.85, 3.52); if (i > 1) p.baie(x, x + 1.18, 1.22, 1.88); } p.baie(15.9, 16.9, 2.85, 3.52);
  p.rect(14.15, 15.35, .62, 2.62, o ? '#f4f5f6' : '#d6d9db', .1); p.rect(14.25, 15.25, .62, 2.55, C.porte, .08); p.baie(14.6, 14.9, 1.5, 2.2);
  p.rect(2.3, 3.6, 1.05, 1.95, o ? '#1499b4' : '#dadddf', .08); for (let i = 0; i < 9; i++) p.rect(2.75 + i * .09, 2.79 + i * .09, 1.2, 1.75, '#6d7377'); p.trait(0, L, 2.68, 'rgba(20,24,28,.12)'); for (const x of [.12, L - .12]) p.joint(x, .4, 4, 'rgba(15,18,20,.8)', 4);
  const G = [caisse(T, p, droites(0, L, 1.45, 4.32, .32), false), ...bogie(T, -.18), boite(T, L + .18, 2.1, 0, 2.5, 3.2, .4)]; for (let i = 0; i < 2; i++) G.push(boite(T, 5 + i * 8, 4.34, .75, .12, .10, 7));
  return assembler(T, p, G, { a: -.18, b: L + .18 });
}

// ---------- TER Auvergne-Rhône-Alpes ----------
const TER = { bleu: '#1399d3', bleu2: '#1b80cb', blanc: '#f3f5f6', bas: '#45494d', toit: '#a3a7a9' };
// grandes virgules blanches de la livrée, prises dans la hauteur de la caisse
function virgule(p, x, k = 1, s = 1) { const P = []; for (let i = 0; i <= 14; i++) { const f = i / 14; P.push([x + s * (2.6 * Math.pow(1 - f, 2.1)) * k, lerp(p.v(.95), p.v(3.75), f)]); } for (let i = 14; i >= 0; i--) { const f = i / 14; P.push([x + s * ((2.6 * Math.pow(1 - f, 2.1)) * k + .25 + .95 * Math.sin(f * 2.6)), lerp(p.v(.95), p.v(3.75), f)]); } p.poly(P, TER.blanc); }
function pastille(p, x, y, r) { p.ell(x, y, r, r, TER.blanc); for (const c of [0, 1]) { const g = p.g, X = p.X(x, c), Y = p.Y(p.v(y), c), u = r / p.L * W, h = r * 49; g.strokeStyle = TER.bleu; g.lineWidth = 2; g.beginPath(); g.moveTo(X - u * .6, Y + h * .35); g.lineTo(X - u * .15, Y - h * .35); g.lineTo(X + u * .1, Y + h * .05); g.lineTo(X + u * .3, Y - h * .15); g.lineTo(X + u * .6, Y + h * .35); g.stroke(); } }
function porteTER(p, x, l = 1.5, y1 = 2.72) { p.rect(x, x + l, .62, y1, '#e9ebec', .06); p.joint(x + l / 2, .62, y1, 'rgba(20,24,28,.8)', 2); for (const d of [.16, l / 2 + .12]) p.baie(x + d, x + d + l / 2 - .28, 1.35, 2.5); }
function agcCabine(T) {
  const L = 21.3, p = new Peintre(L, P_AGC, 1.475, .45, 3.98), z = (d) => p.z(d); p.rect(0, L, .4, 4, TER.bleu); p.rect(6.0, L, 3.62, 4, TER.toit); virgule(p, 3.5, .9, -1); virgule(p, 5.2); virgule(p, 12.6, .8); virgule(p, 20.6, .7, -1);
  p.rect(6, L, 3.28, 3.52, '#0e7db0'); for (let i = 0; i < 62; i++) p.joint(6.2 + i * .24, 3.3, 3.5, 'rgba(8,40,60,.7)', 3); p.rect(0, L, .4, .98, TER.bas);
  for (const [a, b] of [[5.0, 6.35], [6.55, 7.9], [8.1, 9.3], [9.5, 10.7], [13.3, 14.5], [14.7, 15.9], [16.1, 17.3], [17.5, 18.7], [18.9, 20.1]]) p.baie(a, b, 1.72, 2.82); porteTER(p, 11.1); p.rect(3.0, 3.75, .98, 2.9, '#0f86ba', .05); p.baie(3.12, 3.62, 1.95, 2.75);
  // toit d'avant gris, masque du pare-brise, feux
  p.poly([[1.55, 1], [1.55, z(1.05)], [2.6, z(1.15)], [6.0, p.v(3.62)], [6.0, 1]], TER.toit); p.poly([[.16, z(.95)], [1.62, z(1.0)], [1.62, 1], [.16, 1]], '#23272b'); p.poly([[.58, z(.84)], [1.52, z(.90)], [1.52, 1], [.58, 1]], '#4b5f6c'); p.poly([[.10, p.v(2.15)], [.34, p.v(2.2)], [.5, p.v(1.72)], [.10, p.v(1.66)]], TER.blanc);
  pastille(p, 5.55, 1.32, .28); pastille(p, 2.35, 2.2, .2); p.texte('TER', 6.72, 1.34, .40, TER.blanc); p.trait(0, L, 1.0, 'rgba(10,20,28,.5)');
  p.face((g) => { g.fillStyle = TER.bleu; g.fillRect(-2, 0, 4, 3); g.fillStyle = TER.blanc; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(s * .98, 1.28, .42, .17, 0, 0, 7); g.fill(); } g.fillStyle = BT; g.fillRect(-.55, .28, 1.1, .78); g.fillStyle = TER.bas; g.fillRect(-1.5, 0, 3, .3); g.fillStyle = '#6a6e70'; g.fillRect(-.3, .5, .6, .34); });
  const N = [[0, 1.10, 1.98, .50], [.06, 1.26, 2.12, .45], [.22, 1.36, 2.32, .45], [.55, 1.42, 2.72, .45], [.95, 1.45, 3.16, .45], [1.35, 1.465, 3.52, .45], [1.75, 1.475, 3.74, .45], [2.4, 1.475, 3.90, .45], [3.3, 1.475, 3.97, .45]];
  const G = [caisse(T, p, [...N, ...droites(4.2, L, 1.475, 3.98, .45)], true), ...bogie(T, 3.9, 1.25, .42), ...bogie(T, L + .2, 1.35, .42), boite(T, 11, .7, 0, 2.4, .5, 9), boite(T, .05, .35, 0, 2.2, .18, .5, GRIS), boite(T, L + .2, 2.0, 0, 2.4, 2.9, .45), boite(T, 13, 4.02, 0, 1.7, .16, 11, GRIS)];
  return assembler(T, p, G, { a: 3.9, b: L + .2, feux: [[-.02, 1.78, .80], [-.02, 1.78, -.80], [-.02, 1.78, .55], [-.02, 1.78, -.55]] });
}
function agcMilieu(T) {
  const L = 14.7, p = new Peintre(L, P_AGC, 1.475, .45, 3.98); p.rect(0, L, .4, 4, TER.bleu); p.rect(0, L, 3.62, 4, TER.toit); virgule(p, 1.6, .8); virgule(p, 10.8, .9, -1); p.rect(0, L, 3.28, 3.52, '#0e7db0'); for (let i = 0; i < 60; i++) p.joint(.3 + i * .24, 3.3, 3.5, 'rgba(8,40,60,.7)', 3); p.rect(0, L, .4, .98, TER.bas);
  for (const [a, b] of [[.7, 1.9], [2.1, 3.3], [3.5, 4.7], [4.9, 6.1], [8.6, 9.8], [10.0, 11.2], [11.4, 12.6], [12.8, 14.0]]) p.baie(a, b, 1.72, 2.82); porteTER(p, 6.6); pastille(p, 9.0, 1.32, .28);
  return assembler(T, p, [caisse(T, p, droites(0, L, 1.475, 3.98, .45), false), ...bogie(T, L + .2, 1.35, .42), boite(T, 7, .7, 0, 2.4, .5, 10), boite(T, L + .2, 2.0, 0, 2.4, 2.9, .45), boite(T, 9.5, 4.02, 0, 1.7, .16, 8, GRIS), ...panto(T, 3, 4.0, 5.4)], { a: -.2, b: L + .2 });
}
function z2n(T) {
  const L = 26.0, p = new Peintre(L, P_DUPLEX, 1.41, .45, 4.30), z = (d) => p.z(d), B = TER.bleu2; p.rect(0, L, .4, 4.4, B); p.rect(1.8, L, 3.98, 4.4, '#54595d'); virgule(p, 2.1, 1.1); p.poly([[9.4, p.v(4.0)], [13.6, p.v(4.0)], [12.6, p.v(3.55)], [10.2, p.v(3.55)]], TER.blanc); virgule(p, 21.5, 1, -1); p.rect(0, L, .4, .95, TER.bas);
  p.rect(2.0, 2.7, .95, 2.95, '#1670b2', .05); p.baie(2.12, 2.58, 1.95, 2.8); for (const [a, b] of [[5.0, 6.5], [7.2, 7.9]]) p.rect(a, b, 1.9, 3.2, '#a7b0b6', .05);
  for (const x of [9.2, 21.2]) porteTER(p, x, 1.7, 2.75); for (let i = 0; i < 6; i++) { const x = 11.4 + i * 1.6; p.baie(x, x + 1.42, 2.92, 3.66); p.baie(x, x + 1.42, 1.15, 2.02); } p.baie(23.4, 24.7, 2.1, 3.0); pastille(p, 4.3, 1.5, .33); pastille(p, 1.35, 1.95, .2); p.texte('TER', 6.0, 1.45, .5, TER.blanc);
  p.poly([[.08, z(1.22)], [1.0, z(1.18)], [1.0, 1], [.08, 1]], '#14181b'); p.poly([[.26, z(1.1)], [.78, z(1.08)], [.78, 1], [.26, 1]], '#3e4e59'); p.poly([[1.0, z(1.25)], [1.8, z(1.25)], [1.8, 1], [1.0, 1]], B);
  p.face((g) => { g.fillStyle = B; g.fillRect(-2, 0, 4, 3); g.fillStyle = BT; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(s * .98, 1.20, .30, .16, 0, 0, 7); g.fill(); } g.fillStyle = TER.bas; g.fillRect(-1.5, 0, 3, .62); g.fillStyle = BT; g.fillRect(-.6, .2, 1.2, .5); });
  const N = [[0, 1.30, 2.05, .45], [.08, 1.36, 2.32, .45], [.25, 1.38, 2.85, .45], [.48, 1.39, 3.38, .45], [.75, 1.40, 3.84, .45], [1.05, 1.41, 4.10, .45], [1.5, 1.41, 4.25, .45]];
  const G = [caisse(T, p, [...N, ...droites(2.2, L, 1.41, 4.30, .45)], true), ...bogie(T, 4.6, 1.3, .48), ...bogie(T, 22.0, 1.3, .48), boite(T, 13.5, .55, 0, 2.5, .5, 9), boite(T, .0, .35, 0, 2.1, .2, .4, GRIS), ...panto(T, 6.2, 4.28, 5.5), boite(T, L + .15, 2.0, 0, 1.6, 2.4, .5)];
  return assembler(T, p, G, { a: 4.6, b: 22.0, feux: [[-.02, 1.65, .90], [-.02, 1.65, -.90]] });
}
const FABRIQUE = { inoui: (T) => motriceTGV(T, false), inouiR: (T) => remorqueTGV(T, false), ouigo: (T) => motriceTGV(T, true), ouigoR: (T) => remorqueTGV(T, true), agc: agcCabine, agcM: agcMilieu, z2n };
// composition : [élément, retourné, écart avec le suivant]
const TGV = (m) => [[m, 0, .36], ...Array(8).fill([m + 'R', 0, .36]), [m, 1, 0]];
export const RAMES = {
  inoui: TGV('inoui'), ouigo: TGV('ouigo'),
  agc: [['agc', 0, .4], ['agcM', 0, .4], ['agcM', 0, .4], ['agc', 1, 0]], agc2: [['agc', 0, .4], ['agcM', 0, .4], ['agcM', 0, .4], ['agc', 1, .9], ['agc', 0, .4], ['agcM', 0, .4], ['agcM', 0, .4], ['agc', 1, 0]],
  z2n: [['z2n', 0, .3], ['z2n', 1, 0]], z2n2: [['z2n', 0, .3], ['z2n', 1, .9], ['z2n', 0, .3], ['z2n', 1, 0]],
};
// matériels vus sur chaque ligne
const SERVICE = { perrache: ['agc', 'z2n2', 'agc2', 'inoui', 'z2n', 'ouigo'], mulatiere: ['agc2', 'z2n2', 'agc', 'inoui', 'z2n', 'ouigo'], plm1: ['inoui', 'ouigo', 'agc2', 'z2n2', 'inoui', 'ouigo'], plm2: ['ouigo', 'inoui', 'z2n2', 'agc', 'inoui', 'ouigo'], grenoble: ['agc2', 'z2n', 'inoui', 'agc'], clair: ['z2n2', 'agc2', 'inoui', 'agc', 'ouigo'] };

export class Trains {
  constructor(T, scene, track, world) {
    Object.assign(this, { T, scene, track, world }); this.mod = {}; this.trains = []; this.att = {}; this.rand = Math.random; this._a = new T.Vector3(); this._b = new T.Vector3(); this._d = new T.Vector3(); this._q = new T.Quaternion(); this._m = new T.Matrix4(); this._s = new T.Vector3(1, 1, 1); this._r = new T.Matrix4().makeRotationY(Math.PI);
    this.L = LY_RAILS.map((l) => ({ ...l, n: l.P.length / 3, long: (l.P.length / 3 - 1) * 5 })); this.fm = new T.MeshBasicMaterial({ vertexColors: true }); this.son = 0;
  }
  modele(k) { return this.mod[k] || (this.mod[k] = FABRIQUE[k](this.T)); }
  // point de la voie à l'abscisse d, décalé de e mètres vers la droite du sens du tracé
  point(l, d, e, v) { const P = l.P, f = clamp(d / 5, 0, l.n - 1.001), i = Math.floor(f), t = f - i, a = i * 3, b = a + 3, dx = P[b] - P[a], dz = P[b + 2] - P[a + 2], m = Math.hypot(dx, dz) || 1, r = d < 0 ? d : d > l.long ? d - l.long : 0; return v.set(lerp(P[a], P[b], t) - dz / m * e + dx / m * r, lerp(P[a + 1], P[b + 1], t), lerp(P[a + 2], P[b + 2], t) + dx / m * e + dz / m * r); }
  // fait partir une rame : sa tête sera à l'abscisse `tete` ; sens +1 ou -1 le long du tracé
  lancer(nom, rame, sens = 1, tete = null) {
    const T = this.T, l = this.L.find((q) => q.nom === nom), C = RAMES[rame], g = new T.Group(), par = {}; let x = 0; const V = [];
    for (const [k, ret, j] of C) { const m = this.modele(k); V.push({ k, ret, x, m }); (par[k] ||= []).push(V.length - 1); x += m.L + j; }
    const I = {}; for (const k in par) { const m = this.modele(k), im = new T.InstancedMesh(m.G, m.m, par[k].length); im.frustumCulled = false; im.castShadow = true; im.receiveShadow = true; I[k] = im; g.add(im); }
    // feux : blancs devant, rouges derrière
    const p = [], c = [], F = (v, rouge) => { for (const [a, y, z] of v.m.feux || []) { const q = new T.CircleGeometry(.10, 10).toNonIndexed(), w = q.getAttribute('position'); for (let i = 0; i < w.count; i++) { p.push(w.getX(i) + z, w.getY(i) + y, -a + .06); c.push(...(rouge ? [1.6, .05, .03] : [2.2, 2.1, 1.8])); } q.dispose(); } };
    const A = V[0], Z = V[V.length - 1], feu = (v, r) => { p.length = c.length = 0; F(v, r); const q = new T.BufferGeometry(); q.setAttribute('position', new T.Float32BufferAttribute(p, 3)); q.setAttribute('color', new T.Float32BufferAttribute(c, 3)); const m = new T.Mesh(q, this.fm); m.matrixAutoUpdate = false; m.frustumCulled = false; g.add(m); return m; };
    const t = { l, V, I, g, sens, long: x, d: tete ?? 0, v: l.v * (.85 + this.rand() * .3) * (rame === 'inoui' || rame === 'ouigo' ? 1.1 : 1), e: l.ecart * 1, fA: feu(A, 0), fZ: feu(Z, 1), rame };
    if (l.ecart) t.e = l.ecart; this.scene.add(g); this.trains.push(t); this.poser(t); return t;
  }
  poser(t) {
    const n = {}, { l, sens } = t, e = t.e * sens;
    for (const v of t.V) {   // l'avant de chaque élément est à t.d - v.x (dans le sens de la marche)
      const a = v.ret ? v.m.L - v.m.b : v.m.a, b = v.ret ? v.m.L - v.m.a : v.m.b; this.point(l, t.d - sens * (v.x + a), e, this._a); this.point(l, t.d - sens * (v.x + b), e, this._b);
      this._d.subVectors(this._a, this._b).normalize(); this._m.lookAt(this._a, this._b, this.T.Object3D.DEFAULT_UP); this._q.setFromRotationMatrix(this._m); this._a.addScaledVector(this._d, a); this._m.compose(this._a, this._q, this._s);
      if (v.ret) { this._m.multiply(this._r); this._m.multiply(v.tr || (v.tr = new this.T.Matrix4().makeTranslation(0, 0, v.m.L))); }
      const i = n[v.k] = (n[v.k] ?? -1) + 1; t.I[v.k].setMatrixAt(i, this._m); if (v === t.V[0]) { t.fA.matrix.copy(this._m); t.px = this._a.x; t.pz = this._a.z; } if (v === t.V[t.V.length - 1]) { t.fZ.matrix.copy(this._m); t.qx = this._a.x; t.qz = this._a.z; }
    }
    for (const k in t.I) t.I[k].instanceMatrix.needsUpdate = true;
  }
  retirer(t) { this.scene.remove(t.g); for (const k in t.I) t.I[k].dispose(); t.fA.geometry.dispose(); t.fZ.geometry.dispose(); this.trains.splice(this.trains.indexOf(t), 1); }
  vider() { while (this.trains.length) this.retirer(this.trains[0]); this.att = {}; }
  purger() { for (const k in this.mod) { const m = this.mod[k]; m.G.dispose(); m.t.dispose(); m.e.dispose(); m.m.dispose(); } this.mod = {}; }
  update(dt, player, audio, nuit = 0) {
    const Lo = this.track.length, s = player.s, v = Math.max(8, player.v);
    // à l'approche d'une ligne : deux fois sur trois, une rame arrive au moment où l'on a la voie sous les yeux
    for (const l of this.L) {
      const d = loopDelta(l.s, s, Lo), A = this.att[l.nom]; if (d < -400 || d > 2500) { if (A) delete this.att[l.nom]; continue; }
      if (A === undefined && d < 1100 && d > 250) { this.att[l.nom] = 1; if (this.rand() > (l.nom.startsWith('plm') ? .45 : l.nom === 'grenoble' ? .3 : .66) || this.trains.length > 1) continue;
        const C = SERVICE[l.nom], rame = C[Math.min(C.length - 1, Math.floor(Math.pow(this.rand(), 1.25) * C.length))], sens = l.ecart ? (this.rand() < .5 ? 1 : -1) : l.inv ? -1 : 1, t = this.lancer(l.nom, rame, sens, -1e4), vu = l.nom === 'mulatiere' ? 330 : 130;
        // le milieu de la rame passe au croisement quand le joueur est à `vu` mètres ; elle part d'aussi loin que le tracé le permet
        const T0 = Math.max(4, (d - vu) / v), x = l.d - sens * (t.v * T0 - t.long / 2), bord = sens > 0 ? 40 : l.long - 40; t.d = sens > 0 ? Math.max(bord, x) : Math.min(bord, x); this.poser(t); }
    }
    let bruit = 0, pan = 0; const q = this._p || (this._p = {}); this.track.pointAt(s, q);
    for (let i = this.trains.length - 1; i >= 0; i--) {
      const t = this.trains[i]; t.d += t.sens * t.v * dt; const fini = t.sens > 0 ? t.d - t.long > t.l.long - 30 : t.d + t.long < 30, ds = loopDelta(t.l.s, s, Lo);
      if (fini || ds < -700 || ds > 3000) { this.retirer(t); continue; }
      this.poser(t); const ax = t.qx - t.px, az = t.qz - t.pz, k = clamp(((q.x - t.px) * ax + (q.z - t.pz) * az) / (ax * ax + az * az || 1), 0, 1), X = t.px + ax * k - q.x, Z = t.pz + az * k - q.z, D = Math.hypot(X, Z, 6), b = Math.pow(clamp(1 - D / 260, 0, 1), 2) * clamp(t.v / 25, .5, 1.2); if (b > bruit) { bruit = b; pan = clamp((X * q.rx + Z * q.rz) / 60, -1, 1); }
    }
    for (const k in this.mod) this.mod[k].m.emissiveIntensity = nuit * .9;
    if (!this.trains.length && Object.keys(this.mod).length) { this.repos = (this.repos || 0) + dt; if (this.repos > 40) { this.purger(); this.repos = 0; } } else this.repos = 0;
    audio?.train?.(bruit, pan, this.trains.length ? this.trains[0].v : 20);
  }
}

// ============================================================
// Périph' Rush — signalisation du périphérique (réglementation française)
// Textures canvas générées à la volée et mises en cache :
//  • panneaux directionnels : fond BLANC / texte noir pour les portes
//    (pôles locaux), fond BLEU pour les autoroutes, VERT pour les
//    itinéraires principaux ; cartouches A/N rouges, D jaunes, E verts ;
//    flèches de sortie obliques à tête pleine
//  • limitation 50, radar, voie réservée (losange), signaux d'affectation
//    de voies (tunnels), borne SOS, plaques PR (soulignées de rouge),
//    PMV à LED ambre (temps de parcours), panneaux de chantier
// Police : Barlow Semi Condensed (OFL), proche des « Caractères » L1/L2.
// ============================================================

import { drawSignText, signTextWidth, drawRich, richWidth, porteSegments, wordSegments, L1, L2 } from './signfont.js';

const texCache = new Map();
const FONT = '"PR Sign", "Barlow Semi Condensed", "Arial Narrow", "Helvetica Neue", Arial, sans-serif';
const PPM = 128; // pixels de texture par mètre de panneau

export async function loadSignFont() {
  if (typeof FontFace === 'undefined') return;
  try {
    const f500 = new FontFace('PR Sign', 'url(fonts/barlow-semi-condensed-latin-500-normal.woff2)', { weight: '500' });
    const f600 = new FontFace('PR Sign', 'url(fonts/barlow-semi-condensed-latin-600-normal.woff2)', { weight: '600' });
    await Promise.race([Promise.all([f500.load(), f600.load()]), new Promise((_, k) => setTimeout(k, 6000))]);   // une police lente ne bloque pas le jeu
    document.fonts.add(f500); document.fonts.add(f600);
  } catch (e) { /* repli sur les polices système */ }
}

function makeCanvas(w, h) {
  const cv = document.createElement('canvas');
  cv.width = Math.max(8, Math.round(w)); cv.height = Math.max(8, Math.round(h));
  return cv;
}
function finish(THREE, cv, key, meta = {}) {
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  tex.generateMipmaps = true;
  tex.minFilter = THREE.LinearMipmapLinearFilter;
  const out = { tex, w: cv.width / PPM, h: cv.height / PPM, ...meta };
  if (key) texCache.set(key, out);
  return out;
}
function font(px, weight = 600) { return `${weight} ${px}px ${FONT}`; }
// lettrage réglementaire : capitales façon « Caractères » (L1 sur fond clair, L2 sur fond foncé)
const CAP = 0.72;
const isLight = (c) => /^#(f|e)/i.test(c);
function textW(ctx, txt, px, weight, color = '#111') { return signTextWidth(txt, px * CAP, isLight(color) ? L2 : L1); }
function text(ctx, txt, x, y, px, color, align = 'left', weight = 600) {
  drawSignText(ctx, txt, x, y, px * CAP, color, align, isLight(color) ? L2 : L1);
}
function textSys(ctx, txt, x, y, px, color, align = 'left', weight = 600) {
  ctx.font = font(px, weight);
  ctx.fillStyle = color;
  ctx.textAlign = align;
  ctx.textBaseline = 'middle';
  ctx.fillText(txt, x, y + px * 0.04);
}
function rrect(ctx, x, y, w, h, r) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }

// patine : léger dégradé de rétroréflexion + salissures
function weather(ctx, w, h, k = 1) {
  const g = ctx.createLinearGradient(0, 0, w, h);
  g.addColorStop(0, `rgba(255,255,255,${0.05 * k})`);
  g.addColorStop(0.5, 'rgba(255,255,255,0)');
  g.addColorStop(1, `rgba(0,0,0,${0.07 * k})`);
  ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
  for (let i = 0; i < 60 * k; i++) {
    ctx.fillStyle = `rgba(60,55,45,${Math.random() * 0.05})`;
    ctx.fillRect(Math.random() * w, h * (0.6 + Math.random() * 0.4), 2 + Math.random() * 10, 1 + Math.random() * 6);
  }
}

// --- couleurs réglementaires ---
const COL = {
  white: { bg: '#f6f7f4', fg: '#111111', border: '#111111' },
  blue: { bg: '#1d4f9c', fg: '#ffffff', border: '#ffffff' },
  green: { bg: '#127548', fg: '#ffffff', border: '#ffffff' },
  yellow: { bg: '#f5c400', fg: '#111111', border: '#111111' },
  brown: { bg: '#6b4426', fg: '#ffffff', border: '#ffffff' },
};

// cartouche d'identification de route
function drawRef(ctx, ref, x, yMid, px) {
  const kind = ref[0];
  const bg = kind === 'D' ? '#f5c400' : kind === 'E' ? '#127548' : '#c8102e';
  const fg = kind === 'D' ? '#111' : '#fff';
  const w = textW(ctx, ref, px, 600, fg) + px * 0.6, h = px * 1.15;
  ctx.fillStyle = bg; rrect(ctx, x, yMid - h / 2, w, h, px * 0.14); ctx.fill();
  ctx.strokeStyle = fg; ctx.lineWidth = px * 0.06;
  rrect(ctx, x + px * 0.08, yMid - h / 2 + px * 0.08, w - px * 0.16, h - px * 0.16, px * 0.1); ctx.stroke();
  text(ctx, ref, x + w / 2, yMid, px, fg, 'center', 600);
  return w;
}
function refW(ctx, ref, px) { return textW(ctx, ref, px, 600, ref[0] === 'D' ? '#111' : '#fff') + px * 0.6; }

// flèche directionnelle française (fût + tête triangulaire pleine)
// angle : 0 = tout droit (haut), PI/4 = sortie à droite, PI/2 = droite, PI = bas
export function drawArrow(ctx, x, y, size, angle, color) {
  ctx.save();
  ctx.translate(x, y);
  ctx.rotate(angle);
  ctx.fillStyle = color;
  const sw = size * 0.17, hw = size * 0.42, hh = size * 0.42;
  ctx.fillRect(-sw / 2, -size / 2 + hh * 0.9, sw, size - hh * 0.9);
  ctx.beginPath();
  ctx.moveTo(0, -size / 2);
  ctx.lineTo(hw, -size / 2 + hh);
  ctx.lineTo(-hw, -size / 2 + hh);
  ctx.closePath();
  ctx.fill();
  ctx.restore();
}
// flèche d'affectation de voie « vers le bas » (portiques)
function drawDownArrow(ctx, x, y, size, color) { drawArrow(ctx, x, y, size, Math.PI, color); }

// ============================================================
// Panneau directionnel multi-lignes
// rows : [{ text, color:'white'|'blue'|'green', refs:['A 6'], arrow? }]
// opts : { arrow: 'up'|'exit'|'down'|null, header: '400 m' | 'Sortie', minW }
// Retourne { tex, w, h } (dimensions en mètres)
// ============================================================
export function directionPanel(THREE, rows, opts = {}) {
  const key = 'dir:' + JSON.stringify(rows) + JSON.stringify(opts);
  if (texCache.has(key)) return texCache.get(key);
  const px = 64;                     // hauteur de capitale ≈ 0,32 m (taille L1 courante)
  const rowH = px * 1.75, pad = px * 0.5;
  const meas = makeCanvas(4, 4).getContext('2d');
  const arrowZone = opts.arrow ? px * 1.9 : 0;
  let inner = opts.minW ? opts.minW * PPM : 0;
  for (const r of rows) {
    let w = textW(meas, r.text, px, 600, (COL[r.color] || COL.white).fg);
    for (const ref of r.refs || []) w += refW(meas, ref, px * 0.78) + px * 0.35;
    inner = Math.max(inner, w + pad * 2 + arrowZone);
  }
  const headerH = opts.header ? px * 1.25 : 0;
  const W = inner + px * 0.3, H = rows.length * rowH + headerH + px * 0.3;
  const cv = makeCanvas(W, H);
  const ctx = cv.getContext('2d');
  // fond du support (bordure générale suivant la 1re couleur)
  const base = COL[rows[0]?.color || 'white'];
  ctx.fillStyle = base.bg; rrect(ctx, 0, 0, W, H, px * 0.22); ctx.fill();
  let y = px * 0.15;
  if (opts.header) {
    ctx.fillStyle = base.bg; ctx.fillRect(px * 0.15, y, W - px * 0.3, headerH);
    text(ctx, opts.header, W - pad, y + headerH / 2, px * 0.82, base.fg, 'right', 600);
    y += headerH;
  }
  rows.forEach((r) => {
    const c = COL[r.color] || COL.white;
    ctx.fillStyle = c.bg; ctx.fillRect(px * 0.15, y, W - px * 0.3, rowH);
    let x = px * 0.15 + pad + arrowZone;
    text(ctx, r.text, x, y + rowH / 2, px, c.fg, 'left', 600);
    x += textW(ctx, r.text, px, 600, c.fg) + px * 0.35;
    for (const ref of r.refs || []) x += drawRef(ctx, ref, x, y + rowH / 2, px * 0.78) + px * 0.35;
    y += rowH;
  });
  // liseré
  ctx.strokeStyle = base.border; ctx.lineWidth = px * 0.07;
  rrect(ctx, px * 0.11, px * 0.11, W - px * 0.22, H - px * 0.22, px * 0.16); ctx.stroke();
  if (opts.arrow) {
    const ang = opts.arrow === 'exit' ? Math.PI / 4 : opts.arrow === 'down' ? Math.PI : opts.arrow === 'right' ? Math.PI / 2 : 0;
    drawArrow(ctx, px * 0.15 + pad + arrowZone * 0.42, headerH + (H - headerH) / 2, px * 1.5, ang, base.fg);
  }
  weather(ctx, W, H, 0.8);
  return finish(THREE, cv, key);
}

// Panneau de portique d'affectation : plusieurs colonnes au-dessus des voies
// cols : [{ rows:[...], arrow:'down'|'exit' }], largeur totale en mètres
export function gantryPanel(THREE, cols, totalW) {
  const key = 'gantry:' + JSON.stringify(cols) + totalW;
  if (texCache.has(key)) return texCache.get(key);
  const px = 64, rowH = px * 1.7;
  const maxRows = Math.max(...cols.map((c) => c.rows.length));
  const H = maxRows * rowH + px * 2.2;
  const W = totalW * PPM;
  const cv = makeCanvas(W, H);
  const ctx = cv.getContext('2d');
  ctx.clearRect(0, 0, W, H);
  const colW = W / cols.length;
  cols.forEach((col, ci) => {
    if (!col.rows.length) return;
    const x0 = ci * colW + px * 0.12, w = colW - px * 0.24;
    const base = COL[col.rows[0].color] || COL.white;
    ctx.fillStyle = base.bg; rrect(ctx, x0, 0, w, H, px * 0.2); ctx.fill();
    let y = px * 0.25;
    for (const r of col.rows) {
      const c = COL[r.color] || COL.white;
      ctx.fillStyle = c.bg; ctx.fillRect(x0 + px * 0.12, y, w - px * 0.24, rowH);
      let tw = textW(ctx, r.text, px, 600, c.fg);
      let sz = px;
      const refsW = (r.refs || []).reduce((a, ref) => a + refW(ctx, ref, px * 0.78) + px * 0.3, 0);
      if (tw + refsW > w - px * 0.8) { sz = px * (w - px * 0.8 - refsW) / tw; tw = textW(ctx, r.text, sz, 600, c.fg); }
      let x = x0 + (w - tw - refsW) / 2;
      text(ctx, r.text, x, y + rowH / 2, sz, c.fg, 'left', 600);
      x += tw + px * 0.3;
      for (const ref of r.refs || []) x += drawRef(ctx, ref, x, y + rowH / 2, px * 0.78) + px * 0.3;
      y += rowH;
    }
    // flèche(s) d'affectation
    if (col.arrow === 'exit') drawArrow(ctx, x0 + w / 2, H - px * 1.0, px * 1.5, Math.PI * 0.75, base.fg);
    else drawDownArrow(ctx, x0 + w / 2, H - px * 1.0, px * 1.5, base.fg);
    ctx.strokeStyle = base.border; ctx.lineWidth = px * 0.07;
    rrect(ctx, x0 + px * 0.08, px * 0.08, w - px * 0.16, H - px * 0.16, px * 0.15); ctx.stroke();
  });
  weather(ctx, W, H, 0.7);
  return finish(THREE, cv, key, { transparent: true });
}

// ============================================================
// Panneaux du Boulevard périphérique (graphie réelle)
// Chaque mention est une plaque : blanche à liseré noir (portes, distance),
// bleue « vers [autoroute] A 1 », verte (pôles, aéroports avec pictogramme),
// plaque blanche vide. Cartouche D jaune + distance en italique (« 600 m »).
// lines : [{kind:'ref', ref, dist} | {kind:'vers', ref} | {kind:'green', text, plane}
//          | {kind:'porte', name} | {kind:'blank'}]
// ============================================================
const BP_CAP = 48;                      // hauteur de capitale (px) ≈ 0,31 m
const BP_H = BP_CAP * 1.95;             // hauteur d'une plaque
const PLATE = { white: ['#f4f5f2', '#1b1b1b'], blue: ['#1c4aa6', '#f4f5f2'], green: ['#0f7a4c', '#f4f5f2'] };

function motorwayPicto(ctx, x, y, s) { // pictogramme autoroute : carré bleu à liseré blanc, pont et deux chaussées fuyantes
  ctx.strokeStyle = '#f4f5f2'; ctx.lineWidth = s * 0.045; rrect(ctx, x + 1, y + 1, s - 2, s - 2, s * 0.07); ctx.stroke();
  ctx.fillStyle = '#f4f5f2'; const u = s / 100, X = (v) => x + v * u, Y = (v) => y + v * u, poly = (...p) => { ctx.beginPath(); p.forEach(([a, b], i) => (i ? ctx.lineTo(X(a), Y(b)) : ctx.moveTo(X(a), Y(b)))); ctx.closePath(); ctx.fill(); };
  poly([14, 33], [86, 33], [86, 42], [79, 42], [79, 52], [72, 42], [28, 42], [21, 52], [21, 42], [14, 42]);   // pont
  for (const k of [-1, 1]) { const q = (v) => 50 + k * v; poly([q(3), 48], [q(15), 48], [q(33), 90], [q(5), 90]); poly([q(3), 14], [q(9), 14], [q(12), 28], [q(3), 28]); }   // chaussées
}
function planePicto(ctx, x, y, s) { // pictogramme aéroport
  ctx.fillStyle = '#f4f5f2'; rrect(ctx, x, y, s, s, s * 0.08); ctx.fill();
  ctx.save(); ctx.translate(x + s / 2, y + s / 2); ctx.rotate(-Math.PI / 4); ctx.fillStyle = '#111';
  const u = s / 10;
  ctx.beginPath();
  ctx.moveTo(0, -4.2 * u); ctx.lineTo(0.5 * u, -3.4 * u); ctx.lineTo(0.5 * u, -1 * u); ctx.lineTo(4 * u, 0.8 * u); ctx.lineTo(4 * u, 1.6 * u);
  ctx.lineTo(0.5 * u, 0.6 * u); ctx.lineTo(0.5 * u, 2.8 * u); ctx.lineTo(1.6 * u, 3.6 * u); ctx.lineTo(1.6 * u, 4.2 * u); ctx.lineTo(0, 3.7 * u);
  ctx.lineTo(-1.6 * u, 4.2 * u); ctx.lineTo(-1.6 * u, 3.6 * u); ctx.lineTo(-0.5 * u, 2.8 * u); ctx.lineTo(-0.5 * u, 0.6 * u); ctx.lineTo(-4 * u, 1.6 * u);
  ctx.lineTo(-4 * u, 0.8 * u); ctx.lineTo(-0.5 * u, -1 * u); ctx.lineTo(-0.5 * u, -3.4 * u); ctx.closePath(); ctx.fill();
  ctx.restore();
}
// ============================================================
// v52 : piles de plaques telles qu'elles sont posées sur le Périphérique (docs/SURVEY-v52.md) :
// les mentions consécutives d'une même couleur partagent une plaque et sont alignées à gauche ;
// cartouche seul au-dessus de la pile ; cartouche rouge/jaune et distance en italique sur la plaque
// de tête ; flèches d'affectation dans la dernière plaque ; joints vides entre deux plaques.
// ============================================================
function lineSegs(ln) {
  if (ln.kind === 'porte') return porteSegments(ln.name);
  const out = [], it = !!ln.plane;
  for (const w of String(ln.text).split(' ')) {
    if (w === 'PARIS-CENTRE') out.push({ t: 'PARIS', k: 'big', join: true }, { t: '-CENTRE', k: 'small', italic: true });
    else if (/^\(/.test(w)) out.push({ t: w, k: 'small', italic: true });
    else if (/^(Yvelines)$/.test(w)) out.push({ t: w.toUpperCase(), k: 'small' });
    else for (const g of wordSegments(w)) out.push({ ...g, italic: it });
  }
  return out;
}
const REFC = (ref) => (/^[NA]/.test(ref) ? ['#c4202b', '#f6f7f4'] : ['#f2b800', '#111']);
function refBox(ctx, ref, x, ym, c, bg, fg, outline) { // cartouche ; renvoie sa largeur
  const st = fg === '#111' ? L1 : L2, k = c * 0.9, w = signTextWidth(ref, k, st) + c * 0.62, h = c * 1.42;
  if (!ctx) return w;
  if (bg) { ctx.fillStyle = bg; rrect(ctx, x, ym - h / 2, w, h, 3); ctx.fill(); }
  if (outline) { ctx.strokeStyle = fg; ctx.lineWidth = 2.6; rrect(ctx, x + 1.5, ym - h / 2 + 1.5, w - 3, h - 3, 4); ctx.stroke(); }
  drawSignText(ctx, ref, x + w / 2, ym, k, fg, 'center', st);
  return w;
}
// flèche des panneaux d'autoroute : fût court et large, pointe en aile
export function wingArrow(ctx, x, y, s, angle, color) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(angle); ctx.scale(s, s); ctx.fillStyle = color; ctx.beginPath();
  [[-0.1, -0.44], [0.1, -0.44], [0.1, -0.06], [0.5, -0.2], [0, 0.44], [-0.5, -0.2], [-0.1, -0.06]].forEach(([a, b], i) => (i ? ctx.lineTo(a, b) : ctx.moveTo(a, b)));
  ctx.closePath(); ctx.fill(); ctx.restore();
}
function versW(ln, c) { const [r, par] = ln.ref.split(' ('); return signTextWidth('vers', c, L2, { raw: true }) + c * 2.7 + signTextWidth(r, c, L2) + (par ? c * 0.3 + signTextWidth('(' + par, c * 0.66, L2) : 0); }
function drawVers(ctx, ln, x, ym, c, fg) {
  const [r, par] = ln.ref.split(' ('), pic = () => { motorwayPicto(ctx, x, ym - c * 0.72, c * 1.44); x += c * 1.44; };
  if (ln.pf) { pic(); x += c * 0.45; }
  x += drawSignText(ctx, 'vers', x, ym + c * 0.05, c, fg, 'left', L2, 0, { raw: true, italic: true }) + c * (ln.pf ? 0.75 : 0.45);
  if (!ln.pf) { pic(); x += c * 0.45; }
  x += drawSignText(ctx, r, x, ym, c, fg, 'left', L2);
  if (par) drawSignText(ctx, '(' + par, x + c * 0.3, ym + c * 0.05, c * 0.66, fg, 'left', L2, 0, { italic: true });
}
function lineW(ln, c, col) {
  if (ln.kind === 'vers') return versW(ln, c);
  if (ln.kind === 'down') return ln.n * c * 1.7 + (ln.n - 1) * c * 0.8 + (ln.dist ? signTextWidth(ln.dist, c, L1, { raw: true }) + c : 0);
  if (ln.kind === 'ref') return (ln.ref ? refBox(null, ln.ref, 0, 0, c, 0, REFC(ln.ref)[1]) + c * 0.9 : 0) + (ln.dist ? signTextWidth(ln.dist, c, L1, { raw: true }) + c * 0.4 : 0) + (ln.arrow ? c * 1.7 : 0);
  return richWidth(lineSegs(ln), c, col === 'white' ? L1 : L2) + (ln.plane ? c * 1.75 : 0) + (ln.ban ? c * 2.5 : 0) + (ln.ref ? refBox(null, ln.ref, 0, 0, c, 0, '#f6f7f4') + c * 0.5 : 0);
}
const colOf = (ln) => (ln.kind === 'vers' || ln.kind === 'blue' ? 'blue' : ln.kind === 'green' ? 'green' : 'white');
export function bpStack(THREE, lines, minW = 0) {
  const key = 'bp:' + JSON.stringify(lines) + minW;
  if (texCache.has(key)) return texCache.get(key);
  const c = BP_CAP, padX = c * 0.62, PITCH = c * 1.62, PADY = c * 0.42, GAP = 5;
  // 1. regroupement en plaques
  const P = [];
  for (const ln of lines) {
    const last = P[P.length - 1];
    if (ln.kind === 'cart' || ln.kind === 'mini' || ln.kind === 'sigs') { P.push({ solo: ln.kind, ln, h: ln.kind === 'cart' ? c * 1.5 : ln.kind === 'mini' ? c * 1.9 : c * 2.7 }); continue; }
    if (ln.kind === 'down' && last && !last.solo) { last.lines.push(ln); continue; }
    const col = colOf(ln);
    if (last && !last.solo && last.col === col && last.lines[0].kind !== 'ref' && ln.kind !== 'ref' && !ln.sep) last.lines.push(ln);
    else P.push({ col, lines: [ln] });
  }
  let W = minW * PPM, H = 0;
  for (const p of P) {
    if (p.solo) { W = Math.max(W, p.solo === 'cart' ? refBox(null, p.ln.ref, 0, 0, c, 0, REFC(p.ln.ref)[1]) : c * 5.6); }
    else { for (const l of p.lines) W = Math.max(W, lineW(l, c, p.col) + padX * 2); p.h = p.lines.reduce((a, l) => a + (l.kind === 'down' ? c * 1.85 : PITCH), 0) + (p.lines.length > 1 ? PADY : c * 0.24); }
    p.y = H; H += p.h + GAP;
  }
  W = Math.ceil(W); H = Math.ceil(H - GAP);
  const cv = makeCanvas(W, H), ctx = cv.getContext('2d');
  for (const p of P) {
    const ym0 = p.y + p.h / 2;
    if (p.solo === 'cart') { const [bg, fg] = REFC(p.ln.ref), w = refBox(null, p.ln.ref, 0, 0, c, 0, fg); refBox(ctx, p.ln.ref, (W - w) / 2, ym0, c, bg, fg); continue; }
    if (p.solo === 'mini') { const mw = c * 5.6, mx = (W - mw) / 2; ctx.fillStyle = '#17191b'; ctx.fillRect(mx, p.y, mw, p.h); ctx.fillStyle = '#0a0b0c'; ctx.fillRect(mx + 7, p.y + 7, mw - 14, p.h - 14); continue; } // écran de fermeture (éteint)
    const [bg, fg] = PLATE[p.solo ? 'white' : p.col], lw = p.col === 'blue' || p.col === 'green' ? 3.2 : 4;
    ctx.fillStyle = bg; rrect(ctx, 0, p.y, W, p.h, 5); ctx.fill();
    ctx.strokeStyle = fg; ctx.lineWidth = lw; rrect(ctx, lw / 2 + 1, p.y + lw / 2 + 1, W - lw - 2, p.h - lw - 2, 4); ctx.stroke();
    if (p.solo === 'sigs') { ctx.fillStyle = '#121416'; for (const k of [0.27, 0.73]) { rrect(ctx, W * k - c * 0.95, p.y + c * 0.4, c * 1.9, c * 1.9, 5); ctx.fill(); } continue; }
    let y = p.y + (p.h - p.lines.reduce((a, l) => a + (l.kind === 'down' ? c * 1.85 : PITCH), 0)) / 2;
    const solo = p.lines.length === 1;
    for (const ln of p.lines) {
      const lh = ln.kind === 'down' ? c * 1.85 : PITCH, ym = y + lh / 2; y += lh;
      let x = padX;
      if (ln.kind === 'ref') {
        if (ln.ref) { const [b2, f2] = REFC(ln.ref); refBox(ctx, ln.ref, c * 0.28, ym, c, b2, f2); }
        let xr = W - padX * 0.9;
        if (ln.arrow) { wingArrow(ctx, xr - c * 0.72, ym, c * 1.5, -Math.PI / 4, fg); xr -= c * 1.9; }
        if (ln.dist) drawSignText(ctx, ln.dist, xr, ym, c, fg, 'right', L2, 0, { raw: true, italic: true });
      } else if (ln.kind === 'down') {
        const n = ln.n || 1;
        for (let k = 0; k < n; k++) wingArrow(ctx, n === 1 ? W / 2 : c * 1.3 + (W - c * 2.6) * k / (n - 1), ym, c * 1.6, 0, fg);
        if (ln.dist) drawSignText(ctx, ln.dist, W / 2, ym, c, fg, 'center', L2, 0, { raw: true, italic: true });
      } else if (ln.kind === 'vers') drawVers(ctx, ln, solo ? (W - versW(ln, c)) / 2 : x, ym, c, fg);
      else {
        const st = p.col === 'white' ? L1 : L2, lwid = lineW(ln, c, p.col);
        if (p.col === 'white' && solo && ln.kind === 'porte') x = Math.max(padX, (W - lwid) / 2);
        if (ln.ban) { // interdiction aux poids lourds devant le nom de la porte
          const r = c * 0.86, cx = x + r; ctx.fillStyle = '#f6f7f4'; ctx.beginPath(); ctx.arc(cx, ym, r, 0, 7); ctx.fill(); ctx.strokeStyle = '#c4202b'; ctx.lineWidth = c * 0.24; ctx.beginPath(); ctx.arc(cx, ym, r - c * 0.12, 0, 7); ctx.stroke();
          ctx.fillStyle = '#1b1c1d'; ctx.fillRect(cx - r * 0.56, ym - r * 0.36, r * 0.72, r * 0.54); ctx.fillRect(cx + r * 0.2, ym - r * 0.16, r * 0.34, r * 0.34); for (const k of [-0.36, 0.02, 0.38]) { ctx.beginPath(); ctx.arc(cx + r * k, ym + r * 0.26, r * 0.13, 0, 7); ctx.fill(); }
          x += c * 2.5;
        }
        // « A 5 », « A 10 » : cartouche au trait sur fond bleu ; bleu plein à trait blanc sur fond vert
        if (ln.ref) x += refBox(ctx, ln.ref, x, ym, c, p.col === 'green' ? '#24499c' : null, '#f6f7f4', true) + c * 0.5;
        if (ln.plane) { planePicto(ctx, x, ym - c * 0.68, c * 1.36); x += c * 1.75; }
        drawRich(ctx, lineSegs(ln), x, ym, c, fg, 'left', st, W - x - padX * 0.6);
      }
    }
  }
  ctx.globalCompositeOperation = 'source-atop'; weather(ctx, W, H, 0.6); ctx.globalCompositeOperation = 'source-over';
  const out = finish(THREE, cv, key, { shaped: P.length > 1 });
  out.tex.shaped = out.shaped;   // dos découpé plaque par plaque
  return out;
}

// conversion des destinations OSM en plaques réelles
const abbrev = (t) => t.replace(/Charles de Gaulle/i, 'Ch. de Gaulle').replace(/^Saint-/i, 'St-');
export function exitLines(dests, dist) {
  const lines = [];
  const white = dests.filter((d) => d[1] === 'white');
  // cartouche D/N : porte d'abord, sinon itinéraire principal vert (ex. « D910 BOULOGNE »)
  const ref = (white.find((d) => d[2] && /^[DN]/.test(d[2])) || dests.find((d) => d[1] === 'green' && d[2] && /^[DN]/.test(d[2])) || [])[2] || null;
  if (dist || ref) lines.push({ kind: 'ref', ref, dist: dist || null });
  const seen = new Set();
  for (const [, color, r] of dests) if (color === 'blue' && r && /^A/.test(r) && !seen.has(r)) { seen.add(r); lines.push({ kind: 'vers', ref: r }); }
  // v17 : pôles autoroutiers en toutes lettres sur fond bleu (« ROUEN », « LYON-ÉVRY »…), 2 au plus
  let nb = 0;
  for (const [t, color] of dests) {
    if (color !== 'blue' || nb >= 2 || /Orly|Charles de Gaulle|Roissy/i.test(t)) continue;
    lines.push({ kind: 'blue', text: abbrev(t).toUpperCase().replace(' - ', '-') }); nb++;
  }
  for (const [t, color] of dests) {
    if (/Orly|Charles de Gaulle|Roissy/i.test(t)) { const nm = /Orly/i.test(t) ? 'ORLY' : 'CH. DE GAULLE'; if (!lines.some((l) => l.text === nm)) lines.push({ kind: 'green', text: nm, plane: true }); }
    else if (color === 'green') lines.push({ kind: 'green', text: abbrev(t).toUpperCase().replace(' - ', '-') });
  }
  for (const [t, color] of dests) if (color === 'white') lines.push({ kind: 'porte', name: abbrev(t) });
  return lines;
}

// --- Limitation de vitesse (B14) -------------------------------------
export function speedLimitTexture(THREE, kmh = 50) {
  const key = `limit:${kmh}`;
  if (texCache.has(key)) return texCache.get(key);
  const S = 256, cv = makeCanvas(S, S), ctx = cv.getContext('2d');
  ctx.fillStyle = '#c8102e';
  ctx.beginPath(); ctx.arc(S / 2, S / 2, S / 2 - 2, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#f6f7f4';
  ctx.beginPath(); ctx.arc(S / 2, S / 2, S * 0.36, 0, Math.PI * 2); ctx.fill();
  text(ctx, String(kmh), S / 2 - 2, S / 2, S * 0.5, '#111', 'center', 600);
  weather(ctx, S, S, 0.4);
  return finish(THREE, cv, key, { round: true });
}

// --- Annonce de radar automatique (modèle 2017) -------------------
// bordure jaune ; bandeau gris avec la vitesse limite ; pictogrammes noirs
// (voiture, moto, ondes radar) sur fond blanc
export function radarTexture(THREE, kmh = 50) { // v52 : annonce actuelle — 50 rond au-dessus d'un panneau blanc à cadre gris (ondes, voiture, moto)
  const key = 'radar:' + kmh;
  if (texCache.has(key)) return texCache.get(key);
  const W = 288, H = 560, cv = makeCanvas(W, H), ctx = cv.getContext('2d'), k = '#17191b';
  ctx.drawImage(speedLimitTexture(THREE, kmh).tex.image, W / 2 - 96, 0, 192, 192);
  ctx.fillStyle = '#4b5055'; rrect(ctx, 0, 200, W, 360, 10); ctx.fill();
  ctx.fillStyle = '#f4f5f2'; rrect(ctx, 14, 240, W - 28, 270, 6); ctx.fill();
  textSys(ctx, 'POUR VOTRE SÉCURITÉ', W / 2, 221, 21, '#f4f5f2', 'center', 700); textSys(ctx, 'CONTRÔLES AUTOMATIQUES', W / 2, 535, 18, '#f4f5f2', 'center', 700);
  ctx.strokeStyle = k; ctx.lineWidth = 11; ctx.lineCap = 'round';
  for (const r of [26, 54, 82]) { ctx.beginPath(); ctx.arc(34, 375, r, -0.72, 0.72); ctx.stroke(); }
  // voiture de face
  ctx.fillStyle = k; ctx.beginPath(); ctx.moveTo(158, 372); ctx.lineTo(174, 334); ctx.lineTo(236, 334); ctx.lineTo(252, 372); ctx.lineTo(262, 384); ctx.lineTo(262, 424); ctx.lineTo(148, 424); ctx.lineTo(148, 384); ctx.closePath(); ctx.fill(); ctx.fillRect(154, 420, 20, 22); ctx.fillRect(236, 420, 20, 22);
  ctx.fillStyle = '#f4f5f2'; ctx.beginPath(); ctx.moveTo(173, 368); ctx.lineTo(183, 344); ctx.lineTo(227, 344); ctx.lineTo(237, 368); ctx.closePath(); ctx.fill(); for (const x of [166, 244]) { ctx.beginPath(); ctx.arc(x, 396, 8, 0, 7); ctx.fill(); }
  // moto
  ctx.strokeStyle = k; ctx.lineWidth = 7; for (const x of [176, 236]) { ctx.beginPath(); ctx.arc(x, 308, 14, 0, 7); ctx.stroke(); } ctx.beginPath(); ctx.moveTo(176, 308); ctx.lineTo(196, 288); ctx.lineTo(222, 288); ctx.lineTo(236, 308); ctx.moveTo(204, 286); ctx.lineTo(212, 266); ctx.stroke(); ctx.fillStyle = k; ctx.beginPath(); ctx.arc(216, 256, 9, 0, 7); ctx.fill();
  const out = finish(THREE, cv, key, { shaped: true }); out.tex.shaped = true; return out;
}
// v52 : face avant de la cabine radar du terre-plein : deux colonnes de bandes obliques jaunes et noires, vitres sombres
export function radarFaceTexture(THREE) {
  const key = 'radface'; if (texCache.has(key)) return texCache.get(key);
  const W = 128, H = 400, cv = makeCanvas(W, H), c = cv.getContext('2d');
  c.fillStyle = '#a9adae'; c.fillRect(0, 0, W, H); c.fillStyle = '#8d9293'; c.fillRect(0, 236, W, 5);
  for (const [x, d] of [[8, 1], [86, -1]]) { c.save(); c.beginPath(); c.rect(x, 14, 34, 214); c.clip(); c.fillStyle = '#17181a'; c.fillRect(x, 14, 34, 214); c.strokeStyle = '#f2a516'; c.lineWidth = 15; for (let y = -10; y < 270; y += 34) { c.beginPath(); c.moveTo(x - 6, y - 17 * d); c.lineTo(x + 40, y + 17 * d); c.stroke(); } c.restore(); }
  c.fillStyle = '#131517'; for (const [y, h] of [[24, 58], [92, 62], [164, 48]]) { rrect(c, 46, y, 36, h, 4); c.fill(); } c.fillStyle = '#3a4650'; c.fillRect(51, 100, 26, 20);
  c.fillStyle = '#d4d7d6'; c.fillRect(20, 262, 34, 22); weather(c, W, H, 1); return finish(THREE, cv, key);
}
// v52 : station-service + parking (pictogrammes bleus sur les poteaux des portiques)
export function svcTexture(THREE, dist = '') {
  const key = 'svc:' + dist; if (texCache.has(key)) return texCache.get(key);
  const S = 160, H = S * 2 + 8 + (dist ? 72 : 0), cv = makeCanvas(S, H), c = cv.getContext('2d');
  for (const y of [0, S + 4]) { c.fillStyle = '#1c4aa6'; rrect(c, 0, y, S, S, 8); c.fill(); c.strokeStyle = '#f4f5f2'; c.lineWidth = 4; rrect(c, 5, y + 5, S - 10, S - 10, 6); c.stroke(); }
  c.fillStyle = '#f4f5f2'; rrect(c, 26, 26, S - 52, S - 52, 4); c.fill(); pumpPicto(c, 38, 34, 88, '#111');
  drawSignText(c, 'P', S / 2 + 2, S + 4 + S / 2, 92, '#f4f5f2', 'center', L1);
  if (dist) { const y = S * 2 + 10; c.fillStyle = '#f4f5f2'; rrect(c, 0, y, S, 60, 6); c.fill(); c.strokeStyle = '#1b1b1b'; c.lineWidth = 3; rrect(c, 3, y + 3, S - 6, 54, 5); c.stroke(); if (dist === '→') wingArrow(c, S / 2, y + 30, 50, -Math.PI / 4, '#1b1b1b'); else drawSignText(c, dist, S / 2, y + 30, 26, '#1b1b1b', 'center', L2, S - 20, { raw: true, italic: true }); }
  weather(c, S, H, .4); return finish(THREE, cv, key);
}
// --- Voie réservée covoiturage (losange) -------------------------------
// v52 : écran portrait sur mât de terre-plein (losange blanc, flèche vers la voie de gauche, porte et temps en ambre)
export function hovTexture(THREE, dest = '', mn = 0, limit = false) {
  const key = `hov:${dest}${mn}${limit}`;
  if (texCache.has(key)) return texCache.get(key);
  const W = 256, H = 400, cv = makeCanvas(W, H), ctx = cv.getContext('2d');
  ctx.fillStyle = '#2b2e31'; ctx.fillRect(0, 0, W, H); ctx.fillStyle = '#0b0c0e'; ctx.fillRect(8, 8, W - 16, H - 16);
  ctx.lineJoin = 'miter';
  const path = (p, w, col) => { ctx.strokeStyle = col; ctx.lineWidth = w; ctx.beginPath(); p.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y))); ctx.closePath(); ctx.stroke(); };
  if (limit) { ctx.strokeStyle = '#ff3524'; ctx.lineWidth = 20; ctx.beginPath(); ctx.arc(W / 2, 150, 92, 0, 7); ctx.stroke(); drawSignText(ctx, '50', W / 2, 150, 80, '#f4f8ff', 'center', L2); }
  else {
    path([[24, 22], [232, 22], [232, 218], [24, 218]], 7, '#f2f6ff'); path([[128, 40], [172, 120], [128, 200], [84, 120]], 11, '#f2f6ff');
    ctx.strokeStyle = '#f2f6ff'; ctx.lineWidth = 9; ctx.beginPath(); ctx.moveTo(152, 238); ctx.lineTo(106, 284); ctx.moveTo(104, 250); ctx.lineTo(104, 286); ctx.lineTo(142, 286); ctx.stroke();
  }
  const row = (s, y) => { const px = Math.min(3.9, (W - 24) / (s.length * 6)); let x = W / 2 - s.length * 3 * px + px / 2; for (const ch of s) { const R = rowsOf(ch); if (R) R.forEach((v, r) => { for (let k = 0; k < 5; k++) if ((v >> (4 - k)) & 1) { ctx.fillStyle = '#ff7a1c'; ctx.beginPath(); ctx.arc(x + k * px, y + r * px, px * 0.52, 0, 7); ctx.fill(); } }); x += 6 * px; } };
  if (dest) { row('P.' + dest, 314); row(mn + 'MN', 352); }
  const out = finish(THREE, cv, key); out.tex.led = true; return out;
}
// v52 : grand panneau d'information de la voie réservée (terre-plein)
export function hovInfoTexture(THREE) {
  const key = 'hovinfo'; if (texCache.has(key)) return texCache.get(key);
  const W = 256, H = 440, cv = makeCanvas(W, H), c = cv.getContext('2d'), k = '#17191b';
  c.fillStyle = '#e58a2a'; c.fillRect(0, 0, W, H); c.fillStyle = '#4b5055'; c.fillRect(7, 7, W - 14, 96); c.fillStyle = '#f4f5f2'; c.fillRect(7, 108, W - 14, H - 115);
  textSys(c, 'VOIE DE GAUCHE', W / 2, 38, 27, '#f4f5f2', 'center', 700); textSys(c, 'RÉSERVÉE', W / 2, 74, 27, '#f4f5f2', 'center', 700);
  c.fillStyle = k; c.beginPath(); c.moveTo(26, 176); c.lineTo(38, 144); c.lineTo(90, 144); c.lineTo(102, 176); c.lineTo(108, 186); c.lineTo(108, 216); c.lineTo(20, 216); c.lineTo(20, 186); c.closePath(); c.fill(); c.fillRect(24, 214, 16, 16); c.fillRect(88, 214, 16, 16); c.fillStyle = '#f4f5f2'; c.fillRect(42, 152, 44, 20);
  textSys(c, '2 et +', 64, 256, 30, k, 'center', 700); textSys(c, 'TAXIS', 64, 312, 32, k, 'center', 700); textSys(c, 'BUS', 64, 354, 32, k, 'center', 700);
  c.fillStyle = k; c.fillRect(134, 126, 104, 130); c.fillRect(134, 270, 104, 100); c.strokeStyle = '#f4f5f2'; c.lineWidth = 9; c.beginPath(); c.moveTo(186, 140); c.lineTo(212, 191); c.lineTo(186, 242); c.lineTo(160, 191); c.closePath(); c.stroke();
  c.beginPath(); c.moveTo(214, 292); c.lineTo(162, 344); c.moveTo(160, 306); c.lineTo(160, 346); c.lineTo(202, 346); c.stroke(); textSys(c, 'ACCÈS CMI', W / 2, 404, 30, k, 'center', 700);
  return finish(THREE, cv, key);
}

// --- Borne d'appel d'urgence : panneau SOS -------------------------------
export function sosTexture(THREE) {
  const key = 'sos';
  if (texCache.has(key)) return texCache.get(key);
  const W = 192, H = 256, cv = makeCanvas(W, H), ctx = cv.getContext('2d');
  ctx.fillStyle = '#1d4f9c'; rrect(ctx, 0, 0, W, H, 14); ctx.fill();
  ctx.fillStyle = '#f6f7f4'; rrect(ctx, 22, 22, W - 44, 150, 8); ctx.fill();
  // combiné téléphonique
  ctx.fillStyle = '#111';
  ctx.beginPath(); ctx.ellipse(W / 2, 97, 46, 20, -0.0, Math.PI, 0); ctx.fill();
  ctx.fillRect(W / 2 - 50, 92, 26, 30); ctx.fillRect(W / 2 + 24, 92, 26, 30);
  text(ctx, 'SOS', W / 2, 212, 54, '#f6f7f4', 'center', 600);
  return finish(THREE, cv, key);
}

// --- Plaque PR (point repère, soulignée rouge = sens intérieur) -----------
export function prPlateTexture(THREE, km) {
  const key = `pr:${km}`;
  if (texCache.has(key)) return texCache.get(key);
  const W = 128, H = 160, cv = makeCanvas(W, H), ctx = cv.getContext('2d');
  ctx.fillStyle = '#f6f7f4'; rrect(ctx, 0, 0, W, H, 10); ctx.fill();
  ctx.strokeStyle = '#111'; ctx.lineWidth = 5; rrect(ctx, 5, 5, W - 10, H - 10, 8); ctx.stroke();
  text(ctx, String(km), W / 2, 62, 48, '#111', 'center', 600);
  ctx.fillStyle = '#c8102e'; ctx.fillRect(18, 108, W - 36, 16);
  text(ctx, 'BP', W / 2, 140, 22, '#111', 'center', 600);
  return finish(THREE, cv, key);
}

// --- Hauteur limitée (entrées de couverture) ---------------------------
export function heightLimitTexture(THREE, h = '4,50 m') {
  const key = `hlim:${h}`;
  if (texCache.has(key)) return texCache.get(key);
  const S = 256, cv = makeCanvas(S, S), ctx = cv.getContext('2d');
  ctx.fillStyle = '#c8102e'; ctx.beginPath(); ctx.arc(S / 2, S / 2, S / 2 - 2, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#f6f7f4'; ctx.beginPath(); ctx.arc(S / 2, S / 2, S * 0.36, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#111';
  for (const dir of [-1, 1]) {
    ctx.beginPath(); ctx.moveTo(S / 2 - 22, S / 2 + dir * 60); ctx.lineTo(S / 2 + 22, S / 2 + dir * 60); ctx.lineTo(S / 2, S / 2 + dir * 38); ctx.fill();
  }
  text(ctx, h, S / 2, S / 2, 46, '#111', 'center', 600);
  return finish(THREE, cv, key, { round: true });
}

// --- Plaque de nom de couverture / tunnel (fond blanc) -------------------
export function namePlateTexture(THREE, name) {
  const key = `plate:${name}`;
  if (texCache.has(key)) return texCache.get(key);
  const px = 56;
  const meas = makeCanvas(4, 4).getContext('2d');
  const W = textW(meas, name, px, 600) + px * 1.4, H = px * 1.7;
  const cv = makeCanvas(W, H), ctx = cv.getContext('2d');
  ctx.fillStyle = '#f6f7f4'; rrect(ctx, 0, 0, W, H, 10); ctx.fill();
  ctx.strokeStyle = '#111'; ctx.lineWidth = 5; rrect(ctx, 6, 6, W - 12, H - 12, 8); ctx.stroke();
  text(ctx, name, W / 2, H / 2, px, '#111', 'center', 600);
  weather(ctx, W, H, 0.5);
  return finish(THREE, cv, key);
}

// --- Balise de musoir (divergent) : chevrons jaune/noir -------------------
export function goreTexture(THREE) {
  const key = 'gore';
  if (texCache.has(key)) return texCache.get(key);
  const W = 256, H = 128, cv = makeCanvas(W, H), ctx = cv.getContext('2d');
  ctx.fillStyle = '#f5c400'; ctx.fillRect(0, 0, W, H);
  ctx.fillStyle = '#111';
  for (let x = -H; x < W + H; x += 64) {
    ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x + 32, 0); ctx.lineTo(x + 32 + H * 0.5, H / 2); ctx.lineTo(x + 32, H); ctx.lineTo(x, H); ctx.lineTo(x + H * 0.5, H / 2); ctx.fill();
  }
  return finish(THREE, cv, key);
}

// ============================================================
// PMV — panneau à messages variables (LED ambre, matrice de points)
// ============================================================
// ============================================================
// v52 : écrans à messages variables — matrice 5×7 ambre, 18 caractères par ligne, 2 lignes,
// caisson sombre (graphie relevée : « P.BERCY:    6MN », « A4->A86 :   6MN », « BOUCHON A 400M »)
// ============================================================
const F57 = {
  A: '0E11111F111111', B: '1E11111E11111E', C: '0E11101010110E', D: '1E11111111111E', E: '1F10101E10101F', F: '1F10101E101010', G: '0E11101713110F',
  H: '1111111F111111', I: '0E04040404040E', J: '0702020202120C', K: '11121418141211', L: '1010101010101F', M: '111B1515111111', N: '11191513111111', O: '0E11111111110E',
  P: '1E11111E101010', Q: '0E11111115120D', R: '1E11111E141211', S: '0F10100E01011E', T: '1F040404040404', U: '1111111111110E', V: '11111111110A04', W: '11111115151B11',
  X: '11110A040A1111', Y: '11110A04040404', Z: '1F01020408101F', 0: '0E11131519110E', 1: '040C040404040E', 2: '0E11010204081F', 3: '1F02040201110E', 4: '02060A121F0202',
  5: '1F101E0101110E', 6: '0608101E11110E', 7: '1F010204080808', 8: '0E11110E11110E', 9: '0E11110F01020C', '.': '00000000000C0C', ':': '000C0C000C0C00', '-': '0000001F000000',
  '>': '08040201020408', '/': '00010204081000', "'": '0C040800000000', '+': '0004041F040400',
};
const rowsOf = (ch) => { const h = F57[ch]; return h ? [0, 1, 2, 3, 4, 5, 6].map((i) => parseInt(h.substr(i * 2, 2), 16)) : null; };
export class VMSPanel {
  // opts.slim : bandeau sous couverture ; opts.big : écran à pictogramme (éteint hors incident) ; opts.duo : temps en rouge
  constructor(THREE, opts = {}) {
    this.o = opts; this.cols = 18;
    const px = (this.px = opts.big ? 6 : 8), txt = 18 * 6 * px;
    this.pic = opts.big ? 200 : 0;
    this.cv = makeCanvas(txt + 40 + this.pic, opts.slim ? 168 : opts.big ? 232 : 280);
    this.ctx = this.cv.getContext('2d');
    this.tex = new THREE.CanvasTexture(this.cv);
    this.tex.colorSpace = THREE.SRGBColorSpace; this.tex.anisotropy = 8; this.tex.led = true;
    this.last = null;
    this.setText([]);
  }
  setText(lines, sym = false) {
    const key = lines.join('|') + sym;
    if (key === this.last) return;
    this.last = key;
    const { ctx, cv, px, pic } = this, W = cv.width, H = cv.height;
    ctx.fillStyle = '#25282b'; ctx.fillRect(0, 0, W, H);
    ctx.fillStyle = '#08090a'; ctx.fillRect(8, 8, W - 16, H - 16);
    if (pic) { ctx.fillStyle = '#25282b'; ctx.fillRect(pic + 2, 8, 5, H - 16); }
    const lh = px * 7, gap = px * 3.2, y0 = (H - lh * 2 - gap) / 2, x0 = pic + 20 + px / 2;
    const dot = (x, y, r, c) => { ctx.fillStyle = c; ctx.beginPath(); ctx.arc(x, y, r, 0, 6.3); ctx.fill(); };
    for (let l = 0; l < 2; l++) for (let c = 0; c < 18; c++) {
      const s = String(lines[l] || '').toUpperCase(), ch = s[c], R = ch && ch !== ' ' ? rowsOf(ch) : null;
      const lit = this.o.duo ? (c > 10 ? '#ff4a24' : '#ffd21f') : '#ff9a1f';
      for (let r = 0; r < 7; r++) for (let k = 0; k < 5; k++) {
        const on = R && (R[r] >> (4 - k)) & 1, x = x0 + (c * 6 + k) * px, y = y0 + l * (lh + gap) + (r + 0.5) * px;
        if (on) { dot(x, y, px * 0.62, 'rgba(255,120,20,.28)'); dot(x, y, px * 0.44, lit); } else dot(x, y, px * 0.24, '#191a1a');
      }
    }
    if (pic) { // carré à pictogramme : triangle de danger allumé pendant un incident
      const n = 26, q = (pic - 24) / n;
      for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
        const u = i - 12.5, a = Math.abs(u) * 1.75 + 3, on = sym && ((j >= a && j <= a + 4.4 && j < 24) || (j > 20.6 && j < 24 && j >= a) || (Math.abs(u) < 1.1 && ((j > 9.5 && j < 16) || (j > 17 && j < 19.2))));
        dot(16 + (i + 0.5) * q, (H - pic + 24) / 2 + (j + 0.5) * q, q * (on ? 0.42 : 0.2), on ? (Math.abs(u) < 1.1 && j < 19.5 && j > 9 ? '#f4f6f4' : '#ff3a24') : '#191a1a');
      }
    }
    this.tex.needsUpdate = true;
  }
}

// --- Panneau chantier temporaire (jaune) ------------------------------
export function worksPanelTexture(THREE, label = 'TRAVAUX') {
  const key = `works:${label}`;
  if (texCache.has(key)) return texCache.get(key).tex;
  const cv = makeCanvas(512, 160);
  const ctx = cv.getContext('2d');
  ctx.fillStyle = '#f5c400';
  rrect(ctx, 0, 0, 512, 160, 12); ctx.fill();
  ctx.strokeStyle = '#111'; ctx.lineWidth = 8;
  rrect(ctx, 8, 8, 496, 144, 8); ctx.stroke();
  text(ctx, label, 256, 84, 66, '#111', 'center', 600);
  return finish(THREE, cv, key).tex;
}

// ============================================================
// v17 — signalisation complémentaire relevée sur le tour complet
// ============================================================

// --- B6d : arrêt et stationnement interdits (+ panonceau « RAPPEL ») ---
export function noStoppingTexture(THREE, rappel = true) {
  const key = 'b6d:' + rappel;
  if (texCache.has(key)) return texCache.get(key);
  const S = 256, H = rappel ? S + 88 : S, cv = makeCanvas(S, H), ctx = cv.getContext('2d');
  ctx.fillStyle = '#c8102e'; ctx.beginPath(); ctx.arc(S / 2, S / 2, S / 2 - 2, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#1d4f9c'; ctx.beginPath(); ctx.arc(S / 2, S / 2, S * 0.38, 0, Math.PI * 2); ctx.fill();
  ctx.save(); ctx.beginPath(); ctx.arc(S / 2, S / 2, S * 0.38, 0, Math.PI * 2); ctx.clip();
  ctx.strokeStyle = '#c8102e'; ctx.lineWidth = S * 0.1;
  ctx.beginPath(); ctx.moveTo(S * 0.12, S * 0.12); ctx.lineTo(S * 0.88, S * 0.88); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(S * 0.88, S * 0.12); ctx.lineTo(S * 0.12, S * 0.88); ctx.stroke();
  ctx.restore();
  if (rappel) {
    ctx.fillStyle = '#f6f7f4'; rrect(ctx, 18, S + 8, S - 36, 74, 8); ctx.fill();
    ctx.strokeStyle = '#111'; ctx.lineWidth = 4; rrect(ctx, 24, S + 14, S - 48, 62, 6); ctx.stroke();
    text(ctx, 'RAPPEL', S / 2, S + 46, 46, '#111', 'center', 600);
  }
  weather(ctx, S, H, 0.4);
  return finish(THREE, cv, key, { shaped: true });
}

// v21 : dos d'un panneau découpé (rond, panonceau…) : même silhouette, tôle grise.
// Évite le « carré noir » d'une plaque rectangulaire derrière un panneau rond.
export function signBackTexture(THREE, front) {
  const src = front.tex ? front.tex : front;
  const key = 'back:' + src.uuid;
  if (texCache.has(key)) return texCache.get(key);
  const img = src.image;
  const cv = makeCanvas(img.width, img.height), ctx = cv.getContext('2d');
  ctx.drawImage(img, 0, 0);
  ctx.globalCompositeOperation = 'source-in';
  ctx.fillStyle = '#7d8288';
  ctx.fillRect(0, 0, cv.width, cv.height);
  ctx.globalCompositeOperation = 'source-over';
  ctx.strokeStyle = 'rgba(40,44,48,0.5)'; ctx.lineWidth = 6;
  ctx.beginPath(); ctx.moveTo(cv.width * 0.5, cv.height * 0.1); ctx.lineTo(cv.width * 0.5, cv.height * 0.9); ctx.stroke(); // rail de fixation
  return finish(THREE, cv, key, { shaped: true });
}

// pictogramme pompe à carburant (blanc)
function pumpPicto(ctx, x, y, s, col = '#f6f7f4') {
  const u = s / 10;
  ctx.fillStyle = col;
  ctx.fillRect(x + 2 * u, y + 1.2 * u, 4.2 * u, 7.6 * u);          // corps
  ctx.fillRect(x + 1.4 * u, y + 8.4 * u, 5.4 * u, 0.9 * u);        // socle
  ctx.fillStyle = '#1d4f9c'; ctx.fillRect(x + 2.7 * u, y + 2 * u, 2.8 * u, 2 * u); // cadran
  ctx.strokeStyle = col; ctx.lineWidth = 0.6 * u; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(x + 6.2 * u, y + 2.6 * u); ctx.lineTo(x + 7.8 * u, y + 3.6 * u); ctx.lineTo(x + 7.8 * u, y + 7.2 * u);
  ctx.quadraticCurveTo(x + 7.8 * u, y + 8 * u, x + 7.1 * u, y + 7.6 * u); ctx.stroke();
  ctx.fillStyle = col; ctx.fillRect(x + 7.4 * u, y + 2.4 * u, 0.9 * u, 1.6 * u);
}

// --- CE15 : poste de distribution de carburant (+ distance) ---
export function fuelSignTexture(THREE, dist = '') {
  const key = 'fuel:' + dist;
  if (texCache.has(key)) return texCache.get(key);
  const S = 256, H = dist ? S + 92 : S, cv = makeCanvas(S, H), ctx = cv.getContext('2d');
  ctx.fillStyle = '#1d4f9c'; rrect(ctx, 0, 0, S, S, 16); ctx.fill();
  ctx.strokeStyle = '#f6f7f4'; ctx.lineWidth = 6; rrect(ctx, 9, 9, S - 18, S - 18, 10); ctx.stroke();
  ctx.fillStyle = '#f6f7f4'; rrect(ctx, 34, 34, S - 68, S - 68, 8); ctx.fill();
  pumpPicto(ctx, 50, 44, 160, '#111');
  if (dist) {
    ctx.fillStyle = '#f6f7f4'; rrect(ctx, 10, S + 10, S - 20, 76, 8); ctx.fill();
    ctx.strokeStyle = '#111'; ctx.lineWidth = 4; rrect(ctx, 16, S + 16, S - 32, 64, 6); ctx.stroke();
    drawSignText(ctx, dist, S / 2, S + 48, 34, '#111', 'center', L1, 0, { raw: true });
  }
  weather(ctx, S, H, 0.4);
  return finish(THREE, cv, key);
}

// --- panneau de pré-signalisation de l'aire de service (« Station-service ») ---
export function fuelPanelTexture(THREE, dist) {
  const key = 'fuelP:' + dist;
  if (texCache.has(key)) return texCache.get(key);
  const W = 520, H = 230, cv = makeCanvas(W, H), ctx = cv.getContext('2d');
  ctx.fillStyle = '#1d4f9c'; rrect(ctx, 0, 0, W, H, 14); ctx.fill();
  ctx.strokeStyle = '#f6f7f4'; ctx.lineWidth = 5; rrect(ctx, 8, 8, W - 16, H - 16, 10); ctx.stroke();
  ctx.fillStyle = '#f6f7f4'; rrect(ctx, 26, 30, 150, 150, 8); ctx.fill();
  pumpPicto(ctx, 36, 36, 136, '#111');
  drawSignText(ctx, 'STATION', 200, 70, 40, '#f6f7f4', 'left', L2);
  drawSignText(ctx, 'SERVICE', 200, 122, 40, '#f6f7f4', 'left', L2);
  drawSignText(ctx, dist, W - 28, 184, 34, '#f6f7f4', 'right', L2, 0, { raw: true, italic: true });
  weather(ctx, W, H, 0.4);
  return finish(THREE, cv, key);
}

// pictogrammes génériques des panneaux d'animation (pas de logo ni de personnage)
function leisurePicto(ctx, x, y, w, h, kind) {
  ctx.save(); ctx.translate(x, y);
  ctx.fillStyle = '#efe6d2'; rrect(ctx, 0, 0, w, h, 10); ctx.fill();
  ctx.strokeStyle = '#5a3b22'; ctx.fillStyle = '#5a3b22'; ctx.lineWidth = 5; ctx.lineCap = 'round';
  if (kind === 'coaster') { // montagnes russes stylisées
    ctx.beginPath(); ctx.moveTo(10, h - 18);
    ctx.bezierCurveTo(w * 0.2, h * 0.1, w * 0.35, h * 0.15, w * 0.45, h * 0.62);
    ctx.bezierCurveTo(w * 0.55, h * 0.9, w * 0.62, h * 0.2, w * 0.75, h * 0.25);
    ctx.bezierCurveTo(w * 0.88, h * 0.3, w * 0.9, h * 0.7, w - 10, h - 18); ctx.stroke();
    for (let k = 1; k < 8; k++) { const xx = (w * k) / 8; ctx.beginPath(); ctx.moveTo(xx, h - 14); ctx.lineTo(xx, h * (0.35 + 0.4 * Math.abs(Math.sin(k)))); ctx.stroke(); }
    ctx.fillRect(6, h - 16, w - 12, 6);
  } else { // grande roue
    const cx = w / 2, cy = h * 0.46, R = Math.min(w, h) * 0.34;
    ctx.beginPath(); ctx.arc(cx, cy, R, 0, Math.PI * 2); ctx.stroke();
    for (let k = 0; k < 10; k++) {
      const a = (k / 10) * Math.PI * 2;
      ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx + Math.cos(a) * R, cy + Math.sin(a) * R); ctx.stroke();
      ctx.fillRect(cx + Math.cos(a) * R - 6, cy + Math.sin(a) * R - 3, 12, 10);
    }
    ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx - R * 0.6, h - 8); ctx.moveTo(cx, cy); ctx.lineTo(cx + R * 0.6, h - 8); ctx.stroke();
  }
  ctx.restore();
}

// --- panneau d'animation touristique (fond marron, H33) ---
// lines : [texte principal, texte secondaire] ; bottom : { text, ref } cartouche de direction
export function touristTexture(THREE, title, sub, picto, bottom = null) {
  const key = 'tour:' + title + sub + picto + JSON.stringify(bottom);
  if (texCache.has(key)) return texCache.get(key);
  const W = 640, H = bottom ? 470 : 400, cv = makeCanvas(W, H), ctx = cv.getContext('2d');
  ctx.fillStyle = '#6b4426'; rrect(ctx, 0, 0, W, H, 16); ctx.fill();
  ctx.strokeStyle = '#f6f7f4'; ctx.lineWidth = 6; rrect(ctx, 10, 10, W - 20, H - 20, 10); ctx.stroke();
  leisurePicto(ctx, 34, 34, W - 68, 230, picto);
  drawSignText(ctx, title, W / 2, 304, 50, '#f6f7f4', 'center', L2);
  if (sub) drawSignText(ctx, sub, W / 2, 358, 34, '#f6f7f4', 'center', L2, 0, { raw: true });
  if (bottom) {
    ctx.fillStyle = '#1d4f9c'; rrect(ctx, 22, 392, W - 44, 60, 6); ctx.fill();
    if (bottom.ref) { ctx.fillStyle = '#c8102e'; rrect(ctx, 34, 400, 92, 44, 5); ctx.fill(); drawSignText(ctx, bottom.ref, 80, 422, 30, '#f6f7f4', 'center', L2); }
    drawSignText(ctx, bottom.text, W - 40, 422, 32, '#f6f7f4', 'right', L2, 0, { raw: true });
  }
  weather(ctx, W, H, 0.5);
  return finish(THREE, cv, key);
}

// --- niche de sécurité en tunnel : extincteur + téléphone (fond bleu) ---
export function nicheSignTexture(THREE) {
  const key = 'niche';
  if (texCache.has(key)) return texCache.get(key);
  const W = 160, H = 300, cv = makeCanvas(W, H), ctx = cv.getContext('2d');
  ctx.fillStyle = '#1d4f9c'; rrect(ctx, 0, 0, W, H, 12); ctx.fill();
  ctx.fillStyle = '#f6f7f4'; rrect(ctx, 14, 14, W - 28, 128, 8); ctx.fill(); rrect(ctx, 14, 156, W - 28, 128, 8); ctx.fill();
  // extincteur
  ctx.fillStyle = '#c8102e'; rrect(ctx, 60, 40, 40, 90, 12); ctx.fill(); ctx.fillRect(68, 28, 24, 14);
  ctx.strokeStyle = '#111'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(92, 34); ctx.lineTo(112, 52); ctx.stroke();
  // combiné
  ctx.fillStyle = '#111'; ctx.beginPath(); ctx.ellipse(80, 214, 42, 18, 0, Math.PI, 0); ctx.fill();
  ctx.fillRect(38, 210, 24, 26); ctx.fillRect(98, 210, 24, 26);
  return finish(THREE, cv, key);
}


// --- v28 : panneau de danger (triangle A) ------------------------------
export function dangerTexture(THREE, picto = 'x') {
  const key = 'danger:' + picto;
  if (texCache.has(key)) return texCache.get(key);
  const S = 256, cv = makeCanvas(S, S), ctx = cv.getContext('2d');
  ctx.clearRect(0, 0, S, S);
  const tri = (m) => { ctx.beginPath(); ctx.moveTo(S / 2, m); ctx.lineTo(S - m * 0.75, S - m * 0.9); ctx.lineTo(m * 0.75, S - m * 0.9); ctx.closePath(); };
  ctx.lineJoin = 'round';
  tri(14); ctx.fillStyle = '#f4f5f2'; ctx.fill(); ctx.strokeStyle = '#f4f5f2'; ctx.lineWidth = 14; ctx.stroke();
  tri(34); ctx.strokeStyle = '#c8102e'; ctx.lineWidth = 22; ctx.stroke();
  ctx.strokeStyle = '#111'; ctx.lineWidth = 14; ctx.lineCap = 'butt';
  if (picto === 'x') { ctx.beginPath(); ctx.moveTo(S * 0.4, S * 0.5); ctx.lineTo(S * 0.6, S * 0.76); ctx.moveTo(S * 0.6, S * 0.5); ctx.lineTo(S * 0.4, S * 0.76); ctx.stroke(); }
  else { ctx.fillStyle = '#111'; ctx.fillRect(S * 0.47, S * 0.42, S * 0.06, S * 0.24); ctx.fillRect(S * 0.47, S * 0.7, S * 0.06, S * 0.06); }
  return finish(THREE, cv, key, { transparent: true, shaped: true });
}

// --- v28 : plaquette « poste d'appel d'urgence à … m » fixée sur un mât ----
export function sosDistTexture(THREE, dist = '200 m') {
  const key = 'sosdist:' + dist;
  if (texCache.has(key)) return texCache.get(key);
  const W = 256, H = 112, cv = makeCanvas(W, H), ctx = cv.getContext('2d');
  ctx.fillStyle = '#f4f5f2'; rrect(ctx, 0, 0, W, H, 10); ctx.fill();
  ctx.strokeStyle = '#111'; ctx.lineWidth = 5; rrect(ctx, 4, 4, W - 8, H - 8, 8); ctx.stroke();
  ctx.fillStyle = '#e8701a'; ctx.fillRect(18, 22, 62, 68);
  textSys(ctx, 'SOS', 49, 58, 26, '#fff', 'center', 700);
  textSys(ctx, dist, 164, 58, 38, '#111', 'center', 700);
  return finish(THREE, cv, key);
}

// --- v28 : panneau à texte noir sur fond blanc (« ALLUMEZ VOS CODES ») ----
export function textPanelTexture(THREE, lines) {
  const key = 'txt:' + lines.join('|');
  if (texCache.has(key)) return texCache.get(key);
  const px = 56, W = Math.ceil(Math.max(...lines.map((l) => l.length)) * px * 0.62 + px * 1.2), H = Math.ceil(lines.length * px * 1.5 + px * 0.6);
  const cv = makeCanvas(W, H), ctx = cv.getContext('2d');
  ctx.fillStyle = '#f4f5f2'; rrect(ctx, 0, 0, W, H, 10); ctx.fill();
  ctx.strokeStyle = '#111'; ctx.lineWidth = 5; rrect(ctx, 5, 5, W - 10, H - 10, 8); ctx.stroke();
  lines.forEach((l, i) => text(ctx, l, W / 2, px * 1.05 + i * px * 1.5, px, '#111', 'center', 600));
  weather(ctx, W, H, 0.6);
  return finish(THREE, cv, key);
}
// --- v34 : itinéraire de déviation « E » (pastille orange, flèche bleue) ----
export function deviationTexture(THREE) {
  const key = 'devE'; if (texCache.has(key)) return texCache.get(key);
  const W = 128, H = 256, cv = makeCanvas(W, H), c = cv.getContext('2d');
  c.fillStyle = '#f1f2ef'; rrect(c, 0, 0, W, 192, 8); c.fill(); rrect(c, 24, 196, 80, 60, 6); c.fill();
  c.fillStyle = '#1b1c1e'; c.fillRect(38, 14, 52, 52); c.fillStyle = '#ea6a2a'; c.fillRect(45, 21, 38, 38);
  c.fillStyle = '#2f78c4'; c.beginPath(); c.arc(64, 130, 48, 0, 7); c.fill(); c.strokeStyle = '#fff'; c.lineWidth = 11; c.beginPath(); c.arc(74, 142, 26, Math.PI, 4.6); c.stroke(); c.fillStyle = '#fff'; c.beginPath(); c.moveTo(70, 94); c.lineTo(98, 116); c.lineTo(70, 138); c.fill();
  text(c, 'E', 64, 226, 54, '#16181a', 'center', 700); return finish(THREE, cv, key);
}
// --- v34 : enseigne peinte sur une façade carrelée blanche (hôpital Robert-Debré) ----
export function interFilesTexture(THREE) {   // v35 : « inter-files interdit » (panneau gris) et panonceau d'étendue orange
  const key = 'interf'; if (texCache.has(key)) return texCache.get(key);
  const W = 192, H = 256, cv = makeCanvas(W, H), c = cv.getContext('2d');
  c.fillStyle = '#c9ccc9'; rrect(c, 0, 0, W, 208, 8); c.fill(); c.strokeStyle = '#2b2e31'; c.lineWidth = 4; rrect(c, 5, 5, W - 10, 198, 6); c.stroke();
  c.fillStyle = '#24272a'; for (const x of [40, 152]) for (let k = 0; k < 4; k++) { const s = .7 + k * .14, y = 24 + k * 30; rrect(c, x - 17 * s, y, 34 * s, 20 * s, 5); c.fill(); }
  c.strokeStyle = '#eef0ee'; c.lineWidth = 4; for (const x of [72, 120]) { c.setLineDash([12, 9]); c.beginPath(); c.moveTo(x, 16); c.lineTo(x + (x < 96 ? -10 : 10), 146); c.stroke(); } c.setLineDash([]);
  c.fillStyle = '#c0392b'; for (let k = 0; k < 3; k++) { c.beginPath(); c.arc(96, 40 + k * 42, 9 + k * 2, 0, 7); c.fill(); }
  text(c, 'INTER-FILES', 96, 168, 25, '#24272a', 'center', 700); text(c, 'INTERDIT', 96, 192, 25, '#24272a', 'center', 700);
  c.fillStyle = '#e79a2c'; rrect(c, 8, 214, W - 16, 40, 4); c.fill(); text(c, '↑ 500 m ↑', 96, 235, 30, '#1c1d1f', 'center', 700); return finish(THREE, cv, key);
}
export function enseigneTexture(THREE, lines, dark) {
  if (dark) { const key = 'ensd:' + lines[0]; if (texCache.has(key)) return texCache.get(key); const cv = makeCanvas(512, 64), c = cv.getContext('2d'); c.fillStyle = '#2f3336'; c.fillRect(0, 0, 512, 64); text(c, lines[0], 256, 34, 50, '#e6e8e8', 'center', 700); return finish(THREE, cv, key); }
  const key = 'ens:' + lines.join('|'); if (texCache.has(key)) return texCache.get(key);
  const W = 512, H = 256, cv = makeCanvas(W, H), ctx = cv.getContext('2d');
  ctx.fillStyle = '#e3e5e3'; ctx.fillRect(0, 0, W, H); ctx.fillStyle = '#c3c6c4'; for (let y = 0; y < H; y += 16) ctx.fillRect(0, y, W, 2);
  lines.forEach((l, i) => text(ctx, l, 26, 82 + i * 92, 62, '#4a5763', 'left', 700));
  ctx.strokeStyle = '#4a5763'; ctx.lineWidth = 7; ctx.beginPath(); ctx.arc(W - 48, 62, 24, 0, 7); ctx.stroke(); ctx.fillStyle = '#4a5763'; ctx.fillRect(W - 51, 46, 6, 32);
  return finish(THREE, cv, key);
}
// --- v28 : entrée de tunnel (plaque du nom + C111 + panonceau de longueur) ----
export function tunnelSignTexture(THREE, name, dist) {
  const key = 'tun:' + name + dist;
  if (texCache.has(key)) return texCache.get(key);
  const W = 256, H = 448, cv = makeCanvas(W, H), ctx = cv.getContext('2d');
  ctx.clearRect(0, 0, W, H);
  ctx.fillStyle = '#f4f5f2'; rrect(ctx, 8, 0, W - 16, 120, 8); ctx.fill(); ctx.strokeStyle = '#111'; ctx.lineWidth = 4; rrect(ctx, 12, 4, W - 24, 112, 6); ctx.stroke();
  textSys(ctx, 'Tunnel', W / 2, 38, 34, '#111', 'center', 600); textSys(ctx, name, W / 2, 84, 40, '#111', 'center', 700);
  ctx.fillStyle = '#1f4e9a'; rrect(ctx, 28, 132, 200, 200, 10); ctx.fill(); ctx.strokeStyle = '#f4f5f2'; ctx.lineWidth = 5; rrect(ctx, 34, 138, 188, 188, 8); ctx.stroke();
  ctx.fillStyle = '#f4f5f2'; ctx.beginPath(); ctx.moveTo(56, 310); ctx.lineTo(56, 240); ctx.arc(128, 240, 72, Math.PI, 0); ctx.lineTo(200, 310); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#111'; ctx.beginPath(); ctx.moveTo(84, 310); ctx.lineTo(84, 244); ctx.arc(128, 244, 44, Math.PI, 0); ctx.lineTo(172, 310); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#f4f5f2'; rrect(ctx, 28, 346, 200, 92, 8); ctx.fill(); ctx.strokeStyle = '#111'; ctx.lineWidth = 4; rrect(ctx, 32, 350, 192, 84, 6); ctx.stroke();
  textSys(ctx, dist, W / 2, 394, 44, '#111', 'center', 700);
  return finish(THREE, cv, key, { transparent: true, shaped: true });
}

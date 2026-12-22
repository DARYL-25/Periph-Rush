// v30 — génère js/real-data.js : tronçon réel Porte de Gentilly/Orléans → Porte de la Chapelle
// Sources : IGN BD TOPO® et RGE ALTI® (Licence Ouverte Etalab 2.0), « Les arbres » Ville de Paris (ODbL).
// L'axe OSM du jeu est l'axe de la CHAUSSÉE INTÉRIEURE ; le jeu le traite comme l'axe du TPC → tout est décalé
// latéralement de shift(s) (≈ 6 à 9 m) pour que bâtiments, arbres et ponts tombent à leur vraie distance du bord.
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
const ROOT = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const { Track } = await import(path.join(ROOT, 'js/track.js'));
const { Ramps } = await import(path.join(ROOT, 'js/ramps.js'));
const S0 = 6200, S1 = 25700, M0 = S0 - 300, M1 = S1 + 200;
globalThis.__NO_REAL_ELEV = true;
const t = new Track(); const ramps = new Ramps(t);
const T = Object.fromEntries(fs.readFileSync(ROOT + '/data/real/ign_bdtopo_corridor.txt', 'utf8').split(/^##/m).map((s) => [s[0], s.split('\n').slice(1).filter(Boolean)]).filter((x) => x[1].length));
const mk = ((a) => () => { a |= 0; a = a + 0x6D2B79F5 | 0; let q = Math.imul(a ^ a >>> 15, 1 | a); q = q + Math.imul(q ^ q >>> 7, 61 | q) ^ q; return ((q ^ q >>> 14) >>> 0) / 4294967296; });
const rnd = mk(30), rnd0 = rnd, rndB = mk(31), rndC = mk(32);   // rndB : tronçon v31, pour ne rien changer au tirage du tronçon v30
const ax = [], p = {}; for (let s = M0 - 100; s < M1 + 100; s += 2) { t.pointAt(s, p); ax.push([s, p.x, p.z, p.rx, p.rz]); }
function proj(x, z) { let b = 1e12, k = 0; for (let i = 0; i < ax.length; i += 5) { const d = (ax[i][1] - x) ** 2 + (ax[i][2] - z) ** 2; if (d < b) { b = d; k = i; } } for (let i = Math.max(0, k - 6); i < Math.min(ax.length, k + 7); i++) { const d = (ax[i][1] - x) ** 2 + (ax[i][2] - z) ** 2; if (d < b) { b = d; k = i; } } const a = ax[k], tx = a[4], tz = -a[3]; return [a[0] + (x - a[1]) * tx + (z - a[2]) * tz, (x - a[1]) * a[3] + (z - a[2]) * a[4]]; }
const w2 = (s, la) => { t.pointAt(s, p); return [p.x + p.rx * la, p.z + p.rz * la]; };
const med = (a) => { const b = a.filter((v) => Number.isFinite(v)).sort((x, y) => x - y); return b.length ? b[b.length >> 1] : NaN; };
// ---------- chaussées réelles : position latérale et altitude ----------
const Rin = [], Rex = [];
for (const l of T.R) { const f = l.split('|'); if (!/autorout/i.test(f[1])) continue; const v = f[6].split(' ').map(Number); for (let i = 0; i + 5 < v.length; i += 3) { const n = Math.max(1, Math.ceil(Math.hypot(v[i + 3] - v[i], v[i + 4] - v[i + 1]) / 5)); for (let k = 0; k < n; k++) { const u = k / n, [s, la] = proj(v[i] + (v[i + 3] - v[i]) * u, v[i + 1] + (v[i + 4] - v[i + 1]) * u), z = v[i + 2] + (v[i + 5] - v[i + 2]) * u; if (la > -4 && la < 6) Rin.push([s, la, z]); else if (la < -7.5 && la > -26) Rex.push([s, la, z]); } } }
const smooth = (a, r) => a.map((_, i) => { let s = 0, w = 0; for (let k = -r; k <= r; k++) { const v = a[i + k]; if (Number.isFinite(v)) { const q = r + 1 - Math.abs(k); s += v * q; w += q; } } return w ? s / w : NaN; });
const G = []; for (let s = M0; s <= M1; s += 10) G.push(s);
const near = (L, s, c, r = 14) => med(L.filter((q) => Math.abs(q[0] - s) < r).map((q) => q[c]));
const half = (s) => 1.3 + 3.5 * t.lanesAt(s) / 2;
const shR = smooth(G.map((s) => half(s) - near(Rin, s, 1)), 8), shL = smooth(G.map((s) => -half(s) - near(Rex, s, 1)), 8);
const at = (A, s) => { const f = Math.max(0, Math.min(G.length - 1.001, (s - M0) / 10)), i = Math.floor(f); return A[i] + (A[i + 1] - A[i]) * (f - i); };
const shift = (s, la) => { const u = Math.max(0, Math.min(1, (la + 9) / 6)); return at(shL, s) * (1 - u) + at(shR, s) * u; };
const toGame = (x, z) => { const [s, la] = proj(x, z); return [s, la + shift(s, la)]; };
// ---------- profil en long relatif ----------
const AL = T.A.filter((l) => /^-?\d/.test(l)).map((l) => l.split(' ').map(Number));
const ground = (s) => { const i = (s - 6200) / 50, k = Math.max(0, Math.min(AL.length - 1, Math.round(i))), r = AL[k]; return med([r[0], r[1], r[2], r[8], r[9], r[10], r[1], r[9]]); };
const zi = G.map((s) => near(Rin, s, 2)), ze = G.map((s) => near(Rex, s, 2));
const zr = smooth(G.map((_, i) => (Number.isFinite(zi[i]) && Number.isFinite(ze[i]) ? (Math.abs(zi[i] - ze[i]) > 2.2 ? Math.min(zi[i], ze[i]) : (zi[i] + ze[i]) / 2) : Number.isFinite(zi[i]) ? zi[i] : ze[i])), 3);
const gr = smooth(G.map(ground), 6);
let H = G.map((s, i) => { let h = zr[i] - gr[i]; const c = t.covers.find((q) => s > q.s0 - 14 && s < q.s1 + 14); if (c) h = Math.min(h, -6.75); if (t.onViaduct(s)) h = Math.max(h, 7.2); return Math.max(-9.5, Math.min(11, Number.isFinite(h) ? h : 0)); });
{ // Dans les tranchées, les altitudes de la BD TOPO sont interpolées d'un ouvrage à l'autre : profondeurs recalées sur la hauteur visible des murs (Street View)
  const FIX = [[5900, 0], [6480, 0], [6700, 0.1], [6800, -0.6], [6860, -2.2], [6930, -4.6], [6970, -6.7], [7140, -6.7], [7170, -5.2], [7290, -5.2], [7315, -6.7], [7390, -6.7], [7430, -5.5], [7690, -5.6], [7760, -6.4], [7890, -6.7], [7960, -4.8], [8040, -3.6], [8130, -3.7], [8240, -5.9], [8300, -6.5], [8400, -6.0], [8480, -5.4], [8570, -6.1], [8610, -6.7], [9024, -6.7], [9120, -6.1], [9180, -4.9], [9320, -4.7], [9430, -5.4], [9510, -6.7], [9622, -6.7], [9660, -5.0], [9700, -2.6], [9735, 0.6]];
  const F2 = [[12180, 0.8], [12225, -1.8], [12270, -4.2], [12345, -6.7], [13880, -6.8], [13930, -5.6], [14010, -4.4], [14110, -4.2], [14190, -5.6], [14230, -6.7], [14600, -6.8], [14740, -6.8], [15310, -6.8], [15360, -5.2], [15460, -5.2], [15570, -6.7], [15650, -6.7], [15700, -6.0], [15800, -6.7], [16110, -6.7], [16160, -5.6], [16450, -5.8], [16515, -6.7], [16745, -6.7], [16800, -5.7], [16900, -5.9], [16945, -6.7], [17183, -6.7],
    // v31 : Maillot, Champerret, Asnières (tranchées), pont-rail de Clichy (au niveau du sol) puis viaduc jusqu'à Saint-Ouen
    [17230, -5.8], [17350, -5.6], [17440, -6.0], [17560, -6.8], [17620, -6.8], [17660, -6.1], [17740, -6.3], [17780, -6.8], [17845, -6.8], [17880, -6.4], [17918, -6.8], [18010, -6.8], [18050, -6.5], [18105, -6.8], [18155, -6.8], [18200, -6.4], [18300, -6.4], [18325, -6.7], [18440, -6.7], [18560, -6.8], [18775, -6.8], [18830, -6.2], [18920, -5.8], [18960, -6.2], [18998, -6.8], [19310, -6.8], [19340, -5.3], [19430, -5.3], [19462, -6.7], [19988, -6.8], [20030, -6.4], [20110, -6.0], [20150, -6.6], [20215, -6.6], [20270, -4.2], [20310, -2.8], [20360, -1.6], [20430, -0.9], [20540, -0.8], [20600, -0.2], [20700, 0.9], [20785, 2.4], [20850, 4.2], [20940, 6.0], [21020, 6.9], [21300, 7.0], [21480, 5.9], [21650, 5.2], [21900, 4.7], [22050, 4.7], [22160, 5.6], [22300, 6.0], [22560, 6.0], [22700, 5.9], [22850, 6.4], [23000, 6.6],
    // v32 : viaduc de Clignancourt et des voies ferrées du Nord, échangeur A 1, puis remblai et tranchée de la Porte d'Aubervilliers
    [23100, 6.0], [23200, 5.8], [23400, 5.2], [23480, 5.6], [23600, 6.4], [23680, 5.0], [23780, 3.2], [23840, 3.2], [23920, 5.0], [24000, 6.8], [24100, 8.8], [24200, 10.6], [24300, 11.6], [24600, 11.6], [24700, 10.6], [24752, 9.4], [24800, 8.2], [24900, 6.6], [25000, 3.9], [25100, 2.4], [25200, 1.1], [25260, 0], [25300, -1.6], [25350, -3.6], [25400, -5.4], [25480, -6.8], [25625, -6.8], [25680, -3.6], [25740, -1.4], [25800, -0.2], [25900, 0]];
  const pl = (F, s) => { if (s < F[0][0] || s > F[F.length - 1][0]) return null; for (let i = 0; i < F.length - 1; i++) if (s <= F[i + 1][0]) return F[i][1] + (F[i + 1][1] - F[i][1]) * (s - F[i][0]) / (F[i + 1][0] - F[i][0]); };
  H = H.map((h, i) => { const s = G[i], a = pl(FIX, s) ?? pl(F2, s); return a != null ? a : s > 12345 && s < 13880 ? Math.max(-7.0, Math.min(h, -6.5)) : h; }); H = smooth(H, 3);
  for (let q = 0; q < 6; q++) { for (let i = 1; i < H.length; i++) H[i] = Math.max(H[i - 1] - .45, Math.min(H[i - 1] + .45, H[i])); for (let i = H.length - 2; i >= 0; i--) H[i] = Math.max(H[i + 1] - .45, Math.min(H[i + 1] + .45, H[i])); H = H.map((h, i) => (t.coverAt(G[i]) ? Math.min(h, -6.65) : h)); }
  H = smooth(H, 1); }
const hAt = (s) => at(H, s);
const edgeR = (s) => ramps.outerEdge(s, hAt(s)), edgeL = (s) => t.mainEdgeAt(s);
// ---------- styles des bâtiments ----------
// [façade, hauteur d'étage, largeur de travée, options] — options : m mansarde · r toit tuiles · b bandeaux saillants · c corniche débordante · g rdc commercial · y0 · t teinte
const ST = {
  185: ['travertin', 3.2, 3.1, { c: 1 }], 183: ['travertin', 3.2, 3.1], 180: ['travertin', 3.2, 3.1, { c: 1 }], 192: ['travertin', 3.2, 3.1], 191: ['pignon', 3.4, 3], 14: ['hachure', 3.5, 4.2, { h: 27 }],
  85: ['barreBlanche', 2.85, 3.4], 111: ['hbmJaune', 3.0, 3.2, { c: 1 }], 20: ['resille', 5.2, 6.4, { smooth: 1 }], 49: ['barreRose', 2.8, 3.3], 50: ['barreRose', 2.8, 3.3], 19: ['briqueGrise', 3.1, 3.5, { b: 0.45, smooth: 1 }], 16: ['briqueGrise', 3.1, 3.5, { b: 0.45 }], 18: ['vitreClaire', 3.3, 3], 17: ['briqueGrise', 3.0, 3.4, { b: 0.35 }],
  43: ['vitreBrise', 3.6, 3.0, { c: 2 }], 44: ['vitreBrise', 3.6, 3.0, { c: 2 }], 45: ['vitreBrise', 3.6, 3], 46: ['vitreBrise', 3.6, 3], 47: ['vitreBrise', 3.6, 3], 48: ['vitreBrise', 3.6, 3], 113: ['vitreBleue', 3.6, 3.4, { c: 3 }], 280: ['vitreClaire', 3.4, 3.4], 265: ['blancPanneau', 3.5, 3.4], 99: ['vitreSombre', 3.4, 3.2, { dome: 1 }], 267: ['vitreBrise', 3.5, 3.2], 290: ['vitreClaire', 3.4, 3.4], 270: ['bandes', 3.5, 3.4], 271: ['bandes', 3.5, 3.4], 287: ['vitreBleue', 3.5, 3.2], 284: ['blancPanneau', 3.3, 3.2], 272: ['bandes', 3.4, 3.2], 264: ['pignon', 3.4, 3.4],
  151: ['rose', 2.9, 3.1], 70: ['hotelJaune', 2.85, 3.0, { b: 0 }], 152: ['briqueOrange', 3, 3.2], 148: ['haussmann', 3.1, 3.1, { m: 1 }], 175: ['haussmann', 3.1, 3.1, { m: 1 }], 149: ['haussmann', 3, 3, { m: 1 }], 144: ['haussmann', 3.1, 3.1, { m: 1 }], 143: ['enduit', 3, 3.1], 145: ['haussmann', 3.1, 3.1, { m: 1 }], 138: ['haussmann', 3.1, 3.1, { m: 1 }], 140: ['pavMeuliere', 3.1, 3.2], 163: ['pavMeuliere', 3, 3.1, { r: 1 }], 196: ['vitreSombre', 3.4, 3.2], 126: ['enduit', 3, 3.1], 120: ['barreBlanche', 2.8, 3.4],
  130: ['bandes', 3.4, 3.4], 131: ['bandes', 3.4, 3.4, { c: 2 }], 127: ['bandes', 3.4, 3.4, { c: 3 }], 128: ['crenel', 5, 5], 281: ['brunPanneaux', 3.3, 3.3], 261: ['nervures', 4.5, 5, { arch: 1 }], 418: ['vitreSombre', 3.5, 3.2], 419: ['vitreSombre', 3.5, 3.2], 379: ['blancPanneau', 3.3, 3.2], 300: ['grisLong', 3.6, 3.6], 382: ['barreRose', 2.8, 3.3], 384: ['barreBeige', 2.8, 3.4], 383: ['tourBrune', 2.85, 3.3], 344: ['barreBeige', 2.8, 3.4],
  347: ['barreBeige', 2.9, 3.4, { c: 1 }], 345: ['barreBeige', 2.9, 3.4, { c: 1 }], 346: ['barreBeige', 2.9, 3.4, { c: 1 }], 354: ['tourBrune', 2.9, 3.3], 359: ['tourBrune', 2.9, 3.3], 358: ['barreBeige', 2.8, 3.4], 353: ['hbmJaune', 3, 3.2], 376: ['barreBlanche', 2.8, 3.4], 367: ['blancPanneau', 3.3, 3.2], 368: ['blancPanneau', 3.3, 3.2], 412: ['pignon', 3.6, 4], 413: ['pignon', 3.6, 4], 387: ['bardageBlanc', 6, 6], 388: ['barreBlanche', 2.8, 3.4], 386: ['barreBlanche', 2.8, 3.4], 457: ['blancPanneau', 3.4, 3.2], 455: ['blancPanneau', 3.4, 3.2], 453: ['bandes', 3.4, 3.4], 452: ['bandes', 3.4, 3.4],
  486: ['vitreSombre', 3.4, 3.0], 435: ['vitreSombre', 3.4, 3.0], 464: ['vitreSombre', 3.4, 3.0], 495: ['barreBeige', 2.8, 3.4], 465: ['tourBeige', 2.9, 3.4, { g: 1 }], 493: ['pignon', 3, 3.4], 491: ['tourBeige', 2.8, 3.0], 479: ['tourBeige', 2.75, 3.0], 492: ['barreBlanche', 2.8, 3.3], 481: ['blancPanneau', 3, 3.2], 526: ['bandes', 3.6, 3.8, { c: 3 }], 454: ['grisLong', 3.6, 3.6], 462: ['bandes', 3.6, 3.4], 448: ['bardageBlanc', 8, 8, { arch: 1 }], 446: ['bardageBlanc', 6, 6], 532: ['bardageBrun', 6, 6], 554: ['bardageBlanc', 6, 6], 637: ['bardageBlanc', 6, 6], 643: ['bardageBlanc', 6, 6], 640: ['bardageBrun', 5, 6], 636: ['bardageBrun', 5, 6], 551: ['bardageBlanc', 6, 6], 540: ['beigeBrut', 6, 6], 574: ['bardageBlanc', 7, 7], 545: ['bardageBlanc', 6, 6],
  573: ['briqueOrange', 3, 3.2, { m: 1 }], 622: ['barreBeige', 2.9, 3.2], 609: ['vitreSombre', 3.5, 3.4, { c: 1 }], 606: ['briqueOrange', 3, 3.2], 604: ['vitreVert', 3.5, 3.4], 605: ['hbmJaune', 3, 3.2], 600: ['vitreVert', 3.5, 3.4], 626: ['vitreVert', 3.5, 3.4], 598: ['briqueOrange', 3, 3.1, { m: 1 }], 599: ['briqueOrange', 3, 3.1, { m: 1 }], 542: ['parking', 3.0, 4.2], 550: ['parking', 3.0, 4.2], 541: ['beigeBrut', 6, 6], 592: ['vitreVert', 3.5, 3.4], 591: ['vitreVert', 3.5, 3.4], 617: ['bandes', 3.4, 3.4], 671: ['trameOcre', 3.6, 3.4], 669: ['trameOcre', 3.6, 3.4],
  665: ['bandes', 3.5, 3.4], 696: ['vitreBleue', 3.6, 3.4, { smooth: 1 }], 697: ['vitreBleue', 3.7, 3.4, { smooth: 1 }], 676: ['vitreSombre', 3.8, 3.4], 667: ['vitreVert', 3.7, 3.4], 775: ['hbmBrique', 3, 3.1, { c: 1 }], 760: ['hbmBrique', 3, 3.1, { c: 1 }], 742: ['hbmBrique', 3, 3.1, { c: 1 }], 772: ['hbmBrique', 3, 3.1, { c: 1 }], 776: ['hbmBrique', 3, 3.1, { c: 1 }], 777: ['hbmBrique', 3, 3.1, { c: 1 }], 755: ['grisLong', 3.6, 3.6], 756: ['grisLong', 3.6, 3.6], 1043: ['dauphine', 3.4, 3.4, { c: 1 }], 1051: ['dauphine', 3.4, 3.4, { c: 1 }],
};
Object.assign(ST, {   // v31 — Maillot → Saint-Ouen, relevé Street View (juin/sept. 2026)
  1071: ['barreBlanche', 2.85, 3.4], 1087: ['travertin', 3.1, 3.1, { c: 1 }], 1097: ['haussmann', 3.1, 3.1, { m: 1 }], 1098: ['haussmann', 3.1, 3.1, { m: 1 }], 1101: ['haussmann', 3.1, 3.1, { m: 1 }], 1223: ['blancPanneau', 4.2, 3.6], 1224: null, 1230: ['vitreClaire', 3.5, 3.4], 1235: ['alterne', 3.5, 3.4, { smooth: 1 }], 1236: ['vitreMiroir', 3.5, 3.4, { smooth: 1 }], 1241: ['vitreMiroir', 3.5, 3.4, { smooth: 1 }], 1338: ['travertin', 4, 4, { r: 1 }], 1402: ['barreBlanche', 2.85, 3.2], 1465: ['barreBeige', 2.9, 3.4], 1481: ['tourRouge', 2.85, 3.4], 1482: ['tourRouge', 2.85, 3.4], 1483: ['tourRouge', 2.85, 3.4], 1491: ['tourRouge', 2.85, 3.4], 1492: ['tourRouge', 2.85, 3.4], 1495: ['tourRouge', 2.85, 3.4], 1499: ['tourRouge', 2.85, 3.4], 1502: ['tourRouge', 2.85, 3.4], 1551: ['tourRouge', 2.85, 3.4], 1552: ['tourRouge', 2.85, 3.4], 1634: ['tourRouge', 2.85, 3.4], 1643: ['tourRouge', 2.85, 3.4], 1644: ['tourRouge', 2.85, 3.4], 1645: ['tourRouge', 2.85, 3.4], 1650: ['tourRouge', 2.85, 3.4], 1651: ['tourRouge', 2.85, 3.4], 1653: ['tourRouge', 2.85, 3.4], 1656: ['tourRouge', 2.85, 3.4], 1698: ['bardageBrun', 7, 6], 1702: ['vitreVert', 3.7, 3.4, { smooth: 1, c: 1 }], 1709: ['vitreSombre', 3.7, 3.4, { smooth: 1 }], 1727: ['briqueOrange', 3, 3.1], 1806: ['vitreClaire', 3.5, 3.4], 1819: ['barreBlanche', 2.85, 3.3], 1822: ['barreBlanche', 2.9, 3.4], 1842: ['tribunal', 4.2, 3.6, { smooth: 1 }], 1845: ['alterne', 3.4, 3.2, { t: [.62, .8, 1.15], smooth: 1 }], 1848: ['tribunal', 4.2, 3.6, { smooth: 1 }], 1850: ['tribunal', 4.2, 3.6, { smooth: 1 }], 1851: ['tribunal', 4.2, 3.6, { smooth: 1 }], 1863: ['alterne', 3.6, 3.2, { smooth: 1 }], 1864: ['bardageBlanc', 5, 5, { t: [.72, .74, .77] }], 1866: ['vitreVert', 3.6, 3.2, { smooth: 1 }], 1869: ['alterne', 3.6, 3.4, { h: 24 }], 1874: ['fentesBlanches', 3.4, 3.8], 1879: ['fentesBlanches', 3.4, 3.8], 1883: ['cadresBlancs', 3.3, 4.2], 1886: ['tribunal', 3.6, 3.4, { smooth: 1 }], 1899: ['barreBlanche', 2.8, 3.4], 1931: ['parking', 3, 4.2], 1933: ['briqueBureau', 3.3, 3.4], 1934: ['briqueBureau', 3.3, 3.4], 1935: ['vitreBleue', 3.4, 3.2, { h: 16 }], 1936: ['briqueBureau', 3.3, 3.4], 1937: ['vitreBleue', 3.4, 3.2], 1938: ['briqueBureau', 3.3, 3.4], 1939: ['vitreBleue', 3.4, 3.2], 1941: ['briqueBureau', 3.3, 3.4], 1957: ['enduit', 3, 3, { r: 1 }], 1958: ['hbmBrique', 3, 3, { c: 1 }], 1972: ['hbmJaune', 3, 3.1, { c: 1 }], 2015: ['hotelJaune', 2.9, 3], 2038: ['briqueOrange', 3, 3.1], 2051: ['barreBlanche', 2.9, 3.3], 2086: ['haussmann', 3, 3, { m: 1 }], 2087: ['briqueOrange', 3, 3.1], 2106: ['blancPanneau', 3.3, 3.2], 2125: ['barreBeige', 2.8, 3.3], 2130: ['vitreBrise', 3.5, 3.4], 2135: ['nervures', 5, 5], 2139: ['hachure', 3.5, 4.2], 2140: ['cadresBlancs', 3.6, 3.6], 2141: ['cadresBlancs', 3.6, 3.6], 2142: ['enduit', 3, 3.1, { h: 13, r: 1 }], 2146: ['vitreSombre', 3.9, 3.2, { h: 31, smooth: 1, b: .45 }], 2149: ['enduit', 3, 3.2, { h: 24 }], 2154: ['bandes', 3.5, 3.4, { b: .5, t: [.78, .68, .58] }], 2156: ['vitreClaire', 3.5, 3.4], 2159: ['vitreSombre', 3.6, 3.2], 2166: ['fentesBlanches', 3.6, 3.6], 2175: ['barreBeige', 2.8, 3.4], 2221: ['vitreBleue', 3.6, 3.2], 2222: ['enduit', 3, 3.2, { r: 1 }], 2224: ['barreBlanche', 2.8, 3.2], 2254: ['barreBlanche', 2.8, 3.3, { t: [.82, .84, .82] }], 2262: ['blancPanneau', 3.4, 3.2], 2263: ['blancPanneau', 3.3, 3.2], 2271: ['vitreSombre', 3.4, 3.2], 2272: ['barreTerracotta', 2.9, 3.4, { h: 27 }], 2273: ['vitreSombre', 3.4, 3.2], 2276: ['parking', 3.1, 4.4, { t: [1.15, 1.13, 1.1] }], 2278: ['bandes', 3.4, 3.4], 2296: ['barreBlanche', 2.8, 3.3], 2298: ['nervures', 4, 5], 2299: ['tourBeige', 3, 3.3], 2300: ['bandes', 3.5, 3.4], 2301: ['bandes', 3.5, 3.4], 2309: ['barreTerracotta', 2.9, 3.4], 2311: ['barreTerracotta', 2.9, 3.4], 2318: ['travertin', 3, 3.1, { h: 33, k: [.16, .28, .5] }], 2319: ['travertin', 3, 3.1, { k: [.16, .28, .5] }], 2322: ['vitreBleue', 3.4, 3.2], 2326: ['travertin', 3, 3.1, { k: [.16, .28, .5] }], 2327: ['travertin', 3, 3.1, { k: [.16, .28, .5] }], 2328: ['vitreBleue', 3.4, 3.2], 2330: ['barreBlanche', 2.8, 3.2], 2331: ['briqueBureau', 3.5, 3.3], 2458: ['barreBlanche', 2.8, 3.2], 2459: ['barreBlanche', 2.8, 3.2], 2461: ['barreBlanche', 2.8, 3.2], 2499: ['barreBlanche', 2.8, 3.2], 2506: ['brunPanneaux', 3.4, 3.4, { t: [.55, .57, .62] }],
  // v32 — Montmartre → la Chapelle
  2661: ['blancPanneau', 2.8, 3.2, { t: [.86, .89, .92] }], 2662: ['blancPanneau', 2.8, 3.2, { t: [.86, .89, .92] }], 2505: ['bardageBlanc', 6, 6], 2535: ['barreBeige', 2.8, 3.3], 2540: ['barreBlanche', 2.8, 3.3, { t: [.88, .95, .98] }], 2514: ['lamesNoires', 4, 4, { smooth: 1 }],
  2695: ['alterne', 3.9, 2.6, { t: [1.08, 1.08, 1.08], smooth: 1 }], 2806: ['pignon', 4, 4, { t: [1.2, 1.2, 1.2] }], 2822: ['briqueBureau', 3.2, 3.2], 2766: ['briqueOrange', 3, 3.1], 2779: ['briqueOrange', 3, 3, { r: 1 }], 2767: ['briqueOrange', 3, 3, { r: 1 }], 2757: ['briqueOrange', 3, 3, { r: 1 }], 2754: ['hbmBrique', 3, 3.1], 2753: ['hbmBrique', 3, 3.1], 2827: ['hbmBrique', 3, 3], 2541: ['hbmBrique', 3, 3],
  2713: ['barreTerracotta', 2.85, 3.2, { k: [.2, .33, .55], t: [1.12, 1.1, 1.02] }], 2869: null, 2839: null, 2870: null, 2907: null, 2845: ['bardageBlanc', 11, 9, { h: 21, smooth: 1, t: [1.12, 1.13, 1.15] }], 2881: ['hotelOrange', 3, 3.3], 2882: ['hotelOrange', 3, 3.3], 2847: ['hbmJaune', 3, 3.1, { r: 1 }], 2861: ['hbmJaune', 3, 3.1, { r: 1 }],
  2918: ['vitreClaire', 3.6, 3.4, { smooth: 1 }], 2909: ['cadresBlancs', 3.5, 3.6], 2872: ['tourBeige', 2.8, 3.2], 2874: ['tourBeige', 2.8, 3.2], 2840: ['barreBeige', 2.8, 3.3],
});
const SKIP = [[13086, -82, 165], [13240, -114, 120], [12260, -143, 40]];          // modélisés à part : Parc des Princes, Jean-Bouin, tour TF1
const pick = (a, r) => a[Math.floor(r * a.length) % a.length];
function autoStyle(b, r) {
  const { h, mm, us, na, area } = b, d0 = mm[0] || '0';
  if (na === 'Spo') return h > 12 ? ['bandes', 3.6, 3.6] : ['bardageBlanc', 5, 5];
  if (us !== 'Rés') { if (h < 9) return [pick(['pignon', 'bardageBlanc', 'beigeBrut'], r), 4, 4.5]; if (area > 2600 && h < 16) return ['bardageBlanc', 6, 6]; return [pick(['bandes', 'vitreBleue', 'blancPanneau', 'vitreSombre', 'vitreClaire', 'grisLong', 'vitreVert'], r), 3.5, 3.4]; }
  if (h < 11) return d0 === '2' ? ['pavMeuliere', 3, 3, { r: 1 }] : [pick(['enduit', 'hbmBrique', 'pavMeuliere', 'enduit'], r), 3, 3, { r: 1 }];
  if (d0 === '1' && h < 27) return mm === '14' ? ['hbmBrique', 3, 3.1, { c: 1 }] : ['haussmann', 3.1, 3.1, { m: 1 }];
  if (d0 === '2') return h < 20 ? ['pavMeuliere', 3, 3.1, { r: 1 }] : ['haussmann', 3.1, 3.1, { m: 1 }];
  if (d0 === '4' || mm === '34') return [pick(['hbmBrique', 'briqueOrange', 'hbmJaune'], r), 3, 3.1, { c: 1 }];
  if (h > 38) return [pick(['tourBeige', 'tourBrune', 'barreBlanche'], r), 2.8, 3.2];
  if (h > 22) return [pick(['barreBeige', 'barreBlanche', 'barreRose', 'tourBeige'], r), 2.8, 3.3];
  return [pick(['enduit', 'barreBlanche', 'hbmJaune', 'rose', 'haussmann'], r), 3, 3.1, { g: r > .5 ? 1 : 0 }];
}
const B = [], obst = []; let drop = 0, moved = 0;
function addB(pts0, h, id, st) {
  let P = pts0.slice(); let ar = 0; for (let i = 0; i < P.length; i++) { const a = P[i], b = P[(i + 1) % P.length]; ar += a[0] * b[1] - b[0] * a[1]; } if (ar > 0) P.reverse();   // sens unique : normale sortante constante
  let sm = 0, m = 1e9, sg = 1; for (const q of P) { const [s, la] = proj(q[0], q[1]); if (Math.abs(la) < m) { m = Math.abs(la); sm = s; sg = Math.sign(la); } }
  if (sm < M0 || sm > M1) return;
  // dégagement : aucun sommet (ni arête) à moins de 1,6 m du bord roulable extérieur
  let push = 0; const n = P.length;
  for (let i = 0; i < n; i++) for (let k = 0; k < 4; k++) { const a = P[i], b = P[(i + 1) % n], x = a[0] + (b[0] - a[0]) * k / 4, z = a[1] + (b[1] - a[1]) * k / 4, [s, la] = proj(x, z), e = sg > 0 ? edgeR(s) + 1.9 : edgeL(s) + 2.4; push = Math.max(push, e - la * sg); }
  if (push > 9) { drop++; return; } if (push > 0) { moved++; t.pointAt(sm, p); const px = p.rx, pz = p.rz; P = P.map((q) => [q[0] + px * sg * push, q[1] + pz * sg * push]); m += push; }
  if (SKIP.some(([s, la, r]) => { const c = w2(s, la + 7); return P.some((q) => Math.hypot(q[0] - c[0], q[1] - c[1]) < r * .8); }) && h > 7) return;
  B.push({ s: sm, m: m * sg, h, id, st, P }); obst.push(P);
}
T.B.forEach((l, id) => {
  const [h0, , , , mm, , us, na, , g] = l.split('|'); const v = g.split(' ').map(Number), P = []; for (let k = 0; k < v.length; k += 2) P.push([v[k] / 10, v[k + 1] / 10]);
  let m = 1e9, s = 0, la = 0; for (const q of P) { const r = proj(q[0], q[1]); if (Math.abs(r[1]) < m) { m = Math.abs(r[1]); s = r[0]; la = r[1]; } }
  if (s < M0 || s > M1) return; const sh = shift(s, la); t.pointAt(s, p); const dx = p.rx * sh, dz = p.rz * sh, Q = P.map((q) => [q[0] + dx, q[1] + dz]);
  let ar = 0; for (let i = 0; i < Q.length; i++) { const a = Q[i], b = Q[(i + 1) % Q.length]; ar += a[0] * b[1] - b[0] * a[1]; } const area = Math.abs(ar / 2);
  const st0 = ST[id]; let h = +h0; if (st0 && st0[3] && st0[3].h) h = st0[3].h; if (h < 2.5) { if (area < 90 || m < 22) return; h = us === 'Rés' ? 18 : 9; }
  if (st0 === null || (h < 4 && !st0)) return;
  addB(Q, h, id, st0 || autoStyle({ h, mm: mm.padEnd(2, '0'), us, na, area }, s > 23200 || id >= 2696 ? rndC() : s > 17200 || id >= 1066 ? rndB() : rnd()));
});
{ // second immeuble à panneaux striés, absent de la BD TOPO, relevé sur place
  const q0 = [[22626, 33], [22656, 33], [22656, 60], [22626, 60]].map(([s, la]) => w2(s, la)); addB(q0, 27, -2, ['vitreSombre', 3.6, 3.2]);   // cube vitré noir de la Porte de Saint-Ouen, postérieur à la BD TOPO
  const q = [[6444, 31], [6478, 31], [6478, 58], [6444, 58]].map(([s, la]) => w2(s, la)); addB(q, 27, -1, ['hachure', 3.5, 4.2]); }
// ---------- voies riveraines (rubans d'enrobé) ----------
const RD = [];
for (const l of T.R) { const f = l.split('|'); if (/autorout|Sentier|Chemin|Escalier/i.test(f[1]) || f[4] !== '0') continue; const w = Math.max(+f[3] || 4, 4) + 1, v = f[6].split(' ').map(Number); let cur = []; const flush = () => { if (cur.length > 1) RD.push([w, cur]); cur = []; };
  for (let i = 0; i + 2 < v.length; i += 3) { const n = i + 5 < v.length ? Math.max(1, Math.ceil(Math.hypot(v[i + 3] - v[i], v[i + 4] - v[i + 1]) / 12)) : 1; for (let k = 0; k < n; k++) { const u = k / n, x = v[i] + ((v[i + 3] ?? v[i]) - v[i]) * u, z = v[i + 1] + ((v[i + 4] ?? v[i + 1]) - v[i + 1]) * u, [s, la] = toGame(x, z); const e = (la > 0 ? edgeR(s) : edgeL(s)) + 2.2 + w / 2; if (s < M0 || s > M1 || Math.abs(la) < e) { flush(); continue; } cur.push([...w2(s, la), s]); } } flush(); }
// ---------- arbres ----------
const pip = (P, x, z) => { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) { const a = P[i], b = P[j]; if ((a[1] > z) !== (b[1] > z) && x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0]) c = !c; } return c; };
const obb = obst.map((P) => { const xs = P.map((q) => q[0]), zs = P.map((q) => q[1]); return [Math.min(...xs) - 1.5, Math.max(...xs) + 1.5, Math.min(...zs) - 1.5, Math.max(...zs) + 1.5, P]; });
const inB = (x, z) => obb.some((o) => x > o[0] && x < o[1] && z > o[2] && z < o[3] && pip(o[4], x, z));
const KIND = (n) => /Platane|Chêne|Marron|Tilleul|Erable|Tulip|Micoc|Hêtre|Charme|Copal/.test(n) ? 0 : /Pin|Cèdre|If|Sapin|Cypr|Sequoia|Epic|Thuya|Méta/i.test(n) ? 2 : /Peuplier|Bouleau/.test(n) ? 4 : /Cerisier|Pommier|Prun|Lilas|Judée|Troen|Aubép|Arbuste|Laurier|Noisetier/.test(n) ? 5 : 1;
// k : 0 platane… 1 robinier/ailante/frêne 2 conifère/cèdre 3 arbuste 4 peuplier 5 petit arbre à fleurs 6 roussi
const TR = []; const cell = new Map();
function addT(s, la, k, h, min = 2.2) { if (s < M0 || s > M1) return; const e = la > 0 ? edgeR(s) : edgeL(s); if (Math.abs(la) < e + (k === 3 ? 1.9 : 2.3)) return; if (s > 23040 && k === 3 && h > 4) k = 1; if (s > 23040 && k !== 3) la = Math.sign(la) * Math.max(Math.abs(la), e + h * (k === 4 ? .2 : .46));   // v32 : houppier jamais dans la chaussée ni à travers l'écran
  const [x, z] = w2(s, la); if (inB(x, z)) return; const c = Math.floor(x / 4) + ',' + Math.floor(z / 4), L = cell.get(c) || []; if (L.some((q) => Math.hypot(q[0] - x, q[1] - z) < min)) return; L.push([x, z]); cell.set(c, L); TR.push([s, x, z, k, h, la]); }
for (const [x, z, n, h] of JSON.parse(fs.readFileSync(ROOT + '/data/real/paris_arbres.json', 'utf8'))) { const [s, la] = toGame(x, z); if (Math.abs(la) > 100) continue; const k = KIND(n); addT(s, la, k, Math.max(4, Math.min(24, (h || 10) * (k === 5 ? .8 : 1))), 1.5); }
const nParis = TR.length;
// alignements et massifs relevés sur Street View : [s0, s1, côté, densité /100 m, d min, d max (au-delà du bord), [essences], h min, h max]
const VEG = [
  [6420, 6500, 1, 22, 3, 6, [3, 3, 1], 1.2, 4], [6300, 6400, -1, 8, 14, 26, [0, 0, 1], 9, 14], [6400, 6540, -1, 12, 12, 30, [0, 1, 3, 5], 3, 11], [6500, 6580, 1, 24, 6, 12, [1, 1, 3], 4, 8],
  [6590, 6700, -1, 14, 16, 26, [0, 1], 7, 10], [6700, 6800, 1, 9, 12, 30, [2, 2, 0], 13, 19], [6700, 6980, 1, 30, 5, 22, [1, 0, 1, 3], 5, 13],
  [7030, 7100, 1, 16, 4, 14, [1, 0, 3], 5, 12], [7135, 7200, 1, 9, 5, 18, [0], 13, 17], [7200, 7320, 1, 16, 5, 22, [0, 0, 6, 6], 9, 15], [7400, 7690, 1, 8, 5, 16, [0, 1, 1], 7, 12], [7385, 7530, -1, 6, 4, 9, [1, 5], 4, 8],
  [7790, 7827, 1, 14, 5, 12, [1, 0], 5, 8], [7890, 8010, 1, 12, 5, 14, [0, 0, 1], 10, 16], [7990, 8210, 1, 14, 5, 13, [0, 0, 0, 6], 14, 20], [8010, 8200, -1, 9, 8, 16, [1, 1, 1], 8, 12], [8200, 8290, 1, 42, 4, 16, [3, 3, 1, 0, 1], 2.5, 13], [8205, 8290, -1, 14, 7, 20, [1, 2, 2, 0], 8, 13],
  [8312, 8480, 1, 46, 4, 14, [3, 3, 3, 6, 1], 1.8, 7], [8312, 8470, -1, 20, 5, 22, [2, 2, 1, 0, 3], 5, 12], [8480, 8612, 1, 9, 6, 12, [1, 1, 6], 6, 10], [8480, 8612, -1, 8, 7, 14, [1, 1, 2], 6, 11],
  [9022, 9140, 1, 40, 3.5, 12, [1, 1, 3, 3, 6], 2.5, 10], [9140, 9330, 1, 7, 4, 12, [1, 0, 2], 7, 12], [9330, 9430, 1, 16, 5, 14, [0, 1], 9, 15], [9125, 9440, -1, 12, 7, 13, [0], 11, 14], [9400, 9517, -1, 8, 6, 14, [0, 1], 7, 11], [9520, 9630, 1, 14, 3, 10, [1, 3, 1], 3, 11], [9530, 9680, -1, 14, 5, 14, [6, 0, 3], 4, 8],
  [10850, 11360, -1, 11, 5, 12, [0, 0, 1, 3], 8, 13], [11330, 11410, 1, 16, 9, 24, [0, 1], 14, 20], [11990, 12200, 1, 26, 5, 22, [0, 4, 0, 1], 12, 21], [11990, 12220, -1, 18, 6, 20, [0, 1], 9, 14], [12190, 12360, 1, 14, 8, 26, [0, 1, 4, 6], 12, 20], [12200, 12360, -1, 13, 6, 20, [0, 2, 1], 8, 14],
  [12556, 12700, 1, 10, 5, 14, [0, 1], 7, 12], [12556, 12700, -1, 16, 5, 18, [0, 1, 3], 6, 12], [12805, 12975, 1, 13, 4, 12, [0, 1], 9, 14],
  [13556, 13724, 1, 12, 6, 18, [2, 0, 1], 8, 14], [13556, 13724, -1, 16, 6, 20, [1, 0, 3, 2], 6, 13], [13880, 14234, 1, 34, 5, 34, [0, 1, 0, 3, 6], 5, 15], [13880, 14234, -1, 34, 5, 34, [0, 1, 6, 0, 3], 5, 14],
  [14234, 17000, 1, 26, 5, 34, [0, 0, 1, 0, 6, 3], 9, 18], [14234, 17000, -1, 34, 5, 44, [0, 0, 1, 0, 6, 1, 3], 7, 15], [14234, 17000, -1, 12, 44, 90, [0, 0, 1], 10, 16], [14234, 16300, 1, 12, 34, 80, [0, 0, 1], 11, 18],
  [15585, 15650, 1, 30, 3, 12, [1, 3, 1], 3, 9],
];
// v31 — Porte Dauphine → Porte de Saint-Ouen
VEG.push(
  [17000, 17440, 1, 26, 5, 34, [0, 1, 1, 0, 3], 9, 17], [17000, 17560, -1, 30, 6, 44, [0, 1, 6, 1, 3], 6, 13], [17000, 17560, -1, 10, 44, 90, [0, 0, 1], 10, 15], [17440, 17570, 1, 22, 6, 24, [1, 0, 6, 2], 9, 16],
  [17618, 17780, 1, 26, 9, 34, [1, 0, 3, 1], 6, 15], [17618, 17780, -1, 22, 14, 40, [0, 1, 0], 9, 14], [17841, 17920, 1, 12, 6, 20, [5, 1, 0], 6, 10], [17618, 17780, 1, 130, 1.8, 13, [3, 3, 3, 5], 2, 5], [17618, 17780, -1, 60, 2, 12, [3, 3, 5], 2, 4], [18438, 18560, -1, 60, 2, 12, [3, 3, 3, 5], 2, 4], [18774, 18905, -1, 90, 2.5, 13, [3, 3, 3, 5], 2, 5],
  [19309, 19464, 1, 70, 2.5, 11, [3, 3, 5, 3], 2, 4], [19309, 19464, -1, 70, 2, 12, [3, 3, 3, 5], 2, 4], [20044, 20152, -1, 80, 2, 12, [3, 3, 3, 5], 2, 4], [20214, 20345, -1, 60, 2, 9, [3, 3, 5], 2, 4], [17262, 17440, 1, 50, 2, 9, [3, 3, 1], 2, 5], [17183, 17560, -1, 26, 5, 16, [3, 3, 6], 2, 5],
  [18009, 18108, 1, 8, 6, 14, [0, 5], 6, 9], [18150, 18320, -1, 11, 10, 22, [0, 0, 1], 8, 13],
  [18200, 18330, 1, 14, 5, 16, [0, 0], 11, 16], [18347, 18440, 1, 16, 5, 14, [4, 4, 0], 14, 21], [18347, 18560, -1, 26, 6, 34, [0, 2, 0, 1, 3], 7, 14], [18774, 18905, -1, 30, 6, 34, [2, 1, 0, 3, 5], 6, 14], [18774, 18990, 1, 14, 6, 14, [0, 0], 11, 15],
  [19309, 19464, 1, 44, 5, 30, [1, 0, 1, 3, 6], 6, 14], [19309, 19464, -1, 34, 8, 34, [2, 0, 6, 3, 1], 5, 12], [19990, 20155, 1, 16, 5, 14, [0, 0], 12, 17], [19990, 20155, -1, 24, 9, 24, [0, 0, 1, 3], 9, 14],
  [20210, 20340, 1, 6, 4, 8, [1, 5], 5, 7], [20210, 20436, -1, 17, 9, 26, [4, 1, 0, 3], 7, 14], [20540, 20790, -1, 13, 6, 16, [0], 12, 16], [20740, 20880, 1, 14, 6, 14, [0, 0], 13, 17],
  [20980, 21060, 1, 14, 8, 22, [0, 1], 12, 15], [21110, 21180, 1, 10, 6, 18, [4, 0], 14, 19], [21245, 21850, 1, 17, 5, 13, [0, 0, 6, 0], 13, 18], [21245, 21850, 1, 14, 13, 34, [0, 1, 0], 10, 15], [21290, 21440, -1, 9, 14, 26, [0, 6], 12, 15],
  [22000, 22330, -1, 8, 8, 16, [0, 0, 1], 11, 16], [22660, 22960, 1, 17, 6, 20, [0, 1, 0], 13, 20], [22810, 22980, -1, 9, 10, 20, [0, 6], 11, 15], [22960, 23150, 1, 14, 5, 14, [1, 0], 13, 18],
);
// v32 — Montmartre → la Chapelle → Aubervilliers
VEG.push(
  [23050, 23250, 1, 14, 3.5, 12, [0, 1, 0], 14, 19], [23250, 23335, 1, 10, 5, 16, [1, 0], 12, 16], [23335, 23470, 1, 15, 5, 18, [2, 2, 2, 4], 12, 16], [23640, 23735, 1, 7, 6, 14, [4, 1], 11, 15], [23742, 23836, 1, 12, 3, 7, [6, 1, 2], 9, 13], [23836, 24022, 1, 20, 3.5, 15, [0, 6, 0], 13, 18], [24022, 24115, 1, 10, 5, 20, [6, 0], 14, 19],
  [24520, 24740, 1, 13, 14, 60, [1, 0, 3], 7, 12], [24520, 24740, -1, 13, 12, 60, [1, 0, 3], 7, 12], [24752, 24936, 1, 24, 2.6, 18, [0, 1, 0], 11, 17], [24936, 25120, 1, 13, 3.2, 6, [0], 12, 16], [24936, 25262, 1, 12, 18, 40, [0, 1], 9, 14], [25120, 25262, 1, 20, 3, 9, [0, 1, 0], 11, 15], [25120, 25262, 1, 40, 2.4, 8, [3], 1, 2], [25262, 25495, 1, 13, 6, 18, [0, 1, 5], 9, 14], [25262, 25345, 1, 80, 1.9, 4.4, [3], 1, 2],
  [25625, 25900, 1, 18, 5, 22, [1, 2, 4, 0, 5], 6, 14],
  [23040, 23260, -1, 11, 7, 20, [0, 1], 12, 16], [23262, 23450, -1, 16, 7, 20, [0, 0], 13, 17], [23450, 23760, -1, 12, 8, 20, [0, 1], 11, 15], [23836, 23985, -1, 17, 6, 16, [6, 0], 12, 16], [24010, 24190, -1, 8, 8, 18, [6, 0], 13, 16], [24752, 25110, -1, 22, 4, 22, [0, 0, 1], 11, 16], [25110, 25262, -1, 14, 5, 16, [0, 4, 0], 12, 17], [25262, 25495, -1, 14, 6, 13, [0], 12, 16], [25625, 25900, -1, 12, 7, 14, [0], 8, 11],
);
for (const [a, b, sd, dens, d0, d1, ks, h0, h1] of VEG) { const rnd = a >= 23000 ? rndC : a >= 17000 ? rndB : rnd0; const n = Math.round((b - a) * dens / 100); for (let i = 0; i < n; i++) { const s = a + (i + rnd()) * (b - a) / n, la = (sd > 0 ? edgeR(s) : edgeL(s)) + d0 + (d1 - d0) * Math.pow(rnd(), 1.15), k = ks[Math.floor(rnd() * ks.length)]; const h = k === 3 ? 1.1 + rnd() * 1.8 : h0 + (h1 - h0) * rnd(); addT(s, sd * la, k, h, k === 3 ? 1.1 : 3.2); } }
for (const [a, b, w] of [[17270, 17436, .8], [17619, 17779, 1], [19310, 19462, .9], [25266, 25492, .9]]) for (let s = a; s < b; s += 1.15) for (const q of ramps.at(s, hAt(s))) { // v31 : végétation des talus entre chaussée et bretelles
  if (q.parallel || q.g < 3.4 || (s > 23000 ? rndC : rndB)() > w) continue; const rndB0 = s > 23000 ? rndC : rndB; const u0 = t.mainEdgeAt(s) + q.ref + 1.9, u1 = t.mainEdgeAt(s) + q.gap - 1.5; if (u1 - u0 < .6) continue; const la = u0 + (u1 - u0) * rndB0(), big = rndB0() < .09 && u1 - u0 > 6, [x, z] = w2(s, la); TR.push([s, x, z, big ? 1 : 3, big ? 5 + rndB0() * 3 : 1 + rndB0() * 1.7, la]); }
for (const l of T.V) { const f = l.split('|'); if (!/^zone|^haie/.test(f[0])) continue; const v = f[4].split(' ').map(Number), P = []; for (let k = 0; k < v.length; k += 2) P.push([v[k], v[k + 1]]); if (P.length < 4) continue; const xs = P.map((q) => q[0]), zs = P.map((q) => q[1]), x0 = Math.min(...xs), x1 = Math.max(...xs), z0 = Math.min(...zs), z1 = Math.max(...zs); const step = /Haie/.test(f[1]) ? 5.5 : 9; for (let x = x0; x < x1; x += step) for (let z = z0; z < z1; z += step) { const X = x + rnd() * step, Z = z + rnd() * step; if (!pip(P, X, Z)) continue; const [s, la] = toGame(X, Z); if (Math.abs(la) > 85) continue; addT(s, la, pickK(rnd()), 7 + rnd() * 8, 4); } }
function pickK(r) { return r < .5 ? 0 : r < .8 ? 1 : r < .9 ? 6 : 3; }
for (let s = 12185; s < 12352; s += 27) { const [x, z] = w2(s, 0); TR.push([s, x, z, 0, 13, 0]); }      // platanes plantés dans le TPC (Porte de Saint-Cloud)
for (let s = 20548; s < 20800; s += 16.5) { const [x, z] = w2(s, 0); TR.push([s, x, z, 0, 11 + (s * 7 % 4), 0]); }      // … et entre le pont-rail et la Porte de Clichy
for (let s = 25092; s < 25296; s += 14) { const [x, z] = w2(s, 0); TR.push([s, x, z, 0, 11 + (s * 5 % 4), 0]); }      // … et avant la Porte d'Aubervilliers
// ---------- écriture ----------
B.sort((a, b) => a.s - b.s); TR.sort((a, b) => a[0] - b[0]);
const r1 = (v) => Math.round(v * 10); const styles = [...new Set(B.map((b) => JSON.stringify(b.st)))];
const bl = B.map((b) => [Math.round(b.s), Math.round(b.m), r1(b.h), styles.indexOf(JSON.stringify(b.st)), b.P.flatMap((q, i) => (i ? [r1(q[0]) - r1(b.P[i - 1][0]), r1(q[1]) - r1(b.P[i - 1][1])] : [r1(q[0]), r1(q[1])]))]);
const tr = TR.map((q) => [Math.round(q[0]), r1(q[1]), r1(q[2]), q[3], r1(q[4])]).flat();
const rd = RD.map(([w, c]) => [w, c.flatMap((q) => [r1(q[0]), r1(q[1]), Math.round(q[2])])]);
fs.writeFileSync(ROOT + '/js/real-data.js', `// généré par tools/real/build_data.mjs — IGN BD TOPO®/RGE ALTI® (Licence Ouverte 2.0) ; arbres : Ville de Paris (ODbL)
export const REAL_ZONE = [${S0}, ${S1}];
export const REAL_ELEV = { s0: ${M0}, step: 10, h: [${H.map((v) => +v.toFixed(2)).join(',')}] };
export const REAL_STYLES = [${styles.join(',')}];
export const REAL_BLD = ${JSON.stringify(bl)};
export const REAL_TREES = [${tr.join(',')}];   // s, x·10, z·10, essence, h·10
export const REAL_ROADS = ${JSON.stringify(rd)};
`);
console.log({ bat: B.length, drop, moved, arbres: TR.length, nParis, routes: RD.length, ko: fs.statSync(ROOT + '/js/real-data.js').size >> 10 });
console.log('profil', G.map((s, i) => (i % 20 ? '' : s + ':' + H[i].toFixed(1))).filter(Boolean).join(' '));
console.log('décalages', G.map((s, i) => (i % 60 ? '' : s + ':' + shL[i].toFixed(1) + '/' + shR[i].toFixed(1))).filter(Boolean).join(' '));

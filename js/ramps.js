// Bretelles réelles (géométrie paramétrique) — module autonome (v30), partagé par le monde et les outils de génération
import { CFG } from './config.js';
import { wrap, lerp, smoothstep } from './utils.js';
import { BRET, WEAVE } from './bretelles53.js';
import { PROF } from './bretelles-prof.js';
const LW = CFG.LANE_WIDTH;

// ---------- bretelles réelles : relevé v53 (orthophoto IGN + BD TOPO), une par une ----------
// r.n : pointe du musoir · r.b : nez du muret · B = |b − n| · au-delà de n, profil PROF (écart g, largeur w, montée f)
export class Ramps {
  constructor(track) {
    this.track = track;
    this.list = [];
    this.byK = new Map();
    if (track.lyon) return;
    for (const j of track.junctions) {
      const K = Math.round(j.s), b = BRET[K], P = PROF[K];
      if (!b || !P) continue;
      const X = j.kind === 'X', B = Math.abs(b.b - b.n), W = b.w || LW;
      const par = Math.max(8, Math.abs(b.n - (b.S ?? b.o))), taper = b.S ? 1 : X ? Math.min(32, par * 0.55) : par * 0.88;
      const r = { j, K, d: b, kind: j.kind, W, target: P.T, n: b.n, b: b.b, B, P, st: P.D / (P.g.length - 1), par: par - taper, taper, div: P.D, G: P.g[P.g.length - 1],
        s0: X ? b.n - par - (b.S ? 6 : 0) : b.n - P.D, s1: X ? b.n + P.D : b.n + par + (b.S ? 6 : 0) };
      r.En = track.mainEdgeAt(b.n);
      this.list.push(r); this.byK.set(K, r);
    }
    // entrecroisements relevés : la file de l'entrée court jusqu'à la sortie suivante
    for (const [e, x, w] of WEAVE) this.list.push({ kind: 'W', W: w, s0: this.byK.get(e).n, s1: this.byK.get(x).n });
  }
  // géométrie brute d'une bretelle en s : { g, w, hr, t, vv, phys } (vv > 0 au-delà de la pointe du musoir)
  raw(r, s, hMain) {
    const L = this.track.length;
    if (r.kind === 'W') { const u = wrap(s - r.s0, L); return u <= r.s1 - r.s0 ? { g: 0, w: r.W, hr: hMain, t: 0, vv: 0, phys: false, pave: false } : null; }
    let vv = r.kind === 'X' ? s - r.n : r.n - s;
    if (vv > L / 2) vv -= L; else if (vv < -L / 2) vv += L;
    if (vv > r.div || vv < -r.par - r.taper - (r.d.S ? 6 : 0)) return null;
    if (vv <= 0) {
      let w = r.W;
      if (r.d.S) { const k = r.K === 3978 ? smoothstep(3946, 3990, s) : 1; w = (r.kind === 'X' ? s < r.d.S : s >= r.d.S) ? 0.06 : r.W > LW ? LW + (r.W - LW) * k : r.W; }
      else if (vv < -r.par) w = r.W * smoothstep(-r.par - r.taper, -r.par, vv);
      return w < 0.05 ? null : { g: 0, w, hr: hMain, t: 0, vv, phys: false, pave: false };
    }
    const P = r.P, x = vv / r.st, i = Math.min(P.g.length - 2, Math.floor(x)), u = x - i;
    const f = lerp(P.f[i], P.f[i + 1], u);
    let g = lerp(P.g[i], P.g[i + 1], u);
    if (vv <= r.B) g = r.d.g * Math.pow(vv / r.B, r.B > 60 ? 1.15 : 1);   // musoir peint : bord net jusqu'au nez du muret
    return { g: g + r.En - this.track.mainEdgeAt(s), w: lerp(P.w[i], P.w[i + 1], u), hr: hMain + (r.target - hMain) * f, t: vv / r.div, vv, phys: vv >= r.B - 0.5, pave: vv < r.B + 6 };
  }
  // bretelles actives en s, de la plus proche à la plus éloignée : [{gap, w, hr, parallel, r, ref, mid, room, phys}]
  at(s, hMain) {
    const out = [];
    for (const r of this.list) { const q = this.raw(r, s, hMain); if (q) { q.r = r; q.parallel = q.vv <= 0; out.push(q); } }
    if (!out.length) return out;
    out.sort((a, b) => (a.parallel ? -1 : a.g) - (b.parallel ? -1 : b.g));
    const res = [];
    let ref = 0, refH = hMain;   // bord et cote de ce qui précède (chaussée, voie accolée ou bretelle plus proche)
    for (const o of out) {
      const last = res[res.length - 1];
      if (o.parallel && last && last.parallel) { last.w = Math.max(last.w, o.w); if (last.r.kind === 'W') last.r = o.r; ref = Math.max(ref, last.w); continue; }
      o.gap = o.parallel ? 0 : ref > 0.1 ? Math.max(o.g, ref + 1.7) : o.g;
      o.ref = ref; o.refH = refH; o.room = o.gap - ref; o.pw = 0;
      // séparation : au milieu d'un interstice étroit, au bord de la chaussée quand il s'élargit ; le long d'une entrée hachurée, le muret longe la chaussée
      const h = o.r.d?.h || 0, k = !o.parallel && h ? 1 - smoothstep(h + 4, h + 28, o.vv - o.r.B) : 0;
      o.hach = !o.parallel && h > 0 && o.vv - o.r.B < h + 6;   // bande hachurée : enrobé jusqu'au muret
      o.mid = ref + Math.min(o.room * 0.5, lerp(1.6, 0.95, k));
      ref = Math.max(ref, o.gap + o.w); if (!o.parallel) refH = o.hr;
      res.push(o);
    }
    return res;
  }
  // géométrie d'UNE bretelle en s (pour les PNJ qui l'empruntent) ; null hors bretelle
  one(r, s, hMain) {
    const q = this.raw(r, s, hMain);
    if (!q) return null;
    if (q.vv > 0) { const o = this.at(s, hMain).find((p) => p.r === r); if (o) return o; }
    q.gap = q.g; q.r = r; q.parallel = q.vv <= 0; q.pw = 0; q.ref = 0; q.refH = hMain; q.room = q.g; q.mid = q.g * 0.5;
    return q;
  }
  // séparation physique (muret, mur, talus) présente ? — sinon musoir peint ou voie accolée
  hasSep(o) { return !!o && !o.parallel && o.phys && o.room >= 1.3; }
  // v17 : position latérale (depuis le bord de la chaussée principale) de l'obstacle qui sépare
  // la chaussée d'une bretelle divergente : DBA en pied de talus (rive en talus, bretelle haute)
  // ou mur/DBA à mi-interstice. null tant que la bretelle est accolée (pas encore de séparation).
  sepOff(o, s, hMain, list = null) {
    if (!this.hasSep(o)) return null;
    return this.talusSep(o, s, hMain, list) ? o.ref + 0.55 : o.mid;
  }
  // séparation en DBA de pied de talus (rive en talus, bretelle qui monte) — seulement pour la bretelle la
  // plus proche (sinon la DBA couperait l'autre)
  talusSep(o, s, hMain, list = null) {
    if (!this.hasSep(o) || o.hach) return false;
    if (o.room < 2.8 + Math.max(0, o.hr - hMain) * 1.2) return false;   // v53 : pas la place d'un talus → mur
    const sv = this.track.survey ? this.track.survey.side(s, 1) : null;
    const inner = (list || this.at(s, hMain)).some((q) => q !== o && !q.parallel && q.gap < o.gap);
    if (s > 33580 && s < 33815) return false;   // v39 : mur maçonné à balustrade d'un bout à l'autre (Vincennes)
    if ((s > 25725 && s < 25871) || (s > 31080 && s < 31246) || (s > 31396 && s < 31645) || (s > 32465 && s < 32612)) return !inner;   // v33 : écran acoustique en bord de chaussée (Aubervilliers) · v35 : muret continu à Bagnolet et Montreuil
    return !inner && o.hr - hMain > 1.5 && !!sv && sv.wall === 'talus';
  }
  // demi-épaisseur de la séparation (DBA / mur) entre chaussée et bretelle
  get SEPW() { return 0.25; }
  // v22 : dispositif de retenue réellement construit en rive droite (cf. buildSide) au droit de s :
  //   R : bord extérieur roulable (chaussée + bretelles accolées), face : nu du dispositif côté
  //   chaussée, c : marge centre-véhicule (demi-largeur « gabarit » half = largeur/2 − 0,18) →
  //   butée = R + c − half. DBA : talon à R+0,55, le pneu vient lécher le talon ;
  //   glissière en W : lisse à R+0,70 (la carrosserie la touche) ; parapet de viaduc vertical R+0,60.
  barrier(s, hMain = this.track.elevationAt(s), list = this.at(s, hMain)) {
    const t = this.track, Em = t.mainEdgeAt(s);
    let R = Em, RH = hMain;
    for (const o of list) if (Em + o.gap + o.w >= R) { R = Em + o.gap + o.w; RH = o.hr; }
    const cover = !!t.coverAt(s);
    const via = !!t.onViaduct(s) && hMain > 2 && RH > 2;
    const trench = RH < -0.35 || cover;
    let kind = 'dba';
    if (!trench && via) kind = 'parapet';
    else if (!trench) {
      const sv = t.survey ? t.survey.side(s, 1) : null;
      const scr = sv ? (sv.screen || (sv.wall === 'talus' ? 'talus' : 'grilleVerte')) : null;
      if (scr === 'glissiere') kind = 'glissiere';
    }
    const off = { dba: 0.55, glissiere: 0.70, parapet: 0.60 }[kind];
    const c = { dba: 0.40, glissiere: 0.44, parapet: 0.34 }[kind];   // ≈ 5 cm de garde (tolérance du maillage par rangées de 5 m)
    return { R, RH, kind, face: R + off, c };
  }
  // v22 : butée latérale droite du gabarit sur la chaussée principale — partagée par le joueur, les
  // événements et le contrôle de gabarit (tools/clearscan.py). Plus de mur invisible : on roule sur
  // la bande dérasée / BAU jusqu'au dispositif de retenue réel, ou jusqu'à la séparation d'une
  // bretelle divergente (DBA en pied de talus ou mur) ; le musoir peint (zébras) est franchissable.
  mainMax(s, half, hMain = this.track.elevationAt(s)) {
    const Em = this.track.mainEdgeAt(s);
    const list = this.at(s, hMain);
    const B = this.barrier(s, hMain, list);
    let lim = B.R + B.c - half;
    for (const o of list) {
      if (o.parallel) continue;
      const sep = this.sepOff(o, s, hMain, list);
      if (sep == null) continue;
      // DBA de pied de talus (talon à sep) ou mur vertical épais (nu à sep − SEPW)
      const c = this.talusSep(o, s, hMain, list) ? sep - 0.15 : sep - this.SEPW - 0.35;
      lim = Math.min(lim, Em + c - half);
    }
    return Math.max(lim, Em - 0.72);
  }
  // v22 : butée gauche (DBA du TPC, éventuellement élargi) : talon de la DBA à mh + 0,31
  medianHalfAt(s) {
    let k = 0;
    const sv = this.track.survey;
    if (sv) for (const ds of [-36, -24, -12, 0, 12, 24, 36]) k += sv.wideMedian(s + ds) ? 1 : 0;
    return 0.8 * smoothstep(0, 1, k / 7);
  }
  mainMin(s, half) {
    return this.medianHalfAt(s) + 0.31 + 0.27 + half;   // pneu ~ 15 cm du talon (supports de panneaux sur le TPC)
  }
  // butée gauche sur une bretelle séparée (joueur engagé sur la bretelle)
  rampMin(o, s, hMain, half) {
    const Em = this.track.mainEdgeAt(s);
    const sep = this.sepOff(o, s, hMain);
    if (sep == null) return -Infinity;
    // bande dérasée côté musoir limitée à 0,6 m : on ne roule pas dans l'interstice (remblais, murs)
    return Em + (this.talusSep(o, s, hMain) ? o.gap - 0.35 : Math.max(sep + this.SEPW, o.gap - 0.6)) + 0.12 + half;
  }
  // bord extérieur de tout ce qui est roulable à droite (chaussée + bretelles) — r.R des rangées
  outerEdge(s, hMain = this.track.elevationAt(s)) {
    let e = this.track.mainEdgeAt(s);
    const Em = e;
    for (const o of this.at(s, hMain)) e = Math.max(e, Em + o.gap + o.w);
    return e;
  }
  // largeur praticable supplémentaire à droite (voies parallèles) — pour le joueur
  parallelWidth(s, hMain = 0) {
    let w = 0;
    for (const o of this.at(s, hMain)) if (o.parallel) w = Math.max(w, o.w);
    return w;
  }
}


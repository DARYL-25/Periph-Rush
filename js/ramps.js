// Bretelles réelles (géométrie paramétrique) — module autonome (v30), partagé par le monde et les outils de génération
import { CFG } from './config.js';
import { wrap, lerp, smoothstep } from './utils.js';
const LW = CFG.LANE_WIDTH;

// ---------- bretelles réelles (géométrie paramétrique) ----------
export class Ramps {
  constructor(track) {
    this.track = track;
    const L = track.length;
    this.list = [];
    const J = track.junctions;
    for (const j of J) {
      const W = LW * Math.min(Math.max(j.lanes, 1), 2);
      const h = track.elevationAt(j.s);
      const target = Math.abs(h) > 2 ? 0 : track.elevationAt(j.kind === 'X' ? j.s + 240 : j.s - 240);   // v30 : bretelle à niveau → elle suit la chaussée
      if (j.kind === 'X') {
        const taper = 60, par = j.lanes > 1 ? 110 : 80, div = 240;
        this.list.push({ j, kind: 'X', W, target, taper, par, div, G: 12 + W, s0: j.s - par - taper, s1: j.s + div });
      } else {
        const taper = 70, par = 100, div = 240;
        this.list.push({ j, kind: 'E', W, target, taper, par, div, G: 12 + W, s0: j.s - div, s1: j.s + par + taper });
      }
    }
    // entrecroisements : entrée suivie d'une sortie à moins de 420 m → voie continue
    const sorted = [...J].sort((a, b) => a.s - b.s);
    for (let i = 0; i < sorted.length; i++) {
      const e = sorted[i], x = sorted[(i + 1) % sorted.length];
      const d = wrap(x.s - e.s, L);
      if (e.kind === 'E' && x.kind === 'X' && d < 420) this.list.push({ kind: 'W', W: LW, s0: e.s, s1: e.s + d });
    }
  }
  // bretelles actives en s : [{gap, w, hr, parallel, r}]
  at(s, hMain) {
    const L = this.track.length, out = [];
    for (const r of this.list) {
      const u = wrap(s - r.s0, L);
      if (u > wrap(r.s1 - r.s0, L)) continue;
      let gap = 0, w = r.W, hr = hMain, t = 0;
      if (r.kind === 'W') { out.push({ gap: 0, w, hr, parallel: true, r, t: 0 }); continue; }
      if (r.kind === 'X') {
        const v = s - r.j.s; const vv = v < -L / 2 ? v + L : v > L / 2 ? v - L : v;
        if (vv < -r.par) w = r.W * smoothstep(-r.par - r.taper, -r.par, vv);
        else if (vv > 0) {
          t = vv / r.div;
          gap = r.G * (0.5 - 0.5 * Math.cos(Math.PI * Math.min(t, 1)));
          hr = lerp(hMain, r.target, smoothstep(0.12, 0.95, t));
        }
      } else {
        const v = r.j.s - s; const vv = v < -L / 2 ? v + L : v > L / 2 ? v - L : v; // >0 avant la jonction
        if (vv < -r.par) w = r.W * smoothstep(-r.par - r.taper, -r.par, vv);
        else if (vv > 0) {
          t = vv / r.div;
          gap = r.G * (0.5 - 0.5 * Math.cos(Math.PI * Math.min(t, 1)));
          hr = lerp(hMain, r.target, smoothstep(0.12, 0.95, t));
        }
      }
      if (w < 0.05) continue;
      out.push({ gap, w, hr, parallel: gap < 0.35, r, t });
    }
    // v17 : une bretelle qui diverge alors qu'une voie parallèle (accélération / entrecroisement) existe
    // encore s'écarte depuis le bord EXTÉRIEUR de cette voie (avant : séparations au milieu de la voie)
    let pw = 0;
    for (const o of out) if (o.parallel) pw = Math.max(pw, o.w);
    for (const o of out) { o.g = o.gap; o.pw = o.parallel ? 0 : pw; o.gap += o.pw; o.mid = o.pw + o.g * 0.5; }
    out.sort((a, b) => a.gap - b.gap);
    // fusion des voies parallèles superposées (entrecroisement + bretelle)
    const merged = [];
    for (const o of out) {
      const last = merged[merged.length - 1];
      if (last && last.parallel && o.parallel) { last.w = Math.max(last.w, o.w); continue; }
      merged.push(o);
    }
    // séparation de chaque bretelle divergente : à mi-chemin entre le bord extérieur de ce qui est
    // plus près de la chaussée (voie parallèle, autre bretelle) et son propre bord intérieur
    let ref = pw;
    for (const o of merged) {
      if (o.parallel) continue;
      o.ref = ref; o.mid = (ref + o.gap) * 0.5; o.room = o.gap - ref;
      ref = Math.max(ref, o.gap + o.w);
    }
    return merged;
  }
  // géométrie d'UNE bretelle en s (pour les PNJ qui l'empruntent) ; null hors bretelle
  one(r, s, hMain) {
    const L = this.track.length;
    const u = wrap(s - r.s0, L);
    if (u > wrap(r.s1 - r.s0, L)) return null;
    let gap = 0, w = r.W, hr = hMain, t = 0;
    if (r.kind === 'W') return { gap, w, hr, t, parallel: true };
    const v = r.kind === 'X' ? s - r.j.s : r.j.s - s;
    const vv = v < -L / 2 ? v + L : v > L / 2 ? v - L : v;
    if (vv < -r.par) w = r.W * smoothstep(-r.par - r.taper, -r.par, vv);
    else if (vv > 0) {
      t = vv / r.div;
      gap = r.G * (0.5 - 0.5 * Math.cos(Math.PI * Math.min(t, 1)));
      hr = lerp(hMain, r.target, smoothstep(0.12, 0.95, t));
    }
    let g = gap, pw = 0, mid = gap * 0.5, ref = 0, room = gap;
    if (gap >= 0.35) { // même décalage que at() (voie parallèle / autre bretelle plus proche)
      const q = this.at(s, hMain).find((o) => o.r === r);
      if (q) { gap = q.gap; pw = q.pw; mid = q.mid; ref = q.ref; room = q.room; }
    }
    return { gap, g, pw, mid, ref, room, w, hr, t, vv, parallel: g < 0.35 };
  }
  // v17 : position latérale (depuis le bord de la chaussée principale) de l'obstacle qui sépare
  // la chaussée d'une bretelle divergente : DBA en pied de talus (rive en talus, bretelle haute)
  // ou mur/DBA à mi-interstice. null tant que la bretelle est accolée (pas encore de séparation).
  sepOff(o, s, hMain, list = null) {
    if (o.parallel || o.g < 1.3 || o.room < 1.3) return null;
    return this.talusSep(o, s, hMain, list) ? o.ref + 0.55 : o.mid;
  }
  // séparation en DBA de pied de talus (rive en talus, bretelle qui monte) — seulement pour la bretelle la
  // plus proche (sinon la DBA couperait l'autre)
  talusSep(o, s, hMain, list = null) {
    if (o.parallel || o.g < 1.3 || o.room < 1.3) return false;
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
      if (o.parallel || o.g < 1.3) continue;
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


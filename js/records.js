// ============================================================
// Périph' Rush — v95 : records, session entre amis, contre-la-montre avec fantôme, défis par lien
//  • Records : tableaux « all time » (gardés sur l'appareil) et « session » (le temps de la partie, on se passe le téléphone) ;
//    les tableaux portent des identifiants stables et passent par un « service » : il suffira d'en brancher un autre
//    (Game Center, Play Jeux) avec publier() et classement() ;
//  • Chrono : 5 km, 10 km ou un tour, contre le meilleur temps de la session, le record all time ou un ami.
// ============================================================
import { clamp, wrap, loopDelta } from './utils.js';

const CLE = 'periph-rush-records-v1', CLE_S = 'periph-rush-session-v1', PAS = 2; // un point de trace toutes les 2 s
export const DISTANCES = [['5', '5 KM'], ['10', '10 KM'], ['tour', '1 TOUR']];
export const fmtT = (t) => { const d = Math.max(0, Math.round(t * 10)), m = Math.floor(d / 600); return `${m}:${String(Math.floor(d / 10) % 60).padStart(2, '0')},${d % 10}`; };
export const ech = (s) => String(s).replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
export const nomPropre = (s) => String(s || '').replace(/[\u0000-\u001f<>~]/g, '').trim().slice(0, 14);

const lire = (st, k) => { try { return JSON.parse(st.getItem(k)) || null; } catch (e) { return null; } };
const ecrire = (st, k, v) => { try { st.setItem(k, JSON.stringify(v)); } catch (e) { /* stockage plein ou refusé */ } };

// service de classement de l'appareil ; même forme attendue pour un service en ligne
class ServiceLocal {
  constructor() { this.nom = 'appareil'; this.t = lire(localStorage, CLE) || {}; }
  publier(id, e, croissant) { const l = this.t[id] ||= []; l.push(e); l.sort((a, b) => (croissant ? a.v - b.v : b.v - a.v)); l.length = Math.min(l.length, 10); ecrire(localStorage, CLE, this.t); return l.indexOf(e); }
  classement(id) { return this.t[id] || []; }
}

export class Records {
  constructor() { this.services = [new ServiceLocal()]; this.s = lire(sessionStorage, CLE_S) || { joueurs: ['Moi'], actuel: 'Moi', t: {}, f: {} }; }
  get joueur() { return this.s.actuel; }
  garde() { ecrire(sessionStorage, CLE_S, this.s); }
  choisir(n) { n = nomPropre(n); if (!n) return; if (!this.s.joueurs.includes(n)) { if (this.s.joueurs.length >= 8) return; this.s.joueurs.push(n); } this.s.actuel = n; this.garde(); }
  nouvelleSession() { this.s = { joueurs: this.s.joueurs, actuel: this.s.actuel, t: {}, f: {} }; this.garde(); }
  // identifiants : score.<ville>.<trafic>   chrono.<ville>.<distance>.<trafic>.<départ>
  static score(ville, lv) { return `score.${ville}.${lv}`; }
  static chrono(ville, dist, lv, depart) { return `chrono.${ville}.${dist}.${lv}.${depart}`; }
  // renvoie { total, session } : rang obtenu (0 = premier, -1 = hors tableau)
  ajouter(id, v, car, trace = null) {
    const cr = id.startsWith('chrono'), e = { v, n: this.joueur, c: car, d: Date.now() }, ls = this.s.t[id] ||= [];
    let total = -1; for (const s of this.services) { const r = s.publier(id, { ...e, ...(trace ? { f: trace } : {}) }, cr); if (s === this.services[0]) total = r; }
    if (trace) { const l = this.services[0].classement(id); l.forEach((q, i) => { if (i) delete q.f; }); this.menage(); }   // seul le meilleur garde sa trace
    const es = { ...e, ...(trace ? { f: trace } : {}) }; ls.push(es); ls.sort((a, b) => (cr ? a.v - b.v : b.v - a.v)); ls.length = Math.min(ls.length, 20); ls.forEach((q, i) => { if (i) delete q.f; }); this.garde();
    return { total, session: ls.indexOf(es) };
  }
  menage() { const t = this.services[0].t, k = Object.keys(t).filter((i) => t[i][0]?.f).sort((a, b) => t[b][0].d - t[a][0].d); for (const i of k.slice(24)) delete t[i][0].f; ecrire(localStorage, CLE, t); }
  total(id) { return this.services[0].classement(id); }
  session(id) { return this.s.t[id] || []; }
}

// ---------- trace d'une course : distance et place sur la chaussée, deux octets par point ----------
const b64 = (u) => btoa(String.fromCharCode(...u)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
export function coder(pts) { const u = []; let d = 0; for (const [x, l] of pts) { const q = clamp(Math.round((x - d) * 2), 0, 255); d += q / 2; u.push(q, clamp(Math.round((l + 6) * 8), 0, 255)); } return b64(u); }
export function decoder(s) { try { const b = atob(s.replace(/-/g, '+').replace(/_/g, '/')), r = []; let d = 0; for (let i = 0; i + 1 < b.length; i += 2) { d += b.charCodeAt(i) / 2; r.push([d, b.charCodeAt(i + 1) / 8 - 6]); } return r; } catch (e) { return []; } }

// ---------- défi envoyé à un ami : tout tient dans le lien ----------
export function lienDefi(d) { const c = ['1', d.ville, d.depart, d.dist, d.lv, Math.round(d.t * 10), nomPropre(d.nom), d.car, d.f].map((x) => encodeURIComponent(x)).join('~'); const u = new URL(location.href); u.search = `?ville=${d.ville}`; u.hash = 'defi=' + c; return u.href; }
export function lireDefi(txt) {
  const m = /defi=([^\s]+)/.exec(txt || ''); if (!m) return null;
  let p; try { p = m[1].split('~').map(decodeURIComponent); } catch (e) { return null; }
  const [v, ville, depart, dist, lv, t, nom, car, f] = p, T = +t / 10;
  if (v !== '1' || !['paris', 'lyon'].includes(ville) || !DISTANCES.some((q) => q[0] === dist) || ![0, 1, 2, 3].includes(+lv) || !(T > 20 && T < 36000) || !/^[\w-]{0,8000}$/.test(f || '') || !/^\w{1,20}$/.test(car || '')) return null;
  return { ville, depart: String(depart).slice(0, 40), dist, lv: +lv, t: T, nom: nomPropre(nom) || 'Un ami', car, f };
}

// ---------- contre-la-montre ----------
export class Chrono {
  constructor(game) { Object.assign(this, { game, T: game.T, track: game.track, a: null, opt: { dist: '5', ref: 'session' }, defi: null }); this.ville = this.track.lyon ? 'lyon' : 'paris'; this._p = {}; }
  get rec() { return this.game.ui.records; }
  get set() { return this.game.ui.prog.data.settings; }
  longueur(d) { return d === 'tour' ? this.track.length : +d * 1000; }
  // réglages de la course choisie : un défi impose le départ, la distance et le trafic
  course() { const D = this.opt.ref === 'ami' && this.defi, S = this.game.ui.starts, ok = (n) => S?.some((o) => o.name === n); const c = D ? { depart: ok(D.depart) ? D.depart : S[0].name, dist: D.dist, lv: D.lv } : { depart: ok(this.set.startPorte) ? this.set.startPorte : S?.[0].name, dist: this.opt.dist, lv: this.set.traffic ?? 1 }; c.id = Records.chrono(this.ville, c.dist, c.lv, c.depart); return c; }
  reference(c = this.course()) {
    if (this.opt.ref === 'ami') return this.defi ? { v: this.defi.t, n: this.defi.nom, c: this.defi.car, f: this.defi.f } : null;
    return (this.opt.ref === 'session' ? this.rec.session(c.id) : this.rec.total(c.id))[0] || null;
  }
  preparer() { const c = this.course(), r = this.reference(c); this.a = { ...c, r, t: 0, D: this.longueur(c.dist), tr: [], tn: 0, pts: r?.f ? decoder(r.f) : null, refu: this.opt.ref }; return this.a; }
  quitter() { this.a = null; this.retirer(); }
  retirer() { if (this.g) { this.game.scene.remove(this.g); this.g.traverse((o) => { if (o.isMesh && o.geometry?._f) o.geometry.dispose(); }); this.g = null; } }

  // voiture fantôme : le modèle de la course de référence, en transparence
  creer() {
    const T = this.T, F = this.game.player.factory, c = F.glb?.has(this.a.r.c) ? this.a.r.c : 'lutece', b = F.build(c, { forPlayer: true, color: 0x66ccff });
    this.mat ||= new T.MeshBasicMaterial({ color: 0x62c8ff, transparent: true, opacity: .34, depthWrite: false, toneMapped: false });
    b.group.traverse((o) => { if (o.isMesh) { o.material = this.mat; o.castShadow = o.receiveShadow = false; o.renderOrder = 3; } else if (o.isSprite || o.isLight) o.visible = false; }); for (const q of [b.brake, b.glows, ...(b.blinkers || [])]) if (q) q.visible = false;
    if (b.mesh.geometry) b.mesh.geometry._f = true; this.g = b.group; this.game.scene.add(this.g);
  }
  // place du fantôme à l'instant t, et temps qu'il avait à la distance d
  pos(t) { const P = this.a.pts, k = t / PAS, i = Math.floor(k); if (i >= P.length - 1) return null; const A = i < 0 ? [0, P[0][1]] : P[i], B = P[i + 1], u = k - i; return [A[0] + (B[0] - A[0]) * u, A[1] + (B[1] - A[1]) * (u * u * (3 - 2 * u))]; }
  temps(d) { const P = this.a.pts; let i = this.a.ci || 0; while (i < P.length - 2 && P[i + 1][0] < d) i++; this.a.ci = i; const A = P[i], B = P[i + 1]; return (i + clamp((d - A[0]) / Math.max(.1, B[0] - A[0]), 0, 1.5)) * PAS; }

  update(dt) {
    const a = this.a, G = this.game, p = G.player; if (!a || a.fini) return; const L = this.track.length, avant = a.t;
    if (a.t === 0) a.tr.push([0, p.lat]); a.t += dt;
    while (a.t >= (a.tn + 1) * PAS) { a.tn++; a.tr.push([p.distance, p.lat]); }
    if (p.distance >= a.D) { const k = clamp((p.distance - a.D) / Math.max(.01, p.v * dt), 0, 1); a.t = avant + dt * (1 - k); a.tr.push([a.D + p.v, p.lat]); return this.arrivee(); }
    if (a.pts?.length > 2) {
      a.ecart = p.distance > 30 ? a.t - this.temps(p.distance) : null;
      const q = this.pos(a.t); if (!q) { if (this.g) this.g.visible = false; return; } if (!this.g) this.creer();
      const s = wrap(p.startS + q[0], L), d = loopDelta(s, p.s, L); this.g.visible = Math.abs(d) < 450; if (!this.g.visible) return;
      const o = this._p; this.track.pointAt(s, o); const x = Math.abs(d) < 7 && Math.abs(q[1] - p.lat) < 2.2; this.mat.opacity += ((x ? .10 : .34) - this.mat.opacity) * Math.min(1, dt * 6);
      this.g.position.set(o.x + o.rx * q[1], o.y, o.z + o.rz * q[1]); this.g.rotation.set(0, Math.atan2(o.tx, o.tz), 0);
    }
  }
  arrivee() {
    const a = this.a; a.fini = true; const f = coder(a.tr), car = this.game.player.carId, mieux = a.r ? a.t < a.r.v : null, rang = this.rec.ajouter(a.id, Math.round(a.t * 10) / 10, car, f);
    this.dernier = { ville: this.ville, depart: a.depart, dist: a.dist, lv: a.lv, t: a.t, nom: this.rec.joueur, car, f }; this.retirer();
    const e = a.r ? Math.abs(a.t - a.r.v).toFixed(1).replace('.', ',') : null, qui = a.refu === 'ami' ? a.r?.n : a.refu === 'session' ? `le meilleur temps de la session${a.r ? ` (${a.r.n})` : ''}` : 'le record';
    const nom = DISTANCES.find((q) => q[0] === a.dist)[1].toLowerCase(), titre = a.refu === 'ami' && a.r ? (mieux ? 'DÉFI GAGNÉ' : 'DÉFI PERDU') : rang.total === 0 ? 'NOUVEAU RECORD' : a.refu === 'session' && rang.session === 0 && a.r ? 'MEILLEUR DE LA SESSION' : 'ARRIVÉE';
    this.game.finChrono({ ok: true, id: a.id, t: a.t, titre, gagne: mieux !== false, texte: `${this.rec.joueur} : ${fmtT(a.t)} sur ${nom}, départ ${a.depart}.${e ? ` ${mieux ? `${e} s de mieux que ${qui}` : `${e} s de plus que ${qui}`}.` : ''}` });
  }
  hud() { const a = this.a; if (!a) return null; const e = a.ecart, D = Math.max(0, a.D - this.game.player.distance);
    return { chrono: fmtT(a.t), etat: e != null ? `${e < 0 ? '−' : '+'}${Math.abs(e).toFixed(1).replace('.', ',')} s` : null, etatBas: e > 0, etatBon: e < 0, gps: { tag: 'ARRIVÉE', name: a.r ? `${ech(a.r.n)} ${fmtT(a.r.v)}` : DISTANCES.find((q) => q[0] === a.dist)[1], d: D, libre: true } }; }
}

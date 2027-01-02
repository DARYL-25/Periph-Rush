// ============================================================
// Périph' Rush — v86 : secours, police et patrouilleurs de la région lyonnaise,
// scènes d'accident telles qu'on les voit sur le boulevard Laurent-Bonnevay.
//  • patrouilleurs : DIR Centre-Est (orange) partout, sauf sur le périphérique nord,
//    qui a les siens (fourgon blanc à flèches rouges) ;
//  • accident : fourgon de patrouille loin en amont, panneau lumineux « ACCIDENT » relevé,
//    biseau de cônes, CRS en protection de biais, flèche allumée, véhicule de secours, épaves, dépanneuse.
// Modèles : tools/cars/lyonnais.py → assets/cars86/
// ============================================================
import { MS } from './config.js';
import { clamp, wrap, mergeGeoms, colorize, xform, pick, loopDelta } from './utils.js';

const MASTER = { kind: 'van', dims: [5.6, 2.01, 2.32], wb: 3.55, wr: 0.355, plateR: 0.55, plateF: 0.7, brakeY: 1.20, w: 0, feuxDe: 'patrol_van' };
const TRAFIC = { kind: 'van', dims: [5.18, 1.96, 1.96], wb: 3.22, wr: 0.345, plateR: 0.56, plateF: 0.62, brakeY: 1.10, w: 0, feuxDe: 'ambu' };
const SUV = { kind: 'suv', dims: [4.64, 1.86, 1.66], wb: 2.84, wr: 0.356, plateR: 0.47, plateF: 0.53, plateXF: 2.318, plateXR: 2.333, brakeY: 0.945, w: 0, feuxDe: 'police_pn' };
const B1 = { x: 0.62, y: 2.385, z: 0.45 }, B2 = { x: 0.42, y: 2.00, z: 0.44 }, B3 = { x: -0.05, y: 1.73, z: 0.38 };
export const CATALOGUE86 = {
  vsav69: { ...MASTER, name: 'Sapeurs-pompiers du Rhône', cols: [0xa5141c, 0xb5121a], emergency: 'pompiers', beacon: B1 },
  samu69: { ...MASTER, name: 'SAMU de Lyon', cols: [0xf0f1f2], emergency: 'samu', beacon: { x: 0.62, y: 2.40, z: 0.60 } },
  samu69_j: { ...MASTER, name: 'SAMU de Lyon', cols: [0xd8ea10], emergency: 'samu', beacon: B1 },
  smur_ly: { ...SUV, name: 'SMUR', cols: [0xd8ea10], emergency: 'samu', beacon: B3 },
  crs_auto: { ...SUV, name: 'CRS autoroutière', cols: [0x8d9094], emergency: 'police', beacon: B3 },
  crs_blanc: { ...TRAFIC, name: 'CRS', cols: [0xf0f1f2], emergency: 'police', beacon: B2 },
  ambu: { ...TRAFIC, name: 'Ambulance', cols: [0xf0f1f2] },
  dirce: { ...MASTER, name: 'Patrouilleur DIR Centre-Est', cols: [0xf07a14], beacon: { x: 0.62, y: 2.385, z: 0.30 } },
  autor: { ...MASTER, name: 'Patrouilleur du périphérique nord', cols: [0xf0f1f2], beacon: { x: 0.62, y: 2.385, z: 0.30 } },
  // v88 : autobus de l'agglomération (tools/cars/bus69.py), 12 m, trois ou deux portes
  bus_tcl: { name: 'Bus lyonnais', kind: 'bus', dims: [12.0, 2.55, 3.23], wb: 5.9, wr: 0.48, plateR: 0.70, plateF: 0.47, cols: [0xeceeef], w: 0 },
  bus_tcl2: { name: 'Bus lyonnais', kind: 'bus', dims: [12.0, 2.55, 3.12], wb: 5.9, wr: 0.48, plateR: 0.70, plateF: 0.47, cols: [0xeceeef], w: 0 },
};
export const IDS86 = Object.keys(CATALOGUE86);
export const URGENCES69 = ['vsav69', 'vsav69', 'vsav69', 'crs_auto', 'crs_auto', 'police', 'samu69', 'samu69_j', 'smur_ly', 'crs_blanc', 'pompiers'];
// périphérique nord : de Croix-Luizet / porte de Saint-Clair à la porte du Valvert
export const periphNord = (s) => s > 22360 && s < 31780;
export const patrouilleur = (s) => (periphNord(s) ? 'autor' : 'dirce');
// véhicules de service croisés dans le trafic ordinaire, sans urgence
export function service69(r, s) { return r < .010 ? 'ambu' : r < .019 ? patrouilleur(s) : r < .022 ? 'crs_auto' : r < .0235 ? 'crs_blanc' : r < .036 ? 'bus_tcl' : r < .044 ? 'bus_tcl2' : null; }

// tenues : haut, bas, gilet, bandes du bas, coiffe
const OUTFITS = {
  driver: { haut: 0x394150, bas: 0x28303f, gilet: 0xd8ef2c }, agent: { haut: 0xff5a0c, bas: 0xff5a0c, gilet: 0xff5a0c, bandes: true },
  crs: { haut: 0x131a33, bas: 0x131a33, gilet: 0xd6e83a, calot: 0x131a33 }, pompier69: { haut: 0x141824, bas: 0x141824, gilet: 0xd6e83a, bandes: true, casque: 0xcfd4d8 },
};
// silhouette habillée (~ 620 triangles) : bassin, buste galbé, épaules, coudes, mains, chaussures
function silhouette(T, o, pose, r) {
  const P = [], S = [0xe0b394, 0xc68e6a, 0x8d5a3b, 0xd9a684][(r() * 4) | 0], RE = 0xdfe3e6, ajout = (g, c, t) => P.push(colorize(T, xform(g, t || {}), c)), V = (x, y, z) => new T.Vector3(x, y, z), Y = V(0, 1, 0), Q = new T.Quaternion();
  const os = (a, b, r0, r1, c, n = 8) => { const d = b.clone().sub(a), g = new T.CylinderGeometry(r1, r0, d.length(), n, 1); g.applyQuaternion(Q.setFromUnitVectors(Y, d.normalize())); const m = a.clone().add(b).multiplyScalar(.5); ajout(g, c, { x: m.x, y: m.y, z: m.z }); };
  const boule = (p, q, c, sy = 1, sz = 1) => ajout(new T.SphereGeometry(q, 9, 7), c, { sy, sz, x: p.x, y: p.y, z: p.z }), h = (r() - .5) * .06;
  for (const s of [-1, 1]) { const ha = V(s * .088, .90, 0), ge = V(s * .100, .49, .03 + h * s), ch = V(s * .105, .09, h * s * 1.6); os(ha, ge, .088, .064, o.bas); os(ge, ch, .062, .050, o.bas); ajout(new T.BoxGeometry(.095, .085, .265), 0x15161a, { x: ch.x, y: .045, z: ch.z + .045 }); if (o.bandes) for (const [y, q] of [[.40, .062], [.27, .058]]) { const k = (y - .09) / .40; ajout(new T.CylinderGeometry(q + .004, q + .002, .05, 8, 1, true), RE, { x: ch.x + (ge.x - ch.x) * k, y, z: ch.z + (ge.z - ch.z) * k }); } }
  const buste = [[.150, .86], [.158, .96], [.150, 1.06], [.172, 1.22], [.186, 1.34], [.160, 1.43], [.075, 1.475]], tour = (pts, c, k = 1) => { const g = new T.LatheGeometry(pts.map(([x, y]) => new T.Vector2(x * k, y)), 14); ajout(g, c, { sz: .64 }); };
  tour(buste, o.haut); if (o.gilet) { tour(buste.slice(1, 6), o.gilet, 1.055); for (const y of [1.03, 1.18]) tour([[.162 + (y > 1.1 ? .010 : 0), y], [.166 + (y > 1.1 ? .012 : 0), y + .05]], RE, 1.075); for (const s of [-1, 1]) for (const z of [-1, 1]) ajout(new T.BoxGeometry(.042, .17, .006), RE, { rx: z * -.10, x: s * .088, y: 1.33, z: z * .121 }); }
  ajout(new T.CylinderGeometry(.050, .056, .10, 8), S, { y: 1.50 }); boule(V(0, 1.615, .008), .098, S, 1.20, 1.08); ajout(new T.BoxGeometry(.022, .03, .025), S, { y: 1.605, z: .113 });
  if (o.casque) { ajout(new T.SphereGeometry(.130, 12, 6, 0, 7, 0, 1.75), o.casque, { sz: 1.12, y: 1.645, z: -.005 }); ajout(new T.BoxGeometry(.15, .05, .012), 0xc58a1a, { rx: -.15, y: 1.675, z: .138 }); } else if (o.calot) { ajout(new T.CylinderGeometry(.108, .104, .075, 10), o.calot, { y: 1.705, z: -.006 }); ajout(new T.BoxGeometry(.13, .012, .085), o.calot, { rx: .12, y: 1.672, z: .125 }); } else ajout(new T.SphereGeometry(.106, 10, 6, 0, 7, 0, 1.65), [0x2a2018, 0x15120f, 0x5a4128][(r() * 3) | 0], { sy: 1.15, sz: 1.08, y: 1.63, z: -.012 });
  const B = { stand: [[.05, -.27, .03], [.03, -.25, .09]], wave: [[.16, .18, .06], [.03, .27, .05]], phone: [[.08, -.26, .08], [-.10, .27, .06]], arms: [[.05, -.26, .05], [-.21, .04, .20]], point: [[.24, -.03, .10], [.25, .02, .06]] }, bras = (s, k) => { const ep = V(s * .190, 1.395, 0), [a, b] = B[k], co = ep.clone().add(V(s * a[0], a[1], a[2])), po = co.clone().add(V(s * b[0], b[1], b[2])); boule(ep, .066, o.haut); os(ep, co, .056, .046, o.haut); os(co, po, .046, .035, o.haut); boule(po.clone().add(V(0, k === 'wave' ? .04 : -.035, 0)), .043, S, 1.2, .8); if (o.bandes || o.gilet === o.haut) { const m = co.clone().lerp(po, .45); boule(m, .046, RE, .7); } };
  bras(1, pose === 'arms' ? 'arms' : pose); bras(-1, pose === 'arms' ? 'arms' : 'stand'); if (pose === 'phone') ajout(new T.BoxGeometry(.035, .13, .065), 0x101114, { x: .135, y: 1.60, z: .03 });
  const g = mergeGeoms(T, P); for (const q of P) q.dispose(); g.scale(1.04, 1.04, 1.04); return g;
}

const H_TOIT = { dirce: 2.64, autor: 2.60, crs_blanc: 2.17 };
const ACC = ['lutece', 'mistral', 'aurore', 'concorde', 'riviera', 'atlas', 'odyssee', 'tramontane', 'meridien', 'littoral'];

export class Secours {
  constructor(ev) { this.ev = ev; this.T = ev.T; this.track = ev.track; }

  // la portion [s0 - av, s0 + ap] est droite de tout piège : même nombre de files, ni tunnel, ni sortie, ni péage
  libre(s0, av, ap, droite = true) {
    const t = this.track, L = t.length, n = t.lanesAt(s0);
    for (let d = -av; d <= ap; d += 10) {
      const q = wrap(s0 + d, L);
      if (t.coverAt(q) || t.lanesAt(q) !== n || t.glisseA(q) || t.couloir(q) || (q > 23560 && q < 24260)) return 0;
      if (droite && (t.affectee(q) || t.ramps.at(q).some((o) => !o.parallel && o.g < 4))) return 0;
      if (this.ev.active.some((e) => Math.abs(loopDelta(e.s0, q, L)) < 500)) return 0;
    }
    return n;
  }
  bords(s, lane) { const t = this.track, g = t.ligne(s, lane), d = t.ligne(s, lane + 1); return { c: (g + d) / 2, w: (d - g) / 2 }; }
  // repère de la scène : x = 0 au milieu de la voie fermée, + vers l'extérieur (glissière), - vers les voies ouvertes
  lat(s, sc, x) { return this.bords(s, sc.lane).c + sc.out * x; }

  lancer(s0, opts = {}) {
    const ev = this.ev, L = this.track.length, R = () => ev.rand(), LEN = opts.phase === 'frais' ? 60 : 150;
    let n = this.libre(s0, 30, LEN, false); if (!n || n < 2) return null;
    let lane = opts.lane; const dr = this.libre(s0, 30, LEN, true);
    if (lane == null) lane = dr && R() < .66 ? n - 1 : 0;
    if (lane !== 0 && lane !== n - 1 || lane === n - 1 && !dr) return null;
    const r = R(), phase = opts.phase || (r < .24 ? 'frais' : r < .68 ? 'secours' : 'depannage'), sc = { lane, n, out: lane === 0 ? -1 : 1 };
    const e = ev.newEvent('accident', s0, wrap(s0 + LEN, L), [lane]); e.phase = phase; e.sc = sc;
    const cones = [], statics = [], at = (d) => wrap(s0 + d, L), po = (d, x) => this.lat(at(d), sc, x), w = (d) => this.bords(at(d), lane).w;
    const towed = phase === 'depannage' && (opts.towed ?? R() < .5), dA = phase === 'frais' ? 22 : 106;
    // ——— épaves : une voiture sur le flanc une fois sur trois, l'autre froissée derrière elle
    const col = (i) => opts.cols?.[i] ?? ev.randColor(), flanc = opts.flanc ?? (phase !== 'frais' && !towed && R() < .36);
    const b = ev.factory.build(opts.ids?.[1] || pick(ev.rand, ACC), { forPlayer: true, color: col(1) }); b._own = true;
    ev.placeVehicle(e, b, at(dA + 8), po(dA + 8, .1), sc.out * (.08 + R() * .16));
    if (flanc) this.coucher(b, sc, po(dA + 8, .25)); else ev.dent(b, -1, .8);
    if (!flanc) this.warnings(e, b);
    if (!towed) { const a = ev.factory.build(opts.ids?.[0] || pick(ev.rand, ACC), { forPlayer: true, color: col(0) }); a._own = true; ev.placeVehicle(e, a, at(dA), po(dA, 0), -sc.out * (.06 + R() * .18)); ev.dent(a, 1, .9); this.warnings(e, a); }
    ev.debris(e, statics, at(dA + 3), po(dA + 3, 0), 3);
    // ——— occupants en gilet, à l'abri contre la glissière
    const abri = (d) => { const q = at(d), t = this.track; return lane ? Math.min(t.ramps.barrier(q).face - .62, t.mainEdgeAt(q) + 1.6) : t.ligne(q, 0) + .05; };
    for (let k = 0; k < 2; k++) this.personne(e, { ...OUTFITS.driver, pose: k ? pick(ev.rand, ['stand', 'arms']) : 'phone' }, at(dA + 15 + k * 1.3), abri(dA + 15 + k * 1.3), R() * 6);
    if (phase !== 'frais') {
      // ——— patrouilleur en amont, panneau « ACCIDENT » relevé, et son biseau de cônes
      const id = patrouilleur(s0), van = ev.factory.build(id, {}); ev.placeVehicle(e, van, at(50), po(50, .15), 0); this.warnings(e, van); this.toit(e, van, id, 'ACCIDENT');
      for (let d = 2; d <= 44; d += 7) this.cone(cones, e, at(d), po(d, w(d) - .25 - (2 * w(d) - .85) * (d - 2) / 42));
      for (let d = 52; d < LEN - 4; d += 9) this.cone(cones, e, at(d), po(d, -w(d) + .58));
      this.personne(e, { ...OUTFITS.agent, pose: 'stand' }, at(57), po(57, .7), Math.PI * .9);
      // ——— CRS en protection, de biais, flèche de rabattement allumée
      const fo = R() < .68, pid = fo ? 'crs_blanc' : 'crs_auto', pol = ev.factory.build(pid, {});
      ev.placeVehicle(e, pol, at(74), po(74, .1), sc.out * .16); ev.blueLights(e, pol); this.warnings(e, pol); if (fo) this.toit(e, pol, pid, lane ? 'gauche' : 'droite');
      this.personne(e, { ...OUTFITS.crs, pose: 'wave' }, at(66), po(66, -.55), Math.PI); this.personne(e, { ...OUTFITS.crs, pose: 'stand' }, at(80), po(80, .9), R() * 6);
      if (phase === 'secours') {
        const v = ev.factory.build(R() < .68 ? 'vsav69' : R() < .5 ? 'samu69' : 'samu69_j', {}); ev.placeVehicle(e, v, at(93), po(93, .12), -sc.out * .05); ev.blueLights(e, v); this.warnings(e, v);
        if (R() < .35) { const m = ev.factory.build('smur_ly', {}); ev.placeVehicle(e, m, at(128), po(128, .15), 0); ev.blueLights(e, m); }
        for (let k = 0; k < 3; k++) this.personne(e, { ...OUTFITS.pompier69, pose: pick(ev.rand, ['stand', 'point', 'stand']) }, at(dA - 3.4 + k * 3.6), po(dA, k % 2 ? 1.25 : -1.15), R() * 6);
      } else {
        const tow = ev.factory.build('depanneuse', {}); ev.placeVehicle(e, tow, at(128), po(128, .1), 0); this.ombre(tow); if (tow.beacon) e.strobes.push(tow.beacon);
        if (towed) { const l = ev.factory.build(pick(ev.rand, ACC.slice(0, 7)), { forPlayer: true, color: ev.randColor() }); l._own = true; ev.dent(l, 1, .9); e.group.add(l.group); l.group.position.copy(tow.group.position); l.group.position.y += 1.05; l.group.rotation.y = tow.group.rotation.y; l.group.translateZ(-1.2); e.vehicles.push(l); }
        this.personne(e, { ...OUTFITS.agent, pose: 'point' }, at(121), po(121, .9), Math.PI * .5); this.personne(e, { ...OUTFITS.agent, pose: 'stand' }, at(103), po(103, 1.1), 1);
      }
    }
    ev.finalize(e, cones, statics); this.foule(e); return e;
  }

  // véhicule en panne (ou contrôlé par les CRS) contre la glissière de droite ; la voie de droite n'est neutralisée que si la bande d'arrêt est trop étroite
  panne(s0) {
    const ev = this.ev, t = this.track, L = t.length, R = () => ev.rand(), n = this.libre(s0, 30, 100, true); if (!n) return null;
    const at = (d) => wrap(s0 + d, L), dV = 62, rive = (d) => t.ligne(at(d), n), face = (d) => Math.min(t.ramps.barrier(at(d)).face, t.mainEdgeAt(at(d)) + 3.1), kind = R() < .7 ? 'panne' : 'controle';
    const car = ev.factory.build(pick(ev.rand, ACC), { forPlayer: true, color: ev.randColor() }); car._own = true; const W = car.ud.W, x = (d, w) => face(d) - .22 - w / 2;
    const serre = [30, dV].some((d) => x(d, 2.05) - 1.02 < rive(d) + .25), e = ev.newEvent(kind, s0, at(90), serre ? [n - 1] : []), cones = [], statics = [];
    ev.placeVehicle(e, car, at(dV), x(dV, W), -.02); this.warnings(e, car); this.personne(e, { ...OUTFITS.driver, pose: 'phone' }, at(dV + 5), face(dV + 5) - .62, 2);
    if (kind === 'panne') {
      ev.warnTriangle(cones, e, at(dV - 30), face(dV - 30) - .5);
      if (R() < .6) { const id = patrouilleur(s0), v = ev.factory.build(id, {}); ev.placeVehicle(e, v, at(40), x(40, 2.01), 0); this.warnings(e, v); this.toit(e, v, id, 'PANNE'); this.personne(e, { ...OUTFITS.agent, pose: 'stand' }, at(48), face(48) - .6, 2.6); for (let k = 0; k < 5; k++) this.cone(cones, e, at(10 + k * 6), face(10 + k * 6) - .35 - k * .42); }
    } else {
      const id = R() < .6 ? 'crs_auto' : 'crs_blanc', v = ev.factory.build(id, {}); ev.placeVehicle(e, v, at(dV - 10), x(dV - 10, v.ud.W), 0); ev.blueLights(e, v); this.warnings(e, v); this.personne(e, { ...OUTFITS.crs, pose: 'stand' }, at(dV + .6), face(dV) - .62, -1.5);
    }
    ev.finalize(e, cones, statics); this.foule(e); return e;
  }

  personne(e, o, s, lat, face) {
    const T = this.T, p = this.ev._p, g = silhouette(T, o, o.pose, this.ev.rand); this.track.pointAt(s, p); g.rotateY(Math.atan2(p.tx, p.tz) + face); g.translate(p.x + p.rx * lat, p.y, p.z + p.rz * lat);
    (this.gens ||= []).push(g); e.obstacles.push({ s, lat, len: .5, wid: .6, v: 0 });
  }
  foule(e) { const l = this.gens || []; this.gens = []; if (!l.length) return; const g = mergeGeoms(this.T, l), m = new this.T.Mesh(g, this.ev.coneMat); m.castShadow = true; e.group.add(m); e.geoms.push(g); for (const q of l) q.dispose(); }
  // feux de détresse : les vraies optiques du modèle
  warnings(e, b) { if (b.blinkers?.[0]?.children.length) e.blinkers.push(...b.blinkers); else this.ev.hazards(e, b); this.ombre(b); }
  // ombre de contact sous la caisse
  ombre(b) {
    const T = this.T; if (!this.om) { const c = document.createElement('canvas'); c.width = 64; c.height = 128; const x = c.getContext('2d'); x.filter = 'blur(7px)'; x.fillStyle = '#000'; x.fillRect(13, 15, 38, 98); this.om = new T.MeshBasicMaterial({ map: new T.CanvasTexture(c), transparent: true, opacity: .78, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }); }
    if (b._om) return; const m = b._om = new T.Mesh(new T.PlaneGeometry(b.ud.W * 1.45, b.ud.L * 1.22).rotateX(-Math.PI / 2), this.om); m.position.y = .025; m.renderOrder = 1; b.group.add(m);
  }

  // voiture sur le flanc, roues vers la circulation
  coucher(b, sc, lat) {
    const g = b.group, yaw = g.rotation.y, p = this.ev._p, H = b.ud.H; // p : dernier point demandé (placeVehicle)
    g.rotation.set(0, yaw, sc.out * Math.PI / 2, 'YXZ'); const u = new this.T.Vector3(0, H / 2, 0).applyEuler(g.rotation);
    g.position.set(p.x + p.rx * lat - u.x, p.y + b.ud.W / 2 - .03 - u.y, p.z + p.rz * lat - u.z);
  }

  // cône rouge et blanc à embase, comme sur la voie rapide
  cone(cones, e, s, lat) {
    const T = this.T, p = this.ev._p; this.track.pointAt(s, p); const pos = { x: p.x + p.rx * lat, z: p.z + p.rz * lat }, B = [[.035, .060, .10, 0xe23412], [.060, .088, .12, 0xf2f2ee], [.088, .116, .13, 0xe23412], [.116, .144, .12, 0xf2f2ee], [.144, .172, .14, 0xe23412]]; let y = .74;
    for (const [a, b, h, c] of B) { y -= h; if (y < .02) break; cones.push(colorize(T, xform(new T.CylinderGeometry(a, b, h, 9, 1, true), { ...pos, y: p.y + y + h / 2 }), c)); }
    cones.push(colorize(T, xform(new T.BoxGeometry(.40, .035, .40), { ...pos, y: p.y + .02, ry: Math.atan2(p.tx, p.tz) }), 0xc92c10));
    e.obstacles.push({ s, lat, len: .42, wid: .42, v: 0, cone: true });
  }

  // équipement de toit relevé, face vers l'arrière : message lumineux et sept feux (patrouilleurs) ou flèche (CRS)
  toit(e, van, id, mode) {
    const T = this.T, ev = this.ev, g = van.group, H = H_TOIT[id], fl = mode !== 'ACCIDENT' && mode !== 'PANNE', zr = id === 'crs_blanc' ? -1.55 : -van.ud.L / 2 + .12, noir = [], A = [], B = [];
    const boite = (w, h, d, x, y, z, c = 0x141518) => noir.push(colorize(T, xform(new T.BoxGeometry(w, h, d), { x, y, z }), c));
    const feu = (list, x, y, r, n = 14) => list.push(xform(new T.CircleGeometry(r, n).rotateY(Math.PI), { x, y, z: zr - .085 }));
    if (fl) {
      const S = 1.22, y0 = H + .08 + S / 2; boite(S, S, .09, 0, y0, zr); boite(1.36, .15, .14, 0, H + .05, zr - .02); for (const x of [-.45, .45]) boite(.05, .2, .05, x, H, zr + .05, 0x8d9298);
      // vue de l'arrière, +x du véhicule est à gauche
      const k = mode === 'gauche' ? 1 : -1, M = ['...X...X.', '..X...X..', '.X...X...', 'X...X....', '.X...X...', '..X...X..', '...X...X.'];
      M.forEach((l, j) => { for (let i = 0; i < 9; i++) { const x = -(i - 4) * .128 * k, y = y0 + (3 - j) * .150; if (l[i] === 'X') { noir.push(colorize(T, xform(new T.CircleGeometry(.056, 12).rotateY(Math.PI), { x, y, z: zr - .050 }), 0x5a2a08)); A.push(xform(new T.CircleGeometry(.050, 12).rotateY(Math.PI), { x, y, z: zr - .054 })); } } });
      for (let i = 0; i < 7; i++) (i % 2 ? A : B).push(xform(new T.CircleGeometry(.052, 12).rotateY(Math.PI), { x: (i - 3) * .185, y: H + .05, z: zr - .095 }));
    } else {
      const y = H + .29; boite(1.86, .50, .15, 0, y, zr); for (const x of [-.7, .7]) boite(.06, .22, .06, x, H + .02, zr + .08, 0x8d9298);
      const m = new T.Mesh(new T.PlaneGeometry(1.74, .40), new T.MeshBasicMaterial({ map: matrice(T, mode), toneMapped: false })); m.position.set(0, y, zr - .079); m.rotation.y = Math.PI; g.add(m);
      for (let i = 0; i < 7; i++) { const x = (i - 3) * .265; boite(.20, .17, .10, x, y + .335, zr, 0xb8480a); feu(i % 2 ? A : B, x, y + .335, .082); }
      for (const s of [-1, 1]) { noir.push(colorize(T, xform(new T.CylinderGeometry(.065, .075, .05, 12), { x: s * .96, y: y + .27, z: zr }), 0x141518)); B.push(xform(new T.CylinderGeometry(.055, .062, .15, 12), { x: s * .96, y: y + .37, z: zr })); }
      // triangle de danger temporaire surmonté de ses feux
      const t = new T.Mesh(new T.PlaneGeometry(.78, .70), new T.MeshBasicMaterial({ map: triangle(T), transparent: true, alphaTest: .5 })); t.position.set(0, y + .72, zr + .09); t.rotation.y = Math.PI; g.add(t);
      boite(.15, .13, .10, 0, y + 1.10, zr + .09, 0xa33010); A.push(xform(new T.CircleGeometry(.05, 12).rotateY(Math.PI), { x: 0, y: y + 1.10, z: zr + .03 }));
    }
    const base = mergeGeoms(T, noir); g.add(new T.Mesh(base, ev.coneMat)); e.geoms.push(base); for (const q of noir) q.dispose();
    for (const [l, k] of [[A, 'blinkers'], [B, 'strobes']]) if (l.length) { const q = mergeGeoms(T, l.map((x) => colorize(T, x, 0xffffff))), m = new T.Mesh(q, ev.arrowOn); g.add(m); e[k].push(m); e.geoms.push(q); }
  }
}

let _tri = null; const _mat = new Map();
function triangle(T) {
  if (_tri) return _tri; const c = document.createElement('canvas'); c.width = 256; c.height = 230; const x = c.getContext('2d');
  const t = (k, f) => { x.fillStyle = f; x.beginPath(); x.moveTo(128, 6 + k * 2); x.lineTo(250 - k * 1.73, 224 - k); x.lineTo(6 + k * 1.73, 224 - k); x.closePath(); x.fill(); };
  t(0, '#e9e9e4'); t(4, '#c8141c'); t(30, '#f7b500'); x.fillStyle = '#121212'; x.beginPath(); x.moveTo(114, 96); x.lineTo(142, 96); x.lineTo(135, 160); x.lineTo(121, 160); x.closePath(); x.fill(); x.beginPath(); x.arc(128, 177, 10, 0, 7); x.fill();
  _tri = new T.CanvasTexture(c); _tri.colorSpace = T.SRGBColorSpace; return _tri;
}
// lettres 5 × 7 en points ambre
const P57 = { A: '0E11111F111111', C: '0E11101010110E', I: '0E04040404040E', D: '1E11111111111E', E: '1F10101E10101F', N: '11191513111111', T: '1F040404040404', P: '1E11111E101010', ' ': '00000000000000' };
function matrice(T, txt) {
  if (_mat.has(txt)) return _mat.get(txt); const nx = 56, ny = 13, k = 12, c = document.createElement('canvas'); c.width = nx * k; c.height = ny * k; const x = c.getContext('2d'); x.fillStyle = '#08090a'; x.fillRect(0, 0, c.width, c.height);
  const on = new Set(), W = txt.length * 6 - 1, x0 = (nx - W) >> 1; [...txt].forEach((ch, i) => { const g = P57[ch]; for (let r = 0; r < 7; r++) { const b = parseInt(g.substr(r * 2, 2), 16); for (let q = 0; q < 5; q++) if (b & (16 >> q)) on.add((r + 3) * nx + x0 + i * 6 + q); } });
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const o = on.has(j * nx + i); x.fillStyle = o ? '#ffb02a' : '#1c1a16'; x.beginPath(); x.arc((i + .5) * k, (j + .5) * k, o ? 5.2 : 2.4, 0, 7); x.fill(); }
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; _mat.set(txt, t); return t;
}

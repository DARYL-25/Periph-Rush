// ============================================================
// Périph' Rush — Lyon : passages dégagés (v84)
// Là où une route voisine ou une bretelle traverse un reste de muret, un bourrelet du photomaillage ou un bloc mal placé,
// on dégage le couloir réellement emprunté par les voitures : elles ne traversent plus rien.
// ============================================================
import { LY_CHEMINS } from './lyon-files-data.js';
import { LY_BRANCHES } from './lyon-branches-data.js';

// [trajectoire, début, fin] en mètres le long de cette trajectoire ; b: = bretelle
const Z = [['F0', 24612, 24660], ['b:E15', 162, 180], ['b:E16', 48, 66], ['F10', 184, 198], ['F10', 516, 572], ['F11', 186, 200], ['F11', 291, 304], ['F11', 548, 564], ['F13', 254, 268], ['b:LC', 238, 258], ['b:TA', 26, 38], ['b:TA', 66, 76], ['b:TA', 288, 296], ['b:A7', 132, 142], ['b:D383', 230, 246], ['b:X1', 82, 104], ['b:X3', 98, 112], ['F2', 11064, 11078], ['F2', 11096, 11114], ['A', 2, 24], ['B', 1688, 1696]];
let L = null;
function lignes() {
  if (L) return L; L = [];
  for (const [k, a, b] of Z) {
    let P = []; if (k[1] === ':') { const p = LY_BRANCHES.find((q) => q.nom === k.slice(2)).P; for (let i = 0; i < p.length; i += 3) P.push([p[i], p[i + 2], p[i + 1]]); } else { const p = LY_CHEMINS[k]; let x = 0, y = 0, z = 0; for (let i = 0; i < p.length; i += 3) { x += p[i]; y += p[i + 1]; z += p[i + 2]; P.push([x / 100, y / 100, z / 100]); } }
    const S = []; let d = 0; for (let i = 0; i < P.length - 1; i++) { const [x, y, z] = P[i], q = P[i + 1], l = Math.hypot(q[0] - x, q[2] - z); if (d + l > a && d < b && l > 0) { const f = Math.max(0, (a - d) / l), g = Math.min(1, (b - d) / l), m = (t) => [x + (q[0] - x) * t, y + (q[1] - y) * t, z + (q[2] - z) * t]; S.push([m(f), m(g)]); } d += l; }
    if (S.length) { const X = S.flat(); L.push({ S, x0: Math.min(...X.map((p) => p[0])) - 3, x1: Math.max(...X.map((p) => p[0])) + 3, z0: Math.min(...X.map((p) => p[2])) - 3, z1: Math.max(...X.map((p) => p[2])) + 3 }); }
  }
  return L;
}
// écart latéral et cote de la voie la plus proche ; null hors du couloir
function pres(z, x, zz, o) { let b = 9; for (const [p, q] of z.S) { const ux = q[0] - p[0], uz = q[2] - p[2], l2 = ux * ux + uz * uz, t = Math.max(0, Math.min(1, ((x - p[0]) * ux + (zz - p[2]) * uz) / l2)), d = Math.hypot(x - p[0] - ux * t, zz - p[2] - uz * t); if (d < b) { b = d; o.y = p[1] + (q[1] - p[1]) * t; } } o.d = b; return o; }

export function percer(T, groupe, x, z, sols) {
  const A = lignes().filter((q) => q.x1 > x - 260 && q.x0 < x + 260 && q.z1 > z - 260 && q.z0 < z + 260); if (!A.length) return;
  const v = [new T.Vector3(), new T.Vector3(), new T.Vector3()], o = {}, inv = new T.Matrix4(), bb = new T.Box3();
  groupe.updateMatrixWorld(true);
  groupe.traverse((m) => {
    if (!m.isMesh || m.isInstancedMesh || !m.geometry?.attributes.position || m.userData.route) return;
    const g = m.geometry, P = g.attributes.position, I = g.index; if (!g.boundingBox) g.computeBoundingBox(); bb.copy(g.boundingBox).applyMatrix4(m.matrixWorld);
    const C = A.filter((q) => q.x1 > bb.min.x && q.x0 < bb.max.x && q.z1 > bb.min.z && q.z0 < bb.max.z); if (!C.length) return;
    inv.copy(m.matrixWorld).invert(); let maj = false;
    if (sols.has(m.userData.mat0 || m.material) || m.userData.t) {          // terrain, photomaillage : on aplanit
      for (let i = 0; i < P.count; i++) { v[0].fromBufferAttribute(P, i).applyMatrix4(m.matrixWorld); for (const q of C) { if (v[0].x < q.x0 || v[0].x > q.x1 || v[0].z < q.z0 || v[0].z > q.z1) continue; pres(q, v[0].x, v[0].z, o); const h = v[0].y - o.y, lim = o.d < 1.7 ? .02 : .02 + (o.d - 1.7) * 1.4; if (o.d < 3 && h > lim && h < 5.5) { v[0].y = o.y + lim; v[0].applyMatrix4(inv); if (P.normalized) v[0].clampScalar(0, 1); P.setXYZ(i, v[0].x, v[0].y, v[0].z); maj = true; break; } } }
    } else {                                                                  // murets, blocs : on retire les faces dans le couloir
      const n = I ? I.count : P.count;
      for (let t = 0; t < n; t += 3) {
        const id = [0, 1, 2].map((j) => (I ? I.getX(t + j) : t + j)); id.forEach((i, j) => v[j].fromBufferAttribute(P, i).applyMatrix4(m.matrixWorld));
        const x0 = Math.min(v[0].x, v[1].x, v[2].x), x1 = Math.max(v[0].x, v[1].x, v[2].x), z0 = Math.min(v[0].z, v[1].z, v[2].z), z1 = Math.max(v[0].z, v[1].z, v[2].z), y0 = Math.min(v[0].y, v[1].y, v[2].y), y1 = Math.max(v[0].y, v[1].y, v[2].y); if (y1 - y0 > 4.5) continue;
        const e = C.filter((q) => q.x1 > x0 && q.x0 < x1 && q.z1 > z0 && q.z0 < z1); if (!e.length) continue; let coupe = false; const N = Math.min(24, Math.ceil(Math.max(x1 - x0, z1 - z0) / .5) + 2);
        for (let a = 0; a <= N && !coupe; a++) for (let b = 0; b <= N - a && !coupe; b++) { const r = a / N, s = b / N, w = 1 - r - s, px = v[0].x * r + v[1].x * s + v[2].x * w, py = v[0].y * r + v[1].y * s + v[2].y * w, pz = v[0].z * r + v[1].z * s + v[2].z * w; for (const q of e) { pres(q, px, pz, o); if (o.d < 1.15 && py > o.y + .25 && py < o.y + 2.8) { coupe = true; break; } } }
        if (coupe) { if (I) { I.setX(t + 1, id[0]); I.setX(t + 2, id[0]); I.needsUpdate = true; } else for (const j of [1, 2]) { P.setXYZ(t + j, P.getX(t), P.getY(t), P.getZ(t)); maj = true; } }
      }
    }
    if (maj) P.needsUpdate = true;
  });
}

// v88 : les quatre voitures blanches garées sous la D383 (volumes simples) laissent la place aux vraies rames
export function sansVoitures(T, m) {
  const G = [2167.5, 2251.2, 2185.7, 2327.3], P = m.geometry.attributes.position, I = m.geometry.index, v = new T.Vector3(), dx = G[2] - G[0], dz = G[3] - G[1], l = Math.hypot(dx, dz);
  const C = m.geometry.attributes.mat4c, n = C.normalized ? 255 : 1, LC = [[196, 200, 202], [157, 160, 162], [180, 184, 185], [144, 147, 148], [141, 144, 145], [112, 115, 116], [34, 40, 46], [58, 54, 50], [53, 49, 46], [41, 38, 36]], teinte = (i) => LC.some((c) => Math.abs(C.getX(i) * n - c[0]) + Math.abs(C.getY(i) * n - c[1]) + Math.abs(C.getZ(i) * n - c[2]) < 9);
  const dans = (i) => { v.fromBufferAttribute(P, i).applyMatrix4(m.matrix); const a = ((v.x - G[0]) * dx + (v.z - G[1]) * dz) / l, e = Math.abs((v.x - G[0]) * dz - (v.z - G[1]) * dx) / l; return a > -14 && a < l + 14 && e < 7.5 && v.y > 3.4 && teinte(i); };
  for (let t = 0; t < I.count; t += 3) { const a = I.getX(t), b = I.getX(t + 1), c = I.getX(t + 2); if (dans(a) && dans(b) && dans(c)) { I.setX(t + 1, a); I.setX(t + 2, a); } } I.needsUpdate = true;
}

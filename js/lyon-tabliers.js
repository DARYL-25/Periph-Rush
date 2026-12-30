// ============================================================
// Périph' Rush — Lyon : tabliers de la chaussée d'en face au-dessus des rues et des bretelles
// ============================================================
import { rgb, shade } from './geo.js';
import { LB_TABLIERS } from './lyon-bron-data.js';

const ENR = rgb(0x5c5b5a), BET = rgb(0xb9b2a6), BL = rgb(0xe6e4dd);
export function tabliers(w, ctx) {
  for (const t of LB_TABLIERS) {
    if (t.s < ctx.s0 || t.s >= ctx.s1) continue; const n = t.P.length / 3, V = ctx.B.concrete, p = (i, k) => t.P[3 * i + k];
    // profils en travers : [décalage à droite du sens de marche, hauteur]
    const R = []; for (let i = 0; i < n; i++) { const a = Math.max(0, i - 1), b = Math.min(n - 1, i + 1), x = p(b, 0) - p(a, 0), z = p(b, 2) - p(a, 2), l = Math.hypot(x, z); R.push([-z / l, x / l, x / l, z / l]); }
    const ruban = (a, ya, b, yb, col, i0 = 0, i1 = n - 1) => { let q = null; for (let i = i0; i <= i1; i++) { const r = R[i], A = V.v(p(i, 0) + r[0] * a, p(i, 1) + ya, p(i, 2) + r[1] * a, 0, 0, col), B = V.v(p(i, 0) + r[0] * b, p(i, 1) + yb, p(i, 2) + r[1] * b, 0, 0, col); if (q) V.quad(q[0], q[1], B, A); q = [A, B]; } };
    ruban(t.g, 0, t.d, 0, ENR);
    for (const [c, s] of [[t.g, -1], [t.d, 1]]) { ruban(c, 0, c, .84, shade(BET, .95)); ruban(c, .84, c + s * .35, .84, shade(BET, 1.05)); ruban(c + s * .35, .84, c + s * .35, -1.25, BET); ruban(c + s * .35, -1.25, 0, -1.3, shade(BET, .55)); }
    for (const c of [t.g + .75, t.d - .75]) ruban(c - .11, .012, c + .11, .012, BL);
    for (const c of t.voies) for (let i = 1; i < n - 1; i += 3) ruban(c - .07, .012, c + .07, .012, BL, i, i + 1);
  }
}

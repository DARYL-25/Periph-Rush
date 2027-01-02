# ============================================================
# Périph' Rush — carrosserie par lignes de style (v45)
# Repère : x vers l'avant, y vers le haut, z vers la droite (mètres).
# 1. surface dense (≈ 9 mm) tendue sur des lignes de style, moitié droite ;
# 2. zones (optiques, calandre, vitres, joints…) découpées exactement par des contours 2D ;
# 3. creux et nervures par déplacement le long de la normale ;
# 4. symétrie, éléments rapportés, simplification par quadriques en gardant les frontières.
# Dessins originaux, aucun logo.
# ============================================================
import numpy as np, json, struct
from scipy.interpolate import BSpline, PchipInterpolator
import meshoptimizer as mo

sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))

def sd_poly(P, poly, r=0.0):
    """distance signée (> 0 dedans) à un polygone aux coins arrondis de rayon r"""
    P = np.asarray(P, float); V = np.asarray(poly, float); n = len(V); d = np.full(len(P), 1e9); ins = np.zeros(len(P), bool)
    if r:  # polygone rentré de r puis redilaté : arrondi
        V = inset(V, r); 
    j = n - 1
    for i in range(n):
        e = V[j] - V[i]; w = P - V[i]; t = np.clip((w @ e) / (e @ e), 0, 1); b = w - t[:, None] * e; d = np.minimum(d, (b * b).sum(1))
        c = ((V[i][1] > P[:, 1]) != (V[j][1] > P[:, 1])) & (P[:, 0] < (V[j][0] - V[i][0]) * (P[:, 1] - V[i][1]) / (V[j][1] - V[i][1] + 1e-12) + V[i][0]); ins ^= c; j = i
    d = np.sqrt(d); return np.where(ins, d, -d) + r

def inset(V, r):
    V = np.asarray(V, float); n = len(V); A = 0.5 * np.sum(V[:, 0] * np.roll(V[:, 1], -1) - np.roll(V[:, 0], -1) * V[:, 1]); s = 1 if A > 0 else -1; out = []
    for i in range(n):
        a, b, c = V[i - 1], V[i], V[(i + 1) % n]; e1 = (b - a) / np.linalg.norm(b - a); e2 = (c - b) / np.linalg.norm(c - b); n1 = np.array([-e1[1], e1[0]]) * s; n2 = np.array([-e2[1], e2[0]]) * s
        m = n1 + n2; m /= max(1e-6, m @ m); out.append(b + m * 2 * r)
    return np.array(out)

class Mesh:
    """sommets (position, normale, attributs libres), faces, zone par face"""
    def __init__(s, P, F, A=None): s.P = np.asarray(P, float); s.F = np.asarray(F, int); s.A = A or {}; s.N = None; s.R = np.zeros(len(s.F), int)
    def normals(s):
        a, b, c = (s.P[s.F[:, i]] for i in range(3)); f = np.cross(b - a, c - a); N = np.zeros_like(s.P)
        key = np.round(s.P * 2e5).astype(np.int64); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); M = np.zeros((inv.max() + 1, 3))
        for i in range(3): np.add.at(M, inv[s.F[:, i]], f)
        N = M[inv]; N[np.abs(s.P[:, 2]) < 1e-6, 2] = 0; s.N = N / np.maximum(1e-12, np.linalg.norm(N, axis=1))[:, None]; return s
    def split(s, f, zone, only=None):
        """coupe selon f = 0 ; les faces f > 0 (parmi les zones `only`) passent dans `zone`"""
        f = np.where(np.abs(f) < 1e-7, 1e-7, f); sel = np.ones(len(s.F), bool) if only is None else np.isin(s.R, only)
        sg = f[s.F] > 0; k = sg.sum(1); cut = (k > 0) & (k < 3); allin = sel & (k == 3)
        s.R[allin] = zone
        if not cut.any(): return s
        Fc = s.F[cut]; sc = sg[cut]; Rc = s.R[cut]; Zc = np.where(sel[cut], zone, Rc); odd = np.where(sc.sum(1) == 1, sc.argmax(1), (~sc).argmax(1)); ar = np.arange(len(Fc))
        v0 = Fc[ar, odd]; v1 = Fc[ar, (odd + 1) % 3]; v2 = Fc[ar, (odd + 2) % 3]; pos0 = f[v0] > 0
        E = np.concatenate([np.stack([v0, v1], 1), np.stack([v0, v2], 1)]); Es = np.sort(E, 1); U, inv = np.unique(Es, axis=0, return_inverse=True); inv = inv.ravel()
        t = f[U[:, 0]] / (f[U[:, 0]] - f[U[:, 1]]); t = np.clip(t, .002, .998); base = len(s.P); mix = lambda X: X[U[:, 0]] * (1 - t).reshape(-1, *([1] * (X.ndim - 1))) + X[U[:, 1]] * t.reshape(-1, *([1] * (X.ndim - 1)))
        s.P = np.vstack([s.P, mix(s.P)])
        if s.N is not None: q = mix(s.N); s.N = np.vstack([s.N, q / np.linalg.norm(q, axis=1)[:, None]])
        for a in s.A: s.A[a] = np.concatenate([s.A[a], mix(s.A[a])])
        m1 = base + inv[:len(Fc)]; m2 = base + inv[len(Fc):]
        T1 = np.stack([v0, m1, m2], 1); T2 = np.stack([m1, v1, v2], 1); T3 = np.stack([m1, v2, m2], 1)
        r1 = np.where(pos0, Zc, Rc); r2 = np.where(pos0, Rc, Zc)
        s.F = np.vstack([s.F[~cut], T1, T2, T3]); s.R = np.concatenate([s.R[~cut], r1, r2, r2]); return s
    def drop(s, zone): k = s.R != zone; s.F = s.F[k]; s.R = s.R[k]; return s
    def offset(s, d): s.P = s.P + s.N * d[:, None]; return s

# ---------- surfaces simples (éléments rapportés) : renvoient (P, N, F)
def grid_faces(nu, nv, wrap_u=False, flip=False):
    i = np.arange(nu - (0 if wrap_u else 1)); j = np.arange(nv - 1); I, J = np.meshgrid(i, j, indexing='ij'); I1 = (I + 1) % nu
    a = (I * nv + J).ravel(); b = (I1 * nv + J).ravel(); c = (I1 * nv + J + 1).ravel(); d = (I * nv + J + 1).ravel(); F = np.vstack([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); return F[:, ::-1] if flip else F

def smooth(P, F, crease=35):
    """normales lissées sous l'angle `crease`, sommets dédoublés aux arêtes vives"""
    P = np.asarray(P, float); F = np.asarray(F, int); a, b, c = (P[F[:, i]] for i in range(3)); fn = np.cross(b - a, c - a); ln = np.linalg.norm(fn, axis=1); ok = ln > 1e-13; F = F[ok]; fn = fn[ok]; ln = ln[ok]; u = fn / ln[:, None]
    _, inv = np.unique(np.round(P * 1e5).astype(np.int64), axis=0, return_inverse=True); inv = inv.ravel(); G = inv[F]; from collections import defaultdict
    adj = defaultdict(list)
    for fi, g in enumerate(G):
        for v in g: adj[v].append(fi)
    cs = np.cos(np.radians(crease)); OP, ON, OF = [], [], np.zeros_like(F); memo = {}
    for fi in range(len(F)):
        for k in range(3):
            fs = adj[G[fi, k]]; n = sum(fn[q] for q in fs if u[q] @ u[fi] > cs); n = n / max(1e-12, np.linalg.norm(n)); key = (G[fi, k], tuple(np.round(n, 3)))
            if key not in memo: memo[key] = len(OP); OP.append(P[F[fi, k]]); ON.append(n)
            OF[fi, k] = memo[key]
    return np.array(OP), np.array(ON), OF

def revolve(prof, n=48, axis='z', crease=35):
    """profil [(r, z)] tourné autour de z"""
    pr = np.asarray(prof, float); a = np.linspace(0, 2 * np.pi, n, endpoint=False); P = np.stack([np.outer(np.cos(a), pr[:, 0]).ravel(), np.outer(np.sin(a), pr[:, 0]).ravel(), np.tile(pr[:, 1], n)], 1); return smooth(P, grid_faces(n, len(pr), True), crease)

def face(PNF, ax, sg=1):
    """oriente une pièce pour que sa normale moyenne pointe vers sg·ax"""
    P, N, F = PNF; return PNF if N[:, ax].mean() * sg > 0 else (P, -N, F[:, ::-1])

def outw(PNF, c=None):
    P, N, F = PNF; c = P.mean(0) if c is None else c; return PNF if ((P - c) * N).sum() > 0 else (P, -N, F[:, ::-1])

def rbox(c, size, r=.02, n=3, R=None, taper=None):
    """boîte arrondie ; taper(P) déforme avant placement"""
    s = np.asarray(size, float) / 2; r = min(r, *(s * .98)); V, F = [], []
    ts = lambda h: np.unique(np.round(np.concatenate([-h + r * (1 - np.cos(np.linspace(0, np.pi / 2, n + 1))), h - r * (1 - np.cos(np.linspace(0, np.pi / 2, n + 1)))]), 7))
    for ax in range(3):
        u, v = (ax + 1) % 3, (ax + 2) % 3
        for sg in (-1, 1):
            U, W = np.meshgrid(ts(s[u]), ts(s[v]), indexing='ij'); P = np.zeros((U.size, 3)); P[:, ax] = sg * s[ax]; P[:, u] = U.ravel(); P[:, v] = W.ravel(); f = grid_faces(U.shape[0], U.shape[1], flip=sg < 0) + sum(len(q) for q in V); V.append(P); F.append(f)
    P = np.vstack(V); F = np.vstack(F); q = np.clip(P, -(s - r), s - r); d = P - q; l = np.linalg.norm(d, axis=1); P = q + d / np.maximum(l, 1e-9)[:, None] * np.minimum(l, r)[:, None]
    if taper: P = taper(P)
    if R is not None: P = P @ np.asarray(R).T
    return smooth(P + np.asarray(c), F, 40)

def rot(ax, deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a); return np.array({'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax])

def tube(pts, r, n=8, closed=False):
    pts = np.asarray(pts, float); m = len(pts); T = np.gradient(pts, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; up = np.array([0, 1, 0.01]); P = []
    if closed: T = np.roll(pts, -1, 0) - np.roll(pts, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]
    for i in range(m): a = np.cross(T[i], up); a /= np.linalg.norm(a) + 1e-9; b = np.cross(T[i], a); th = np.linspace(0, 2 * np.pi, n, endpoint=False); P.append(pts[i] + r * (np.outer(np.cos(th), a) + np.outer(np.sin(th), b)))
    P = np.array(P); F = []
    for i in range(m - (0 if closed else 1)):
        i1 = (i + 1) % m
        for j in range(n): j1 = (j + 1) % n; F += [[i * n + j, i1 * n + j, i1 * n + j1], [i * n + j, i1 * n + j1, i * n + j1]]
    return smooth(P.reshape(-1, 3), np.array(F)[:, ::-1], 60)

# ---------- assemblage, simplification, export
class Car:
    def __init__(s): s.parts = []           # (matériau, couleur|None, P, N, F, importance, roue|None)
    def add(s, mat, PNF, col=None, w=1.0, wheel=None, mirror=False, lod=3):
        if mirror and w == 0: P, N, F = PNF; q = np.array([1, 1, -1.]); PNF = (np.vstack([P, P * q]), np.vstack([N, N * q]), np.vstack([F, np.asarray(F)[:, ::-1] + len(P)])); mirror = False
        P, N, F = PNF; s.parts.append((mat, col, np.asarray(P, float), np.asarray(N, float), np.asarray(F, int), w, wheel, lod))
        if mirror: q = np.array([1, 1, -1.]); s.parts.append((mat, col, P * q, N * q, np.asarray(F)[:, ::-1], w, wheel, lod))
    def tris(s): return sum(len(p[4]) for p in s.parts)
    def export(s, path, budget_body, ratio=1.0, level=0, body_keys=('body',)):
        """body : liste de parties marquées w = 0 (surface commune, simplifiée ensemble pour garder les frontières)"""
        out = {}
        def put(node, mat, P, N, F, C): out.setdefault(node, {}).setdefault(mat, []).append((P, N, F, C))
        body = [p for p in s.parts if p[5] == 0]
        if body:
            off = 0; Ps, Ns, Fs, owner = [], [], [], []
            for i, p in enumerate(body): Ps.append(p[2]); Ns.append(p[3]); Fs.append(p[4] + off); owner.append(np.full(len(p[2]), i)); off += len(p[2])
            P = np.vstack(Ps); N = np.vstack(Ns); F = np.vstack(Fs); owner = np.concatenate(owner); F = simplify(P, N, F, budget_body, own=owner)
            for i, p in enumerate(body): f = F[owner[F[:, 0]] == i]; put('Body_' + str(i), p[0], P, N, f, p[1])
        for i, p in enumerate(s.parts):
            if p[5] == 0 or p[7] < level: continue
            F = p[4]; P, N = p[2], p[3]
            if ratio < 1 and len(F) > 24: F = simplify(P, N, F, max(12, int(len(F) * ratio * p[5])), lock=False)
            put(p[6] or 'P%d' % i, p[0], P, N, F, p[1])
        write_glb(path, out); return sum(len(q[2]) for n in out.values() for m in n.values() for q in m)

def simplify(P, N, F, target, lock=False, wn=.35, err=.2, own=None):
    if len(F) <= target: return F
    import ctypes as C
    from meshoptimizer._loader import lib
    fn = lib.meshopt_simplifyWithAttributes; p = C.c_void_p; z = C.c_size_t; fn.argtypes = [p, p, z, p, z, z, p, z, p, z, p, z, C.c_float, C.c_uint, p]; fn.restype = z
    # sommets confondus (même position et même normale) soudés : la simplification ne s'arrête pas sur de fausses coutures
    us, F0 = np.unique(F, return_inverse=True); F = F0.reshape(-1, 3); P = P[us]; N = N[us]; own = None if own is None else own[us]
    key = np.hstack([np.round(P * 5e4), np.round(N * 200), (np.zeros(len(P)) if own is None else own)[:, None]]).astype(np.int64); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); P = P[first]; N = N[first]; G = inv[F]; G = G[(G[:, 0] != G[:, 1]) & (G[:, 1] != G[:, 2]) & (G[:, 0] != G[:, 2])]
    idx = np.ascontiguousarray(G.astype(np.uint32).ravel()); dst = np.zeros_like(idx); V = np.ascontiguousarray(P.astype(np.float32)); A = np.ascontiguousarray(N.astype(np.float32)); w = np.full(3, wn, np.float32)
    n = fn(dst.ctypes.data, idx.ctypes.data, len(idx), V.ctypes.data, len(V), 12, A.ctypes.data, 12, w.ctypes.data, 3, None, int(target) * 3, err, 0, None); return us[first][dst[:n].reshape(-1, 3).astype(int)]

def deplier(P, N, F, C):
    """coordonnées de texture en mètres, projetées selon la face dominante de chaque triangle (sommets dédoublés aux changements d'axe)"""
    n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); ax = np.abs(n).argmax(1); K = np.repeat(ax, 3) * len(P) + F.ravel(); u, inv = np.unique(K, return_inverse=True); v = u % len(P); a = u // len(P)
    Q = P[v]; uv = np.where((a == 0)[:, None], Q[:, [2, 1]], np.where((a == 1)[:, None], Q[:, [2, 0]], Q[:, [0, 1]])); return Q, N[v], inv.reshape(-1, 3), C[v], uv
def deplier_pneu(P, N, F, c):
    """u : tour de roue × 12 ; v : 0 → .5 flanc (jante → épaule), .5 → 1 bande de roulement ; coutures dédoublées"""
    q = P - c; r = np.hypot(q[:, 0], q[:, 1]); R = r.max(); a = np.arctan2(q[:, 1], q[:, 0]) / (2 * np.pi); r0 = r.min(); w = np.abs(q[:, 2]).max(); G = F.reshape(-1); at = a[G].reshape(-1, 3); at = np.where(at - at[:, :1] > .5, at - 1, np.where(at - at[:, :1] < -.5, at + 1, at))
    roul = (r[F].min(1) > R - .024); v = np.where(np.repeat(roul, 3), .5 + .5 * np.clip((q[G, 2] / w + 1) / 2, .004, .996), .5 * np.clip((r[G] - r0) / (R - r0), .004, .996)); s = np.sign(q[G, 2])
    U = np.stack([at.ravel() * 12 * np.where(np.repeat(roul, 3), 1, 1), v], 1); K = np.hstack([G[:, None], np.round(U * 4096)]).astype(np.int64); _, first, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); return P[G[first]], N[G[first]], inv.reshape(-1, 3), U[first]
MATIERES = ['cuir', 'tissu', 'grain', 'moquette', 'laque', 'alu', 'lueur', 'capot', 'base']
def write_glb(path, nodes):
    buf = bytearray(); bv, acc, meshes, nd = [], [], [], []; mats = ['paint', 'glass', 'det', 'bright', 'lensF', 'lensR', 'tire', 'rim'] + (MATIERES if any(k in MATIERES for ms in nodes.values() for k in ms) else []); J = {'asset': {'version': '2.0', 'generator': 'periph-rush carkit'}, 'scene': 0, 'materials': [{'name': m, 'pbrMetallicRoughness': {}} for m in mats]}
    def add(a, target, ty, ct, norm=False, mm=False):
        while len(buf) % 4: buf.append(0)
        o = len(buf); b = a.tobytes(); buf.extend(b); bv.append({'buffer': 0, 'byteOffset': o, 'byteLength': len(b), 'target': target}); q = {'bufferView': len(bv) - 1, 'componentType': ct, 'count': len(a) if ty != 'SCALAR' else a.size, 'type': ty}
        if norm: q['normalized'] = True
        if mm: q['min'] = [float(x) for x in a.min(0)]; q['max'] = [float(x) for x in a.max(0)]
        acc.append(q); return len(acc) - 1
    for name, ms in nodes.items():
        prims = []
        for mat, lst in ms.items():
            Ps, Ns, Cs, Fs, off = [], [], [], [], 0
            for P, N, F, C in lst:
                if not len(F): continue
                u, inv = np.unique(F, return_inverse=True); Ps.append(P[u]); Ns.append(N[u]); Fs.append(inv.reshape(-1, 3) + off); off += len(u); c = np.array(C if C is not None else (1., 1., 1.) if mat == 'paint' else (.02, .02, .022)); Cs.append(np.tile(c, (len(u), 1)))
            if not Ps: continue
            P = np.vstack(Ps).astype(np.float32); N = np.vstack(Ns).astype(np.float32); F = np.vstack(Fs); C = np.vstack(Cs)
            uv = None
            if mat == 'tire' and any(k == 'rim' for k in ms) and len(P) > 1500:
                c0 = (P.min(0) + P.max(0)) / 2; P, N, F, uv = deplier_pneu(P, N, F, c0); C = np.zeros((len(P), 3)); P = P.astype(np.float32); N = N.astype(np.float32)
            elif mat in MATIERES[:4]: P, N, F, C, uv = deplier(P, N, F, C); P = P.astype(np.float32); N = N.astype(np.float32)
            at = {'POSITION': add(P, 34962, 'VEC3', 5126, mm=True), 'NORMAL': add(N, 34962, 'VEC3', 5126)}
            if uv is not None: at['TEXCOORD_0'] = add(uv.astype(np.float32), 34962, 'VEC2', 5126)
            if mat == 'det' or mat in MATIERES[:7] or (mat == 'paint' and any(q[3] is not None for q in lst)): at['COLOR_0'] = add(np.hstack([np.clip(C * 255, 0, 255).round(), np.full((len(C), 1), 255)]).astype(np.uint8), 34962, 'VEC4', 5121, norm=True)
            prims.append({'attributes': at, 'indices': add(F.astype(np.uint32 if len(P) > 65535 else np.uint16).ravel(), 34963, 'SCALAR', 5125 if len(P) > 65535 else 5123), 'material': mats.index(mat)})
        if prims: meshes.append({'name': name, 'primitives': prims}); nd.append({'name': name, 'mesh': len(meshes) - 1})
    J.update(scenes=[{'nodes': list(range(len(nd)))}], nodes=nd, meshes=meshes, accessors=acc, bufferViews=bv, buffers=[{'byteLength': len(buf)}])
    j = json.dumps(J, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    while len(buf) % 4: buf.append(0)
    open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(j) + 8 + len(buf)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(buf), 0x004E4942) + bytes(buf))

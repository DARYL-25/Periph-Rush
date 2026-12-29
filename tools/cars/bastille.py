# « Bastille » — SUV familial électrique (4,75 m), dessin original. Premier modèle de la base commune v64 :
# flanc à surfaces tendues, vitrage en arc, poignées affleurantes, rétroviseurs et jantes propres au modèle, habitacle à part (habitacle.py).
# Inspiration documentée : segment des SUV familiaux électriques européens de 2026 (capot court, plancher plat, face sans calandre). Aucun logo.
import sys
import numpy as np, moderne as M, cars as c
from moderne import *
from moderne import zone, pc, sp
from carkit import *

def flanc(S, x, y):
    """une épaule haute et nette, un flanc presque plan, un bas de caisse rentrant : peu de galbes, donc des reflets droits"""
    a0, a1 = S['ax']; hw, xf, xr, wr = S['hw'], S['xf'], S['xr'], S['wr']; u = np.clip((x - a0 + .30) / (xf - a0 + .30), 0, 1.3); v = np.clip((a1 + .20 - x) / (a1 + .20 - xr), 0, 1.3); t = (a0 - x) / 2.9
    z = hw - .085 * u ** 2.3 - .080 * v ** 2.2 - .010 * ((x - .0) / 1.6) ** 2
    ye = .930 + .055 * t                                                     # épaule
    z = z - .72 * sp(y - ye, .010) - .075 * np.clip(ye - y, 0, 1) ** 1.25     # au-dessus : méplat vers les vitres ; au-dessous : dévers régulier
    mid = sm(a1 + .42, a1 + .72, x) * (1 - sm(a0 - .72, a0 - .42, x))
    z = z - .020 * mid * np.exp(-((y - .475 - .03 * t) / .085) ** 2) + .012 * mid * (1 - sm(.30, .36, y))
    for a, k in ((a0, .034), (a1, .042)):                                      # ailes : large bombé, sans bourrelet
        r = np.hypot(x - a, (y - wr) * .92) - wr - S['garde']; z = z + k * np.exp(-(np.clip(r, 0, 9) / .20) ** 2) * (1 - sm(-.02, .10, y - ye)) * sm(.14, .30, y)
    z = z + .020 * np.exp(-((x - a1 + .10) / .55) ** 2) * np.exp(-((y - ye) / .10) ** 2)
    return z - .30 * sp(.275 - y, .014)

def poignees(m, S):
    """poignées affleurantes : palette au nu de la tôle, cernée d'un joint fin"""
    a1 = S['ax'][1]
    for x, y in S.get('poig', ((S['bp'] + .135, .893), (a1 + .400, .913))):
        P = curve([(x - .100, y - .008), (x - .085, y - .019), (x + .085, y - .014), (x + .100, y - .002), (x + .085, y + .013), (x - .085, y + .008)], 30, True)
        line(np.vstack([P, P[:1]]), 'sideA', .0050, m, 3, only=(0,), mask=lambda m: m.N[:, 2] - .4)

def retroviseur(C, S, m, x, y, s=1.0):
    """coque basse et profilée sur pied fin, clignotant et miroir encastré"""
    p, n = c.surf(m, x, y - .07); z = p[2] + .145
    def tp(P):
        t = np.clip(P[:, 2] / .115, -1, 1); f = np.clip(P[:, 0] / .085, -1, 1); P = P.copy(); k = 1 - .42 * np.clip(f, 0, 1) ** 1.6; P[:, 1] *= k * (1 - .16 * np.clip(t, 0, 1)); P[:, 2] *= 1 - .10 * np.clip(f, 0, 1); P[:, 0] -= .045 * (t * .5 + .5) ** 2; P[:, 1] += .012 * t; return P
    C.add('paint', outw(rbox((x, y + .010, z), (.170, .110, .225), .042, 6, None, tp)), None, mirror=True)
    C.add('det', outw(rbox((x + .002, y - .036, z - .002), (.166, .036, .218), .016, 3, None, tp)), c.K, mirror=True, lod=2)
    ar = lambda dx: (lambda P: tp(P + [dx, .004, -.012]) - [0, 0, -.012])
    C.add('det', outw(rbox((x, y + .010, z - .012), (.008, .094, .196), .003, 2, None, ar(-.0835))), (.006, .006, .007), mirror=True, lod=2)
    C.add('bright', outw(rbox((x, y + .010, z - .012), (.006, .080, .180), .002, 2, None, ar(-.0860))), mirror=True, lod=2)
    C.add('det', outw(rbox((x + .012, y - .058, (z - .10 + p[2]) / 2 + .02), (.085, .026, .17), .011, 2, rot('x', -10))), c.K, mirror=True, lod=2)

def visage(**k):
    # face pleine : deux lames de lumière superposées aux angles, entrée d'air basse unique, volets latéraux fins
    return dict(phare=[(.46, .700), (.46, .722), (.86, .742), (1.26, .776), (1.31, .764), (1.25, .728), (.86, .708)], rp=.006, dans=0,
        drl=[([(.475, .7115), (.86, .7255), (1.285, .7605)], .0062), ([(.80, .6000), (1.00, .6060), (1.235, .6330)], .0062)],
        mod=[(.92, .6385, .058, .024, .10), (1.00, .6465, .058, .024, .10), (1.08, .6555, .058, .024, .12)],
        noir=[(.70, .578), (1.00, .584), (1.262, .612), (1.262, .688), (1.02, .664), (.84, .652), (.76, .640)], rn=.012,
        grilles=[([(-1, .288), (.66, .288), (.74, .318), (.68, .400), (-1, .408)], .014, (.318, .348, .378), .0045, 14)],
        traits=[])
def poupe(**k):
    # arrière : deux lames rouges parallèles, la haute court sur toute la largeur ; bouclier noir à diffuseur simple
    return dict(noir=[(-1, .776), (.58, .776), (1.02, .772), (1.33, .806), (1.30, .866), (1.00, .856), (.58, .852), (-1, .852)], rn=.012,
        feu=[(-1, .788), (.58, .788), (1.02, .785), (1.31, .815), (1.285, .856), (1.00, .845), (.58, .841), (-1, .841)], rf=.008,
        trait=[([(-.1, .8315), (.58, .8315), (1.00, .8355), (1.275, .8465)], .0052), ([(.62, .7985), (1.02, .7960), (1.285, .8200)], .0066)],
        bas=[(-1, .10), (1.40, .10), (1.40, .330), (1.15, .345), (.98, .410), (.70, .440), (-1, .440)], rb=.03, cata=(.86, .392),
        decoupes=[([(-1, .222), (.56, .222), (.64, .320), (-1, .320)], .014, 7)], traits=[([(x, .228), (x, .314)], .006, 14) for x in (.16, .36)])

def jantes(C, S):
    """jante aérodynamique : cinq larges pétales pleins à facette, fentes entre eux, moyeu carré ; pneu à flancs marqués"""
    R, w, rr = S['wr'], S['tw'], S['rim']; h = w / 2; lod = S['lod']; sg = (72, 36, 18, 12)[lod]
    pr = [(rr - .004, -h + .014), (rr + .010, -h + .005), (rr + .016, -h + .009), (rr + .034, -h - .003), (R - .040, -h - .003), (R - .020, -h + .008), (R - .007, -h + .020), (R - .001, -h + .036)]
    tp = pr + [(R, z) for z in ()]
    if lod == 0:
        for g in (-.062, -.021, .021, .062): tp += [(R, g - .006), (R - .008, g - .0045), (R - .008, g + .0045), (R, g + .006)]
    tp = tp + [(r, -z) for r, z in pr[::-1]]
    tire = revolve(tp if lod == 0 else [pr[i] for i in (0, 3, 4, 6, 7)] + [(pr[i][0], -pr[i][1]) for i in (7, 6, 4, 3, 0)] if lod == 1 else [pr[3], pr[4], (pr[7][0], -pr[7][1]), (pr[4][0], -pr[4][1]), (pr[0][0], -pr[0][1])], sg, crease=50 if lod else 28)
    bar = revolve([(rr - .003, h - .012), (rr + .005, h - .005), (rr + .003, h - .001), (rr - .010, h - .003), (rr - .015, h - .014), (rr - .022, h - .06), (rr - .035, -h + .03), (rr - .004, -h + .012)][:: 1 if lod == 0 else 2], sg, crease=30)
    parts = [('bright', bar, None)]
    disc = face(revolve([(.075, h - .092), (.165, h - .092), (.165, h - .114), (.075, h - .114)][:4 if lod == 0 else 2], sg), 2); fond = face(revolve([(.001, h - .125), (rr - .03, h - .125)], sg), 2)
    J = dict(n=5, demi=36, base=.52, evase=.38, tourne=.10, jeu=.012); J.update(S.get('petales', {})); n = J['n']; Rm = rr - .013; clair, noir = (.44, .455, .475), (.020, .021, .023)
    if lod < 3:
        nr, na = ((14, 9), (5, 4), (3, 3))[lod]
        for k in range(n):
            t = np.linspace(0, 1, nr); a = np.linspace(-1, 1, na); T, A = np.meshgrid(t, a, indexing='ij'); r = .052 + T * (Rm - .052); demi = np.radians(J['demi']) * (J['base'] + J['evase'] * T ** 1.5) - J['jeu'] / r * .5
            th = A * demi + J['tourne'] * T ** 2; z = h - .030 + .020 * T ** 1.6 - .010 * np.abs(A) ** 2.5 * (1 - .5 * T) - .012 * np.exp(-((T - .5) / .5) ** 2) - .006 * (A > .15) * (1 - T * .4)
            P = np.stack([r * np.cos(th), r * np.sin(th), z], -1).reshape(-1, 3); q = P.copy(); q[:, 2] -= .020; F = grid_faces(nr, na); g = len(P); E = []
            for i in range(nr - 1): E += [[i * na, (i + 1) * na, i * na + g], [(i + 1) * na, (i + 1) * na + g, i * na + g], [i * na + na - 1, i * na + na - 1 + g, (i + 1) * na + na - 1], [(i + 1) * na + na - 1, i * na + na - 1 + g, (i + 1) * na + na - 1 + g]]
            Rk = rot('z', 360 / n * k + 90).T; s = face(smooth(P @ Rk, F, 22), 2); parts.append(('det' if J.get('sombre') else 'rim', s, clair)); e = smooth(np.vstack([P, q]) @ Rk, np.array(E), 30); cc = (P.mean(0)) @ Rk; o = ((e[0] - cc) * e[1])[:, :2].sum(1); e = e if o.mean() > 0 else (e[0], -e[1], e[2][:, ::-1]); parts.append(('det', e, noir))
    else: parts.append(('rim', face(revolve([(.001, h - .030), (rr * .90, h - .022)], sg), 2), None))
    hub = face(revolve([(.0005, h - .013), (.030, h - .013), (.034, h - .017), (.050, h - .022), (.060, h - .034), (.062, h - .09)][:: 1 if lod == 0 else 2], (40, 20, 10, 8)[lod], crease=25), 2); parts.append(('det', hub, (.05, .051, .055)))
    for (nm, ax, s) in (('FL', 0, 1), ('FR', 0, -1), ('RL', 1, 1), ('RR', 1, -1)):
        ct = np.array([S['ax'][ax], R, s * -(S['hw'] - S.get('voie', .045) - h)]); q = np.array([1, 1, -s])
        for mat, p, col in [('tire', tire, None)] + parts + ([('rim', disc, None), ('det', fond, (.008, .008, .009))] if lod < 3 else []):
            mt = 'rim' if mat == 'bright' else mat; C.add(mt, (p[0] * q + ct, p[1] * q, p[2] if -s > 0 else p[2][:, ::-1]), col, wheel='Wheel' + nm, w=99.)

def bastille():
    H, L = 1.650, 4.75; xr = -L / 2
    arc = pc([(1.30, 1.02), (.95, 1.30), (.55, 1.500), (.10, 1.566), (-.50, 1.562), (-1.05, 1.504), (-1.50, 1.392), (-1.82, 1.250), (-2.00, 1.115), (-2.2, .9)])
    return dict(L=L, W=1.900, H=H, wb=2.890, fo=.870, yb=.215, wr=.372, rim=.272, tw=.250, recul=.310, bp=-.185, cot=1.86, bw=.19,
        nez=.950, capot=1.075, cowl_y=1.130, ceint=(1.074, 1.096, 1.152), pli=(.880, .055, .010), cf=.30, pf=2.2, k_coin=.24, k_nez=.16, k_ep=.040, k_toit=.10, dome=.012, zd=.46,
        flanc=flanc, arc=arc, custode=(-1.9, .5), mt=((-1.235, .06),), hay=(.62, .60), affleur=poignees, retroviseur=retroviseur, jantes=jantes,
        toitr=[(xr + 1.55, H - .020), (xr + .85, H - .092), (xr + .34, H - .175)], lun=[(.70, .045), (1.080, .085), (1.155, .150), (1.390, .335), (1.445, .320), (1.47, .225), (H, .21)], kb=.72, bl=.12, lunette=(1.175, 1.405), aileron=(xr + .322, 1.430),
        pra=[(.10, .11), (.22, .055), (.32, .012), (.42, 0), (.56, .004), (.62, .018), (.68, .042), (.76, .050), (.86, .034), (.95, .034), (1.05, .060)],
        garde=.030, garni=.034, garnih=.95, lame=.250, plF=.485, plR=.735, av=visage(), ar=poupe(), dpoi=0, ybas=1.00, basenette=1, coque_seule=1)
M.MODELES['bastille'] = bastille
if __name__ == '__main__':
    import os; o = sys.argv[1]; os.makedirs(o, exist_ok=True); lv = sys.argv[2] if len(sys.argv) > 2 else '0'; S = M.make('bastille', o, lv)
    if '0' in lv: import habitacle; habitacle.exporter(M.volume(dict(bastille())), S, o + '/bastille_int.glb')
